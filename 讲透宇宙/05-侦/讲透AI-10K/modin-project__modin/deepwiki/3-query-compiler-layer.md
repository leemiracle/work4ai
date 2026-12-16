<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 3 Query Compiler Layer · fetched 2026-11-19 -->

# Query Compiler Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)

</details>



The Query Compiler Layer serves as the central abstraction layer in Modin's architecture, translating high-level DataFrame/Series operations from the user-facing API into efficient distributed execution plans. This layer decouples the pandas-compatible API from the underlying execution engine, enabling Modin to support multiple backends while maintaining API compatibility.

For information about the user-facing API that calls into query compilers, see [User-Facing API](#2). For details about the distributed execution layer that query compilers delegate to, see [Distributed Execution Layer](#4).

## Query Compiler Role and Responsibilities

The query compiler acts as a translator between two worlds:
- **User API Layer**: DataFrame and Series operations expressed in pandas-compatible syntax
- **Execution Layer**: Distributed operations on partitioned data structures

When a user calls `df.sum()` or `df.merge(other)`, the DataFrame's `_query_compiler` attribute handles the translation. The query compiler determines whether to execute the operation distributedly, default to pandas, or switch backends based on cost calculations.

**Key Responsibilities:**
1. Translate pandas operations into DataFrame Algebra operations (Map, Reduce, Binary, etc.)
2. Manage metadata (index, columns, dtypes) with lazy evaluation support
3. Provide fallback mechanisms when operations aren't implemented
4. Enable backend switching through cost calculation interfaces
5. Maintain the relationship with the underlying `_modin_frame` storage structure

Sources: [modin/core/storage_formats/base/query_compiler.py:162-195](), [modin/pandas/base.py:210-223]()

## BaseQueryCompiler Interface

```mermaid
classDiagram
    class BaseQueryCompiler {
        <<abstract>>
        +_modin_frame: PandasDataframe
        +_shape_hint: Optional[str]
        +lazy_row_labels: bool
        +lazy_row_count: bool
        +lazy_column_types: bool
        +lazy_column_labels: bool
        +lazy_column_count: bool
        +storage_format: str
        +engine: str
        +to_pandas() pandas.DataFrame
        +from_pandas(df, data_cls) BaseQueryCompiler
        +default_to_pandas(pandas_op, *args, **kwargs) Self
        +move_to(target_backend) BaseQueryCompiler
        +move_to_cost(other_qc_type, ...) int
        +stay_cost(...) int
        +move_to_me_cost(...) int
        +copy() BaseQueryCompiler
        +concat(axis, other, **kwargs) BaseQueryCompiler
    }
    
    class PandasQueryCompiler {
        +_modin_frame: PandasDataframe
        +add(other, **kwargs) PandasQueryCompiler
        +sub(other, **kwargs) PandasQueryCompiler
        +sum(axis, **kwargs) PandasQueryCompiler
        +merge(right, **kwargs) PandasQueryCompiler
        +groupby_sum(...) PandasQueryCompiler
        +reindex(axis, labels, **kwargs) PandasQueryCompiler
    }
    
    class NativeQueryCompiler {
        +_pandas_frame: pandas.DataFrame
        +to_pandas() pandas.DataFrame
        +from_pandas(df, data_cls) NativeQueryCompiler
    }
    
    BaseQueryCompiler <|-- PandasQueryCompiler
    BaseQueryCompiler <|-- NativeQueryCompiler
```

`BaseQueryCompiler` defines the abstract interface that all query compilers must implement. It provides over 400 methods covering the full pandas API surface, with most methods defaulting to pandas unless overridden.

**Core Abstract Properties:**
- `storage_format`: The storage format name (e.g., "Pandas", "Native")
- `engine`: The execution engine name (e.g., "Ray", "Dask", "Python")
- `lazy_*` properties: Flags indicating which metadata computations are deferred

**Core Abstract Methods:**
- `to_pandas()`: Convert to pandas DataFrame/Series
- `from_pandas(df, data_cls)`: Create query compiler from pandas
- `finalize()`: Trigger deferred computations
- `execute()`: Wait for all computations without materialization
- `free()`: Clean up resources

Sources: [modin/core/storage_formats/base/query_compiler.py:162-265](), [modin/core/storage_formats/base/query_compiler.py:536-541]()

## PandasQueryCompiler Implementation

```mermaid
graph TB
    subgraph "PandasQueryCompiler Structure"
        PQC["PandasQueryCompiler"]
        MF["_modin_frame<br/>(PandasDataframe)"]
        HINT["_shape_hint<br/>('row', 'column', None)"]
        
        PQC --> MF
        PQC --> HINT
    end
    
    subgraph "DataFrame Algebra Operations"
        BINARY["Binary.register()<br/>add, sub, mul, eq, etc."]
        MAP["Map.register()<br/>apply, fillna, etc."]
        REDUCE["Reduce.register()<br/>sum, mean, etc."]
        TREEREDUCE["TreeReduce.register()<br/>aggregations"]
        FOLD["Fold.register()<br/>cumsum, etc."]
        GROUPBY["GroupByReduce<br/>groupby operations"]
    end
    
    subgraph "Operation Translation"
        USEROP["User Operation<br/>df.add(other)"]
        BINOP["Binary Operation<br/>pandas.DataFrame.add"]
        MODINOP["n_ary_op() on _modin_frame"]
        PARTOP["partition operations"]
        
        USEROP --> BINOP
        BINOP --> MODINOP
        MODINOP --> PARTOP
    end
    
    PQC --> BINARY
    PQC --> MAP
    PQC --> REDUCE
    PQC --> TREEREDUCE
    PQC --> FOLD
    PQC --> GROUPBY
```

`PandasQueryCompiler` is the primary implementation for the pandas storage format. It translates DataFrame operations into DataFrame Algebra operations that are executed by the `PandasDataframe` class.

**Core Components:**

1. **_modin_frame**: The underlying `PandasDataframe` that manages the 2D partition structure
2. **_shape_hint**: Optional hint indicating if this represents a row ("row"), column ("column"), or general DataFrame (None)
3. **Algebra Operations**: Registered functions that define how to execute operations distributedly

**Initialization:**
```python
def __init__(self, modin_frame: PandasDataframe, shape_hint: Optional[str] = None):
    self._modin_frame = modin_frame
    self._shape_hint = shape_hint
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:278-302](), [modin/core/storage_formats/pandas/query_compiler.py:297-300]()

### DataFrame Algebra Registration

`PandasQueryCompiler` uses a registration pattern to define operations. Each operation is registered with metadata about how to execute it:

```mermaid
graph LR
    REG["Binary.register()"]
    FUNC["pandas.DataFrame.add"]
    INFER["infer_dtypes='try_sample'"]
    METHOD["PandasQueryCompiler.add()"]
    
    REG --> FUNC
    REG --> INFER
    REG --> METHOD
    
    METHOD --> FRAME["_modin_frame.n_ary_op()"]
```

**Binary Operations** (element-wise operations between two DataFrames):
```python
add = Binary.register(pandas.DataFrame.add, infer_dtypes="try_sample")
sub = Binary.register(pandas.DataFrame.sub, infer_dtypes="try_sample")
mul = Binary.register(pandas.DataFrame.mul, infer_dtypes="try_sample")
eq = Binary.register(pandas.DataFrame.eq, infer_dtypes="bool")
```

**Map Operations** (apply function to each partition):
```python
abs = Map.register(pandas.DataFrame.abs, infer_dtypes="copy")
fillna = Map.register(pandas.DataFrame.fillna)
```

**Reduce Operations** (aggregate across an axis):
```python
sum = Reduce.register(pandas.DataFrame.sum)
mean = Reduce.register(pandas.DataFrame.mean)
```

The registration system automatically handles:
- Index/column alignment
- Dtype inference
- Partition-wise function application
- Result assembly

Sources: [modin/core/storage_formats/pandas/query_compiler.py:535-605](), [modin/core/dataframe/algebra:49-56]()

## Operation Translation Flow

```mermaid
sequenceDiagram
    participant User
    participant DF as DataFrame
    participant QC as PandasQueryCompiler
    participant MF as _modin_frame
    participant PM as PartitionManager
    participant Part as Partitions
    
    User->>DF: df.add(other)
    DF->>QC: _query_compiler.add(other._query_compiler)
    Note over QC: Binary.register(pandas.DataFrame.add)
    QC->>MF: _modin_frame.n_ary_op(add_func, [other_frame])
    MF->>PM: map_partitions(add_func)
    PM->>Part: execute add on each partition
    Part-->>PM: result partitions
    PM-->>MF: new partition structure
    MF-->>QC: new PandasDataframe
    QC-->>DF: new PandasQueryCompiler
    DF-->>User: new DataFrame
```

The operation translation follows a consistent pattern:

1. **User API Call**: User invokes operation on DataFrame/Series
2. **Query Compiler Method**: DataFrame delegates to `_query_compiler` method
3. **Algebra Operation**: Query compiler executes registered algebra operation
4. **Frame Operation**: Algebra operation calls `_modin_frame` methods
5. **Partition Operation**: Frame applies function across partitions
6. **Result Assembly**: Partitions are assembled into new frame structure
7. **Return Path**: New query compiler wraps result, returns to user

**Example: Binary Operation (add)**

When executing `df1.add(df2)`:

1. `DataFrame.add()` calls `self._query_compiler.add(other._query_compiler)`
2. `PandasQueryCompiler.add()` invokes `Binary.register(pandas.DataFrame.add)`
3. Binary operation performs:
   - Index/column alignment (outer join by default)
   - Calls `_modin_frame.n_ary_op(add_func, [other_frame])`
   - Function applied to aligned partitions
4. Returns new `PandasQueryCompiler` with result frame

Sources: [modin/pandas/dataframe.py:642-655](), [modin/core/storage_formats/pandas/query_compiler.py:535](), [modin/core/dataframe/algebra/binary.py:1-200]()

## Binary Operations and Aggregations

### Binary Operations

Binary operations handle element-wise operations between two DataFrames or between a DataFrame and a scalar. The `Binary` algebra class manages index alignment and operation application.

**Registration Pattern:**
```python
# In PandasQueryCompiler
add = Binary.register(pandas.DataFrame.add, infer_dtypes="try_sample")
eq = Binary.register(pandas.DataFrame.eq, infer_dtypes="bool")
```

**Key Parameters:**
- `join_type`: How to align indices ("outer", "inner", "left", "right")
- `labels`: How to handle resulting labels ("keep", "replace", "drop")
- `infer_dtypes`: Strategy for inferring result dtypes ("try_sample", "bool", "common_cast")

**Special Cases:**

Series comparison operations have separate registrations to handle the `fill_value` parameter:
```python
series_eq = Binary.register(_series_logical_binop(pandas.Series.eq), infer_dtypes="bool")
series_ge = Binary.register(_series_logical_binop(pandas.Series.ge), infer_dtypes="bool")
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:535-605](), [modin/core/storage_formats/pandas/query_compiler.py:258-276]()

