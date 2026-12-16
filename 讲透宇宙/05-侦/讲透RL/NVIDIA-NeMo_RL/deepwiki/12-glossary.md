<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/testing.md](docs/testing.md)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/grpo_sliding_puzzle.yaml](examples/configs/grpo_sliding_puzzle.yaml)
- [examples/configs/sft_openmathinstruct2.yaml](examples/configs/sft_openmathinstruct2.yaml)
- [nemo_rl/algorithms/async_utils/staleness_sampler.py](nemo_rl/algorithms/async_utils/staleness_sampler.py)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/loss/loss_functions.py](nemo_rl/algorithms/loss/loss_functions.py)
- [nemo_rl/algorithms/single_controller.py](nemo_rl/algorithms/single_controller.py)
- [nemo_rl/algorithms/utils.py](nemo_rl/algorithms/utils.py)
- [nemo_rl/data_plane/adapters/transfer_queue.py](nemo_rl/data_plane/adapters/transfer_queue.py)
- [nemo_rl/data_plane/column_io.py](nemo_rl/data_plane/column_io.py)
- [nemo_rl/data_plane/schema.py](nemo_rl/data_plane/schema.py)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [nemo_rl/environments/nemo_gym.py](nemo_rl/environments/nemo_gym.py)
- [nemo_rl/experience/interfaces.py](nemo_rl/experience/interfaces.py)
- [nemo_rl/experience/rollout_manager.py](nemo_rl/experience/rollout_manager.py)
- [nemo_rl/experience/rollouts.py](nemo_rl/experience/rollouts.py)
- [nemo_rl/models/generation/interfaces.py](nemo_rl/models/generation/interfaces.py)
- [nemo_rl/models/generation/vllm/utils.py](nemo_rl/models/generation/vllm/utils.py)
- [nemo_rl/models/generation/vllm/vllm_backend.py](nemo_rl/models/generation/vllm/vllm_backend.py)
- [nemo_rl/models/generation/vllm/vllm_generation.py](nemo_rl/models/generation/vllm/vllm_generation.py)
- [nemo_rl/models/generation/vllm/vllm_worker.py](nemo_rl/models/generation/vllm/vllm_worker.py)
- [nemo_rl/models/generation/vllm/vllm_worker_async.py](nemo_rl/models/generation/vllm/vllm_worker_async.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [nemo_rl/utils/logger.py](nemo_rl/utils/logger.py)
- [ray.sub](ray.sub)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/algorithms/test_loss_functions.py](tests/unit/algorithms/test_loss_functions.py)
- [tests/unit/algorithms/test_utils.py](tests/unit/algorithms/test_utils.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/data_plane/README.md](tests/unit/data_plane/README.md)
- [tests/unit/data_plane/conftest.py](tests/unit/data_plane/conftest.py)
- [tests/unit/data_plane/test_codec_mooncake.py](tests/unit/data_plane/test_codec_mooncake.py)
- [tests/unit/data_plane/test_seqpack_equivalence.py](tests/unit/data_plane/test_seqpack_equivalence.py)
- [tests/unit/data_plane/test_tq_lifecycle.py](tests/unit/data_plane/test_tq_lifecycle.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)
- [tests/unit/environments/test_nemo_gym.py](tests/unit/environments/test_nemo_gym.py)
- [tests/unit/environments/test_nemo_gym_router_replay.py](tests/unit/environments/test_nemo_gym_router_replay.py)
- [tests/unit/experience/test_rollout_manager.py](tests/unit/experience/test_rollout_manager.py)
- [tests/unit/experience/test_rollouts.py](tests/unit/experience/test_rollouts.py)
- [tests/unit/models/generation/test_vllm_generation.py](tests/unit/models/generation/test_vllm_generation.py)
- [tests/unit/models/generation/test_vllm_utils.py](tests/unit/models/generation/test_vllm_utils.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/single_controller/test_rollout_pump.py](tests/unit/single_controller/test_rollout_pump.py)
- [tests/unit/single_controller/test_sampler_interface.py](tests/unit/single_controller/test_sampler_interface.py)
- [tests/unit/single_controller/test_single_controller.py](tests/unit/single_controller/test_single_controller.py)
- [tests/unit/single_controller/test_train_pump.py](tests/unit/single_controller/test_train_pump.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)
- [tests/unit/utils/test_logger.py](tests/unit/utils/test_logger.py)

</details>



This page provides definitions and technical details for codebase-specific terms, jargon, and domain concepts used in NeMo RL. It serves as a reference for engineers to understand the implementation and data flow of the system.

## Core System Concepts

