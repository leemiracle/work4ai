<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/zipline · page 3 Pipeline API · fetched 2026-11-12 -->

# Pipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/base.py](tests/pipeline/base.py)
- [tests/pipeline/test_engine.py](tests/pipeline/test_engine.py)
- [tests/pipeline/test_factor.py](tests/pipeline/test_factor.py)
- [tests/pipeline/test_filter.py](tests/pipeline/test_filter.py)
- [tests/pipeline/test_numerical_expression.py](tests/pipeline/test_numerical_expression.py)
- [tests/pipeline/test_pipeline_algo.py](tests/pipeline/test_pipeline_algo.py)
- [tests/pipeline/test_term.py](tests/pipeline/test_term.py)
- [zipline/lib/rank.pyx](zipline/lib/rank.pyx)
- [zipline/pipeline/classifiers/classifier.py](zipline/pipeline/classifiers/classifier.py)
- [zipline/pipeline/engine.py](zipline/pipeline/engine.py)
- [zipline/pipeline/expression.py](zipline/pipeline/expression.py)
- [zipline/pipeline/factors/basic.py](zipline/pipeline/factors/basic.py)
- [zipline/pipeline/factors/factor.py](zipline/pipeline/factors/factor.py)
- [zipline/pipeline/filters/__init__.py](zipline/pipeline/filters/__init__.py)
- [zipline/pipeline/filters/filter.py](zipline/pipeline/filters/filter.py)
- [zipline/pipeline/filters/smoothing.py](zipline/pipeline/filters/smoothing.py)
- [zipline/pipeline/graph.py](zipline/pipeline/graph.py)
- [zipline/pipeline/mixins.py](zipline/pipeline/mixins.py)
- [zipline/pipeline/term.py](zipline/pipeline/term.py)

</details>



