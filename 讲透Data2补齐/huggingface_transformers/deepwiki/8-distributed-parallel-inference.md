<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 8 Distributed & Parallel Inference · fetched 2026-11-22 -->

# Distributed & Parallel Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and scope

This page maps the main distributed strategies exposed by Transformers and how they relate to the model-level orchestration API. It is an overview; for setup, configuration options, and implementation details, see the child pages linked below. `DistributedConfig` describes native tensor, expert, pipeline, and FSDP parallelism, while `DistributedMixin` holds the model plans and connects them to the distributed implementations.[src/transformers/distributed/configuration_utils.py:25-77]() [src/transformers/distributed/mixin.py:58-69]()

Sources: [src/transformers/distributed/configuration_utils.py:25-77](), [src/transformers/distributed/mixin.py:58-69]()

## High-Level Parallelism Overview

Distributed execution combines strategies that partition different dimensions of model execution. Tensor parallelism shards dense layer operations; expert parallelism distributes MoE experts; pipeline parallelism partitions model stages; and FSDP shards parameters. `DistributedConfig` represents these sizes and plans, and `DistributedMixin` maintains the model’s `tp_plan`, `ep_plan`, `pp_plan`, and `fsdp_plan`.[src/transformers/distributed/configuration_utils.py:25-77]() [src/transformers/distributed/mixin.py:58-69]()

| Strategy | Code entities | High-level role |
|---|---|---|
| Tensor parallelism (TP) | `tp_size`, `tp_plan`, `ColwiseParallel`, `RowwiseParallel` | Shard dense layer operations across ranks.[src/transformers/distributed/configuration_utils.py:31-38]() [src/transformers/distributed/tensor_parallel.py:143-161]() |
| Expert parallelism (EP) | `ep_size`, `ep_plan`, `apply_expert_parallelism` | Distribute MoE expert computation; `ep_plan` is kept distinct from `tp_plan`.[src/transformers/distributed/configuration_utils.py:56-64]() [src/transformers/distributed/mixin.py:35-39]() [src/transformers/distributed/mixin.py:106-114]() |
| Pipeline parallelism (PP) | `pp_size`, `pp_plan`, `apply_pipeline_parallelism` | Partition execution across pipeline stages.[src/transformers/distributed/configuration_utils.py:54-55]() [src/transformers/distributed/mixin.py:35-39]() [src/transformers/distributed/mixin.py:120-122]() |
| FSDP | `fsdp_size`, `fsdp_plan`, `apply_fully_sharded_data_parallelism` | Shard model parameters; configuration also exposes CPU-offload and mixed-precision options.[src/transformers/distributed/configuration_utils.py:44-53]() [src/transformers/distributed/mixin.py:35-39]() |
| Device mapping | `device_map`, `prepare_distribute_model` | A separate model-placement input accepted by the distributed preparation interface.[src/transformers/distributed/mixin.py:167-174]() |

Sources: [src/transformers/distributed/configuration_utils.py:25-77](), [src/transformers/distributed/mixin.py:35-39](), [src/transformers/distributed/mixin.py:58-69](), [src/transformers/distributed/mixin.py:106-122](), [src/transformers/distributed/mixin.py:167-174](), [src/transformers/distributed/tensor_parallel.py:143-161]()

### Strategy names mapped to code entities

This diagram connects strategy names to the plan fields, orchestration class, mesh abstraction, and implementation functions used in the distributed package.[src/transformers/distributed/mixin.py:29-48]() [src/transformers/distributed/mixin.py:58-69]() [src/transformers/distributed/utils.py:167-181]()

```mermaid
graph TD
    TP["Tensor parallelism"] --> TPPlan["tp_plan"]
    EP["Expert parallelism"] --> EPPlan["ep_plan"]
    PP["Pipeline parallelism"] --> PPPlan["pp_plan"]
    FSDP["FSDP"] --> FSDPPlan["fsdp_plan"]
    TPPlan --> Mix["DistributedMixin"]
    EPPlan --> Mix
    PPPlan --> Mix
    FSDPPlan --> Mix
    Mix --> Mesh["TransformersDeviceMesh"]
    Mix --> ApplyTP["apply_tensor_parallelism"]
    Mix --> ApplyEP["apply_expert_parallelism"]
    Mix --> ApplyPP["apply_pipeline_parallelism"]
    Mix --> ApplyFSDP["apply_fully_sharded_data_parallelism"]
```

