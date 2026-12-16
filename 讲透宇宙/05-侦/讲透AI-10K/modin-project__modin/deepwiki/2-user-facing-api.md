<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 2 User-Facing API · fetched 2026-11-19 -->

# User-Facing API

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



The user-facing API is Modin's pandas-compatible interface that users interact with when working with distributed dataframes. This API is designed to be a drop-in replacement for pandas, allowing users to import `modin.pandas` instead of `pandas` and get distributed computation with minimal code changes.

## API Structure Overview

The user-facing API consists primarily of the `DataFrame` and `Series` classes, which inherit common functionality from `BasePandasDataset`. These classes mirror the pandas API while delegating actual computation to the query compiler layer.

**Class Hierarchy**

```mermaid
classDiagram
    class BasePandasDataset {
        +_query_compiler: BaseQueryCompiler
        +_siblings: list
        +index: pandas.Index
        +_create_or_update_from_compiler()
        +_binary_op()
        +_default_to_pandas()
        +_reduce_dimension()
        +_validate_other()
        +aggregate()
        +apply()
    }
    
    class DataFrame {
        +columns: pandas.Index
        +ndim: int
        +dtypes: pandas.Series
        +empty: bool
        +shape: tuple
        +T: DataFrame
        +groupby()
        +merge()
        +join()
        +pivot_table()
        +transpose()
    }
    
    class Series {
        +name: Hashable
        +dtype
        +_parent: DataFrame
        +_parent_axis: int
        +to_frame()
        +to_list()
        +value_counts()
    }
    
    BasePandasDataset <|-- DataFrame
    BasePandasDataset <|-- Series
    BasePandasDataset o-- BaseQueryCompiler
```

Sources:
- [modin/pandas/base.py:209-243](modin/pandas/base.py)
- [modin/pandas/dataframe.py:98-142](modin/pandas/dataframe.py)
- [modin/pandas/series.py:84-115](modin/pandas/series.py)

## DataFrame Class

The `DataFrame` class is Modin's distributed representation of `pandas.DataFrame`. It provides the same API as pandas while internally dividing data into partitions for parallel computation.

**Key Components**

| Component | Type | Description |
|-----------|------|-------------|
| `_query_compiler` | `BaseQueryCompiler` | Handles the actual data operations and partitioning |
| `_siblings` | `list` | Other dataframes sharing the same query compiler (for shallow copies) |
| `columns` | `pandas.Index` | Column labels, accessed via `_get_columns()` and `_set_columns()` |
| `index` | `pandas.Index` | Row labels, inherited from `BasePandasDataset` |
| `dtypes` | `pandas.Series` | Data types of each column |

**Constructor Parameters**

The `DataFrame.__init__` method accepts:
- `data`: DataFrame, Series, pandas.DataFrame, ndarray, Iterable, or dict
- `index`: Index or array-like (optional)
- `columns`: Index or array-like (optional)
- `dtype`: str, np.dtype, or pandas.ExtensionDtype (optional)
- `copy`: bool (optional)
- `query_compiler`: BaseQueryCompiler (optional, internal use)

**Prioritization Logic**: When both `data` and `query_compiler` are provided, the constructor prioritizes:
1. Modin DataFrame or Series passed as `data`
2. Query compiler from the `query_compiler` parameter
3. Various pandas/NumPy/Python data structures passed as `data`

Sources:
- [modin/pandas/dataframe.py:98-269](modin/pandas/dataframe.py)
- [modin/pandas/dataframe.py:313-343](modin/pandas/dataframe.py)

## Series Class

The `Series` class is Modin's distributed representation of `pandas.Series`. Like DataFrame, it provides pandas-compatible API while utilizing distributed computation.

**Key Components**

| Component | Type | Description |
|-----------|------|-------------|
| `_query_compiler` | `BaseQueryCompiler` | Columnarized query compiler (single column) |
| `name` | `Hashable` | Series name, accessed via `_get_name()` and `_set_name()` |
| `_parent` | `DataFrame` | Parent dataframe if Series was derived from one |
| `_parent_axis` | `int` | Axis used to select this series (0 for row, 1 for column) |
| `dtype` | Data type of the series |

