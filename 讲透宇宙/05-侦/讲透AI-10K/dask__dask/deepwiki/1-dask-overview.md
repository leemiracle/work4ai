<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · page 1 Dask Overview · fetched 2026-11-19 -->

# Dask Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [dask/__init__.py](dask/__init__.py)
- [dask/base.py](dask/base.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [docs/release-procedure.md](docs/release-procedure.md)
- [docs/source/10-minutes-to-dask.rst](docs/source/10-minutes-to-dask.rst)
- [docs/source/best-practices.rst](docs/source/best-practices.rst)
- [docs/source/delayed-best-practices.rst](docs/source/delayed-best-practices.rst)
- [docs/source/delayed.rst](docs/source/delayed.rst)
- [docs/source/deploying-kubernetes.rst](docs/source/deploying-kubernetes.rst)
- [docs/source/gpu.rst](docs/source/gpu.rst)
- [docs/source/how-to/connect-to-remote-data.rst](docs/source/how-to/connect-to-remote-data.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/user-interfaces.rst](docs/source/user-interfaces.rst)

</details>



## Purpose and Scope

This document provides a high-level introduction to Dask, a parallel computing library for Python. Dask enables parallelization of existing Python code through lazy evaluation and task graph execution. This page covers the fundamental architecture, collection types, and execution model that form the foundation of the system.

For detailed information about specific subsystems, see:
- Configuration and dependencies: [Configuration and Build System](#1.1)
- Task graph internals: [Task Graph Representation](#2.1)
- DataFrame operations: [DataFrame](#3.1)
- Array operations: [Array](#3.2)
- Bag operations: [Bag](#3.3)

## What is Dask?

Dask is a flexible parallel computing library that provides:
- **Parallel collections** that mimic familiar APIs (NumPy, Pandas) [docs/source/index.rst:76-190]()
- **Lazy evaluation** through task graph construction [docs/source/delayed.rst:78-81]()
- **Multiple scheduler backends** (threads, processes, distributed clusters) [dask/base.py:18-24]()
- **Automatic optimization** of computational workflows [dask/base.py:540-599]()

The library is designed to scale from single machines to large distributed clusters while maintaining a familiar Python API [docs/source/index.rst:10-14]().

**Sources:** [dask/base.py:1-70](), [docs/source/index.rst:1-190]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "User API Layer"
        DF["dask.dataframe<br/>DataFrame/Series"]
        ARR["dask.array<br/>Array"]
        BAG["dask.bag<br/>Bag"]
        DELAYED["dask.delayed<br/>@delayed decorator"]
    end
    
    subgraph "Core Infrastructure"
        BASE["dask.base<br/>DaskMethodsMixin<br/>compute/persist"]
        HLG["HighLevelGraph<br/>Layer abstraction"]
        DELAYED_CORE["dask.delayed.Delayed<br/>Lazy object"]
    end
    
    subgraph "Optimization"
        EXPR["dask._expr.Expr<br/>Logical expressions"]
        OPT["dask.base.optimize<br/>Graph simplification"]
    end
    
    subgraph "Execution"
        SCHED["dask.base.get_scheduler<br/>Scheduler selection"]
        THREADS["dask.threaded.get<br/>Thread pool"]
        LOCAL["dask.local.get_sync<br/>Synchronous"]
        DIST["distributed.Client<br/>Distributed cluster"]
    end
    
    DF --> BASE
    ARR --> BASE
    BAG --> BASE
    DELAYED --> BASE
    
    BASE --> HLG
    BASE --> EXPR
    
    HLG --> OPT
    EXPR --> OPT
    
    OPT --> SCHED
    
    SCHED --> THREADS
    SCHED --> LOCAL
    SCHED --> DIST
```

**Architecture Components**

| Layer | Purpose | Key Modules |
|-------|---------|-------------|
| User API | High-level interfaces mimicking NumPy/Pandas | `dask.dataframe`, `dask.array`, `dask.bag`, `dask.delayed` |
| Core Infrastructure | Shared functionality across collections | `dask.base`, `dask.highlevelgraph`, `dask.delayed` |
| Optimization | Graph simplification and query planning | `dask._expr`, `dask.base.optimize` |
| Execution | Task scheduling and parallel execution | `dask.threaded`, `dask.local`, `distributed` |

**Sources:** [dask/base.py:50-68](), [dask/delayed.py:48-59](), [dask/__init__.py:4-24]()

## Collection Types

Dask provides three primary collection types, each designed for different data structures and use cases:

```mermaid
graph LR
    subgraph "Collection Types [Code Entities]"
        DF["dask.dataframe.DataFrame<br/>Tabular data"]
        ARR["dask.array.Array<br/>N-dimensional arrays"]
        BAG["dask.bag.Bag<br/>Unordered collections"]
    end
    
    subgraph "Natural Language Concepts"
        TABULAR["Pandas-like<br/>CSV/Parquet/SQL"]
        NDARRAY["NumPy-like<br/>Scientific computing"]
        SEMI["Iterators<br/>JSON/Text logs"]
    end
    
    DF --- TABULAR
    ARR --- NDARRAY
    BAG --- SEMI
```

### Collection Characteristics

| Collection | Data Structure | Partitioning | Typical Operations |
|------------|----------------|--------------|-------------------|
| **DataFrame** | 2D tabular with named columns | Row-wise partitions | `groupby`, `merge`, `join` [docs/source/index.rst:76-104]() |
| **Array** | N-dimensional numeric arrays | Multi-dimensional chunks | Element-wise ops, reductions [docs/source/index.rst:116-142]() |
| **Bag** | Unordered sequences | 1D partitions | `map`, `filter`, `fold` [docs/source/index.rst:178-190]() |

### Common Interface: DaskMethodsMixin

All Dask collections inherit from `DaskMethodsMixin` [dask/base.py:255](), providing a uniform interface:

```python
# Common methods defined in dask/base.py
collection.compute()      # Trigger execution [dask/base.py:302]()
collection.persist()      # Compute and keep in memory [dask/base.py:312]()
collection.visualize()    # Display task graph [dask/base.py:354]()
```

**Sources:** [dask/base.py:255-395](), [docs/source/index.rst:74-192]()

## Lazy Evaluation and Task Graphs

Dask uses **lazy evaluation**: operations build a task graph rather than executing immediately [docs/source/delayed.rst:78-81](). Computation occurs only when requested via `compute()` or `persist()`.

```mermaid
graph TB
    subgraph "Task Graph Construction"
        HLG["dask.highlevelgraph.HighLevelGraph"]
        ML["dask.highlevelgraph.MaterializedLayer"]
        TASK["dask._task_spec.Task"]
    end
    
    subgraph "Logical Mapping"
        DELAYED_OBJ["dask.delayed.Delayed<br/>(Logical Node)"]
        GRAPH_NODE["dask.core.istask<br/>(Physical Task)"]
    end
    
    HLG --> ML
    ML --> TASK
    DELAYED_OBJ -.-> TASK
```

### Key Concepts

**HighLevelGraph**: Container for multiple `Layer` objects representing different computation stages [dask/delayed.py:36-37]().

**Task**: A unit of computation represented as a function call with arguments [dask/core.py:22]().

**Delayed**: Decorator and class that converts regular Python functions into lazy Dask operations [dask/delayed.py:48-49]().

**Sources:** [dask/delayed.py:166-191](), [dask/base.py:207-236](), [docs/source/delayed.rst:103-110]()

## The Execution Model

### Core Operations

Dask provides three primary operations for interacting with lazy computations:

- **`compute(*args, **kwargs)`**: Executes collections and returns in-memory results [dask/base.py:602]().
- **`persist(*args, **kwargs)`**: Computes collections but keeps results as Dask objects for further lazy operations [dask/base.py:312]().
- **`optimize(*args, **kwargs)`**: Returns collections with simplified task graphs without executing them [dask/base.py:540]().

**Sources:** [dask/base.py:540-782]()

### Scheduler Selection

Dask selects a scheduler based on the collection type and global configuration:

| Scheduler | Module | Description |
|-----------|--------|-------------|
| `threads` | `dask.threaded` | Default for Array/DataFrame; good for GIL-releasing code [dask/delayed.py:51]() |
| `synchronous` | `dask.local` | Single-threaded; useful for debugging [dask/__init__.py:24]() |
| `distributed` | `distributed` | Advanced scheduler for local or remote clusters [dask/base.py:35-47]() |

**Sources:** [dask/base.py:35-47](), [dask/delayed.py:51](), [dask/local.py:24]()

## Core Dependencies

Dask maintains a minimal core with optional extras for specific collections:

- **Core**: `toolz`, `fsspec`, `cloudpickle`, `packaging`, `pyyaml` [pyproject.toml:33-47]().
- **DataFrame**: `pandas`, `numpy`, `pyarrow` [pyproject.toml:55-60]().
- **Array**: `numpy` [pyproject.toml:50-53]().

For details on the build system and environment setup, see [Configuration and Build System](#1.1).

**Sources:** [pyproject.toml:33-73](), [docs/source/install.rst:40-87]()

## Configuration System

Dask uses a hierarchical configuration system accessible via `dask.config` [dask/base.py:18](). This handles settings like the default scheduler and collection-specific behaviors like `dataframe.query-planning`.

For a full list of configuration options, see [Configuration and Build System](#1.1).

**Sources:** [dask/base.py:18-20](), [docs/source/install.rst:97-128]()

---

