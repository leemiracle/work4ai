<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 7 JIT and Tracing · fetched 2026-11-17 -->

# JIT and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)
- [imperative/python/megengine/jit/__init__.py](imperative/python/megengine/jit/__init__.py)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/traced_module/__init__.py](imperative/python/megengine/traced_module/__init__.py)
- [imperative/python/megengine/traced_module/checker.py](imperative/python/megengine/traced_module/checker.py)
- [imperative/python/megengine/traced_module/expr.py](imperative/python/megengine/traced_module/expr.py)
- [imperative/python/megengine/traced_module/module_tracer.py](imperative/python/megengine/traced_module/module_tracer.py)
- [imperative/python/megengine/traced_module/node.py](imperative/python/megengine/traced_module/node.py)
- [imperative/python/megengine/traced_module/pytree.py](imperative/python/megengine/traced_module/pytree.py)
- [imperative/python/megengine/traced_module/serialization.py](imperative/python/megengine/traced_module/serialization.py)
- [imperative/python/megengine/traced_module/tm_config.py](imperative/python/megengine/traced_module/tm_config.py)
- [imperative/python/megengine/traced_module/traced_module.py](imperative/python/megengine/traced_module/traced_module.py)
- [imperative/python/megengine/traced_module/utils.py](imperative/python/megengine/traced_module/utils.py)
- [imperative/python/megengine/utils/comp_graph_tools.py](imperative/python/megengine/utils/comp_graph_tools.py)
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)
- [imperative/python/src/graph_rt.h](imperative/python/src/graph_rt.h)
- [imperative/python/src/module_trace.h](imperative/python/src/module_trace.h)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/test/unit/core/test_megbrain_graph.py](imperative/python/test/unit/core/test_megbrain_graph.py)
- [imperative/python/test/unit/core/test_serialization.py](imperative/python/test/unit/core/test_serialization.py)
- [imperative/python/test/unit/core/test_tensor_wrapper.py](imperative/python/test/unit/core/test_tensor_wrapper.py)
- [imperative/python/test/unit/jit/test_tracing.py](imperative/python/test/unit/jit/test_tracing.py)
- [imperative/python/test/unit/traced_module/test_modification.py](imperative/python/test/unit/traced_module/test_modification.py)
- [imperative/python/test/unit/traced_module/test_qat_module.py](imperative/python/test/unit/traced_module/test_qat_module.py)
- [imperative/python/test/unit/traced_module/test_serialization.py](imperative/python/test/unit/traced_module/test_serialization.py)
- [imperative/python/test/unit/traced_module/test_trace_module.py](imperative/python/test/unit/traced_module/test_trace_module.py)

</details>



This document explains MegEngine's Just-In-Time (JIT) compilation and tracing system, which allows for capturing and optimizing the execution of Python functions and modules into efficient computation graphs. JIT tracing is essential for improving performance, enabling various optimizations, and preparing models for deployment.

## Introduction to JIT and Tracing

MegEngine's JIT and tracing system provides a way to convert imperative (eager) execution into optimized graph-based execution. When a function is traced, its operations are recorded rather than immediately executed, allowing the system to analyze and optimize the entire computation graph.

The core functionality is implemented through the `trace` decorator, which can be applied to functions to enable tracing capabilities:

```python
from megengine.jit import trace

@trace(symbolic=True)
def my_function(x):
    return x * 2 + 1
```

When a traced function is called, the system records the operations, builds a computation graph, and can apply various optimizations before executing the actual computation.

Sources: 
- [imperative/python/megengine/jit/tracing.py:96-221]()
- [imperative/python/megengine/jit/__init__.py:1-8]()

## Tracing System Architecture

```mermaid
flowchart TB
    subgraph "Tracing API"
        trace["trace decorator"]
        exclude["exclude_from_trace()"]
        is_tracing["is_tracing()"]
    end

    subgraph "Execution Backends"
        normal["Normal Execution"]
        without_host["Without Host Execution"]
        imperative["Imperative Runtime"]
        graph["Computing Graph"]
    end

    subgraph "Optimization"
        graphOpt["Graph Optimization"]
        memOpt["Memory Optimization"]
        DTR["Dynamic Tensor Release"]
    end

    subgraph "Serialization"
        dump["dump()"]
        GraphInference["GraphInference"]
    end

    trace --> active_trace
    active_trace --> normal
    active_trace --> without_host
    normal --> graph
    without_host --> graph
    graph --> graphOpt
    graph --> memOpt
    graph --> DTR
    graph --> dump
    dump --> GraphInference
    exclude --> skip_tracing
    skip_tracing --> active_trace
```

