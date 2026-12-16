<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Reducer and DistributedDataParallel · fetched 2026-11-19 -->

# Reducer and DistributedDataParallel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/distributed.md](docs/source/distributed.md)
- [test/distributed/test_c10d_common.py](test/distributed/test_c10d_common.py)
- [test/distributed/test_c10d_nccl.py](test/distributed/test_c10d_nccl.py)
- [test/distributed/test_c10d_torchcomms.py](test/distributed/test_c10d_torchcomms.py)
- [test/distributed/test_dynamo_distributed.py](test/distributed/test_dynamo_distributed.py)
- [test/dynamo/test_backends.py](test/dynamo/test_backends.py)
- [test/inductor/test_choices_composition.py](test/inductor/test_choices_composition.py)
- [torch/_C/_distributed_c10d.pyi](torch/_C/_distributed_c10d.pyi)
- [torch/_custom_op/impl.py](torch/_custom_op/impl.py)
- [torch/_dynamo/backends/common.py](torch/_dynamo/backends/common.py)
- [torch/_dynamo/backends/cudagraphs.py](torch/_dynamo/backends/cudagraphs.py)
- [torch/_dynamo/backends/debugging.py](torch/_dynamo/backends/debugging.py)
- [torch/_dynamo/backends/distributed.py](torch/_dynamo/backends/distributed.py)
- [torch/_dynamo/backends/registry.py](torch/_dynamo/backends/registry.py)
- [torch/_dynamo/backends/tvm.py](torch/_dynamo/backends/tvm.py)
- [torch/_export/serde/schema_check.py](torch/_export/serde/schema_check.py)
- [torch/_functorch/compilers.py](torch/_functorch/compilers.py)
- [torch/_inductor/codegen/pallas.py](torch/_inductor/codegen/pallas.py)
- [torch/_inductor/codegen/subgraph.py](torch/_inductor/codegen/subgraph.py)
- [torch/_inductor/heuristics/template/tlx.py](torch/_inductor/heuristics/template/tlx.py)
- [torch/_inductor/subgraph_lowering.py](torch/_inductor/subgraph_lowering.py)
- [torch/_inductor/virtualized.py](torch/_inductor/virtualized.py)
- [torch/ao/ns/fx/n_shadows_utils.py](torch/ao/ns/fx/n_shadows_utils.py)
- [torch/ao/pruning/_experimental/pruner/parametrization.py](torch/ao/pruning/_experimental/pruner/parametrization.py)
- [torch/ao/pruning/sparsifier/utils.py](torch/ao/pruning/sparsifier/utils.py)
- [torch/csrc/distributed/c10d/Backend.hpp](torch/csrc/distributed/c10d/Backend.hpp)
- [torch/csrc/distributed/c10d/Ops.cpp](torch/csrc/distributed/c10d/Ops.cpp)
- [torch/csrc/distributed/c10d/ProcessGroup.cpp](torch/csrc/distributed/c10d/ProcessGroup.cpp)
- [torch/csrc/distributed/c10d/ProcessGroup.hpp](torch/csrc/distributed/c10d/ProcessGroup.hpp)
- [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp](torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp)
- [torch/csrc/distributed/c10d/ProcessGroupNCCL.hpp](torch/csrc/distributed/c10d/ProcessGroupNCCL.hpp)
- [torch/csrc/distributed/c10d/Work.cpp](torch/csrc/distributed/c10d/Work.cpp)
- [torch/csrc/distributed/c10d/Work.hpp](torch/csrc/distributed/c10d/Work.hpp)
- [torch/csrc/distributed/c10d/init.cpp](torch/csrc/distributed/c10d/init.cpp)
- [torch/distributed/distributed_c10d.py](torch/distributed/distributed_c10d.py)
- [torch/distributed/fsdp/_optim_utils.py](torch/distributed/fsdp/_optim_utils.py)
- [torch/distributed/pipelining/_IR.py](torch/distributed/pipelining/_IR.py)
- [torch/fx/_lazy_graph_module.py](torch/fx/_lazy_graph_module.py)
- [torch/nn/parallel/distributed.py](torch/nn/parallel/distributed.py)
- [torch/testing/_internal/distributed/distributed_test.py](torch/testing/_internal/distributed/distributed_test.py)

</details>



## Purpose and Scope