### Aggregation Operations

Aggregations reduce data along an axis. `PandasQueryCompiler` implements aggregations through various patterns:

**Simple Aggregations** (sum, mean, min, max):
```python
def sum(self, axis, skipna, level, numeric_only, min_count, **kwargs):
    # Delegates to Reduce operation
    return self._modin_frame.reduce(
        axis=axis,
        function=lambda df: df.sum(skipna=skipna, numeric_only=numeric_only, min_count=min_count),
        ...
    )
```

**Complex Aggregations** (corr, cov):
These use specialized builders like `CorrCovBuilder` that coordinate multi-step operations:

```mermaid
graph TB
    CORR["df.corr()"]
    BUILDER["CorrCovBuilder"]
    STEP1["1. Compute means"]
    STEP2["2. Compute deviations"]
    STEP3["3. Compute products"]
    STEP4["4. Sum and normalize"]
    RESULT["Correlation matrix"]
    
    CORR --> BUILDER
    BUILDER --> STEP1
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> RESULT
```

**GroupBy Aggregations:**

GroupBy operations use the `GroupbyReduceImpl` which implements the split-apply-combine pattern:
```python
def groupby_sum(self, by, axis, groupby_kwargs, agg_args, agg_kwargs, **kwargs):
    return GroupbyReduceImpl.build_qc_method(pandas.core.groupby.DataFrameGroupBy.sum)(
        self, by=by, axis=axis, groupby_kwargs=groupby_kwargs, ...
    )
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:734-747](), [modin/core/storage_formats/pandas/aggregations.py:1-500](), [modin/core/storage_formats/pandas/groupby.py:1-300]()

## Metadata Management

Query compilers manage metadata (index, columns, dtypes) with support for lazy evaluation. This enables performance optimization by deferring expensive computations.

```mermaid
graph TB
    subgraph "Metadata Properties"
        INDEX["index<br/>(pandas.Index)"]
        COLS["columns<br/>(pandas.Index)"]
        DTYPES["dtypes<br/>(pandas.Series)"]
        AXLEN["get_axis_len(axis)<br/>(int)"]
    end
    
    subgraph "Lazy Flags"
        LRI["lazy_row_labels<br/>(bool)"]
        LRC["lazy_row_count<br/>(bool)"]
        LCL["lazy_column_labels<br/>(bool)"]
        LCC["lazy_column_count<br/>(bool)"]
        LCT["lazy_column_types<br/>(bool)"]
    end
    
    subgraph "Storage"
        FRAME["_modin_frame.index"]
        FCOLS["_modin_frame.columns"]
        FDTYPE["_modin_frame.dtypes"]
    end
    
    INDEX -.lazy if true.-> LRI
    INDEX --> FRAME
    COLS -.lazy if true.-> LCL
    COLS --> FCOLS
    DTYPES -.lazy if true.-> LCT
    DTYPES --> FDTYPE
    AXLEN -.lazy if true.-> LRC
    AXLEN -.lazy if true.-> LCC