The Pipeline API is a powerful component of Zipline that enables cross-sectional computations over large universes of securities. It provides a declarative, composable framework for expressing complex transformations on financial data, allowing users to create sophisticated screening, ranking, and signal generation systems. For information about how Pipeline integrates with trading algorithms, see [Core Architecture](#2).

## Core Components

The Pipeline API revolves around three primary types of computational terms:

```mermaid
graph TD
    Term["Term (Abstract Base Class)"] --> ComputableTerm["ComputableTerm"]
    Term --> LoadableTerm["LoadableTerm"]
    ComputableTerm --> Factor["Factor"]
    ComputableTerm --> Filter["Filter"]
    ComputableTerm --> Classifier["Classifier"]
    LoadableTerm --> BoundColumn["BoundColumn"]
    Factor --> CustomFactor["CustomFactor"]
    Filter --> CustomFilter["CustomFilter"]
    Classifier --> CustomClassifier["CustomClassifier"]
```

- **Factor**: Computes numerical values (floating point) like moving averages, z-scores, or any numeric transformation.
- **Filter**: Produces boolean values (True/False) for screening assets based on conditions.
- **Classifier**: Generates categorical values (strings or integers) for grouping assets.
- **Pipeline**: A collection of these terms to compute, with optional screening criteria.

Sources: [zipline/pipeline/term.py:51-394](), [zipline/pipeline/factors/factor.py:461-531](), [zipline/pipeline/filters/filter.py:138-209](), [zipline/pipeline/classifiers/classifier.py:51-64]()

### The Pipeline Object

The `Pipeline` class represents a collection of computational terms and serves as the main interface for defining what data to compute:

```mermaid
graph TD
    columns["columns (dict)"] --> Pipeline
    screen["screen (Filter)"] --> Pipeline
    domain["domain (Domain)"] --> Pipeline
    Pipeline --> execution["Pipeline Execution"]
    execution --> results["DataFrame Results"]
```

A pipeline consists of:
- **columns**: A dictionary mapping column names to terms (Factors, Filters, Classifiers)
- **screen**: An optional Filter determining which assets to include
- **domain**: Optional specification of the data universe (e.g., US_EQUITIES)

Sources: [zipline/pipeline/engine.py:230-289]()

## Execution Flow

The Pipeline API execution involves several key steps:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant Engine as SimplePipelineEngine
    participant Graph as TermGraph
    participant AssetFinder
    participant DataLoader
    
    User->>Pipeline: Create Pipeline(columns, screen)
    User->>Engine: run_pipeline(pipeline, start_date, end_date)
    Engine->>Pipeline: Convert to execution plan
    Pipeline->>Graph: Build dependency graph
    Engine->>AssetFinder: Get asset lifetimes
    Engine->>Engine: Populate initial workspace
    Engine->>Graph: Get execution order
    loop For each term in execution order
        Engine->>DataLoader: Load data if needed
        Engine->>Term: Compute term values
        Engine->>Engine: Update workspace
    end
    Engine->>User: Return results DataFrame
```

The execution proceeds through these phases:
1. **Domain Determination**: Establish which assets and dates to compute
2. **Graph Construction**: Build a dependency graph of all terms
3. **Asset Lifetimes**: Determine which assets exist on which dates
4. **Workspace Initialization**: Pre-compute certain values
5. **Execution Order**: Topologically sort terms for efficient computation
6. **Term Computation**: Calculate each term in the determined order
7. **Result Formatting**: Return a nicely formatted DataFrame with results

Sources: [zipline/pipeline/engine.py:395-452](), [zipline/pipeline/graph.py:26-101]()

## Factor API

Factors are the most versatile components in Pipeline, computing numerical values for each asset on each date.

### Operations and Composition

Factors support all standard arithmetic operations and comparisons:
- Arithmetic: `+`, `-`, `*`, `/`, etc.
- Comparisons: `>`, `<`, `==`, `!=`, etc. (produce Filters)
- Mathematical functions: `log()`, `exp()`, `sqrt()`, etc.

```mermaid
graph TD
    SMA5["SimpleMovingAverage(5)"] --> Sub["-"]
    SMA20["SimpleMovingAverage(20)"] --> Sub
    Sub --> Div["/"]
    SMA20 --> Div
    Div --> GT[">"]
    Num["0.05"] --> GT
    GT --> Screen["Pipeline.screen"]
```

This diagram shows how a factor computing percent difference between two moving averages becomes a screening condition when compared to a threshold.

Sources: [zipline/pipeline/factors/factor.py:140-242](), [zipline/pipeline/factors/factor.py:494-521]()

### Core Transformation Methods

| Method | Description |
|--------|-------------|
| `rank(method='ordinal')` | Compute the rank of each value relative to others |
| `zscore()` | Compute standardized values (subtract mean, divide by std) |
| `demean()` | Subtract the cross-sectional mean from each value |
| `winsorize(min_pct, max_pct)` | Clip extreme values to percentile boundaries |
| `top(N)` | Create a Filter for the top N assets by value |
| `bottom(N)` | Create a Filter for the bottom N assets by value |
| `percentile_between(min, max)` | Create a Filter for assets between percentiles |

All these methods accept optional `mask` and `groupby` parameters to operate on subsets of assets or within groups.

Sources: [zipline/pipeline/factors/factor.py:731-789](), [zipline/pipeline/factors/factor.py:664-729](), [zipline/pipeline/factors/factor.py:540-662](), [zipline/pipeline/factors/factor.py:990-1075]()

### Creating Custom Factors

Custom factors allow defining specialized computations:

```python
class RelativeStrength(CustomFactor):
    inputs = [USEquityPricing.close]
    window_length = 10
    
    def compute(self, today, assets, out, close):
        # Calculate relative strength ratio
        out[:] = close[-1] / close[0]
```

The `compute` method receives:
- `today`: The date being computed
- `assets`: The assets being computed
- `out`: Array to populate with results
- Additional parameters for each input

Sources: [zipline/pipeline/mixins.py:103-229](), [zipline/pipeline/factors/basic.py:38-58]()

## Filter API

Filters are boolean-valued terms primarily used for screening assets and constructing complex conditions.

### Logical Operations

Filters support logical operators:
- `&` (AND): Both conditions must be true
- `|` (OR): At least one condition must be true
- `~` (NOT): Inverts a condition

Sources: [zipline/pipeline/filters/filter.py:185-209]()

### Common Filter Types

| Filter | Description |
|--------|-------------|
| `NumExprFilter` | Filter from numeric expressions |
| `PercentileFilter` | Filter assets based on percentile values |
| `StaticAssets` | Filter for a specific set of assets |
| `AllPresent` | Filter for assets with complete data |
| `All` | Require condition true for all days in window |
| `Any` | Require condition true for any day in window |
| `AtLeastN` | Require condition true for at least N days |

Sources: [zipline/pipeline/filters/filter.py:322-348](), [zipline/pipeline/filters/filter.py:398-470](), [zipline/pipeline/filters/smoothing.py:10-51]()

## Classifier API

Classifiers produce categorical values that group assets into categories, useful for sector analysis, style categorization, and other grouping operations.

### Basic Operations

Classifiers support equality comparisons:
- `==` and `!=` (produce Filters)

String classifiers provide additional methods:
- `startswith(prefix)` 
- `endswith(suffix)`
- `has_substring(substring)`
- `matches(pattern)` (regex matching)

Sources: [zipline/pipeline/classifiers/classifier.py:68-204]()

### Creating Custom Classifiers

```python
class SectorClassifier(CustomClassifier):
    inputs = [DataSet.industry_code]
    window_length = 1
    
    def compute(self, today, assets, out, industry_codes):
        sector_map = {1: 'Tech', 2: 'Finance', 3: 'Healthcare'} 
        out[:] = np.vectorize(lambda x: sector_map.get(x, 'Other'))(industry_codes[-1])
```

Sources: [zipline/pipeline/classifiers/classifier.py:315-401]()

## Integration with Trading Algorithms

Using pipelines in trading algorithms:

```python
from zipline.api import attach_pipeline, pipeline_output

def initialize(context):
    pipe = Pipeline(
        columns={
            'sma10': SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=10),
            'sma30': SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=30)
        },
        screen=SimpleMovingAverage(inputs=[USEquityPricing.volume], window_length=5) > 1000000
    )
    attach_pipeline(pipe, 'my_pipeline')