This document details the **Reducer** class and its role within **DistributedDataParallel (DDP)** training, central to PyTorch’s gradient synchronization mechanism. The Reducer orchestrates gradient bucketing, hooks into the autograd engine, and manages asynchronous communication via the `c10d` backend ProcessGroups. It supports communication hooks and integrates tightly with compiler modes like `torch.compile` for highly optimized distributed training.

---

## Overview

DDP replicates the model across multiple processes and synchronizes gradients across them to ensure consistent parameter updates. The **Reducer** is the core C++ component implementing a state machine that controls gradient ordering, bucketing, and collective communication.

Key capabilities include:

- **Gradient Bucketing**: Combines multiple gradients into contiguous communication buffers (buckets) to optimize bandwidth utilization [torch/_C/_distributed_c10d.pyi:42-59]().
- **Autograd Hook Registration**: Installs hooks on parameter gradient accumulation nodes (`AccumulateGrad`) to trigger communication once gradients are ready [torch/_C/_distributed_c10d.pyi:77-78]().
- **Asynchronous Communications**: Uses `ProcessGroup` handles to launch non-blocking collectives that synchronize gradients [torch/distributed/distributed_c10d.py:65-66]().
- **Communication Hooks (Comm Hooks)**: Allows custom user-registered hooks to modify or compress gradients before communication [torch/_C/_distributed_c10d.pyi:75-75]().
- **Integration with Compiler Modes**: Supports static graph optimizations and compiler backend collectives, enabling advanced graph transformations in `torch.compile` [torch/_C/_distributed_c10d.pyi:74-74]().

### System Architecture

Title: DDP and Reducer Component Architecture

```mermaid
graph TB
    subgraph PythonLayer["Python Layer (torch.nn.parallel)"]
        DDP["DistributedDataParallel"]
        CommHooks["Python Comm Hooks (e.g. powerSGD, FP16 Compress)"]
    end
    
    subgraph CppReducer["C++ Reducer (torch/csrc/distributed/c10d)"]
        Reducer["Reducer"]
        GradBucket["GradBucket"]
        Logger["Logger"]
    end
    
    subgraph CommBackend["Communication Backend (c10d)"]
        PG["ProcessGroup"]
        Work["Work"]
    end
    
    DDP -->|Constructs and Controls| Reducer
    Reducer -->|Groups gradients into| GradBucket
    Reducer -->|Sends debug info to| Logger
    GradBucket -->|Optionally processed by| CommHooks
    CommHooks -->|Triggers collective ops via| PG
    PG -->|Returns async handle| Work
    Reducer -->|Waits on or queries| Work
```

Sources: [torch/_C/_distributed_c10d.pyi:42-81](), [torch/csrc/distributed/c10d/init.cpp:68-70](), [torch/distributed/distributed_c10d.py:57-66]()

---

## Core Components

### The Reducer Class

The `Reducer` class is instantiated with the model’s parameters and various options controlling bucket sizing, unused parameter handling, and graph staticity.

| Feature                          | Description                                                                                 | Code Reference                        |
|---------------------------------|---------------------------------------------------------------------------------------------|-------------------------------------|
| **Bucket sizing**                | Parameters are grouped based on `bucket_bytes_cap` and client-defined `bucket_indices`.      | [torch/_C/_distributed_c10d.pyi:42-59]() |
| **Static Graph mode**            | Enables static graph optimizations assuming the backward graph topology never changes.      | [torch/_C/_distributed_c10d.pyi:74-74]() |
| **Find unused parameters**       | Allows synchronization to tolerate parameters that do not receive gradients in backward.    | [torch/_C/_distributed_c10d.pyi:51-51]() |
| **Python Reducer support**       | Supports delegating reduction to custom Python code for advanced algorithms.                 | [torch/_C/_distributed_c10d.pyi:56-56]() |
| **Backward state management**    | Tracks ready gradients, bucket completion status, local used maps, and manages autograd hooks. | [torch/_C/_distributed_c10d.pyi:60-78]() |

Sources: [torch/_C/_distributed_c10d.pyi:42-81](), [torch/csrc/distributed/c10d/init.cpp:69-69]()

---

### GradBucket

A `GradBucket` object represents a contiguous memory buffer holding several parameter gradients for collective communication.

