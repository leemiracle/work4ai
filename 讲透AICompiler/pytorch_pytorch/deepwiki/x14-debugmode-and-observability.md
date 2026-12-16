<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page DebugMode and Observability · fetched 2026-11-17 -->

# DebugMode and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/cpp/c10d/ProcessGroupGlooTest.cpp](test/cpp/c10d/ProcessGroupGlooTest.cpp)
- [test/distributed/checkpoint/_experimental/test_checkpointer.py](test/distributed/checkpoint/_experimental/test_checkpointer.py)
- [test/distributed/checkpoint/test_async_process_executor.py](test/distributed/checkpoint/test_async_process_executor.py)
- [test/distributed/fsdp/test_fsdp_unshard_params.py](test/distributed/fsdp/test_fsdp_unshard_params.py)
- [test/distributed/tensor/debug/test_comm_mode.py](test/distributed/tensor/debug/test_comm_mode.py)
- [test/distributed/tensor/test_dtensor_compile.py](test/distributed/tensor/test_dtensor_compile.py)
- [test/distributed/test_c10d_gloo.py](test/distributed/test_c10d_gloo.py)
- [test/distributed/test_c10d_ops_nccl.py](test/distributed/test_c10d_ops_nccl.py)
- [test/distributed/test_c10d_ucc.py](test/distributed/test_c10d_ucc.py)
- [test/distributed/test_fake_pg.py](test/distributed/test_fake_pg.py)
- [torch/csrc/distributed/c10d/FakeProcessGroup.hpp](torch/csrc/distributed/c10d/FakeProcessGroup.hpp)
- [torch/csrc/distributed/c10d/ProcessGroupGloo.cpp](torch/csrc/distributed/c10d/ProcessGroupGloo.cpp)
- [torch/csrc/distributed/c10d/ProcessGroupUCC.cpp](torch/csrc/distributed/c10d/ProcessGroupUCC.cpp)
- [torch/csrc/distributed/c10d/ProcessGroupUCC.hpp](torch/csrc/distributed/c10d/ProcessGroupUCC.hpp)
- [torch/csrc/distributed/c10d/Utils.hpp](torch/csrc/distributed/c10d/Utils.hpp)
- [torch/distributed/tensor/debug/_comm_mode.py](torch/distributed/tensor/debug/_comm_mode.py)

</details>



## Purpose and Scope

This page documents the DTensor debugging and observability tooling within PyTorch's distributed tensor (DTensor) subsystem. It covers the implementation and usage of `DebugMode` and `CommDebugMode`, visualization of sharding coverage, and integration with TorchDynamo's distributed backends and fake process groups. These tools provide runtime inspection for distributed computations, enabling developers to monitor operation sequences, redistribution correctness, and collective communication calls with structured metadata.

For foundational knowledge about DTensor architecture, see [4.2.1 DTensor Architecture and Placement Types](). For redistribution planning, refer to [4.2.3 Redistribution and Communication Planning]().

---

## Overview

`DebugMode` is a subclass of `TorchDispatchMode` that intercepts PyTorch operator dispatches at runtime. It logs detailed traces of each operation, including arguments, output placements, and implicit communication calls. Its primary role is to expose DTensor sharding propagation and communication hidden by default.

`CommDebugMode` tracks collective communication calls—such as `all_gather`, `reduce_scatter`, and other `c10d` primitives—triggered by DTensor redistribution or manual functional collective calls [test/distributed/tensor/debug/test_comm_mode.py:9-117]().

### System Interaction Diagram

The following diagram bridges the high-level observability concepts (Natural Language Space) with the specific classes and modules (Code Entity Space) responsible for implementing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Operation Tracing"]
        B["Communication Analysis"]
        C["Distributed Simulation"]
        D["Compilation Integration"]
    end

    subgraph "Code Entity Space"
        DebugMode["DebugMode"]
        CommDebugMode["CommDebugMode"]
        FakeProcessGroup["FakeProcessGroup"]
        ProcessGroupGloo["ProcessGroupGloo"]
    end

    A --- DebugMode
    B --- CommDebugMode
    C --- FakeProcessGroup
    D --- ProcessGroupGloo
```
Sources: [torch/csrc/distributed/c10d/FakeProcessGroup.hpp:56-78](), [torch/csrc/distributed/c10d/ProcessGroupGloo.cpp:38-41](), [test/distributed/tensor/debug/test_comm_mode.py:9-13]()

---

## Core Architecture

### DebugMode: TorchDispatchMode for Operation Tracing

`DebugMode` intercepts PyTorch `__torch_dispatch__` calls. It wraps each operator invocation in a structured call object, propagates global logging hooks, and stores a hierarchical call structure.

**Dispatch flow and code entity mapping:**

```mermaid
graph TB
    subgraph "Execution Space"
        UserOp["UserDTensorOperation"]
    end
    
    subgraph "Dispatch & Call Classes"
        Dispatch["__torch_dispatch__"]
        OpCall["_OpCall"]
        RedistCall["_RedistributeCall"]
        TritonCall["_TritonKernelCall"]
    end
    
    UserOp --> Dispatch
    Dispatch --> OpCall
    Dispatch --> RedistCall
    Dispatch --> TritonCall
