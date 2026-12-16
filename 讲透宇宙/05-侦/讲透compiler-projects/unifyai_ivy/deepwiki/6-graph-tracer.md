<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 6 Graph Tracer · fetched 2026-11-19 -->

# Graph Tracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)
- [pyproject.toml](pyproject.toml)

</details>



The Ivy Graph Tracer is a sophisticated subsystem designed to capture arbitrary Python code and framework-specific operations into a unified Directed Acyclic Graph (DAG). This process, initiated via `ivy.trace_graph`, allows Ivy to convert dynamic Python execution into a structured format suitable for optimization, serialization, and cross-framework transpilation.

## Overview of ivy.trace_graph

The primary entry point for tracing is `ivy.trace_graph`, which orchestrates a four-stage pipeline to transform a function or `ivy.Module` into a `Graph` object. This utility is critical for Ivy's ability to act as a transpiler, as it provides a clean Intermediate Representation (IR) of the logic being executed.

### The Tracing Pipeline

The tracing process follows a structured sequence:
1.  **Setup**: Initializing the tracing environment and preparing the input arguments.
2.  **Wrapping**: Monkey-patching functions and operators to log their execution.
3.  **Tracing**: Executing the code with `tracked_var_proxy` objects that record every operation performed on them.
4.  **Graph Construction**: Compiling the recorded operations into a `Graph` or `LazyGraph`.

For a deep dive into the entry point and the four stages, see [Tracing Pipeline & Graph Construction](#6.1).

### Key Components

| Component | Role | Source |
| :--- | :--- | :--- |
| `Graph` | The core data structure representing the traced DAG. | [ivy/utils/exceptions.py:61-61]() |
| `ivy.Module.trace_graph` | Method to trace stateful modules, capturing both logic and variables. | [ivy/stateful/module.py:105-107]() |
| `tracked_var_proxy` | A proxy object that intercepts operations to build the graph nodes. | (Details in [Special Ops, Control Flow & Graph Optimization](#6.2)) |
| `LazyGraph` | A graph that defers construction until the first execution, often used for dynamic shapes. | (Details in [Tracing Pipeline & Graph Construction](#6.1)) |

**Tracer Component Relationships**
```mermaid
graph TD
    Entry["ivy.trace_graph()"] --> Setup["Stage 1: Setup"]
    Setup --> Wrapping["Stage 2: Wrapping (wrapping.py)"]
    Wrapping --> Execution["Stage 3: Tracing (tracked_var_proxy)"]
    Execution --> Construction["Stage 4: Graph Construction (graph.py)"]
    Construction --> Output["Graph / LazyGraph Object"]

    subgraph "Stateful Tracing"
    Module["ivy.Module"] -- calls --> Entry
    end
```
Sources: [ivy/stateful/module.py:105-107](), [ivy/utils/exceptions.py:61-61]()

---

## Tracing and Stateful Modules

Stateful tracing is a core feature of the `ivy.Module` class. When a module is traced, Ivy ensures that internal variables (weights) and buffers are correctly represented as constants or inputs within the graph.

*   **Variable Discovery**: The tracer uses `_find_variables` to identify `ivy.Array` objects within the module's attributes [ivy/stateful/module.py:114-149]().
*   **Buffer Handling**: Non-trainable state is managed via `register_buffer` and stored in `self._buffers` [ivy/stateful/module.py:101-101]().

For details on how modules interact with the tracer, see [Tracing Pipeline & Graph Construction](#6.1).

---

## Special Operations and Control Flow

Tracing standard functional code is straightforward, but Python-native control flow (like `if` statements or `for` loops) and special built-in functions require specific handling.

*   **Control Flow**: Ivy uses experimental control flow operators to ensure that logical branches are preserved in the graph rather than being "baked in" based on the tracing-time values.
*   **Special Ops**: Helpers for operations like `len()`, `min()`, and `max()` are used to ensure these Python built-ins are recorded as nodes in the DAG.
*   **Graph Optimization**: Once a graph is constructed, the `graph_optimizer` can be applied to fuse operations or remove redundant nodes.

For details, see [Special Ops, Control Flow & Graph Optimization](#6.2).

**Code Entity Mapping: Tracing Infrastructure**
```mermaid
graph LR
    subgraph "Tracing Entry"
        Tracer["tracer.py"]
    end

    subgraph "Core Logic"
        Wrapping["wrapping.py"]
        Proxy["tracked_var_proxy"]
        CF["control_flow_experimental.py"]
    end

    subgraph "Output IR"
        G["graph.py: Graph"]
        LG["graph.py: LazyGraph"]
    end

    Tracer --> Wrapping
    Wrapping --> Proxy
    Proxy --> CF
    CF --> G
    G -.-> LG
```
Sources: [ivy/stateful/module.py:105-107](), [ivy/utils/exceptions.py:61-61]()

---

## Sub-Sections

### 6.1 [Tracing Pipeline & Graph Construction](#6.1)
Deep dive into `tracer.py`, `wrapping.py`, and the `Graph` classes. Covers how Ivy monkey-patches the backend to intercept calls and how `LazyGraph` handles dynamic inputs.

### 6.2 [Special Ops, Control Flow & Graph Optimization](#6.2)
Covers the complexities of tracing: handling Python built-ins, experimental control flow support, and the post-tracing optimization passes that clean up the generated DAG.

---

