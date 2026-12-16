<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 2 Core Array System · fetched 2026-11-19 -->

# Core Array System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/ops.rst](docs/src/python/ops.rst)
- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of the core array system in MLX, which serves as the fundamental foundation for all data representation, operations, primitive dispatch, and execution graphs across hardware backends. 

For detailed technical explanations, implementation specifics, and deep dives, refer to the following child pages:
- [Array Data Structure and Memory Model](#2.1) — Detailed coverage of the `mlx::core::array` class, `ArrayDesc` structure, shared buffer system, lazy evaluation model, and array lifecycle states [mlx/array.h:27-235]().
- [Operations API and Type System](#2.2) — Documentation on core arithmetic, reshaping, slicing, broadcasting operations, type promotion rules, and `Dtype` definitions [mlx/ops.h:15-195]().
- [Primitives System and Backend Dispatch](#2.3) — Explanation of the `Primitive` base class, `eval_cpu` and `eval_gpu` dispatch mechanisms, primitive class hierarchies, and execution mapping [mlx/primitives.h:48-125]().
- [Python Bindings and Indexing](#2.4) — Details on Nanobind integration, the Python-C++ boundary, indexing systems, `array.at[]` APIs, pytree utilities, and NumPy interoperability [python/src/ops.cpp:60-155]().

---

## High-Level Architecture

The core array system bridges high-level mathematical expressions with efficient hardware execution through a layered architecture. User operations construct a lazy computation graph of `array` nodes [mlx/array.h:27-235]() backed by `Primitive` instances [mlx/primitives.h:49-125](), which are subsequently evaluated and dispatched to target hardware backends [mlx/transforms.cpp:80-294]().

Title: Core Architecture and Component Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        A["User Operation"] --> B["Lazy Computation Graph"]
        B --> C["Hardware Execution"]
    end
    
    subgraph "Code Entity Space"
        Array["mlx::core::array<br/>[mlx/array.h:27-235]()"]
        Desc["mlx::core::ArrayDesc<br/>[mlx/array.h]()"]
        Prim["mlx::core::Primitive<br/>[mlx/primitives.h:49-125]()"]
        CPU["Primitive::eval_cpu()<br/>[mlx/primitives.h:70-72]()"]
        GPU["Primitive::eval_gpu()<br/>[mlx/primitives.h:73-75]()"]
    end
    
    Array -->|"wraps"| Desc
    Desc -->|"has_primitive"| Prim
    Prim -->|"dispatches"| CPU
    Prim -->|"disponds"| GPU
```
Sources: [mlx/array.h:27-235](), [mlx/primitives.h:49-125](), [mlx/transforms.cpp:80-294]()

---

## 2.1 Array Data Structure and Memory Model

The fundamental building block in MLX is the `array` class [mlx/array.h:27-235](), which acts as a lightweight wrapper around a shared `ArrayDesc` descriptor. This design enables efficient copying, view creation, and reference sharing. Arrays participate in a lazy evaluation framework where memory allocation and computation are deferred until explicitly triggered via `eval()` [mlx/array.h:157-158]() or when data is accessed.

Arrays transition through three primary states during their lifecycle: `unscheduled`, `evaluated`, and `available` [mlx/array.h:387-401](). Shared buffer management is handled via `allocator::Buffer` objects coupled with custom deleters [mlx/array.h:11-22](), supporting zero-copy views, slicing, and transposition.

For details, see [Array Data Structure and Memory Model](#2.1).

Sources: [mlx/array.h:27-235](), [mlx/array.cpp:19-206]()

---

## 2.2 Operations API and Type System

MLX provides a comprehensive suite of core operations spanning arithmetic, reshaping, transposition, reduction, and linear algebra [mlx/ops.h:15-195](). Operations do not immediately execute calculations; instead, they construct graph nodes that bind inputs to appropriate `Primitive` operations.

The type system defines strict promotion rules and data types (`Dtype`), ensuring numerical consistency across mixed-precision calculations and interactions with external libraries like NumPy [python/src/ops.cpp:30-41]().

Title: Subsystem Interaction and Lifecycle Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Operation Creation"] --> L2["Lazy Evaluation"] --> L3["Hardware Dispatch"]
    end
    
    subgraph "Code Entity Space"
        E1["mlx::core::array<br/>[mlx/array.h:27]()"] --> E2["mlx::core::eval_impl()<br/>[mlx/transforms.cpp:80]()"]
        E2 --> E3["mlx::core::Primitive::eval_gpu()<br/>[mlx/primitives.h:73]()"]
    end
    
    L1 -.-> E1
    L2 -.-> E2
    L3 -.-> E3
```
Sources: [mlx/ops.h:15-195](), [mlx/array.h:27](), [mlx/transforms.cpp:80](), [mlx/primitives.h:73]()

For details, see [Operations API and Type System](#2.2).

Sources: [mlx/ops.h:15-195](), [python/src/ops.cpp:30-58]()

---

## 2.3 Primitives System and Backend Dispatch

At the heart of execution is the `Primitive` base class [mlx/primitives.h:48-125](), which represents a distinct computational operation (e.g., `Abs`, `Add`, `AddMM`). Each primitive defines backend-specific evaluation methods: `eval_cpu` for CPU execution and `eval_gpu` for accelerator execution (such as Metal on Apple Silicon or CUDA on NVIDIA GPUs) [mlx/primitives.h:70-75]().

Specialized subclasses inherit from `Primitive` or `UnaryPrimitive` [mlx/primitives.h:127-153]() to implement automatic differentiation (`jvp`, `vjp`) [mlx/primitives.h:78-93]() and vectorization (`vmap`) [mlx/primitives.h:100-102]().

For details, see [Primitives System and Backend Dispatch](#2.3).

Sources: [mlx/primitives.h:48-125]()

---

## 2.4 Python Bindings and Indexing

The Python frontend interacts with the C++ core via Nanobind bindings [python/src/ops.cpp:8-25](), bridging Python objects to native `array` and `Primitive` instances. This layer provides seamless support for advanced indexing (slices, integer arrays, boolean masks), the `array.at[]` update API, tree traversal utilities (`pytrees`), and zero-copy NumPy interoperability via data buffer protocols.

For details, see [Python Bindings and Indexing](#2.4).

Sources: [python/src/ops.cpp:8-155]()

---

