<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 5 Backtesting Engine · fetched 2026-11-12 -->

# Backtesting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/backtest.py](bt/backtest.py)
- [bt/core.py](bt/core.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Overview

The backtesting engine is the execution layer of bt that coordinates the simulation of trading strategies over historical data. It consists of three main modules located in [bt/backtest.py:1-611]():

1. **Backtest Configuration** - The `Backtest` class that wraps a `Strategy` with data and configuration parameters
2. **Execution Engine** - The `run()` function that drives the time-series simulation loop
3. **Results Analysis** - The `Result` class hierarchy that provides performance metrics and visualization

This page provides an architectural overview of the backtesting engine. For detailed information on specific components:
- See page **5.1 Backtest Configuration** for `Backtest` constructor parameters and data processing
- See page **5.2 Running Backtests** for the `bt.run()` function and execution loop details
- See page **5.3 Results and Analysis** for `Result` class methods and performance metrics

## Core Components

The backtesting engine centers on three primary classes that work together to execute and analyze strategy simulations:

### Component Class Hierarchy

```mermaid
classDiagram
    class Backtest {
        +Strategy strategy
        +DataFrame data
        +DateTimeIndex dates
        +float initial_capital
        +str name
        +dict additional_data
        +bool has_run
        +run() void
        +weights DataFrame
        +positions DataFrame
        +security_weights DataFrame
        +turnover Series
        +herfindahl_index Series
        -_process_data()
    }
    
    class Result {
        +list backtest_list
        +dict backtests
        +display_monthly_returns(backtest)
        +get_weights(backtest, filter)
        +plot_weights(backtest, filter)
        +get_security_weights(backtest, filter)
        +plot_security_weights(backtest, filter)
        +plot_histogram(backtest)
        +get_transactions(strategy_name)
        -_get_backtest(backtest)
    }
    
    class RandomBenchmarkResult {
        +str base_name
        +DataFrame r_stats
        +Series b_stats
        +plot_histogram(statistic, bins)
    }
    
    class RenormalizedFixedIncomeResult {
        -_price(strategy, value)
    }
    
    Result <|-- RandomBenchmarkResult
    Result <|-- RenormalizedFixedIncomeResult
    Backtest ..> Result : creates via run()
    Result o-- Backtest : aggregates multiple
    
    note for Backtest "bt/backtest.py:85-362"
    note for Result "bt/backtest.py:364-509"
    note for RandomBenchmarkResult "bt/backtest.py:512-567"
    note for RenormalizedFixedIncomeResult "bt/backtest.py:569-611"
```

Sources: [bt/backtest.py:85-362](), [bt/backtest.py:364-509](), [bt/backtest.py:512-567](), [bt/backtest.py:569-611]()

### Integration with Core Architecture

```mermaid
graph TB
    subgraph "User Space"
        User["User"]
        Data["Historical Data<br/>DataFrame"]
    end
    
    subgraph "bt.backtest Module"
        Backtest["Backtest<br/>bt/backtest.py:85"]
        run["run(*backtests)<br/>bt/backtest.py:17"]
        Result["Result<br/>bt/backtest.py:364"]
        RandomResult["RandomBenchmarkResult<br/>bt/backtest.py:512"]
        FIResult["RenormalizedFixedIncomeResult<br/>bt/backtest.py:569"]
    end
    
    subgraph "bt.core Module"
        Strategy["Strategy/StrategyBase<br/>bt/core.py:320"]
        AlgoStack["AlgoStack<br/>bt/core.py:1743"]
        SecurityBase["SecurityBase<br/>bt/core.py:1125"]
    end
    
    subgraph "bt.algos Module"
        Algos["Algo implementations<br/>bt/algos.py"]
    end
    
    User -->|"1. Create"| Strategy
    Strategy -->|contains| AlgoStack
    AlgoStack -->|"executes"| Algos
    Strategy -->|"has children"| SecurityBase
    
    User -->|"2. Configure"| Backtest
    Data -->|"prices"| Backtest
    Strategy -->|"deepcopy"| Backtest
    
    User -->|"3. Execute"| run
    Backtest -->|"input"| run
    
    run -->|"calls Backtest.run()"| Backtest
    Backtest -->|"drives"| Strategy
    Strategy -->|"updates"| SecurityBase
    
    run -->|"4. Returns"| Result
    Result -->|"wraps"| Backtest
    Result -->|"extends"| RandomResult
    Result -->|"extends"| FIResult
    
    Result -->|"5. Analyze"| User
```

Sources: [bt/backtest.py:17-33](), [bt/backtest.py:85-176](), [bt/backtest.py:220-262](), [bt/backtest.py:364-380](), [bt/core.py:320-364](), [bt/core.py:1125-1162](), [bt/core.py:1743-1822]()

## Execution Flow

The backtesting engine follows a fixed execution sequence that coordinates the `Backtest`, `Strategy`, and `Result` classes:

### High-Level Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant run as "bt.run()<br/>backtest.py:17"
    participant Backtest as "Backtest<br/>backtest.py:220"
    participant Strategy as "Strategy<br/>core.py:1043"
    participant AlgoStack as "AlgoStack<br/>core.py:1786"
    participant Result as "Result<br/>backtest.py:377"
    
    User->>run: "bt.run(backtest1, backtest2, ...)"
    
    loop "For each backtest"
        run->>Backtest: "backtest.run()"
        activate Backtest
        
        Backtest->>Strategy: "setup(data, **additional_data)"
        Backtest->>Strategy: "adjust(initial_capital)"
        Backtest->>Strategy: "update(dates[0])"
        
        loop "For dates[1:]"
            Backtest->>Strategy: "update(dt)"
            
            alt "not bankrupt"
                Backtest->>Strategy: "run()"
                Strategy->>AlgoStack: "__call__(target)"
                AlgoStack-->>Strategy: "True/False"
                Backtest->>Strategy: "update(dt)"
            else "bankrupt"
                Note over Backtest,Strategy: "Stop execution"
            end
        end
        
        Backtest->>Strategy: "prices.calc_perf_stats()"
        deactivate Backtest
    end
    
    run->>Result: "Result(*backtests)"
    Result-->>User: "result object"
```

Sources: [bt/backtest.py:17-33](), [bt/backtest.py:220-262](), [bt/core.py:1043-1049](), [bt/core.py:1786-1822]()

### Backtest.run() Internal Flow

The `Backtest.run()` method at [bt/backtest.py:220-262]() implements the core execution loop:

```mermaid
flowchart TD
    Start["Backtest.run()"] --> Check{"has_run?"}
    Check -->|Yes| Return[Return]
    Check -->|No| SetFlag["has_run = True"]
    
    SetFlag --> Setup["strategy.setup(data, **additional_data)"]
    Setup --> Adjust["strategy.adjust(initial_capital)"]
    Adjust --> Update0["strategy.update(dates[0])"]
    
    Update0 --> Loop["Loop: dates[1:]"]
    Loop --> UpdateDt["strategy.update(dt)"]
    
    UpdateDt --> Bankrupt{"strategy.bankrupt?"}
    Bankrupt -->|No| Run["strategy.run()"]
    Run --> UpdateDt2["strategy.update(dt)"]
    UpdateDt2 --> Loop
    
    Bankrupt -->|Yes| Break["Break loop"]
    
    Break --> Stats["stats = strategy.prices.calc_perf_stats()"]
    Loop --> Stats
    Stats --> SavePrices["_original_prices = strategy.prices"]
    SavePrices --> Return
    
    style Start fill:#e1f5ff
    style Loop fill:#fff4e1
    style Run fill:#e1ffe1
    style Stats fill:#ffe1e1
```

Sources: [bt/backtest.py:220-264]()

## Data Processing Pipeline

Before execution, the `Backtest` class processes input data to ensure proper simulation behavior. The `_process_data()` method at [bt/backtest.py:177-219]() handles this preprocessing:

### Data Preprocessing Flow

```mermaid
flowchart LR
    subgraph Input
        RawData["Input DataFrame<br/>(prices)"]
        AddlData["additional_data dict<br/>(bidoffer, coupons, etc.)"]
    end
    
    subgraph Processing["_process_data()"]
        AddT0["Add t0-1 row<br/>(all NaN values)"]
        ProcessAddl["Process additional_data<br/>Add matching t0-1 row"]
        TypeMatch["Match dtypes<br/>(avoid FutureWarning)"]
    end
    
    subgraph Output
        ProcessedData["self.data<br/>(prices with t0-1)"]
        ProcessedAddl["self.additional_data<br/>(processed)"]
        Dates["self.dates<br/>(DateTimeIndex)"]
    end
    
    RawData --> AddT0
    AddlData --> ProcessAddl
    AddT0 --> ProcessedData
    ProcessAddl --> TypeMatch
    TypeMatch --> ProcessedAddl
    ProcessedData --> Dates
```

The t0-1 row is critical for capturing Day 0 trading activity correctly. Without it, commissions or large initial trades would affect the starting price index, hiding the true total return (see [bt/backtest.py:179-194]() for details).

Sources: [bt/backtest.py:177-219]()

## Module Structure and Entry Points

The backtesting engine provides several entry points for different use cases:

### Public API Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `bt.run(*backtests, progress_bar=True)` | [bt/backtest.py:17-33]() | Primary execution function - runs multiple backtests and returns `Result` |
| `bt.Backtest(strategy, data, ...)` | [bt/backtest.py:142-176]() | Constructor for creating a backtest configuration |
| `bt.benchmark_random(backtest, random_strategy, nsim=100)` | [bt/backtest.py:36-82]() | Statistical validation against random strategies |
| `Result.get_transactions()` | [bt/backtest.py:492-509]() | Extract transaction history from backtest |

### Result Class Hierarchy

The engine provides specialized result types for different analysis needs:

```mermaid
graph TD
    ffnGroupStats["ffn.GroupStats<br/>(external library)"]
    Result["Result<br/>bt/backtest.py:364"]
    RandomResult["RandomBenchmarkResult<br/>bt/backtest.py:512"]
    FIResult["RenormalizedFixedIncomeResult<br/>bt/backtest.py:569"]
    
    ffnGroupStats -->|extends| Result
    Result -->|extends| RandomResult
    Result -->|extends| FIResult
    
    Result --> Methods1["Standard analysis:<br/>- plot()<br/>- display()<br/>- get_weights()<br/>- get_transactions()"]
    
    RandomResult --> Methods2["Random benchmarking:<br/>- plot_histogram(statistic)<br/>- r_stats (random)<br/>- b_stats (baseline)"]
    
    FIResult --> Methods3["FI renormalization:<br/>- _price(strategy, value)<br/>Uses custom normalizing<br/>denominator"]
    
    style Result fill:#e1f5ff
    style RandomResult fill:#ffe1e1
    style FIResult fill:#ffe1e1
```

Sources: [bt/backtest.py:364-380](), [bt/backtest.py:512-532](), [bt/backtest.py:569-611]()

## Key Attributes and Properties

The `Backtest` class provides several computed properties for accessing simulation results:

### Backtest Properties

| Property | Type | Description | Source |
|----------|------|-------------|--------|
| `weights` | DataFrame | Component weights over time (normalized by total value or notional) | [bt/backtest.py:266-280]() |
| `positions` | DataFrame | Security positions over time (delegated to `strategy.positions`) | [bt/backtest.py:283-287]() |
| `security_weights` | DataFrame | Individual security weights as % of total portfolio | [bt/backtest.py:290-322]() |
| `herfindahl_index` | Series | HHI concentration measure (sum of squared weights) | [bt/backtest.py:325-338]() |
| `turnover` | Series | Portfolio turnover (min of buy/sell outlays divided by NAV) | [bt/backtest.py:341-361]() |

The `weights` and `security_weights` properties handle both regular and fixed income strategies by checking `strategy.fixed_income` and using `notional_values` instead of `values` for normalization when appropriate.

Sources: [bt/backtest.py:266-361]()

### Difference Between weights and security_weights

```mermaid
graph TD
    subgraph "strategy.members"
        Root["Root Strategy<br/>value=1000"]
        S1["Sub-Strategy 1<br/>value=600"]
        S2["Sub-Strategy 2<br/>value=400"]
        Sec1["Security A<br/>value=300"]
        Sec2["Security B<br/>value=300"]
        Sec3["Security C<br/>value=400"]
    end
    
    Root --> S1
    Root --> S2
    S1 --> Sec1
    S1 --> Sec2
    S2 --> Sec3
    
    Weights["weights property<br/>All members:<br/>Root: 1.0<br/>S1: 0.6<br/>S2: 0.4<br/>A: 0.3<br/>B: 0.3<br/>C: 0.4"]
    
    SecWeights["security_weights property<br/>Securities only:<br/>A: 0.3<br/>B: 0.3<br/>C: 0.4"]
    
    Root -.->|"includes all members"| Weights
    Sec1 -.->|"only SecurityBase"| SecWeights
    Sec2 -.-> SecWeights
    Sec3 -.-> SecWeights
```

Sources: [bt/backtest.py:266-322]()

## Subsection Overview

The backtesting engine is documented across three detailed subsections:

### 5.1 Backtest Configuration

The `Backtest` class constructor at [bt/backtest.py:142-176]() accepts multiple parameters for configuring a backtest:

- **Required**: `strategy` and `data` 
- **Capital Management**: `initial_capital`, `commissions`
- **Execution Options**: `integer_positions`, `progress_bar`
- **Data Extensions**: `additional_data` dict for passing bidoffer spreads, coupons, cost_long/cost_short, and custom data accessible via `Strategy.get_data(key)`

The configuration also handles strategy deepcopying to enable reuse and sets up commission functions via `strategy.set_commissions()`.

See **page 5.1** for full details on each parameter and data preprocessing.

### 5.2 Running Backtests  

The `bt.run()` function at [bt/backtest.py:17-33]() serves as the primary execution entry point:

```python
result = bt.run(*backtests, progress_bar=True)
```

This function iterates through backtests, calling `backtest.run()` on each, which implements the time-series simulation loop. The loop at [bt/backtest.py:246-257]() calls `strategy.update()`, then `strategy.run()` (which executes the `AlgoStack`), then `strategy.update()` again to finalize the period.

Execution stops early if `strategy.bankrupt` becomes True (when root value < 0 for non-fixed-income strategies).

See **page 5.2** for execution loop internals, bankruptcy handling, and progress bar details.

### 5.3 Results and Analysis

The `Result` class at [bt/backtest.py:364-380]() extends `ffn.GroupStats` to provide:

- **Performance Statistics**: Total return, CAGR, Sharpe ratio, max drawdown, etc. via `result.stats`
- **Visualization**: `plot()`, `plot_weights()`, `plot_security_weights()`, `plot_histogram()`
- **Data Access**: `get_weights()`, `get_security_weights()`, `get_transactions()`
- **Monthly Returns**: `display_monthly_returns()`

Specialized result classes include:
- `RandomBenchmarkResult` at [bt/backtest.py:512-567]() for statistical validation via `benchmark_random()`
- `RenormalizedFixedIncomeResult` at [bt/backtest.py:569-611]() for fixed income PNL normalization

See **page 5.3** for detailed API documentation and usage examples.

Sources: [bt/backtest.py:17-33](), [bt/backtest.py:142-176](), [bt/backtest.py:220-262](), [bt/backtest.py:364-509](), [bt/backtest.py:512-611]()

## State Management During Execution

During backtest execution, the `Backtest` instance maintains several state variables:

### Backtest State Variables

| Attribute | Type | Initialized | Updated | Purpose |
|-----------|------|-------------|---------|---------|
| `has_run` | bool | `False` | Set to `True` in `run()` | Prevents duplicate execution |
| `stats` | dict | `{}` | Populated after execution | Performance statistics via `ffn` |
| `_original_prices` | Series | `None` | Saved after execution | Original strategy prices before any manipulation |
| `_weights` | DataFrame | `None` | Cached on first access | Component weights (cached for performance) |
| `_sweights` | DataFrame | `None` | Cached on first access | Security weights (cached for performance) |

The caching of `_weights` and `_sweights` at [bt/backtest.py:270-280]() and [bt/backtest.py:296-320]() improves performance when these properties are accessed multiple times.

Sources: [bt/backtest.py:171-175](), [bt/backtest.py:224-264](), [bt/backtest.py:266-322]()

## Example Usage

Here's a simple example of creating and running a backtest:

```python
# Create a strategy
strategy = bt.Strategy('simple_strategy', 
    [bt.algos.RunMonthly(),
     bt.algos.SelectAll(),
     bt.algos.WeighEqually(),
     bt.algos.Rebalance()])

# Create a backtest
backtest = bt.Backtest(strategy, data, initial_capital=100000)

# Run the backtest
result = bt.run(backtest)

# Analyze the results
result.plot()
result.display()
```

Sources: [docs/source/intro.rst:40-78]()

---

