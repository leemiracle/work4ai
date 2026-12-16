<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 4 Distributed Training Systems · fetched 2026-11-19 -->

# Distributed Training Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/distributed.md](docs/source/distributed.md)
- [test/distributed/test_c10d_common.py](test/distributed/test_c10d_common.py)
- [test/distributed/test_c10d_nccl.py](test/distributed/test_c10d_nccl.py)
- [test/distributed/test_c10d_torchcomms.py](test/distributed/test_c10d_torchcomms.py)
- [torch/_C/_distributed_c10d.pyi](torch/_C/_distributed_c10d.pyi)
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

</details>



## Purpose and Scope

This document describes PyTorch's distributed training infrastructure, enabling efficient multi-GPU and multi-node training through a layered stack of abstractions. The system ranges from low-level collective communication primitives to high-level distributed tensor abstractions and topology management.

The key components are:

1.  **c10d Collective Communication**: The foundational communication library providing process group management and efficient collective operations across hardware backends like NCCL and Gloo `[torch/distributed/distributed_c10d.py:1-187]()`, `[torch/csrc/distributed/c10d/ProcessGroup.hpp:78-152]()`.
2.  **DTensor (Distributed Tensor)**: A distributed tensor abstraction supporting Single Program Multiple Data (SPMD) programming with automatic sharding propagation and communication insertion `[torch/distributed/distributed_c10d.py:1-187]()`.
3.  **DeviceMesh**: An abstraction for managing multidimensional device topologies and associated process groups, enabling flexible parallelism strategies `[torch/distributed/distributed_c10d.py:1-187]()`.
4.  **Symmetric Memory**: A specialized subsystem enabling high-bandwidth peer-to-peer direct GPU-to-GPU communication with minimal overhead `[torch/csrc/distributed/c10d/init.cpp:59-64]()`.

This page serves as a high-level overview linking to child pages providing detailed explanations of each subsystem.

Sources: `[torch/distributed/distributed_c10d.py:1-187]()`, `[torch/csrc/distributed/c10d/init.cpp:1-75]()`, `[torch/csrc/distributed/c10d/ProcessGroup.hpp:78-152]()`

---

## c10d Collective Communication

The `c10d` library is PyTorch's core distributed communication engine. It abstracts collective communication over different backends via a common API:

*   **ProcessGroup**: Central to `c10d`, this abstraction manages a group of processes participating in collective operations `[torch/csrc/distributed/c10d/ProcessGroup.hpp:78-152]()`. Several backend implementations exist, including `ProcessGroupNCCL` optimized for NVIDIA GPUs `[torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:30-52]()`, and `ProcessGroupGloo` for CPU-based communication `[torch/csrc/distributed/c10d/init.cpp:27-30]()`.
*   **Store**: Used during rendezvous to exchange key-value pairs (metadata) needed for process group setup. Implementations include `PrefixStore`, `TCPStore`, `FileStore`, and `HashStore` `[torch/csrc/distributed/c10d/init.cpp:4-19]()`, `[torch/distributed/distributed_c10d.py:56-63]()`.
*   **Work**: Represents the handle to asynchronous collective operations, allowing synchronization and status checks `[torch/distributed/distributed_c10d.py:65-66]()`.
*   **Functional Collectives**: Modern workflows often use functional collective APIs for better integration with PyTorch's compilation stack `[test/distributed/test_c10d_nccl.py:23-27]()`.

`c10d` provides collective operations like `all_reduce`, `all_gather`, `reduce_scatter`, and `broadcast`, abstracted from backend details `[torch/distributed/distributed_c10d.py:108-120]()`.

