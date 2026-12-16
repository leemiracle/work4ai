<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 9 Sample Strategies · fetched 2026-11-12 -->

# Sample Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/tutorial.rst](doc/tutorial.rst)
- [samples/bbands.py](samples/bbands.py)
- [samples/compinv-1.py](samples/compinv-1.py)
- [samples/csvfeed_1.py](samples/csvfeed_1.py)
- [samples/eventstudy.py](samples/eventstudy.py)
- [samples/sample-strategy-analyzer.output](samples/sample-strategy-analyzer.output)
- [samples/sample-strategy-analyzer.py](samples/sample-strategy-analyzer.py)
- [samples/sma_crossover_sample.py](samples/sma_crossover_sample.py)
- [samples/statarb_erniechan.output](samples/statarb_erniechan.output)
- [samples/statarb_erniechan.png](samples/statarb_erniechan.png)
- [samples/statarb_erniechan.py](samples/statarb_erniechan.py)
- [samples/technical-1.py](samples/technical-1.py)
- [samples/tutorial-5.png](samples/tutorial-5.png)
- [samples/tutorial-5.py](samples/tutorial-5.py)
- [samples/vwap_momentum.py](samples/vwap_momentum.py)

</details>



This page provides an overview of the sample trading strategies included with PyAlgoTrade. These strategies demonstrate how to implement common trading techniques using the framework and serve as practical examples that you can modify for your own purposes. For information about developing and executing your own strategies, see [Strategies and Positions](#2.1).

## Purpose and Types of Sample Strategies

PyAlgoTrade includes a collection of sample strategies ranging from basic examples used in the tutorial to more advanced implementations of common trading algorithms. These examples demonstrate:

1. Core framework concepts
2. Implementation of technical indicators
3. Common trading patterns and techniques
4. Strategy analysis and visualization

```mermaid
flowchart TD
    subgraph "Sample Strategies Categories"
        T["Tutorial Strategies"] --> B["Basic Strategies"]
        B --> I["Intermediate Strategies"]
        I --> A["Advanced Strategies"]
        
        B1["Price & Indicator Monitoring"] -.-> B
        B2["Simple Moving Average (SMA)"] -.-> B
        
        I1["Bollinger Bands"] -.-> I
        I2["VWAP Momentum"] -.-> I
        I3["RSI2"] -.-> I
        
        A1["Statistical Arbitrage"] -.-> A
        A2["Event Study"] -.-> A
        A3["Portfolio Allocation"] -.-> A
    end
```

Sources: `doc/tutorial.rst`, `samples/statarb_erniechan.py`, `samples/bbands.py`, `samples/vwap_momentum.py`, `samples/eventstudy.py`, `samples/compinv-1.py`

## Strategy Implementation Pattern

All PyAlgoTrade strategies follow a consistent implementation pattern:

```mermaid
classDiagram
    class Strategy {
        <<BacktestingStrategy>>
        +__init__(feed, ...)
        +onBars(bars)
        +run()
        +attachAnalyzer(analyzer)
        +getResult()
    }
    
    class BarFeed {
        +getCurrentBars()
        +getLastBar(instrument)
    }
    
    class Broker {
        +getCash()
        +getShares(instrument)
        +submitOrder()
    }
    
    class TechnicalIndicator {
        +getValue()
        +getValues()
    }
    
    class StrategyAnalyzer {
        +attached(strategy)
        +beforeOnBars()
        +afterOnBars()
    }
    
    Strategy "1" --> "1" BarFeed : processes
    Strategy "1" --> "1" Broker : executes orders
    Strategy "1" --> "*" TechnicalIndicator : calculates signals
    Strategy "1" --> "*" StrategyAnalyzer : evaluates performance
```

Sources: `doc/tutorial.rst:24-26`, `doc/tutorial.rst:67-73`

## Tutorial Strategies

The tutorial includes several simple strategies that demonstrate basic concepts:

### 1. Closing Price Monitor

A simple strategy that prints the closing prices of a stock:

[doc/tutorial.rst:68-70]()

This strategy illustrates:
- Basic strategy structure
- Accessing bar data
- Processing price information

### 2. SMA Monitoring

A strategy that calculates and prints SMA values:

[doc/tutorial.rst:81-86]()

This strategy demonstrates:
- Adding technical indicators to a strategy
- Accessing indicator values
- Handling initialization periods (when indicators return None)

### 3. SMA Trading

A strategy that generates trading signals based on price and SMA crossovers:

[doc/tutorial.rst:116-117]()

Trading logic:
- Enter a long position when price crosses above SMA
- Exit the position when price crosses below SMA

Sources: `doc/tutorial.rst:66-124`

## Technical Analysis Strategies

### SMA Crossover Strategy

The SMA Crossover is a classic technical analysis strategy that buys when the price crosses above a Simple Moving Average and sells when it crosses below.

```mermaid
sequenceDiagram
    participant Feed as "BarFeed"
    participant Strategy as "SMACrossOver"
    participant SMA as "SMA Indicator"
    participant Broker
    
    Feed->>Strategy: onBars(bars)
    activate Strategy
    Strategy->>SMA: update(close)
    SMA-->>Strategy: current SMA value
    
    alt price > SMA and no position
        Strategy->>Broker: enterLong(instrument, shares)
        Broker-->>Strategy: position
    else price < SMA and position exists
        Strategy->>Broker: exitPosition()
    end
    deactivate Strategy
    
    Note over Strategy: Continues processing each bar
```

The strategy uses a simple condition:
- If the closing price is above the SMA, go long
- If the closing price is below the SMA and we have a position, exit

This strategy can be analyzed with standard performance metrics:

[samples/sma_crossover_sample.py:17-25]()

Sources: `samples/sma_crossover_sample.py`, `doc/tutorial.rst:110-134`

### Bollinger Bands Strategy

The Bollinger Bands strategy uses volatility-based bands to generate trading signals:

[samples/bbands.py:11-43]()

Trading logic:
- Buy when price falls below the lower band
- Sell when price rises above the upper band

Performance analysis shows the strategy's Sharpe ratio:

[samples/bbands.py:63-64]()

Sources: `samples/bbands.py`

### VWAP Momentum Strategy

The VWAP (Volume-Weighted Average Price) Momentum strategy trades based on price deviations from VWAP:

[samples/vwap_momentum.py:10-32]()

Trading logic:
- Buy when price is above VWAP by a threshold percentage
- Sell when price is below VWAP by a threshold percentage

Sources: `samples/vwap_momentum.py`

### RSI2 Strategy

The RSI2 strategy uses a 2-period Relative Strength Index for mean reversion:

[doc/tutorial.rst:151-156]()

This strategy demonstrates parameter optimization with multiple variables:
- Entry SMA (150-250)
- Exit SMA (5-15)
- RSI period (2-10)
- Oversold threshold (5-25)
- Overbought threshold (75-95)

Sources: `doc/tutorial.rst:149-157`, `doc/tutorial.rst:172-173`

## Advanced Strategies

### Statistical Arbitrage (Pairs Trading)

The statistical arbitrage strategy implements a pairs trading approach based on Ernie Chan's methodology:

```mermaid
flowchart TD
    subgraph "Statistical Arbitrage Process"
        A["Calculate Hedge Ratio"] --> B["Calculate Spread"]
        B --> C["Calculate Mean & Std"]
        C --> D["Calculate Z-Score"]
        
        D --> E{"Evaluate Z-Score"}
        
        E -->|"Z-Score ≤ -2"| F["Buy Spread (Long GLD, Short GDX)"]
        E -->|"Z-Score ≥ 2"| G["Sell Spread (Short GLD, Long GDX)"]
        E -->|"|Z-Score| ≤ 1"| H["Close Position"]
        
        F --> E
        G --> E
        H --> E
    end
```

Key components:
1. The `StatArbHelper` class ([samples/statarb_erniechan.py:21-71]()) handles the mathematical calculations:
   - Calculates hedge ratio using linear regression
   - Computes the spread between two instruments
   - Determines the z-score for mean reversion signals

2. The `StatArb` strategy class ([samples/statarb_erniechan.py:74-135]()) implements trading logic:
   - Buys the spread when z-score <= -2
   - Sells the spread when z-score >= 2
   - Closes positions when |z-score| <= 1

Sources: `samples/statarb_erniechan.py`

### Event Study

The event study strategy identifies gapped down prices that are still above their moving averages:

[samples/eventstudy.py:13-51]()

This strategy demonstrates:
- Event-driven analysis
- Statistical significance of price movements around specific events
- Using PyAlgoTrade's event profiler

Sources: `samples/eventstudy.py`

### Portfolio Allocation Strategy

This strategy demonstrates a simple portfolio allocation approach:

[samples/compinv-1.py:10-26]()

Key features:
- Fixed asset allocation based on predefined weights
- One-time portfolio construction using market orders
- Performance evaluation using returns and Sharpe ratio

Sources: `samples/compinv-1.py`

## Strategy Analysis and Visualization

PyAlgoTrade provides robust tools for analyzing and visualizing strategy performance:

### Strategy Analyzers

The sample-strategy-analyzer demonstrates how to attach multiple analyzers to evaluate performance:

[samples/sample-strategy-analyzer.py:19-26]()

Common analyzers include:
- Returns: Calculates cumulative and period returns
- Sharpe Ratio: Measures risk-adjusted returns
- Drawdown: Tracks maximum drawdowns and their duration
- Trades: Provides statistics on individual trades

Sample output from analyzers:

```
Final portfolio value: $1295462.60
Cumulative returns: 29.55 %
Sharpe ratio: 0.70
Max. drawdown: 24.58 %
Longest drawdown duration: 277 days, 0:00:00

Total trades: 13
Avg. profit: $14391
Profits std. dev.: $127520
Max. profit: $420782
Min. profit: $-89317
```

Sources: `samples/sample-strategy-analyzer.py`, `samples/sample-strategy-analyzer.output`

### Strategy Visualization

PyAlgoTrade allows for strategy visualization with the `StrategyPlotter`:

```mermaid
flowchart TD
    subgraph "Strategy Visualization Process"
        A["Create Strategy Instance"] --> B["Attach StrategyPlotter"]
        B --> C["Add Data Series to Subplots"]
        C --> D["Run Strategy"]
        D --> E["Plot Results"]
        
        F1["Instrument Subplots\n(Price + Indicators)"] -.-> C
        F2["Returns Subplot\n(Performance Metrics)"] -.-> C
        F3["Custom Subplots\n(Strategy-specific Data)"] -.-> C
    end
```

The tutorial demonstrates how to visualize strategy results:

[samples/tutorial-5.py:18-22]()

Visualization capabilities include:
- Price charts with technical indicators
- Performance metrics over time
- Custom data visualization for strategy-specific information

Sources: `samples/tutorial-5.py`, `samples/statarb_erniechan.py:154-157`

## Running and Testing Sample Strategies

Sample strategies can be run using a common pattern:

1. Create a bar feed
2. Initialize the strategy with appropriate parameters
3. Attach analyzers
4. Run the strategy
5. Analyze and visualize results

Example workflow:

[samples/bbands.py:46-67]()

Sources: `doc/tutorial.rst:237-259`, `samples/bbands.py:46-67`, `samples/vwap_momentum.py:35-59`

## Optimization Techniques

The tutorial demonstrates how to optimize strategy parameters using:

1. Local optimization:
[doc/tutorial.rst:215-225]()

2. Distributed optimization:
[doc/tutorial.rst:176-188]()

The optimization process identifies optimal parameters by evaluating the strategy across a parameter grid:

```mermaid
flowchart TD
    subgraph "Strategy Optimization Process"
        A["Define Parameter Ranges"] --> B["Generate Parameter Combinations"]
        B --> C["Create Worker Processes"]
        C --> D["Evaluate Strategy with Parameters"]
        D --> E["Collect Results"]
        E --> F["Identify Best Parameters"]
        
        G["Local Optimization\n(pyalgotrade.optimizer.local)"] -.-> C
        H["Distributed Optimization\n(pyalgotrade.optimizer.server)"] -.-> C
    end
```

Sources: `doc/tutorial.rst:137-234`

## Best Practices from Sample Strategies

The sample strategies demonstrate several best practices:

1. **Clear separation of concerns**:
   - Mathematical calculations separate from trading logic (StatArbHelper in statistical arbitrage)
   - Technical indicator initialization in constructor
   - Trading logic in onBars method

2. **Risk management**:
   - Position sizing based on available cash
   - Exit criteria for losing positions
   - Mean reversion for avoiding excessive exposure

3. **Performance evaluation**:
   - Multiple analyzers for comprehensive assessment
   - Sharpe ratio for risk-adjusted returns
   - Trade statistics for process improvement

4. **Visualization for analysis**:
   - Plotting price with indicators for signal validation
   - Performance metrics visualization
   - Custom data series plotting for strategy-specific insights

Sources: `samples/statarb_erniechan.py`, `samples/bbands.py`, `samples/sample-strategy-analyzer.py`

## Summary

The sample strategies provided by PyAlgoTrade demonstrate a progression from basic to advanced trading techniques:

1. **Tutorial strategies** teach framework fundamentals
2. **Technical analysis strategies** show practical indicator applications 
3. **Advanced strategies** demonstrate sophisticated trading approaches
4. **Analysis and visualization tools** enable strategy evaluation

By studying these sample strategies, you can understand how to implement common trading patterns and develop your own customized strategies using PyAlgoTrade.