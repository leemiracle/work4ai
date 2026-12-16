<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 5 Performance Analysis · fetched 2026-11-19 -->

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/analyzer.py](backtrader/analyzer.py)
- [backtrader/analyzers/annualreturn.py](backtrader/analyzers/annualreturn.py)
- [backtrader/analyzers/sharpe.py](backtrader/analyzers/sharpe.py)
- [backtrader/analyzers/timereturn.py](backtrader/analyzers/timereturn.py)
- [backtrader/observers/benchmark.py](backtrader/observers/benchmark.py)
- [backtrader/observers/broker.py](backtrader/observers/broker.py)
- [backtrader/observers/drawdown.py](backtrader/observers/drawdown.py)
- [backtrader/observers/timereturn.py](backtrader/observers/timereturn.py)
- [backtrader/observers/trades.py](backtrader/observers/trades.py)

</details>



The Performance Analysis system in Backtrader provides tools for evaluating trading strategy performance through metrics calculation and visualization. This page covers the core components responsible for measuring, analyzing, and displaying performance metrics during and after strategy execution.

For information about specific technical indicators used in strategies, see [Technical Indicators](#4). For details on plotting and visualization capabilities, see [Visualization](#6).

## Overview of Performance Analysis Components

Backtrader's performance analysis system consists of two primary component types:

1. **Analyzers**: Calculate performance metrics and statistics, returning numerical results
2. **Observers**: Track values during execution for both analysis and visualization

```mermaid
flowchart TD
    subgraph "Performance Analysis System"
        Analyzers["Analyzers"]
        Observers["Observers"]
    end
    
    subgraph "Strategy Execution"
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        Broker["Broker"]
    end
    
    subgraph "Performance Metrics"
        Returns["Returns Analysis"]
        RiskMetrics["Risk Metrics"]
        TradeStats["Trade Statistics"]
        DrawDown["Drawdown Analysis"]
        Benchmark["Benchmark Comparison"]
    end
    
    Cerebro --> Strategy
    Cerebro --> Broker
    Cerebro --> Analyzers
    Cerebro --> Observers
    
    Analyzers --> Returns
    Analyzers --> RiskMetrics
    Analyzers --> TradeStats
    
    Observers --> DrawDown
    Observers --> Returns
    Observers --> Benchmark
    
    Strategy --> Analyzers
    Strategy --> Observers
    Broker --> Analyzers
    Broker --> Observers
```

Sources: [backtrader/analyzer.py:89-286](), [backtrader/observers/trades.py:32-65]()

## Architecture and Component Hierarchy

The performance analysis components are organized in a hierarchical structure, with base classes providing the foundation for specialized implementations.

```mermaid
classDiagram
    class Analyzer {
        +create_analysis()
        +get_analysis()
        +start()
        +stop()
        +next()
        +prenext()
        +nextstart()
        +notify_order()
        +notify_trade()
        +notify_cashvalue()
        +notify_fund()
    }
    
    class TimeFrameAnalyzerBase {
        +timeframe
        +compression
        +_dt_over()
        +on_dt_over()
    }
    
    class Observer {
        +lines
        +plotinfo
        +plotlines
        +next()
    }
    
    TimeFrameAnalyzerBase --|> Analyzer
    
    SharpeRatio --|> Analyzer
    AnnualReturn --|> Analyzer
    TimeReturn_A --|> TimeFrameAnalyzerBase
    
    Trades --|> Observer
    DrawDown --|> Observer
    Broker_Obs --|> Observer
    Benchmark --|> Observer
    TimeReturn_Obs --|> Observer
```

Sources: [backtrader/analyzer.py:89-286](), [backtrader/analyzer.py:289-446](), [backtrader/analyzers/sharpe.py:33-221](), [backtrader/observers/trades.py:32-65]()

## Analyzers

Analyzers are components that calculate performance metrics during strategy execution and provide results through their `get_analysis()` method. They are non-graphical components primarily focused on numerical analysis.

### Analyzer Base Class

The `Analyzer` base class provides the foundation for all analyzer implementations with lifecycle methods that mirror those of strategies:

- `start()` - Called when the strategy starts
- `next()`, `prenext()`, `nextstart()` - Called on each bar
- `stop()` - Called when the strategy stops
- `notify_order()`, `notify_trade()`, `notify_cashvalue()`, `notify_fund()` - Notification callbacks

Analyzers are added to a Cerebro instance using `addanalyzer()` and results are retrieved after running the backtest with `get_analyzer()`.

```python
# Example usage (not part of codebase)
cerebro = bt.Cerebro()
cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='mysharpe')
cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
results = cerebro.run()
print(results[0].analyzers.mysharpe.get_analysis())
print(results[0].analyzers.drawdown.get_analysis())
```

Sources: [backtrader/analyzer.py:89-286]()

### Key Analyzers

Backtrader includes several built-in analyzers for common performance metrics:

| Analyzer | Description | Key Metrics |
|----------|-------------|-------------|
| SharpeRatio | Calculates the Sharpe ratio (return vs risk) | sharperatio |
| TimeReturn | Calculates returns over specific time periods | {datetime: return} |
| AnnualReturn | Calculates yearly returns | {year: return} |
| DrawDown | Calculates drawdown statistics | drawdown, max drawdown, length |
| TradeAnalyzer | Comprehensive trade statistics | win/loss count, win/loss ratio, PnL |

Sources: [backtrader/analyzers/sharpe.py:33-221](), [backtrader/analyzers/timereturn.py:27-142](), [backtrader/analyzers/annualreturn.py:30-89]()

### Time-based Analysis

Many analyzers operate on specific timeframes. The `TimeFrameAnalyzerBase` class extends the base `Analyzer` to provide timeframe-specific capabilities:

- Supports different timeframes (days, weeks, months, years)
- Handles compression for intraday timeframes
- Detects timeframe boundaries for period-based calculations

```mermaid
flowchart TD
    A["Strategy next()"] --> B["TimeFrameAnalyzerBase._next()"]
    B --> C{"Timeframe boundary?"}
    C -->|Yes| D["on_dt_over()"]
    C -->|No| E["next()"]
    D --> E
    E --> F["Calculate metrics"]
```

Sources: [backtrader/analyzer.py:289-446](), [backtrader/analyzers/timereturn.py:27-142]()

## Observers

Observers are similar to analyzers but are designed to track values during strategy execution and can be visualized on charts. They are line-based objects that store values at each point in time.

### Observer Mechanism

Observers:
- Store values in line objects (similar to indicators)
- Have plotting capabilities with configurable appearance
- Follow the same lifecycle as analyzers and strategies
- Usually focus on a single metric or related set of metrics

Observers are added to Cerebro using `addobserver()`:

```python
# Example usage (not part of codebase)
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.DrawDown)
cerebro.addobserver(bt.observers.Trades)
cerebro.run()
cerebro.plot()  # Includes observer plots
```

Sources: [backtrader/observers/trades.py:32-65](), [backtrader/observers/broker.py:27-144]()

### Key Observers

Backtrader includes several built-in observers for common metrics:

| Observer | Description | Lines |
|----------|-------------|-------|
| Broker/Cash/Value | Portfolio value and cash | value, cash |
| Trades | Trade profit/loss | pnlplus, pnlminus |
| DrawDown | Current drawdown levels | drawdown, maxdrawdown |
| TimeReturn | Time-based returns | timereturn |
| Benchmark | Strategy vs benchmark | return, benchmark |

Sources: [backtrader/observers/broker.py:27-144](), [backtrader/observers/trades.py:32-65](), [backtrader/observers/drawdown.py:28-120](), [backtrader/observers/timereturn.py:33-89](), [backtrader/observers/benchmark.py:28-119]()

## Performance Metrics Calculation

### Returns Calculation

Returns are calculated using various methods depending on the analyzer:

1. **TimeReturn** - Calculates returns between timeframe boundaries:
   ```
   return = (current_value / starting_value) - 1.0
   ```

2. **AnnualReturn** - Calculates returns between year boundaries:
   ```
   annual_return = (end_of_year_value / start_of_year_value) - 1.0
   ```

Sources: [backtrader/analyzers/timereturn.py:27-142](), [backtrader/analyzers/annualreturn.py:30-89]()

### Risk-Adjusted Returns

The Sharpe Ratio is the primary risk-adjusted return metric, calculated as:

```
sharpe_ratio = (average_return - risk_free_rate) / standard_deviation_of_returns
```

The `SharpeRatio` analyzer has parameters for:
- Timeframe and compression
- Risk-free rate
- Annualization
- Bessels correction for standard deviation

Sources: [backtrader/analyzers/sharpe.py:33-221]()

### Drawdown Analysis

Drawdown tracks the decline from peak values:

```
drawdown = 100.0 * (peak_value - current_value) / peak_value
```

Both the current drawdown and the maximum drawdown are tracked. The `DrawDown` observer visualizes this in real-time.

Sources: [backtrader/observers/drawdown.py:28-120]()

### Trade Statistics

Trade statistics track performance on a per-trade basis, analyzing:
- Win/loss counts and ratios
- Profit/loss per trade
- Trade durations
- Consecutive wins/losses

The `Trades` observer visualizes individual trade PnL when trades are closed.

Sources: [backtrader/observers/trades.py:32-65]()

## Performance Analysis Lifecycle

The performance analysis components follow the same lifecycle as the strategy:

```mermaid
sequenceDiagram
    participant Cerebro
    participant Strategy
    participant Analyzer
    participant Observer
    
    Cerebro->>Analyzer: create_analysis()
    Cerebro->>Strategy: start()
    Cerebro->>Analyzer: start()
    Cerebro->>Observer: start()
    
    loop For each bar
        Cerebro->>Strategy: next()
        Strategy->>Analyzer: notify_trade()/notify_order()
        Strategy->>Observer: notify_trade()/notify_order()
        Cerebro->>Analyzer: next()
        Cerebro->>Observer: next()
    end
    
    Cerebro->>Strategy: stop()
    Cerebro->>Analyzer: stop()
    Cerebro->>Observer: stop()
    Cerebro->>Analyzer: get_analysis()
```

Sources: [backtrader/analyzer.py:89-286]()

## Integration with Cerebro and Strategy

### Adding Analysis Components

Analyzers and observers are added to the Cerebro instance:

```python
# Example usage (not part of codebase)
cerebro = bt.Cerebro()
cerebro.addstrategy(MyStrategy)

# Add analyzers
cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')

# Add observers
cerebro.addobserver(bt.observers.Trades)
cerebro.addobserver(bt.observers.DrawDown)
```

### Retrieving Results

Results are retrieved after running the backtest:

```python
# Example usage (not part of codebase)
results = cerebro.run()
strategy = results[0]  # First strategy instance

# Get analyzer results
sharpe = strategy.analyzers.sharpe.get_analysis()
drawdown = strategy.analyzers.drawdown.get_analysis()

# Print results
print(f"Sharpe Ratio: {sharpe['sharperatio']:.2f}")
print(f"Max Drawdown: {drawdown['max']['drawdown']:.2f}%")
```

### Visualization

Observer data is automatically included in plots when `cerebro.plot()` is called:

```python
# Example usage (not part of codebase)
cerebro.plot(style='candle')  # Plot will include observer data
```

Sources: [backtrader/analyzer.py:89-286](), [backtrader/observers/trades.py:32-65]()

## Benchmarking

The Benchmark observer allows comparing strategy performance against a reference asset:

```mermaid
flowchart LR
    Strategy["Strategy Performance"] --> Compare["Benchmark Observer"]
    Reference["Reference Asset Price"] --> Compare
    Compare --> Display["Performance Comparison Plot"]
```

The `Benchmark` observer:
- Tracks strategy returns
- Tracks returns of a reference asset (data feed)
- Plots both on the same graph for easy comparison

Sources: [backtrader/observers/benchmark.py:28-119]()

## Practical Usage Example

Below is a typical workflow for performance analysis in Backtrader:

```python
# Example usage (not part of codebase)
import backtrader as bt

# Create Cerebro instance
cerebro = bt.Cerebro()

# Add data
data = bt.feeds.YahooFinanceData(dataname='AAPL', fromdate=datetime(2019, 1, 1), 
                               todate=datetime(2020, 1, 1))
cerebro.adddata(data)

# Add strategy
cerebro.addstrategy(MyStrategy)

# Add analyzers
cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')

# Add observers
cerebro.addobserver(bt.observers.Trades)
cerebro.addobserver(bt.observers.DrawDown)
cerebro.addobserver(bt.observers.Value)

# Run backtest
results = cerebro.run()
strategy = results[0]

# Print results
print(f"Sharpe Ratio: {strategy.analyzers.sharpe.get_analysis()['sharperatio']:.2f}")
print(f"Max Drawdown: {strategy.analyzers.drawdown.get_analysis()['max']['drawdown']:.2f}%")

# Plot results
cerebro.plot()
```

## Common Performance Metrics in Backtrader

Below is a summary of the most commonly used performance metrics available in Backtrader:

| Metric | Description | Component | Method |
|--------|-------------|-----------|--------|
| Total Return | Overall return of the strategy | TimeReturn Analyzer | `get_analysis()` |
| Annual Returns | Year-by-year returns | AnnualReturn Analyzer | `get_analysis()` |
| Sharpe Ratio | Risk-adjusted return | SharpeRatio Analyzer | `get_analysis()['sharperatio']` |
| Max Drawdown | Maximum peak-to-trough decline | DrawDown Analyzer | `get_analysis()['max']['drawdown']` |
| Win Rate | Percentage of winning trades | TradeAnalyzer | `get_analysis()['won']['total'] / get_analysis()['total']['total']` |
| Profit Factor | Gross profit / gross loss | TradeAnalyzer | `get_analysis()['won']['pnl']['total'] / abs(get_analysis()['lost']['pnl']['total'])` |
| Portfolio Value | Current portfolio value | Value Observer | Lines attribute (for plotting) |

Sources: [backtrader/analyzers/sharpe.py:33-221](), [backtrader/analyzers/timereturn.py:27-142](), [backtrader/observers/drawdown.py:28-120]()

## Custom Performance Analysis

Backtrader's modular design makes it straightforward to create custom analyzers and observers by subclassing the base classes:

```python
# Example custom analyzer (not part of codebase)
class MyCustomAnalyzer(bt.Analyzer):
    def create_analysis(self):
        self.rets = OrderedDict()
        self.rets['metric1'] = 0.0
        self.rets['metric2'] = 0.0
        
    def next(self):
        # Update metrics on each bar
        pass
        
    def stop(self):
        # Final calculations
        pass
```

When creating custom analyzers, the most important methods to implement are:
- `create_analysis()` - Initialize data structures
- `next()` - Update calculations on each bar
- `stop()` - Finalize calculations
- `get_analysis()` - Return results (often just returning self.rets)

---

