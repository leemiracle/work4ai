<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · extra page One-Step Off-Policy Training · fetched 2026-11-19 -->

# One-Step Off-Policy Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/experimental/fully_async_policy/detach_utils.py](verl/experimental/fully_async_policy/detach_utils.py)
- [verl/experimental/fully_async_policy/fully_async_main.py](verl/experimental/fully_async_policy/fully_async_main.py)
- [verl/experimental/fully_async_policy/fully_async_rollouter.py](verl/experimental/fully_async_policy/fully_async_rollouter.py)
- [verl/experimental/fully_async_policy/fully_async_trainer.py](verl/experimental/fully_async_policy/fully_async_trainer.py)
- [verl/experimental/one_step_off_policy/main_ppo.py](verl/experimental/one_step_off_policy/main_ppo.py)
- [verl/experimental/one_step_off_policy/ray_trainer.py](verl/experimental/one_step_off_policy/ray_trainer.py)
- [verl/experimental/separation/engine_workers.py](verl/experimental/separation/engine_workers.py)
- [verl/experimental/separation/ray_trainer.py](verl/experimental/separation/ray_trainer.py)
- [verl/experimental/separation/utils.py](verl/experimental/separation/utils.py)
- [verl/trainer/ppo/utils.py](verl/trainer/ppo/utils.py)

</details>



One-step off-policy training is an advanced asynchronous training mode in `verl` designed to parallelize the generation (rollout) and training phases [verl/experimental/one_step_off_policy/ray_trainer.py:49-51](). By decoupling these two stages into separate resource pools, the system can compute gradients for iteration $N$ while simultaneously generating samples for iteration $N+1$, effectively hiding the latency of long-tail response generation and synchronization overhead [verl/experimental/one_step_off_policy/ray_trainer.py:49-51]().

---

## 1. System Architecture

The one-step off-policy system is built upon the `SeparateRayPPOTrainer` base class, which provides the infrastructure for resource-separated RL pipelines [verl/experimental/separation/ray_trainer.py:52-58]().

### Core Components
*   `OneStepOffRayTrainer`: The main controller defined in `verl/experimental/one_step_off_policy/ray_trainer.py` that orchestrates the training loop [verl/experimental/one_step_off_policy/ray_trainer.py:49-51](). It explicitly disables `hybrid_engine` to ensure that actor and rollout workers do not share GPU resources [verl/experimental/one_step_off_policy/ray_trainer.py:87-92]().
*   `DetachActorWorker`: A worker class defined in `verl/experimental/separation/engine_workers.py` that extends `ActorRolloutRefWorker` to support saving model states to CPU memory and restoring them, optimizing resource management [verl/experimental/separation/engine_workers.py:36-43]().
*   `LLMServerManager`: Interfaces with generation replicas to handle asynchronous inference using policy parameters from previous iterations [verl/experimental/one_step_off_policy/ray_trainer.py:46-47]().
*   `ResourcePoolManager`: Manages Ray resource pools, creating a dedicated `trainer_pool` for `Role.Actor`, `Role.Critic`, and `Role.RefPolicy` [verl/experimental/separation/utils.py:38-48]().

### Entity Association Diagram
This diagram maps the one-step off-policy components to their specific code entities and describes their interaction.

Title: "OneStepOffPolicyEntityMap"
```mermaid
graph TD
    subgraph "OrchestratorLayer"
        A["OneStepOffRayTrainer"] -->|"init_workers()"| B["RayWorkerGroup"]
        A -->|"_init_async_rollout_manager()"| C["LLMServerManager"]
        A -->|"create_resource_pool_manager()"| G["ResourcePoolManager"]
    end

    subgraph "WorkerExecution"
        B -->|"forward_backward()"| D["DetachActorWorker"]
        C -->|"generate_sequences()"| E["RolloutReplica"]
        G -->|"get_resource_pool(Role.Actor)"| H["RayResourcePool"]
    end

    subgraph "SyncLayer"
        D -->|"save_model_to_cpu()"| F["CheckpointEngineManager"]
        F -->|"broadcast_weights()"| C
    end
```
Sources: [verl/experimental/one_step_off_policy/ray_trainer.py:49-102](), [verl/experimental/separation/ray_trainer.py:105-131](), [verl/experimental/separation/utils.py:72-95](), [verl/experimental/separation/engine_workers.py:36-43]()

---

## 2. Implementation and Data Flow

The primary characteristic of one-step off-policy training is the single-step lag between parameter updates and sample generation.

### Key Implementation Details
*   **Resource Separation**: The trainer identifies and separates worker classes for `Role.Actor` and removes `Role.Rollout` from the local mapping, delegating rollout management to external servers [verl/experimental/one_step_off_policy/ray_trainer.py:90-92](). The `create_role_worker_mapping` function assigns `DetachActorWorker` to `Role.Actor` and `Role.RefPolicy` [verl/experimental/separation/utils.py:87-93]().
*   **Model Initialization**: Models for the Actor, Critic, Reference Policy, and Reward Model are initialized on their respective worker groups independently via `_init_models()` [verl/experimental/one_step_off_policy/ray_trainer.py:151-164]().
*   **Off-Policy Mechanism**: While the Trainer updates parameters using a batch of data, the Rollouter generates the next batch using the outdated parameter version. This produces a "one-step off-policy" dynamic where training samples lag by exactly one iteration.
*   **CPU Model Caching**: `DetachActorWorker` implements CPU checkpointing hooks via `save_model_to_cpu` and `restore_model_from_cpu` to manage parameter versions during asynchronous execution [verl/experimental/separation/engine_workers.py:138-166]().