def before_trading_start(context, data):
    results = pipeline_output('my_pipeline')
    # Use results for trading decisions
```

Sources: [tests/pipeline/test_pipeline_algo.py:289-338]()

## Pipeline Engine

The `SimplePipelineEngine` is responsible for executing pipelines. It handles data loading, dependency resolution, and computation management. The engine follows these key principles:

1. **Memoization**: Terms with identical parameters are computed only once
2. **Dependency Resolution**: Terms are computed in topological order based on dependencies
3. **Efficient Memory Management**: Data is released once no longer needed
4. **Chunked Execution**: Large date ranges can be processed in manageable chunks

```mermaid
graph TD
    SimpleEngine["SimplePipelineEngine"] --"Creates"--> ExecPlan["ExecutionPlan"]
    SimpleEngine --"Resolves"--> Domain["Domain"]
    SimpleEngine --"Computes"--> RootMask["AssetExists Mask"]
    SimpleEngine --"Manages"--> Workspace["Computation Workspace"]
    ExecPlan --"Orders"--> Terms["Term Execution Order"]
    Terms --"Reads/Writes"--> Workspace
    RootMask --"Filters"--> Results["Final Results"]
```

Sources: [zipline/pipeline/engine.py:230-289](), [zipline/pipeline/engine.py:395-452]()

## Performance Considerations

Building efficient pipelines:

1. **Reuse Terms**: Define terms once and reuse them rather than recreating identical terms
2. **Apply Screens Early**: Use screens to reduce the computation universe when possible
3. **Use Built-in Methods**: Built-in methods like `rank()` and `zscore()` are optimized
4. **Manage Window Lengths**: Shorter window lengths require less data and computation
5. **Use Chunked Execution**: For long date ranges, use `run_chunked_pipeline` to process in manageable chunks

Sources: [zipline/pipeline/engine.py:290-356](), [zipline/pipeline/term.py:102-164]()

## Common Examples

### Moving Average Crossover

```python
sma5 = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=5)
sma20 = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=20)

# Create crossover signal
crossover = (sma5 > sma20) & (sma5.shift(1) <= sma20.shift(1))

pipe = Pipeline(
    columns={
        'sma5': sma5,
        'sma20': sma20,
        'crossover': crossover
    },
    screen=crossover
)
```

### Multi-Factor Ranking

```python
# Value factor (lower is better)
pe_ratio = Fundamentals.pe_ratio.latest

# Quality factor (higher is better)
roe = Fundamentals.roe.latest

# Combine factors with z-scoring
combined_score = roe.zscore() - pe_ratio.zscore()

pipe = Pipeline(
    columns={'combined_score': combined_score},
    screen=combined_score.percentile_between(90, 100)  # Top 10%
)
```

Sources: [zipline/pipeline/factors/basic.py:99-114](), [zipline/pipeline/factors/basic.py:160-172]()

## Conclusion

The Pipeline API provides a powerful framework for conducting cross-sectional analysis on large universes of securities. By composing Factors, Filters, and Classifiers, researchers can build sophisticated screening, ranking, and signal generation systems with a clean, declarative syntax. The API handles the complexities of data loading, dependency resolution, and computation scheduling, allowing users to focus on research logic rather than implementation details.

Sources: [zipline/pipeline/engine.py:7-57]()

---

