<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 5 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commandline/plugins.md](docs/commandline/plugins.md)
- [docs/internals/architecture.md](docs/internals/architecture.md)
- [docs/internals/events.md](docs/internals/events.md)
- [docs/introduction/about_gekko.md](docs/introduction/about_gekko.md)
- [docs/strategies/creating_a_strategy.md](docs/strategies/creating_a_strategy.md)
- [docs/strategies/introduction.md](docs/strategies/introduction.md)
- [plugins/eventLogger.js](plugins/eventLogger.js)
- [plugins/tradingAdvisor/baseTradingMethod.js](plugins/tradingAdvisor/baseTradingMethod.js)
- [plugins/tradingAdvisor/tradingAdvisor.js](plugins/tradingAdvisor/tradingAdvisor.js)
- [subscriptions.js](subscriptions.js)

</details>



This document outlines how trading strategies work within the Gekko trading bot ecosystem. Trading strategies are the core decision-making components that analyze market data using technical indicators to generate buy/sell signals. For information about the Trading Advisor component that manages these strategies, see [Trading Advisor](#5.1).

## Overview

Trading strategies in Gekko analyze market data (candles) to make trading decisions. They can use various technical indicators, implement custom logic, and emit advice signals that trigger trades in either paper trading or live trading modes.

```mermaid
flowchart TB
    subgraph "Market Data Sources"
        Exchange["Exchange APIs"]
        Database["Historical Database"]
    end
    
    subgraph "Trading Advisor"
        CandleBatcher["Candle Batcher"]
        Strategy["Trading Strategy"]
        Indicators["Indicators"]
    end
    
    subgraph "Trading Execution"
        PaperTrader["Paper Trader"]
        LiveTrader["Live Trader"]
    end

    Exchange --> CandleBatcher
    Database --> CandleBatcher
    CandleBatcher --> Strategy
    Strategy <--> Indicators
    Strategy -- "advice event" --> PaperTrader
    Strategy -- "advice event" --> LiveTrader
```

Sources: [docs/internals/events.md](), [plugins/tradingAdvisor/tradingAdvisor.js](), [docs/strategies/creating_a_strategy.md]()

## Strategy Architecture

Trading strategies are built on a modular architecture that facilitates code reuse and extension through inheritance.

```mermaid
classDiagram
    class BaseTradingMethod {
        +age: number
        +indicators: object
        +requiredHistory: number
        +init()
        +update(candle)
        +check(candle)
        +log()
        +end()
        +addIndicator(name, type, parameters)
        +addTalibIndicator(name, type, parameters)
        +addTulipIndicator(name, type, parameters)
        +advice(direction)
        +notify(content)
    }
    
    class UserStrategy {
        +init()
        +update(candle)
        +check(candle)
        +log()
        +end()
    }
    
    BaseTradingMethod <|-- UserStrategy
    
    class TradingAdvisor {
        +batcher: CandleBatcher
        +strategy: WrappedStrategy
        +processCandle(candle)
        +emitStratCandle(candle)
        +relayAdvice(advice)
    }
    
    TradingAdvisor o-- BaseTradingMethod : manages
```

Sources: [plugins/tradingAdvisor/baseTradingMethod.js](), [plugins/tradingAdvisor/tradingAdvisor.js]()

### Base Trading Method

All trading strategies extend the Base Trading Method, which handles:

- Indicator management (native, TA-lib, and Tulip indicators)
- Strategy lifecycle management
- Advice generation and emission
- Event handling

The base method is defined in [plugins/tradingAdvisor/baseTradingMethod.js]() and is wrapped by the Trading Advisor plugin.

### Strategy Lifecycle Methods

Each strategy implements several key methods that are called at different points:

| Method | Description | When It's Called |
|--------|-------------|------------------|
| `init()` | Initialize indicators and strategy state | Once, when strategy starts |
| `update(candle)` | Update strategy state with new data | On each new candle |
| `check(candle)` | Determine if a trade should be made | After update (if warmup completed) |
| `log()` | Output debug information | After update (if debug mode enabled) |
| `end()` | Clean up resources | When strategy is shutting down |

Sources: [docs/strategies/creating_a_strategy.md:52-61](), [plugins/tradingAdvisor/baseTradingMethod.js:30-84]()

## Strategy Execution Flow

The following sequence diagram illustrates how strategies process market data and generate trading advice:

```mermaid
sequenceDiagram
    participant Market
    participant TradingAdvisor
    participant CandleBatcher
    participant Strategy
    participant Indicators
    participant Trader
    
    Market->>TradingAdvisor: emit 'candle'
    TradingAdvisor->>CandleBatcher: write([candle])
    
    alt If batch complete
        CandleBatcher->>TradingAdvisor: emit 'candle'
        TradingAdvisor->>Strategy: tick(candle)
        Strategy->>Indicators: update(candle)
        
        alt If warmup completed
            Strategy->>Strategy: check(candle)
            opt If advice generated
                Strategy->>TradingAdvisor: emit 'advice'
                TradingAdvisor->>Trader: processAdvice(advice)
            end
        end
    end
```

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:86-103](), [plugins/tradingAdvisor/baseTradingMethod.js:90-204]()

## Strategy Implementation

### Strategy Boilerplate

A basic strategy implementation looks like:

