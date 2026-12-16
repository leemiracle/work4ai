<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 4 Runner System · fetched 2026-11-19 -->

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/runner/parallel_runner.py](kedro/runner/parallel_runner.py)
- [kedro/runner/runner.py](kedro/runner/runner.py)
- [kedro/runner/sequential_runner.py](kedro/runner/sequential_runner.py)
- [kedro/runner/thread_runner.py](kedro/runner/thread_runner.py)
- [tests/pipeline/test_pipeline_integration.py](tests/pipeline/test_pipeline_integration.py)
- [tests/runner/conftest.py](tests/runner/conftest.py)
- [tests/runner/test_parallel_runner.py](tests/runner/test_parallel_runner.py)
- [tests/runner/test_sequential_runner.py](tests/runner/test_sequential_runner.py)
- [tests/runner/test_thread_runner.py](tests/runner/test_thread_runner.py)

</details>



The Runner System is responsible for executing Kedro pipelines. It handles the execution of nodes in the correct order based on their dependencies, manages dataset loading and saving, and provides different execution strategies to optimize performance. For information about the Pipeline System itself, see [Pipeline System](#3).

## Architecture and Components

The Runner System is designed around the `AbstractRunner` base class, with concrete implementations for different execution strategies.

```mermaid
classDiagram
    AbstractRunner <|-- SequentialRunner
    AbstractRunner <|-- ParallelRunner
    AbstractRunner <|-- ThreadRunner
    
    class AbstractRunner {
        +run(pipeline, catalog, hook_manager, run_id, only_missing_outputs)
        #_run(pipeline, catalog, hook_manager, run_id)
        #_get_executor(max_workers)*
        #_filter_pipeline_for_missing_outputs(pipeline, catalog)
        #_validate_catalog(catalog)
        #_validate_nodes(nodes)
        #_release_datasets(node, catalog, load_counts, pipeline)
        #_suggest_resume_scenario(pipeline, done_nodes, catalog)
    }
    
    class SequentialRunner {
        +__init__(is_async)
        #_get_executor(max_workers)
        #_run(pipeline, catalog, hook_manager, run_id)
    }
    
    class ParallelRunner {
        +__init__(max_workers, is_async)
        #_get_executor(max_workers)
        #_run(pipeline, catalog, hook_manager, run_id)
        #_validate_catalog(catalog)
        #_validate_nodes(nodes)
        #_set_manager_datasets(catalog)
        #_get_required_workers_count(pipeline)
    }
    
    class ThreadRunner {
        +__init__(max_workers, is_async)
        #_get_executor(max_workers)
        #_run(pipeline, catalog, hook_manager, run_id)
        #_get_required_workers_count(pipeline)
    }
```

Sources: [kedro/runner/runner.py:39-404](). [kedro/runner/sequential_runner.py:19-69](). [kedro/runner/parallel_runner.py:39-160](). [kedro/runner/thread_runner.py:21-100]()

### AbstractRunner

`AbstractRunner` is the base class that defines the interface and common logic for all runners. Its key responsibilities include:

1. Running pipelines with the `run()` method
2. Filtering pipelines for missing outputs with `_filter_pipeline_for_missing_outputs()`
3. Managing dataset lifecycle with `_release_datasets()`
4. Suggesting recovery after failures with `_suggest_resume_scenario()`

The abstract method `_run()` must be implemented by subclasses to define their specific execution strategy. The `run()` method accepts an `only_missing_outputs` parameter to skip nodes whose outputs already exist.

Sources: [kedro/runner/runner.py:39-404]()

### Built-in Runner Implementations

Kedro provides three built-in runner implementations:

#### SequentialRunner

Executes nodes one-by-one in sequence. This is the default runner and is suitable for simple pipelines. It returns `None` from `_get_executor()` to indicate sequential execution without an executor pool.

The `SequentialRunner` logs a message about synchronous mode when `is_async=False` to inform users about potential performance gains with the `--async` flag.

Sources: [kedro/runner/sequential_runner.py:19-69]()

#### ParallelRunner

Executes nodes in parallel using multiprocessing via `ProcessPoolExecutor`. This runner is suitable for CPU-bound tasks with independent nodes. It uses a `ParallelRunnerManager` to create shared `MemoryDataset` objects for inter-process communication.

The `ParallelRunner` requires special validation - nodes must be serializable and datasets cannot be marked with `_SINGLE_PROCESS`. It supports configurable multiprocessing context via the `KEDRO_MP_CONTEXT` environment variable.

Sources: [kedro/runner/parallel_runner.py:39-160]()

#### ThreadRunner

Executes nodes in parallel using threads via `ThreadPoolExecutor`. This runner is suitable for I/O-bound tasks. Unlike other runners, `ThreadRunner` does not support asynchronous dataset loading - if `is_async=True` is passed, it issues a warning and sets `is_async=False`.

The `ThreadRunner` automatically calculates the required number of threads based on pipeline structure and validates the `max_workers` parameter.

Sources: [kedro/runner/thread_runner.py:21-100]()

## Execution Flow

The following diagram shows how runners integrate with the Kedro framework:

```mermaid
flowchart TD
    subgraph "Kedro Pipeline Execution"
        A["KedroSession"] --> B["Runner"]
        B --> C["Pipeline"]
        B --> D["DataCatalog"]
        C --> E["Nodes"]
        D --> F["Datasets"]
        B --> G["Task"]
        G --> E
        G --> F
    end
```

Sources: [kedro/runner/runner.py:60-106]()

The execution flow in the `AbstractRunner._run()` method follows these steps:

```mermaid
flowchart TD
    A["Validate catalog and nodes"] --> B["Set manager datasets"]
    B --> C["Calculate load counts and dependencies"]
    C --> D["Get executor pool"]
    D --> E{"Executor is None?"}
    E -- "Yes (Sequential)" --> F["Execute nodes sequentially"]
    E -- "No (Parallel/Thread)" --> G["Initialize execution loop"]
    G --> H["Find ready nodes"]
    H --> I["Submit Task futures"]
    I --> J["Wait for completed futures"]
    J --> K["Process completed nodes"]
    K --> L["Release unused datasets"]
    L --> M{"All nodes executed?"}
    M -- "No" --> H
    M -- "Yes" --> N["Complete execution"]
    F --> N
```

Sources: [kedro/runner/runner.py:216-285]()

## Node Execution Strategies

The three built-in runners employ different execution strategies:

### Sequential Execution

In `SequentialRunner`, nodes are executed one after another:

```mermaid
sequenceDiagram
    participant R as Runner
    participant N1 as Node 1
    participant N2 as Node 2
    participant N3 as Node 3
    
    R->>N1: Execute
    N1-->>R: Complete
    R->>N2: Execute
    N2-->>R: Complete
    R->>N3: Execute
    N3-->>R: Complete
```

### Parallel Execution

In `ParallelRunner` and `ThreadRunner`, independent nodes are executed concurrently:

```mermaid
sequenceDiagram
    participant R as Runner
    participant N1 as Node 1
    participant N2 as Node 2
    participant N3 as Node 3
    participant N4 as Node 4
    
    R->>N1: Execute
    R->>N2: Execute in parallel
    N1-->>R: Complete
    N2-->>R: Complete
    R->>N3: Execute
    R->>N4: Execute in parallel
    N3-->>R: Complete
    N4-->>R: Complete
```

Sources: [kedro/runner/runner.py:172-241](). [kedro/runner/parallel_runner.py:126-160](). [kedro/runner/thread_runner.py:75-100]()

## Runner Comparison

| Runner | Execution Method | Best For | Limitations |
|--------|-----------------|----------|-------------|
| SequentialRunner | Sequential | Simple pipelines, Limited RAM | Slower for pipelines with independent nodes |
| ParallelRunner | Multiprocessing | CPU-bound tasks, Independent nodes | Higher memory usage, Serialization requirements |
| ThreadRunner | Multithreading | I/O-bound tasks | Limited by Python's GIL for CPU-bound tasks |

Sources: [docs/source/nodes_and_pipelines/run_a_pipeline.md:4-47]()

## Dataset Management

An important responsibility of runners is managing dataset lifecycles to optimize memory usage:

```mermaid
flowchart TD
    A["Load Input Datasets"] --> B["Execute Node"]
    B --> C["Save Output Datasets"]
    C --> D["Update Dataset Load Counters"]
    D --> E{"Dataset Still Needed?"}
    E -- "Yes" --> F["Keep Dataset in Memory"]
    E -- "No" --> G["Release Dataset"]
```

The `_release_datasets()` method decrements load counts and releases datasets when they are no longer needed:

Sources: [kedro/runner/runner.py:347-361](). [tests/runner/test_sequential_runner.py:179-253](). [tests/runner/test_parallel_runner.py:284-373](). [tests/runner/test_thread_runner.py:163-247]()

## Error Handling and Recovery

When a node fails, the runner provides a mechanism to suggest how to resume the pipeline:

```mermaid
flowchart TD
    A["Node Execution Fails"] --> B["Identify Completed Nodes"]
    B --> C["Find Nodes with Persisted Inputs"]
    C --> D["Generate from-nodes Command"]
    D --> E["Display Recovery Suggestion"]
```

The implementation uses helper functions to identify the appropriate nodes to resume from. The `_find_nodes_to_resume_from()` function performs breadth-first search to find all nodes that need to run, including those with non-persistent inputs.

Sources: [kedro/runner/runner.py:305-344](). [kedro/runner/runner.py:406-564]()

## Performance Optimization

### Worker Count Calculation

Both `ParallelRunner` and `ThreadRunner` automatically calculate the optimal number of workers based on the pipeline structure. The calculation uses the formula: `len(pipeline.nodes) - len(pipeline.grouped_nodes) + 1`, which accounts for the fact that nodes in the same layer (group) cannot run in parallel due to dependencies.

For `ParallelRunner`, the result is limited by `self._max_workers`. On Windows, the maximum workers is capped at 61 due to `ProcessPoolExecutor` limitations.

Sources: [kedro/runner/parallel_runner.py:105-118](). [kedro/runner/thread_runner.py:55-71]()

### Asynchronous Dataset Loading and Saving

Both `SequentialRunner` and `ParallelRunner` support asynchronous loading and saving of datasets through the `Task` class, which can improve performance for nodes with multiple inputs/outputs. The `is_async` parameter is passed to the `Task` constructor.

`ThreadRunner` explicitly does not support asynchronous mode and will issue a warning if `is_async=True` is passed, setting it to `False` instead.

Sources: [kedro/runner/runner.py:54](). [kedro/runner/sequential_runner.py:58-62](). [kedro/runner/thread_runner.py:45-51]()

## ParallelRunner Specifics

`ParallelRunner` has special requirements due to its use of multiprocessing:

1. **Node Serialization**: All nodes must be serializable using `ForkingPickler.dumps()`. Lambda functions, nested functions, and closures are not allowed.
2. **Dataset Validation**: The catalog must implement `SharedMemoryCatalogProtocol` and call `validate_catalog()` to ensure datasets are compatible with multiprocessing.
3. **Shared Memory**: Uses `ParallelRunnerManager` to create shared `MemoryDataset` objects via `set_manager_datasets()`.

The `_validate_nodes()` method checks serialization by attempting to pickle each node, raising `AttributeError` for unsupported nodes.

Sources: [kedro/runner/parallel_runner.py:74-103](). [tests/runner/test_parallel_runner.py:139-217]()

## Creating Custom Runners

You can create custom runners by extending the `AbstractRunner` class. This requires implementing two abstract methods:

```mermaid
flowchart TD
    A["Extend AbstractRunner"] --> B["Implement _get_executor(max_workers)"]
    B --> C["Override _run() if needed"]
    C --> D["Add custom validation methods"]
    D --> E["Register via entry points or import"]
```

Key methods to implement:
- `_get_executor(max_workers)`: Return an `Executor` instance or `None` for sequential execution
- Optionally override `_validate_catalog()`, `_validate_nodes()`, or `_set_manager_datasets()`

The base `_run()` method in `AbstractRunner` provides common execution logic that works with any executor type.

Sources: [kedro/runner/runner.py:192-195](). [kedro/runner/runner.py:362-377]()

## Best Practices

1. **Choose the appropriate runner for your pipeline:**
   - For simple pipelines: `SequentialRunner` (default)
   - For CPU-bound pipelines with independent nodes: `ParallelRunner`
   - For I/O-bound pipelines: `ThreadRunner`

2. **Enable asynchronous loading/saving for performance:**
   ```bash
   kedro run --async
   ```
   Note: Not supported by `ThreadRunner`

3. **When using ParallelRunner:**
   - Use `SharedMemoryDataCatalog` instead of `DataCatalog`
   - Ensure all nodes use pure functions (no side effects)
   - Avoid lambda functions, nested functions, and closures
   - Ensure datasets are serializable and not marked `_SINGLE_PROCESS`
   - Configure multiprocessing context with `KEDRO_MP_CONTEXT` environment variable

4. **Performance optimization:**
   - Use `only_missing_outputs=True` to skip nodes with existing outputs
   - Let runners auto-calculate worker counts or tune `max_workers` manually
   - Monitor memory usage with dataset release mechanisms

Sources: [kedro/runner/parallel_runner.py:74-103](). [kedro/runner/thread_runner.py:45-51](). [tests/runner/test_parallel_runner.py:139-217]()

## Running a Pipeline

To run a pipeline with a specific runner, use the `kedro run` command with the `--runner` option:

```bash
# Sequential runner (default)
kedro run

# Parallel runner
kedro run --runner=ParallelRunner

# Thread runner
kedro run --runner=ThreadRunner

# With asynchronous loading/saving
kedro run --async

# Custom runner
kedro run --runner=my_package.my_runner.MyCustomRunner
```

Sources: [docs/source/nodes_and_pipelines/run_a_pipeline.md:4-132]()

The Runner System is a core component of Kedro that enables efficient execution of data pipelines while handling dependencies, optimizing resource usage, and providing different performance characteristics to suit various requirements.

---