Sources:
- [imperative/python/megengine/jit/tracing.py:64-72]()
- [imperative/python/megengine/jit/tracing.py:75-89]()
- [imperative/python/megengine/jit/tracing.py:96-221]()
- [imperative/python/megengine/utils/comp_graph_tools.py:19-27]()

## The `trace` Class

The `trace` class is the central component that handles JIT tracing in MegEngine. It's implemented as a decorator that can be applied to Python functions to enable tracing functionality.

### Core Configuration Options

The `trace` decorator accepts several configuration parameters to control tracing behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `symbolic` | bool | False | Whether to apply symbolic execution for tracing |
| `capture_as_const` | bool | False | Capture global vars or closures as const values |
| `record_only` | bool | False | If True, won't run even if the function is called |
| `sublinear_memory_config` | SublinearMemoryConfig | None | Configuration for sublinear memory optimization |
| `dtr_config` | DTRConfig | None | Configuration for DTR sublinear memory optimization |
| `profiling` | bool | False | Whether to profile compiled trace |
| `opt_level` | int | 2 | Optimization level for compiling trace |
| `graph_opt_config` | GraphOptimizationConfig | None | Configuration for graph optimization |
| `symbolic_shape` | bool | True | Whether to use symbolic shape for tracing |
| `without_host` | bool | False | Execution strategy for non-first invocations |
| `imperative` | bool | False | Whether to use imperative runtime for execution |

These options provide fine-grained control over how the tracing process works and how the resulting computation graph is optimized and executed.

Sources:
- [imperative/python/megengine/jit/tracing.py:128-142]()

### Tracing State Management

The tracing system maintains global state to track the active tracing context:

- `active_trace`: A global variable that references the currently active trace
- `skip_tracing`: Controls whether operations should be excluded from the trace
- `is_tracing()`: A function that checks if tracing is currently active

```python
# Check if we're currently in a tracing context
if is_tracing():
    # Do something special for tracing
    ...
else:
    # Regular execution
    ...

# Exclude a section of code from tracing
with exclude_from_trace():
    # This code won't be traced
    intermediate_result = expensive_computation()
```

Sources:
- [imperative/python/megengine/jit/tracing.py:64-72]()
- [imperative/python/megengine/jit/tracing.py:75-89]()

## Tracing Execution Flow

The execution flow of a traced function varies depending on the configuration options. There are three main execution paths:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Trace as "trace decorator"
    participant Context as "Tracing Context"
    participant EvalTrans as "Eval Transformation"
    participant SymbolTrans as "Symbol Transformation"
    participant Graph as "Computing Graph"
    
    User->>Trace: Call traced function
    Trace->>Context: Enter tracing context
    
    alt symbolic=True
        Context->>SymbolTrans: Enable symbolic execution
        Note over SymbolTrans: Captures operation graph<br>without executing computations
    else symbolic=False
        Context->>EvalTrans: Enable evaluation transformation
        Note over EvalTrans: Records operations<br>while executing them
    end
    
    Context->>User: Execute function body
    User->>Context: Operations are recorded
    Context->>Trace: Exit tracing context
    
    alt first_call
        Trace->>Graph: Compile graph
    end
    
    alt without_host=True
        Graph->>Graph: Execute without Python host code
    else without_host=False
        User->>Graph: Execute with Python host code
    end
    
    Graph->>User: Return results