### RayVirtualCluster
A logical abstraction over a Ray cluster that manages resource allocation for different model components (Policy, Reference Model, Reward Model). It handles the mapping of logical "worker groups" to physical Ray nodes and GPUs.
*   **Implementation**: Manages `PlacementGroup` creation and resource requests (CPUs, GPUs) based on the `ClusterConfig`. It tracks node-local resources to ensure optimal placement for colocated workers [nemo_rl/distributed/virtual_cluster.py:68-72]().
*   **Key Function**: `world_size()` returns the total number of available slots in the virtual cluster [nemo_rl/models/policy/lm_policy.py:158-158]().
*   **Sources**: [nemo_rl/distributed/virtual_cluster.py:68-72](), [nemo_rl/models/policy/lm_policy.py:63-158]()

### RayWorkerGroup
A collection of Ray actors (workers) that execute distributed tasks. It provides a unified interface for data distribution and parallel execution across a set of Ray nodes.
*   **Data Flow**: Uses `BatchedDataDict` to shard and distribute data to individual workers based on their rank and parallel group membership [nemo_rl/distributed/worker_groups.py:35-35]().
*   **Sources**: [nemo_rl/distributed/worker_groups.py](), [nemo_rl/models/policy/lm_policy.py:35-35]()

### BatchedDataDict
A specialized dictionary-like structure used to manage and move sharded data across the distributed system. It supports slicing, sharding, and padding for multi-GPU communication.
*   **Usage**: Used in `Policy.train` and `Policy.get_logprobs` to pass data to workers. It encapsulates `DynamicBatchingArgs` and `SequencePackingArgs` to handle complex batching logic [nemo_rl/distributed/batched_data_dict.py:27-32]().
*   **Sources**: [nemo_rl/distributed/batched_data_dict.py:27-32](), [nemo_rl/models/policy/lm_policy.py:27-32]()

---

## Model & Policy Terms

### Policy
The primary abstraction for a trainable language model. It wraps the underlying training backend (DTensor or Megatron) and provides high-level methods for training and inference.
*   **Interface**: Implements `ColocatablePolicyInterface` and `GenerationInterface` [nemo_rl/models/policy/lm_policy.py:61-61]().
*   **Backends**: 
    *   **Megatron**: Uses Megatron-Core for large-scale 6D parallelism, supporting features like `router_replay` for MoE models [nemo_rl/models/policy/lm_policy.py:107-123]().
    *   **DTensor**: Uses PyTorch DTensor and FSDP2. `DTensorPolicyWorkerV2` supports advanced features like DeepEP and HSDP [nemo_rl/models/policy/lm_policy.py:133-143]().
*   **Sources**: [nemo_rl/models/policy/lm_policy.py:60-154](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-164]()

### Refit (Weight Synchronization)
The process of synchronizing weights from the training policy workers to the generation (inference) backend workers. This is critical for on-policy RL where the generator must use the latest trained weights.
*   **Mechanism**: Implemented in `MegatronGenerationRefitMixin` and handled via `refit_policy_generation` calls [nemo_rl/models/policy/workers/megatron_policy_worker.py:141-141](), [nemo_rl/algorithms/grpo.py:54-54]().
*   **Sources**: [nemo_rl/models/policy/workers/megatron_policy_worker.py:141-141](), [nemo_rl/algorithms/grpo.py:54-54](), [tests/unit/models/generation/test_vllm_generation.py:29-29]()

### Transfer Queue (TQ)
An abstraction layer for high-performance data transfer between workers, supporting backends like `simple` and `mooncake_cpu`.
*   **Implementation**: Integrated into workers via `TQWorkerMixin` [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-53]().
*   **Sources**: [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-53](), [tests/test_suites/nightly.txt:143-151]()

---

## Algorithm Specific Jargon

### GRPO (Group Relative Policy Optimization)
An RL algorithm that eliminates the need for a separate critic model by computing advantages relative to a group of outputs for the same prompt.
*   **Advantage Estimation**: Configurable via `AdvEstimatorConfig`, supporting "grpo", "gdpo", or "reinforce_plus_plus" [nemo_rl/algorithms/grpo.py:33-39]().
*   **Loss Function**: Employs `ClippedPGLossFn` which implements the clipped policy gradient objective [nemo_rl/algorithms/grpo.py:44-48]().
*   **Sources**: [nemo_rl/algorithms/grpo.py:33-39](), [nemo_rl/algorithms/grpo.py:44-48]()

### GDPO (Group reward-Decoupled Normalization Policy Optimization)
A variant of GRPO for multi-reward RL training where normalization is decoupled per reward component.
*   **Implementation**: Uses `GDPOAdvantageEstimator` and requires `get_gdpo_reward_component_keys` [nemo_rl/algorithms/grpo.py:35-35](), [nemo_rl/algorithms/utils.py:61-61]().
*   **Sources**: [nemo_rl/algorithms/grpo.py:35-35](), [nemo_rl/algorithms/utils.py:61-61]()

### Sequence Packing
A performance optimization that packs multiple variable-length sequences into a single fixed-length tensor to eliminate padding waste.
*   **Implementation**: Managed via `SequencePackingArgs` in `BatchedDataDict`. It is explicitly disabled in certain configurations like `policy.draft` [nemo_rl/models/policy/lm_policy.py:100-106]().
*   **Sources**: [nemo_rl/models/policy/lm_policy.py:100-106](), [nemo_rl/distributed/batched_data_dict.py:30-30]()

