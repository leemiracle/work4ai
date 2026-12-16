<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 4 Algorithms · fetched 2026-11-12 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



This page explains the algorithm system in bt, one of the core components that enables the creation of sophisticated, modular trading strategies. Algorithms (Algos) in bt are small, focused pieces of code that perform specific tasks within a trading strategy, such as selecting securities, assigning weights, or determining when to rebalance.

For information about the Node system that Algos operate on, see [Node System](#3.1). For information about how Strategies use Algos, see [Strategy Classes](#3.2).

## Algorithm System Overview

Algorithms in bt are designed to be:
- **Composable**: Individual Algos can be stacked together to create complex strategy logic
- **Reusable**: The same Algo can be used across different strategies
- **Testable**: Each Algo has a single responsibility, making it easier to test
- **Modular**: Algos can be swapped in and out to modify strategy behavior

The key components of the algorithm system are:
1. **Algo**: The base class for all algorithms
2. **AlgoStack**: A collection of Algos that execute in sequence

Sources: [bt/algos.py:1-16](), [bt/core.py]()

### The Algo and AlgoStack Relationship

```mermaid
flowchart TD
    subgraph "Algorithm System"
        Algo["Algo Base Class"] 
        AlgoStack["AlgoStack Class"]
        CustomAlgos["Custom Algos"]
        
        Algo --> AlgoStack
        Algo --> CustomAlgos
        
        AlgoStack --> Strategy["Strategy"]
    end
    
    subgraph "Data Flow"
        Strategy --> |"temp & perm\ndictionaries"| Algo1["Algo 1"]
        Algo1 --> |"Returns True"| Algo2["Algo 2"]
        Algo2 --> |"Returns True"| Algo3["Algo 3"]
        Algo3 --> |"Returns True"| Algo4["Algo 4"]
        Algo4 --> |"Returns False"| Stop["Stop Execution"]
    end
    
    AlgoStack -->|"Contains"| Algo1
```

Sources: [bt/algos.py:13-26](], [docs/source/algos.rst:10-13]()

## Core Algorithm Concepts

### Algo Base Class

An `Algo` is a callable object that takes a strategy (target) as its argument and returns `True` or `False`. The return value controls whether subsequent Algos in an AlgoStack should execute.

Each Algo typically:
1. Performs a specific operation on the target strategy
2. Modifies or reads data from the strategy's `temp` or `perm` dictionaries
3. Returns `True` if the algorithm stack should continue, or `False` to halt execution

```python
class Algo(object):
    """
    Algorithm base class. All algorithms must inherit this class.
    """
    def __call__(self, target):
        """
        This is where the algorithm's logic should be implemented.
        """
        raise NotImplementedError("Algorithm logic not implemented!")
```

Sources: [bt/core.py](), [bt/algos.py:17-26]()

### AlgoStack

An `AlgoStack` is itself an Algo that contains a list of other Algos. It executes them sequentially until one returns `False` or all have executed.

```python
class AlgoStack(Algo):
    """
    A stack of Algos. Runs the Algos in sequence.
    """
    def __init__(self, *algos):
        self.algos = algos
        
    def __call__(self, target):
        for algo in self.algos:
            if not algo(target):
                return False
        return True
```

Sources: [bt/core.py](), [docs/source/algos.rst:23-31]()

### Algorithm Data Flow

```mermaid
flowchart LR
    subgraph "Strategy Object"
        temp["temp Dictionary (Temporary Data)"]
        perm["perm Dictionary (Permanent Data)"]
    end
    
    subgraph "Selection Algo"
        SelectAlgo["SelectAll/SelectN/\nSelectThese"] --> |"Sets 'selected'\n in temp"| temp
    end
    
    subgraph "Weighting Algo"
        temp --> |"Reads 'selected'\n from temp"| WeightAlgo["WeighEqually/\nWeighInvVol"]
        WeightAlgo --> |"Sets 'weights'\n in temp"| temp
    end
    
    subgraph "Execution Algo"
        temp --> |"Reads 'weights'\n from temp"| ExecAlgo["Rebalance"]
        ExecAlgo --> |"Adjusts positions\n based on weights"| Strategy["Strategy Positions"]
    end
```

Data is passed between Algos through two dictionaries in the Strategy object:

1. **temp**: Temporary data that is reset when the strategy's price data changes
   - Used for passing information between Algos during a single update cycle
   - Common keys include 'selected' (list of selected securities) and 'weights' (dictionary of target weights)

2. **perm**: Permanent data that persists across updates
   - Used for storing information that should be preserved across time

Sources: [docs/source/algos.rst:37-49](), [bt/algos.py]()

## Algorithm Categories

Bt includes several categories of pre-built algorithms to handle different aspects of strategy creation:

### Timing Algorithms

Control when strategy operations occur based on dates or other timing conditions.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `RunDaily` | Execute daily | Returns True on day change |
| `RunWeekly` | Execute weekly | Returns True on week change |
| `RunMonthly` | Execute monthly | Returns True on month change |
| `RunQuarterly` | Execute quarterly | Returns True on quarter change |
| `RunYearly` | Execute yearly | Returns True on year change |
| `RunOnDate` | Run on specific dates | Returns True on specified dates |
| `RunAfterDate` | Run after a date | Returns True after specified date |
| `RunIfOutOfBounds` | Run if weights deviate | Returns True if weights deviate beyond tolerance |

Sources: [bt/algos.py:133-417](), [tests/test_algos.py:134-342]()

### Selection Algorithms

Determine which securities from the universe to include in the portfolio.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `SelectAll` | Select all securities | Sets temp['selected'] with all securities |
| `SelectThese` | Select specific securities | Sets temp['selected'] with specified tickers |
| `SelectWhere` | Conditional selection | Selects securities based on a boolean mask |
| `SelectN` | Select top/bottom N | Selects N securities based on a stat ranking |
| `SelectMomentum` | Momentum-based selection | Selects securities with highest momentum |
| `SelectHasData` | Data availability filter | Selects securities with sufficient data |
| `SelectRegex` | Pattern-based selection | Selects securities matching regex pattern |

Sources: [bt/algos.py:459-833](), [tests/test_algos.py:647-977]()

### Weighting Algorithms

Assign weights to selected securities.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `WeighEqually` | Equal weight | Assigns equal weights to all selected securities |
| `WeighSpecified` | Explicit weights | Assigns specified weights to securities |
| `WeighTarget` | Target weight | Sets weights based on a target weight dataframe |
| `WeighInvVol` | Inverse volatility | Weights inversely proportional to volatility |
| `WeighERC` | Equal risk contribution | Weights based on risk contribution |
| `WeighMeanVar` | Mean-variance optimization | Weights based on mean-variance optimization |
| `ScaleWeights` | Scale weights | Multiplies all weights by a factor |

Sources: [bt/algos.py:955-1193](), [tests/test_algos.py:1071-1298]()

### Rebalancing Algorithms

Execute portfolio adjustments based on target weights.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `Rebalance` | Standard rebalance | Adjusts positions to match target weights |
| `RebalanceOverTime` | Gradual rebalance | Spreads rebalancing over multiple periods |

Sources: [bt/algos.py:1584-1892](), [tests/test_algos.py:426-605]()

```mermaid
flowchart TD
    subgraph "Algorithm Execution Flow"
        Timing["Timing Algorithms\n(RunMonthly, RunQuarterly, etc.)"]
        Selection["Selection Algorithms\n(SelectAll, SelectN, etc.)"]
        Weighting["Weighting Algorithms\n(WeighEqually, WeighInvVol, etc.)"]
        Execution["Execution Algorithms\n(Rebalance)"]
        
        Timing --> |"Returns True\nwhen time to run"| Selection
        Selection --> |"Sets selected\nsecurities"| Weighting
        Weighting --> |"Sets security\nweights"| Execution
        Execution -->|"Adjusts\npositions"| End["End Cycle"]
    end
    
    subgraph "Temporary Data"
        Selection -.-> |"Sets"| tempSelected["temp['selected']"]
        tempSelected -.-> |"Used by"| Weighting
        Weighting -.-> |"Sets"| tempWeights["temp['weights']"]
        tempWeights -.-> |"Used by"| Execution
    end
```

Sources: [docs/source/algos.rst:50-75](), [bt/algos.py]()

## Implementation Patterns

Algorithms in bt can be implemented in two ways:

### Class-Based Implementation (Stateful)

Used when the algorithm needs to maintain state across multiple calls:

```python
class MyAlgo(bt.Algo):
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2
        
    def __call__(self, target):
        # Algorithm logic here
        # Access target.temp, target.perm
        return True  # or False
```

### Function-Based Implementation (Stateless)

Used for simple algorithms that don't need to maintain state:

```python
def SimpleAlgo(target):
    # Algorithm logic here
    return True  # or False
```

Sources: [docs/source/algos.rst:104-132]()

## Advanced Algorithm Usage

### Branching with Or Algo

The `Or` algo allows for conditional branching in strategy logic:

```python
# Create a strategy that rebalances either monthly or when weights deviate by more than 10%
strategy = bt.Strategy('s', [
    bt.algos.Or([
        bt.algos.RunMonthly(),
        bt.algos.RunIfOutOfBounds(0.1)
    ]),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

The above creates a strategy that will rebalance when either it's a new month OR when security weights deviate by more than 10% from their targets.

Sources: [docs/source/algos.rst:192-230]()

### Custom Algorithm Development

When creating custom algorithms:

1. Clearly define what the algorithm does
2. Document what keys it sets and requires in the strategy's temp and perm dictionaries
3. Ensure reusability across different backtests
4. Follow the single responsibility principle

Example of a well-documented custom algo:

```python
class SelectTopN(bt.Algo):
    """
    Selects the top N securities based on a metric.
    
    Args:
        n (int): Number of securities to select
        metric (str): The metric to rank by
        
    Sets:
        selected: List of selected securities
        
    Requires:
        None
    """
    def __init__(self, n, metric):
        self.n = n
        self.metric = metric
        
    def __call__(self, target):
        # Logic to select top N securities
        target.temp['selected'] = [...] # Selected securities
        return True
```

Sources: [docs/source/algos.rst:136-173](), [bt/algos.py:594-647]()

### Debugging Algorithms

Several utility algos are available for debugging:

| Algorithm | Purpose |
|-----------|---------|
| `Debug` | Sets a breakpoint for interactive debugging |
| `PrintDate` | Prints the current date |
| `PrintInfo` | Prints formatted information about the strategy |
| `PrintTempData` | Prints the contents of the temp dictionary |

Sources: [bt/algos.py:27-103](), [docs/source/algos.rst:180-190]()

## Real-World Example: Complete Algorithm Stack

Below is a diagram showing how a typical momentum strategy might be implemented using bt's algorithm system:

```mermaid
flowchart TD
    Start["Strategy Start"] --> RunMonthly["RunMonthly\n(Execute once per month)"]
    RunMonthly --> SelectAll["SelectAll\n(Consider all securities)"]
    SelectAll --> StatReturn["StatTotalReturn\n(Calculate return over lookback period)"]
    StatReturn --> SelectN["SelectN\n(Select top 5 by return)"]
    SelectN --> WeighEqually["WeighEqually\n(Equal weight selected securities)"]
    WeighEqually --> Rebalance["Rebalance\n(Adjust positions to match weights)"]
    
    subgraph "temp Dictionary Flow"
        AllSecurities["All Securities in Universe"] -.-> |"set by SelectAll"| Selected1["temp['selected']"]
        Selected1 -.-> |"used by"| StatReturn
        ReturnMetric["Return Metrics"] -.-> |"set by StatReturn"| Stats["temp['stat']"]
        Stats -.-> |"used by"| SelectN
        TopSecurities["Top Performing Securities"] -.-> |"set by SelectN"| Selected2["temp['selected']"]
        Selected2 -.-> |"used by"| WeighEqually
        TargetWeights["Target Security Weights"] -.-> |"set by WeighEqually"| Weights["temp['weights']"]
        Weights -.-> |"used by"| Rebalance
    end
```

Sources: [bt/algos.py](), [docs/source/algos.rst:50-75]()

This system of modular algorithms provides an extensible framework for creating complex trading strategies while maintaining clean separation of concerns and promoting code reuse.

---