```

Sources:
- [imperative/python/megengine/jit/tracing.py:349-355]()
- [imperative/python/megengine/jit/tracing.py:357-387]()
- [imperative/python/megengine/jit/tracing.py:389-502]()
- [imperative/python/megengine/jit/tracing.py:504-751]()

### Normal Tracing

In normal tracing mode (`without_host=False`), the traced function is executed normally, but operations are recorded to build a computation graph. On subsequent calls, the function body is still executed, but operations can be optimized.

The key steps in normal tracing are:
1. Set up the tracing environment
2. Execute the function while recording operations
3. Process inputs and outputs
4. Build and optimize the computation graph

Sources:
- [imperative/python/megengine/jit/tracing.py:357-387]()

### Without Host Tracing

In without-host mode (`without_host=True`), the function body is only executed on the first call to build the computation graph. On subsequent calls, the Python host code is bypassed, and the computation graph is executed directly.

There are two variants of without-host tracing:
1. **Standard without-host**: Traces a specific function
2. **Overall without-host**: Captures an entire training step including forward, backward, and parameter updates

Without-host tracing offers better performance since it avoids Python interpreter overhead after the first call, but it has less flexibility.

Sources:
- [imperative/python/megengine/jit/tracing.py:389-502]()
- [imperative/python/megengine/jit/tracing.py:504-751]()

## Graph Optimization

Once a computation graph is built through tracing, various optimizations can be applied to improve performance and memory usage.

### Optimization Levels

The `opt_level` parameter (default: 2) controls the level of optimization applied:

- **Level 0**: No optimizations
- **Level 1**: Basic optimizations (fusion of simple operations)
- **Level 2**: Advanced optimizations (operator fusion, memory planning, etc.)

### Memory Optimization

Memory optimization is critical for large models that might otherwise exceed available device memory:

1. **Sublinear Memory Optimization**: Reduces peak memory usage by strategically recomputing some intermediate results instead of storing them
2. **DTR (Dynamic Tensor Release)**: Dynamically releases tensor memory when it's no longer needed

These optimizations can be configured using the `sublinear_memory_config` and `dtr_config` parameters.

Sources:
- [imperative/python/megengine/jit/tracing.py:152-203]()
- [imperative/python/src/graph_rt.cpp:524-544]()

## Serialization and Deployment

Traced functions can be serialized for deployment using the `dump` method. This creates a binary representation of the computation graph that can be loaded and executed without the original Python code.

The serialization process includes:
1. Capturing the computation graph
2. Applying inference optimizations
3. Serializing to a binary format

```python
@trace(symbolic=True, capture_as_const=True)
def my_function(x):
    return x * 2 + 1

# Execute the function once to trace it
input_tensor = mge.tensor([1.0])
my_function(input_tensor)

# Dump the traced function to a file
with open("my_function.mge", "wb") as f:
    my_function.dump(f)

# Load and execute the function
from megengine.utils.comp_graph_tools import GraphInference
model = GraphInference("my_function.mge")
result = model.run(input_tensor)
```

Sources:
- [imperative/python/megengine/core/tensor/megbrain_graph.py:369-436]()
- [imperative/python/megengine/utils/comp_graph_tools.py:314-348]()

## TracedModule System

For more complex models, MegEngine provides the `TracedModule` system, which extends tracing capabilities to entire modules.

```mermaid
classDiagram
    class TracedModule {
        +graph: InternalGraph
        +forward()
        +dump()
        +apply()
    }
    
    class InternalGraph {
        +nodes(): List[Node]
        +_exprs: List[Expr]
        +inputs: List[Node]
        +outputs: List[Node]
    }
    
    class Node {
        +expr: Expr
        +users: List[Expr]
        +name: str
        +qualname: str
    }
    
    class TensorNode {
        +_shape: Tuple[int]
        +_dtype: numpy.dtype
        +_value: Tensor
    }
    
    class ModuleNode {
        +module_type: Type[Module]
        +owner: Module
    }
    
    class Expr {
        +inputs: List[Node]
        +outputs: List[Node]
        +const_val: List[Any]
        +arg_def: TreeDef
        +out_def: TreeDef
    }
    
    TracedModule *-- InternalGraph
    InternalGraph *-- "many" Node
    InternalGraph *-- "many" Expr
    Node <|-- TensorNode
    Node <|-- ModuleNode
    Expr --> "many" Node : inputs/outputs
```

The TracedModule system captures the structure of a module's forward method in an `InternalGraph`, which consists of `Node` objects (representing tensors and modules) and `Expr` objects (representing operations).

Sources:
- [imperative/python/megengine/traced_module/traced_module.py:496-535]()
- [imperative/python/megengine/traced_module/node.py:21-62]()
- [imperative/python/megengine/traced_module/expr.py:89-186]()

## Conclusion

MegEngine's JIT and tracing system provides powerful capabilities for optimizing and deploying deep learning models. By capturing computation as a graph instead of imperative operations, it enables:

1. Significant performance improvements through various optimizations
2. Reduced memory usage through memory planning and tensor reuse
3. Serialization for deployment on various platforms

The system offers flexibility through different tracing modes and configuration options, allowing users to balance performance, flexibility, and ease of use.

Sources:
- [imperative/python/megengine/jit/tracing.py:96-221]()
- [imperative/python/megengine/jit/__init__.py:1-8]()
- [imperative/python/megengine/traced_module/__init__.py:1-25]()

---

