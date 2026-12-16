<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Redistribution and Communication Planning · fetched 2026-11-17 -->

# Redistribution and Communication Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/distributed/tensor/test_convolution_ops.py](test/distributed/tensor/test_convolution_ops.py)
- [test/distributed/tensor/test_dtensor.py](test/distributed/tensor/test_dtensor.py)
- [test/distributed/tensor/test_math_ops.py](test/distributed/tensor/test_math_ops.py)
- [test/distributed/tensor/test_op_strategy.py](test/distributed/tensor/test_op_strategy.py)
- [test/distributed/tensor/test_placement_types.py](test/distributed/tensor/test_placement_types.py)
- [test/distributed/tensor/test_redistribute.py](test/distributed/tensor/test_redistribute.py)
- [test/distributed/tensor/test_single_dim_strategy.py](test/distributed/tensor/test_single_dim_strategy.py)
- [test/distributed/tensor/test_tensor_ops.py](test/distributed/tensor/test_tensor_ops.py)
- [test/distributed/tensor/test_utils.py](test/distributed/tensor/test_utils.py)
- [test/distributed/tensor/test_view_ops.py](test/distributed/tensor/test_view_ops.py)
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
- [torch/distributed/tensor/placement_types.py](torch/distributed/tensor/placement_types.py)

</details>



## Purpose and Scope

This page documents the **redistribution system** in PyTorch DTensor (`torch.distributed.tensor`), which is responsible for planning and executing tensor layout transformations between different placements across devices in a distributed environment. After placement strategies are determined by sharding propagation, the redistribution system computes the sequence of collective communications needed to convert tensors from their current shardings to target shardings.

Key responsibilities include:
- Planning optimal collective communication sequences for multi-dimensional mesh layouts using either greedy heuristics or graph-based cost optimization.
- Executing distributed primitives such as all-gather, all-reduce, reduce-scatter, and all-to-all via functional collectives (`funcol`).
- Optimizing communication overhead by merging consecutive compatible transformations (`_optimize_transform_infos`).
- Supporting cost-aware strategy selection via Dijkstra's algorithm and customizable context managers.

Sources:
- [torch/distributed/tensor/_redistribute.py:1-54]()
- [torch/distributed/tensor/_api.py:26-29]()

---

## System Architecture

### Overview and Data Flow

Redistribution connects high-level DTensor placement specifications with low-level communication kernels. The flow starts at the user-visible API call `DTensor.redistribute()`, invoking internal routines to plan and execute required collectives over a `DeviceMesh`.

#### Code Entity Flow
The following diagram maps the logical redistribution flow to specific code entities within `_redistribute.py` and `_api.py`.

```mermaid
graph TB
    subgraph "EntryPoints"
        DTensor_redistribute["DTensor.redistribute"]
        redistribute_fn["_redistribute"]
        redistribute_local["redistribute_local_tensor"]
    end
    
    subgraph "PlanningPhase"
        gen_transforms["_gen_transform_infos"]
        optimize_transforms["_optimize_transform_infos"]
        TransformInfo["_TransformInfo"]
        FlattenedInfo["_FlattenedTransformInfo"]
    end
    
    subgraph "StrategySelection"
        use_min_cost["use_min_cost_redistribution_plan"]
        greedy_plan["_redistribute_greedy"]
        graph_plan["_redistribute_with_min_cost"]
    end
    
    subgraph "Execution"
        apply_transforms["_apply_redistribute_with_local_tensor"]
        collective_ops["funcol collectives"]
    end
    
    DTensor_redistribute --> redistribute_fn
    redistribute_fn --> gen_transforms
    gen_transforms --> optimize_transforms
    
    gen_transforms --> greedy_plan
    gen_transforms --> graph_plan
    
    greedy_plan --> apply_transforms
    graph_plan --> apply_transforms
    apply_transforms --> collective_ops
    
    use_min_cost -."controls"-.-> gen_transforms
```

- `DTensor.redistribute()` is the public entrypoint handling autograd integration [torch/distributed/tensor/_api.py:102-118]().
- `_redistribute()` manages result caching and strategy dispatch [torch/distributed/tensor/_redistribute.py:785-873]().
- `_gen_transform_infos()` generates a sequenced plan of dimension transforms [torch/distributed/tensor/_redistribute.py:667-783]().
- `_optimize_transform_infos()` groups compatible transforms into `_FlattenedTransformInfo` structures [torch/distributed/tensor/_redistribute.py:182-282]().

