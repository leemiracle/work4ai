<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page DTensor Architecture and Placement Types · fetched 2026-11-19 -->

# DTensor Architecture and Placement Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/docker/ci_commit_pins/triton.txt](.ci/docker/ci_commit_pins/triton.txt)
- [.ci/docker/triton_version.txt](.ci/docker/triton_version.txt)
- [.ci/pytorch/binary_populate_env.sh](.ci/pytorch/binary_populate_env.sh)
- [.github/ci_commit_pins/spmd_types.txt](.github/ci_commit_pins/spmd_types.txt)
- [.github/scripts/amd/package_triton_wheel.sh](.github/scripts/amd/package_triton_wheel.sh)
- [docs/source/distributed.tensor.md](docs/source/distributed.tensor.md)
- [scripts/install_triton_wheel.sh](scripts/install_triton_wheel.sh)
- [test/distributed/_composable/fsdp/test_fully_shard_spmd_types.py](test/distributed/_composable/fsdp/test_fully_shard_spmd_types.py)
- [test/distributed/checkpoint/test_state_dict_utils.py](test/distributed/checkpoint/test_state_dict_utils.py)
- [test/distributed/tensor/experimental/test_local_map.py](test/distributed/tensor/experimental/test_local_map.py)
- [test/distributed/tensor/parallel/test_tp_random_state.py](test/distributed/tensor/parallel/test_tp_random_state.py)
- [test/distributed/tensor/test_convolution_ops.py](test/distributed/tensor/test_convolution_ops.py)
- [test/distributed/tensor/test_dtensor.py](test/distributed/tensor/test_dtensor.py)
- [test/distributed/tensor/test_init.py](test/distributed/tensor/test_init.py)
- [test/distributed/tensor/test_math_ops.py](test/distributed/tensor/test_math_ops.py)
- [test/distributed/tensor/test_op_strategy.py](test/distributed/tensor/test_op_strategy.py)
- [test/distributed/tensor/test_placement_types.py](test/distributed/tensor/test_placement_types.py)
- [test/distributed/tensor/test_redistribute.py](test/distributed/tensor/test_redistribute.py)
- [test/distributed/tensor/test_single_dim_strategy.py](test/distributed/tensor/test_single_dim_strategy.py)
- [test/distributed/tensor/test_tensor_ops.py](test/distributed/tensor/test_tensor_ops.py)
- [test/distributed/tensor/test_utils.py](test/distributed/tensor/test_utils.py)
- [test/distributed/tensor/test_view_ops.py](test/distributed/tensor/test_view_ops.py)
- [tools/linter/adapters/pyrefly_linter.py](tools/linter/adapters/pyrefly_linter.py)
- [torch/distributed/tensor/__init__.py](torch/distributed/tensor/__init__.py)
- [torch/distributed/tensor/_api.py](torch/distributed/tensor/_api.py)
- [torch/distributed/tensor/_collective_utils.py](torch/distributed/tensor/_collective_utils.py)
- [torch/distributed/tensor/_decompositions.py](torch/distributed/tensor/_decompositions.py)
- [torch/distributed/tensor/_dtensor_spec.py](torch/distributed/tensor/_dtensor_spec.py)
- [torch/distributed/tensor/_ops/_conv_ops.py](torch/distributed/tensor/_ops/_conv_ops.py)
- [torch/distributed/tensor/_ops/_math_ops.py](torch/distributed/tensor/_ops/_math_ops.py)
- [torch/distributed/tensor/_ops/_matrix_ops.py](torch/distributed/tensor/_ops/_matrix_ops.py)
- [torch/distributed/tensor/_ops/_tensor_ops.py](torch/distributed/tensor/_ops/_tensor_ops.py)
- [torch/distributed/tensor/_ops/_view_ops.py](torch/distributed/tensor/_ops/_view_ops.py)
- [torch/distributed/tensor/_ops/single_dim_strategy.py](torch/distributed/tensor/_ops/single_dim_strategy.py)
- [torch/distributed/tensor/_ops/strategy_validation.py](torch/distributed/tensor/_ops/strategy_validation.py)
- [torch/distributed/tensor/_ops/utils.py](torch/distributed/tensor/_ops/utils.py)
- [torch/distributed/tensor/_redistribute.py](torch/distributed/tensor/_redistribute.py)
- [torch/distributed/tensor/_sharding_prop.py](torch/distributed/tensor/_sharding_prop.py)
- [torch/distributed/tensor/_utils.py](torch/distributed/tensor/_utils.py)
- [torch/distributed/tensor/experimental/_func_map.py](torch/distributed/tensor/experimental/_func_map.py)
- [torch/distributed/tensor/placement_types.py](torch/distributed/tensor/placement_types.py)