---

## Data & Environment Terms

### DatumSpec
The internal data contract representing a single training or rollout example.
*   **Fields**: A `TypedDict` that typically includes `message_log`, `task_name`, and `extra_env_info` [nemo_rl/data/interfaces.py:71-71]().
*   **Sources**: [nemo_rl/data/interfaces.py:71-71](), [nemo_rl/experience/rollouts.py:35-40]()

### Environment (RL Environment)
A Ray actor or local object that evaluates model outputs and provides rewards.
*   **Interface**: Defined in `EnvironmentInterface`, requiring methods like `step` and `global_post_process_and_metrics` [nemo_rl/environments/interfaces.py:87-87]().
*   **Sources**: [nemo_rl/environments/interfaces.py:87-87](), [nemo_rl/environments/nemo_gym.py:44-44]()

---

## System Architecture Diagrams

### Policy Initialization Flow
The following diagram bridges the high-level `Policy` class to the specific backend worker implementations and their initialization steps.

**Diagram: Policy to Worker Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Concept Space"
        A["User Configures Training Backend"]
    end

    subgraph "Code Entity Space (nemo_rl/models/policy/)"
        B["lm_policy.py: Policy Class"]
        C{"Backend Selection Logic"}
        D["workers/megatron_policy_worker.py: MegatronPolicyWorker"]
        E["workers/dtensor_policy_worker.py: DTensorPolicyWorker"]
        F["workers/dtensor_policy_worker_v2.py: DTensorPolicyWorkerV2"]
    end

    A --> B
    B -- "resolve_policy_worker_cls()" --> C
    C -- "megatron_cfg.enabled=true" --> D
    C -- "dtensor_cfg.enabled=true" --> E
    C -- "dtensor_cfg._v2=true" --> F

    subgraph "Backend Setup Actions"
        D_Setup["setup_model_and_optimizer()"]
        E_Mesh["DTensor DeviceMesh Init"]
        F_EP["DeepEP / HSDP Config"]
    end

    D --> D_Setup
    E --> E_Mesh
    F --> F_EP
```
**Sources**: [nemo_rl/models/policy/lm_policy.py:87-157](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:96-102](), [nemo_rl/models/megatron/setup.py:77-81]()

### Data Flow in GRPO Training
This diagram shows how data moves from the `StatefulDataLoader` through the `Policy` and into the distributed workers.

**Diagram: GRPO Data Sharding and Processing**
```mermaid
graph LR
    subgraph "Data Input"
        DL["torchdata: StatefulDataLoader"]
        Batch["Raw Data Batch"]
    end

    subgraph "NeMo RL Core"
        P["lm_policy.py: Policy.train()"]
        BDD["batched_data_dict.py: BatchedDataDict"]
        RWG["worker_groups.py: RayWorkerGroup"]
    end

    subgraph "Distributed Execution"
        Worker["AbstractPolicyWorker.train()"]
        Loss["loss.py: LossFunction.forward()"]
    end

    DL --> Batch
    Batch --> P
    P -- "Wrap in" --> BDD
    BDD -- "Shard via" --> RWG
    RWG -- "Invoke" --> Worker
    Worker --> Loss
```
**Sources**: [nemo_rl/algorithms/grpo.py:28-28](), [nemo_rl/models/policy/lm_policy.py:27-35](), [nemo_rl/distributed/batched_data_dict.py:78-78](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:82-88]()

---

## Infrastructure & Deployment

### GRES (Generic Resources)
Slurm-specific resources (usually GPUs) that must be detected and requested during job submission.
*   **Detection**: Handled in `ray.sub` via the `maybe_gres_arg` function which checks `sinfo` for GPU configurations [ray.sub:43-59]().
*   **Sources**: [ray.sub:43-59]()

### UV (Package Manager)
The primary tool used for dependency management and environment isolation.
*   **Usage**: NeMo RL manages `uv` venvs per node to avoid contention and handles `uv` cache directories inside containers [ray.sub:125-125](), [nemo_rl/environments/nemo_gym.py:77-87]().
*   **Sources**: [ray.sub:125-125](), [nemo_rl/environments/nemo_gym.py:77-87]()

### Nsight Systems
A profiling tool used to optimize GPU kernels and communication patterns.
*   **Integration**: Workers are configured with `runtime_env` containing `nsight` configs if pattern matching is met [nemo_rl/models/generation/vllm/vllm_worker.py:31-31](), [nemo_rl/models/generation/vllm/vllm_worker.py:136-143]().
*   **Sources**: [nemo_rl/models/generation/vllm/vllm_worker.py:31-31](), [nemo_rl/models/generation/vllm/vllm_worker.py:136-143]()