Sources: [verl/experimental/one_step_off_policy/ray_trainer.py:151-175](), [verl/experimental/separation/ray_trainer.py:52-58](), [verl/experimental/separation/engine_workers.py:138-166]()

### Data Flow Diagram
This sequence diagram illustrates how generation and training are overlapped in time.

Title: "OneStepOffPolicyExecutionFlow"
```mermaid
sequenceDiagram
    participant T as "OneStepOffRayTrainer"
    participant A as "DetachActorWorker"
    participant R as "LLMServerManager"
    participant S as "CheckpointEngineManager"

    Note over T, R: "Iteration N"
    par "Training on Batch N-1"
        T->>A: "training_step()"
        A->>A: "optimizer_step()"
    and "Generation for Batch N"
        R->>R: "generate_sequences()"
    end
    
    T->>S: "checkpoint_manager.update_weights(global_steps=N)"
    S-->>R: "NCCL Weight Sync (Version N)"
    
    Note over T, R: "Iteration N+1"
    par "Training on Batch N"
        T->>A: "training_step(Batch N)"
    and "Generation for Batch N+1"
        R->>R: "generate_sequences(Version N)"
    end
```
Sources: [verl/experimental/one_step_off_policy/ray_trainer.py:151-175](), [verl/experimental/separation/ray_trainer.py:52-58]()

---

## 3. Parameter Synchronization and NCCL Integration

To maintain training stability without blocking the rollout pipeline, weights must be synchronized from the Trainer to the Rollouter efficiently.

*   **Synchronization Backend**: The system utilizes `CheckpointEngineManager`, which supports high-performance backends like `nccl`, `hccl`, or `nixl` to broadcast parameters from training ranks to inference replicas [verl/experimental/separation/ray_trainer.py:120-131](). The `CheckpointEngineConfig` specifies the backend via configuration [verl/experimental/fully_async_policy/fully_async_trainer.py:143]().
*   **Version Management**: Each set of parameters is tagged with a version number (`global_steps`). The trainer calls `checkpoint_manager.update_weights(global_steps=global_steps)` to push updates, and the rollout replicas receive these updates [verl/experimental/fully_async_policy/fully_async_trainer.py:143]().
*   **Worker Detaching**: By leveraging `DetachActorWorker`, the system snapshots parameter states to CPU memory when necessary, freeing up GPU memory headroom during complex multi-stage asynchronous workflows [verl/experimental/separation/engine_workers.py:138-166]().

Sources: [verl/experimental/separation/ray_trainer.py:105-131](), [verl/experimental/fully_async_policy/fully_async_trainer.py:143](), [verl/experimental/separation/engine_workers.py:138-166]()

---

## 4. Configuration Guidelines

One-step off-policy training requires specific configuration parameters in Hydra YAML files to ensure proper resource partitioning and backend selection.

### Essential Parameters

| Parameter Path | Description | Code Reference |
| :--- | :--- | :--- |
| `actor_rollout_ref.hybrid_engine` | Must be set to `False` to enforce separate resource pools. | [verl/experimental/one_step_off_policy/ray_trainer.py:87-89]() |
| `actor_rollout_ref.rollout.checkpoint_engine.backend` | Specifies the weight synchronization backend (e.g., `nccl`). | [verl/experimental/fully_async_policy/fully_async_trainer.py:143]() |
| `trainer.nnodes`, `trainer.n_gpus_per_node` | Define the resources for the trainer pool. | [verl/experimental/separation/utils.py:39-40]() |
| `rollout.nnodes`, `rollout.n_gpus_per_node` | Define the resources for the rollout pool. These are copied to `actor_rollout_ref.rollout` in `main` [verl/experimental/one_step_off_policy/main_ppo.py:121-122](). | [verl/experimental/one_step_off_policy/main_ppo.py:121-122]() |

### Launching Guidelines
One-step off-policy trainers are typically initialized via dedicated entry points like `verl/experimental/one_step_off_policy/main_ppo.py`. This script configures Ray resource pools using `create_resource_pool_manager`, establishes worker mappings using `create_role_worker_mapping`, and instantiates `OneStepOffRayTrainer` [verl/experimental/one_step_off_policy/main_ppo.py:72-102](). The `OneStepTaskRunner` class orchestrates the setup and execution of the training loop [verl/experimental/one_step_off_policy/main_ppo.py:34-35]().

Sources: [verl/experimental/one_step_off_policy/ray_trainer.py:49-102](), [verl/experimental/one_step_off_policy/main_ppo.py:34-107](), [verl/experimental/separation/utils.py:38-48]()

---

