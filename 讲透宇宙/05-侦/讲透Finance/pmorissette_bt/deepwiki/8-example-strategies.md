<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 8 Example Strategies · fetched 2026-11-12 -->

# Example Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples-nb.ipynb](docs/source/examples-nb.ipynb)
- [docs/source/examples-nb.rst](docs/source/examples-nb.rst)
- [docs/source/intro.ipynb](docs/source/intro.ipynb)
- [docs/source/intro.rst](docs/source/intro.rst)
- [examples/ERC.ipynb](examples/ERC.ipynb)
- [examples/PTE.ipynb](examples/PTE.ipynb)
- [examples/buy_and_hold.ipynb](examples/buy_and_hold.ipynb)
- [examples/trend_1.ipynb](examples/trend_1.ipynb)
- [examples/trend_2.ipynb](examples/trend_2.ipynb)

</details>



This page provides an overview of example trading strategies implemented using the `bt` backtesting framework. It demonstrates how to construct common trading strategies by combining different algorithms and components. These examples serve as a starting point for developing your own custom strategies.

For information about the core architecture of the bt framework, see [Core Architecture](#3).

## Strategy Components and Construction

The `bt` framework uses a component-based approach to build trading strategies. Strategies are constructed by combining algorithms that handle different aspects of the trading process.

### Basic Strategy Components

A typical strategy in `bt` consists of the following components:

| Component Type | Description | Examples |
|----------------|-------------|----------|
| Selection Algorithms | Determine which securities to include | `SelectWhere`, `SelectAll`, `SelectThese` |
| Weighting Algorithms | Determine how to weight selected securities | `WeighEqually`, `WeighSpecified`, `WeighTarget` |
| Execution Algorithms | Control when and how to execute trades | `Rebalance`, `RebalanceOverTime` |
| Timing Algorithms | Control when to run strategy logic | `RunMonthly`, `RunWeekly`, `RunDaily`, `RunQuarterly` |

Sources: [docs/source/examples-nb.rst:85-116](), [docs/source/examples-nb.rst:259-277]()

### Strategy Construction Flow

```mermaid
flowchart TB
    subgraph "Strategy Construction"
        A["bt.Strategy"]
        B["Algorithm Chain"]
        C["Data"]
        D["bt.Backtest"]
        E["Results"]
        
        A --> B
        B --> D
        C --> D
        D --> E
    end
    
    subgraph "Algorithm Chain"
        T["Timing Algo\n(when to run)"]
        S["Selection Algo\n(which securities)"]
        W["Weighting Algo\n(how much of each)"]
        E["Execution Algo\n(implementation)"]
        
        T --> S --> W --> E
    end
```

To create and run a strategy:

1. Initialize a `bt.Strategy` with a list of algorithms
2. Create a `bt.Backtest` with the strategy and data
3. Run the backtest using `bt.run()`
4. Analyze the results

Sources: [docs/source/examples-nb.rst:43-142](), [examples/buy_and_hold.py:28-67]()

## Simple Moving Average (SMA) Strategy

The SMA strategy is a straightforward strategy that:
- Selects securities that are above their simple moving average
- Weights each selected security equally
- Rebalances the portfolio to reflect the target weights

### SMA Strategy Implementation

```mermaid
flowchart TB
    subgraph "SMA Strategy Implementation"
        data["Price Data"]
        sma["Calculate SMA\n(data.rolling(50).mean())"]
        signal["Create Signal\n(data > sma)"]
        select["SelectWhere\n(selects securities above SMA)"]
        weight["WeighEqually\n(assigns equal weights)"]
        rebal["Rebalance\n(executes trades)"]
        
        data --> sma
        data --> signal
        sma --> signal
        signal --> select
        select --> weight
        weight --> rebal
    end
```

### SMA Strategy Code Structure

```
1. Download and prepare data
2. Calculate Simple Moving Average
3. Create selection signal (data > sma)
4. Create strategy with algorithms:
   - SelectWhere(data > sma)
   - WeighEqually()
   - Rebalance()
5. Create backtest
6. Run backtest and analyze results
```

Example implementation:

```python
# Create the strategy
sma_strategy = bt.Strategy('above50sma', [
    bt.algos.SelectWhere(data > sma),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])

# Create and run backtest
backtest = bt.Backtest(sma_strategy, data)
result = bt.run(backtest)
```

Sources: [docs/source/examples-nb.rst:1-228]()

## SMA Crossover Strategy

The SMA Crossover strategy:
- Goes long when a shorter-term SMA is above a longer-term SMA
- Goes short when a shorter-term SMA is below a longer-term SMA

### SMA Crossover Implementation

```mermaid
flowchart TB
    subgraph "SMA Crossover Strategy"
        data["Price Data"]
        sma50["Calculate 50-day SMA"]
        sma200["Calculate 200-day SMA"]
        cross["Compare SMAs\n(sma50 > sma200 ? 1 : -1)"]
        target["WeighTarget\n(Assigns weights based on signal)"]
        rebal["Rebalance\n(Executes trades)"]
        
        data --> sma50
        data --> sma200
        sma50 --> cross
        sma200 --> cross
        cross --> target
        target --> rebal
    end
```

### Implementation Steps

1. Calculate both short-term and long-term SMAs
2. Create a target weight DataFrame:
   - Set to 1.0 when short-term SMA > long-term SMA (go long)
   - Set to -1.0 when short-term SMA <= long-term SMA (go short)
3. Create strategy using `WeighTarget` to set weights based on signals
4. Add `Rebalance` algorithm to execute trades

Example usage:

```python
# Create target weights
tw = sma200.copy()
tw[sma50 > sma200] = 1.0  # Go long
tw[sma50 <= sma200] = -1.0  # Go short
tw[sma200.isnull()] = 0.0  # No position until both SMAs are available

# Create strategy with WeighTarget algorithm
ma_cross = bt.Strategy('ma_cross', [
    bt.algos.WeighTarget(tw),
    bt.algos.Rebalance()
])
```

Sources: [docs/source/examples-nb.rst:360-470]()

## Strategy Trees

Strategy trees allow you to build hierarchical strategies where a parent strategy allocates capital to child strategies.

### Strategy Tree Structure

```mermaid
flowchart TB
    subgraph "Strategy Tree Structure"
        parent["Parent Strategy"]
        child1["Child Strategy 1"]
        child2["Child Strategy 2"]
        sec1["Security A"]
        sec2["Security B"]
        sec3["Security C"]
        
        parent --> child1
        parent --> child2
        parent --> sec1
        child1 --> sec2
        child2 --> sec3
    end
```

The parent strategy allocates capital to child strategies, which can then allocate to securities or other strategies, creating a tree structure.

### Implementation Approaches

There are two ways to implement strategy trees:

1. **Manual Approach**: Extract the equity curves of child strategies and use them as "synthetic securities" in the parent strategy
2. **Built-in Approach**: Use the `children` parameter in `bt.Strategy` to specify child strategies

Example built-in approach:

```python
# Create child strategies
t1 = ma_cross('aapl', name='aapl_ma_cross')
t2 = ma_cross('msft', name='msft_ma_cross')

# Extract data
data = bt.merge(t1.data, t2.data)

# Create parent strategy with the children parameter
s = bt.Strategy('s', [
    bt.algos.SelectAll(),
    bt.algos.WeighInvVol(),
    bt.algos.Rebalance()
], [t1.strategy, t2.strategy])

# Create and run backtest
t = bt.Backtest(s, data)
res = bt.run(t)
```

Sources: [docs/source/examples-nb.rst:472-619]()

## Trend Following Strategies

Trend following strategies aim to capture price momentum by entering positions in the direction of established trends.

### Simple Trend Strategy Example

```mermaid
flowchart LR
    subgraph "Trend Strategy Components"
        data["Price Data"]
        signal["Trend Signal\n(e.g., 50-day vs 200-day MA)"]
        entry["Position Entry\n(Enter when trend confirmed)"]
        exit["Position Exit\n(Exit when trend reverses)"]
        sizing["Position Sizing\n(Based on volatility or fixed)"]
        
        data --> signal --> entry --> sizing
        signal --> exit
    end
```

### Implementation Example

A common trend strategy implementation uses moving average crosses or price breakouts to identify trends.

Example implementation from trend examples:

```python
# Define helper function to create trend strategy
def ma_cross(ticker, start='2010-01-01', short_ma=50, long_ma=200, name='ma_cross'):
    # Download data
    data = bt.get(ticker, start=start)
    
    # Calculate MAs
    short_sma = data.rolling(short_ma).mean()
    long_sma = data.rolling(long_ma).mean()
    
    # Create target weights
    tw = long_sma.copy()
    tw[short_sma > long_sma] = 1.0  # Go long when short MA > long MA
    tw[short_sma <= long_sma] = -1.0  # Go short when short MA <= long MA
    tw[long_sma.isnull()] = 0.0  # No position before long MA is available
    
    # Create strategy
    s = bt.Strategy(name, [
        bt.algos.WeighTarget(tw),
        bt.algos.Rebalance()
    ], [ticker])
    
    return bt.Backtest(s, data)
```

Sources: [examples/trend_1.ipynb](), [examples/trend_2.ipynb]()

## Buy and Hold Strategy

A Buy and Hold strategy allocates capital to assets according to a fixed allocation and periodically rebalances to maintain the target weights.

### Buy and Hold Strategy Components

```mermaid
flowchart TB
    subgraph "Buy and Hold Strategy"
        timing["Timing Algorithm\n(RunMonthly)"]
        weights["Weight Specification\n(WeighSpecified)"]
        rebal["Rebalance"]
        
        timing --> weights --> rebal
    end
```

### Implementation Example

The Buy and Hold strategy is implemented using:
1. A timing algorithm to determine when to run (e.g., `RunMonthly`)
2. A weighting algorithm to set fixed weights (e.g., `WeighSpecified`)
3. A rebalancing algorithm to execute trades (e.g., `Rebalance`)

Example implementation:

```python
# Define timing algorithm
runMonthlyAlgo = bt.algos.RunMonthly(
    run_on_first_date=True,
    run_on_end_of_period=True
)

# Define weighting algorithm
weights = pd.Series([0.6, 0.4, 0.0], index=data.columns)
weighSpecifiedAlgo = bt.algos.WeighSpecified(**weights)

# Define rebalancing algorithm
rebalAlgo = bt.algos.Rebalance()

# Create strategy
strat = bt.Strategy('monthly', [
    runMonthlyAlgo,
    weighSpecifiedAlgo,
    rebalAlgo
])

# Create and run backtest
backtest = bt.Backtest(strat, data, integer_positions=False)
res = bt.run(backtest)
```

Sources: [examples/buy_and_hold.py:27-68](), [examples/buy_and_hold.ipynb]()

## Predicted Tracking Error (PTE) Strategy

The PTE strategy aims to track a benchmark while managing the predicted tracking error. It's useful for index fund management and enhanced indexing strategies.

### PTE Strategy Implementation

```mermaid
flowchart TB
    subgraph "PTE Strategy Components"
        data["Price Data"]
        cov["Calculate\nCovariance Matrix"]
        opt["Optimization\n(Minimize tracking error)"]
        weights["Set Target Weights"]
        rebal["Rebalance Portfolio"]
        
        data --> cov --> opt --> weights --> rebal
    end
```

The PTE strategy typically:
1. Calculates return covariance between portfolio assets and benchmark
2. Uses optimization to find weights that minimize tracking error subject to constraints
3. Rebalances to the target weights

Sources: [examples/PTE.ipynb]()

## Creating Custom Strategies

The `bt` framework allows you to create custom strategies by:
1. Combining existing algorithms in new ways
2. Creating custom algorithms for specialized logic
3. Using strategy trees for more complex strategies

### Creating Custom Algos

To create a custom algorithm, subclass `bt.algos.Algo` and implement the `__call__` method.

Example custom algorithm (SelectWhere):

```python
class SelectWhere(bt.Algo):
    """
    Selects securities based on an indicator DataFrame.
    
    Selects securities where the value is True on the current date (target.now).
    
    Args:
        * signal (DataFrame): DataFrame containing the signal (boolean DataFrame)
    
    Sets:
        * selected
    """
    def __init__(self, signal):
        self.signal = signal
        
    def __call__(self, target):
        # get signal on target.now
        if target.now in self.signal.index:
            sig = self.signal.loc[target.now]

            # get indices where true as list
            selected = list(sig.index[sig])

            # save in temp - this will be used by the weighing algo
            target.temp['selected'] = selected
        
        # return True because we want to keep on moving down the stack
        return True
```

Sources: [docs/source/examples-nb.rst:85-116]()

## Common Strategy Patterns

### Pattern 1: Signal-based Selection + Equal Weighting

```python
Strategy('name', [
    SelectWhere(signal),  # Select based on a signal
    WeighEqually(),       # Weight equally
    Rebalance()           # Execute trades
])
```

### Pattern 2: Periodic Rebalancing to Fixed Weights

```python
Strategy('name', [
    RunMonthly(),                 # Run monthly
    WeighSpecified(**weights),    # Fixed weights
    Rebalance()                   # Execute trades
])
```

### Pattern 3: Target Weight Based on Signal

```python
Strategy('name', [
    WeighTarget(target_weights),  # Set weights based on signal
    Rebalance()                   # Execute trades
])
```

### Pattern 4: Strategy of Strategies

```python
Strategy('parent', [
    SelectAll(),          # Select all child strategies
    WeighEqually(),       # Weight them equally
    Rebalance()           # Execute trades
], [child_strategy1, child_strategy2])  # Child strategies
```

Sources: [docs/source/examples-nb.rst:132-147](), [docs/source/examples-nb.rst:485-593](), [examples/buy_and_hold.py:27-68]()

---

