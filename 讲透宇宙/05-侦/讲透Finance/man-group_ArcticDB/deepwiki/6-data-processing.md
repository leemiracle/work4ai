<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 6 Data Processing · fetched 2026-11-12 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/column_store/column_data.hpp](cpp/arcticdb/column_store/column_data.hpp)
- [cpp/arcticdb/entity/stream_descriptor.hpp](cpp/arcticdb/entity/stream_descriptor.hpp)
- [cpp/arcticdb/processing/aggregation_interface.hpp](cpp/arcticdb/processing/aggregation_interface.hpp)
- [cpp/arcticdb/processing/clause.cpp](cpp/arcticdb/processing/clause.cpp)
- [cpp/arcticdb/processing/clause.hpp](cpp/arcticdb/processing/clause.hpp)
- [cpp/arcticdb/processing/test/test_clause.cpp](cpp/arcticdb/processing/test/test_clause.cpp)
- [cpp/arcticdb/processing/test/test_output_schema_aggregator_types.cpp](cpp/arcticdb/processing/test/test_output_schema_aggregator_types.cpp)
- [cpp/arcticdb/processing/test/test_output_schema_basic.cpp](cpp/arcticdb/processing/test/test_output_schema_basic.cpp)
- [cpp/arcticdb/util/test/generators.hpp](cpp/arcticdb/util/test/generators.hpp)
- [cpp/proto/arcticc/pb2/descriptors.proto](cpp/proto/arcticc/pb2/descriptors.proto)
- [python/arcticdb/util/test.py](python/arcticdb/util/test.py)
- [python/arcticdb/version_store/_normalization.py](python/arcticdb/version_store/_normalization.py)
- [python/arcticdb/version_store/processing.py](python/arcticdb/version_store/processing.py)
- [python/tests/compat/arcticdb/test_compatibility.py](python/tests/compat/arcticdb/test_compatibility.py)
- [python/tests/unit/arcticdb/version_store/test_aggregation.py](python/tests/unit/arcticdb/version_store/test_aggregation.py)
- [python/tests/unit/arcticdb/version_store/test_api.py](python/tests/unit/arcticdb/version_store/test_api.py)
- [python/tests/unit/arcticdb/version_store/test_normalization.py](python/tests/unit/arcticdb/version_store/test_normalization.py)
- [python/tests/unit/arcticdb/version_store/test_query_builder.py](python/tests/unit/arcticdb/version_store/test_query_builder.py)
- [python/tests/util/mark.py](python/tests/util/mark.py)

</details>



This document covers ArcticDB's data processing systems, which are responsible for transforming Python data structures into internal representations, executing queries, and applying data operations. The data processing layer sits between the Python interface and the storage system, handling normalization, query execution, and data transformations.