```

**Property Accessors:**

The query compiler provides properties for accessing metadata:
```python
index: pandas.Index = property(_get_axis(0), _set_axis(0))
columns: pandas.Index = property(_get_axis(1), _set_axis(1))

@property
def dtypes(self) -> pandas.Series:
    return self._modin_frame.dtypes
```

**Lazy Evaluation:**

For `PandasQueryCompiler`, lazy properties delegate to `_modin_frame`:
```python
@property
def lazy_row_labels(self):
    return not self.frame_has_materialized_index

@property
def lazy_column_types(self):
    return not self.frame_has_materialized_dtypes
```

When metadata is lazy, operations avoid triggering computation until necessary. For example, `len(df)` may trigger index materialization if `lazy_row_count` is True.

Sources: [modin/core/storage_formats/pandas/query_compiler.py:304-367](), [modin/core/storage_formats/pandas/query_compiler.py:408-434]()

## Default to Pandas Fallback

When an operation is not implemented distributedly, the query compiler falls back to pandas. This ensures API completeness while allowing incremental implementation of distributed operations.

```mermaid
graph LR
    OP["Operation Call"]
    CHECK{"Implemented?"}
    DIST["Distributed Execution"]
    FALLBACK["default_to_pandas()"]
    TOPD["to_pandas()"]
    PANDOP["pandas operation"]
    FROMPD["from_pandas()"]
    RESULT["Result"]
    
    OP --> CHECK
    CHECK -->|Yes| DIST
    CHECK -->|No| FALLBACK
    DIST --> RESULT
    FALLBACK --> TOPD
    TOPD --> PANDOP
    PANDOP --> FROMPD
    FROMPD --> RESULT
