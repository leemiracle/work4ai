<!-- source: DeepWiki mcp.deepwiki.com · repo pathwaycom/pathway · page 4 Advanced Data Processing · fetched 2026-11-19 -->

# Advanced Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)

</details>



This page covers Pathway's advanced data processing capabilities that extend beyond basic table operations. These features enable sophisticated data transformations, asynchronous processing, time-series analysis, and custom aggregations for both batch and streaming data.

For basic table operations, see [Table Operations](#2.3). For data ingestion and output, see [Data Connectors](#3).

## Advanced Processing Components Overview

Pathway's advanced processing capabilities are built around five core components that enable complex data processing patterns while maintaining consistency and performance in streaming environments.

### Core Advanced Processing Components

```mermaid
graph TD
    subgraph "Core Components"
        UDF["pw.udf / pw.apply"]
        AsyncTrans["pw.AsyncTransformer"]
        TimeSeries["pw.temporal / pw.windowby"]
        Index["pw.Index / pw.DataIndex"]
        Reducers["pw.reducers / pw.BaseCustomAccumulator"]
    end
    
    subgraph "Key Features"
        UDF --> CustomLogic["Custom Python Functions"]
        AsyncTrans --> AsyncOps["Non-blocking Table Operations"]
        TimeSeries --> TempOps["Windowing & Temporal Joins"]
        Index --> FastLookup["Fast Search & Retrieval"]
        Reducers --> CustomAgg["Custom Aggregation Logic"]
    end
    
    subgraph "Integration Layer"
        Tables["pw.Table Operations"]
        Schemas["pw.Schema Definitions"]
        Engine["Differential Dataflow Engine"]
    end
    
    CustomLogic --> Tables
    AsyncOps --> Tables
    TempOps --> Tables
    FastLookup --> Tables
    CustomAgg --> Tables
    
    Tables --> Engine
    Schemas --> Engine
```

Sources:
- examples/notebooks/tutorials/udf.ipynb
- examples/notebooks/tutorials/asynctransformer.ipynb
- examples/notebooks/tutorials/custom_reducers.ipynb
- examples/notebooks/tutorials/groupby_reduce_manual.ipynb

## User-Defined Functions (UDFs)

User-Defined Functions enable custom Python logic within Pathway's data processing pipeline. UDFs are implemented using the `@pw.udf` decorator and can be applied to table columns to produce new columns with custom transformations.

### UDF Implementation Patterns

```mermaid
graph TD
    subgraph "UDF Creation Methods"
        Decorator["@pw.udf decorator"]
        Apply["pw.apply / pw.apply_with_type"]
    end
    
    subgraph "UDF Features"
        TypeSupport["Type Annotations"]
        NoneHandling["propagate_none Parameter"]
        Caching["Cache Strategies"]
        Deterministic["deterministic Parameter"]
    end
    
    subgraph "Cache Strategies"
        DiskCache["pw.udfs.DiskCache"]
        MemoryCache["pw.udfs.InMemoryCache"]
    end
    
    Decorator --> TypeSupport
    Decorator --> NoneHandling
    Decorator --> Caching
    Decorator --> Deterministic
    
    Caching --> DiskCache
    Caching --> MemoryCache
    
    Apply --> TypeSupport
```

### Key UDF Configuration Options

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `return_type` | Specify output type when not annotated | `int`, `str`, `float` |
| `propagate_none` | Handle None values automatically | `True`, `False` |
| `deterministic` | Enable optimizations for pure functions | `True`, `False` |
| `cache_strategy` | Improve performance for expensive operations | `pw.udfs.InMemoryCache()` |

Sources:
- [examples/notebooks/tutorials/udf.ipynb:54-300]()
- [examples/notebooks/tutorials/udf.ipynb:422-475]()
- [examples/notebooks/tutorials/udf.ipynb:652-670]()

## Asynchronous Transformations

`pw.AsyncTransformer` provides table-level asynchronous processing capabilities, enabling non-blocking operations on entire tables. This is particularly valuable for I/O-bound operations, external API calls, and computations that require custom consistency control.

### AsyncTransformer Implementation Structure

```mermaid
graph TD
    subgraph "AsyncTransformer Components"
        BaseClass["pw.AsyncTransformer"]
        OutputSchema["output_schema Parameter"]
        InvokeMethod["async def invoke()"]
        WithOptions["with_options() Configuration"]
    end
    
    subgraph "Output Tables"
        Successful["transformer.successful"]
        Failed["transformer.failed"]
    end
    
    subgraph "Configuration Options"
        Capacity["capacity: Max Concurrent Ops"]
        Timeout["timeout: Operation Timeout"]
        RetryStrategy["retry_strategy: Failure Handling"]
        CacheStrategy["cache_strategy: Result Caching"]
        Instance["instance: Consistency Control"]
    end
    
    BaseClass --> OutputSchema
    BaseClass --> InvokeMethod
    BaseClass --> WithOptions
    
    WithOptions --> Capacity
    WithOptions --> Timeout
    WithOptions --> RetryStrategy
    WithOptions --> CacheStrategy
    WithOptions --> Instance
    
    InvokeMethod --> Successful
    InvokeMethod --> Failed
```

### AsyncTransformer vs UDF Comparison

| Aspect | UDF | AsyncTransformer |
|--------|-----|------------------|
| **Scope** | Single columns/values | Entire tables |
| **Async Model** | Within batch only | Fully asynchronous |
| **Output** | Single column | Multiple columns via schema |
| **Consistency** | Per-row deterministic | Configurable via `instance` |
| **Error Handling** | Exception propagation | Separate `failed` table |

Sources:
- [examples/notebooks/tutorials/asynctransformer.ipynb:56-70]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:95-108]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:285-300]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:342-454]()

