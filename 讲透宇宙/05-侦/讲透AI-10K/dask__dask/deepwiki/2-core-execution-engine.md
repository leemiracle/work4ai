<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · page 2 Core Execution Engine · fetched 2026-11-19 -->

# Core Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_task_spec.py](dask/_task_spec.py)
- [dask/base.py](dask/base.py)
- [dask/core.py](dask/core.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/optimization.py](dask/optimization.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_core.py](dask/tests/test_core.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [dask/tests/test_optimization.py](dask/tests/test_optimization.py)
- [dask/tests/test_task_spec.py](dask/tests/test_task_spec.py)
- [dask/tests/test_utils_test.py](dask/tests/test_utils_test.py)
- [dask/utils_test.py](dask/utils_test.py)

</details>



## Purpose and Scope

This page documents Dask's core execution engine, which provides the foundation for lazy evaluation and task execution across all Dask collection types. The engine manages task graph construction, optimization, and execution through configurable schedulers.

For details on specific aspects:
- Task graph representation and layers → [Task Graph Representation](#2.1)
- Compute and persist operations → [Compute and Persist Operations](#2.2)
- Optimization strategies → [Optimization Framework](#2.3)

## Architecture Overview

The core execution engine sits between user-facing collections and the actual execution backends, coordinating graph construction, optimization, and scheduler selection.

### System Components

```mermaid
graph TB
    subgraph "User Collections"
        DF["DataFrame"]
        ARR["Array"]
        BAG["Bag"]
        DEL["Delayed"]
    end
    
    subgraph "Core Execution Layer"
        MIXIN["DaskMethodsMixin<br/>compute(), persist()"]
        HLG["HighLevelGraph<br/>Layered graph structure"]
        EXPR["collections_to_expr()<br/>Expression conversion"]
    end
    
    subgraph "Optimization"
        OPT["optimize()<br/>Graph optimization"]
        FUSE["Graph fusion"]
        CULL["Graph culling"]
    end
    
    subgraph "Execution"
        SCHED["get_scheduler()<br/>Scheduler selection"]
        SYNC["synchronous"]
        THREAD["threads"]
        PROC["processes"]
        DIST["distributed"]
    end
    
    DF --> MIXIN
    ARR --> MIXIN
    BAG --> MIXIN
    DEL --> MIXIN
    
    MIXIN --> HLG
    HLG --> EXPR
    EXPR --> OPT
    OPT --> FUSE
    OPT --> CULL
    
    OPT --> SCHED
    SCHED --> SYNC
    SCHED --> THREAD
    SCHED --> PROC
    SCHED --> DIST
```

Sources: [dask/base.py:1-1200](), [dask/highlevelgraph.py:1-1000]()

## DaskMethodsMixin: The Collection Interface

All Dask collections inherit from `DaskMethodsMixin`, which provides the standard interface for lazy evaluation and execution.

### Core Methods

The mixin defines three fundamental operations:

| Method | Purpose | Returns | Blocking |
|--------|---------|---------|----------|
| `compute()` | Execute graph, return concrete result | In-memory data (numpy array, pandas dataframe, etc.) | Yes |
| `persist()` | Execute graph, keep in lazy form | New collection with computed backing | Depends on scheduler |
| `visualize()` | Render task graph | IPython display object or file | No |

**Implementation Details:**

The `DaskMethodsMixin` class at [dask/base.py:255-395]() provides:

1. **`compute(**kwargs)`** at [dask/base.py:354-379]()
   - Calls the module-level `compute()` function with `traverse=False`
   - Converts lazy collection to in-memory result
   - All data must fit in memory

2. **`persist(**kwargs)`** at [dask/base.py:312-352]()
   - Returns a new collection backed by computed results
   - With distributed scheduler: returns immediately with Futures
   - With synchronous scheduler: blocks until complete

3. **`visualize(filename, optimize_graph=False, **kwargs)`** at [dask/base.py:260-310]()
   - Generates graphviz visualization of task graph
   - Optionally applies optimization before rendering

### Collection Lifecycle

```mermaid
graph LR
    CREATE["Collection Created<br/>(lazy)"]
    BUILD["Operations Build<br/>Task Graph"]
    PERSIST["persist()<br/>(optional)"]
    COMPUTE["compute()"]
    RESULT["In-Memory Result"]
    
    CREATE --> BUILD
    BUILD --> PERSIST
    PERSIST --> COMPUTE
    BUILD --> COMPUTE
    COMPUTE --> RESULT
```

Sources: [dask/base.py:255-395]()

## Module-Level Compute and Persist

The module-level `compute()` and `persist()` functions coordinate execution of multiple collections simultaneously, enabling shared optimization across common subgraphs.

### compute(*args, traverse=True, optimize_graph=True, scheduler=None, **kwargs)

Defined at [dask/base.py:602-688](), this function orchestrates the complete execution flow:

1. **Unpacks collections** from nested Python structures via `unpack_collections()` [dask/base.py:652]()
2. **Converts to expressions** using `collections_to_expr()` [dask/base.py:663]()
3. **Optimizes** the combined expression graph [dask/base.py:683]()
4. **Selects scheduler** via `get_scheduler()` [dask/base.py:656-660]()
5. **Executes** and **repacks** results into original structure [dask/base.py:686-688]()

### Execution Flow Diagram

```mermaid
graph TB
    INPUT["compute(a, b, c)"]
    UNPACK["unpack_collections()"]
    CONVERT["collections_to_expr()"]
    FINALIZE["FinalizeCompute(expr)"]
    OPTIMIZE["expr.optimize()"]
    SCHEDULE["get_scheduler()"]
    EXECUTE["schedule(expr, keys)"]
    REPACK["repack(results)"]
    OUTPUT["(result_a, result_b, result_c)"]
    
    INPUT --> UNPACK
    UNPACK --> CONVERT
    CONVERT --> FINALIZE
    FINALIZE --> OPTIMIZE
    OPTIMIZE --> SCHEDULE
    SCHEDULE --> EXECUTE
    EXECUTE --> REPACK
    REPACK --> OUTPUT
```

**Key Features:**

- **Shared optimization**: Multiple collections with common subgraphs are optimized together, avoiding redundant computation
- **Nested structure preservation**: Input structure (lists, dicts, tuples) is preserved in output
- **Traverse parameter**: Controls whether to search nested structures for Dask objects [dask/base.py:619-622]()

Sources: [dask/base.py:602-688](), [dask/tests/test_base.py:522-534]()

### persist(*args, traverse=True, optimize_graph=True, scheduler=None, **kwargs)

Defined at [dask/base.py:933-1030](), this function:

1. **Unpacks collections** [dask/base.py:993]()
2. **Selects scheduler** [dask/base.py:997]()
3. **Handles distributed client** specially [dask/base.py:999-1014]()
4. **Optimizes expression** [dask/base.py:1016-1017]()
5. **Executes** via scheduler [dask/base.py:1025-1026]()
6. **Rebuilds collections** using `__dask_postpersist__()` [dask/base.py:1018-1023]()

**Behavior differences by scheduler:**

| Scheduler | Behavior | Return Type |
|-----------|----------|-------------|
| `distributed` | Non-blocking, submits to cluster | Collection backed by Futures |
| `threads`, `processes` | Blocking, computes locally | Collection backed by concrete data |
| `sync` | Blocking, single-threaded | Collection backed by concrete data |

Sources: [dask/base.py:933-1030](), [dask/tests/test_base.py:690-708]()

## Scheduler Selection

The `get_scheduler()` function determines which execution backend to use through a priority-based selection process.

### Selection Priority

Defined at [dask/base.py:1050-1117](), the selection follows this priority:

```mermaid
graph TD
    START["get_scheduler()"]
    
    PARAM{"scheduler<br/>parameter?"}
    CLIENT{"Active<br/>distributed<br/>client?"}
    CONFIG{"Config<br/>scheduler<br/>set?"}
    COLLECTION{"Collection<br/>has default?"}
    DEFAULT["Return None"]
    
    START --> PARAM
    PARAM -->|Yes| RETURN_PARAM["Return scheduler"]
    PARAM -->|No| CLIENT
    CLIENT -->|Yes| RETURN_CLIENT["Return client.get"]
    CLIENT -->|No| CONFIG
    CONFIG -->|Yes| RETURN_CONFIG["Return config scheduler"]
    CONFIG -->|No| COLLECTION
    COLLECTION -->|Yes| RETURN_COLL["Return cls.__dask_scheduler__"]
    COLLECTION -->|No| DEFAULT
```

**Named Schedulers:**

The `named_schedulers` dictionary at [dask/base.py:1050-1055]() maps string names to implementations:

| Name | Implementation | Module |
|------|---------------|--------|
| `"sync"` or `"synchronous"` | `local.get_sync` | `dask.local` |
| `"threads"` | `threaded.get` | `dask.threaded` |
| `"processes"` | `multiprocessing.get` | `dask.multiprocessing` |

When a distributed client is active, it's automatically detected via [dask/base.py:36-48]().

Sources: [dask/base.py:1050-1117](), [dask/tests/test_base.py:907-916]()

## Expression Conversion

The `collections_to_expr()` function converts Dask collections into a unified expression representation for optimization.

### Conversion Process

Defined at [dask/base.py:414-453](), this function:

1. **Accepts multiple collections** as input [dask/base.py:433-436]()
2. **Detects collection types**:
   - Collections with `expr` attribute use it directly [dask/base.py:448]()
   - `Delayed` objects wrapped in `HLGExpr` [dask/base.py:445-446]()
   - Other collections wrapped in `HLGExpr.from_collection()` [dask/base.py:446]()
3. **Returns `_ExprSequence`** for multiple collections [dask/base.py:450-451]()

**Integration with compute flow:**

From [dask/base.py:661-664]():
```python
expr = collections_to_expr(collections, optimize_graph)
expr = FinalizeCompute(expr)
```

The `FinalizeCompute` wrapper ensures that collections are properly reduced to single output keys for execution.

Sources: [dask/base.py:414-453](), [dask/base.py:661-664]()

## Graph Unpacking and Repacking

The `unpack_collections()` function extracts Dask collections from nested Python structures while preserving their structure for later reconstruction.

### Unpacking Process

Defined at [dask/base.py:456-537](), the function:

1. **Traverses nested structures** (lists, tuples, dicts, sets, dataclasses, namedtuples)
2. **Extracts Dask collections** into a flat list
3. **Builds repack graph** using `_task_spec` primitives to reconstruct original structure
4. **Returns `(collections, repack_fn)`** tuple

### Structure Preservation Diagram

```mermaid
graph TB
    INPUT["{'a': dask_obj,<br/>'b': [1, 2, dask_obj2]}"]
    
    UNPACK["unpack_collections()"]
    
    COLLECTIONS["collections =<br/>[dask_obj, dask_obj2]"]
    REPACK_FN["repack(results)"]
    
    COMPUTE["Compute collections"]
    RESULTS["results = [result1, result2]"]
    
    RECONSTRUCT["repack([result1, result2])"]
    OUTPUT["{'a': result1,<br/>'b': [1, 2, result2]}"]
    
    INPUT --> UNPACK
    UNPACK --> COLLECTIONS
    UNPACK --> REPACK_FN
    COLLECTIONS --> COMPUTE
    COMPUTE --> RESULTS
    RESULTS --> RECONSTRUCT
    REPACK_FN --> RECONSTRUCT
    RECONSTRUCT --> OUTPUT
```

**Supported Structure Types:**

From [dask/base.py:505-520]():
- `list`, `tuple`, `set` - Recursively unpacked
- `dict`, `OrderedDict` - Keys and values unpacked
- `dataclasses` - Fields unpacked (except `init=False` fields)
- `namedtuple` - Elements unpacked

**Traverse Parameter:**

When `traverse=False` [dask/base.py:500-501](), nested structures are preserved as-is without searching for Dask objects. This improves performance when no Dask objects exist in nested structures.

Sources: [dask/base.py:456-537](), [dask/tests/test_base.py:106-168]()

## Annotations

The `annotate()` context manager allows attaching metadata to task graphs for scheduler hints and diagnostics.

### Annotation System

Defined at [dask/base.py:90-205](), annotations are:

1. **Context-local** - Stored in `ContextVar` [dask/base.py:71-73]()
2. **Inheritable** - Nested contexts merge annotations [dask/base.py:198-201]()
3. **Layer-level** - Attached to `HighLevelGraph` layers [dask/base.py:91]()
4. **Scheduler hints** - Used primarily by distributed scheduler

**Common Annotation Keys:**

| Key | Type | Purpose | Validation |
|-----|------|---------|------------|
| `workers` | list, str, callable | Task placement hints | [dask/base.py:141-153]() |
| `priority` | number, callable | Task prioritization | [dask/base.py:155-164]() |
| `retries` | number, callable | Retry count on failure | [dask/base.py:166-175]() |
| `resources` | dict, callable | Resource requirements (GPU, memory) | [dask/base.py:177-186]() |
| `allow_other_workers` | bool, callable | Allow task migration | [dask/base.py:188-197]() |

**Callables in Annotations:**

Annotations can be callables that receive the task key [dask/base.py:102-104]():

```python
with dask.annotate(priority=lambda k: k[1]*10 + k[2]):
    A = da.ones((1000, 1000), chunks=(100, 100))
```

Sources: [dask/base.py:90-205](), [dask/highlevelgraph.py:364-428]()

## Optimization Interface

The `optimize()` function applies graph optimizations to collections, though it materializes the graph.

### Optimization Flow

Defined at [dask/base.py:540-599](), this function:

1. **Unpacks collections** from nested structures [dask/base.py:588]()
2. **Converts to expressions** [dask/base.py:592]()
3. **Materializes optimized graph** via `__dask_graph__()` [dask/base.py:597]()
4. **Rebuilds collections** using `__dask_postpersist__()` [dask/base.py:594-597]()

**Warning:** This function materializes the graph and loses layer annotations [dask/base.py:550-553](). It's primarily for manual optimization inspection; normal execution via `compute()` handles optimization automatically without materialization.

**Collection-Specific Optimization:**

Each collection type can define its own optimization via `__dask_optimize__` [dask/base.py:410-411]():

```python
def optimization_function(x):
    return getattr(x, "__dask_optimize__", dont_optimize)
```

Sources: [dask/base.py:540-599](), [dask/base.py:410-411](), [dask/tests/test_base.py:623-660]()

## Delayed: Building Block for Custom Graphs

The `Delayed` class provides a low-level interface for building custom task graphs outside the standard collection types.

### Delayed Objects

The `Delayed` class at [dask/delayed.py:1-1000]() wraps:

- **A key** - Identifier in the task graph
- **A graph** - The `HighLevelGraph` containing the task
- **Layer information** - Which layer contains the key

**Creating Delayed Objects:**

The `delayed()` decorator/function at [dask/delayed.py:414-473]() creates `Delayed` objects:

```python
@delayed
def add(x, y):
    return x + y

result = add(1, 2)  # Delayed object
result.compute()    # Returns 3
```

**Pure Functions:**

The `pure` parameter controls key determinism [dask/delayed.py:438-442]():

```python
# Same arguments → same key
pure_add = delayed(add, pure=True)
assert pure_add(1, 2).key == pure_add(1, 2).key

# Same arguments → different keys
impure_add = delayed(add, pure=False)
assert impure_add(1, 2).key != impure_add(1, 2).key
```

Sources: [dask/delayed.py:414-473](), [dask/tests/test_delayed.py:427-474]()

### Delayed Operations

`Delayed` objects support Python operators and attribute access to build complex graphs lazily.

**Supported Operations:**

- **Arithmetic**: `+`, `-`, `*`, `/`, `**`, `//`, `%`
- **Comparison**: `>`, `<`, `>=`, `<=`, `==`, `!=`
- **Bitwise**: `&`, `|`, `^`, `>>`, `<<`
- **Indexing**: `obj[key]`
- **Attribute access**: `obj.attr`
- **Method calls**: `obj.method(args)`

All operations create new `Delayed` objects representing the computation.

Sources: [dask/delayed.py:234-272](), [dask/tests/test_delayed.py:234-272]()

## Complete Execution Flow

The complete execution flow combines all components in a coordinated sequence.

### Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Collection
    participant compute
    participant unpack_collections
    participant collections_to_expr
    participant optimize
    participant get_scheduler
    participant scheduler
    participant repack
    
    User->>Collection: collection.compute()
    Collection->>compute: compute(self, traverse=False)
    compute->>unpack_collections: unpack_collections(*args)
    unpack_collections-->>compute: (collections, repack_fn)
    
    compute->>get_scheduler: get_scheduler(scheduler, collections)
    get_scheduler-->>compute: schedule_fn
    
    compute->>collections_to_expr: collections_to_expr(collections, optimize_graph)
    collections_to_expr-->>compute: expr
    
    compute->>optimize: expr.optimize()
    optimize-->>compute: optimized_expr
    
    compute->>scheduler: schedule(optimized_expr, keys)
    scheduler-->>compute: results
    
    compute->>repack: repack_fn(results)
    repack-->>compute: repacked_results
    compute-->>User: final_result
```

**Key Points:**

1. **Collections are unpacked** to handle nested structures
2. **Scheduler is selected** before optimization (some schedulers may have specific requirements)
3. **Optimization happens on expressions**, not raw graphs
4. **Results are repacked** to match input structure

Sources: [dask/base.py:602-688]()

## Scheduler Protocol and Implementations

All schedulers implement a common protocol for executing task graphs.

### Scheduler Interface

The scheduler protocol at [dask/base.py:1050-1055]():

```python
def scheduler(dsk, keys, **kwargs):
    """
    Parameters:
    - dsk: Task graph or HighLevelGraph
    - keys: List of keys to compute
    - **kwargs: Scheduler-specific options
    
    Returns: List of computed values
    """
```

**Available Schedulers:**

| Name | Module | Best For | Thread-Safe | Location |
|------|--------|----------|-------------|----------|
| `sync` | `dask.local` | Debugging, single-threaded | N/A | [dask/local.py]() |
| `threads` | `dask.threaded` | I/O-bound, GIL-friendly | Yes | [dask/threaded.py]() |
| `processes` | `dask.multiprocessing` | CPU-bound | No | [dask/multiprocessing.py]() |
| `distributed` | `distributed.Client` | Multi-machine, large-scale | Yes | distributed package |

**Scheduler Selection Examples:**

From tests [dask/tests/test_base.py:872-891]():

```python
# Explicit scheduler argument
x.compute(scheduler="threads")

# Global configuration
with dask.config.set(scheduler="processes"):
    x.compute()

# Active distributed client (automatic)
from distributed import Client
client = Client()
x.compute()  # Uses distributed automatically
```

Sources: [dask/base.py:1050-1117](), [dask/tests/test_base.py:872-891]()

## Integration with Other Subsystems

The core execution engine integrates with other Dask subsystems through well-defined interfaces.

### Integration Points Diagram

```mermaid
graph TB
    subgraph "Collections (Page 3)"
        DF["DataFrame<br/>Page 3.1"]
        ARR["Array<br/>Page 3.2"]
        BAG["Bag<br/>Page 3.3"]
    end
    
    subgraph "Core Engine (This Page)"
        BASE["dask.base<br/>compute/persist"]
        HLG["HighLevelGraph<br/>Page 2.1"]
        OPT["Optimization<br/>Page 2.3"]
    end
    
    subgraph "Lower Levels"
        SCHED["Schedulers"]
        WORKERS["Workers/Threads"]
    end
    
    DF --> BASE
    ARR --> BASE
    BAG --> BASE
    
    BASE --> HLG
    HLG --> OPT
    OPT --> SCHED
    SCHED --> WORKERS
```

**Key Integration Points:**

1. **Collections → Engine**: Via `DaskMethodsMixin` methods and `__dask_graph__()` protocol
2. **Engine → Task Graphs**: Via `HighLevelGraph` and `Layer` abstractions (Page 2.1)
3. **Engine → Optimization**: Via `collections_to_expr()` and expression optimization (Page 2.3)
4. **Engine → Schedulers**: Via `get_scheduler()` and scheduler protocol

Sources: [dask/base.py:1-1200](), [dask/highlevelgraph.py:364-428]()

## Key Classes and Functions

### Core Execution Components

| Entity | Location | Purpose |
|--------|----------|---------|
| `DaskMethodsMixin` | [dask/base.py:255-395]() | Base class providing compute/persist/visualize |
| `compute()` | [dask/base.py:602-688]() | Execute multiple collections together |
| `persist()` | [dask/base.py:933-1030]() | Pre-compute and keep in lazy form |
| `get_scheduler()` | [dask/base.py:1050-1117]() | Select execution backend |
| `collections_to_expr()` | [dask/base.py:414-453]() | Convert collections to expressions |
| `unpack_collections()` | [dask/base.py:456-537]() | Extract collections from nested structures |
| `annotate()` | [dask/base.py:90-205]() | Attach metadata to tasks |
| `Delayed` | [dask/delayed.py:413-800]() | Build custom task graphs |
| `is_dask_collection()` | [dask/base.py:208-252]() | Check if object is a Dask collection |

Sources: [dask/base.py:1-1200](), [dask/delayed.py:1-1000]()

---

