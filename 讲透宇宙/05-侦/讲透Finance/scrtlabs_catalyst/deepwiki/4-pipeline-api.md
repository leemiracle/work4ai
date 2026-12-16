<!-- source: DeepWiki mcp.deepwiki.com · repo scrtlabs/catalyst · page 4 Pipeline API · fetched 2026-11-12 -->

# Pipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/base.py](tests/pipeline/base.py)
- [tests/pipeline/test_engine.py](tests/pipeline/test_engine.py)
- [tests/pipeline/test_factor.py](tests/pipeline/test_factor.py)
- [tests/pipeline/test_filter.py](tests/pipeline/test_filter.py)
- [tests/pipeline/test_frameload.py](tests/pipeline/test_frameload.py)
- [tests/pipeline/test_numerical_expression.py](tests/pipeline/test_numerical_expression.py)
- [tests/pipeline/test_pipeline_algo.py](tests/pipeline/test_pipeline_algo.py)
- [tests/pipeline/test_term.py](tests/pipeline/test_term.py)

</details>



The Pipeline API is a powerful component of Catalyst that enables algorithmic traders to define, compose, and execute computational pipelines on financial data. This API allows for factor-based investing strategies by providing a framework to compute time-series data, technical indicators, and custom factors for assets in a computationally efficient manner. For information about how Pipeline integrates with the Core Trading Algorithm Framework, see [Trading Algorithm Framework](#2.1).

## Overview

Pipeline API solves several key challenges in algorithmic trading:

1. **Data computation for multiple assets**: Calculate metrics for many assets simultaneously
2. **Time-aligned operations**: Ensure calculations reference the proper time windows
3. **Efficient execution**: Only calculate needed values and reuse intermediary results
4. **Factor composition**: Combine factors with logical and mathematical operations

```mermaid
flowchart TB
    subgraph "Pipeline Definition"
        Pipeline["Pipeline"]
        Factor["Factor"]
        Filter["Filter"]
        Classifier["Classifier"]
        Term["Term (Base class)"]
    end

    subgraph "Pipeline Execution"
        SimplePipelineEngine["SimplePipelineEngine"]
        ExecutionPlan["ExecutionPlan"]
        DataLoader["DataLoaders"]
    end

    subgraph "Integration"
        attach_pipeline["attach_pipeline()"]
        pipeline_output["pipeline_output()"]
        Algorithm["Trading Algorithm"]
    end

    Term --> Factor
    Term --> Filter
    Term --> Classifier

    Factor --> Pipeline
    Filter --> Pipeline
    Classifier --> Pipeline

    Pipeline --> ExecutionPlan
    ExecutionPlan --> SimplePipelineEngine
    DataLoader --> SimplePipelineEngine
    
    Algorithm -- "Calls" --> attach_pipeline
    attach_pipeline -- "Registers" --> Pipeline
    Algorithm -- "Calls" --> pipeline_output
    pipeline_output -- "Returns results from" --> SimplePipelineEngine
```

Sources: 
- `tests/pipeline/test_engine.py`
- `tests/pipeline/test_factor.py`
- `tests/pipeline/test_filter.py`

## Core Concepts

### Terms

The Pipeline API is built around the concept of "Terms," which represent computational operations. There are three main types of terms:

| Term Type | Purpose | Return Type | Examples |
|-----------|---------|-------------|----------|
| Factor | Computes numerical data | Float (usually) | Moving averages, volatility, returns |
| Filter | Computes boolean values | Boolean | Price thresholds, top/bottom rankers |
| Classifier | Computes categorical data | Integer/Categorical | Industry sectors, market cap categories |

All terms share common attributes:
- `inputs`: The source terms required for computation
- `window_length`: How many periods of history required for computation
- `dtype`: The data type of the computed result

Sources:
- `tests/pipeline/test_term.py:55-120`
- `tests/pipeline/test_factor.py:57-92`
- `tests/pipeline/test_filter.py:75-97`

### Factors

Factors are the most common term type, computing numerical values for each asset at each point in time. Factors can be composed through mathematical operations, transformations, and windowed computations.

```mermaid
flowchart TD
    subgraph "Factor Types"
        CustomFactor["CustomFactor (user-defined)"]
        BuiltinFactors["Built-in Factors"]
    end

    subgraph "BuiltinFactors"
        SMA["SimpleMovingAverage"]
        VWAP["VWAP"]
        Returns["Returns"]
        RSI["RSI"]
    end

    subgraph "Operations"
        MathOps["Mathematical Operations (+, -, *, /, etc.)"]
        Rank["rank() - transform values to ranks"]
        Demean["demean() - subtract mean from values"]
        Zscore["zscore() - standardize values"]
        Window["window operations (rolling windows)"]
    end

    Factor --> CustomFactor
    Factor --> BuiltinFactors
    Factor --> Operations

    MathOps -- "Returns" --> Factor
    Rank -- "Returns" --> Factor
    Demean -- "Returns" --> Factor
    Zscore -- "Returns" --> Factor
    Window -- "Returns" --> Factor
```

Sources:
- `tests/pipeline/test_factor.py:94-250`
- `tests/pipeline/test_factor.py:532-573`
- `tests/pipeline/test_engine.py:91-118`

### Custom Factors

Custom factors allow you to define your own computations on windowed data:

```python
class RollingSumDifference(CustomFactor):
    window_length = 3
    inputs = [USEquityPricing.open, USEquityPricing.close]

    def compute(self, today, assets, out, open, close):
        out[:] = (open - close).sum(axis=0)
```

The `compute` method is where you define your computation, and it receives:
- `today`: The date of computation
- `assets`: The assets being processed
- `out`: The output array to fill with results
- Additional parameters for each input

Sources:
- `tests/pipeline/test_engine.py:91-96`
- `tests/pipeline/test_engine.py:109-118`

### Filters

Filters produce boolean values that can be used to screen assets or as conditions in a pipeline:

```mermaid
flowchart TD
    subgraph "Filter Creation Methods"
        Comparison["Comparisons (>, <, ==, etc.)"]
        TopBottom["top(), bottom() - rank-based selection"]
        PercentileRange["percentile_between() - select by percentile"]
        Boolean["Boolean operations (and, or, not)"]
        Custom["CustomFilter - user-defined"]
    end

    subgraph "Built-in Filters"
        All["All - true if all inputs are true"]
        Any["Any - true if any inputs are true"]
        AtLeastN["AtLeastN - true if at least N inputs true"]
    end

    Filter --> Comparison
    Filter --> TopBottom
    Filter --> PercentileRange
    Filter --> Boolean
    Filter --> Custom
    Filter --> Built-in
```

Sources:
- `tests/pipeline/test_filter.py:128-177`
- `tests/pipeline/test_filter.py:386-593`

### Classifiers

Classifiers group assets into categories, returning an integer or categorical value for each asset:

- Can be used for groupby operations in Factor methods like `rank`, `demean`, etc.
- Allow for comparisons within groups

Sources:
- `tests/pipeline/test_factor.py:333-432`

## Building Pipelines

A Pipeline object is a container for the terms you want to compute. Here's how to create and use a pipeline:

```python
# Define the pipeline
pipeline = Pipeline()

# Add factors and filters
pipeline.add(SomeFactorClass(), 'factor_name')
pipeline.add(SomeFilterClass(), 'filter_name')

# Add a screen (assets that don't pass will be excluded)
pipeline.set_screen(SomeFilterClass())
```

### Executing Pipelines in Algorithms

Pipelines are attached to algorithms using the `attach_pipeline` function and results are retrieved using `pipeline_output`:

```python
def initialize(context):
    # Create and attach the pipeline
    my_pipe = attach_pipeline(Pipeline(), 'my_pipeline')
    
    # Add factors to the pipeline
    my_pipe.add(SomeFactor(), 'some_factor')

def before_trading_start(context, data):
    # Get the pipeline results
    results = pipeline_output('my_pipeline')
    
    # Use the results for trading decisions
    # results is a pandas DataFrame with assets as index
```

Sources:
- `tests/pipeline/test_pipeline_algo.py:166-324`

## Pipeline Execution Architecture

The Pipeline execution system handles dependency resolution, data loading, and efficient computation:

```mermaid
flowchart TD
    subgraph "Pipeline Execution Flow"
        direction TB
        PipelineObject["Pipeline Object"]
        ExecutionPlan["ExecutionPlan (builds dependency graph)"]
        DataLoaders["Data Loaders (acquire raw data)"]
        TermComputation["Term Computation"]
        Results["Pipeline Results (DataFrame)"]
    end

    subgraph "Engine Components"
        SimplePipelineEngine["SimplePipelineEngine"]
        Workspace["Workspace (holds intermediate results)"]
        Graph["Dependency Graph"]
    end

    PipelineObject --> |"1. Create"| ExecutionPlan
    ExecutionPlan --> |"2. Build graph"| Graph
    Graph --> |"3. Determine execution order"| SimplePipelineEngine
    DataLoaders --> |"4. Load required data"| Workspace
    SimplePipelineEngine --> |"5. Compute terms in order"| TermComputation
    Workspace --> |"Stores computed values"| TermComputation
    TermComputation --> |"6. Returns final results"| Results
```

The execution follows these steps:
1. Create an execution plan from the pipeline
2. Build a directed graph of term dependencies
3. Topologically sort the graph to determine execution order
4. For each term, compute results using inputs from the workspace
5. Return a DataFrame with the final results

Sources:
- `tests/pipeline/test_engine.py:152-262`
- `tests/pipeline/base.py:76-139`

## Data Loading

Pipeline computations require input data, which is provided by data loaders:

```mermaid
flowchart LR
    subgraph "Data Sources"
        CSV["CSV Files"]
        Database["Database"]
        LiveData["Real-time Data"]
        CustomData["Custom Data Source"]
    end

    subgraph "Data Loaders"
        DataFrameLoader["DataFrameLoader"]
        USEquityPricingLoader["USEquityPricingLoader"]
        PrecomputedLoader["PrecomputedLoader"]
        CustomLoader["CustomLoader"]
    end

    subgraph "Pipeline Components"
        Columns["Pipeline Columns"]
        Engine["SimplePipelineEngine"]
    end

    CSV --> DataFrameLoader
    Database --> USEquityPricingLoader
    LiveData --> CustomLoader
    CustomData --> PrecomputedLoader

    DataFrameLoader --> Engine
    USEquityPricingLoader --> Engine
    PrecomputedLoader --> Engine
    CustomLoader --> Engine

    Engine -- "Loads data for" --> Columns
```

Sources:
- `tests/pipeline/test_frameload.py:50-244`
- `tests/pipeline/test_engine.py:152-199`

## Mathematical Operations and Expressions

Factors can be combined using standard mathematical operations to create complex expressions:

```python
# Create a complex expression using basic operations
complex_factor = (factor1 + factor2) * factor3 - 2

# Numerical functions (sin, exp, log, etc.)
log_factor = factor1.log()
exp_factor = factor2.exp()

# Ranking and normalization
ranked = factor1.rank()
normalized = factor2.zscore()
```

The expressions are compiled into efficient NumExpr operations for performance.

Sources:
- `tests/pipeline/test_numerical_expression.py:100-251`
- `tests/pipeline/test_numerical_expression.py:397-457`

## Best Practices

1. **Reuse factors** when possible to avoid redundant computations
2. **Use appropriate window lengths** - longer windows require more memory
3. **Apply screens efficiently** - set a screen once instead of filtering results later
4. **Prefer built-in operations** over custom factors when possible
5. **Use groupby operations** to compare assets within sectors or categories

## Example Pipeline

Here's an example of a complete pipeline that selects assets based on momentum and value metrics:

```python
def make_pipeline():
    # Create base factors
    close = USEquityPricing.close.latest
    returns = Returns(window_length=20)
    
    # Create more complex factors
    momentum = returns.rank(ascending=False)
    value = (1 / close).rank(ascending=False)
    
    # Combine factors
    combined_score = momentum + value
    
    # Create a filter for top assets
    top_combined = combined_score.top(50)
    
    # Create the pipeline
    pipe = Pipeline()
    pipe.add(momentum, 'momentum')
    pipe.add(value, 'value')
    pipe.add(combined_score, 'combined_score')
    
    # Screen for only the top assets
    pipe.set_screen(top_combined)
    
    return pipe
```

Sources:
- `tests/pipeline/test_engine.py:414-427`
- `tests/pipeline/test_pipeline_algo.py:483-547`

---

This documentation provides a comprehensive overview of the Pipeline API in Catalyst, explaining its core concepts, components, and usage patterns for algorithmic trading. The Pipeline API offers a powerful way to define, compose, and execute computations on financial data, enabling sophisticated factor-based investing strategies.

---