</details>



## Purpose and Scope

This page provides a detailed technical exposition of `DTensor`, a core abstraction in PyTorch's distributed training stack that enables SPMD-style (Single Program, Multiple Data) distributed computation. We cover the internal architecture of `DTensor` objects, the placement types describing sharding or replication on `DeviceMesh`, core API methods for local-to-distributed transitions (including experimental `local_map` and `func_map` APIs), and the dispatch infrastructure that enables automatic sharding propagation.

**Sources:** [torch/distributed/tensor/__init__.py:1-58]()

---

## DTensor Object Structure

A `DTensor` is a `torch.Tensor` subclass that wraps a local shard of a larger global tensor. It carries metadata describing the global distribution layout across devices via a `DTensorSpec`.

Key components include:
- **`_local_tensor`**: The actual `torch.Tensor` stored on the current rank, representing a piece of the global data [torch/distributed/tensor/_api.py:112-118]().
- **`_spec`**: A `DTensorSpec` object containing the distribution metadata [torch/distributed/tensor/_api.py:109-109]().
- **`DeviceMesh`**: Represents the topology of devices (e.g., a 2D grid for TP and DP) [torch/distributed/tensor/_dtensor_spec.py:68-68]().
- **`Placement`**: A tuple of placement types, one for each dimension of the `DeviceMesh` [torch/distributed/tensor/_dtensor_spec.py:69-69]().

```mermaid
graph TB
    subgraph "DTensor (torch.Tensor Subclass)"
        DT["DTensorObject"]
        LT["_local_tensor: torch.Tensor"]
        Spec["_spec: DTensorSpec"]
    end

    subgraph "DTensorSpec Metadata"
        Mesh["mesh: DeviceMesh"]
        Placements["placements: tuple[Placement, ...]"]
        TM["tensor_meta: TensorMeta"]
        SO["shard_order: ShardOrder"]
    end

    DT --> LT
    DT --> Spec
    Spec --> Mesh
    Spec --> Placements
    Spec --> TM
    Spec --> SO

    TM --> Shape["shape: torch.Size (Global)"]
    TM --> Stride["stride: tuple[int, ...] (Global)"]
    TM --> Dtype["dtype: torch.dtype"]
```
**Sources:** [torch/distributed/tensor/_api.py:102-118](), [torch/distributed/tensor/_dtensor_spec.py:67-125]()

---

## Placement Types

`Placement` is the base class for describing how data is partitioned or replicated across a `DeviceMesh` dimension [torch/distributed/tensor/placement_types.py:13-13]().

### 1. Shard Placement
`Shard(dim)` specifies that the tensor is partitioned along a specific tensor dimension `dim` [torch/distributed/tensor/placement_types.py:162-182]().
- **Splitting**: Uses `torch.chunk` semantics [torch/distributed/tensor/placement_types.py:184-191]().
- **Uneven Sharding**: Supports cases where the dimension size is not evenly divisible by the mesh size, potentially resulting in empty shards on some ranks [torch/distributed/tensor/placement_types.py:176-178]().

### 2. Replicate Placement
`Replicate()` indicates that the entire tensor is copied across all ranks in that mesh dimension [torch/distributed/tensor/placement_types.py:29-29]().
- During backward passes, gradients for `Replicate` placements are automatically synchronized (typically via `all_reduce`) [torch/distributed/tensor/_api.py:63-79]().

### 3. Partial Placement
`Partial(reduce_op)` represents a state where each rank holds a partial value (e.g., after a sharded matrix multiplication). The global value is the result of a reduction (e.g., `sum`, `max`, `min`) across the mesh dimension [torch/distributed/tensor/placement_types.py:29-29]().
- **`_NormPartial`**: An extended partial placement used for partial p-norm calculations where reduction involves pre- and post-transformations [torch/distributed/tensor/_ops/_math_ops.py:63-128]().

### 4. _StridedShard Placement
`_StridedShard(dim, split_factor)` is an advanced placement for strided sharding patterns. It requires specialized redistribution logic and is often used for complex tensor layouts [torch/distributed/tensor/placement_types.py:35-35]().

**Sources:** [torch/distributed/tensor/placement_types.py:162-182](), [torch/distributed/tensor/_ops/_math_ops.py:63-128]()

---

## Core DTensor APIs and Experimental Extensions

