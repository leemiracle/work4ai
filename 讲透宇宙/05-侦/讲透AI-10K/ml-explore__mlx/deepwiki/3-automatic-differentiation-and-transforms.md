<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 3 Automatic Differentiation and Transforms · fetched 2026-11-19 -->

# Automatic Differentiation and Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/common/compiled.cpp](mlx/backend/common/compiled.cpp)
- [mlx/backend/common/compiled.h](mlx/backend/common/compiled.h)
- [mlx/compile.cpp](mlx/compile.cpp)
- [mlx/compile.h](mlx/compile.h)
- [mlx/compile_impl.h](mlx/compile_impl.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/transforms.h](mlx/transforms.h)
- [mlx/transforms_impl.h](mlx/transforms_impl.h)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/src/transforms.cpp](python/src/transforms.cpp)
- [python/tests/test_compile.py](python/tests/test_compile.py)
- [python/tests/test_threads.py](python/tests/test_threads.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/compile_tests.cpp](tests/compile_tests.cpp)

</details>



## Purpose and Scope

This page introduces MLX's transform system, which provides composable function transformations for automatic differentiation, vectorization, and graph optimization. Transforms are higher-order functions that take a computation and return a modified version of that computation with new capabilities.

The transform system consists of three main categories:
- **Automatic Differentiation**: Computing gradients via `grad`, `vjp`, and `jvp` (detailed in child page [Automatic Differentiation (VJP and JVP)](#3.2))
- **Vectorization**: Automatic batching via `vmap` (detailed in child page [Vectorization (vmap)](#3.3))  
- **Compilation**: Graph optimization and fusion via `compile` (detailed in child page [Compilation and Graph Optimization](#3.4))

For information about the underlying computational graph structure and lazy evaluation, see child page [Computation Graph and Evaluation](#3.1). For details about the array data structure itself, see [Core Array System](#2).

Sources: `mlx/transforms.h`, `mlx/compile.h`

## Transform System Architecture

The transform system operates by tracing computational graphs and applying transformations at the primitive level. All transforms work by marking arrays as tracers, executing the function to capture the graph structure, then applying primitive-level transformations.

**Transform System Components**

```mermaid
graph TB
    subgraph "UserAPI"
        GRAD["mx.grad"]
        VJP["mx.vjp"]
        VMAP["mx.vmap"]
        COMPILE["mx.compile"]
    end
    
    subgraph "TransformImplementation"
        VJP_IMPL["vjp() mlx/transforms.cpp:327-504"]
        JVP_IMPL["jvp() mlx/transforms.cpp:526-639"]
        VMAP_TRACE["vmap_trace() mlx/transforms_impl.h:9-12"]
        VMAP_REPLACE["vmap_replace() mlx/transforms_impl.h:14-19"]
        COMPILE_TRACE["compile_trace() mlx/compile_impl.h:46-50"]
        COMPILE_DFS["compile_dfs() mlx/compile_impl.h:56-59"]
        COMPILE_SIMPLIFY["compile_simplify() mlx/compile_impl.h:61-66"]
    end
    
    subgraph "TracingInfrastructure"
        INTRACING["InTracing mlx/transforms_impl.h:24-49"]
        RETAINGRAPH["RetainGraph mlx/transforms_impl.h:67-81"]
        TRACER_FLAG["array::is_tracer mlx/array.cpp:164-167"]
    end
    
    subgraph "PrimitiveInterface"
        PRIM_VJP["Primitive::vjp"]
        PRIM_JVP["Primitive::jvp"]
        PRIM_VMAP["Primitive::vmap"]
    end
    
    GRAD --> VJP_IMPL
    VJP --> VJP_IMPL
    VMAP --> VMAP_TRACE
    VMAP --> VMAP_REPLACE
    COMPILE --> COMPILE_TRACE
    COMPILE --> COMPILE_DFS
    COMPILE --> COMPILE_SIMPLIFY
    
    VJP_IMPL --> INTRACING
    VJP_IMPL --> RETAINGRAPH
    VJP_IMPL --> PRIM_VJP
    
    JVP_IMPL --> INTRACING
    JVP_IMPL --> PRIM_JVP
    
    VMAP_TRACE --> INTRACING
    VMAP_REPLACE --> PRIM_VMAP
    
    COMPILE_TRACE --> INTRACING
    
    TRACER_FLAG --> INTRACING
```

Sources: [mlx/transforms.cpp:1-1066](), [mlx/compile.cpp:1-1286](), [mlx/transforms_impl.h:1-109](), [mlx/transforms.h:1-231](), [mlx/array.cpp:164-167]()

## Transform Composition

A key feature of MLX's transform system is that transforms compose naturally. You can apply transforms in any order to build complex functionality from simple building blocks.

**Transform Composition Patterns**

```mermaid
graph LR
    subgraph "CommonCompositions"
        F1["fun(x)"]
        
        GRAD_COMP["mx.compile(mx.grad(fun))"]
        VMAP_GRAD["mx.vmap(mx.grad(fun))"]
        GRAD_VMAP["mx.grad(mx.vmap(fun))"]
        COMPILE_VMAP["mx.compile(mx.vmap(fun))"]
        
        F1 --> GRAD_COMP
        F1 --> VMAP_GRAD
        F1 --> GRAD_VMAP
        F1 --> COMPILE_VMAP
    end
    
    subgraph "ExecutionOrder"
        OUTER["OuterTransformTraces"]
        INNER["InnerFunctionExecutes"]
        PRIM["PrimitivesTransformed"]
        
        OUTER --> INNER --> PRIM
    end
```

Common composition examples:

| Composition | Use Case | Example |
|------------|----------|---------|
| `compile(grad(f))` | Fast gradient computation | Optimize gradient tape |
| `vmap(grad(f))` | Batched gradients | Jacobian computation |
| `grad(vmap(f))` | Gradient of batched function | Gradient through batch operations |
| `compile(vmap(f))` | Optimized batching | Fast batch processing |
| `grad(grad(f))` | Second derivatives | Hessian computation |

Sources: [python/tests/test_compile.py:101-133](), [tests/compile_tests.cpp:43-55]()

## Tracing Mechanism

All transforms rely on a tracing mechanism to capture the computational graph. During tracing, arrays are marked as tracers using the `is_tracer` flag, which prevents graph detachment during evaluation.

**Tracing State Management**

The `InTracing` class manages tracing state using a stack-based approach [mlx/transforms_impl.h:24-49](). This ensures nested transforms work correctly and that evaluation doesn't destroy graphs during transformation.

```mermaid
graph TB
    subgraph "TracingState"
        STACK["trace_stack() mlx/transforms.cpp:69-72"]
        GRAD_COUNTER["grad_counter mlx/transforms.cpp:73"]
        IN_TRACING["in_tracing() mlx/transforms_impl.h:34-36"]
        IN_DYNAMIC["in_dynamic_tracing() mlx/transforms_impl.h:37-40"]
        IN_GRAD["in_grad_tracing() mlx/transforms_impl.h:42-44"]
    end
    
    subgraph "ArrayTracerFlags"
        IS_TRACER["array::is_tracer mlx/array.cpp:164-167"]
    end
    
    subgraph "EvalBehavior"
        EVAL["eval()"]
        CHECK["is_tracer() check"]
        DETACH["detach() or keep graph"]
        
        EVAL --> CHECK
        CHECK -->|"tracer"| DETACH
        CHECK -->|"not tracer"| DETACH
    end
    
    STACK --> IN_TRACING
    STACK --> IN_DYNAMIC
    GRAD_COUNTER --> IN_GRAD
    
    IN_TRACING --> IS_TRACER
    IS_TRACER --> CHECK
```

Sources: [mlx/transforms_impl.h:24-109](), [mlx/array.cpp:164-167](), [mlx/transforms.cpp:27-47]()

Key tracing mechanisms:
- **`InTracing` Scope Guard** [mlx/transforms_impl.h:24-49](): Creates a scope marking the context as being inside a transform, maintaining nested `(dynamic, grad)` flags and incrementing `grad_counter`.
- **`RetainGraph` Scope Guard** [mlx/transforms_impl.h:67-81](): Prevents graph detachment during evaluation.
- **Array Tracer Flag** [mlx/array.cpp:164-167](): `is_tracer()` returns true if the array was marked as a tracer during graph construction and a tracing context is active.

## Transform Function Overview

### Automatic Differentiation

MLX provides reverse-mode and forward-mode automatic differentiation. For details, see [Automatic Differentiation (VJP and JVP)](#3.2).
- `grad`: Reverse-mode gradient wrapper around `value_and_grad`.
- `value_and_grad`: Computes function value and gradient via `vjp`.
- `vjp`: Vector-Jacobian product (reverse-mode).
- `jvp`: Jacobian-vector product (forward-mode).

Sources: [mlx/transforms.cpp:327-650](), [mlx/transforms.h:26-127]()

### Vectorization (`vmap`)

The `vmap` transform automatically vectorizes functions over batch dimensions. For details, see [Vectorization (vmap)](#3.3).
- **Trace Phase** (`vmap_trace`): Execute function on reduced-dimension placeholder arrays [mlx/transforms_impl.h:9-12]().
- **Replace Phase** (`vmap_replace`): Transform each primitive using `Primitive::vmap` [mlx/transforms_impl.h:14-19]().

Sources: [mlx/transforms_impl.h:9-19](), [mlx/transforms.h:129-185]()

### Compilation (`compile`)

The `compile` transform optimizes computational graphs through tracing, simplification, and fusion. For details, see [Compilation and Graph Optimization](#3.4).
- **Trace** (`compile_trace`): Capture graph [mlx/compile_impl.h:46-50]().
- **Build Tape** (`compile_dfs`) [mlx/compile_impl.h:56-59]().
- **Simplify** (`compile_simplify`) [mlx/compile_impl.h:61-66]().
- **Fuse**: Combine fusable primitives into `Compiled` primitives.

Sources: [mlx/compile.cpp:1-1286](), [mlx/compile_impl.h:1-77]()

## Python Bindings

The Python API provides an ergonomic interface to the C++ transform system:
- Argument selection via `argnums` and `argnames` [python/src/transforms.cpp:40-67]().
- PyTree flattening and unflattening for nested structures [python/src/transforms.cpp:126-176]().

**Python Transform Wrapping Pattern**

```mermaid
graph TB
    subgraph "PythonUserCode"
        PY_FUN["fun(x, y)"]
        PY_GRAD["mx.grad()"]
    end
    
    subgraph "PythonBindingLayer"
        VALIDATE["validate_argnums_argnames python/src/transforms.cpp:40-67"]
        WRAPPER["py_value_and_grad python/src/transforms.cpp:69-100"]
        FLATTEN["tree_flatten"]
    end
    
    subgraph "CppTransformLayer"
        CPP_VJP["vjp() mlx/transforms.cpp:327"]
    end
    
    PY_GRAD --> VALIDATE
    VALIDATE --> WRAPPER
    WRAPPER --> FLATTEN
    FLATTEN --> CPP_VJP
```

Sources: [python/src/transforms.cpp:1-199]()

## Transform Guarantees and Limitations

- **Purity Requirements**: Functions passed to transforms must be pure. Captured closures are frozen at compilation time [python/tests/test_compile.py:159-213]().
- **Eval Restrictions**: Calling `eval()` on arrays during function transformations like `compile` or `vmap` is forbidden [mlx/transforms.cpp:129-142]().
- **Async Eval Restrictions**: `async_eval` is prohibited inside graph transformations [mlx/transforms.cpp:125-128]().

Sources: [mlx/transforms.cpp:120-143](), [python/tests/test_compile.py:159-213]()

---

