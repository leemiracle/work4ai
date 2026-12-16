<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 7 Distributed Execution · fetched 2026-11-17 -->

# Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/hlo/ir/hlo_sharding.cc](xla/hlo/ir/hlo_sharding.cc)
- [xla/hlo/ir/hlo_sharding.h](xla/hlo/ir/hlo_sharding.h)
- [xla/hlo/ir/mesh_and_axis.cc](xla/hlo/ir/mesh_and_axis.cc)
- [xla/hlo/ir/mesh_and_axis.h](xla/hlo/ir/mesh_and_axis.h)
- [xla/hlo/ir/mesh_and_axis_test.cc](xla/hlo/ir/mesh_and_axis_test.cc)
- [xla/hlo/ir/named_sharding.cc](xla/hlo/ir/named_sharding.cc)
- [xla/hlo/ir/named_sharding.h](xla/hlo/ir/named_sharding.h)
- [xla/hlo/ir/named_sharding_test.cc](xla/hlo/ir/named_sharding_test.cc)
- [xla/hlo/ir/replica_group.cc](xla/hlo/ir/replica_group.cc)
- [xla/hlo/ir/replica_group.h](xla/hlo/ir/replica_group.h)
- [xla/hlo/ir/replica_group_test.cc](xla/hlo/ir/replica_group_test.cc)
- [xla/hlo/transforms/propagate_call_metadata.cc](xla/hlo/transforms/propagate_call_metadata.cc)
- [xla/hlo/transforms/propagate_call_metadata.h](xla/hlo/transforms/propagate_call_metadata.h)
- [xla/hlo/transforms/propagate_call_metadata_test.cc](xla/hlo/transforms/propagate_call_metadata_test.cc)
- [xla/hlo/translate/mhlo_to_hlo/layout_util.cc](xla/hlo/translate/mhlo_to_hlo/layout_util.cc)
- [xla/hlo/translate/mhlo_to_hlo/tests/sharding.mlir](xla/hlo/translate/mhlo_to_hlo/tests/sharding.mlir)
- [xla/hlo/utils/hlo_sharding_util.cc](xla/hlo/utils/hlo_sharding_util.cc)
- [xla/hlo/utils/hlo_sharding_util.h](xla/hlo/utils/hlo_sharding_util.h)
- [xla/hlo/utils/hlo_sharding_util_test.cc](xla/hlo/utils/hlo_sharding_util_test.cc)
- [xla/python/custom_call_batch_partitioner.cc](xla/python/custom_call_batch_partitioner.cc)
- [xla/service/call_inliner.cc](xla/service/call_inliner.cc)
- [xla/service/call_inliner.h](xla/service/call_inliner.h)
- [xla/service/call_inliner_test.cc](xla/service/call_inliner_test.cc)
- [xla/service/gpu/gpu_spmd_pipeline.cc](xla/service/gpu/gpu_spmd_pipeline.cc)
- [xla/service/hlo_sharding_test.cc](xla/service/hlo_sharding_test.cc)
- [xla/service/sharding_propagation.cc](xla/service/sharding_propagation.cc)
- [xla/service/spmd/BUILD](xla/service/spmd/BUILD)
- [xla/service/spmd/convolution_handler.cc](xla/service/spmd/convolution_handler.cc)
- [xla/service/spmd/convolution_handler.h](xla/service/spmd/convolution_handler.h)
- [xla/service/spmd/custom_call_handler.cc](xla/service/spmd/custom_call_handler.cc)
- [xla/service/spmd/custom_call_handler.h](xla/service/spmd/custom_call_handler.h)
- [xla/service/spmd/dot_handler.cc](xla/service/spmd/dot_handler.cc)
- [xla/service/spmd/dot_handler.h](xla/service/spmd/dot_handler.h)
- [xla/service/spmd/dot_handler_test.cc](xla/service/spmd/dot_handler_test.cc)
- [xla/service/spmd/fft_handler.cc](xla/service/spmd/fft_handler.cc)
- [xla/service/spmd/gather_scatter_handler.cc](xla/service/spmd/gather_scatter_handler.cc)
- [xla/service/spmd/sharding_format_picker.cc](xla/service/spmd/sharding_format_picker.cc)
- [xla/service/spmd/sharding_format_picker.h](xla/service/spmd/sharding_format_picker.h)
- [xla/service/spmd/shardy/BUILD](xla/service/spmd/shardy/BUILD)
- [xla/service/spmd/shardy/constants.h](xla/service/spmd/shardy/constants.h)
- [xla/service/spmd/shardy/round_trip_common/BUILD](xla/service/spmd/shardy/round_trip_common/BUILD)
- [xla/service/spmd/shardy/sdy_opt_main.cc](xla/service/spmd/shardy/sdy_opt_main.cc)
- [xla/service/spmd/shardy/sdy_round_trip/BUILD](xla/service/spmd/shardy/sdy_round_trip/BUILD)
- [xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.cc](xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.cc)
- [xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.h](xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.h)
- [xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.cc](xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.cc)
- [xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.h](xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.h)
- [xla/service/spmd/shardy/sdy_round_trip/pipelines.cc](xla/service/spmd/shardy/sdy_round_trip/pipelines.cc)
- [xla/service/spmd/shardy/sdy_round_trip/pipelines.h](xla/service/spmd/shardy/sdy_round_trip/pipelines.h)
- [xla/service/spmd/shardy/sdy_round_trip/shard_map_import.cc](xla/service/spmd/shardy/sdy_round_trip/shard_map_import.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/BUILD](xla/service/spmd/shardy/sdy_round_trip/test_utils/BUILD)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/stablehlo_to_hlo_to_stablehlo.cc](xla/service/spmd/shardy/sdy_round_trip/test_utils/stablehlo_to_hlo_to_stablehlo.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.cc](xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.h](xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.h)
- [xla/service/spmd/shardy/shardy_xla_pass.cc](xla/service/spmd/shardy/shardy_xla_pass.cc)
- [xla/service/spmd/shardy/shardy_xla_pass.h](xla/service/spmd/shardy/shardy_xla_pass.h)
- [xla/service/spmd/shardy/shardy_xla_pass_test.cc](xla/service/spmd/shardy/shardy_xla_pass_test.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/BUILD](xla/service/spmd/shardy/stablehlo_round_trip/BUILD)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.cc](xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.h](xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.cc](xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.h](xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.cc](xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.h](xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.h](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.h](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import_test.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import_test.cc)
- [xla/service/spmd/shardy/test/round_trip_pipeline.mlir](xla/service/spmd/shardy/test/round_trip_pipeline.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_hlo_sharding_v3.mlir](xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_hlo_sharding_v3.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_no_sharding.mlir](xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_no_sharding.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import.mlir](xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import_failure.mlir](xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import_failure.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives.mlir](xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives_reduce_scatter.mlir](xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives_reduce_scatter.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_pipeline.mlir](xla/service/spmd/shardy/test/stablehlo_export_pipeline.mlir)
- [xla/service/spmd/shardy/test/stablehlo_round_trip_shard_map_export.mlir](xla/service/spmd/shardy/test/stablehlo_round_trip_shard_map_export.mlir)
- [xla/service/spmd/shardy/utils.cc](xla/service/spmd/shardy/utils.cc)
- [xla/service/spmd/shardy/utils.h](xla/service/spmd/shardy/utils.h)
- [xla/service/spmd/spmd_partitioner.cc](xla/service/spmd/spmd_partitioner.cc)
- [xla/service/spmd/spmd_partitioner.h](xla/service/spmd/spmd_partitioner.h)
- [xla/service/spmd/spmd_partitioner_test.cc](xla/service/spmd/spmd_partitioner_test.cc)
- [xla/service/spmd/spmd_partitioner_util.cc](xla/service/spmd/spmd_partitioner_util.cc)
- [xla/service/spmd/spmd_partitioner_util.h](xla/service/spmd/spmd_partitioner_util.h)
- [xla/service/spmd/spmd_partitioner_util_internal.h](xla/service/spmd/spmd_partitioner_util_internal.h)
- [xla/service/spmd/spmd_partitioner_util_test.cc](xla/service/spmd/spmd_partitioner_util_test.cc)
- [xla/service/spmd/stateful_rng_spmd_partitioner.h](xla/service/spmd/stateful_rng_spmd_partitioner.h)