For comprehensive details on the `c10d` subsystem, see [c10d Collective Communication](#4.1).

Sources: `[torch/distributed/distributed_c10d.py:1-187]()`, `[torch/csrc/distributed/c10d/init.cpp:1-75]()`, `[torch/csrc/distributed/c10d/ProcessGroup.hpp:78-152]()`, `[torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:30-52]()`

---

## DTensor: Distributed Tensor Abstraction

DTensor offers a "global tensor" view facilitating Single Program Multiple Data (SPMD) style distributed computations by treating distributed tensors as if they reside on a large single device. Under the hood, DTensor manages sharding, replication, and communication transparently.

### Architecture and Placement Types

*   **DTensor**: A wrapper around local tensors with a global distribution specification (`DTensorSpec`). Users interact with DTensor as if it were a single logical tensor across all devices `[torch/distributed/distributed_c10d.py:1-187]()`.
*   **DTensorSpec**: Encapsulates the tensor distribution pattern and the `DeviceMesh` over which it is distributed `[torch/distributed/distributed_c10d.py:1-187]()`.
*   **Placement Types** define how a tensor is distributed:
    *   `Shard(dim)`: Tensor is partitioned along a given dimension `[torch/distributed/distributed_c10d.py:1-187]()`.
    *   `Replicate`: Tensor is fully replicated on all ranks `[torch/distributed/distributed_c10d.py:1-187]()`.
    *   `Partial(reduce_op)`: Each rank holds partial results that need reduction to get the global tensor `[torch/distributed/distributed_c10d.py:1-187]()`.

### Relationship of DTensor Entities

Title: DTensor Architecture and Sharding Propagation

```mermaid
graph TD
    PyFrontend["PythonFrontend"] -->|uses| DTensorClass["DTensor (torch.distributed.tensor.DTensor)"]
    PyFrontend -->|uses| DeviceMeshClass["DeviceMesh (torch.distributed.device_mesh.DeviceMesh)"]

    DTensorClass -->|holds| DTensorSpecClass["DTensorSpec (torch.distributed.tensor._dtensor_spec.DTensorSpec)"]

    DTensorSpecClass -->|refers to| DeviceMeshClass
    DTensorSpecClass -->|utilizes| ShardPlacement["Shard (torch.distributed.tensor.Shard)"]
    DTensorSpecClass -->|utilizes| ReplicatePlacement["Replicate (torch.distributed.tensor.Replicate)"]
    DTensorSpecClass -->|utilizes| PartialPlacement["Partial (torch.distributed.tensor.Partial)"]

    ShardingPropagatorClass["ShardingPropagator (torch.distributed.tensor._sharding_prop.ShardingPropagator)"]
    OpStrategyClass["OpStrategy (torch.distributed.tensor._op_schema.OpStrategy)"]

    ShardingPropagatorClass -->|uses| OpStrategyClass
    OpStrategyClass -->|produces| DTensorSpecClass
```

This diagram shows how the DTensor abstraction in Python uses the `DeviceMesh` to define distribution and how placement types specify local shard distributions. The `ShardingPropagator` and `OpStrategy` allow automatic determination of output placements during distributed computation.

For deeper insight on automatic sharding propagation and operation strategies, see [DTensor: Distributed Tensor Abstraction](#4.2).

Sources: `[torch/distributed/distributed_c10d.py:1-187]()`, `[torch/csrc/distributed/c10d/init.cpp:1-75]()`

---

## DeviceMesh Topology Management

`DeviceMesh` abstracts the arrangement of devices into one or more logical dimensions (e.g., 1D, 2D, 3D meshes), enabling complex distributed strategies such as combining data parallelism and tensor parallelism.

*   It manages the creation and lifecycle of process groups along each mesh dimension, coordinating communication primitives like all-reduce or broadcast per dimension `[torch/distributed/distributed_c10d.py:1-187]()`.
*   `DeviceMesh` interfaces cleanly with DTensor to describe tensor shard placements in the context of the mesh topology `[torch/distributed/distributed_c10d.py:1-187]()`.

This abstraction is crucial for enabling modular parallelism strategies layered on top of `c10d` collectives.

For detailed discussion, see [DeviceMesh and Device Topology](#4.2.5).

Sources: `[torch/distributed/distributed_c10d.py:1-187]()`, `[torch/csrc/distributed/c10d/init.cpp:1-75]()`

---

## Symmetric Memory for High-Performance Communication

High-bandwidth collective operations often require peer-to-peer direct GPU memory access to avoid costly data copies.

*   **SymmetricMemory** is a subsystem implemented in C++ and exposed via Python that enables direct memory access between GPUs, reducing communication latency and CPU involvement `[torch/csrc/distributed/c10d/init.cpp:59-64]()`.
*   It uses a rendezvous protocol to create symmetric, shared GPU memory regions accessible across ranks `[torch/csrc/distributed/c10d/init.cpp:60-60]()`.
*   Backend implementations include `NCCLSymmetricMemory` and `NVSHMEM` `[torch/csrc/distributed/c10d/init.cpp:42-44]`, `[torch/csrc/distributed/c10d/init.cpp:62-64]()`.

This subsystem underpins high-performance communication paths in `ProcessGroupNCCL` and related implementations `[torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:34-34]()`.

For a detailed explanation, see [Symmetric Memory for High-Performance Communication](#4.3).

Sources: `[torch/csrc/distributed/c10d/init.cpp:42-64]`, `[torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:34-34]()`

---

## Integration and Higher-Level Distributed APIs

PyTorch’s distributed training stack integrates these core components into user-friendly APIs and runtime systems:

*   **Fully Sharded Data Parallel (FSDP)**: Manages parameter sharding, gradient synchronization, and overlap of communication/computation using `c10d` collectives and DTensor abstractions. See [FSDP: Fully Sharded Data Parallel](#4.4) for details.
*   **Pipeline Parallelism**: Defines model partitioning into pipeline stages, microbatch management, and interoperability with DTensor and FSDP. See [Pipeline Parallelism](#4.5).
*   **Distributed Checkpointing**: Supports efficient distributed state dict save/load with resharding and integration with DTensor and FSDP to facilitate large-scale model checkpointing. See [Distributed Checkpointing](#4.6).

### System Integration Map

Title: Distributed Stack System Integration

```mermaid
graph LR
    subgraph ParallelismAPIs["ParallelismAPIs"]
        FSDPAPI["FSDP (torch.distributed.fsdp)"]
        PipelineAPI["Pipelining (torch.distributed.pipelining)"]
    end

    subgraph DataAbstractions["DataAbstractions"]
        DTensorClass2["DTensor (torch.distributed.tensor.DTensor)"]
        DeviceMeshClass2["DeviceMesh (torch.distributed.device_mesh.DeviceMesh)"]
    end

    subgraph CommunicationLayer["CommunicationLayer"]
        C10DModule["c10d (ProcessGroupNCCL, ProcessGroupGloo)"]
        SymmMemModule["SymmetricMemory (torch.csrc.distributed.c10d.symm_mem)"]
    end

    FSDPAPI --> DTensorClass2
    PipelineAPI --> C10DModule
    DTensorClass2 --> DeviceMeshClass2
    DTensorClass2 --> C10DModule
    C10DModule --> SymmMemModule
```

This modular layering enables flexible experimentation and optimizations in distributed training workflows.

Sources: `[torch/distributed/distributed_c10d.py:1-187]()`, `[torch/csrc/distributed/c10d/init.cpp:1-75]()`

---

For in-depth technical details on each of these subsystems, please visit their respective child pages:

*   [c10d Collective Communication](#4.1)
*   [DTensor: Distributed Tensor Abstraction](#4.2)
*   [Symmetric Memory for High-Performance Communication](#4.3)
*   [FSDP: Fully Sharded Data Parallel](#4.4)
*   [Pipeline Parallelism](#4.5)
*   [Distributed Checkpointing](#4.6)

---