Sources:
- [torch/distributed/tensor/_redistribute.py:168-282]()
- [torch/distributed/tensor/_redistribute.py:667-873]()
- [torch/distributed/tensor/_api.py:102-118]()

---

### Transform Data Structures

The redistribution logic uses two primary data structures to represent individual and composite layout transformations:

| Structure | Role | Key Fields | Code Reference |
| :--- | :--- | :--- | :--- |
| `_TransformInfo` | Represents a single dimension layout transformation. | `mesh_dim`, `src_dst_placements`, `logical_shape` | [torch/distributed/tensor/_redistribute.py:168-176]() |
| `_FlattenedTransformInfo` | Aggregates consecutive transforms sharing a communication type. | `src_placements`, `dst_placements`, `transform_infos` | [torch/distributed/tensor/_redistribute.py:183-200]() |

Transformations map source placements to destination placements across mesh dimensions:

| Transform Type | Collective Operation | Code Symbol |
| :--- | :--- | :--- |
| `Partial` → `Replicate` | All-Reduce | `funcol.all_reduce` [torch/distributed/tensor/_redistribute.py:15]() |
| `Partial` → `Shard` | Reduce-Scatter | `funcol.reduce_scatter_tensor` [torch/distributed/tensor/_redistribute.py:15]() |
| `Shard` → `Replicate` | All-Gather | `funcol.all_gather_into_tensor` [torch/distributed/tensor/_redistribute.py:15]() |
| `Shard` → `Shard` | All-to-All | `funcol.all_to_all_single` [torch/distributed/tensor/_redistribute.py:15]() |

Sources:
- [torch/distributed/tensor/_redistribute.py:15-20]()
- [torch/distributed/tensor/_redistribute.py:168-200]()

---

## Redistribution Planning Strategies

### Greedy Algorithm (Default)

The greedy planner provides a fast heuristic that plans redistribution independently for each device mesh dimension. It selects direct collective operations without evaluating global multi-dimensional cost paths.

- Iterates across each mesh dimension to detect differences between source and target placements.
- Generates a `_TransformInfo` entry per transformed dimension.
- Offers faster planning times suitable for standard topologies.

Sources:
- [torch/distributed/tensor/_redistribute.py:472-568]()

### Graph-Based Algorithm (Dijkstra's Shortest Path)

The graph-based algorithm models redistribution as a shortest-path problem. Graph nodes represent placement states (`Shard`, `Replicate`, `Partial`), while edges represent valid collective transformation steps.

- **Implementation**: `_redistribute_with_min_cost` computes the minimum-cost transformation sequence using Dijkstra's algorithm [torch/distributed/tensor/_redistribute.py:570-665]().
- **Activation**: Automatically invoked when non-default shard orders (such as strided sharding) are present [torch/distributed/tensor/_redistribute.py:100-103](), or explicitly enabled via the `use_min_cost_redistribution_plan()` context manager [torch/distributed/tensor/_redistribute.py:78-137]().

Sources:
- [torch/distributed/tensor/_redistribute.py:78-137]()
- [torch/distributed/tensor/_redistribute.py:570-665]()

---

### Cost Model

Redistribution costs quantify communication volume relative to mesh dimensions.

| Cost Utility | Role | Code Location |
| :--- | :--- | :--- |
| `one_step_redistribute_cost` | Computes communication volume for a single collective call between placements. | [torch/distributed/tensor/_collective_utils.py:19]() |
| `_redistribute_cost_sort_key` | Evaluates cost comparisons, supporting `SymFloat` expressions and optimization hints. | [torch/distributed/tensor/_redistribute.py:57-75]() |

Sources:
- [torch/distributed/tensor/_redistribute.py:57-75]()
- [torch/distributed/tensor/_collective_utils.py:19-24]()

---

## Transform Generation and Optimization

### Transform Generation Pipeline

The central function `_gen_transform_infos()` constructs the sequence of transforms:

1. **Caching**: Leverages the `@cache` decorator to memoize execution plans against `DTensorSpec` inputs [torch/distributed/tensor/_redistribute.py:667-670]().
2. **Strategy Selection**: Checks `_FORCE_MIN_COST_REDISTRIBUTION_PLAN` and shard order requirements [torch/distributed/tensor/_redistribute.py:711-725]().
3. **Optimization**: Invokes `_optimize_transform_infos()` unless bypassed via configuration flags [torch/distributed/tensor/_redistribute.py:776-781]().

