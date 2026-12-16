<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Bag Core Concepts · fetched 2026-11-19 -->

# Bag Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/bag/__init__.py](dask/bag/__init__.py)
- [dask/bag/avro.py](dask/bag/avro.py)
- [dask/bag/core.py](dask/bag/core.py)
- [dask/bag/random.py](dask/bag/random.py)
- [dask/bag/tests/test_avro.py](dask/bag/tests/test_avro.py)
- [dask/bag/tests/test_bag.py](dask/bag/tests/test_bag.py)
- [dask/bag/tests/test_random.py](dask/bag/tests/test_random.py)
- [dask/bag/tests/test_text.py](dask/bag/tests/test_text.py)
- [dask/bag/text.py](dask/bag/text.py)
- [dask/bytes/__init__.py](dask/bytes/__init__.py)
- [dask/bytes/tests/test_bytes_utils.py](dask/bytes/tests/test_bytes_utils.py)
- [dask/bytes/utils.py](dask/bytes/utils.py)
- [dask/dataframe/dask_expr/tests/test_format.py](dask/dataframe/dask_expr/tests/test_format.py)
- [dask/tests/test_utils.py](dask/tests/test_utils.py)
- [dask/utils.py](dask/utils.py)

</details>



## Purpose and Scope

This document explains the core concepts of Dask Bag, a parallel collection of Python objects designed for processing unstructured or semi-structured data. It covers the main components, operations, and execution model of Dask Bag, including specific support for text I/O and Avro. For information about other Dask collections, see [Data Collections](3), [DataFrame Core Operations](3.1.1), or [Array Core Concepts](3.2.1).

## What is Dask Bag?

Dask Bag provides a high-level API for parallel computing on Python objects, similar to Python's built-in iterators, lists, and set objects, but with parallel execution. It is especially useful for processing:

- Text data (log files, JSON records) [dask/bag/text.py:17-28]()
- Streams of Python objects [dask/bag/core.py:454-460]()
- Semi-structured or irregular data [dask/bag/avro.py:73-84]()
- Any data that naturally fits into Python dicts, lists, tuples, or sets [dask/bag/core.py:454-460]()

Dask Bag implements operations like `map`, `filter`, `fold`, `groupby`, and aggregations in a parallel and memory-efficient way.

### Code Entity Space Mapping

The following diagram maps high-level Bag concepts to the specific code entities in the `dask.bag` module.

```mermaid
graph TD
    subgraph "dask.bag Core Entities"
        BagClass["Bag (dask/bag/core.py)"]
        ItemClass["Item (dask/bag/core.py)"]
        StringAcc["StringAccessor (dask/bag/core.py)"]
        
        Creation["Creation API
        from_sequence()
        read_text()
        read_avro()
        from_url()"]
        
        Operations["Functional API
        bag_map()
        bag_range()
        bag_zip()
        fold()
        foldby()"]
    end
    
    subgraph "Execution & Optimization"
        TaskGraph["HighLevelGraph (dask/highlevelgraph.py)"]
        Optimization["optimize() (dask/bag/core.py)"]
        Lazify["lazify_task() (dask/bag/core.py)"]
        Fuse["fuse_linear_task_spec()"]
    end
    
    Creation --> BagClass
    BagClass --> Operations
    BagClass --> |"str property"| StringAcc
    Operations --> |"Builds"| TaskGraph
    ItemClass --> |"Represents"| TaskGraph
    TaskGraph --> Optimization
    Optimization --> Lazify
    Optimization --> Fuse
```

Sources: [dask/bag/core.py:454-521](), [dask/bag/__init__.py:1-45](), [dask/bag/core.py:162-170]()

## Core Data Structures

### Bag Class
The `Bag` class represents a collection of Python objects distributed across multiple partitions. It inherits from `DaskMethodsMixin` to support standard Dask operations like `compute()` and `persist()`. [dask/bag/core.py:454-521]()

### Item Class
The `Item` class represents a single result value, typically the output of a reduction (e.g., `sum`, `count`, `max`). While a `Bag` represents many items across many partitions, an `Item` represents a single value computed from those partitions. [dask/bag/core.py:366-451]()

## Creation and I/O

