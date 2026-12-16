<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 7 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [bt/backtest.py](bt/backtest.py)
- [bt/core.py](bt/core.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This page covers advanced features of the bt backtesting framework that extend beyond basic strategy construction and execution. These topics enable more realistic backtesting through transaction cost modeling, strategy validation through random benchmarking, and framework extensibility through custom algorithm development.

**Related Pages:**
- For basic algorithm usage, see [Algorithms](#4)
- For core strategy concepts, see [Strategy Classes](#3.2)
- For backtest configuration, see [Backtest Configuration](#5.1)

## Overview

The advanced topics covered in this section include:

| Topic | Page | Description |
|-------|------|-------------|
| Transaction Cost Modeling | [7.1](#7.1) | Commission functions and bid/offer spread accounting |
| Random Benchmarking | [7.2](#7.2) | Statistical validation against random strategies |
| Custom Algorithms | [7.3](#7.3) | Creating custom Algo classes for strategy logic |

These features allow users to:
- Model realistic transaction costs including commissions and market impact
- Validate strategy performance against randomized baselines
- Extend the framework with custom logic while maintaining composability

Sources: [bt/backtest.py:1-611](), [bt/core.py:1-2400](), [bt/algos.py:1-3200]()

## Transaction Cost Infrastructure

### Commission Functions

The framework supports flexible commission modeling through callable functions passed to strategies. Commission functions are invoked during allocation operations and deducted from capital.

```mermaid
graph TB
    Backtest["bt.Backtest"]
    Strategy["StrategyBase"]
    CommFn["commission_fn(quantity, price)"]
    Allocate["allocate() / rebalance()"]
    Capital["_capital"]
    
    Backtest -->|"set_commissions()"| Strategy
    Strategy -->|stores| CommFn
    Allocate -->|calls| CommFn
    CommFn -->|"returns fee"| Allocate
    Allocate -->|"deducts fee"| Capital
    
    Strategy -.->|"adjust(amt, fee=fee)"| Capital
```

**Commission Function Interface**

The commission function signature is:
```python
def commission_fn(quantity: float, price: float) -> float
```

Where:
- `quantity`: Number of units being transacted (positive for buys, negative for sells)
- `price`: Price per unit
- Returns: Commission amount (always positive)

The default implementation returns zero [bt/core.py:1223-1224](). Custom implementations can be set via `Strategy.set_commissions()` [bt/core.py:1094-1100]().

**Example Implementations:**

| Model | Implementation | Use Case |
|-------|---------------|----------|
| Fixed per trade | `lambda q, p: 1.0` | Flat fee brokers |
| Percentage | `lambda q, p: abs(q * p) * 0.001` | Typical retail brokers |
| Per share + minimum | `lambda q, p: max(1.0, abs(q) * 0.01)` | Interactive Brokers style |
| Tiered | Complex function with breakpoints | Professional accounts |

Sources: [bt/core.py:392](), [bt/core.py:1094-1100](), [bt/core.py:1223-1224](), [tests/test_algos.py:461-496]()

### Bid/Offer Spread Modeling

Bid/offer spreads represent the cost of crossing the spread when executing trades. This is configured through the `bidoffer` parameter in additional_data.

```mermaid
graph LR
    subgraph "Setup"
        Data["price DataFrame"]
        BidOffer["bidoffer DataFrame<br/>(same shape as data)"]
        Backtest["bt.Backtest"]
    end
    
    subgraph "Execution"
        Strategy["StrategyBase"]
        Allocate["allocate()"]
        Security["SecurityBase"]
        BidOfferPaid["_bidoffer_paid"]
    end
    
    subgraph "Accounting"
        Update["update()"]
        BidOffersSeries["_bidoffers_paid series"]
        Capital["_capital"]
    end
    
    BidOffer -->|"additional_data"| Backtest
    Backtest -->|"setup(**kwargs)"| Strategy
    Strategy -->|"_bidoffer_set = True"| Strategy
    
    Allocate -->|"buy: price + bidoffer/2<br/>sell: price - bidoffer/2"| Security
    Security -->|"accumulates"| BidOfferPaid
    Update -->|"aggregates children"| BidOfferPaid
    BidOfferPaid -->|"recorded in"| BidOffersSeries
    BidOfferPaid -->|"deducted from"| Capital
```

**Configuration:**

Bid/offer is passed as a DataFrame with the same structure as price data:
```python
bidoffer = pd.DataFrame(0.01, index=dates, columns=securities)  # 1 cent spread
backtest = bt.Backtest(strategy, data, additional_data={'bidoffer': bidoffer})
```

**Implementation Details:**

The `_bidoffer_set` flag controls whether bid/offer accounting is active [bt/core.py:123-124](). When enabled:
- Buy transactions execute at `price + bidoffer/2`
- Sell transactions execute at `price - bidoffer/2`
- Bid/offer paid is accumulated in `_bidoffer_paid` [bt/core.py:699-718]()
- Time series tracked in `_bidoffers_paid` [bt/core.py:626-627]()
- Accessible via `bidoffer_paid` property [bt/core.py:469-479]() and `bidoffers_paid` [bt/core.py:481-490]()

The bid/offer cost is treated as a non-flow adjustment (impacts performance) but is separate from commissions.

Sources: [bt/core.py:123-124](), [bt/core.py:469-491](), [bt/core.py:624-627](), [bt/core.py:699-718](), [bt/backtest.py:115-116](), [bt/backtest.py:203-214](), [tests/test_backtest.py:232-264]()

## Random Benchmarking System

Random benchmarking validates whether a strategy's performance is statistically significant by comparing it against random variations.

### Workflow

```mermaid
sequenceDiagram
    participant User
    participant benchmark_random
    participant Original["Original Backtest"]
    participant Random["Random Strategy"]
    participant Result["RandomBenchmarkResult"]
    
    User->>Original: Create & optionally run
    User->>Random: Create strategy with random component
    User->>benchmark_random: Call(original, random_strategy, nsim)
    
    alt Original not run
        benchmark_random->>Original: run()
    end
    
    loop nsim times
        benchmark_random->>Random: deepcopy & rename
        benchmark_random->>Random: run()
        benchmark_random->>benchmark_random: Collect results
    end
    
    benchmark_random->>Result: Create RandomBenchmarkResult
    Result-->>User: Statistical comparison
```

### benchmark_random Function

Located at [bt/backtest.py:36-82](), this function executes the random benchmarking workflow:

**Signature:**
```python
def benchmark_random(backtest, random_strategy, nsim=100) -> RandomBenchmarkResult
```

**Parameters:**
- `backtest`: The strategy to benchmark (original)
- `random_strategy`: A strategy with random components (e.g., using `SelectRandomly`, `WeighRandomly`)
- `nsim`: Number of random simulations to run

**Process:**
1. Runs the original backtest if not already executed [bt/backtest.py:64-65]()
2. Creates `nsim` copies of the random strategy [bt/backtest.py:72-77]()
3. Runs each random backtest on the same data
4. Returns a `RandomBenchmarkResult` containing all results [bt/backtest.py:80]()

Sources: [bt/backtest.py:36-82]()

### RandomBenchmarkResult Class

Extends `Result` to provide statistical comparison methods [bt/backtest.py:512-567]().

```mermaid
classDiagram
    class Result {
        +backtest_list: list
        +backtests: dict
        +stats: DataFrame
        +display()
        +plot()
    }
    
    class RandomBenchmarkResult {
        +base_name: str
        +r_stats: DataFrame
        +b_stats: Series
        +plot_histogram(statistic, bins, **kwargs)
    }
    
    Result <|-- RandomBenchmarkResult
    
    note for RandomBenchmarkResult "Separates original strategy (b_stats)\nfrom random strategies (r_stats)"
```

**Key Attributes:**
- `base_name`: Name of the benchmarked strategy [bt/backtest.py:529]()
- `r_stats`: Statistics for all random strategies [bt/backtest.py:531]()
- `b_stats`: Statistics for the benchmarked strategy [bt/backtest.py:532]()

**Histogram Plotting:**

The `plot_histogram()` method visualizes the distribution of a statistic across random strategies [bt/backtest.py:534-566]():

```python
result.plot_histogram(
    statistic='monthly_sharpe',  # Any numeric stat from Result.stats
    bins=20,
    figsize=(15, 5)
)
```

The plot shows:
- Histogram: Distribution of random strategies
- Red vertical line: Original strategy's value
- KDE: Kernel density estimate

This visualization helps determine if the original strategy's performance is statistically significant or could be due to chance.

Sources: [bt/backtest.py:512-567](), [bt/backtest.py:36-82]()

## Custom Algorithm Development

### Algo Interface

All algorithms inherit from the base `Algo` class [bt/core.py:69-128]().

```mermaid
classDiagram
    class Algo {
        <<abstract>>
        +name: str
        +__call__(target: StrategyBase) bool
    }
    
    class CustomAlgo {
        +__init__(**params)
        +__call__(target) bool
    }
    
    class AlgoStack {
        +algos: list
        +__call__(target) bool
    }
    
    Algo <|-- CustomAlgo
    Algo <|-- AlgoStack
    
    note for Algo "Returns True to continue\nReturns False to halt chain"
    note for AlgoStack "Executes algos in sequence\nStops on first False"
```

**Core Interface:**

Custom algorithms must implement:
```python
class CustomAlgo(Algo):
    def __call__(self, target):
        # Access target.temp, target.universe, etc.
        # Perform logic
        # Return True to continue, False to halt
        return True
```

The `__call__` method receives a `target` parameter (typically a `StrategyBase` instance) and must return a boolean.

Sources: [bt/core.py:69-128](), [bt/core.py:130-189]()

### State Management with temp and perm

Strategies provide two dictionaries for inter-algorithm communication:

| Dictionary | Lifecycle | Purpose | Common Keys |
|------------|-----------|---------|-------------|
| `target.temp` | Cleared each date | Pass data between algos in same run | `'selected'`, `'weights'`, `'stat'`, `'notional_value'` |
| `target.perm` | Persists | Track state across dates | `'closed'`, `'rolled'`, custom flags |

**temp Dictionary Flow:**

```mermaid
graph LR
    subgraph "Date N"
        Clear["temp.clear()"]
        Algo1["SelectAll<br/>sets temp['selected']"]
        Algo2["StatTotalReturn<br/>sets temp['stat']"]
        Algo3["SelectN<br/>reads temp['stat']<br/>updates temp['selected']"]
        Algo4["WeighEqually<br/>reads temp['selected']<br/>sets temp['weights']"]
        Algo5["Rebalance<br/>reads temp['weights']"]
    end
    
    subgraph "Date N+1"
        Clear2["temp.clear()"]
        NewRun["New algo run"]
    end
    
    Clear --> Algo1
    Algo1 --> Algo2
    Algo2 --> Algo3
    Algo3 --> Algo4
    Algo4 --> Algo5
    Algo5 --> Clear2
    Clear2 --> NewRun
```

The `temp` dictionary is cleared at the start of each date [bt/core.py:1009-1010](), ensuring algos don't accidentally use stale data from previous periods.

Sources: [bt/core.py:1001-1028](), Diagram 3 in high-level architecture

### run_always Decorator

By default, if any algo in an `AlgoStack` returns `False`, subsequent algos are skipped. The `run_always` decorator overrides this behavior [bt/algos.py:18-25]():

```python
@run_always
def my_cleanup_algo(target):
    # This will always run, even if previous algos returned False
    target.temp.pop('temporary_data', None)
    return True
```

This is useful for cleanup operations, logging, or statistics that should run regardless of earlier failures.

Sources: [bt/algos.py:18-25](), [bt/core.py:150-163]()

### Example: Debug and Logging Algos

The framework includes several example utility algos [bt/algos.py:28-104]():

**PrintDate** - Simple date printing for debugging:
```python
class PrintDate(Algo):
    def __call__(self, target):
        print(target.now)
        return True
```

**PrintTempData** - Inspect temp dictionary:
```python
class PrintTempData(Algo):
    def __init__(self, fmt_string=None):
        self.fmt_string = fmt_string
    
    def __call__(self, target):
        if self.fmt_string:
            print(self.fmt_string.format(**target.temp))
        else:
            print(target.temp)
        return True
```

**Debug** - Drop into debugger:
```python
class Debug(Algo):
    def __call__(self, target):
        import pdb
        pdb.set_trace()
        return True
```

Sources: [bt/algos.py:28-104]()

### Custom Algo Example: Conditional Execution

Here's a pattern for creating algos that conditionally execute based on strategy state:

```python
class RunIfCapitalAbove(Algo):
    """Only run if strategy has sufficient capital"""
    def __init__(self, threshold):
        super().__init__()
        self.threshold = threshold
    
    def __call__(self, target):
        return target.capital >= self.threshold


class RunIfPositionCount(Algo):
    """Only run if number of positions matches criteria"""
    def __init__(self, min_positions=None, max_positions=None):
        super().__init__()
        self.min_positions = min_positions
        self.max_positions = max_positions
    
    def __call__(self, target):
        count = len([c for c in target.children.values() 
                     if hasattr(c, 'position') and c.position != 0])
        
        if self.min_positions is not None and count < self.min_positions:
            return False
        if self.max_positions is not None and count > self.max_positions:
            return False
        return True
```

These can be composed with other algos:
```python
strategy = bt.Strategy('conditional', [
    RunIfCapitalAbove(1000),           # Guard clause
    RunMonthly(),                       # Timing
    SelectAll(),                        # Selection
    WeighEqually(),                     # Weighting
    RunIfPositionCount(max_positions=5),  # Position limit
    Rebalance()                         # Execution
])
```

Sources: [bt/core.py:69-128](), [bt/algos.py:1-3200]()

### Testing Custom Algos

Custom algos should be tested in isolation before integration. Example pattern from test suite:

```python
def test_custom_algo():
    # Create a mock target or real strategy
    target = mock.MagicMock()
    target.temp = {}
    target.capital = 10000
    
    # Test the algo
    algo = RunIfCapitalAbove(5000)
    assert algo(target) == True
    
    target.capital = 3000
    assert algo(target) == False
```

For integration testing, create a minimal backtest:
```python
def test_custom_algo_integration():
    dates = pd.date_range('2010-01-01', periods=10)
    data = pd.DataFrame(index=dates, columns=['A'], data=100)
    
    strategy = bt.Strategy('test', [
        RunOnce(),
        SelectAll(),
        WeighEqually(),
        RunIfCapitalAbove(500),  # Custom algo
        Rebalance()
    ])
    
    backtest = bt.Backtest(strategy, data, initial_capital=1000)
    backtest.run()
    
    # Assert expected behavior
    assert len(backtest.strategy.children) > 0
```

Sources: [tests/test_algos.py:14-47](), [tests/test_algos.py:49-71]()

### Best Practices

**Stateless Design:**
- Store configuration in `__init__`, not runtime state
- Use `target.temp` and `target.perm` for state, not instance variables
- This ensures algos work correctly when copied or reused

**Return Value Semantics:**
- Return `True` when algo succeeds and chain should continue
- Return `False` to halt the chain (e.g., insufficient data)
- Use `@run_always` for cleanup operations

**Naming Conventions:**
- Use descriptive class names starting with verbs: `SelectAll`, `WeighEqually`, `RunMonthly`
- Group related algos by prefix: `Select*`, `Weigh*`, `Run*`

**Documentation:**
- Document what the algo sets in `target.temp`
- Document what it requires from previous algos
- Include examples in docstrings

Sources: [bt/algos.py:1-3200](), [bt/core.py:69-189]()

---

