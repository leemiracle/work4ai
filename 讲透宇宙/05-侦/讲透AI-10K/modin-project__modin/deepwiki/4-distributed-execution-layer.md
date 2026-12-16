<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 4 Distributed Execution Layer · fetched 2026-11-19 -->

# Distributed Execution Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release_notes/release_notes-0.16.0.rst](docs/release_notes/release_notes-0.16.0.rst)
- [modin/core/dataframe/algebra/__init__.py](modin/core/dataframe/algebra/__init__.py)
- [modin/core/dataframe/algebra/default2pandas/groupby.py](modin/core/dataframe/algebra/default2pandas/groupby.py)
- [modin/core/dataframe/algebra/groupby.py](modin/core/dataframe/algebra/groupby.py)
- [modin/core/dataframe/pandas/dataframe/dataframe.py](modin/core/dataframe/pandas/dataframe/dataframe.py)
- [modin/core/dataframe/pandas/dataframe/utils.py](modin/core/dataframe/pandas/dataframe/utils.py)
- [modin/core/dataframe/pandas/metadata/__init__.py](modin/core/dataframe/pandas/metadata/__init__.py)
- [modin/core/dataframe/pandas/metadata/dtypes.py](modin/core/dataframe/pandas/metadata/dtypes.py)
- [modin/core/dataframe/pandas/metadata/index.py](modin/core/dataframe/pandas/metadata/index.py)
- [modin/core/dataframe/pandas/partitioning/partition_manager.py](modin/core/dataframe/pandas/partitioning/partition_manager.py)
- [modin/core/dataframe/pandas/utils.py](modin/core/dataframe/pandas/utils.py)
- [modin/tests/pandas/test_io.py](modin/tests/pandas/test_io.py)

</details>



The Distributed Execution Layer sits between the Query Compiler and Backend Engines in Modin's architecture. This layer is responsible for managing the physical distribution of data across partitions, orchestrating distributed operations, and maintaining metadata caches to minimize unnecessary computation.

The key components of this layer are:
- `PandasDataframe` - manages 2D arrays of partitions and metadata caches
- `PandasDataframePartitionManager` - provides distributed operations (map, reduce, broadcast, etc.)
- `ModinIndex` and `ModinDtypes` - lazy metadata evaluation
- Partition objects - concrete data blocks and virtual partition compositions

```mermaid
flowchart TB
    subgraph "Query Compiler Layer"
        QC["PandasQueryCompiler"]
    end

    subgraph "Distributed Execution Layer"
        PDF["PandasDataframe<br/>_partitions: np.ndarray<br/>_index_cache: ModinIndex<br/>_columns_cache: ModinIndex<br/>_dtypes: ModinDtypes"]
        PM["PandasDataframePartitionManager<br/>map_partitions()<br/>broadcast_apply()<br/>groupby_reduce()<br/>concat()"]
        
        subgraph "Metadata"
            MI["ModinIndex<br/>Lazy index evaluation"]
            MD["ModinDtypes<br/>Lazy dtype evaluation"]
            DD["DtypesDescriptor<br/>Partial dtype knowledge"]
        end
        
        subgraph "Partitions"
            BP["Block Partitions<br/>Concrete data blocks"]
            VP["Virtual Partitions<br/>Row/Column spans"]
        end
    end

    subgraph "Backend Engines"
        BE["Ray / Dask / Unidist / Python"]
    end

    QC --> PDF
    PDF --> PM
    PDF --> MI
    PDF --> MD
    MD --> DD
    PM --> BP
    PM --> VP
    BP --> BE
    VP --> BE
```

Sources:
- modin/core/dataframe/pandas/dataframe/dataframe.py
- modin/core/dataframe/pandas/partitioning/partition_manager.py
- modin/core/dataframe/pandas/metadata/index.py
- modin/core/dataframe/pandas/metadata/dtypes.py

## Overview

The Distributed Execution Layer abstracts the partitioned representation of DataFrames from the Query Compiler, which operates on logical operations. This layer translates logical operations into distributed execution patterns that work across multiple partitions.

**Data Distribution**: Data is stored in a 2D NumPy array of partition objects (`PandasDataframe._partitions`). Each partition holds a fragment of the DataFrame (a pandas DataFrame). Operations are applied to partitions in parallel through the backend engine.

**Lazy Metadata**: The layer maintains caches for index, columns, and dtypes that are computed lazily. This avoids triggering expensive computations until the metadata is actually needed. Metadata is synchronized across partitions through deferred propagation.

