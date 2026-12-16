<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page FSDP Parameter Management and Collectives · fetched 2026-11-17 -->

# FSDP Parameter Management and Collectives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/pytorch/multigpu-test.sh](.ci/pytorch/multigpu-test.sh)
- [test/distributed/_composable/fsdp/test_fully_shard_autograd.py](test/distributed/_composable/fsdp/test_fully_shard_autograd.py)
- [test/distributed/_composable/fsdp/test_fully_shard_comm.py](test/distributed/_composable/fsdp/test_fully_shard_comm.py)
- [test/distributed/_composable/fsdp/test_fully_shard_compile.py](test/distributed/_composable/fsdp/test_fully_shard_compile.py)
- [test/distributed/_composable/fsdp/test_fully_shard_dtensor.py](test/distributed/_composable/fsdp/test_fully_shard_dtensor.py)
- [test/distributed/_composable/fsdp/test_fully_shard_extensions.py](test/distributed/_composable/fsdp/test_fully_shard_extensions.py)
- [test/distributed/_composable/fsdp/test_fully_shard_init.py](test/distributed/_composable/fsdp/test_fully_shard_init.py)
- [test/distributed/_composable/fsdp/test_fully_shard_memory.py](test/distributed/_composable/fsdp/test_fully_shard_memory.py)
- [test/distributed/_composable/fsdp/test_fully_shard_mixed_precision.py](test/distributed/_composable/fsdp/test_fully_shard_mixed_precision.py)
- [test/distributed/_composable/fsdp/test_fully_shard_overlap.py](test/distributed/_composable/fsdp/test_fully_shard_overlap.py)
- [test/distributed/_composable/fsdp/test_fully_shard_state_dict.py](test/distributed/_composable/fsdp/test_fully_shard_state_dict.py)
- [test/distributed/_composable/fsdp/test_fully_shard_training.py](test/distributed/_composable/fsdp/test_fully_shard_training.py)
- [test/distributed/_composable/test_replicate_mixed_precision.py](test/distributed/_composable/test_replicate_mixed_precision.py)
- [test/distributed/test_c10d_cuda_graphs.py](test/distributed/test_c10d_cuda_graphs.py)
- [test/distributed/test_c10d_p2p.py](test/distributed/test_c10d_p2p.py)
- [test/distributed/test_composability.py](test/distributed/test_composability.py)
- [torch/distributed/fsdp/_fully_shard/_fsdp_api.py](torch/distributed/fsdp/_fully_shard/_fsdp_api.py)
- [torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py](torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py)
- [torch/distributed/fsdp/_fully_shard/_fsdp_common.py](torch/distributed/fsdp/_fully_shard/_fsdp_common.py)
- [torch/distributed/fsdp/_fully_shard/_fsdp_param.py](torch/distributed/fsdp/_fully_shard/_fsdp_param.py)
- [torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py](torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py)
- [torch/distributed/fsdp/_fully_shard/_fsdp_state.py](torch/distributed/fsdp/_fully_shard/_fsdp_state.py)
- [torch/distributed/fsdp/_fully_shard/_fully_shard.py](torch/distributed/fsdp/_fully_shard/_fully_shard.py)

</details>



This page provides an in-depth technical explanation of parameter management and collective communication patterns in Fully Sharded Data Parallel (FSDP) within PyTorch (`fully_shard` API). It covers the fundamental abstractions `FSDPParam` and `FSDPParamGroup`, the sharding/unsharding lifecycle for parameters, the implementation of all-gather and reduce-scatter collectives, mixed precision policies, and interactions with activation checkpointing.

---

## Overview of Parameter Lifecycle and States

FSDP manages parameter sharding and unsharding dynamically to optimize memory usage and computation distribution across data parallel ranks. The key states, encoded in the `ShardedState` enum, are:

