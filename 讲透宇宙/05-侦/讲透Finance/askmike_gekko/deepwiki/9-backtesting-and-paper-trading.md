<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 9 Backtesting and Paper Trading · fetched 2026-11-12 -->

# Backtesting and Paper Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/gekkoStream.js](core/gekkoStream.js)
- [core/markets/backtest.js](core/markets/backtest.js)
- [core/prepareDateRange.js](core/prepareDateRange.js)
- [core/tools/dateRangeScanner.js](core/tools/dateRangeScanner.js)
- [exchange/trigger.js](exchange/trigger.js)
- [exchange/triggers/index.js](exchange/triggers/index.js)
- [exchange/triggers/trailingStop.js](exchange/triggers/trailingStop.js)
- [exchange/wrappers/bittrex.js](exchange/wrappers/bittrex.js)
- [plugins/paperTrader/paperTrader.js](plugins/paperTrader/paperTrader.js)
- [plugins/trader/trader.js](plugins/trader/trader.js)
- [strategies/DEBUG_single-advice.js](strategies/DEBUG_single-advice.js)
- [test/triggers/trailingStop.js](test/triggers/trailingStop.js)

</details>



This page documents Gekko's backtesting and paper trading functionality, which allows you to test trading strategies safely without risking real capital. While backtesting evaluates strategies against historical data, paper trading simulates trades in real-time with current market conditions.