```

**Fallback Implementation:**

```python
def default_to_pandas(self, pandas_op, *args, **kwargs) -> Self:
    """Execute operation by converting to pandas, applying operation, converting back."""
    op_name = getattr(pandas_op, "__name__", str(pandas_op))
    self._maybe_warn_on_default(message=op_name)  # Warning logged
    
    # Convert arguments to pandas
    args = try_cast_to_pandas(args)
    kwargs = try_cast_to_pandas(kwargs)
    
    # Execute on pandas
    result = pandas_op(try_cast_to_pandas(self), *args, **kwargs)
    
    # Convert result back to query compiler
    return self.__wrap_in_qc(result)
```

**Warning Configuration:**

The class-level flag `_should_warn_on_default_to_pandas` controls whether warnings are emitted. This can be configured via `modin.config.ProgressBar`:

```python
@classmethod
def _maybe_warn_on_default(cls, *, message: str = "", reason: str = "") -> None:
    if cls._should_warn_on_default_to_pandas:
        ErrorMessage.default_to_pandas(message=message, reason=reason)
```

**Common Fallback Scenarios:**
1. Operations with unsupported parameters
2. Complex operations not yet optimized for distribution
3. Operations on empty DataFrames (optimization)
4. Operations involving UDFs with complex behavior

Sources: [modin/core/storage_formats/base/query_compiler.py:290-321](), [modin/core/storage_formats/base/query_compiler.py:210-222](), [modin/pandas/base.py:544-626]()

## Backend Cost Calculation Interface

Query compilers provide cost calculation methods to support automatic backend switching. These methods enable the system to make intelligent decisions about when to move data between backends.

```mermaid
graph TB
    subgraph "Cost Methods"
        STC["stay_cost()<br/>Cost of executing here"]
        MTC["move_to_cost()<br/>Cost of moving to target"]
        MTMC["move_to_me_cost()<br/>Cost of receiving from source"]
    end
    
    subgraph "Decision Factors"
        ROWS["Row count<br/>(_max_shape()[0])"]
        MAXSIZE["Max size engine can handle<br/>(_engine_max_size())"]
        OVERHEAD["Per-row overhead<br/>(_OPERATION_PER_ROW_OVERHEAD)"]
        INIT["Initialization overhead<br/>(_OPERATION_INITIALIZATION_OVERHEAD)"]
        THRESH["Transfer threshold<br/>(_transfer_threshold())"]
    end
    
    subgraph "Cost Range"
        ZERO["COST_ZERO = 0"]
        LOW["COST_LOW = 250"]
        MED["COST_MEDIUM = 500"]
        HIGH["COST_HIGH = 750"]
        IMP["COST_IMPOSSIBLE = 1000"]
    end
    
    STC --> ROWS
    STC --> MAXSIZE
    STC --> OVERHEAD
    STC --> INIT
    
    MTC --> ROWS
    MTC --> THRESH
    
    MTMC --> ROWS
    MTMC --> MAXSIZE
