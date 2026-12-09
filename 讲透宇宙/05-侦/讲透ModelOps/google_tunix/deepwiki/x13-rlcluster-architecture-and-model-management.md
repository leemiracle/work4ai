<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page RLCluster Architecture and Model Management · fetched 2026-11-28 -->

# RLCluster Architecture and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/cli/grpo_vllm_main.py](tunix/cli/grpo_vllm_main.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/reshard.py](tunix/rl/reshard.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



## Purpose and Scope

This page documents `RLCluster` (also known as `RLEngine`), the central orchestration component in Tunix for reinforcement learning (RL) training. `RLCluster` is responsible for managing multiple model instances, each playing a distinct role in the RL training pipeline — such as actor, critic, reference, reward, and rollout models — distributing them across device meshes, and coordinating their interactions.

This documentation covers:

- Definitions and responsibilities of each model role
- Role-to-mesh mappings enabling flexible distributed executions
- Model loading, resharding, and initialization flows
- Backbone sharing optimizations between colocated model roles
- CPU offloading strategies to optimize memory usage
- Weight synchronization across models, especially actor and rollout
- Public APIs for generation, training, inference, and metrics logging
- Execution patterns supported by `RLCluster`

For algorithmic integration (e.g., GRPO, PPO learners) and rollout/inference workers, see related sections [GRPO and PPO Learners](#4.2.2) and [Rollout and Inference Workers](#4.2.5).

**Sources:** [tunix/rl/rl_cluster.py:15-184](), [tunix/rl/rl_cluster.py:186-265](), [tunix/rl/utils.py:94-114](), [tests/rl/rl_cluster_test.py:42-488]()

---

## Overview

`RLCluster` acts as a client-facing abstraction that manages the lifecycle and execution of multiple neural network models with distinct roles within an RL training workflow. It supports various device mesh mappings, enabling either colocated or distributed deployments for these roles.

Key functionalities:

- **Model orchestration:** Loads and shards actor, critic, reference, reward, and rollout models according to assigned meshes.
- **Backbone sharing:** Optimizes memory by enabling shared parameters between models in certain configurations, especially for LoRA-adapted networks.
- **Resource management:** Supports CPU offloading and efficient transfer of model weights.
- **Execution orchestration:** Initializes specialized components (trainers, rollout engines, inference workers) and manages their intercommunication.
- **Public APIs:** Provides unified interfaces for generation, model updates, inference calls, and metrics collection.

### Initialization Flow of RLCluster

```mermaid
graph TD
    Init["RLCluster.__init__()"] --> LoadModels["Load all role models"]
    LoadModels --> Actor["Load actor on ACTOR mesh"]
    LoadModels --> Critic["Load critic on CRITIC mesh"]
    LoadModels --> Reference["Load reference on REFERENCE mesh"]
    LoadModels --> Rollout["Load rollout on ROLLOUT mesh"]
    LoadModels --> Reward["Load reward on REWARD mesh"]

    Actor --> CheckSharing["Initialize backbone sharing map"]
    Reference --> CheckSharing
    Rollout --> CheckSharing

    CheckSharing --> InitTrainers["Initialize trainer(s)"]
    CheckSharing --> InitRollout["Initialize rollout engine"]
    CheckSharing --> InitInference["Initialize inference worker"]
    
    InitTrainers --> Ready["Ready for training"]
    InitRollout --> Ready
    InitInference --> Ready
```

**Sources:** [tunix/rl/rl_cluster.py:186-265]()

---

## Model Roles and Role-to-Mesh Mapping

`RLCluster` distinguishes models by their role in RL training, each potentially deployed on distinct device meshes for performance and scaling.

### Role Definitions

| Role       | Purpose                      | Training Status            | Description                                           |
|------------|------------------------------|---------------------------|-------------------------------------------------------|
| `ACTOR`    | Policy model                 | Yes                       | The primary trainable policy network                   |
| `CRITIC`   | Value function approximator | Yes (PPO only)            | Estimates state values for advantage calculations      |
| `REFERENCE`| Frozen policy baseline       | No                        | Used to calculate KL-divergence penalties              |
| `REWARD`   | Reward model                 | No                        | Computes scalar rewards from completions               |
| `ROLLOUT`  | Rollout/generation policy   | No                        | Generates candidate responses during training          |

```mermaid
graph TB
    subgraph "RLCluster Model Roles"
        Actor["ACTOR<br/>Role.ACTOR"]
        Critic["CRITIC<br/>Role.CRITIC"]
        Reference["REFERENCE<br/>Role.REFERENCE"]
        Reward["REWARD<br/>Role.REWARD"]
        Rollout["ROLLOUT<br/>Role.ROLLOUT"]
    end
```

### Role-to-Mesh Mapping

The `ClusterConfig.role_to_mesh` dictionary defines the device mesh assignment for each role, allowing flexible distributed topologies.

Example:

```python
role_to_mesh = {
    Role.ACTOR: actor_mesh,
    Role.REFERENCE: actor_mesh,
    Role.CRITIC: actor_mesh,
    Role.ROLLOUT: rollout_mesh,
}
```

- If two roles share the same mesh, they can potentially share model backbones.
- Disaggregated setups can dedicate separate meshes to trainer and rollout tasks.

**Sources:** [tunix/rl/rl_cluster.py:141-182](), [tunix/rl/rl_cluster.py:273-296]()

---

## Configuration Classes

`RLCluster` and its components are configured through two primary dataclasses:

### ClusterConfig

| Field                     | Type                              | Description                                                           |
|---------------------------|----------------------------------|-----------------------------------------------------------------------|
| `role_to_mesh`            | `dict[Role, Mesh]`                | Maps each role to a JAX device mesh                                   |
| `role_to_logical_axis_rule`| `dict[Role, LogicalRules]` or None| Logical axis rules for mapping logical to physical device axes        |
| `rollout_engine`          | `str` or subtype of `BaseRollout`| Rollout backend engine to use (e.g., "vanilla", "vllm", "sglang_jax") |
| `offload_to_cpu`          | `bool`                           | Whether to offload models to CPU memory between computations          |
| `training_config`         | `RLTrainingConfig`               | Hyperparameters for training and optimization                         |
| `rollout_config`          | `RolloutConfig` or dict          | Rollout generation parameters, can be per-mode                        |

### RLTrainingConfig

Extends PEFT training config with RL-specific batch settings:

| Field                        | Type                                   | Description                                            |
|------------------------------|---------------------------------------|--------------------------------------------------------|
| `actor_optimizer`            | `optax.GradientTransformation`        | Optimizer for the actor model                           |
| `critic_optimizer`           | `optax.GradientTransformation` or None| Optimizer for critic model (PPO)                        |
| `mini_batch_size`            | `int` or None                         | Mini-batch size for optimizer updates                   |
| `train_micro_batch_size`     | `int` or None                         | Micro-batch size for training steps                      |
| `rollout_micro_batch_size`   | `int` or None                         | Micro-batch size for rollout/generation                  |
| `compute_logps_micro_batch_size` | `int` or None                   | Micro-batch size for log probability calculation        |

Gradient accumulation steps are automatically derived:
`gradient_accumulation_steps = mini_batch_size // train_micro_batch_size`

**Sources:** [tunix/rl/rl_cluster.py:81-139](), [tunix/rl/rl_cluster.py:141-182]()

---

## Model Lifecycle Management

### Model Loading and Resharding

`RLCluster._load_model()` is responsible for loading a model or resharding it to a target mesh, supporting three primary cases:

- If the model is already an `nnx.Module` on the target mesh, no reshard is performed.
- If the model is an `nnx.Module` on a different mesh, resharding to the target mesh occurs.
- If the model input is a path (string), loading from checkpoint is planned (not yet implemented).

Data type casting and optional CPU offloading are applied after loading/rescaling.

```mermaid
graph TD
    LoadModel["_load_model(model_or_path, target_mesh)"]
    LoadModel --> CheckType{"Is nnx.Module or str?"}
    CheckType -->|"nnx.Module"| CheckMesh["Is on target mesh?"]
    CheckType -->|"str"| NotImplemented["Raise NotImplementedError"]
    CheckMesh -->|"Yes"| MaybeOffload["Offload if configured"]
    CheckMesh -->|"No"| Reshard["Reshard model to target mesh"]
    Reshard --> CastType["Cast to rollout data_type (if any)"]
    CastType --> MaybeOffload
    MaybeOffload --> ReturnModel["Return loaded model instance"]
```

The resharding uses `reshard.reshard_pytree()` to transfer parameters while preserving parameter partitioning specs and memory location.

**Sources:** [tunix/rl/rl_cluster.py:298-357]()

---

### Backbone Sharing Optimization

When using LoRA fine-tuning adapters, `RLCluster` can share the base backbone weights between the actor and reference models if colocated on the same device mesh, saving memory substantially.

The sharing map is stored in `_backbone_sharing_map` and built during initialization:

- Actor and rollout share backbone if colocated on the same mesh.
- Actor and reference share backbone if LoRA is enabled and colocated.
- Sharing relations are transitively propagated.

```mermaid
graph TB
    InitSharing["_init_backbone_sharing_map()"]
    InitSharing --> ActorRolloutMesh["Actor mesh == Rollout mesh?"]
    ActorRolloutMesh -->|"Yes"| AddActorRollout["Add rollout to actor's sharing list"]
    ActorRolloutMesh -->|"No"| CheckLoRA
    AddActorRollout --> CheckLoRA["Actor is LoRA-enabled?"]
    CheckLoRA -->|"Yes"| ActorRefMesh["Actor mesh == Reference mesh?"]
    CheckLoRA -->|"No"| Done
    ActorRefMesh -->|"Yes"| AddActorRef["Add reference to actor's sharing list"]
    ActorRefMesh -->|"No"| Done
    AddActorRef --> Propagate["Propagate sharing map transitively"]
    Propagate --> Done["Complete backbone sharing map"]
```

`RLCluster._update_models_sharing_weights()` is used to update all models sharing the backbone weights once the actor is updated.

**Note:** LoRA adapter parameters themselves are never shared between models — only the base backbone weights.

**Sources:** [tunix/rl/rl_cluster.py:160-183](), [tunix/rl/utils.py:125-133](), [tunix/rl/rl_cluster.py:540-573]()

---

### CPU Offloading

To reduce GPU/TPU memory pressure, `RLCluster` supports offloading model weights to CPU memory (specifically pinned host memory) between computations.

- Methods `_maybe_load_model_from_cpu()` and `_maybe_offload_model_to_cpu()` handle transfers before and after model usage.
- `_put_model_on_memory_kind()` performs low-level device/host memory relocation.
- Backbone sharing is respected by updating all shared copies together upon transfer.

This feature is controlled by the `offload_to_cpu` flag in `ClusterConfig`.

**Sources:** [tunix/rl/rl_cluster.py:533-586]()

---

## Execution Patterns

`RLCluster` supports flexible deployment topologies that trade off memory and communication costs:

### 1. Colocated

All models run on the **same single mesh**.

- All models fully share the device resource pool.
- Maximum memory use but zero inter-mesh communication.
- Actor, rollout, and reference can share backbones when appropriate.

```mermaid
graph LR
    subgraph "Single Mesh"
      Actor["ACTOR"]
      Reference["REFERENCE"]
      Rollout["ROLLOUT"]
      Critic["CRITIC"]
    end

    Actor -.->|"sharing backbone"| Reference
    Actor -.->|"shared weights"| Rollout
```

### 2. Disaggregated-2

Trainer roles (actor, reference, critic) colocated on one mesh; rollout on a separate mesh.

- Enables asynchronous overlap of training and rollout.
- Rollout can be done on specialized hardware optimized for generation.
- Synchronization between actor and rollout through explicit weight sync.

```mermaid
graph TB
    subgraph TrainerMesh
      Actor["ACTOR"]
      Reference["REFERENCE"]
      Critic["CRITIC"]
    end
    
    subgraph RolloutMesh
      Rollout["ROLLOUT"]
    end
    
    Actor -->|"sync_weights()"| Rollout
```

### 3. Disaggregated-3

Each model role is isolated on a distinct mesh for maximum parallelism.

- Actor and critic meshes separated from reference and rollout.
- Useful when reference model differs in size or sharding requirements.
- Highest communication overhead, but maximum hardware utilization.

```mermaid
graph TB
    subgraph TrainerMesh
      Actor["ACTOR"]
      Critic["CRITIC"]
    end

    subgraph ReferenceMesh
      Reference["REFERENCE"]
    end

    subgraph RolloutMesh
      Rollout["ROLLOUT"]
    end

    Actor -->|"sync_weights()"| Rollout
```

**Sources:** [tunix/rl/rl_cluster.py:266-296](), [tunix/rl/rl_learner.py:106-122]()

---

## Weight Synchronization

The `sync_weights()` method propagates updated actor parameters to the rollout model for generation consistency.

- Applies filters based on LoRA usage to reduce transferred parameters (only `LoRAParam` or full `Param`).
- On non-TPU/GPU backends, JAX transfer guards are enabled to detect unintended host-device synchronization.
- Skips synchronization if actor and rollout share the same weights (colocated without LoRA).

```mermaid
sequenceDiagram
    participant Learner as RLLearner
    participant Cluster as RLCluster
    participant ActorTrainer as actor_trainer
    participant Rollout as rollout
    
    Learner->>Cluster: sync_weights()
    Cluster->>ActorTrainer: get actor model parameters
    ActorTrainer-->>Cluster: parameters (filtered by LoRA or full)
    Cluster->>Rollout: update rollout model parameters
    Rollout->>Rollout: update parameters live
    Cluster->>Learner: confirmation, increment global_steps
```

**Sources:** [tunix/rl/rl_cluster.py:930-952](), [tunix/rl/rl_learner.py:106-112]()

---

## Public API

### Generating Text Through Rollout Model

```python
def generate(
    prompts: list[str] | list[list[dict[str, str]]],
    apply_chat_template: bool = False,
    mode: Mode = Mode.TRAIN,
    micro_batch_size: int | None = None,
) -> base_rollout.RolloutOutput
```

- Applies optional chat templates on prompts.
- Loads rollout model from CPU host memory if offloaded.
- Runs the rollout engine's generate function in micro-batches.
- Returns concatenated outputs.
- Offloads model back to CPU after generation.

### Training Update Calls

```python
def update_actor(
    train_ds: Iterable[Mapping[str, Any]],
    eval_ds: Iterable[Mapping[str, Any]] | None = None,
    skip_jit: bool = False,
) -> dict
```

```python
def update_critic(
    train_ds: Iterable[Mapping[str, Any]],
    eval_ds: Iterable[Mapping[str, Any]] | None = None,
    skip_jit: bool = False,
) -> dict
```

- Manage mesh context and model load/offload.
- Produce updated training results.
- Delegate most work to respective `actor_trainer` and `critic_trainer`.

### Inference API

Methods to compute various per-token or sequence-level quantities:

- `get_ref_per_token_logps`: Compute log probabilities from the frozen reference model.
- `get_old_per_token_logps`: Compute log probabilities from the rollout policy.
- `get_values`: Obtain value function estimates from the critic (PPO only).
- `get_rewards`: Score completions with the reward model.

These methods automatically handle:

- Offloading models to device if needed
- Mesh and logical axis rules context management
- Micro-batching input tokens for memory efficiency

Example synopsis for `get_ref_per_token_logps`:

```python
def get_ref_per_token_logps(
    prompt_tokens, completion_tokens, pad_id, eos_id,
    micro_batch_size=None, completion_mask=None
) -> jax.Array
```

**Sources:** [tunix/rl/rl_cluster.py:732-987]()

---

## Metrics and Performance Management

### Metrics Buffering

`RLCluster` buffers training and evaluation metrics separately using lists of `MetricsBuffer` objects.

- `buffer_metrics()` appends metric snapshots to buffers.
- Metrics are flushed/logged when global training step increments to avoid premature logging.
- `buffer_metrics_async()` supports asynchronous multi-step buffering.

### Performance Tracing

When provided with `perf_config`, `RLCluster` initializes `PerfTracer` instances which trace code execution spans, device placement, and timing.

```python
with self._perf.span("rollout", devices) as span:
    outputs = self.rollout.generate(...)
    span.device_end([output.logits for output in outputs])
```

Traces can be exported for profiling.

### Logical Axis Rules Context Manager

Operations on models that use flax's logical partitioning rules are wrapped in a context manager to install the correct logical axis mappings per role:

```python
with self._get_logical_axis_rules_cm(Role.REFERENCE):
    # Model eval or inference calls
    ...
```

This mechanism ensures the correct sharding annotations and physical mesh mapping during computations.

**Sources:** [tunix/rl/rl_cluster.py:640-730](), [tunix/rl/rl_cluster.py:989-1009]()

---

## Summary

`RLCluster` (aliased as `RLEngine`) delivers a comprehensive, modular system managing all RL training components in Tunix:

- Role-driven model abstractions let multiple models coexist and be scheduled on flexible device meshes.
- Backbone sharing and CPU offloading conserve precious HBM memory.
- Support for several rollout backends enables varied generation strategies.
- Explicit synchronization API separates training updates from rollout usage.
- Extensive use of micro-batching for memory and compute efficiency.
- Rich public APIs expose model generation, inference, training update, and metrics collection.

This architecture enables Tunix RL algorithms like GRPO and PPO to operate at scale across TPU pods or multi-node GPU clusters, providing a clean separation between algorithm logic and distributed model management.

---

# Maps from Natural Language to Code Entities

### RLCluster Architecture Overview

```mermaid
graph LR
    RLCluster["RLCluster / RLEngine<br/> (tunix.rl.rl_cluster.RLEngine)"]
    ActorModel["Actor Model<br/> (actor parameter, nnx.Module or str)"]
    CriticModel["Critic Model<br/> (critic parameter)"]
    ReferenceModel["Reference Model<br/> (reference parameter)"]
    RewardModel["Reward Model<br/> (reward parameter)"]
    RolloutModel["Rollout Model<br/> (rollout_actor field in RLEngine)"]
    MeshMapping["role_to_mesh mapping<br/> (ClusterConfig.role_to_mesh)"]
    BackboneMap["Backbone Sharing Map<br/> (_backbone_sharing_map)"]
    TrainerActor["actor_trainer instance"]
    TrainerCritic["critic_trainer instance"]
    RolloutEngine["rollout attribute: BaseRollout implementation"]
    InferenceWorker["inference_worker attribute<br/> (e.g., InferenceWorker class)"]
    SyncWeights["sync_weights() method"]

    ActorModel --> RLCluster
    CriticModel --> RLCluster
    ReferenceModel --> RLCluster
    RewardModel --> RLCluster
    MeshMapping --> RLCluster
    BackboneMap --> RLCluster
    RolloutModel --> RLCluster

    RLCluster --> TrainerActor
    RLCluster --> TrainerCritic
    RLCluster --> RolloutEngine
    RLCluster --> InferenceWorker

    TrainerActor --> SyncWeights
    SyncWeights --> RolloutModel
```

### Model Roles and Roles-to-Mesh

```mermaid
graph TB
    subgraph "Roles (tunix.rl.datatypes.Role)"
        ACTOR["Role.ACTOR"]
        CRITIC["Role.CRITIC"]
        REFERENCE["Role.REFERENCE"]
        REWARD["Role.REWARD"]
        ROLLOUT["Role.ROLLOUT"]
    end
    subgraph "Cluster Configuration (tunix.rl.configs.ClusterConfig)"
        RoleToMesh["role_to_mesh dict"]
        RolloutEngine["rollout_engine field"]
    end
    ModelLoading["_load_model(...) method in rl_cluster.py"]
    Sharing["_init_backbone_sharing_map()"]
    SyncMethod["sync_weights()"]

    ACTOR --> RoleToMesh
    CRITIC --> RoleToMesh
    REFERENCE --> RoleToMesh
    REWARD --> RoleToMesh
    ROLLOUT --> RoleToMesh

    ClusterConfig --> ModelLoading
    ModelLoading --> Sharing
    Sharing --> SyncMethod
```

---

# References

- [Primary RLCluster implementation](tunix/rl/rl_cluster.py:15-1009)  
- [Utility functions for model checking and weight sharing](tunix/rl/utils.py:94-114)  
- [Unit tests and integration tests](tests/rl/rl_cluster_test.py:42-488)

---