For information about creating trading strategies to test, see [Trading Strategies](#5). For details on configuring Gekko for live trading with real money, see [Trading System](#4.2).

## Overview of Testing Methods

Gekko provides two primary methods for testing trading strategies:

1. **Backtesting** - Test strategies against historical market data to evaluate past performance
2. **Paper Trading** - Simulate real-time trading using live market data without making actual trades

```mermaid
flowchart TB
    subgraph "Strategy Testing Methods"
        Backtesting["Backtesting\n(Historical Testing)"]
        PaperTrading["Paper Trading\n(Real-time Simulation)"]
    end
    
    subgraph "Data Sources"
        Historical["Historical Data\n(Local Database)"]
        Live["Live Market Data\n(Exchange APIs)"]
    end
    
    subgraph "Evaluation"
        Performance["Performance Metrics\n- Profit/Loss\n- # of Trades\n- Win Rate\n- etc."]
    end
    
    Historical --> Backtesting
    Live --> PaperTrading
    
    Backtesting --> Performance
    PaperTrading --> Performance
```

Sources: 
- [core/markets/backtest.js:1-108]()
- [plugins/paperTrader/paperTrader.js:1-283]()

## Backtesting System

Backtesting in Gekko allows you to run a trading strategy against historical market data to see how it would have performed in the past.

### How Backtesting Works

```mermaid
sequenceDiagram
    participant Config as "Backtest Configuration"
    participant Scanner as "DateRangeScanner"
    participant Market as "Backtest Market"
    participant Reader as "Database Reader"
    participant Stream as "GekkoStream"
    participant Strategy as "Trading Strategy"
    participant PaperTrader as "Paper Trader"
    participant Analyzer as "Performance Analyzer"
    
    Config->>Scanner: Set date range
    Scanner->>Reader: Query available data
    Reader-->>Scanner: Return valid dateranges
    Scanner-->>Config: Store selected daterange
    Config->>Market: Initialize with daterange
    
    loop For Each Batch of Data
        Market->>Reader: Request candles
        Reader-->>Market: Return candle batch
        Market->>Stream: Push candles
        Stream->>Strategy: Process candles
        Strategy->>PaperTrader: Generate trading advice
        PaperTrader->>Analyzer: Record simulated trades
    end
    
    Market->>Stream: Signal end of data
    Stream->>Analyzer: Generate final report
```

Sources:
- [core/markets/backtest.js:14-106]()
- [core/prepareDateRange.js:1-67]()
- [core/tools/dateRangeScanner.js:1-138]()
- [core/gekkoStream.js:15-90]()

### Setting Up a Backtest

To run a backtest in Gekko, you need to:

1. **Select a date range** - Either manually or using the dateRangeScanner tool
2. **Choose a strategy** - Select a trading strategy to test
3. **Configure paper trader settings** - Set simulated fees and starting capital

Gekko will automatically scan the database for available historical data and present valid date ranges for backtesting.

```javascript
// Example backtest configuration (not for direct copying, reference only)
config.backtest = {
  daterange: {
    from: "2018-01-01",
    to: "2018-03-01"
  },
  batchSize: 50 // Number of candles per batch
};

config.paperTrader = {
  feeTaker: 0.25, // Simulated exchange fee for taker (%)
  feeMaker: 0.15, // Simulated exchange fee for maker (%)
  feeUsing: 'maker', // Fee setting to use
  simulationBalance: {
    asset: 0,     // Starting amount of the asset (e.g., BTC)
    currency: 1000 // Starting amount of currency (e.g., USD)
  }
};
```

Sources:
- [core/prepareDateRange.js:14-19]()
- [plugins/paperTrader/paperTrader.js:17-31]()

### Backtest Data Processing

The backtest system processes historical data in batches, transforming it into candles that are fed through Gekko's event system:

1. The `Market` class reads historical data from the database
2. Data is processed in configurable batches (default: 50 candles)
3. Each candle is pushed through the system
4. The trading strategy analyzes each candle and generates advice
5. The paper trader simulates trades based on advice
6. At the end, performance metrics are calculated

```mermaid
flowchart LR
    subgraph "Backtest Data Flow"
        direction LR
        DB[("Local Database")]
        Reader["Database Reader"]
        Market["Backtest Market"]
        Stream["GekkoStream"]
        Strategy["Trading Strategy"]
        PaperTrader["Paper Trader"]
        
        DB --> Reader
        Reader --> Market
        Market --> Stream
        Stream --> Strategy
        Strategy --> PaperTrader
    end
```

Sources:
- [core/markets/backtest.js:69-106]()
- [core/gekkoStream.js:31-77]()

## Paper Trading System

Paper trading allows you to test strategies in real-time with current market data, but without making actual trades on the exchange.

### How Paper Trading Works

The paper trader plugin:
1. Maintains a simulated portfolio
2. Calculates trade costs including fees
3. Updates the simulated portfolio based on trading advice
4. Tracks performance in real-time

```mermaid
classDiagram
    class PaperTrader {
        +portfolio {asset, currency}
        +fee
        +rawFee
        +balance
        +exposed
        +setStartBalance()
        +updatePosition(what)
        +processAdvice(advice)
        +processCandle(candle)
        +createTrigger(advice)
        +onStopTrigger()
    }
    
    class TrailingStop {
        +trail
        +initialPrice
        +previousPrice
        +trailingPoint
        +isLive
        +updatePrice(price)
        +updateTrail(trail)
        +trigger()
    }
    
    PaperTrader --> TrailingStop : creates
```

Sources:
- [plugins/paperTrader/paperTrader.js:14-283]()
- [exchange/triggers/trailingStop.js:1-62]()
- [test/triggers/trailingStop.js:1-181]()

### Paper Trading Simulation

When running in paper trading mode, the following occurs:

1. Candles from the market are processed in real-time
2. The strategy analyzes candles and generates advice (buy/sell signals)
3. The paper trader simulates the execution of these signals
4. Portfolio values and trade history are tracked
5. Performance metrics are updated in real-time

```mermaid
sequenceDiagram
    participant Market as "Market"
    participant Stream as "GekkoStream"
    participant Strategy as "Trading Strategy"
    participant PaperTrader as "Paper Trader"
    participant EventSystem as "Event System"
    
    Market->>Stream: New candle
    Stream->>Strategy: processCandle()
    Strategy->>PaperTrader: advice (buy/sell)
    
    alt Buy Advice
        PaperTrader->>PaperTrader: updatePosition('long')
        PaperTrader->>PaperTrader: Calculate fees
        PaperTrader->>PaperTrader: Update portfolio
        PaperTrader->>EventSystem: Emit 'tradeCompleted'
        
        opt If advice has trailing stop
            PaperTrader->>PaperTrader: createTrigger()
            PaperTrader->>EventSystem: Emit 'triggerCreated'
        end
    else Sell Advice
        PaperTrader->>PaperTrader: updatePosition('short')
        PaperTrader->>PaperTrader: Calculate fees
        PaperTrader->>PaperTrader: Update portfolio
        PaperTrader->>EventSystem: Emit 'tradeCompleted'
    end
    
    PaperTrader->>EventSystem: Emit 'portfolioChange'
    PaperTrader->>EventSystem: Emit 'portfolioValueChange'
```

Sources:
- [plugins/paperTrader/paperTrader.js:117-184]()
- [plugins/paperTrader/paperTrader.js:257-281]()

### Fee Calculation

The paper trader simulates exchange fees to provide realistic results:

```javascript
// Method for extracting fees from a trade amount
PaperTrader.prototype.extractFee = function(amount) {
  amount *= 1e8;
  amount *= this.fee;
  amount = Math.floor(amount);
  amount /= 1e8;
  return amount;
}
```

Sources:
- [plugins/paperTrader/paperTrader.js:60-66]()

### Risk Management with Trailing Stop

Both paper trading and live trading support trailing stop orders, which automatically adjust stop loss prices as the market moves favorably:

```mermaid
flowchart TD
    subgraph "Trailing Stop Behavior"
        Init["Initialize Trailing Stop\nwith initial price and trail value"]
        PriceUp["Market price increases"]
        AdjustStop["Move stop price up\n(keeping the same trail distance)"]
        PriceDown["Market price decreases\nbut stays above stop price"]
        NoAction["No action\n(stop remains at current level)"]
        PriceTrigger["Market price falls\nto or below stop price"]
        TriggerSell["Trigger sell order"]
        
        Init --> PriceUp
        PriceUp --> AdjustStop
        AdjustStop --> PriceUp
        
        Init --> PriceDown
        PriceDown --> NoAction
        NoAction --> PriceDown
        
        NoAction --> PriceTrigger
        AdjustStop --> PriceTrigger
        PriceTrigger --> TriggerSell
    end
```

Sources:
- [exchange/triggers/trailingStop.js:1-62]()
- [test/triggers/trailingStop.js:1-181]()
- [plugins/paperTrader/paperTrader.js:186-219]()

## Comparing Live Trading and Paper Trading

The table below shows key differences between paper trading and live trading:

| Feature | Paper Trading | Live Trading |
|---------|--------------|--------------|
| Real Funds | No (simulated) | Yes (actual exchange balance) |
| Market Data | Real-time or historical | Real-time only |
| Order Execution | Instant (simulated) | May experience slippage, partial fills |
| API Keys Required | No | Yes |
| Risk | None | Financial risk |
| Fee Calculation | Simulated based on config | Actual exchange fees |
| Order Types | Simplified | Limited by exchange capabilities |
| Interface | Same as live trading | Same as paper trading |

Sources:
- [plugins/paperTrader/paperTrader.js:1-283]()
- [plugins/trader/trader.js:1-413]()

## Transitioning from Testing to Live Trading

When you're satisfied with a strategy's performance in backtesting and paper trading, you can transition to live trading by:

1. Confirming the strategy works well in paper trading under current market conditions
2. Setting up exchange API keys
3. Configuring proper risk management settings
4. Switching from paper trader to live trader in Gekko's configuration

Both paper trading and live trading use the same event system and data flow, making the transition seamless:

```mermaid
flowchart LR
    subgraph "Common Components"
        Market["Market Data"]
        Stream["GekkoStream"]
        Strategy["Trading Strategy"]
    end
    
    subgraph "Trading Modes"
        PaperTrader["Paper Trader Plugin"]
        LiveTrader["Live Trader Plugin"]
    end
    
    Market --> Stream
    Stream --> Strategy
    Strategy --> PaperTrader
    Strategy --> LiveTrader
    
    PaperTrader --> |"If paper trading mode"|SimResult["Simulated Results"]
    LiveTrader --> |"If live trading mode"|Exchange["Exchange API\n(Real Orders)"]
```

Sources:
- [plugins/paperTrader/paperTrader.js:117-184]()
- [plugins/trader/trader.js:140-228]()
- [core/gekkoStream.js:15-29]()

## Common Issues and Troubleshooting

### Backtesting Issues

- **Missing or incomplete data**: Gekko will warn you if your historical data has gaps
- **Unrealistic results**: Ensure your fee settings and starting balance are realistic
- **Strategy warmup**: Some indicators require a warmup period before generating valid signals

### Paper Trading Issues

- **Unrealistic execution**: Paper trading assumes perfect order execution, which may not reflect real market conditions
- **Trailing stop behavior**: Paper trading simulates trailing stops locally, while exchanges may implement them differently
- **Configuration issues**: Ensure your paper trader settings mirror your intended exchange settings

Sources:
- [core/markets/backtest.js:83-90]()
- [plugins/paperTrader/paperTrader.js:252-256]()

## Summary

Backtesting and paper trading are essential tools for developing and validating trading strategies before risking real capital. Gekko implements both tools as part of its plugin system, allowing seamless testing and transition to live trading.

Backtesting provides historical performance analysis, while paper trading offers a risk-free environment to test strategies under current market conditions. Both methods use the same core components as live trading, ensuring consistent behavior when transitioning from simulation to real money.

Sources:
- [core/markets/backtest.js:1-108]()
- [plugins/paperTrader/paperTrader.js:1-283]()
- [plugins/trader/trader.js:1-413]()
- [core/gekkoStream.js:1-121]()

---