## Time-Series Processing

Pathway's time-series processing capabilities center around windowing operations, temporal joins, and signal processing techniques. These features support both regular time-based analysis and handling of irregular, out-of-order data streams.

### Windowing Operations with pw.windowby

```mermaid
graph TD
    subgraph "Window Types"
        Tumbling["pw.temporal.tumbling()"]
        Sliding["pw.temporal.sliding()"]
        Session["pw.temporal.session()"]
        IntervalsOver["pw.temporal.intervals_over()"]
    end
    
    subgraph "Window Configuration"
        TumblingConfig["Non-overlapping fixed intervals"]
        SlidingConfig["Overlapping moving windows"]
        SessionConfig["Activity-based grouping"]
        IntervalsConfig["Custom interval definitions"]
    end
    
    subgraph "Implementation Pattern"
        WindowBy["table.windowby(key, window)"]
        Reduce["window.reduce(aggregations)"]
        Output["Windowed results"]
    end
    
    Tumbling --> TumblingConfig
    Sliding --> SlidingConfig
    Session --> SessionConfig
    IntervalsOver --> IntervalsConfig
    
    TumblingConfig --> WindowBy
    SlidingConfig --> WindowBy
    SessionConfig --> WindowBy
    IntervalsConfig --> WindowBy
    
    WindowBy --> Reduce
    Reduce --> Output
```

### Temporal Join Operations

```mermaid
graph TD
    subgraph "Temporal Join Types"
        AsofJoin["table.asof_join()"]
        IntervalJoin["table.interval_join()"]
        AsofJoinLeft["table.asof_join_left()"]
        IntervalJoinLeft["table.interval_join_left()"]
    end
    
    subgraph "ASOF Join Modes"
        Backward["mode=backward (default)"]
        Forward["mode=forward"]
        Nearest["mode=nearest"]
    end
    
    subgraph "Use Cases"
        MarketData["Financial market data alignment"]
        SensorData["IoT sensor data correlation"]
        EventData["Event stream processing"]
        SignalProcessing["Digital signal processing"]
    end
    
    AsofJoin --> Backward
    AsofJoin --> Forward
    AsofJoin --> Nearest
    
    Backward --> MarketData
    Forward --> EventData
    Nearest --> SensorData
    IntervalJoin --> SignalProcessing
```

### Signal Processing Applications

Pathway supports advanced signal processing patterns for real-time data streams, including Gaussian filtering and upsampling for handling multiple data sources with different sampling rates.

Sources:
- [examples/notebooks/tutorials/asof_join.ipynb:56-94]()
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb:54-164]()
- [examples/notebooks/tutorials/upsampling.ipynb:54-108]()
- [examples/notebooks/showcases/live-data-jupyter.ipynb:180-240]()

## Indexing and Search

Pathway provides indexing capabilities for efficient data retrieval and search operations. The indexing system supports real-time data streams and enables fast lookups and similarity searches.

### Indexing Components