```
Sources: [test/distributed/tensor/debug/test_comm_mode.py:97-117]()

**Key components:**
1. **`_OpCall`**: Represents standard PyTorch ops, tracking shapes and dtypes.
2. **`_RedistributeCall`**: Logs DTensor redistributions, showing source and destination placements.
3. **`_TritonKernelCall`**: Records kernels launched by Inductor, tracking pre/post hash values to find numerical drift.

Sources: [test/distributed/tensor/debug/test_comm_mode.py:97-117]()

---

### CommDebugMode: Communication Event Analysis

`CommDebugMode` is a specialized mode for analyzing collective communication operations. It intercepts calls to `torch.ops.c10d_functional` and `torch.ops.c10d` [test/distributed/tensor/debug/test_comm_mode.py:16-17]().

It provides two primary methods for analysis:
- `get_comm_counts()`: Returns a dictionary mapping collective operators to their invocation frequency [test/distributed/tensor/debug/test_comm_mode.py:39-41]().
- `get_total_counts()`: Returns the sum of all communication operations tracked during the mode's lifetime [test/distributed/tensor/debug/test_comm_mode.py:40]().

When a `DTensor` operation requires a redistribution from `Shard(0)` to `Replicate`, `CommDebugMode` captures the underlying `all_gather_into_tensor` call [test/distributed/tensor/debug/test_comm_mode.py:97-117]().

Sources: [test/distributed/tensor/debug/test_comm_mode.py:1-186]()

---

## Integration with Distributed Simulation

### FakeProcessGroup and Simulation
To enable debugging without physical hardware, PyTorch uses `FakeProcessGroup`. This allows developers to simulate distributed environments on a single machine (CPU or GPU) [torch/csrc/distributed/c10d/FakeProcessGroup.hpp:56-78]().

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `FakeProcessGroup` | Implements `c10d::Backend` but performs no real I/O. | [torch/csrc/distributed/c10d/FakeProcessGroup.hpp:56-78]() |
| `FakeWork` | Returns immediately for `wait()` calls. | [torch/csrc/distributed/c10d/FakeProcessGroup.hpp:13-33]() |
| `FakeStore` | A simple in-memory key-value store for rendezvous. | [test/distributed/fake_pg.py:31-32]() |

`FakeProcessGroup` supports collectives like `allreduce`, `broadcast`, and `allgather` by mirroring the metadata changes without moving data [torch/csrc/distributed/c10d/FakeProcessGroup.hpp:132-181](). This is essential for `DebugMode` to trace sharding propagation logic without requiring a multi-node cluster.

Sources: [torch/csrc/distributed/c10d/FakeProcessGroup.hpp:1-183](), [test/distributed/test_fake_pg.py:31-178]()

---

## Integration with Compilation (Dynamo/Inductor)

### AOT Autograd and DTensor Tracing
When using `torch.compile` with distributed tensors, `DebugMode` and observability tools interact with the `aot_autograd` backend [test/distributed/tensor/test_dtensor_compile.py:21-22]().

1. **Graph Capture**: Dynamo captures the distributed logic. If `DebugMode` is active, it can trace the `make_fx` process used during AOT Autograd [test/distributed/tensor/test_dtensor_compile.py:51-51]().
2. **Partitioning**: The `min_cut_rematerialization_partition` is often used to split the joint graph into forward and backward components while considering communication costs [test/distributed/tensor/test_dtensor_compile.py:181-189]().
3. **Inductor Lowering**: `run_and_get_triton_code` allows inspection of the final Triton kernels to verify if communication has been fused or moved [test/distributed/tensor/test_dtensor_compile.py:24-24]().

### Numerical Validation via Hashing
`DebugMode` supports tensor hashing to detect divergences between eager execution and compiled kernels:
- `hash_tensor_fn`: Creates a bitwise signature of data.
- `norm_hash_fn`: Computes an L1-norm based hash for fast, approximate numerical checking.

Sources: [test/distributed/tensor/test_dtensor_compile.py:21-51](), [test/distributed/tensor/test_dtensor_compile.py:175-190]()

---

## Advanced Observability Features

### Multi-Step Redistribution Traces
For complex redistributions (e.g., across a 2D `DeviceMesh`), `DebugMode` visualizes the sequence of transformations. A trace might look like `S(0) -> P -> R`, indicating a Sharded tensor was partially reduced and then Replicated.

### Side-Effect Tracing
Observability tools also integrate with side-effect tracking to record operations (like state mutations and logging) that occur during distributed execution [test/distributed/checkpoint/test_async_process_executor.py:113-172](). Functionalization wraps these operations to maintain strict execution order in compiled graphs.

Sources: [test/distributed/checkpoint/test_async_process_executor.py:113-172]()

---