**Operation Patterns**: The `PandasDataframePartitionManager` provides several operation patterns:
- `map_partitions` - apply function to each partition independently
- `broadcast_apply` - broadcast one DataFrame to another and apply binary function
- `map_axis_partitions` - apply function along an axis (row-wise or column-wise)
- `groupby_reduce` - MapReduce pattern for groupby aggregations
- `concat` - concatenate multiple DataFrames

Sources:
- [modin/core/dataframe/pandas/dataframe/dataframe.py:82-189]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:95-111]()

## PandasDataframe

`PandasDataframe` is an abstract class that represents DataFrames using the pandas storage format. It manages the 2D partitioned structure and provides methods for common DataFrame operations.

**Class Structure**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `_partitions` | `np.ndarray` | 2D array of partition objects |
| `_index_cache` | `ModinIndex` | Cached/lazy index |
| `_columns_cache` | `ModinIndex` | Cached/lazy columns |
| `_dtypes` | `ModinDtypes` | Cached/lazy dtypes |
| `_row_lengths_cache` | `list[int]` | Heights of each row partition |
| `_column_widths_cache` | `list[int]` | Widths of each column partition |
| `_deferred_index` | `bool` | Flag for deferred index sync |
| `_deferred_column` | `bool` | Flag for deferred column sync |

```mermaid
classDiagram
    class PandasDataframe {
        +np.ndarray _partitions
        +ModinIndex _index_cache
        +ModinIndex _columns_cache
        +ModinDtypes _dtypes
        +list _row_lengths_cache
        +list _column_widths_cache
        +bool _deferred_index
        +bool _deferred_column
        
        +take_2d_labels_or_positional()
        +map_partitions()
        +broadcast_apply()
        +tree_reduce()
        +synchronize_labels()
        +_propagate_index_objs()
    }
    
    class ModinIndex {
        +get()
        +is_materialized
        +copy()
    }
    
    class ModinDtypes {
        +get()
        +is_materialized
        +set_index()
    }
    
    class PandasDataframePartitionManager {
        +map_partitions()
        +broadcast_apply()
        +groupby_reduce()
        +concat()
    }
    
    PandasDataframe --> ModinIndex
    PandasDataframe --> ModinDtypes
    PandasDataframe --> PandasDataframePartitionManager
```

**Key Methods**:

- `__init__()` - constructs PandasDataframe with partitions and metadata
- `take_2d_labels_or_positional()` - selects rows/columns by label or position
- `synchronize_labels()` - marks index/columns for deferred propagation
- `_propagate_index_objs()` - applies index/column objects to partitions lazily
- `_filter_empties()` - removes empty partitions to avoid excess computation
- `_validate_axes_lengths()` - validates that cached lengths match actual data

Sources:
- [modin/core/dataframe/pandas/dataframe/dataframe.py:82-189]()
- [modin/core/dataframe/pandas/dataframe/dataframe.py:230-342]()
- [modin/core/dataframe/pandas/dataframe/dataframe.py:516-814]()

## Partition Structure

Data in `PandasDataframe` is stored as a 2D NumPy array where each element is a partition object. Partitions come in two types:

**Block Partitions**: Concrete data blocks that hold actual pandas DataFrames. These are the fundamental units of data storage.

**Virtual Partitions**: Compositions that span multiple block partitions. There are two types:
- **Column Partitions** - span full column axis (all rows, subset of columns)
- **Row Partitions** - span full row axis (all columns, subset of rows)

Virtual partitions enable efficient axis-wise operations without physically reorganizing data.

```mermaid
flowchart TB
    subgraph "Block Partitions (2D Grid)"
        B00["Block[0,0]"]
        B01["Block[0,1]"]
        B02["Block[0,2]"]
        B10["Block[1,0]"]
        B11["Block[1,1]"]
        B12["Block[1,2]"]
    end
    
    subgraph "Virtual Column Partitions"
        C0["Col[0]<br/>spans B00, B10"]
        C1["Col[1]<br/>spans B01, B11"]
        C2["Col[2]<br/>spans B02, B12"]
    end
    
    subgraph "Virtual Row Partitions"
        R0["Row[0]<br/>spans B00, B01, B02"]
        R1["Row[1]<br/>spans B10, B11, B12"]
    end
    
    B00 -.-> C0
    B10 -.-> C0
    B01 -.-> C1
    B11 -.-> C1
    B02 -.-> C2
    B12 -.-> C2
    
    B00 -.-> R0
    B01 -.-> R0
    B02 -.-> R0
    B10 -.-> R1
    B11 -.-> R1
    B12 -.-> R1
```

**Partition Lifecycle**:

