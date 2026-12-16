<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 10 Splitting · fetched 2026-11-19 -->

# Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/split.rst](docs/source/api_reference/split.rst)
- [sktime/split/__init__.py](sktime/split/__init__.py)
- [sktime/split/compose/__init__.py](sktime/split/compose/__init__.py)
- [sktime/split/compose/_repeat.py](sktime/split/compose/_repeat.py)
- [sktime/split/compose/_sync_to_longest.py](sktime/split/compose/_sync_to_longest.py)
- [sktime/split/tests/test_sync_to_longest.py](sktime/split/tests/test_sync_to_longest.py)

</details>



The `sktime.split` module provides a comprehensive suite of algorithms for temporal and instance-based data splitting [docs/source/api_reference/split.rst:7-7](). These utilities are essential for time series cross-validation, model evaluation (backtesting), and hyperparameter tuning.

Unlike standard cross-validation in `scikit-learn`, `sktime` splitters respect the temporal ordering of data to prevent leakage from the future into the past.

### High-Level Architecture

The splitting framework is built on a unified interface where every splitter inherits from `BaseSplitter`. Splitters are categorized primarily by their `split_type` tag:
- **Temporal Splitters**: Split a single or multiple time series by temporal order (tag `"split_type"="temporal"`) [docs/source/api_reference/split.rst:40-42]().
- **Instance Splitters**: Split panels or hierarchical series by the instance identifier, keeping entire series together in train or test sets (tag `"split_type"="instance"`) [docs/source/api_reference/split.rst:91-94]().

#### Splitter Interface Mapping
The following diagram maps natural language splitting concepts to the primary code entities within the `sktime.split` module.

**Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cross Validation Strategy"]
        B["Train/Test Split"]
        C["Sliding Window"]
        D["Expanding Window"]
        E["Repeating Splits"]
        F["Synchronizing Panel Splits"]
    end

    subgraph "Code Entity Space"
        A1["BaseSplitter"]
        B1["temporal_train_test_split"]
        C1["SlidingWindowSplitter"]
        D1["ExpandingWindowSplitter"]
        E1["Repeat"]
        F1["SyncToLongest"]
        G1["_split() / _split_loc()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    A1 -. "defines interface" .-> G1
    B1 -. "utility function" .-> A1
    E1 -. "composes" .-> A1
    F1 -. "composes" .-> A1
```
Sources: [sktime/split/base/_base.py](), [sktime/split/temporal_train_test_split.py:20-27](), [sktime/split/slidingwindow.py:25-25](), [sktime/split/expandingwindow.py](), [sktime/split/compose/_repeat.py:11-12](), [sktime/split/compose/_sync_to_longest.py:18-19]()

---

## Splitter Interface and Base Classes
All splitters follow the `BaseSplitter` interface, which provides standardized methods for generating indices. The core logic is implemented in private methods `_split` (for positional `iloc` indices) and `_split_loc` (for label-based `loc` indices) [sktime/split/base/_base.py]().

Key methods include:
- `split(y)`: Generates pairs of `(train_indices, test_indices)` as numpy arrays [sktime/split/base/_base.py]().
- `split_series(y)`: Generates pairs of `(y_train, y_test)` as data containers [sktime/split/base/_base.py]().
- `get_n_splits(y)`: Returns the number of folds for a given series [sktime/split/base/_base.py]().

The `temporal_train_test_split` function [sktime/split/temporal_train_test_split.py:35-38]() provides a quick utility for splitting a single time series into training and test folds.

For a deep dive into the base class logic and utility functions like `temporal_train_test_split`, see **[Splitter Interface and Base Classes](#10.1)**.

Sources: [sktime/split/base/_base.py](), [sktime/split/temporal_train_test_split.py:35-38]()

---

## Splitter Implementations
`sktime` includes a wide variety of concrete implementations to handle different temporal validation scenarios.

### Window-Based Splitters
These splitters use windows defined by a `window_length` and a `step_length`.
- **SlidingWindowSplitter**: Moves a fixed-length training window across the series [sktime/split/slidingwindow.py]().
- **ExpandingWindowSplitter**: Starts with an initial window and expands the training set in each fold [sktime/split/expandingwindow.py]().
- **ExpandingSlidingWindowSplitter**: Combines aspects of both expanding and sliding windows [sktime/split/expandingslidingwindow.py]().

### Cutoff and Greedy Splitters
- **CutoffSplitter**: Splits data at user-defined manual cutoff points [sktime/split/cutoff.py]().
- **CutoffFhSplitter**: A variant of `CutoffSplitter` that also considers the forecasting horizon [sktime/split/cutoff.py]().
- **ExpandingGreedySplitter**: Successively cuts test folds off the end of the series based on a `test_size` [sktime/split/expandinggreedy.py]().
- **ExpandingCutoffSplitter**: Combines expanding windows with a specific starting cutoff point [sktime/split/expandingcutoff.py]().
- **SlidingGreedySplitter**: Similar to `ExpandingGreedySplitter` but with a sliding window [sktime/split/slidinggreedy.py]().

### Specialized Splitters
- **SameLocSplitter**: Replicates the `loc` (label-based) indices from a template series onto a new series [sktime/split/sameloc.py:18-23]().
- **SingleWindowSplitter**: Generates a single split based on a fixed window length [sktime/split/singlewindow.py]().
- **InstanceSplitter**: Splits Panel or Hierarchical data by the instance index, ensuring entire series are in either train or test sets [sktime/split/instance.py]().
- **ForecastingHorizonSplitter**: Splits based on a given forecasting horizon [sktime/split/fh.py]().
- **TestPlusTrainSplitter**: Creates a test set that includes both the test and train regions of another splitter [sktime/split/testplustrain.py]().

### Composition Splitters
The `sktime.split.compose` module provides splitters that combine other splitters to create more complex strategies [sktime/split/compose/__init__.py:1-1]().
- **Repeat**: Repeats the splits generated by an inner splitter a specified number of times, either element-wise or sequence-wise [sktime/split/compose/_repeat.py:11-12]().
- **SyncToLongest**: Wraps a temporal splitter to make it work with unequal-length panels, synchronizing cutoffs to the longest series [sktime/split/compose/_sync_to_longest.py:18-19]().

For detailed parameters and behavior of each implementation, see **[Splitter Implementations](#10.2)**.

#### Backtesting Logic Flow
The following diagram illustrates how a splitter interacts with data containers to produce folds for model evaluation.

**Backtesting Data Flow**
```mermaid
flowchart LR
    Data["y (pd.Series / pd.DataFrame)"] --> Splitter["BaseSplitter Implementation"]
    Splitter -- "split_series(y)" --> Fold1["Fold 1: (y_train, y_test)"]
    Splitter -- "split_series(y)" --> FoldN["Fold N: (y_train, y_test)"]
    
    Fold1 --> Eval["evaluate() / backtest"]
    FoldN --> Eval
```
Sources: [sktime/split/base/_base.py](), [docs/source/api_reference/split.rst:24-26](), [sktime/split/temporal_train_test_split.py:128-128]()

---

## Summary Table of Key Entities

| Entity | Type | Purpose |
| :--- | :--- | :--- |
| `BaseSplitter` | Base Class | Foundation for all splitting strategies in sktime. |
| `temporal_train_test_split` | Function | Quick utility for a single temporal split of `y` and `X`. |
| `SlidingWindowSplitter` | Class | Fixed-length training window that "slides" forward. |
| `ExpandingWindowSplitter` | Class | Training window that grows with each fold. |
| `SameLocSplitter` | Class | Compositional splitter to align splits across different series. |
| `InstanceSplitter` | Class | Splits Panel/Hierarchical data by instance ID rather than time. |
| `Repeat` | Class | Repeats the splits of an inner splitter. |
| `SyncToLongest` | Class | Adapts temporal splitters for unequal-length panels by synchronizing to the longest series. |

Sources: [sktime/split/__init__.py:3-21](), [sktime/split/temporal_train_test_split.py:35-38](), [sktime/split/sameloc.py:18-23](), [docs/source/api_reference/split.rst:91-94](), [sktime/split/compose/_repeat.py:11-12](), [sktime/split/compose/_sync_to_longest.py:18-19]()

---

