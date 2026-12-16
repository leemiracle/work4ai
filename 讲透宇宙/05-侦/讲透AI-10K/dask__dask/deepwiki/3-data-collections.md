<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · page 3 Data Collections · fetched 2026-11-19 -->

# Data Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/base.py](dask/base.py)
- [dask/dataframe/__init__.py](dask/dataframe/__init__.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/dataframe/io/__init__.py](dask/dataframe/io/__init__.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [docs/source/array-chunks.rst](docs/source/array-chunks.rst)
- [docs/source/array-creation.rst](docs/source/array-creation.rst)
- [docs/source/array.rst](docs/source/array.rst)
- [docs/source/bag-api.rst](docs/source/bag-api.rst)
- [docs/source/bag-creation.rst](docs/source/bag-creation.rst)
- [docs/source/bag.rst](docs/source/bag.rst)
- [docs/source/dataframe-api.rst](docs/source/dataframe-api.rst)
- [docs/source/dataframe-create.rst](docs/source/dataframe-create.rst)
- [docs/source/dataframe.rst](docs/source/dataframe.rst)

</details>



## Purpose and Scope

This document provides an overview of Dask's three main collection types: **DataFrame**, **Array**, and **Bag**. These collections are the primary user-facing abstractions in Dask, providing familiar APIs (Pandas-like, NumPy-like, and functional) while enabling parallel and distributed computation. 

This page introduces the common patterns and interfaces shared across all collection types. For detailed information about specific collections, see:
- [DataFrame](#3.1) — Introduction to Dask DataFrame, its Pandas-like API, and the `dask-expr` backend architecture.
- [Array](#3.2) — Introduction to Dask Array, its NumPy-like API, chunking strategy, and relationship to the blockwise primitive.
- [Bag](#3.3) — Introduction to Dask Bag for unordered collections, its use cases, and comparison to DataFrame and Array.

For information about how collections interact with the execution engine, see [Core Execution Engine](#2).

## Collection Types Overview

Dask provides three fundamental collection types, each designed for different data structures and use cases:

```mermaid
graph TB
    subgraph "User-Facing Collections"
        DF["DataFrame<br/>dask.dataframe<br/>Tabular data, Pandas-like API"]
        ARR["Array<br/>dask.array<br/>N-dimensional arrays, NumPy-like API"]
        BAG["Bag<br/>dask.bag<br/>Unordered sequences, functional API"]
    end
    
    subgraph "Common Base"
        MIXIN["DaskMethodsMixin<br/>compute(), persist(), visualize()"]
    end
    
    subgraph "Task Graph Layer"
        HLG["HighLevelGraph<br/>Layered task graph representation"]
    end
    
    subgraph "Execution"
        SCHEDULER["Schedulers<br/>threads, processes, distributed"]
    end
    
    DF --> MIXIN
    ARR --> MIXIN
    BAG --> MIXIN
    
    MIXIN --> HLG
    HLG --> SCHEDULER
```

**Sources:** [dask/base.py:51-65](), [dask/dataframe/__init__.py:75-125](), [docs/source/array.rst:23-26](), [docs/source/bag.rst:11-14]()

### Collection Type Summary

| Collection | Data Structure | API Style | Primary Use Cases |
|------------|---------------|-----------|-------------------|
| **DataFrame** | Partitioned tabular data | Pandas-like | Structured data, SQL-like operations, time series |
| **Array** | Chunked N-D arrays | NumPy-like | Numerical computing, linear algebra, scientific computing |
| **Bag** | Partitioned sequences | Functional (map/filter/fold) | Semi-structured data, ETL, text processing |

**Sources:** [docs/source/dataframe.rst:23-31](), [docs/source/array.rst:77-79](), [docs/source/bag.rst:43-46]()

## Common Collection Interface

All Dask collections share a unified interface for interacting with lazy computations, primarily defined in `dask/base.py`.

### Core Protocols and Mixins

The `DaskMethodsMixin` provides standard methods like `compute()`, `persist()`, and `visualize()`. Whether an object is a valid Dask collection is determined by the presence of the `__dask_graph__` method.

```mermaid
graph LR
    subgraph "dask.base.DaskMethodsMixin"
        COMPUTE["compute()"]
        PERSIST["persist()"]
        VISUALIZE["visualize()"]
    end
    
    subgraph "Collection Protocols"
        GRAPH["__dask_graph__()"]
        KEYS["__dask_keys__()"]
        LAYERS["__dask_layers__()"]
        POST["__dask_postcompute__()"]
    end

    subgraph "Implementation Entities"
        C1["dask.dataframe.dask_expr.DataFrame"]
        C2["dask.array.core.Array"]
        C3["dask.bag.core.Bag"]
    end

    C1 -- implements --> GRAPH
    C2 -- implements --> GRAPH
    C3 -- implements --> GRAPH
```

**Sources:** [dask/base.py:51-65](), [dask/base.py:207-236](), [dask/delayed.py:26-32]()

### Key Interface Methods

- **`__dask_graph__()`**: Returns the `HighLevelGraph` representing the computation [dask/base.py:222-231]().
- **`__dask_keys__()`**: Returns the keys representing the collection's output partitions [dask/tests/test_base.py:179-181]().
- **`__dask_tokenize__()`**: Used by `tokenize()` to create unique identifiers for collections [dask/tests/test_delayed.py:34-35]().

## Collection Creation Patterns

### DataFrame Creation
Dask DataFrames are typically created from files or existing Pandas objects. The modern implementation uses logical query planning via the `dask-expr` backend.
- `read_parquet()`: Reads Apache Parquet files [dask/dataframe/__init__.py:46]().
- `read_csv()`: Reads CSV files with optional `blocksize` for partitioning [dask/dataframe/__init__.py:58]().
- `from_pandas()`: Converts a Pandas DataFrame to a Dask DataFrame [dask/dataframe/__init__.py:37]().

For details, see [DataFrame](#3.1).

### Array Creation
Dask Arrays are created by chunking existing arrays or using lazy initialization functions.
- `from_array()`: Wraps any object supporting NumPy-style slicing [docs/source/array-creation.rst:10-13]().
- `zeros()`, `ones()`, `arange()`: Lazy initialization of standard array patterns.
- `from_delayed()`: Constructs an array from a list of `dask.delayed` objects [docs/source/array-creation.rst:97-100]().

For details, see [Array](#3.2).

### Bag Creation
Bags are ideal for semi-structured data like JSON or text.
- `read_text()`: Reads text files into a collection of lines [docs/source/bag-api.rst:16]().
- `from_sequence()`: Converts a Python iterable into a Dask Bag [docs/source/bag-api.rst:12]().

For details, see [Bag](#3.3).

## Relationship to Task Graphs

All collections serve as high-level wrappers around a `HighLevelGraph`. Operations on these collections do not execute immediately; instead, they append new layers to the graph.

```mermaid
graph TD
    subgraph "Natural Language Space"
        OP["User Operation<br/>'Filter rows where x > 0'"]
    end

    subgraph "Code Entity Space"
        COLL["dask.dataframe.DataFrame"]
        EXPR["dask._expr.Expr"]
        HLG["dask.highlevelgraph.HighLevelGraph"]
        LAYER["dask.highlevelgraph.MaterializedLayer"]
    end

    OP -->|calls| COLL
    COLL -->|creates| EXPR
    EXPR -->|optimizes to| HLG
    HLG -->|contains| LAYER
```

**Sources:** [dask/delayed.py:115-165](), [dask/base.py:200-205](), [dask/dataframe/__init__.py:25-54]()

## Compute and Persist Operations

The transition from lazy collections to concrete results is handled by two primary operations defined in `dask/base.py`:

1.  **`compute(*args, **kwargs)`**: Triggers the scheduler to execute the task graph and returns the result as a local Python object (e.g., a Pandas DataFrame or NumPy array) [dask/base.py:55]().
2.  **`persist(*args, **kwargs)`**: Triggers execution but keeps the results in distributed memory, returning a new collection that points to these materialized tasks [dask/base.py:56]().

**Sources:** [dask/base.py:50-65](), [dask/delayed.py:54-60]()

## Inter-Collection Conversions

Dask supports moving data between collection types to leverage specific API strengths (e.g., using Bag for initial text cleanup, then converting to DataFrame for tabular analysis).

| From | To | Method/Function |
|------|----|-----------------|
| **DataFrame** | **Array** | `df.to_dask_array(lengths=True)` [docs/source/array-creation.rst:189-192]() |
| **DataFrame** | **Bag** | `df.to_bag()` [dask/dataframe/__init__.py:48]() |
| **Array** | **DataFrame** | `dd.from_dask_array(arr)` [dask/dataframe/__init__.py:32]() |
| **Bag** | **DataFrame** | `bag.to_dataframe()` [docs/source/bag-api.rst:61]() |
| **Any** | **Delayed** | `collection.to_delayed()` [dask/delayed.py:166-173]() |

**Sources:** [docs/source/array-creation.rst:164-175](), [docs/source/bag-api.rst:54-64](), [dask/dataframe/__init__.py:25-54]()

## Partitioning and Metadata

Each collection maintains internal metadata to manage its partitions:
- **DataFrame**: Uses `_meta` (a schema-only Pandas object) and `divisions` (index boundaries) [docs/source/dataframe-api.rst:37-41]().
- **Array**: Uses `chunks` (a tuple of block sizes) and `dtype` [docs/source/array.rst:62-65]().
- **Bag**: Uses `npartitions` but lacks a strict schema [docs/source/bag.rst:27-28]().

**Sources:** [dask/tests/test_base.py:82-85](), [docs/source/array-creation.rst:181-184](), [docs/source/bag.rst:103-115]()

---