Sources: [src/transformers/distributed/mixin.py:29-48](), [src/transformers/distributed/mixin.py:58-69](), [src/transformers/distributed/utils.py:167-181]()

## Tensor & Expert Parallelism (TP/EP)

TP and EP address different parts of a model and can be configured independently through `tp_plan` and `ep_plan`. The tensor-parallel implementation includes `ColwiseParallel` and related styles; the configuration documentation describes EP plans for expert sharding and token-dispatch choices. `TransformersDeviceMesh` supports distinct dense and expert mesh views.[src/transformers/distributed/tensor_parallel.py:143-161]() [src/transformers/distributed/configuration_utils.py:56-64]() [src/transformers/distributed/utils.py:167-181]()

For details, see [Tensor Parallelism & Expert Parallelism](#8.1).

Sources: [src/transformers/distributed/tensor_parallel.py:143-161](), [src/transformers/distributed/configuration_utils.py:56-64](), [src/transformers/distributed/utils.py:167-181]()

## DeepSpeed & FSDP Integration

FSDP is one of the native strategies represented in `DistributedConfig`: its size, plan, CPU-offload flag, and mixed-precision flag are configurable. The distributed package connects `DistributedMixin` to `apply_fully_sharded_data_parallelism`; the child page covers FSDP and DeepSpeed integration in more detail.[src/transformers/distributed/configuration_utils.py:44-53]() [src/transformers/distributed/mixin.py:35-39]()

For details, see [DeepSpeed & FSDP Integration](#8.2).

Sources: [src/transformers/distributed/configuration_utils.py:44-53](), [src/transformers/distributed/mixin.py:35-39]()

## Accelerate & Device Mapping

`DistributedMixin.prepare_distribute_model` accepts `device_map` alongside `distributed_config`, providing the connection point for model placement and distributed setup. Device mapping is distinct from plans such as `tp_plan` and `fsdp_plan`, which describe parallel strategies.[src/transformers/distributed/mixin.py:167-174]() [src/transformers/distributed/mixin.py:79-85]()

For details, see [Accelerate & Device Mapping](#8.3).

Sources: [src/transformers/distributed/mixin.py:79-85](), [src/transformers/distributed/mixin.py:167-174]()

### Configuration and model preparation

`DistributedConfig` specifies parallelism sizes and plans; `DistributedMixin.prepare_distribute_model` accepts that configuration and a `device_map`. The diagram shows these as inputs to preparation without implying that they are interchangeable strategies.[src/transformers/distributed/configuration_utils.py:25-77]() [src/transformers/distributed/mixin.py:167-174]()

```mermaid
graph TD
    Config["DistributedConfig"] --> Prepare["prepare_distribute_model"]
    DeviceMap["device_map"] --> Prepare
    Prepare --> TP["tp_plan"]
    Prepare --> EP["ep_plan"]
    Prepare --> PP["pp_plan"]
    Prepare --> FSDP["fsdp_plan"]
    TP --> Mesh["TransformersDeviceMesh"]
    EP --> Mesh
    PP --> Mesh
    FSDP --> Mesh
```

Sources: [src/transformers/distributed/configuration_utils.py:25-77](), [src/transformers/distributed/mixin.py:58-69](), [src/transformers/distributed/mixin.py:167-174](), [src/transformers/distributed/utils.py:167-181]()

## Pipeline Parallelism

Pipeline parallelism has its own `pp_size` configuration field and `pp_plan` model plan. `DistributedMixin` imports and connects `apply_pipeline_parallelism` as part of the distributed orchestration layer.[src/transformers/distributed/configuration_utils.py:54-55]() [src/transformers/distributed/mixin.py:35-39]() [src/transformers/distributed/mixin.py:120-122]()

For details, see [Pipeline Parallelism](#8.4).

Sources: [src/transformers/distributed/configuration_utils.py:54-55](), [src/transformers/distributed/mixin.py:35-39](), [src/transformers/distributed/mixin.py:120-122]()

## Child pages

- [Tensor Parallelism & Expert Parallelism](#8.1) — `DistributedMixin`, TP/EP plans, DTensor strategies, and MoE expert parallelism.
- [DeepSpeed & FSDP Integration](#8.2) — DeepSpeed and FSDP integration paths.
- [Accelerate & Device Mapping](#8.3) — Device dispatch and mapping.
- [Pipeline Parallelism](#8.4) — Pipeline stages and communication.

Sources: [src/transformers/distributed/mixin.py:58-69](), [src/transformers/distributed/configuration_utils.py:25-77]()

---