**Special Behavior**

The Series class has special handling for:
- **Name property**: Returns `None` if the internal name is `MODIN_UNNAMED_SERIES_LABEL` [modin/pandas/series.py:186-197]()
- **Attribute access**: Attempts to access index labels as attributes via `__getattr__` [modin/pandas/series.py:380-402]()
- **Array protocol**: Implements `__array__()` to return flattened numpy array [modin/pandas/series.py:249-252]()
- **Parent tracking**: Maintains reference to parent DataFrame for propagating updates

Sources:
- [modin/pandas/series.py:84-184](modin/pandas/series.py)
- [modin/pandas/series.py:186-223](modin/pandas/series.py)

## BasePandasDataset: Common Functionality

`BasePandasDataset` is the abstract base class that provides common functionality for both DataFrame and Series. It implements operations that work identically for both types, delegating to the query compiler for distributed execution.

**Core Responsibilities**

| Method | Purpose |
|--------|---------|
| `_create_or_update_from_compiler()` | Abstract method for creating/updating from a query compiler |
| `_binary_op(op, other, **kwargs)` | Handles binary operations like add, sub, mul, etc. |
| `_default_to_pandas(op, *args, **kwargs)` | Falls back to pandas for unimplemented operations |
| `_validate_other(other, axis, ...)` | Validates operands in inter-dataframe operations |
| `_reduce_dimension(query_compiler)` | Reduces DataFrame to Series or Series to scalar |
| `_build_repr_df(num_rows, num_cols)` | Builds pandas DataFrame for string representation |

**Key Properties and Attributes**

- `_query_compiler`: The query compiler instance that manages distributed operations
- `_siblings`: List of other DataFrame/Series objects sharing the same query compiler
- `index`: Row labels (property with getter/setter)
- `_is_dataframe`: Cached property indicating if this is a DataFrame
- `__constructor__`: Cached property returning the class constructor

Sources:
- [modin/pandas/base.py:209-263](modin/pandas/base.py)
- [modin/pandas/base.py:265-334](modin/pandas/base.py)
- [modin/pandas/base.py:485-542](modin/pandas/base.py)

## Operation Delegation Pattern

User-facing API methods delegate to the query compiler through a consistent pattern. Understanding this pattern is key to understanding how Modin operations work.

**Method Delegation Flow**

```mermaid
sequenceDiagram
    participant User
    participant DF as "DataFrame/Series"
    participant BPD as "BasePandasDataset"
    participant QC as "Query Compiler"
    participant Result as "New DataFrame/Series"
    
    User->>DF: "df.sum()"
    DF->>BPD: "sum() inherited method"
    BPD->>QC: "_query_compiler.sum()"
    
    alt "Operation Implemented"
        QC->>QC: "Execute distributed operation"
        QC-->>BPD: "new_query_compiler"
        BPD->>Result: "_create_or_update_from_compiler(new_qc)"
        Result-->>User: "result"
    else "Operation Not Implemented"
        QC->>BPD: "_default_to_pandas()"
        BPD->>BPD: "Convert to pandas"
        BPD->>BPD: "Execute on pandas"
        BPD->>BPD: "Convert back to Modin"
        BPD-->>User: "result (with warning)"
    end
```

**Common Operation Patterns**

| Operation Type | Implementation Location | Example Methods |
|----------------|------------------------|-----------------|
| Binary operations | `BasePandasDataset._binary_op()` | `add`, `sub`, `mul`, `div` |
| Aggregations | Query compiler, wrapped by BasePandasDataset | `sum`, `mean`, `std`, `count` |
| Indexing | `_LocIndexer`, `_iLocIndexer` classes | `loc`, `iloc` |
| GroupBy | `DataFrameGroupBy` class | `groupby().agg()` |
| String operations | Query compiler via `str` accessor | `str.upper()`, `str.contains()` |
| DateTime operations | Query compiler via `dt` accessor | `dt.year`, `dt.floor()` |