### from_local and to_local
These methods bridge the "Local Tensor World" and "Distributed DTensor World". They are implemented as `torch.autograd.Function` to ensure correct gradient flow [torch/distributed/tensor/_api.py:102-118]().
- **`from_local`**: Wraps a local tensor into a `DTensor` [torch/distributed/tensor/_api.py:82-100]().
- **`to_local`**: Unwraps a `DTensor` to return its local shard using `_ToTorchTensor` [torch/distributed/tensor/_api.py:102-118]().

### redistribute
`redistribute(device_mesh, placements)` changes the sharding layout of a `DTensor` [torch/distributed/tensor/_redistribute.py:77-95]().
- **Planning**: It determines the sequence of collectives (e.g., `all_gather`, `reduce_scatter`) needed [torch/distributed/tensor/_redistribute.py:168-176]().
- **Cost-Awareness**: Supports a graph-based algorithm using Dijkstra via `use_min_cost_redistribution_plan()` to find the minimum-cost communication path [torch/distributed/tensor/_redistribute.py:78-95]().

### full_tensor
`full_tensor()` gathers all shards to produce a globally replicated `torch.Tensor` on all ranks [torch/distributed/tensor/_api.py:431-444]().

### Experimental APIs: local_map and func_map
To facilitate custom operations and local tensor transformations without full dispatch overhead, PyTorch provides experimental mapping utilities:
- **`local_map`**: Allows executing a user-defined function on the underlying local tensors of `DTensor` arguments while managing specifications and device placement [test/distributed/tensor/experimental/test_local_map.py:1-50]().
- **`func_map`**: Operates at a higher functional level, allowing mapping of custom operations across `DTensor` inputs and managing local transformations [torch/distributed/tensor/experimental/_func_map.py:1-50]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRedist["'Redistribute tensor to Replicate'"]
    end

    subgraph "Code Entity Space"
        DTMethod["DTensor.redistribute"]
        GenTransform["_gen_transform_infos"]
        RedistLocal["redistribute_local_tensor"]
        FuncolAllGather["c10d_functional.all_gather"]
    end

    UserRedist --> DTMethod
    DTMethod --> GenTransform
    GenTransform --> RedistLocal
    RedistLocal --> FuncolAllGather
```
**Sources:** [torch/distributed/tensor/_api.py:102-246](), [torch/distributed/tensor/_redistribute.py:44-95](), [torch/distributed/tensor/experimental/_func_map.py:1-50]()

---

## Dispatch Plumbing and Sharding Propagation

DTensor uses `__torch_dispatch__` to intercept operations. The core logic resides in `ShardingPropagator`, which uses `OpStrategy` to decide the best output sharding based on input placements [test/distributed/tensor/test_tensor_ops.py:19-20]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCall["'Multiply two sharded tensors'"]
    end

    subgraph "Code Entity Space"
        Dispatcher["DTensor.__torch_dispatch__"]
        Propagator["ShardingPropagator"]
        Strategy["OpStrategy / OpSpec"]
        Redist["redistribute_local_tensor"]
        Funcol["c10d_functional (collectives)"]
    end

    UserCall --> Dispatcher
    Dispatcher --> Propagator
    Propagator --> Strategy
    Strategy --> Redist
    Redist --> Funcol
```
**Sources:** [torch/distributed/tensor/_dispatch.py:1-60](), [torch/distributed/tensor/_sharding_prop.py:1-50](), [torch/distributed/tensor/_redistribute.py:28-28]()

### Strategy Registration
Operators register sharding rules using `register_op_strategy` or `register_single_dim_strategy` [torch/distributed/tensor/_ops/_tensor_ops.py:23-29](). For example:
- **Pointwise Ops**: (e.g., `clone`, `contiguous`) follow the input sharding [torch/distributed/tensor/_ops/_tensor_ops.py:50-81]().
- **Reduction Ops**: (e.g., `nansum`) may convert a `Shard` placement into a `Partial` placement [torch/distributed/tensor/_ops/_math_ops.py:186-209]().

| Operation Type | Placement Propagation Rule | Source Module / File |
| :--- | :--- | :--- |
| **Pointwise** | Output sharding matches input sharding | `_tensor_ops.py` |
| **Reduction** | Sharded dim reduction -> `Partial` | `_math_ops.py` |
| **Matrix Mult** | Row-shard x Col-shard -> `Partial` | `_matrix_ops.py` |

**Sources:** [torch/distributed/tensor/_dispatch.py:1-60](), [torch/distributed/tensor/_sharding_prop.py:1-50](), [torch/distributed/tensor/_ops/_math_ops.py:186-209]()

---