Sources:
- [torch/distributed/tensor/_redistribute.py:667-783]()

### Transform Optimization (Flattening)

Optimization merges consecutive collective transforms of identical types across adjacent mesh dimensions into a single flattened collective operation.

- **Merging Logic**: Scans the transformation list and consolidates compatible communication phases [torch/distributed/tensor/_redistribute.py:182-282]().
- **Bypass Control**: The `disable_redistribute_transform_optimization()` context manager disables this pass for debugging [torch/distributed/tensor/_redistribute.py:139-166]().

Sources:
- [torch/distributed/tensor/_redistribute.py:139-282]()

---

## Execution of Redistribution

The execution phase translates high-level transform specifications into concrete operations executed on local tensor shards.

### Execution Steps in `redistribute_local_tensor()`

```mermaid
graph LR
    subgraph "ExecutionPipeline"
        In["InputLocalTensor"] --> Perm["ApplyShardOrderPermutation"]
        Perm --> Loop["IterateTransformInfoList"]
        Loop --> Comm["InvokeFuncolCollective"]
        Comm --> Loop
        Loop --> Out["OutputLocalTensor"]
    end
```

- **Shard Order Permutation**: If target placements require non-standard shard ordering, tensor permutations are applied [torch/distributed/tensor/_redistribute.py:910-925]().
- **Collective Dispatch**: Placements map to specific `funcol` operators (e.g., `Shard` to `Replicate` invokes `all_gather_into_tensor`) [torch/distributed/tensor/_redistribute.py:940-960]().
- **Local Sharding Actions**: Transformations like `Replicate` to `Shard` are resolved locally using `torch.chunk` [torch/distributed/tensor/placement_types.py:71-86]().

Sources:
- [torch/distributed/tensor/_redistribute.py:875-1097]()
- [torch/distributed/tensor/placement_types.py:71-86]()

---

## Communication Primitives Mapping

| Transformation Type | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| `Shard` → `Replicate` | `funcol.all_gather_into_tensor` | [torch/distributed/tensor/_redistribute.py:15]() |
| `Partial` → `Replicate` | `funcol.all_reduce` | [torch/distributed/tensor/_redistribute.py:15]() |
| `Partial` → `Shard` | `funcol.reduce_scatter_tensor` | [torch/distributed/tensor/_redistribute.py:15]() |
| `Replicate` → `Shard` | Local `torch.chunk` | [torch/distributed/tensor/placement_types.py:71-86]() |
| `Shard` → `Shard` | `funcol.all_to_all_single` | [torch/distributed/tensor/_redistribute.py:15]() |

Sources:
- [torch/distributed/tensor/_redistribute.py:15-18]()
- [torch/distributed/tensor/placement_types.py:71-86]()

---

## Implementation Reference

### Key Files and Classes

| Component | Description | Code Location |
| :--- | :--- | :--- |
| `DTensor.redistribute()` | Public API entrypoint. | [torch/distributed/tensor/_api.py:26-29]() |
| `_redistribute()` | Core internal coordination logic. | [torch/distributed/tensor/_redistribute.py:785-873]() |
| `redistribute_local_tensor()` | Executes transform plan on local tensor shards. | [torch/distributed/tensor/_redistribute.py:875-1097]() |
| `_TransformInfo` | Dataclass representing single transform steps. | [torch/distributed/tensor/_redistribute.py:168-176]() |
| `_optimize_transform_infos()` | Collective flattening for transform lists. | [torch/distributed/tensor/_redistribute.py:182-282]() |
| `_redistribute_with_min_cost()` | Graph-based optimal path planning algorithm. | [torch/distributed/tensor/_redistribute.py:570-665]() |

### Configuration Flags

| Flag | Purpose | Location |
| :--- | :--- | :--- |
| `_FORCE_MIN_COST_REDISTRIBUTION_PLAN` | Forces graph-based Dijkstra planning. | [torch/distributed/tensor/_redistribute.py:48]() |
| `_DISABLE_REDISTRIBUTE_TRANSFORM_OPTIMIZATION` | Kill switch for transform flattening. | [torch/distributed/tensor/_redistribute.py:54]() |

Sources:
- [torch/distributed/tensor/_redistribute.py:48-54]()
- [torch/distributed/tensor/_redistribute.py:570-873]()

---

