<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/__init__.py](bt/__init__.py)
- [bt/core.py](bt/core.py)
- [setup.py](setup.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document describes the fundamental architecture of the bt backtesting framework, focusing on the core building blocks and their relationships. It provides the conceptual foundation necessary to understand how bt organizes and processes data to simulate trading strategies. For information about specific algorithms used within strategies, see [Algorithms](#4), and for details on running backtests, see [Backtesting Engine](#5).

## Hierarchical Tree Design

The bt framework is built around a hierarchical tree structure where every component is a node in the tree. This tree-based design enables modeling complex investment strategies with clear relationships between components.

### Tree Structure Diagram

```mermaid
graph TD
    S["Root Strategy"] --> S1["Child Strategy 1"]
    S --> S2["Child Strategy 2"]
    S --> A["Security A"]
    
    S1 --> B["Security B"]
    S1 --> C["Security C"]
    
    S2 --> S3["Nested Strategy"]
    S2 --> D["Security D"]
    
    S3 --> E["Security E"]
```

In this design:
- Strategies can contain other strategies or securities as children
- Securities are leaf nodes (no children)
- Capital flows from parent to children
- Values and weights propagate up the tree
- Updates flow down the tree

This structure allows for sophisticated strategy composition where strategies can manage other strategies, creating a natural hierarchy for capital allocation.

Sources: [bt/core.py:24-303](), [tests/test_core.py:17-137]()

## Core Classes

The framework is built around three fundamental classes that form the backbone of the system:

### Core Class Hierarchy

```mermaid
classDiagram
    Node <|-- StrategyBase
    Node <|-- SecurityBase
    StrategyBase <|-- Strategy
    StrategyBase <|-- FixedIncomeStrategy
    SecurityBase <|-- Security
    SecurityBase <|-- FixedIncomeSecurity
    
    class Node {
        +name: str
        +parent: Node
        +root: Node
        +children: dict
        +now: datetime
        +stale: bool
        +price: float
        +value: float
        +weight: float
        +setup(universe)
        +update(date, data)
    }
    
    class StrategyBase {
        +capital: float
        +universe: DataFrame
        +securities: list
        +adjust(amount)
        +allocate(amount, child)
        +rebalance(weight, child)
        +close(child)
        +flatten()
        +run()
    }
    
    class SecurityBase {
        +position: float
        +multiplier: float
        +prices: TimeSeries
        +outlays: TimeSeries
    }
```

### Node Base Class

The `Node` class ([bt/core.py:24-318]()) is the fundamental building block that provides:
- Tree structure management (parent/child relationships)
- Common properties (price, value, weight)
- Update mechanism with stale flag tracking

Key attributes:
- `name`: Identifier for the node
- `parent`: Reference to parent node
- `children`: Dictionary of child nodes
- `root`: Reference to the topmost node in the tree
- `stale`: Flag indicating if values need updating

### StrategyBase Class

The `StrategyBase` class ([bt/core.py:320-1065]()) inherits from `Node` and represents trading strategies:
- Manages capital allocation to children
- Maintains a data universe for analysis
- Tracks performance metrics over time

Key methods:
- `allocate(amount, child)`: Allocate capital to a child
- `adjust(amount)`: Add or remove capital
- `rebalance(weight, child)`: Set a child to a specific weight
- `close(child)`: Close a child position
- `flatten()`: Close all positions
- `run()`: Execute strategy logic (on each date)

### SecurityBase Class

The `SecurityBase` class ([bt/core.py:1125-1319]()) represents tradable instruments:
- Tracks positions and their valuation
- Manages price data
- Records transaction history

Key attributes:
- `position`: Current holding quantity
- `multiplier`: Contract multiplier (for derivatives)
- `price`: Current price
- `value`: Current position value (price × position × multiplier)

Sources: [bt/core.py:24-1319](), [tests/test_core.py:17-386]()

## Data Flow and Update Mechanism

The bt framework uses a lazy update mechanism to efficiently propagate changes through the tree structure.

### Update Sequence

```mermaid
sequenceDiagram
    participant Root as Root Strategy
    participant ChildStrat as Child Strategy
    participant ChildSec as Child Security
    
    Root->>Root: update(date)
    Root->>ChildStrat: update(date)
    ChildStrat->>ChildSec: update(date)
    
    ChildSec-->>ChildStrat: return updated values
    ChildStrat-->>Root: return updated values
    
    Note over Root,ChildSec: Values flow up the tree
    Note over Root,ChildSec: Weights are recalculated
```

When a node's properties are accessed, the system checks if the root is stale:

```mermaid
sequenceDiagram
    participant User
    participant Node
    participant Root
    
    User->>Node: access value/price/weight
    Node->>Root: check root.stale
    
    alt Root is stale
        Root->>Root: update(now)
        Note over Root: Recursively updates all nodes
        Root-->>Node: Stale flag cleared
    end
    
    Node-->>User: return current value
```

This mechanism ensures:
1. Values are always current when accessed
2. Updates only happen when necessary
3. Multiple changes can be batched before triggering an update

Sources: [bt/core.py:667-831](), [tests/test_core.py:324-386]()

## Capital Allocation

The allocation of capital is a central concept in bt and follows the tree structure:

### Capital Flow

```mermaid
flowchart TD
    Root["Root Strategy (capital=1000)"]
    ChildA["Strategy A (weight=0.6)"]
    ChildB["Strategy B (weight=0.4)"]
    SecA1["Security A1 (weight=0.5)"]
    SecA2["Security A2 (weight=0.5)"]
    SecB1["Security B1 (weight=1.0)"]
    
    Root -- "allocate(600)" --> ChildA
    Root -- "allocate(400)" --> ChildB
    
    ChildA -- "allocate(300)" --> SecA1
    ChildA -- "allocate(300)" --> SecA2
    
    ChildB -- "allocate(400)" --> SecB1
```

The framework provides multiple ways to allocate capital:

1. **Direct Allocation**: `strategy.allocate(amount, "child_name")`
   - Explicitly allocates a specific amount to a child

2. **Rebalancing**: `strategy.rebalance(weight, "child_name")`
   - Adjusts positions to achieve a target weight
   - Weight is relative to the strategy's total value

3. **Proportional Allocation**: `strategy.allocate(amount)`
   - Distributes capital proportionally to existing child weights

4. **Position Closing**: `strategy.close("child_name")` or `strategy.flatten()`
   - Closes specific or all positions

Each allocation generates transaction activity that flows through to performance metrics.

Sources: [bt/core.py:832-1041](), [tests/test_core.py:390-605](), [tests/test_core.py:711-1882]()

## Strategy Execution Workflow

The execution of a strategy follows a consistent pattern directed by the backtest engine:

### Strategy Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    participant Security
    
    User->>Backtest: create(strategy, data)
    User->>Backtest: run()
    
    loop For each date in data
        Backtest->>Strategy: update(date)
        Strategy->>Security: update(date)
        Security-->>Strategy: return updated values
        
        Backtest->>Strategy: run()
        
        alt Strategy Logic
            Strategy->>Strategy: analyze universe
            Strategy->>Strategy: make decisions
            Strategy->>Security: allocate/rebalance
        end
    end
    
    Backtest->>User: return Result
```

This workflow represents the core execution model:

1. The backtest engine iterates through each date
2. It calls `update()` on the strategy tree to refresh state
3. It then calls `run()` on the strategy to execute logic
4. The strategy makes decisions and adjusts positions
5. The cycle repeats for each date

Strategy logic is typically implemented by:
- Overriding the `run()` method with custom code
- Using a series of algorithm objects (see [Algorithms](#4))
- Composing multiple sub-strategies in a tree

Sources: [bt/core.py:1043-1049](), [tests/test_backtest.py:64-80](), [tests/test_core.py:766-1016]()

## Performance Tracking

The framework automatically tracks key performance metrics for each node in the tree:

### Performance Metrics Data Structure

```mermaid
classDiagram
    Node -- TimeSeries : prices
    Node -- TimeSeries : values
    Node -- TimeSeries : weights
    StrategyBase -- TimeSeries : cash
    StrategyBase -- TimeSeries : flows
    StrategyBase -- TimeSeries : fees
    StrategyBase -- DataFrame : universe
    SecurityBase -- TimeSeries : positions
    SecurityBase -- TimeSeries : outlays
    
    class TimeSeries {
        +index: DatetimeIndex
        +values: array
    }
    
    class DataFrame {
        +index: DatetimeIndex
        +columns: array
        +values: array
    }
```

These metrics provide a complete history of the strategy's performance:

- **Price Series**: Performance index normalized to starting value
- **Value Series**: Absolute value of positions over time
- **Weight Series**: Relative weight in parent over time
- **Positions**: Quantity held in each security
- **Cash**: Unallocated capital in strategies
- **Fees**: Transaction costs incurred
- **Flows**: Capital additions/withdrawals

These time series are accessible as properties on the respective nodes (e.g., `strategy.prices`, `security.positions`) and form the basis of performance analysis in the Result object.

Sources: [bt/core.py:406-466](), [tests/test_core.py:1452-1521]()

## Fixed Income Support

The bt framework includes specialized classes for fixed income strategies:

- `FixedIncomeStrategy`: Uses notional weighting instead of market value weighting
- `FixedIncomeSecurity`: Base class for fixed income instruments
- `CouponPayingSecurity`: Handles periodic income payments

These classes enable more accurate modeling of bond portfolios, interest rate swaps, and other fixed income instruments.

Key differences in fixed income strategies:
- Positions are tracked in notional terms
- Returns are calculated using absolute changes (additive) rather than percentage changes
- Coupon payments are automatically handled

Sources: [bt/core.py:560-563](), [tests/test_backtest.py:155-237]()

## Performance Considerations

The bt framework includes several optimizations to improve performance:

1. **Lazy Updates**: Only recalculates values when necessary
2. **Lazy Child Creation**: Securities can be created on-demand with `lazy_add=True`
3. **Selective Position Tracking**: Inactive securities aren't updated on each step

These optimizations allow the framework to efficiently handle strategies with large universes.

Source: [tests/bench.py:10-87]()

This page provides an overview of the core architecture of bt. For more details on specific components, refer to [Node System](#3.1), [Strategy Classes](#3.2), and [Security Classes](#3.3).

---