```javascript
// Let's create our own strategy
var strat = {};

// Prepare everything our strat needs
strat.init = function() {
  // Initialize indicators, set required history, etc.
}

// What happens on every new candle?
strat.update = function(candle) {
  // Update state with new candle data
}

// For debugging purposes.
strat.log = function() {
  // Log strategy state when debug enabled
}

// Based on the newly calculated information, check if we should act
strat.check = function(candle) {
  // Check indicators and possibly issue trading advice
}

// Optional for executing code after completion of a backtest
strat.end = function() {
  // Clean up or output final analysis
}

module.exports = strat;
```

Sources: [docs/strategies/creating_a_strategy.md:14-49]()

### Adding Indicators

Strategies can use three types of indicators:

1. **Native Indicators** - Implemented within Gekko
2. **TA-lib Indicators** - From the Technical Analysis library
3. **Tulip Indicators** - From the Tulip Indicators library

Example of adding indicators in the `init()` function:

```javascript
// Add a native indicator
this.addIndicator('mynativemacd', 'MACD', {short: 10, long: 20, signal: 9});

// Add a TA-lib indicator
this.addTalibIndicator('mytalibmacd', 'macd', {
  optInFastPeriod: 10, 
  optInSlowPeriod: 21, 
  optInSignalPeriod: 9
});

// Add a Tulip indicator
this.addTulipIndicator('mytulipmacd', 'macd', {
  optInFastPeriod: 10, 
  optInSlowPeriod: 21, 
  optInSignalPeriod: 9
});
```

Sources: [docs/strategies/creating_a_strategy.md:116-158](), [plugins/tradingAdvisor/baseTradingMethod.js:221-237]()

### Generating Trading Advice

Strategies generate trading advice using the `advice()` method:

```javascript
// In check function:
this.advice({
  direction: 'long', // or 'short'
  trigger: { // optional, for trailing stops
    type: 'trailingStop',
    trailPercentage: 5
  }
});
```

This emits an `advice` event that the trading systems respond to.

Sources: [docs/strategies/creating_a_strategy.md:80-92](), [plugins/tradingAdvisor/baseTradingMethod.js:241-306]()

## Event Communication

Strategies communicate with the rest of Gekko through an event system. Key events include:

| Event | Description | Data |
|-------|-------------|------|
| `stratWarmupCompleted` | Emitted when the strategy has processed enough historical data | Start time |
| `advice` | Emitted when a strategy recommends a trade | Direction and optional trigger info |
| `stratUpdate` | Emitted when the strategy processes a new candle | Candle date and indicator values |
| `stratNotification` | Emitted when the strategy has a notification to share | Notification content |

Sources: [docs/internals/events.md:59-117](), [subscriptions.js:22-46]()

## Strategy Configuration

Strategies can be configured through the `config.js` file or the web UI:

```javascript
// Global trading advisor settings
config.tradingAdvisor = {
  enabled: true,
  method: 'MACD', // Strategy name
  candleSize: 60,  // Candle size in minutes
  historySize: 10  // How much candles to build before starting
}

// Strategy-specific settings
config.MACD = {
  short: 10,
  long: 21,
  signal: 9,
  thresholds: {
    down: -0.025,
    up: 0.025,
    persistence: 1
  }
}
```

Sources: [docs/strategies/creating_a_strategy.md:160-174](), [docs/commandline/plugins.md:20-25]()

## Strategy Warmup Process

Many indicators require historical data to produce valid signals. The strategy warmup process ensures that indicators have enough data before generating advice:

```mermaid
flowchart LR
    subgraph "Strategy Initialization"
        Init["1. init() called"] --> SetRequired["2. Set requiredHistory"]
    end
    
    subgraph "Candle Processing"
        NewCandle["3. New candle received"] --> IncrementAge["4. Increment age"]
        IncrementAge --> UpdateIndicators["5. Update indicators"]
        UpdateIndicators --> CheckWarmup{"6. age >= requiredHistory?"}
        CheckWarmup -- "No" --> WaitForNextCandle["Wait for next candle"]
        CheckWarmup -- "Yes" --> WarmupComplete["7. Emit stratWarmupCompleted"]
        WarmupComplete --> RunCheck["8. Begin calling check()"]
    end
```

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:133-168](), [plugins/tradingAdvisor/tradingAdvisor.js:19-36]()

## Built-in Strategies

Gekko comes with several example strategies:

| Strategy | Description | Key Parameters |
|----------|-------------|----------------|
| DEMA | Uses Exponential Moving Average crossovers | short/long periods, up/down thresholds |
| MACD | Moving Average Convergence Divergence | short/long/signal periods, thresholds, persistence |
| PPO | Percentage Price Oscillator | short/long/signal periods, thresholds, persistence |
| RSI | Relative Strength Index | interval, low/high thresholds, persistence |
| StochRSI | Stochastic Relative Strength Index | interval, low/high thresholds, persistence |
| CCI | Commodity Channel Index | constant, history, up/down thresholds |
| talib-macd | MACD using TA-lib | fastPeriod, slowPeriod, signalPeriod, thresholds |
| tulip-macd | MACD using Tulip indicators | fastPeriod, slowPeriod, signalPeriod, thresholds |

Sources: [docs/strategies/introduction.md:12-192]()

## Creating Custom Strategies

To create a custom strategy:

1. Create a new JavaScript file in the `strategies` directory
2. Implement the required methods (init, update, check)
3. Add indicators in the init method
4. Implement your trading logic in the check method
5. Export the strategy object
6. Configure Gekko to use your strategy by setting `config.tradingAdvisor.method` to your strategy's name

For detailed information on creating custom strategies, see [Creating Strategies](#5.2).

Sources: [docs/strategies/creating_a_strategy.md]()

---

