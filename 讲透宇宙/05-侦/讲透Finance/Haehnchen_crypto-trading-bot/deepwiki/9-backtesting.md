<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 9 Backtesting · fetched 2026-11-12 -->

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/backtest.js](src/modules/backtest.js)
- [src/modules/strategy/dict/indicator_period.js](src/modules/strategy/dict/indicator_period.js)
- [src/modules/strategy/strategies/noop.js](src/modules/strategy/strategies/noop.js)
- [templates/backtest.html.twig](templates/backtest.html.twig)
- [templates/backtest_submit.html.twig](templates/backtest_submit.html.twig)
- [templates/backtest_submit_multiple.html.twig](templates/backtest_submit_multiple.html.twig)
- [templates/components/backtest_summary.html.twig](templates/components/backtest_summary.html.twig)
- [templates/components/backtest_table.html.twig](templates/components/backtest_table.html.twig)
- [web/static/css/style.css](web/static/css/style.css)

</details>



## Introduction

The Backtesting module provides a way to evaluate trading strategies against historical market data. This allows users to assess the potential performance of a strategy before deploying it with real funds. The system simulates trades based on strategy signals and calculates various performance metrics to help determine strategy efficacy.

Sources: [src/modules/backtest.js:1-14]()

## Backtesting Workflow

```mermaid
flowchart TD
    subgraph "Backtest Configuration"
        A["Web Interface"] --> B["Configuration Form"]
        B --> C["Select Pairs\nStrategy\nTimeframe\nPeriod\nCapital"]
    end
    
    subgraph "Backtest Engine"
        D["Backtest.getBacktestResult()"] --> E["Historical Data Retrieval"]
        E --> F["Strategy Execution"]
        F --> G["Signal Generation"]
        G --> H["Performance Calculation"]
    end
    
    subgraph "Backtest Results"
        I["Performance Metrics"] --> J["ROI\nSharpe Ratio\nWin Rate"]
        K["Trade Analysis"] --> L["Signals\nTick Data"]
        M["Data Visualization"] --> N["Candlestick Chart\nwith Signals"]
    end
    
    C --> D
    H --> I
    H --> K
    H --> M
```

Sources: [src/modules/backtest.js:47-206](), [templates/backtest.html.twig:1-126](), [templates/backtest_submit.html.twig:1-109]()

## Configuring a Backtest

The backtesting interface provides a form with several configuration options that determine how the backtest will be executed:

| Parameter | Description | Default |
|-----------|-------------|---------|
| Pair | Trading pair(s) to backtest | N/A (Required) |
| Strategy | Trading strategy to evaluate | N/A (Required) |
| Candle Period | Timeframe for the chart and analysis | 15m |
| Last Hours | Historical data window to test | 168 hours (1 week) |
| Initial Capital | Starting capital for performance calculation | 10000 |
| Signal Tick Interval | How often the strategy is executed (minutes) | 15 |
| Strategy Options | Strategy-specific configuration | Varies by strategy |

When selecting a strategy, the system automatically populates available options specific to that strategy. For example, the `noop` strategy allows setting the `dice` and `dice_size` parameters.

Sources: [templates/backtest.html.twig:34-104](), [src/modules/strategy/strategies/noop.js:150-156]()

## Backtest Execution Architecture

```mermaid
classDiagram
    class Backtest {
        -instances
        -strategyManager
        -exchangeCandleCombine
        -projectDir
        +getBacktestPairs()
        +getBacktestStrategies()
        +getBacktestResult()
        +getBacktestSummary()
    }
    
    class StrategyManager {
        +executeStrategyBacktest()
        +getStrategies()
        +getBacktestColumns()
    }
    
    class ExchangeCandleCombine {
        +fetchCombinedCandlesSince()
    }
    
    class SignalResult {
        -_signal
        +getSignal()
        +setSignal()
        +addDebug()
    }
    
    class IndicatorPeriod {
        -strategyContext
        -indicators
        +getPrice()
        +getLastSignal()
        +getProfit()
        +getIndicator()
        +getLatestIndicators()
    }
    
    Backtest --> StrategyManager : uses
    Backtest --> ExchangeCandleCombine : fetches historical data
    StrategyManager --> SignalResult : creates signals
    StrategyManager --> IndicatorPeriod : provides to strategy
```

Sources: [src/modules/backtest.js:7-13](), [src/modules/backtest.js:99-105](), [src/modules/strategy/dict/indicator_period.js:1-101]()

## The Backtesting Process

### 1. Data Collection

The backtesting process begins with fetching historical candle data for the selected timeframe:

1. The system determines the start time based on the configured number of hours
2. It fetches historical candle data from the selected time period
3. Additional candles (approximately 200) are pre-loaded to allow technical indicators to properly initialize

Sources: [src/modules/backtest.js:49-81]()

### 2. Strategy Execution

The backtesting engine steps through the historical data at intervals defined by the "Signal Tick Interval" parameter:

1. For each tick, a new instance of the StrategyManager is created
2. The strategy is executed with access to candle data up to the current tick time
3. Signals (long, short, close) are generated based on strategy conditions
4. The engine tracks entry and exit prices for calculating performance

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant BT as "Backtest Module"
    participant SM as "StrategyManager"
    participant EC as "ExchangeCandleCombine"
    participant S as "Strategy"
    
    UI->>BT: getBacktestResult()
    BT->>EC: fetchCombinedCandlesSince()
    EC-->>BT: Historical candles
    
    loop for each tick interval
        BT->>SM: executeStrategyBacktest()
        SM->>S: period()
        S-->>SM: SignalResult
        SM-->>BT: Strategy result with signal
        BT->>BT: Track signals and calculate profits
    end
    
    BT->>BT: getBacktestSummary()
    BT-->>UI: Complete backtest results
