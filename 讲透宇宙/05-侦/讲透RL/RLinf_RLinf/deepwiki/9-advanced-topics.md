<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 9 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)

</details>



This page covers advanced features and optimizations in RLinf designed for expert users who need fine-grained control over distributed training, memory management, and performance tuning. These techniques enable scaling to production workloads and achieving maximum hardware utilization.

For detailed deep-dives, refer to the child pages:
- [Model Parallelism Strategies](#9.1) — TP/PP/EP/CP/DP, resharding between train and rollout layouts, performance tuning
- [FUSCO MoE Optimization](#9.2) — FUSCO integration for optimized MoE all-to-all communication, 2D dispatch, configuration
- [Hybrid Execution and Dynamic Scheduling](#9.3) — Hybrid/dynamic scheduler and auto-placement autotuning in toolkits/auto_placement
- [Memory and Communication Optimization](#9.4) — Gradient checkpointing, CPU offloading, dynamic batching, DP load balancing, obs/tensor compression, profiling

---

## Model Parallelism Strategies

RLinf supports multiple dimensions of model parallelism that can be combined to train models at arbitrary scales. These strategies are managed through the Megatron and FSDP backends using sophisticated weight resharding between training and rollout layouts [rlinf/utils/resharding/mcore_weight_reshard.py:49-65](). The `MegatronCoreWeightReshard` class and `ReshardConfig` coordinate this process, handling parameter gathering, bucket allocation, and target-specific slicing [rlinf/utils/resharding/reshard_config.py:28-104](). The `tp_gather_fn` and `tpe_gather_fn` in `ReshardConfig` are crucial for gathering sharded parameters across tensor parallel and expert tensor parallel groups, respectively [rlinf/utils/resharding/reshard_config.py:59-67]().

### Parallelism Dimensions

| Dimension | Config Key | Purpose | Backend |
|-----------|-----------|---------|---------|
| Tensor Parallel (TP) | `tensor_model_parallel_size` | Splits weight matrices across GPUs | Megatron |
| Pipeline Parallel (PP) | `pipeline_model_parallel_size` | Model layers split into stages | Megatron |
| Expert Parallel (EP) | `expert_model_parallel_size` | Distributes MoE experts across GPUs | Megatron |
| Expert Tensor Parallel (TPE) | `expert_tensor_parallel_size` | TP within each expert | Megatron |
| Context Parallel (CP) | `context_parallel_size` | Splits sequence dimension | Megatron |
| Fully Sharded Data Parallel (FSDP) | `fsdp_config.sharding_strategy` | Shards parameters, grads, and optimizer states | FSDP |

For details, see [Model Parallelism Strategies](#9.1).

Sources: [rlinf/utils/resharding/mcore_weight_reshard.py:49-65](), [rlinf/utils/resharding/reshard_config.py:28-104](), [rlinf/utils/resharding/reshard_config.py:59-67]()

---

## FUSCO MoE Optimization

FUSCO (FUSed Communication and COmputation) is a high-performance library that optimizes Mixture-of-Experts (MoE) all-to-all communication. RLinf integrates FUSCO to minimize the communication overhead of token dispatching during large-scale MoE training loops [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194](). The `moe_grouped_gemm` parameter in `ReshardConfig` and actor model configuration can be set to `"te"` to enable FUSCO's grouped GEMM optimizations [rlinf/utils/resharding/reshard_config.py:50-51](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:168]().

### 2D Dispatch and Token Routing
The system detects library availability and configures specialized routing paths [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194](). FUSCO optimizes token routing by separating intra-node and cross-node communication channels, mitigating latency bottlenecks in massive distributed clusters. The `moe_token_dispatcher_type: alltoall` configuration in Megatron models indicates the use of all-to-all communication for MoE token dispatch [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194]().

For details, see [FUSCO MoE Optimization](#9.2).

Sources: [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194](), [rlinf/utils/resharding/reshard_config.py:50-51](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:168]()

---

## Hybrid Execution and Dynamic Scheduling

RLinf features a hybrid execution engine that dynamically allocates GPU resources between environment interaction and model training phases. This is crucial for efficiently managing resources in complex RL setups, especially when dealing with large models and diverse environments.

### Resource Allocation Flow
The architecture supports dynamic rollout batching and optimized load balancing via components like `AutoPlacementWorker` and `ScheduleResult`. This allows the system to adjust resource consumption based on the actual throughput of reasoning agents or embodied environments. Placement strategies such as `PackedPlacementStrategy` [rlinf/scheduler/placement/packed.py:22-23]() and `FlexiblePlacementStrategy` [rlinf/scheduler/placement/flexible.py:23-24]() provide fine-grained control over how processes are mapped to hardware resources. For example, `PackedPlacementStrategy` allows processes to be placed on hardware in a close-packed manner, with options for `num_hardware_per_process` and `stride` [rlinf/scheduler/placement/packed.py:96-97](). `FlexiblePlacementStrategy` allows specifying exact global hardware ranks for each process [rlinf/scheduler/placement/flexible.py:69-71]().

### System-to-Code Mapping: Hybrid Execution
The following diagram bridges natural language hybrid execution concepts to concrete code entities in the codebase.

Title: "Hybrid Execution Mapping Architecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SCHEDULER["DynamicScheduler"]
        RESOURCE_ALLOC["ResourceAllocation"]
        MODEL_TRAIN["ModelTraining"]
        ENV_INTERACT["EnvironmentInteraction"]
        PLACEMENT_STRATEGY["PlacementStrategy"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AUTO_WORKER["toolkits.auto_placement.auto_placement_worker.AutoPlacementWorker"]
        SCHEDULE_RES["toolkits.auto_placement.placement.ScheduleResult"]
        GLOBAL_CONFIG["toolkits.auto_placement.util.init_global_config"]
        COMPONENT_NODE["toolkits.auto_placement.node.ComponentNode"]
        PACKED_PLACEMENT["rlinf.scheduler.placement.packed.PackedPlacementStrategy"]
        FLEXIBLE_PLACEMENT["rlinf.scheduler.placement.flexible.FlexiblePlacementStrategy"]
    end

    SCHEDULER --> RESOURCE_ALLOC
    RESOURCE_ALLOC --> MODEL_TRAIN
    RESOURCE_ALLOC --> ENV_INTERACT
    RESOURCE_ALLOC --> PLACEMENT_STRATEGY

    AUTO_WORKER -->|Computes| SCHEDULE_RES
    AUTO_WORKER -->|Uses| GLOBAL_CONFIG
    GLOBAL_CONFIG -->|Initializes| COMPONENT_NODE
    PLACEMENT_STRATEGY --> PACKED_PLACEMENT
    PLACEMENT_STRATEGY --> FLEXIBLE_PLACEMENT
```

Sources: [rlinf/scheduler/placement/packed.py:22-23](), [rlinf/scheduler/placement/flexible.py:23-24](), [rlinf/scheduler/placement/packed.py:96-97](), [rlinf/scheduler/placement/flexible.py:69-71]()

For details, see [Hybrid Execution and Dynamic Scheduling](#9.3).

---

## Memory and Communication Optimization

Expert users can leverage several techniques to train large models on memory-constrained hardware. These optimizations are critical for scaling RLinf to very large models and complex environments.

### Gradient Checkpointing and CPU Offloading
RLinf backends support extensive offloading and memory reclamation through custom bucket allocation and resharding configurations (`ReshardConfig`) [rlinf/utils/resharding/reshard_config.py:28-55](). Activation checkpointing and weight sharding trade off compute for memory during massive runs. Configuration parameters like `recompute_method` and `recompute_granularity` in the actor model settings control gradient checkpointing [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:175-176](). CPU offloading for optimizer states, weights, and gradients can be enabled via `offload_optimizer`, `offload_weight`, and `offload_grad` settings [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:149-151]().

### Dynamic Batching and DP Load Balancing
For dynamic sequences, the system ensures that data parallel ranks receive balanced workloads via specialized tensor transformations and helper utilities (`BaseConvertor`, `TransformFunc`) [rlinf/utils/convertor/utils.py:31-118](). Dynamic batching can be enabled with `enable_dynamic_batch_size` [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:30](), and data parallel load balancing can be activated using `enable_dp_load_balance` [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:153]().

### Observation and Tensor Compression
RLinf employs compression techniques to reduce memory footprint and communication overhead during distributed data exchange across worker groups. The `pp_merge_params` function in `rlinf.utils.resharding.utils` handles merging parameters across pipeline-parallel ranks efficiently, which involves broadcasting and receiving flat buffers instead of individual tensors [rlinf/utils/resharding/utils.py:138-161]().

### System-to-Code Mapping: Memory Optimization
This diagram bridges memory optimization concepts to the underlying implementation classes in `rlinf`.

Title: "Memory Optimization Architecture"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GRAD_CHECKPOINT["GradientCheckpointing"]
        CPU_OFFLOAD["CPUOffloading"]
        DYNAMIC_BATCH["DynamicBatching"]
        OBS_COMPRESS["ObservationCompression"]
        DP_LOAD_BALANCE["DP Load Balancing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RESHARD_CFG["rlinf.utils.resharding.reshard_config.ReshardConfig"]
        MCORE_RESHARD["rlinf.utils.resharding.mcore_weight_reshard.MegatronCoreWeightReshard"]
        CONVERT_FUNC["rlinf.utils.convertor.utils.TransformFunc"]
        RESHARD_UTILS["rlinf.utils.resharding.utils.pp_merge_params"]
        RECOMPUTE_METHOD["actor.model.recompute_method"]
        OFFLOAD_OPTIMIZER["actor.offload_optimizer"]
        ENABLE_DYNAMIC_BATCH_SIZE["runner.enable_dynamic_batch_size"]
        ENABLE_DP_LOAD_BALANCE["actor.enable_dp_load_balance"]
    end

    GRAD_CHECKPOINT --> RESHARD_CFG
    GRAD_CHECKPOINT --> RECOMPUTE_METHOD
    CPU_OFFLOAD --> MCORE_RESHARD
    CPU_OFFLOAD --> OFFLOAD_OPTIMIZER
    DYNAMIC_BATCH --> CONVERT_FUNC
    DYNAMIC_BATCH --> ENABLE_DYNAMIC_BATCH_SIZE
    OBS_COMPRESS --> RESHARD_UTILS
    DP_LOAD_BALANCE --> ENABLE_DP_LOAD_BALANCE
```

Sources: [rlinf/utils/resharding/reshard_config.py:28-55](), [rlinf/utils/resharding/mcore_weight_reshard.py:49-65](), [rlinf/utils/convertor/utils.py:31-118](), [rlinf/utils/resharding/utils.py:138-161](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:175-176](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:149-151](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:30](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:153]()

For details, see [Memory and Communication Optimization](#9.4).

---