</details>



This document describes XLA's support for executing computations across multiple devices and hosts. Distributed execution enables training and inference of large models that don't fit on a single device by partitioning data and computation across multiple accelerators.

## Overview

XLA supports distributed execution primarily through **SPMD (Single Program Multiple Data)** partitioning, where a single HLO program is replicated across multiple devices with different data partitions. The system provides:

- **SPMD Partitioning**: Automatic or manual partitioning of computations across devices.
- **Sharding Specifications**: Declarative annotations (`HloSharding`) describing how tensors are distributed.
- **Collective Operations**: Communication primitives (AllReduce, AllGather, etc.) for cross-device data exchange.
- **Multi-Host Support**: Execution spanning multiple machines coordinated via distributed runtimes.

The primary entry point for transforming single-device HLO into distributed HLO is the `SpmdPartitioner` pass [[xla/service/spmd/spmd_partitioner.h:137-140]]().

For details on the partitioning logic, see [SPMD Partitioning](#7.1).
For details on sharding representation, see [Sharding and Device Assignment](#7.2).

## SPMD Partitioning Architecture

The partitioning process converts a global computation into a set of local computations that execute on individual devices.

```mermaid
graph TB
    subgraph "Input"
        GlobalHLO["Global HloModule<br/>with HloSharding"]
    end
    
    subgraph "SPMD Pipeline"
        SpmdPrepare["SpmdPrepare<br/>Normalization"]
        ShardingProp["ShardingPropagation<br/>Infer missing shardings"]
        SPMDPartitioner["SpmdPartitioner<br/>Transform to Local HLO"]
    end
    
    subgraph "Output"
        LocalHLO["Local HloModule<br/>(Per-device HLO)"]
        Collectives["Collective Instructions<br/>(All-Reduce, All-Gather)"]
    end
    
    GlobalHLO --> SpmdPrepare
    SpmdPrepare --> ShardingProp
    ShardingProp --> SPMDPartitioner
    SPMDPartitioner --> LocalHLO
    SPMDPartitioner --> Collectives

    subgraph "Code Entities"
        SpmdPartitionerClass["class SpmdPartitioner"]
        SpmdBuilderClass["class SpmdBuilder"]
        HloShardingClass["class HloSharding"]
    end

    SPMDPartitioner -.implemented_by.-> SpmdPartitionerClass
    LocalHLO -.uses.-> SpmdBuilderClass
    GlobalHLO -.annotated_with.-> HloShardingClass
```

The `SpmdPartitioner` [[xla/service/spmd/spmd_partitioner.cc:16-30]]() uses `SpmdBuilder` [[xla/service/spmd/spmd_partitioner.h:141-143]]() to capture information during transformation, such as which new instructions are derived from original global instructions.

For details, see [SPMD Partitioning](#7.1).

## Sharding and Device Assignment

Tensors in XLA are distributed using sharding specifications. The `HloSharding` class [[xla/hlo/ir/hlo_sharding.h:51-53]]() defines how an HLO instruction is split across multiple computations.

### Sharding Types
| Type | Static Creator | Description |
| :--- | :--- | :--- |
| **Replicated** | `HloSharding::Replicate()` | Full copy on every device [[xla/hlo/ir/hlo_sharding.h:60-61]](). |
| **Tiled** | `HloSharding::Tile()` | Split along dimensions into a grid [[xla/hlo/ir/hlo_sharding.h:94-95]](). |
| **Manual** | `HloSharding::Manual()` | User manually manages partitioning [[xla/hlo/ir/hlo_sharding.h:70-71]](). |
| **Partial Tile** | `HloSharding::PartialTile()` | Tiled on some dims, replicated on others [[xla/hlo/ir/hlo_sharding.h:123-125]](). |

### Named Sharding and Shardy
Modern XLA integration uses `NamedSharding` [[xla/hlo/ir/named_sharding.h:37-38]]() and the **Shardy** dialect [[xla/service/spmd/shardy/utils.h:45-46]]() to provide advanced sharding optimizations and MLIR-based propagation.

For details, see [Sharding and Device Assignment](#7.2).

## Collective Operations

Distributed execution relies on collective communication to exchange data between shards. These are represented as HLO instructions:

*   **All-Reduce**: Sums (or other reductions) tensors across devices [[xla/service/spmd/spmd_partitioner_test.cc:87-90]]().
*   **All-Gather**: Concatenates shards from all devices [[xla/service/spmd/spmd_partitioner_test.cc:88]]().
*   **Collective-Permute**: Peer-to-peer data exchange [[xla/service/spmd/spmd_partitioner_test.cc:89]]().
*   **Reduce-Scatter**: Reduces data and scatters results [[xla/service/spmd/spmd_partitioner_test.cc:90]]().

The `SpmdPartitioner` automatically inserts these operations when it encounters operations sharded across contracting dimensions (e.g., in `Dot` or `Convolution`) [[xla/service/spmd/dot_handler.cc:164-170]]().

## Multi-Host Coordination

When execution spans multiple hosts, XLA uses a distributed runtime (like PjRT or IFRT) to coordinate.

```mermaid
graph LR
    subgraph "Host 0"
        Runtime0["PjRT Client"]
        Comm0["NCCL/RCCL"]
    end
    subgraph "Host 1"
        Runtime1["PjRT Client"]
        Comm1["NCCL/RCCL"]
    end
    
    KVS["KeyValueStore<br/>(Coordination)"]
    
    Runtime0 <--> KVS
    Runtime1 <--> KVS
    Comm0 <== Collective Traffic ==> Comm1

    subgraph "Code Components"
        KVSInterface["KeyValueStoreInterface"]
        SdyPass["ShardyXlaPass"]
    end
    
    KVS -.implements.-> KVSInterface
    Runtime0 -.runs.-> SdyPass
```

The `ShardyXlaPass` [[xla/service/spmd/shardy/shardy_xla_pass.cc:16-17]]() facilitates the round-trip between HLO and the Shardy MLIR dialect for cross-host optimization. Coordination for collective initialization often uses a `KeyValueStore` [[xla/service/spmd/shardy/utils.cc:1-15]]() to exchange rendezvous information.

Sources: [[xla/service/spmd/spmd_partitioner.cc]](), [[xla/hlo/ir/hlo_sharding.h]](), [[xla/service/spmd/dot_handler.cc]](), [[xla/service/spmd/shardy/shardy_xla_pass.cc]]().

---