```

**Cost Calculation Methods:**

1. **stay_cost**: Cost of executing the operation on the current backend
   ```python
   def stay_cost(self, api_cls_name, operation, arguments) -> Optional[int]:
       return self._stay_cost_rows(
           self._max_shape()[0],
           self._OPERATION_PER_ROW_OVERHEAD,
           self._engine_max_size(),
           self._OPERATION_INITIALIZATION_OVERHEAD,
       )
   ```

2. **move_to_cost**: Cost of transferring data to another backend
   ```python
   def move_to_cost(self, other_qc_type, api_cls_name, operation, arguments) -> Optional[int]:
       if isinstance(self, other_qc_type):
           return QCCoercionCost.COST_ZERO
       if self._transfer_threshold() <= 0:
           return QCCoercionCost.COST_ZERO
       cost = int((QCCoercionCost.COST_IMPOSSIBLE * self._max_shape()[0] 
                   / self._transfer_threshold()))
       return min(cost, QCCoercionCost.COST_IMPOSSIBLE)
   ```

3. **move_to_me_cost**: Cost of receiving data from another backend
   ```python
   @classmethod
   def move_to_me_cost(cls, other_qc, api_cls_name, operation, arguments) -> Optional[int]:
       row_count = other_qc._max_shape()[0]
       return cls._stay_cost_rows(row_count, cls._OPERATION_PER_ROW_OVERHEAD,
                                   cls._engine_max_size(), 
                                   cls._OPERATION_INITIALIZATION_OVERHEAD)
   ```

**Cost Calculation Formula:**
```python
def _stay_cost_rows(cls, rows, per_row_overhead, max_size, op_init_overhead) -> int:
    if rows > max_size:
        return COST_IMPOSSIBLE
    cost_all_rows = rows * per_row_overhead
    normalized_cost = (cost_all_rows / max_size) * COST_IMPOSSIBLE
    total_cost = normalized_cost + op_init_overhead
    return min(int(total_cost), COST_IMPOSSIBLE)