```

Sources: [src/modules/backtest.js:97-144]()

### 3. Performance Calculation

After all ticks are processed, the system calculates various performance metrics:

1. Total profit/loss from all trades
2. Sharpe ratio to measure risk-adjusted returns
3. Win rate and average profit per trade
4. Initial and final capital values

These calculations are performed in the `getBacktestSummary` method, which analyzes the generated signals and their outcomes.

Sources: [src/modules/backtest.js:208-326]()

## Backtest Results

The backtest results are displayed in multiple sections:

### Summary Statistics

The summary section provides key performance metrics:

| Metric | Description |
|--------|-------------|
| Initial Capital | Starting capital amount used for the simulation |
| Final Capital | Ending capital after all trades |
| Net Return on Investment | Percentage return over the testing period |
| Sharpe Ratio | Risk-adjusted return metric (higher is better) |
| Average Return Per Trade | Mean percentage return per trade |
| Total Number of Trades | Count of all completed trades |
| Number of Winning Trades | Count of profitable trades |
| Percentage of Winning Trades | Proportion of trades that were profitable |

Sources: [templates/components/backtest_summary.html.twig:1-75]()

### Chart Visualization

The results include an interactive chart showing:
- Candlestick data for the selected pair and timeframe
- Entry and exit signals marked on the chart
- Price movements throughout the testing period

Sources: [templates/backtest_submit.html.twig:49-59]()

### Signal Analysis

A detailed table of all signals generated during the backtest, including:
- Signal type (long, short, close)
- Entry and exit prices
- Profit/loss for each trade
- Technical indicator values at signal points

Sources: [templates/backtest_submit.html.twig:61-77]()

### Tick-by-Tick Analysis

A comprehensive table showing every tick processed during the backtest with:
- Price at each tick
- Running profit/loss
- Current signal status
- Technical indicator values
- Debug information (if enabled)

Sources: [templates/backtest_submit.html.twig:79-93](), [templates/components/backtest_table.html.twig:1-79]()

## Multiple Pair Backtesting

The system supports backtesting across multiple pairs simultaneously to compare strategy performance:

1. Select multiple pairs in the pair selection dropdown
2. The system will run the backtest for each pair
3. Results are displayed in a summary view showing performance metrics for each pair

This is useful for determining which pairs work best with a particular strategy.

Sources: [templates/backtest_submit_multiple.html.twig:1-63]()

## Technical Implementation Details

### Mocked Repository Pattern

When backtesting, the system uses a mocked repository to provide historical data up to the current tick time:

```javascript
const mockedRepository = {
  fetchCombinedCandles: async (mainExchange, symbol, period, exchanges = []) => {
    // Filters candles to only include those before the current time
    // being evaluated in the backtest
  }
};
```

This ensures the strategy doesn't have access to future data, which would create unrealistic results.

Sources: [src/modules/backtest.js:62-82]()

### Signal Tracking

The system maintains state about the last generated signal to determine when positions are opened and closed:

```javascript
// store last triggered signal info
const lastSignal = {
  price: undefined,
  signal: undefined
};
```

When a new signal is generated, it's compared to the last signal to determine if it represents a change that would trigger a trade.

Sources: [src/modules/backtest.js:84-89](), [src/modules/backtest.js:111-133]()

### Performance Metrics Calculation

The detailed process for calculating performance metrics includes:

1. Tracking capital changes after each trade
2. Calculating PNL percentage for each trade
3. Computing statistical measures like Sharpe ratio
4. Determining win/loss ratios

Sources: [src/modules/backtest.js:208-326]()

## Extending the Backtesting System

### Custom Strategy Columns

Strategies can define custom columns for the backtest results table by implementing the `getBacktestColumns` method:

```javascript
getBacktestColumns() {
  return [
    {
      label: 'My Indicator',
      value: 'indicator_value',
      type: 'oscillator' // or 'cross', 'icon', etc.
    }
    // More columns...
  ];
}
```

This allows strategy developers to highlight specific indicators or values important for understanding their strategy's decisions.

Sources: [src/modules/strategy/strategies/noop.js:96-148]()

### Strategy Options

Strategies can expose configuration options that can be set in the backtest interface:

```javascript
getOptions() {
  return {
    period: '15m',
    parameter1: 10,
    parameter2: 20
  };
}
```

These options are automatically loaded in the backtest form when the strategy is selected.

Sources: [src/modules/strategy/strategies/noop.js:150-156]()

## Limitations and Considerations

When using the backtesting system, be aware of these limitations:

1. **Look-ahead bias**: Ensure strategies don't inadvertently use future data
2. **Slippage**: The backtest doesn't account for order execution slippage
3. **Market impact**: Large orders that would move markets in reality are simulated without price impact
4. **Liquidity**: The system doesn't consider whether sufficient liquidity would exist for trades
5. **Transaction costs**: Trading fees and spreads may not be fully accounted for

For more realistic results, consider these factors when evaluating backtest performance.

---