| State | Description | Code Reference |
| :--- | :--- | :--- |
| **SHARDED** | The sharded parameter is sharded (typically over dimension 0) and registered to the module. It is the sole contributor to parameter memory. | [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:136-149`]() |
| **UNSHARDED** | The unsharded parameter is restored for forward/backward computation and registered to the module. Both the sharded and unsharded versions contribute to parameter memory. | [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:136-151`]() |
| **SHARDED_POST_FORWARD** | After forward computation, the unsharded parameter is resharded to a smaller world size or freed. Since this data should not be used for computation, it is not registered to the module. | [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:136-150`]() |

### Important Details on Tensor Aliasing and Autograd

- **Storage Resizing**: FSDP dynamically resizes the storage underlying parameters to free and reallocate unsharded parameters while preserving autograd correctness. Since autograd can pack a reference to it or a view to save for backward, storage resizing preserves aliasing and avoids breaking autograd graphs [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:93-101`]().
- **Parameter Types**: FSDP distinguishes between the original parameter passed to `FSDPParam`, the sharded parameter sharded as a `DTensor` over the main mesh, all-gather inputs/outputs, and the unsharded parameter used as an autograd leaf for computation [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:67-79`]().
- **In-place Construction**: The unsharded parameter object is constructed once and written to in-place thereafter to maintain functional consistency [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:97-100`]().

Sources: [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:67-152`]()

---

## Core Classes and Components

### FSDPParam
`FSDPParam` represents an individual parameter managed by FSDP, encapsulating sharding metadata, original and parameter dtypes, and state (`ShardedState`). It manages the transition between states and coordinates storage allocation via `alloc_storage` [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:48-50`]().

### FSDPParamGroup
An `FSDPParamGroup` aggregates multiple `FSDPParam` instances that communicate collectively for efficiency. It maintains the communication context and coordinates the lifecycle hooks [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:153-166`]().

Key responsibilities include:
- Managing `mesh_info` and `post_forward_mesh_info` for device topology [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:163-164`]()
- Holding `MixedPrecisionPolicy` and `OffloadPolicy` [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:22-22`](), [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:148-149`]().
- Tracking the `TrainingState` (`FORWARD`, `PRE_BACKWARD`, etc.) [`torch/distributed/fsdp/_fully_shard/_fsdp_common.py:46-49`]()

Sources: [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:153-166`](), [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:48-50`]()

---

## Collective Communication Interfaces and Implementations

FSDP abstracts collective operations with multiple backends and allocation strategies to optimize performance across different hardware platforms (such as CUDA, XPU, and CPU).

### Allocation Mixins for Collectives
To optimize tensor allocations required for collectives (buffers, outputs), FSDP uses allocation mixin classes:

| Mixin Class | Allocation Strategy | Code Reference |
| :--- | :--- | :--- |
| `DefaultAllocMixin` | Calls `torch.empty` for standard tensor allocation. | [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:51-59`]() |
| `ProcessGroupAllocMixin` | Uses backend-specific `allocate_tensor` if supported by the `ProcessGroup` backend. | [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:62-79`]() |
| `SymmMemAllocMixin` | Leverages `torch.distributed._symmetric_memory` pools for high-bandwidth direct GPU-to-GPU access. | [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:81-109`]() |

### Collective Implementations
FSDP provides specialized classes for `AllGather` and `ReduceScatter`:

- **AllGather Variants**: `DefaultAllGather`, `ProcessGroupAllocAllGather`, and `SymmMemAllGather` [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:111-172`]()
- **ReduceScatter Variants**: `DefaultReduceScatter`, `ProcessGroupAllocReduceScatter`, and `SymmMemReduceScatter` [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:175-211`]()

Sources: [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:51-211`]()

---

## Communication Context and Overlap