1. **Creation**: Partitions are created by I/O operations or from pandas DataFrames
2. **Operations**: Functions are applied via `apply()` method, potentially adding to call queue
3. **Materialization**: Results are retrieved via `to_pandas()` or `get()` when needed
4. **Cleanup**: Empty partitions are filtered out via `_filter_empties()`

**Dynamic vs Static Partitioning**: The system supports both static partitioning (fixed partition boundaries) and dynamic partitioning (adaptive boundaries based on data distribution). This is controlled by the `DynamicPartitioning` configuration.

Sources:
- [modin/core/dataframe/pandas/dataframe/dataframe.py:161-189]()
- [modin/core/dataframe/pandas/dataframe/dataframe.py:865-914]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:216-300]()

## Partition Manager Operations

`PandasDataframePartitionManager` provides the core distributed operations for manipulating partitioned DataFrames. It is an abstract base class with engine-specific implementations.

**Operation Categories**:

| Operation Type | Methods | Description |
|----------------|---------|-------------|
| Element-wise | `map_partitions()`, `lazy_map_partitions()` | Apply function to each partition independently |
| Axis-wise | `map_axis_partitions()`, `broadcast_axis_partitions()` | Apply function along row or column axis |
| Broadcast | `broadcast_apply()`, `broadcast_apply_select_indices()` | Broadcast one frame to another |
| Reduction | `groupby_reduce()` | MapReduce pattern for aggregations |
| Concatenation | `concat()` | Combine multiple DataFrames |

### map_partitions

Applies a function to each partition independently. With `DynamicPartitioning` enabled, it intelligently chooses between block-wise and axis-wise execution.

```mermaid
sequenceDiagram
    participant PM as "PartitionManager"
    participant Config as "DynamicPartitioning"
    participant Axis as "axis_partition()"
    participant Block as "base_map_partitions()"
    
    PM->>Config: Check DynamicPartitioning
    alt Dynamic enabled
        PM->>PM: Choose axis (rows vs cols)
        PM->>Axis: map_axis_partitions()
        Note over Axis: Combine partitions along axis,<br/>then split for parallelism
    else Static
        PM->>Block: base_map_partitions()
        Note over Block: Apply to each block<br/>independently
    end
```

**Example Usage**:
```python
# Apply function to each partition
new_partitions = cls.map_partitions(
    partitions=frame._partitions,
    map_func=lambda df: df.fillna(0),
)
```

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:706-769]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:615-654]()

### broadcast_apply

Broadcasts one DataFrame to another and applies a binary operation. The right DataFrame is broadcasted to each partition of the left DataFrame.

```mermaid
flowchart LR
    subgraph "Left Frame (3x3)"
        L00["L[0,0]"]
        L01["L[0,1]"]
        L02["L[0,2]"]
        L10["L[1,0]"]
        L11["L[1,1]"]
        L12["L[1,2]"]
        L20["L[2,0]"]
        L21["L[2,1]"]
        L22["L[2,2]"]
    end
    
    subgraph "Right Frame (1x3) - Broadcasted"
        R0["R[0]"]
        R1["R[1]"]
        R2["R[2]"]
    end
    
    R0 -.->|broadcast| L00
    R0 -.->|broadcast| L10
    R0 -.->|broadcast| L20
    
    R1 -.->|broadcast| L01
    R1 -.->|broadcast| L11
    R1 -.->|broadcast| L21
    
    R2 -.->|broadcast| L02
    R2 -.->|broadcast| L12
    R2 -.->|broadcast| L22
```

**Example Usage**:
```python
# Broadcast right to left and apply addition
result = cls.broadcast_apply(
    axis=0,  # broadcast along rows
    apply_func=lambda left, right: left + right,
    left=left_partitions,
    right=right_partitions,
)
```

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:658-704]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:443-494]()

### groupby_reduce

Implements the MapReduce pattern for groupby aggregations. The map phase groups data and applies the map function, then the reduce phase combines groups across partitions.

```mermaid
flowchart TB
    subgraph "Map Phase"
        P0["Partition 0"]
        P1["Partition 1"]
        P2["Partition 2"]
        
        P0 --> M0["groupby().map_func()"]
        P1 --> M1["groupby().map_func()"]
        P2 --> M2["groupby().map_func()"]
    end
    
    subgraph "Shuffle/Reduce Phase"
        M0 --> S0["Shuffle by group"]
        M1 --> S1["Shuffle by group"]
        M2 --> S2["Shuffle by group"]
        
        S0 --> R0["reduce_func()"]
        S1 --> R0
        S2 --> R0
    end
    
    R0 --> Result["Final Result"]
```

**Implementation Details**:

The `groupby_reduce()` method:
1. Broadcasts `by` partitions to data partitions if needed
2. Applies map function with `broadcast_apply()` or `map_partitions()`
3. Uses `map_axis_partitions()` with reduce function to combine groups
4. Maintains group ordering through index levels

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:303-357]()
- [modin/core/dataframe/algebra/groupby.py:302-450]()

### Dynamic Partitioning

When `DynamicPartitioning` is enabled, the partition manager adaptively chooses between block-wise and axis-wise execution strategies based on partition layout and CPU count.

**Decision Logic**:

```python
if abs(partitions.shape[0] - CpuCount.get()) < abs(partitions.shape[1] - CpuCount.get()):
    axis = 1  # Row-wise is closer to CPU count
else:
    axis = 0  # Column-wise is closer to CPU count
```

**Partitioning Strategies**:

| Strategy | Description | When Used |
|----------|-------------|-----------|
| Static | Fixed partition boundaries | `DynamicPartitioning=False` |
| Block-wise | Each block processed independently | Small operations, balanced data |
| Axis-wise | Combine along axis, then split | Better CPU utilization |
| Dynamic | Adaptive choice | `DynamicPartitioning=True` |

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:734-768]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:684-703]()

## Engine Selection and Configuration

Modin allows you to select and configure the execution engine based on your needs.

### Selecting an Engine

The execution engine can be selected through environment variables or at runtime:

```python
# Using environment variable
# export MODIN_ENGINE=ray  # Before starting Python

# Or at runtime (must be done before importing modin.pandas)
import modin
modin.config.Engine.put("ray")  # Options: "Ray", "Dask", "Unidist", "Python"

# Then import modin.pandas
import modin.pandas as pd
```

### Engine-Specific Configuration

Each engine has its own configuration options:

- **Ray**: Number of CPUs, object store memory size, custom resources
- **Dask**: Number of workers, threads per worker, memory limits
- **Unidist**: Currently only supports MPI backend
- **Python**: No specific configuration options

```mermaid
flowchart TD
    subgraph "Configuration System"
        EngineParam["Engine Parameter"]
        CPUParam["CpuCount Parameter"]
        NPartitionsParam["NPartitions Parameter"]
        MemoryParam["Memory Parameter"]
    end

    subgraph "Engine Selection"
        EngineParam -->|"configures"| SelectedEngine["Selected Engine"]
    end

    subgraph "Engine Configuration"
        CPUParam -->|"configures"| Workers["Worker Count"]
        NPartitionsParam -->|"configures"| Partitioning["Data Partitioning"]
        MemoryParam -->|"configures"| ResourceAllocation["Resource Allocation"]
    end

    SelectedEngine -->|"initializes"| Ray
    SelectedEngine -->|"initializes"| Dask
    SelectedEngine -->|"initializes"| Unidist
    SelectedEngine -->|"initializes"| Python
```

Sources:
- modin/core/execution/ray/common/utils.py
- modin/core/execution/dask/common/utils.py
- modin/core/execution/unidist/common/utils.py
- modin/core/execution/utils.py

### Lazy Execution Mode

Ray engine supports lazy execution mode to batch operations:

```python
# Using environment variable
# export MODIN_LAZY_EXECUTION=On  # Options: On, Off, Auto

# Or at runtime
import modin
modin.config.LazyExecution.put("On")
```

Sources:
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py:377-415]()

## Progress Tracking

Modin provides progress bars for monitoring the execution of distributed operations. This is implemented in the `modin_aqp` (Automatic Query Progress) module.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PartMgr as "Partition Manager"
    participant AQP as "Modin AQP"
    participant Engine as "Execution Engine"
    
    User->>PartMgr: Execute operation
    PartMgr->>AQP: Create progress bar
    AQP->>AQP: Start progress tracking thread
    
    loop Until completion
        AQP->>Engine: Check task status
        Engine->>AQP: Return completed tasks
        AQP->>AQP: Update progress bar
    end
    
    AQP->>User: Display final progress
    PartMgr->>User: Return result
```

Sources:
- modin/core/execution/modin_aqp.py
- modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition_manager.py
- modin/core/execution/unidist/implementations/pandas_on_unidist/partitioning/partition_manager.py

## Summary

Modin's execution engines provide a flexible foundation for distributed DataFrame operations. The ability to switch between engines allows users to leverage different distributed computing frameworks based on their specific needs and environment.

Each engine implements the same interface, making it possible to write code that works across all engines. This abstraction layer shields users from the complexity of distributed computing while enabling efficient parallel execution.

The execution engines are a critical component in Modin's architecture, working closely with the partitioning system and query compiler to provide a seamless pandas-like API with improved performance through parallelization.

---

