<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [continuous_integration/recipe/meta.yaml](continuous_integration/recipe/meta.yaml)
- [dask/_task_spec.py](dask/_task_spec.py)
- [dask/array/__init__.py](dask/array/__init__.py)
- [dask/array/core.py](dask/array/core.py)
- [dask/array/tests/test_array_core.py](dask/array/tests/test_array_core.py)
- [dask/array/tests/test_atop.py](dask/array/tests/test_atop.py)
- [dask/bag/__init__.py](dask/bag/__init__.py)
- [dask/bag/core.py](dask/bag/core.py)
- [dask/bag/tests/test_bag.py](dask/bag/tests/test_bag.py)
- [dask/base.py](dask/base.py)
- [dask/blockwise.py](dask/blockwise.py)
- [dask/dataframe/_compat.py](dask/dataframe/_compat.py)
- [dask/dataframe/core.py](dask/dataframe/core.py)
- [dask/dataframe/dask_expr/io/tests/test_delayed.py](dask/dataframe/dask_expr/io/tests/test_delayed.py)
- [dask/dataframe/groupby.py](dask/dataframe/groupby.py)
- [dask/dataframe/methods.py](dask/dataframe/methods.py)
- [dask/dataframe/multi.py](dask/dataframe/multi.py)
- [dask/dataframe/shuffle.py](dask/dataframe/shuffle.py)
- [dask/dataframe/tests/test_arithmetics_reduction.py](dask/dataframe/tests/test_arithmetics_reduction.py)
- [dask/dataframe/tests/test_dataframe.py](dask/dataframe/tests/test_dataframe.py)
- [dask/dataframe/tests/test_groupby.py](dask/dataframe/tests/test_groupby.py)
- [dask/dataframe/tests/test_merge_column_and_index.py](dask/dataframe/tests/test_merge_column_and_index.py)
- [dask/dataframe/tests/test_multi.py](dask/dataframe/tests/test_multi.py)
- [dask/dataframe/tests/test_shuffle.py](dask/dataframe/tests/test_shuffle.py)
- [dask/dataframe/tests/test_utils_dataframe.py](dask/dataframe/tests/test_utils_dataframe.py)
- [dask/dataframe/utils.py](dask/dataframe/utils.py)
- [dask/delayed.py](dask/delayed.py)
- [dask/highlevelgraph.py](dask/highlevelgraph.py)
- [dask/optimization.py](dask/optimization.py)
- [dask/rewrite.py](dask/rewrite.py)
- [dask/tests/test_base.py](dask/tests/test_base.py)
- [dask/tests/test_delayed.py](dask/tests/test_delayed.py)
- [dask/tests/test_distributed.py](dask/tests/test_distributed.py)
- [dask/tests/test_highgraph.py](dask/tests/test_highgraph.py)
- [dask/tests/test_optimization.py](dask/tests/test_optimization.py)
- [dask/tests/test_rewrite.py](dask/tests/test_rewrite.py)
- [dask/tests/test_task_spec.py](dask/tests/test_task_spec.py)
- [dask/tests/test_utils.py](dask/tests/test_utils.py)
- [dask/utils.py](dask/utils.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [pyproject.toml](pyproject.toml)

</details>



This glossary defines core terms, jargon, and architectural concepts used within the Dask codebase. It is intended for onboarding engineers to bridge the gap between high-level concepts and specific code entities.

## Core Execution Engine Concepts

### Task Graph
A Directed Acyclic Graph (DAG) representing a computation. In Dask, this is often represented as a dictionary-like object where keys are task names and values are tuples containing functions and their arguments (which can be other keys).
*   **Implementation**: Traditionally a dictionary; evolved into `HighLevelGraph` for better optimization.
*   **Code Pointers**: [dask/highlevelgraph.py:1-50](), [dask/core.py:1-30]()
*   **Key Class**: `HighLevelGraph` [dask/highlevelgraph.py:69]()

### Layer
A component of a `HighLevelGraph` representing a single high-level operation (e.g., a `map_blocks` on an array). Layers allow Dask to perform optimizations like fusion without materializing the full task graph dictionary.
*   **MaterializedLayer**: A layer where the task dictionary is explicitly defined [dask/highlevelgraph.py:69]().
*   **Blockwise Layer**: A layer representing an N-dimensional grid operation, optimized for performance [dask/layers.py:67]().

### Scheduler
The engine that executes a task graph. Dask supports multiple schedulers: `threads`, `processes`, `sync` (synchronous), and `distributed`.
*   **Default Schedulers**: Defined in `dask.base.named_schedulers` [dask/base.py:12]().
*   **Code Pointers**: [dask/base.py:55-65](), [dask/local.py:1-20]()

### Tokenization
The process of generating unique, deterministic identifiers for Dask objects based on their state and dependencies. This ensures that the same computation results in the same task keys.
*   **Function**: `tokenize` [dask/base.py:68](), [dask/utils.py:62]()

---

## Data Collection Concepts

### Partition / Chunk
The fundamental unit of data in Dask. 
*   **DataFrame**: Data is split into `partitions`, each being a Pandas DataFrame [dask/dataframe/core.py:35-54]().
*   **Array**: Data is split into `chunks`, each being a NumPy-like array [dask/array/core.py:37-39]().

### Metadata (`_meta`)
A small, empty version of the underlying data (e.g., an empty Pandas DataFrame or a zero-length NumPy array) used to propagate dtypes and column names through the graph without computing data.
*   **Code Pointers**: `make_meta` [dask/dataframe/utils.py:45](), `compute_meta` [dask/array/utils.py:52]()

### Divisions
In Dask DataFrames, `divisions` define the index boundaries of each partition. If divisions are known, operations like `loc` can be optimized to only look at relevant partitions.
*   **Validation**: `valid_divisions` [dask/dataframe/utils.py:25]()
*   **Mapping**: `_get_divisions_map_partitions` [dask/dataframe/core.py:63-89]()

---

## System Architecture Diagrams

### From Collection to Result
This diagram illustrates how a user-facing collection call (like `.sum()`) transforms into a result via the `HighLevelGraph` and `Scheduler`.

```mermaid
graph TD
    UserCode["User Collection (dd.DataFrame/da.Array)"] -- "Call .compute()" --> Base["dask.base.compute()"]
    Base -- "Extract Graph" --> HLG["HighLevelGraph [dask.highlevelgraph]"]
    HLG -- "Optimize" --> Opt["optimize() [dask.optimization]"]
    Opt -- "Task Graph" --> Sched["Scheduler (e.g., dask.local.get_async)"]
    Sched -- "Execute Tasks" --> Workers["Workers/Threads"]
    Workers -- "Result" --> UserCode
```
**Sources**: [dask/base.py:55-65](), [dask/highlevelgraph.py:69](), [dask/core.py:11-30]()

### DataFrame Aggregation Pattern (Chunk-Combine-Aggregate)
Dask uses a multi-stage pattern for reductions like `sum` or `mean` to minimize data transfer.

```mermaid
graph TD
    subgraph Partitions
        P1["Partition 0 (pd.DataFrame)"]
        P2["Partition 1 (pd.DataFrame)"]
    end

    P1 --> C1["chunk() [dask.dataframe.groupby]"]
    P2 --> C2["chunk() [dask.dataframe.groupby]"]

    C1 --> COMB["combine()"]
    C2 --> COMB

    COMB --> AGG["agg() / finalize()"]
    AGG --> Res["Final Result (pd.Series/Scalar)"]
```
**Sources**: [dask/dataframe/groupby.py:197-220](), [dask/dataframe/core.py:163-200]()

---

## Technical Terms & Code Entities

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Blockwise** | A primitive for applying a function across multiple arrays with matching dimensions. | `dask.blockwise.blockwise` [dask/blockwise.py:65]() |
| **Delayed** | A decorator/class that wraps any Python function to make it lazy. | `dask.delayed.Delayed` [dask/delayed.py:68]() |
| **Bag** | A collection for unordered data, often used for initial processing of logs or JSON. | `dask.bag.core.Bag` [dask/bag/core.py:24]() |
| **Fusion** | An optimization that combines multiple task graph nodes into a single node to reduce overhead. | `fuse_linear_task_spec` [dask/bag/core.py:49]() |
| **Map Partitions** | The core method for applying a function to every partition of a Dask collection. | `map_partitions` [dask/dataframe/core.py:63]() |
| **Rechunking** | The process of changing the chunk boundaries of a Dask Array. | `plan_rechunk` [dask/array/core.py:178]() |
| **Shuffling** | Redistributing data between partitions, usually required for `set_index` or `merge`. | `dask.dataframe.shuffle` [dask/dataframe/shuffle.py:1]() |

---

## Infrastructure and Configuration

### Configuration System
Dask uses a global configuration dictionary that can be overridden by environment variables or YAML files.
*   **Access**: `dask.config` [dask/utils.py:30]()
*   **Usage**: [dask/dataframe/core.py:32](), [dask/array/core.py:35]()

### Build and Dependency Management
The project uses `setuptools` with `pyproject.toml` for metadata and dependency definitions.
*   **Build System**: `setuptools.build_meta` [pyproject.toml:1-4]()
*   **Python Support**: `>=3.10` [pyproject.toml:34]()
*   **Core Dependencies**: `click`, `cloudpickle`, `fsspec`, `toolz`, `partd` [pyproject.toml:35-51]()

**Sources**: [pyproject.toml:1-80](), [dask/utils.py:1-45]()