For information about the Python API that invokes these processing systems, see [Python Interface](#5). For details about the underlying storage mechanisms, see [Storage System](#4).

## Architecture Overview

ArcticDB's data processing system follows a multi-layered architecture that transforms user data through several stages:

```mermaid
graph TB
    subgraph "Python Data Layer"
        PythonData["pandas.DataFrame<br/>pandas.Series<br/>numpy.ndarray"]
        QueryBuilder["QueryBuilder<br/>ExpressionNode<br/>Processing Clauses"]
    end
    
    subgraph "Normalization Layer"
        CompositeNormalizer["CompositeNormalizer"]
        DataFrameNormalizer["DataFrameNormalizer"]
        SeriesNormalizer["SeriesNormalizer"]
        MsgPackNormalizer["MsgPackNormalizer"]
    end
    
    subgraph "Query Processing Engine"
        ExpressionContext["ExpressionContext<br/>Expression Evaluation"]
        ClausePipeline["FilterClause<br/>ProjectClause<br/>AggregationClause"]
        ProcessingUnit["ProcessingUnit<br/>SegmentInMemory"]
    end
    
    subgraph "Internal Data Representation"
        NPDDataFrame["NPDDataFrame<br/>Normalized Structure"]
        FrameData["FrameData<br/>Column Arrays"]
        SegmentInMemory["SegmentInMemory<br/>Columnar Storage"]
    end
    
    PythonData --> CompositeNormalizer
    QueryBuilder --> ExpressionContext
    CompositeNormalizer --> DataFrameNormalizer
    CompositeNormalizer --> SeriesNormalizer
    CompositeNormalizer --> MsgPackNormalizer
    DataFrameNormalizer --> NPDDataFrame
    NPDDataFrame --> FrameData
    ExpressionContext --> ClausePipeline
    ClausePipeline --> ProcessingUnit
    ProcessingUnit --> SegmentInMemory
```

**Data Processing Architecture**

The system processes data through three main phases: normalization converts Python objects to internal representations, query processing applies transformations and filters, and the final output is structured as columnar segments ready for storage.

Sources: [python/arcticdb/version_store/_normalization.py:1-50](), [python/arcticdb/version_store/processing.py:1-50](), [cpp/arcticdb/processing/clause.hpp:1-50]()

## Data Normalization System

The normalization system converts Python data structures into ArcticDB's internal columnar format. The `CompositeNormalizer` class serves as the main entry point, delegating to specialized normalizers based on data type.

```mermaid
graph TB
    subgraph "Input Data Types"
        DataFrame["pandas.DataFrame"]
        Series["pandas.Series"] 
        NDArray["numpy.ndarray"]
        PythonObjs["Python Objects<br/>(dicts, lists, etc.)"]
    end
    
    subgraph "Normalizer Selection"
        CompositeNormalizer["CompositeNormalizer.normalize()"]
        TypeDetection["Type Detection<br/>isinstance() checks"]
    end
    
    subgraph "Specialized Normalizers"
        DataFrameNormalizer["DataFrameNormalizer<br/>_normalize_columns()<br/>_index_to_records()"]
        SeriesNormalizer["SeriesNormalizer<br/>Wraps DataFrameNormalizer"]
        NdArrayNormalizer["NdArrayNormalizer<br/>Multi-dimensional arrays"]
        MsgPackNormalizer["MsgPackNormalizer<br/>_msgpack_packb()"]
    end
    
    subgraph "Primitive Conversion"
        ToPrimitive["_to_primitive()<br/>Type coercion<br/>String handling<br/>Timezone processing"]
        NormalizationMetadata["NormalizationMetadata<br/>Schema information<br/>Index metadata"]
    end
    
    subgraph "Output Format"
        NPDDataFrame["NPDDataFrame<br/>index_names, column_names<br/>index_values, columns_values"]
    end
    
    DataFrame --> CompositeNormalizer
    Series --> CompositeNormalizer
    NDArray --> CompositeNormalizer
    PythonObjs --> CompositeNormalizer
    
    CompositeNormalizer --> TypeDetection
    TypeDetection --> DataFrameNormalizer
    TypeDetection --> SeriesNormalizer
    TypeDetection --> NdArrayNormalizer
    TypeDetection --> MsgPackNormalizer
    
    DataFrameNormalizer --> ToPrimitive
    SeriesNormalizer --> DataFrameNormalizer
    ToPrimitive --> NormalizationMetadata
    ToPrimitive --> NPDDataFrame
```

**Normalization System Architecture**

The `CompositeNormalizer` routes different Python data types to appropriate specialized normalizers, which convert them to the standardized `NPDDataFrame` format along with metadata needed for reconstruction.

Sources: [python/arcticdb/version_store/_normalization.py:569-581](), [python/arcticdb/version_store/_normalization.py:854-878](), [python/arcticdb/version_store/_normalization.py:196-314]()

### Key Normalization Components

**CompositeNormalizer** ([python/arcticdb/version_store/_normalization.py:569-581]()) serves as the main dispatcher, detecting input types and routing to appropriate normalizers. It handles fallback to `MsgPackNormalizer` when specialized normalization fails.

**DataFrameNormalizer** processes pandas DataFrames by:
- Converting indexes using `_index_to_records()` ([python/arcticdb/version_store/_normalization.py:796-831]())
- Normalizing column names with `_normalize_columns_names()` ([python/arcticdb/version_store/_normalization.py:488-524]())
- Converting column data through `_to_primitive()` ([python/arcticdb/version_store/_normalization.py:196-314]())

**Primitive Type Conversion** ([python/arcticdb/version_store/_normalization.py:196-314]()) handles:
- String columns with dynamic vs fixed-length encoding
- Timezone-aware datetime processing
- Categorical data conversion
- Type coercion and validation

Sources: [python/arcticdb/version_store/_normalization.py:569-878](), [python/arcticdb/version_store/_normalization.py:196-314]()

## Query Processing System

The query processing system executes user queries through a clause-based pipeline architecture. The `QueryBuilder` creates expression trees that are evaluated by the C++ processing engine.

```mermaid
graph TB
    subgraph "Query Construction (Python)"
        QueryBuilder["QueryBuilder<br/>filter(), apply(), groupby()"]
        ExpressionNode["ExpressionNode<br/>Operator overloading<br/>__add__, __eq__, etc."]
        PythonClauses["PythonFilterClause<br/>PythonProjectionClause<br/>PythonAggregationClause"]
    end
    
    subgraph "Expression Processing"
        ExpressionContext["ExpressionContext<br/>expression_nodes_<br/>values_<br/>root_node_name_"]
        ExpressionEvaluation["Expression Evaluation<br/>Type inference<br/>Column references"]
    end
    
    subgraph "C++ Clause Pipeline"
        FilterClause["FilterClause<br/>process()<br/>modify_schema()"]
        ProjectClause["ProjectClause<br/>add_column()"]
        AggregationClause["AggregationClause<br/>SumAggregator<br/>MinMaxAggregator"]
    end
    
    subgraph "Processing Execution"
        ProcessingUnit["ProcessingUnit<br/>segments_<br/>row_ranges_<br/>col_ranges_"]
        ComponentManager["ComponentManager<br/>Entity management"]
        SegmentProcessing["gather_entities()<br/>push_entities()"]
    end
    
    QueryBuilder --> ExpressionNode
    ExpressionNode --> PythonClauses
    PythonClauses --> ExpressionContext
    ExpressionContext --> ExpressionEvaluation
    ExpressionEvaluation --> FilterClause
    ExpressionEvaluation --> ProjectClause
    ExpressionEvaluation --> AggregationClause
    FilterClause --> ProcessingUnit
    ProjectClause --> ProcessingUnit
    AggregationClause --> ProcessingUnit
    ProcessingUnit --> ComponentManager
    ComponentManager --> SegmentProcessing
```

**Query Processing Pipeline**

Queries flow from Python `QueryBuilder` through expression evaluation to C++ clause execution, with `ProcessingUnit` managing the actual data transformation operations.

Sources: [python/arcticdb/version_store/processing.py:425-500](), [cpp/arcticdb/processing/clause.hpp:128-185](), [cpp/arcticdb/processing/clause.cpp:134-163]()

### Query Builder and Expression System

The `QueryBuilder` class ([python/arcticdb/version_store/processing.py:425-500]()) provides a pandas-like interface for constructing queries:

- **Column References**: `q["column_name"]` creates `ExpressionNode` objects
- **Operators**: Overloaded operators (`==`, `<`, `&`, `|`) build expression trees
- **Methods**: `isin()`, `isna()`, `regex_match()` for specialized operations

**Expression Nodes** ([python/arcticdb/version_store/processing.py:67-269]()) represent query operations as an Abstract Syntax Tree, with operator overloading enabling natural syntax like `q["col1"] > 5 & q["col2"].isin([1, 2, 3])`.

Sources: [python/arcticdb/version_store/processing.py:67-269](), [python/arcticdb/version_store/processing.py:425-500]()

### Clause Processing Pipeline

The C++ processing engine implements a modular clause system:

**FilterClause** ([cpp/arcticdb/processing/clause.cpp:134-163]()) processes WHERE conditions by:
- Evaluating expressions to produce bitsets
- Applying filters to reduce data segments
- Supporting both speed and memory optimization modes

**ProjectClause** ([cpp/arcticdb/processing/clause.cpp:177-232]()) creates new columns by:
- Evaluating expressions to produce column data
- Adding computed columns to processing units
- Supporting both column expressions and constant values

**AggregationClause** ([cpp/arcticdb/processing/clause.cpp:291-324]()) performs grouping operations using:
- Hash-based bucketing for parallel processing
- Multiple aggregation types (sum, min, max, mean, count)
- Streaming aggregation for memory efficiency

Sources: [cpp/arcticdb/processing/clause.cpp:134-324](), [cpp/arcticdb/processing/clause.hpp:128-227]()

## Processing Unit Architecture

The `ProcessingUnit` serves as the core data container during query execution, managing collections of memory segments along with their associated row and column ranges.

```mermaid
graph TB
    subgraph "Processing Unit Components"
        ProcessingUnit["ProcessingUnit"]
        Segments["segments_<br/>vector&lt;shared_ptr&lt;SegmentInMemory&gt;&gt;"]
        RowRanges["row_ranges_<br/>vector&lt;shared_ptr&lt;RowRange&gt;&gt;"]
        ColRanges["col_ranges_<br/>vector&lt;shared_ptr&lt;ColRange&gt;&gt;"]
    end
    
    subgraph "Segment Structure"
        SegmentInMemory["SegmentInMemory<br/>descriptor_<br/>columns_<br/>string_pool_"]
        StreamDescriptor["StreamDescriptor<br/>Field definitions<br/>Index information"]
        ChunkedBuffer["ChunkedBuffer<br/>Column data storage"]
        StringPool["StringPool<br/>Deduplicated strings"]
    end
    
    subgraph "Data Access Patterns"
        RowIterator["SegmentInMemory::iterator<br/>Row-wise access"]
        ColumnAccess["Column::scalar_at()<br/>Column-wise access"]
        TypedAccess["TypedBlockData<br/>Type-safe operations"]
    end
    
    ProcessingUnit --> Segments
    ProcessingUnit --> RowRanges
    ProcessingUnit --> ColRanges
    Segments --> SegmentInMemory
    SegmentInMemory --> StreamDescriptor
    SegmentInMemory --> ChunkedBuffer
    SegmentInMemory --> StringPool
    SegmentInMemory --> RowIterator
    ChunkedBuffer --> ColumnAccess
    ColumnAccess --> TypedAccess
```

**Processing Unit Data Flow**

`ProcessingUnit` coordinates multiple memory segments with their ranges, providing both row-wise and column-wise data access patterns for different processing operations.

The system uses `ComponentManager` ([cpp/arcticdb/processing/clause.cpp:139-162]()) for entity lifecycle management, with `gather_entities()` and `push_entities()` functions managing the flow of data between processing stages.

Sources: [cpp/arcticdb/processing/processing_unit.hpp:1-50](), [cpp/arcticdb/column_store/memory_segment.hpp:1-50](), [cpp/arcticdb/processing/clause.cpp:139-162]()

## Data Type System and Conversion

ArcticDB's processing system handles complex type conversions and maintains type safety throughout the pipeline:

```mermaid
graph LR
    subgraph "Python Types"
        PandasDtype["pandas dtypes<br/>int64, float64<br/>object, category"]
        NumpyDtype["numpy dtypes<br/>datetime64[ns]<br/>timedelta64"]
        PythonNative["Python native<br/>str, int, float<br/>datetime, timedelta"]
    end
    
    subgraph "ArcticDB Internal Types"
        DataType["DataType enum<br/>INT64, FLOAT64<br/>NANOSECONDS_UTC64<br/>UTF_DYNAMIC64"]
        TypeDescriptor["TypeDescriptor<br/>value_type<br/>size_bits<br/>dimension"]
        ScalarTypes["Scalar Types<br/>TypedBlockData<br/>Type-safe access"]
    end
    
    subgraph "Conversion Functions"
        ToPrimitive["_to_primitive()<br/>Type coercion<br/>Validation"]
        DataTypeInference["Type inference<br/>get_sample_from_non_empty_arr()"]
        SpecialHandling["Special cases<br/>Timezone handling<br/>String encoding<br/>Categorical conversion"]
    end
    
    PandasDtype --> ToPrimitive
    NumpyDtype --> ToPrimitive
    PythonNative --> ToPrimitive
    ToPrimitive --> DataTypeInference
    DataTypeInference --> SpecialHandling
    SpecialHandling --> DataType
    DataType --> TypeDescriptor
    TypeDescriptor --> ScalarTypes
```

**Type System Architecture**

The conversion system handles the complexity of mapping Python's dynamic typing to ArcticDB's strongly-typed internal representation, with special handling for time zones, categorical data, and string encodings.

Key type conversion features include:
- **Timezone Processing**: Converting timezone-aware timestamps to UTC with metadata preservation
- **String Handling**: Dynamic vs fixed-length string encoding based on configuration
- **Categorical Support**: Converting pandas categories to integer codes with metadata
- **Type Coercion**: Safe conversion between numeric types with validation

Sources: [python/arcticdb/version_store/_normalization.py:196-314](), [python/arcticdb/version_store/_normalization.py:124-184](), [cpp/proto/arcticc/pb2/descriptors.proto:14-55]()

## Integration with Storage and Retrieval

The data processing system integrates tightly with ArcticDB's storage layer and version management:

- **Write Path**: Normalization → Segmentation → Compression → Storage
- **Read Path**: Storage → Decompression → Denormalization → Python Objects  
- **Query Path**: Storage → Processing Pipeline → Filtered Results

The processing system's output (`SegmentInMemory` objects) serves as the interface to the storage layer, while the normalization metadata enables faithful reconstruction of original Python objects during reads.

Sources: [python/arcticdb/version_store/_normalization.py:420-485](), [cpp/arcticdb/processing/clause.cpp:134-324]()

---