```mermaid
graph TD
    subgraph "Index Types"
        DataIndex["pw.DataIndex"]
        VectorIndex["Vector Indexes"]
        BruteForceKnn["BruteForceKnn"]
        USearchKnn["USearchKnn"]
        LshKnn["LshKnn"]
        TantivyBM25["TantivyBM25"]
    end
    
    subgraph "Search Operations"
        KnnSearch["K-Nearest Neighbor Search"]
        TextSearch["Full-text Search"]
        SimilaritySearch["Similarity Search"]
        HybridSearch["Hybrid Search"]
    end
    
    subgraph "Real-time Features"
        StreamingIndex["Streaming Index Updates"]
        IncrementalBuild["Incremental Index Building"]
        LiveQueries["Live Query Processing"]
    end
    
    DataIndex --> KnnSearch
    VectorIndex --> SimilaritySearch
    BruteForceKnn --> KnnSearch
    USearchKnn --> KnnSearch
    LshKnn --> SimilaritySearch
    TantivyBM25 --> TextSearch
    
    KnnSearch --> StreamingIndex
    TextSearch --> IncrementalBuild
    SimilaritySearch --> LiveQueries
```

### Index Configuration and Usage

```mermaid
graph TD
    subgraph "Index Creation"
        CreateIndex["pw.DataIndex.build()"]
        IndexConfig["Index Configuration"]
        MetricConfig["Distance Metrics"]
    end
    
    subgraph "Query Operations"
        GetKnn["index.get_nearest_items()"]
        QueryTable["Query with Tables"]
        ResultProcessing["Result Processing"]
    end
    
    subgraph "Integration Points"
        VectorStore["VectorStoreServer"]
        DocumentStore["DocumentStore"]
        RAGSystems["RAG Question Answering"]
    end
    
    CreateIndex --> IndexConfig
    IndexConfig --> MetricConfig
    
    GetKnn --> QueryTable
    QueryTable --> ResultProcessing
    
    CreateIndex --> VectorStore
    VectorStore --> DocumentStore
    DocumentStore --> RAGSystems
```

The indexing system integrates with Pathway's LLM extensions to provide vector search capabilities for AI applications, including document retrieval and RAG (Retrieval-Augmented Generation) systems.

Sources:
- [examples/notebooks/tutorials/asof_join.ipynb:56-94]()
- [examples/notebooks/tutorials/join_manual.ipynb:54-71]()

## Reducers and Aggregations

Pathway's aggregation system combines built-in reducers with custom reducer capabilities. This enables both standard statistical operations and specialized aggregation logic for complex data processing scenarios.

### Built-in Reducers

```mermaid
graph TD
    subgraph "Standard Reducers"
        Sum["pw.reducers.sum()"]
        Count["pw.reducers.count()"]
        Avg["pw.reducers.avg()"]
        Min["pw.reducers.min()"]
        Max["pw.reducers.max()"]
        First["pw.reducers.earliest()"]
        Last["pw.reducers.latest()"]
    end
    
    subgraph "Collection Reducers"
        Tuple["pw.reducers.tuple()"]
        Sorted["pw.reducers.sorted_tuple()"]
        Unique["pw.reducers.unique()"]
    end
    
    subgraph "Statistical Reducers"
        Percentile["pw.reducers.percentile()"]
        Median["pw.reducers.median()"]
        Stddev["pw.reducers.stddev()"]
        Variance["pw.reducers.variance()"]
    end
    
    subgraph "Usage Pattern"
        Table["table.groupby(key)"]
        Reduce["grouped.reduce(aggregations)"]
        Result["Aggregated Results"]
    end
    
    Sum --> Table
    Count --> Table
    Avg --> Table
    Tuple --> Table
    Percentile --> Table
    
    Table --> Reduce
    Reduce --> Result
```

### Custom Reducer Implementation

```mermaid
graph TD
    subgraph "Custom Reducer Architecture"
        BaseAccumulator["pw.BaseCustomAccumulator"]
        CustomAccumulator["Custom Accumulator Class"]
        UDFReducer["pw.reducers.udf_reducer()"]
    end
    
    subgraph "Required Methods"
        FromRow["from_row(cls, row)"]
        Update["update(self, other)"]
        ComputeResult["compute_result(self)"]
    end
    
    subgraph "Optional Methods"
        Retract["retract(self, other)"]
        Neutral["neutral(cls)"]
    end
    
    subgraph "Usage"
        ReduceOp["table.groupby().reduce()"]
        WindowOp["table.windowby().reduce()"]
    end
    
    BaseAccumulator --> CustomAccumulator
    CustomAccumulator --> FromRow
    CustomAccumulator --> Update
    CustomAccumulator --> ComputeResult
    CustomAccumulator --> Retract
    CustomAccumulator --> Neutral
    
    CustomAccumulator --> UDFReducer
    UDFReducer --> ReduceOp
    UDFReducer --> WindowOp
```