```

These costs are used by `QueryCompilerCaster` to make backend switching decisions. See [Backend Switching and Cost Calculation](#5.2) for details on how these costs are used.

Sources: [modin/core/storage_formats/base/query_compiler.py:324-506](), [modin/core/storage_formats/base/query_compiler.py:116-140](), [modin/core/storage_formats/base/query_compiler.py:376-407]()

## Query Compiler Method Categories

`BaseQueryCompiler` defines over 400 methods organized into functional categories. Here's a breakdown of the major categories:

| Category | Example Methods | Implementation Location |
|----------|----------------|------------------------|
| **Binary Operations** | `add`, `sub`, `mul`, `eq`, `gt`, `lt` | [query_compiler.py:535-605]() |
| **Unary Operations** | `abs`, `sqrt`, `log`, `round` | Map operations |
| **Reductions** | `sum`, `mean`, `min`, `max`, `std`, `var` | Reduce operations |
| **Indexing** | `getitem`, `setitem`, `loc`, `iloc` | [query_compiler.py:2000-2500]() |
| **Joins** | `merge`, `join`, `concat` | [query_compiler.py:657-709]() |
| **Reindexing** | `reindex`, `reset_index`, `set_index` | [query_compiler.py:713-920]() |
| **Sorting** | `sort_values`, `sort_index`, `nlargest`, `nsmallest` | [query_compiler.py:3000-3200]() |
| **GroupBy** | `groupby_sum`, `groupby_mean`, `groupby_agg` | [groupby.py:1-500]() |
| **String Operations** | `str_upper`, `str_contains`, `str_split` | String accessor methods |
| **DateTime Operations** | `dt_year`, `dt_month`, `dt_strftime` | DateTime accessor methods |
| **I/O Operations** | `to_csv`, `to_parquet`, `to_sql` | I/O dispatcher layer |
| **Window Operations** | `rolling_sum`, `expanding_mean` | Window operations |
| **Filling** | `fillna`, `ffill`, `bfill`, `interpolate` | [query_compiler.py:1500-1700]() |
| **Reshaping** | `pivot`, `melt`, `stack`, `unstack` | [query_compiler.py:3500-3800]() |

**Method Naming Conventions:**
- DataFrame methods: `method_name` (e.g., `sum`, `merge`)
- Series-specific methods: `series_method_name` (e.g., `series_eq`, `series_corr`)
- GroupBy methods: `groupby_method_name` (e.g., `groupby_sum`, `groupby_mean`)
- Accessor methods: `accessor_method_name` (e.g., `str_upper`, `dt_year`)

Sources: [modin/core/storage_formats/base/query_compiler.py:1-4000](), [modin/core/storage_formats/pandas/query_compiler.py:1-8000]()

## Relationship with PandasDataframe

The query compiler maintains a tight relationship with `PandasDataframe`, which manages the actual partition structure:

```mermaid
graph TB
    subgraph "PandasQueryCompiler"
        QC["PandasQueryCompiler"]
        MF_REF["_modin_frame"]
    end
    
    subgraph "PandasDataframe"
        PDF["PandasDataframe"]
        PARTS["_partitions<br/>(2D NumPy array)"]
        INDEX["_index_cache<br/>(ModinIndex)"]
        COLS["_columns_cache<br/>(ModinIndex)"]
        DTYPES["_dtypes<br/>(ModinDtypes)"]
    end
    
    subgraph "Operations"
        BINOP["n_ary_op()<br/>Binary operations"]
        MAP["map()<br/>Map operations"]
        REDUCE["reduce()<br/>Reductions"]
        APPLY["apply_full_axis()<br/>Axis operations"]
    end
    
    MF_REF --> PDF
    PDF --> PARTS
    PDF --> INDEX
    PDF --> COLS
    PDF --> DTYPES
    
    QC --> BINOP
    QC --> MAP
    QC --> REDUCE
    QC --> APPLY
    
    BINOP --> PDF
    MAP --> PDF
    REDUCE --> PDF
    APPLY --> PDF