### Text I/O
Dask Bag is frequently used for text processing via `read_text`. It supports:
- **Block-based reading**: Large files can be split into chunks of a specific `blocksize` (e.g., "128MiB"). [dask/bag/text.py:38-41]()
- **Compression**: Automatic detection and handling of formats like `gzip`, `bz2`, `xz`, and `zip`. [dask/bytes/utils.py:20-27]()
- **Delimiter Handling**: Support for custom line delimiters and complex multi-character delimiters. [dask/bag/text.py:46-47](), [dask/bag/tests/test_text.py:138-154]()

### Avro Support
Dask Bag includes specialized support for the Avro binary format via `read_avro` and `to_avro`.
- **`read_avro`**: Uses `fastavro` to parse arbitrary nested schemas into Python dictionaries. [dask/bag/avro.py:73-93]()
- **`to_avro`**: Writes a Bag of dictionaries to Avro files, requiring a schema definition. [dask/bag/avro.py:173-205]()

### Relationship with dask.utils
Bag operations rely heavily on `dask.utils` for low-level tasks:
- **Tokenization**: `tokenize` is used to generate unique keys for the task graph based on function and data identity. [dask/bag/core.py:58]()
- **Function Introspection**: `takes_multiple_arguments` and `funcname` help Bag manage complex mapping operations. [dask/bag/core.py:72](), [dask/bag/core.py:80]()
- **Byte Parsing**: `parse_bytes` converts string representations like "10MB" into integer byte counts for I/O. [dask/bag/core.py:78]()

Sources: [dask/bag/text.py:17-161](), [dask/bag/avro.py:73-205](), [dask/utils.py:47-81]()

## Operations and Data Flow

### Map, Filter, and Fold
Bag provides a functional programming interface for distributed data.

| Operation | Function/Method | Description |
| :--- | :--- | :--- |
| **Map** | `bag_map` | Applies a function to every element. Supports multiple Bags. [dask/bag/core.py:2287-2365]() |
| **Filter** | `filter` | Retains elements where a predicate returns `True`. [dask/bag/core.py:654-671]() |
| **Fold** | `fold` | Parallel reduction using an associative binary operator. [dask/bag/core.py:865-931]() |
| **Foldby** | `foldby` | Combined `groupby` and `fold` for efficient key-based reduction. [dask/bag/core.py:1003-1073]() |

### The Reduction Pattern
Reductions in Dask Bag often follow a "chunk-combine" pattern to minimize data transfer.

```mermaid
graph TD
    subgraph "Partition 0"
        P0["Data"] --> C0["chunk()
        (Local Reduction)"]
    end
    subgraph "Partition 1"
        P1["Data"] --> C1["chunk()
        (Local Reduction)"]
    end
    
    C0 --> COMB["combine()
    (Tree Aggregation)"]
    C1 --> COMB
    
    COMB --> FIN["finalize()
    (Final Result)"]
    
    style FIN stroke-width:2px
```

Sources: [dask/bag/core.py:1075-1147](), [dask/bag/random.py:66-101]()

## Optimization and Lazification

Before a Bag computation is executed, Dask performs several optimization steps specifically tuned for Bag workloads.

### Lazify
The `lazify` optimization removes unnecessary `list` or `reify` calls in the task graph. This is critical for Bag because it often operates on iterators; forcing these into lists too early can cause memory spikes. [dask/bag/core.py:151-159]()

### Task Graph Fusion
Linear chains of operations (e.g., `b.map(f).map(g).filter(h)`) are fused into a single task per partition to reduce scheduler overhead. [dask/bag/core.py:162-170]()

```python
def optimize(dsk, keys, fuse_keys=None, **kwargs):
    """Optimize a dask from a dask Bag."""
    dsk = convert_legacy_graph(dsk)
    keys = list(flatten(keys))
    dsk2 = cull(dsk, keys)
    dsk3 = fuse_linear_task_spec(dsk2, keys + (fuse_keys or []))
    dsk4 = lazify(dsk3)
    return dsk4
```

Sources: [dask/bag/core.py:90-170]()

## Random Sampling
Dask Bag supports random sampling without requiring the full dataset to be in memory.
- **`sample`**: Chooses `k` unique random elements using a reservoir sampling strategy. [dask/bag/random.py:12-38]()
- **`choices`**: Returns `k` elements chosen with replacement. [dask/bag/random.py:40-63]()

These operations use a multi-stage reduction where each partition performs a local sample before a global reduction selects the final `k` items. [dask/bag/random.py:113-121]()

Sources: [dask/bag/random.py:12-195]()

---