- **`buffer()`**: Returns the flattened tensor containing all gradients in the bucket [torch/_C/_distributed_c10d.pyi:36-36]().
- **`gradients()`**: Returns individual gradient tensors backing the bucket [torch/_C/_distributed_c10d.pyi:37-37]().
- **`parameters()`**: Lists the parameters assigned to this bucket [torch/_C/_distributed_c10d.pyi:40-40]().
- **`is_last()`**: Indicates if this bucket is the last to complete in the backward pass [torch/_C/_distributed_c10d.pyi:38-38]().

Sources: [torch/_C/_distributed_c10d.pyi:34-40]()

---

## Gradient Synchronization Data Flow

Title: Gradient Synchronization Sequence Flow

```mermaid
sequenceDiagram
    participant AG as AutogradEngine
    participant R as Reducer
    participant CH as CommHook
    participant PG as ProcessGroup
    participant S as CUDAStream

    AG->>R: grad_ready(param_i)
    Note over R: Mark param_i as ready
    Note over R: Update GradBucket status
    R->>R: Check if all gradients in bucket are ready
    
    alt Bucket fully populated
        alt Custom Comm Hook installed
            R->>CH: _run_comm_hook(GradBucket)
            CH->>PG: all_reduce(bucket.buffer())
        else Default: Launch collective directly
            R->>PG: all_reduce(bucket.buffer())
        end
        PG->>S: Launch asynchronous collective kernel
        PG-->>R: Return Work handle for completion tracking
    else Bucket not yet ready
        Note over R: Wait for more gradients
    end

    R->>R: Finalize backward pass
```

Sources: [torch/_C/_distributed_c10d.pyi:60-75](), [torch/distributed/distributed_c10d.py:65-66]()

---

## NCCL Backend and Collective Integration

The most high-performance backend for DDP communication on GPUs is **NCCL**. The Reducer interacts with `ProcessGroupNCCL` to perform efficient all-reduce collectives.

### NCCL ReduceOp Mappings

PyTorch `ReduceOp` types are mapped to NCCL native primitives for GPU collective operations [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:46-52]().

| PyTorch `ReduceOp` | NCCL Primitive | Notes             |
|--------------------|----------------|-------------------|
| `ReduceOp::SUM`    | `ncclSum`      | Default sum reduction |
| `ReduceOp::AVG`    | `ncclAvg`      | Average reduction     |
| `ReduceOp::MIN`    | `ncclMin`      | Minimum value         |
| `ReduceOp::MAX`    | `ncclMax`      | Maximum value         |
| `ReduceOp::PRODUCT`| `ncclProd`     | Product reduction     |

Specialized handling for `PREMUL_SUM` (pre-multiplied sum) is implemented via `unpackPreMulSum` to handle scalar or tensor factors before reduction [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:66-88]().

Sources: [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:46-129](), [torch/csrc/distributed/c10d/init.cpp:36-45]()

---

## Logger and Diagnostics

The Reducer integrates a **Logger** subsystem to collect and report runtime statistics and errors, aiding debugging and performance monitoring.

### Logger Responsibilities

| Metric/Function                  | Description                                                  | Code Ref                        |
|---------------------------------|--------------------------------------------------------------|--------------------------------|
| Construction Parameters          | Logs device IDs, module names, static graph usage, sync_bn flags | [torch/_C/_distributed_c10d.pyi:89-97]()  |
| Runtime Statistics              | Tracks communication launch time, iteration duration, overlap  | [torch/_C/_distributed_c10d.pyi:98-98]()  |
| Error Reporting                | Captures errors such as collective timeouts or hardware failures | [torch/_C/_distributed_c10d.pyi:99-99]()  |

Sources: [torch/_C/_distributed_c10d.pyi:87-104](), [torch/csrc/distributed/c10d/init.cpp:68-68]()

---

## Summary

The Reducer is the synchronized gradient communication engine inside `DistributedDataParallel`, organizing parameters into buckets, hooking autograd for readiness detection, and launching asynchronous collectives via `ProcessGroup` backends (commonly NCCL). Optional communication hooks and compiler-integrated optimizations enable extensibility and high efficiency.

Sources:  
- [torch/_C/_distributed_c10d.pyi:34-82]()  
- [torch/csrc/distributed/c10d/init.cpp:60-75]()  
- [torch/distributed/distributed_c10d.py:48-66]()  
- [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:45-130]()

---