### Custom Reducer Example Structure

| Method | Purpose | Implementation Requirement |
|--------|---------|---------------------------|
| `from_row(cls, row)` | Initialize accumulator from single row | Required - creates initial state |
| `update(self, other)` | Merge two accumulators | Required - handles incremental updates |
| `compute_result(self)` | Generate final result | Required - produces output value |
| `retract(self, other)` | Handle negative updates | Optional - for efficient streaming updates |
| `neutral(cls)` | Provide empty state | Optional - for zero-element groups |

This system enables complex aggregations like weighted statistics, custom variance calculations, and domain-specific accumulations while maintaining Pathway's streaming update capabilities.

Sources:
- [examples/notebooks/tutorials/custom_reducers.ipynb:56-112]()
- [examples/notebooks/tutorials/custom_reducers.ipynb:175-220]()
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb:54-66]()
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb:134-156]()

## Advanced Processing Patterns

Beyond the core components, Pathway supports several advanced processing patterns that combine multiple features for sophisticated data analysis.

### Iterative Computations with pw.iterate

```mermaid
graph TD
    subgraph "Iterative Processing"
        PWIterate["pw.iterate(step_function)"]
        StepFunc["Step Function Definition"]
        Convergence["Convergence Detection"]
        MaxSteps["Maximum Step Limit"]
    end
    
    subgraph "Common Applications"
        GraphAlgo["Graph Algorithms"]
        Optimization["Optimization Problems"]
        FixedPoint["Fixed-point Computations"]
        RecursiveCalc["Recursive Calculations"]
    end
    
    subgraph "Implementation Pattern"
        InitialTable["Initial Table State"]
        IterStep["def step_function(table)"]
        IterateCall["pw.iterate(step_function, t=initial)"]
        FinalResult["Converged Result"]
    end
    
    PWIterate --> StepFunc
    StepFunc --> Convergence
    Convergence --> MaxSteps
    
    GraphAlgo --> PWIterate
    Optimization --> PWIterate
    FixedPoint --> PWIterate
    RecursiveCalc --> PWIterate
    
    InitialTable --> IterStep
    IterStep --> IterateCall
    IterateCall --> FinalResult
```

### Signal Processing Applications

Pathway's advanced processing capabilities enable sophisticated signal processing workflows that handle real-world data challenges like irregular sampling, missing data, and multi-stream synchronization.

```mermaid
graph TD
    subgraph "Signal Processing Pipeline"
        MultiStream["Multiple Data Sources"]
        Preprocessing["Data Preprocessing"]
        Alignment["Stream Alignment"]
        Processing["Signal Processing"]
        Output["Processed Results"]
    end
    
    subgraph "Key Techniques"
        IntervalJoin["Interval Joins for Correlation"]
        WindowOps["Windowing for Filtering"]
        Upsampling["Upsampling for Rate Matching"]
        AsyncProcess["Async Processing for I/O"]
    end
    
    MultiStream --> Preprocessing
    Preprocessing --> Alignment
    Alignment --> Processing
    Processing --> Output
    
    IntervalJoin --> Alignment
    WindowOps --> Processing
    Upsampling --> Alignment
    AsyncProcess --> Processing
```

### Data Consistency in Advanced Operations

Pathway maintains consistency across all advanced processing operations by tracking timestamps and ensuring that outputs represent complete computations for specific time intervals.

Sources:
- [examples/notebooks/tutorials/iterate.ipynb:54-62]()
- [examples/notebooks/tutorials/iterate.ipynb:97-145]()
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb:76-164]()
- [examples/notebooks/tutorials/upsampling.ipynb:104-142]()
- [examples/notebooks/tutorials/consistency.ipynb:56-84]()

## Indexes

Pathway provides reactive indexes that improve the speed of queries and enable efficient processing of streaming data. Unlike conventional database indexes, Pathway's indexes are designed to work with continuously updating data streams.

Key features of Pathway indexes:

- Automatically maintained as data changes
- Support for both sides of a join operation
- Efficient for streaming data processing
- Built on LSM (Log-Structured Merge) trees for performance

