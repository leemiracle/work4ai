<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 4 Scheduling and Memory Planning · fetched 2026-11-17 -->

# Scheduling and Memory Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the tinygrad scheduling and memory planning subsystem. This layer is responsible for transforming a lazy UOp computation graph into an ordered, memory-optimized sequence of executable units. The process involves lowering high-level tensor operations into kernel graphs, dependency analysis, topological sorting, and buffer allocation planning.

- For details on building the execution schedule and dependency tracking, see [Schedule Creation and Kernel Grouping](#4.1).
- For buffer lifetime analysis and allocation strategies, see [Memory Planning and Buffer Management](#4.2).
- For the conversion of tensor-level operations to loop-based kernel graphs, see [Rangeify and Indexing Pipeline](#4.3).

---

## Role in the System

Scheduling is the bridge between the **Lazy UOp Graph** (built by `Tensor` operations) and the **Hardware Execution** layer. When a tensor is realized, the scheduler traverses the computation graph, identifies kernel boundaries, determines a correct execution order respecting data dependencies, and plans memory usage to minimize peak allocation.

### High-level position of the scheduler

```mermaid
graph LR
  subgraph "Frontend (Natural Language Space)"
    T["Tensor / Lazy UOp Graph"]
  end
  subgraph "Scheduling Subsystem (Code Entity Space)"
    R["run_rangeify / IndexingContext\n(tinygrad/schedule/indexing.py)"]
    S["create_schedule / Kahn's Algorithm\n(tinygrad/schedule/__init__.py)"]
    M["memory_plan_rewrite\n(tinygrad/schedule/memory.py)"]
  end
  subgraph "Backend"
    E["Ops.LINEAR / Ops.CALL"]
    J["run_linear / get_runtime\n(tinygrad/engine/realize.py)"]
  end

  T --> R
  R --> S
  S --> M
  M --> E
  E --> J
```

Sources: [tinygrad/schedule/indexing.py:11-21](), [tinygrad/schedule/__init__.py:31-79](), [tinygrad/schedule/memory.py:6-35](), [tinygrad/engine/realize.py:6-7]()

---

## Scheduling Pipeline Overview

The scheduling process transforms a "big sink" UOp representing all output computations into a linear sequence of kernels executable on target hardware. It involves lowering high-level tensor movement operations into loop-based kernel graphs and then ordering the resulting kernels with dependency tracking.

### Scheduling Flow and Code Entities

```mermaid
flowchart TD
  Sink["Ops.SINK (big_sink)"] --> Sched["graph_rewrite\n(pm_generate_realize_map)"]
  Sched --> LG["lower_sink_to_linear\n(tinygrad/schedule/__init__.py)"]
  LG --> RK["run_rangeify\n(tinygrad/schedule/indexing.py)"]
  RK --> CS["create_schedule\n(Kahn's Algorithm)"]
  CS --> Lin["Ops.LINEAR (UOp sequence)"]
  Lin --> MP["memory_plan_rewrite\n(tinygrad/schedule/memory.py)"]
  MP --> Result["Linear Schedule + var_vals"]
```

Sources: [tinygrad/schedule/indexing.py:45-54](), [tinygrad/schedule/__init__.py:31-79](), [tinygrad/schedule/memory.py:10-32]()

---

## Key Components

### 1. Schedule Creation and Topological Sort

The scheduler constructs a kernel dependency graph from the UOp graph by identifying producer-consumer relationships along the graph edges. It uses Kahn's algorithm to perform a topological sort, producing an `Ops.LINEAR` UOp that sequences kernel executions correctly. Kernels are represented as `Ops.CALL` units within this linear schedule.

This ordering ensures data dependencies are respected while enabling kernel fusion and kernel groupings that improve performance.

- For detailed implementation and algorithmic approach, see [Schedule Creation and Kernel Grouping](#4.1).

Sources: [tinygrad/schedule/__init__.py:31-79]()

---

### 2. Memory Planning and Buffer Allocation

After the schedule is fixed, the system carries out buffer lifetime analysis by tracking the first and last kernel usages of each buffer. This information guides physical memory allocation using strategies like TLSF allocators to minimize peak memory usage through buffer reuse and suballocation.

The memory planner also supports features such as local and global address spaces and applies optimizations like the `memory_plan_rewrite` pass.

- For comprehensive explanations and code references, see [Memory Planning and Buffer Management](#4.2).

Sources: [tinygrad/schedule/memory.py:6-35]()

---

### 3. Rangeify and Indexing

Before scheduling, the graph is transformed with `run_rangeify` to decompose high-level tensor operations (e.g., `Ops.RESHAPE`, `Ops.PAD`, `Ops.PERMUTE`) into a loop-based kernel graph. This pass introduces explicit `Ops.RANGE` UOps that represent loop iteration spaces and indexing logic via `Ops.INDEX`.

The `IndexingContext` tracks range indices and their association with UOps, enabling consistent index calculation and buffer accesses within kernels.

This transformation is critical for efficient kernel code generation and enabling downstream optimizations.

- For an in-depth walkthrough, see [Rangeify and Indexing Pipeline](#4.3).

Sources: [tinygrad/schedule/rangeify.py:18-154](), [tinygrad/schedule/indexing.py:10-100]()

---

## Execution Units and Buffers

The final output of the scheduler is an `Ops.LINEAR` UOp containing an ordered collection of kernel calls and possibly data transfer instructions. These units are passed to the backend for compilation and execution.

| Code Entity | Description |
| :--- | :--- |
| `Ops.LINEAR` | A linear sequence UOp node containing connected kernel calls or operations to execute in order. |
| `Ops.CALL` | Represents a single kernel invocation, including its computation and side effects. |
| `Buffer` | An object representing a physical memory allocation backing UOps marked as `Ops.BUFFER`. |
| `ParamArg` | Argument metadata holding buffer slot, dtype, and associated buffer. |
| `IndexingContext` | Holds state for range and buffer indexing during the rangeify pass. |

### Multi-Device and Sharding

For multi-device execution, tinygrad uses specialized UOps such as `Ops.MSELECT` and `Ops.MSTACK` to manage sharding of data and parallel execution across devices. The `multi_pm` pattern matcher rewrites and coordinates these multi-device operations, enabling distributed buffer management and kernel dispatch.

This supports scaling across GPUs and accelerators with synchronized scheduling and memory planning.

Sources: [tinygrad/schedule/multi.py:3-104]()

---

## Schedule Caching and JIT Integration

To improve performance, tinygrad caches the generated linear schedule on JIT compilation. Repeated executions of the same compiled function reuse this cached schedule, updating variable bindings and buffer pointers as needed.

This avoids repeated dependency analysis and graph rewriting overhead, facilitating efficient runtime execution with accelerated backends.

Sources: [tinygrad/schedule/__init__.py:121-130](), [tinygrad/function.py:45-98]()

---

# Summary Diagram: From Natural Language to Code Entities

This diagram bridges the conceptual user-level tensor operations to the code entities involved in scheduling and memory planning.

```mermaid
graph TD
  subgraph "Tensor / User Ops (Natural Language Space)"
    T["Tensor operations\n(e.g. matmul, pad, reduce)"]
  end
  subgraph "UOp Graph & Scheduling Subsystem (Code Entity Space)"
    R["run_rangeify / IndexingContext\n(tinygrad/schedule/indexing.py)"]
    S["create_schedule / Kahn's Algorithm\n(tinygrad/schedule/__init__.py)"]
    M["memory_plan_rewrite\n(tinygrad/schedule/memory.py)"]
  end
  subgraph "Kernel Invocation and Execution"
    L["Ops.LINEAR (Linear Schedule)"]
    C["Ops.CALL (Kernel Calls)"]
    B["Buffer objects\n(tinygrad/uop/ops.py)"]
  end

  T --> R
  R --> S
  S --> M
  M --> L
  L --> C
  C --> B
```

Sources: [tinygrad/schedule/indexing.py:11-21](), [tinygrad/schedule/__init__.py:31-79](), [tinygrad/schedule/memory.py:6-35]()

---

# Summary Diagram: Scheduling and Memory Planning Code Entities

This diagram outlines the core code entities comprising the scheduling and memory planning subsystem and their relationships.

```mermaid
classDiagram
  class UOp {
    <<UOp>>
    +op: Ops
    +dtype: DType
    +src: tuple[UOp]
    +arg: Any
  }

  class IndexingContext {
    +realize_map: dict
    +range_map: dict
    +new_range()
  }

  class ParamArg {
    +slot: int
    +dtype: DType
    +buffer: Buffer
  }

  class Buffer {
    +device: str
    +size: int
  }

  UOp "1" -- "1" ParamArg : arg
  ParamArg "1" -- "0..1" Buffer : references
  UOp "Ops.LINEAR" o-- "n" UOp : contains Ops.CALL
  IndexingContext ..> UOp : manages ranges for
```

Sources: [tinygrad/uop/ops.py:24-52](), [tinygrad/schedule/indexing.py:11-21]()

---

For more detailed explanations and code examples, explore the child pages:

- [Schedule Creation and Kernel Grouping](#4.1)
- [Memory Planning and Buffer Management](#4.2)
- [Rangeify and Indexing Pipeline](#4.3)

---