```

**Key Methods Called on _modin_frame:**

1. **n_ary_op**: Operations involving multiple DataFrames
   ```python
   def merge(self, right, **kwargs):
       return MergeImpl.row_axis_merge(self, right, kwargs)
   # Internally calls self._modin_frame.n_ary_op(...)
   ```

2. **map**: Apply function to each partition
   ```python
   def abs(self):
       return self._modin_frame.map(lambda df: df.abs())
   ```

3. **reduce**: Aggregate along axis
   ```python
   def sum(self, axis, **kwargs):
       return self._modin_frame.reduce(
           axis=axis,
           function=lambda df: df.sum(**kwargs)
       )
   ```

4. **apply_full_axis**: Operations requiring full axis visibility
   ```python
   def sort_values(self, by, axis, **kwargs):
       return self._modin_frame.apply_full_axis(
           axis=axis,
           func=lambda df: df.sort_values(by=by, **kwargs)
       )
   ```

**Metadata Synchronization:**

Query compiler metadata properties delegate to the frame:
```python
@property
def index(self) -> pandas.Index:
    return self._modin_frame.index

@index.setter
def index(self, new_index):
    self._modin_frame.index = new_index
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:297-302](), [modin/core/storage_formats/pandas/query_compiler.py:408-428](), [modin/core/dataframe/pandas/dataframe/dataframe.py:1-3000]()

## NativeQueryCompiler

`NativeQueryCompiler` is a lightweight implementation that directly wraps a pandas DataFrame without partitioning. It's used for small datasets where distributed execution overhead outweighs benefits.

```mermaid
graph LR
    subgraph "NativeQueryCompiler"
        NQC["NativeQueryCompiler"]
        PDF_REF["_pandas_frame<br/>(pandas.DataFrame)"]
    end
    
    subgraph "Direct Pandas Operations"
        TOPD["to_pandas()<br/>returns _pandas_frame"]
        FROMPD["from_pandas()<br/>stores pandas.DataFrame"]
        OPS["All operations<br/>execute directly on pandas"]
    end
    
    NQC --> PDF_REF
    NQC --> TOPD
    NQC --> FROMPD
    NQC --> OPS
```

**Key Characteristics:**

1. **No Partitioning**: Stores entire DataFrame in memory as single pandas object
2. **Direct Execution**: Operations execute directly on pandas without translation
3. **Small Data Optimization**: Used when data fits comfortably in memory
4. **Fallback Path**: Can be used as fallback for failed distributed operations

**Implementation Pattern:**
```python
class NativeQueryCompiler(BaseQueryCompiler):
    def __init__(self, pandas_frame: pandas.DataFrame):
        self._pandas_frame = pandas_frame
    
    def to_pandas(self) -> pandas.DataFrame:
        return self._pandas_frame
    
    @classmethod
    def from_pandas(cls, df: pandas.DataFrame, data_cls):
        return cls(df.copy())
    
    def add(self, other, **kwargs):
        result = self._pandas_frame.add(other.to_pandas(), **kwargs)
        return self.__constructor__(result)
```

**When NativeQueryCompiler is Used:**
- Data smaller than threshold (typically < 1MB)
- Operations on result of `default_to_pandas()`
- Explicit user request via `modin.config.Engine.put("native")`
- Automatic switching based on cost calculations

Sources: [modin/core/storage_formats/native/query_compiler.py:1-200]() (implied), architecture diagrams

## Query Compiler Construction Patterns

Query compilers are created through several patterns:

**1. From Pandas:**
```python
qc = PandasQueryCompiler.from_pandas(pandas_df, PandasDataframe)
```

**2. From Existing Frame:**
```python
def copy(self):
    return self.__constructor__(self._modin_frame.copy(), self._shape_hint)
```

**3. From Operation Result:**
```python
def add(self, other, **kwargs):
    new_frame = self._modin_frame.n_ary_op(add_func, [other._modin_frame])
    return self.__constructor__(new_frame)
```

**4. From I/O:**
```python
# In read_csv dispatcher
partitions = parallel_read_csv(...)
frame = PandasDataframe(partitions, index, columns, dtypes)
qc = PandasQueryCompiler(frame)
```

**Constructor Pattern:**

Query compilers use `__constructor__` property for type preservation:
```python
@cached_property
def __constructor__(self) -> type[Self]:
    return type(self)

# Usage in methods
def operation(self):
    result_frame = ...
    return self.__constructor__(result_frame)  # Returns same type as self
```

This pattern ensures subclasses of `PandasQueryCompiler` properly propagate their type through operation chains.

Sources: [modin/core/storage_formats/pandas/query_compiler.py:385-391](), [modin/core/storage_formats/pandas/query_compiler.py:465-502]()

---