Sources:
- [modin/pandas/base.py:485-542](modin/pandas/base.py)
- [modin/pandas/base.py:544-626](modin/pandas/base.py)
- [modin/pandas/base.py:707-733](modin/pandas/base.py)

## Binary Operations Implementation

Binary operations (like `add`, `sub`, `mul`) follow a standardized pattern implemented in `BasePandasDataset._binary_op()`.

**Binary Operation Flow**

```mermaid
graph TB
    UserCall["User: df.add(other)"]
    ValidateOther["_validate_other(other, axis)"]
    BinaryOp["_binary_op('add', other, **kwargs)"]
    QCOp["query_compiler.add(other_qc, **kwargs)"]
    CreateResult["_create_or_update_from_compiler(new_qc)"]
    
    UserCall --> BinaryOp
    BinaryOp --> ValidateOther
    ValidateOther --> QCOp
    QCOp --> CreateResult
    CreateResult --> Return["Return DataFrame/Series"]
    
    ValidateOther -.Check dtype compatibility.-> ValidateOther
    ValidateOther -.Check axis alignment.-> ValidateOther
```

**Key Steps**:
1. **Validation**: `_validate_other()` ensures operands are compatible in terms of shape and dtypes
2. **Axis handling**: Determines which axis to operate along
3. **Query compiler call**: Delegates to the query compiler's binary operation method
4. **Result creation**: Wraps the resulting query compiler in a new DataFrame/Series

Sources:
- [modin/pandas/base.py:485-542](modin/pandas/base.py)
- [modin/pandas/base.py:336-439](modin/pandas/base.py)
- [modin/pandas/dataframe.py:642-655](modin/pandas/dataframe.py)

## Default-to-Pandas Mechanism

When an operation is not yet implemented in Modin's distributed execution layer, the system falls back to pandas through the `_default_to_pandas()` method.

**Default-to-Pandas Process**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant MAPI as "Modin Pandas API"
    participant DF as "DataFrame"
    participant QC as "Query Compiler"
    participant MF as "PandasDataframe"
    participant PM as "Partition Manager"
    participant Parts as "Partitions"
    participant Engine as "Execution Engine"
    
    User->>MAPI: df.operation(args)
    MAPI->>DF: operation(args)
    DF->>QC: operation(args)
    
    alt New operation
        QC->>MF: Execute distributed operation
        MF->>PM: Apply to partitions
        PM->>Parts: Execute on each partition
        Parts->>Engine: Submit tasks
        Engine-->>Parts: Return results
        Parts-->>PM: Collect results
        PM-->>MF: Combine results
        MF-->>QC: Create new Query Compiler
        QC-->>DF: Return result
        DF-->>MAPI: Return DataFrame/Series
        MAPI-->>User: Return result
    else Default to pandas
        QC->>QC: default_to_pandas
        QC->>QC: Convert to pandas & execute
        QC-->>DF: Return result
        DF-->>MAPI: Return DataFrame/Series
        MAPI-->>User: Return result
    end
```

Sources:
- [modin/pandas/base.py:491-633](modin/pandas/base.py)
- [modin/core/storage_formats/pandas/query_compiler.py:400-550](modin/core/storage_formats/pandas/query_compiler.py)

## Execution Engines

Modin supports multiple execution engines that determine how partitioned tasks are executed:

- **Ray**: Distributed Python framework with task-based parallel execution
- **Dask**: Parallel computing library with task scheduling
- **Unidist**: Unified distributed computing interface supporting both Ray and Dask
- **Python**: Single-machine reference implementation

Each engine has its own partition implementation but shares the same high-level API and query compilation process.

## Summary

Modin's architecture is designed for modularity and flexibility, with clear separation between:

1. **User API Layer**: DataFrame and Series classes providing pandas-compatible interface
2. **Query Compilation Layer**: Translates pandas operations to distributed execution
3. **Data Management Layer**: Handles data storage and partitioning
4. **Execution Layer**: Runs operations across multiple partitions using various execution engines
5. **Metadata Management**: Efficiently handles index and dtype information

This layered architecture enables Modin to achieve distributed performance while maintaining pandas API compatibility, with different execution engines plugged in as needed for various deployment scenarios.

---