```mermaid
graph TD
    subgraph "Index Usage in Pathway"
        Table1["Table A"]
        Table2["Table B"]
        Index1["Index on Table A"]
        Index2["Index on Table B"]
        Join["Join Operation"]
        Result["Join Result"]
    end
    
    Table1 --> |"Builds"| Index1
    Table2 --> |"Builds"| Index2
    Index1 --> |"Used by"| Join
    Index2 --> |"Used by"| Join
    Join --> Result
    
    subgraph "New Data Arrivals"
        NewDataA["New Data for Table A"]
        NewDataB["New Data for Table B"]
    end
    
    NewDataA --> |"Updates"| Table1
    NewDataB --> |"Updates"| Table2
    
    style Table1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Table2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Index1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Index2 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- examples/notebooks/tutorials/indexes.ipynb:54-72
- examples/notebooks/tutorials/indexes.ipynb:71-79

## Data Consistency

Pathway ensures consistent results when processing streaming data by explicitly tracking time. Each input message carries a timestamp, and each output specifies exactly which input times it was computed from. This ensures that outputs represent the complete answer for all inputs up to the indicated cutoff times.

Key aspects of data consistency in Pathway:

- Complete consistency for all table operations
- Temporal reasoning about input and output data
- Support for out-of-order data arrival
- Automatic handling of late-arriving data

### Consistency Model

```mermaid
graph TD
    subgraph "Pathway Data Consistency"
        Input["Input Data with Timestamps"]
        Engine["Pathway Engine"]
        Output["Output Data with Cut-off Times"]
    end
    
    subgraph "Time Tracking"
        Batch["Processing Batches"]
        Update["Update Consistency"]
        Late["Late Data Handling"]
    end
    
    Input --> |"Enters"| Engine
    Engine --> |"Processes"| Batch
    Batch --> |"Maintains"| Update
    Late --> |"Reprocessed by"| Engine
    Engine --> |"Produces"| Output
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Engine fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Batch fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Update fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- examples/notebooks/tutorials/consistency.ipynb:56-63
- examples/notebooks/tutorials/consistency.ipynb:72-84

## Integration with Advanced Processing Components

Pathway's advanced data processing capabilities integrate seamlessly with the rest of the Pathway system, allowing for complex processing pipelines that leverage multiple features together.

```mermaid
graph TD
    subgraph "Data Flow"
        Connectors["Data Connectors"]
        Processing["Advanced Processing"]
        Output["Output Connectors"]
    end
    
    subgraph "Advanced Processing Components"
        UDF["User-Defined Functions"]
        AsyncTrans["AsyncTransformer"]
        TimeSeries["Time-Series Operations"]
        AdvJoins["Advanced Joins"]
        Algos["Algorithmic Processing"]
        Custom["Custom Reducers"]
        Iter["Iterative Computations"]
        Indexes["Indexes"]
    end
    
    Connectors --> Processing
    Processing --> Output
    
    Processing --> UDF
    Processing --> AsyncTrans
    Processing --> TimeSeries
    Processing --> AdvJoins
    Processing --> Algos
    Processing --> Custom
    Processing --> Iter
    Processing --> Indexes
    
    UDF & AsyncTrans & TimeSeries & AdvJoins & Algos & Custom & Iter & Indexes --> Processing
    
    style Connectors fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Processing fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:1px
    style UDF fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AsyncTrans fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TimeSeries fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AdvJoins fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Algos fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Custom fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Iter fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Indexes fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- examples/notebooks/tutorials/udf.ipynb:54-136
- examples/notebooks/tutorials/asynctransformer.ipynb:56-72
- examples/notebooks/tutorials/windowby_manual.ipynb:54-72
- examples/notebooks/tutorials/join_manual.ipynb:54-71
- examples/notebooks/tutorials/iterate.ipynb:54-62
- examples/notebooks/tutorials/custom_reducers.ipynb:56-112
- examples/notebooks/tutorials/indexes.ipynb:54-72

## Summary

Pathway's advanced data processing capabilities provide powerful tools for complex data transformation and analysis tasks. These capabilities enable you to implement sophisticated processing logic while maintaining the consistency, performance, and reactivity that Pathway is designed for.

By leveraging these advanced features, you can build complex data processing pipelines that handle both static and streaming data with the same code, making Pathway a versatile tool for a wide range of data processing scenarios.

For more details on specific advanced processing capabilities, refer to the dedicated pages for each feature:

- [User-Defined Functions](#4.1)
- [Asynchronous Transformations](#4.2)
- [Time-Series Processing](#4.3)
- [Advanced Joins](#4.4)
- [Algorithmic Processing](#4.5)

---