To maximize hardware utilization, FSDP leverages multiple CUDA streams for overlapping communication with computation via `FSDPCommContext` [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:75-118`]()

### FSDPCommContext Streams
The `FSDPCommContext` hosts multiple specialized streams:
- `all_gather_copy_in_stream`: Used for overlapping the next parameter copy-in with the current all-gather [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:87-89`]()
- `all_gather_stream`: Allows overlapping the next all-gather with current forward computation [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:91-92`]()
- `reduce_scatter_stream`: Provides a separate execution thread for post-backward logic like gradient scaling and reduce-scatters [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:93-95`]()
- `all_reduce_stream`: Runs Hybrid Sharded Data Parallel (HSDP) all-reduces concurrently with other collectives [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:105-105`]()

### Code Entity Map: Logical to Code Components
This diagram associates the logical FSDP parameter and communication entities with their specific implementation classes and files, bridging natural language concepts to concrete codebase symbols.

Title: FSDP Code Entity Map
```mermaid
graph TD
  subgraph FSDPPackage["torch/distributed/fsdp/_fully_shard/"]
    P["FSDPParam (_fsdp_param.py)"]
    G["FSDPParamGroup (_fsdp_param_group.py)"]
    CC["FSDPCommContext (_fsdp_param_group.py)"]
    S["FSDPState (_fsdp_state.py)"]
    Coll["Collectives (_fsdp_collectives.py)"]
  end

  S -->|"manages"| G
  G -->|"contains"| P
  G -->|"uses"| CC
  G -->|"invokes"| Coll
  
  P -->|"has"| SS["ShardedState (Enum)"]
  CC -->|"manages"| AS["all_gather_stream"]
  CC -->|"manages"| RS["reduce_scatter_stream"]
  Coll -->|"implements"| DAG["DefaultAllGather"]
  Coll -->|"implements"| DRS["DefaultReduceScatter"]
```

Sources: [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:75-118`](), [`torch/distributed/fsdp/_fully_shard/_fsdp_state.py:59-70`]()

---

## Interaction with Activation Checkpointing and Mixed Precision

### Activation Checkpointing (AC) Integration
Activation checkpointing interactions are handled by coordinating the `TrainingState` [`torch/distributed/fsdp/_fully_shard/_fsdp_common.py:46-49`]() during the recomputation forward pass:
1. **Stream Management**: `get_all_gather_streams` determines if separate streams are needed for implicit prefetching [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:119-130`]()
2. **State Tracking**: The system tracks `TrainingState.FORWARD` vs `TrainingState.PRE_BACKWARD` [`torch/distributed/fsdp/_fully_shard/_fsdp_common.py:46-49`]()
3. **Reference Flushing**: To avoid holding onto memory after forward (critical when activation checkpointing stores intermediate activations), the last FSDP state flushes references to all-gather outputs [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:64-72`]()

### Mixed Precision and Gradient Scaling
FSDP parameters and gradients can be cast to lower precision (e.g. `bfloat16` or `float16`) via `MixedPrecisionPolicy` [`torch/distributed/fsdp/_fully_shard/_fsdp_api.py`]() while keeping optimizer states in `float32`. During backward, gradients are reduced using `reduce_dtype`, with scaling factors computed via `_get_gradient_divide_factors` [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:31-33`]() to ensure numerical stability.

### Sequence Diagram: FSDP Collective Execution Flow
This sequence diagram illustrates the call path from the user-facing API through state management to the underlying collective infrastructure.

Title: FSDP Collective Execution Sequence
```mermaid
sequenceDiagram
    participant API as "fully_shard (_fully_shard.py)"
    participant State as "FSDPState (_fsdp_state.py)"
    participant Group as "FSDPParamGroup (_fsdp_param_group.py)"
    participant Coll as "foreach_all_gather (_fsdp_collectives.py)"
    participant PG as "ProcessGroup (dist)"

    API->>State: init()
    State->>Group: lazy_init()
    Note over Group: "Setup FSDPCommContext Streams"
    Group->>Coll: foreach_all_gather(params)
    Coll->>PG: all_gather_single(output, input)
    PG-->>Coll: Work Object
    Coll-->>Group: AllGatherResult
    Note over Group: "Transition ShardedState to UNSHARDED"
```

Sources: [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:61-130`](), [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:23-35`]()

---

## Key Functions in Parameter Management

| Function | Role | Code Reference |
| :--- | :--- | :--- |
| `get_all_gather_streams` | Selects appropriate streams based on training state and async flags. | [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:119-130`]() |
| `foreach_all_gather` | High-level entry point for group-level all-gather collectives. | [`torch/distributed/fsdp/_fully_shard/_fsdp_collectives.py:30-38`]() |
| `alloc_storage` | Resizes parameter storage to manage memory dynamically. | [`torch/distributed/fsdp/_fully_shard/_fsdp_param.py:50-50`]() |
| `_root_pre_forward` | Coordinates root-level synchronization and prefetching. | [`torch/distributed/fsdp/_fully_shard/_fsdp_state.py:137-158`]() |

Sources: [`torch/distributed/fsdp/_fully_shard/_fsdp_param_group.py:119-130`](), [`torch/distributed/fsdp/_fully_shard/_fsdp_state.py:137-158`]()

---

