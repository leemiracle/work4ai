<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 4 Model Placement and Sharding · fetched 2026-11-19 -->

# Model Placement and Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/api/tests/test_requests_told_why_their_model_went.py](src/exo/api/tests/test_requests_told_why_their_model_went.py)
- [src/exo/master/placement.py](src/exo/master/placement.py)
- [src/exo/master/placement_utils.py](src/exo/master/placement_utils.py)
- [src/exo/master/tests/conftest.py](src/exo/master/tests/conftest.py)
- [src/exo/master/tests/test_placement.py](src/exo/master/tests/test_placement.py)
- [src/exo/master/tests/test_placement_utils.py](src/exo/master/tests/test_placement_utils.py)
- [src/exo/master/tests/test_topology.py](src/exo/master/tests/test_topology.py)
- [src/exo/routing/tests/test_membership.py](src/exo/routing/tests/test_membership.py)
- [src/exo/shared/types/worker/instances.py](src/exo/shared/types/worker/instances.py)

</details>



This page provides a high-level overview of how `exo` determines the optimal distribution of model instances across cluster nodes. Model placement selects the participating nodes and configures their network connectivity, while sharding partitions the model architecture across those nodes.

As a PARENT page, this document outlines the end-to-end placement pipeline and links to dedicated child pages for deep technical details:
- [Placement Engine](#4.1) — Cycle-finding, memory filtering (`usable_memory`, `memory_once_loaded`), download affinity, `allocate_layers_proportionally`, `get_shard_assignments`, and mapping topology cycles to `MlxRingInstance` vs `MlxJacclInstance`.
- [Sharding Strategies](#4.2) — Pipeline, Tensor, and CFG parallelism: `PipelineShardMetadata`, `TensorShardMetadata`, `ShardAssignments`, `Sharding` enum, per-family sharding modules, and the `supports_tensor` flag.
- [Communication Backends](#4.3) — MLX Ring (TCP/IP hostfile, `hosts_by_node`) and MLX Jaccl (RDMA, coordinators, jaccl device matrix).

Sources: [src/exo/master/placement.py:1-112](), [src/exo/master/placement_utils.py:1-461]()

---

## Overview of the Placement Pipeline

The placement workflow begins when a `PlacementRequest` is submitted to the master node [src/exo/master/placement.py:104-110](), [src/exo/shared/types/placement.py:1-13](). The master evaluates the cluster `Topology` [src/exo/shared/topology.py:1-206](), checks available device memory, and applies download heuristics to construct a distributed `Instance` [src/exo/shared/types/worker/instances.py:35-57]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Req["Placement Request"] --> Cycles["Topology Cycles"]
        Cycles --> Mem["Memory Filtering"]
        Mem --> Assign["Shard Assignment"]
        Assign --> Inst["Instance Creation"]
    end

    subgraph "Code_Entity_Space"
        Req --> PlacementRequest["PlacementRequest src/exo/shared/types/placement.py"]
        PlacementRequest --> place_instance["place_instance src/exo/master/placement.py"]
        place_instance --> filter_cycles["filter_cycles_by_memory src/exo/master/placement_utils.py"]
        filter_cycles --> get_shard["get_shard_assignments src/exo/master/placement_utils.py"]
        get_shard --> MlxInstance["MlxRingInstance / MlxJacclInstance src/exo/shared/types/worker/instances.py"]
    end
```
**Title:** End-to-End Placement Pipeline Mapping

Sources: [src/exo/master/placement.py:104-186](), [src/exo/shared/types/placement.py:1-13](), [src/exo/shared/types/worker/instances.py:35-57]()

---

## Placement Engine

The placement engine identifies candidate execution paths (cycles) within the cluster topology graph, filters them against available RAM [src/exo/master/placement_utils.py:21-37](), and scores them based on model caching state (download affinity) [src/exo/master/placement.py:115-152](). 

If a requested configuration fails memory or topology constraints, the engine generates explanatory refusal reasons via helper functions such as `launch_refusal()` and `instance_beyond_memory()` [src/exo/master/placement.py:81-113]().

For deep technical details on cycle traversal, layer proportionality algorithms, and unplaceable request handling, see [Placement Engine](#4.1).

Sources: [src/exo/master/placement.py:81-152](), [src/exo/master/placement_utils.py:21-75]()

---

## Sharding Strategies

Once a valid node cycle is selected, the engine shards the model layers across the participating nodes. `exo` supports multiple execution strategies depending on hardware constraints and model requirements [src/exo/master/placement_utils.py:125-188]().

| Sharding Strategy | Core Code Entity | Description |
| :--- | :--- | :--- |
| **Pipeline Parallelism** | `PipelineShardMetadata` [src/exo/shared/types/worker/shards.py:12-28]() | Sequentially partitions model layers across nodes [src/exo/master/placement_utils.py:125-138](). |
| **Tensor Parallelism** | `TensorShardMetadata` [src/exo/shared/types/worker/shards.py:48-60]() | Splits individual layer weights across devices, requiring all-reduce collectives. |
| **CFG Parallelism** | `CfgShardMetadata` [src/exo/master/placement_utils.py:179-188]() | Runs independent positive/negative prompt pipelines concurrently for image generation [src/exo/master/placement_utils.py:140-151](). |

For deep technical details on per-family sharding modules, tensor support flags, and layer allocation algorithms, see [Sharding Strategies](#4.2).

Sources: [src/exo/master/placement_utils.py:125-188](), [src/exo/shared/types/worker/shards.py:12-60]()

---

## Communication Backends

To coordinate distributed execution, `exo` configures network backends that link the runners across cluster nodes [src/exo/shared/types/worker/instances.py:46-57]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Backend["Communication Backend"] --> Ring["MLX Ring (TCP/IP)"]
        Backend --> Jaccl["MLX Jaccl (RDMA)"]
    end

    subgraph "Code_Entity_Space"
        Ring --> RingInst["MlxRingInstance src/exo/shared/types/worker/instances.py"]
        Jaccl --> JacclInst["MlxJacclInstance src/exo/shared/types/worker/instances.py"]
        RingInst --> HostFile["hosts_by_node src/exo/shared/types/worker/instances.py"]
        JacclInst --> DeviceMatrix["jaccl_devices src/exo/shared/types/worker/instances.py"]
    end
```
**Title:** Communication Backend Mapping

- **MLX Ring**: Standard TCP/IP networking utilizing `hosts_by_node` maps and an `ephemeral_port` for activation passing [src/exo/shared/types/worker/instances.py:46-48]().
- **MLX Jaccl**: High-performance RDMA/Thunderbolt backend leveraging a `jaccl_devices` matrix and node coordinators [src/exo/shared/types/worker/instances.py:51-53]().

For deep technical details on hostfile generation, Thunderbolt topology detection, and `rdma_ctl` integration, see [Communication Backends](#4.3).

Sources: [src/exo/shared/types/worker/instances.py:46-57]()

---

## Child Pages
- [Placement Engine](#4.1) — Cycle-finding, memory filtering (`usable_memory`, `memory_once_loaded`), download affinity, `allocate_layers_proportionally`, `get_shard_assignments`, and mapping topology cycles to `MlxRingInstance` vs `MlxJacclInstance`. Includes unplaceable-request handling.
- [Sharding Strategies](#4.2) — Pipeline, Tensor, and CFG parallelism: `PipelineShardMetadata`, `TensorShardMetadata`, `ShardAssignments`, `Sharding` enum, per-family sharding modules, `supports_tensor` flag, and performance implications.
- [Communication Backends](#4.3) — MLX Ring (TCP/IP hostfile, `hosts_by_node`) and MLX Jaccl (RDMA, coordinators, jaccl device matrix): `initialize_mlx`, `mlx_distributed_init`, config generation, Thunderbolt topology detection, `rdma_ctl` integration.

---

