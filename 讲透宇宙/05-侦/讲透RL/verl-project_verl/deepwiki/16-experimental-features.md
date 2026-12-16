<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 16 Experimental Features · fetched 2026-11-13 -->

# Experimental Features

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



This wiki page documents experimental and advanced features in `verl` that are currently under active development and have not yet been promoted to the stable API. As a parent page, it provides a high-level architectural overview of these capabilities—such as separated trainer/rollout architectures, generative reward loops, and asynchronous streaming training pipelines—and links to dedicated child pages for deep technical specifications.

Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:54-60]()

## Separation Architecture

The `verl/experimental/separation` module introduces a decoupled architecture for `RayPPOTrainer`, `engine_workers`, and utilities for disaggregated execution. This design replaces the retired VLA recipe, though a simulation-environment test remains. The core idea is to separate the concerns of training and rollout, allowing for more flexible resource allocation and asynchronous operations. The `SeparateRayPPOTrainer` [verl/experimental/separation/ray_trainer.py:52-57]() serves as base for trainers in resource-separated scenarios. The `DetachActorWorker` [verl/experimental/separation/engine_workers.py:36-45]() extends `ActorRolloutRefWorker` to support detaching and restoring the actor model, which is crucial for efficient resource management and checkpointing. This worker supports strategies like FSDP, FSDP2, VeOmni, Megatron, and TorchTitan for saving and restoring models to and from CPU memory [verl/experimental/separation/engine_workers.py:73-124]().

For details, see [Separation Architecture](#16.1).

**Diagram: Separation Architecture Overview**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TrainingLogic"] --> B["RolloutGeneration"]
        B --> C["RewardEvaluation"]
    end

    subgraph "CodeEntitySpace"
        A_code["SeparateRayPPOTrainer"] --> B_code["DetachActorWorker"]
        B_code --> C_code["TrainingWorker"]
    end
```
Sources: [verl/experimental/separation/ray_trainer.py:52-57](), [verl/experimental/separation/engine_workers.py:36-45](), [verl/experimental/separation/engine_workers.py:73-124]()

## Reward Loop and Generative Reward Models

The experimental reward system extends standard scalar reward computation by supporting generative reward models (`GenRM`) and discriminative reward models (`DisRM`). It facilitates distributed reward evaluation via dedicated workers and incorporates rate-limiting routers (`reward_router_address`) and the `RewardModelManager` to manage model replicas across cluster resources. The `FullyAsyncTrainer` [verl/experimental/fully_async_policy/fully_async_trainer.py:82-83]() checks if a reward model is needed.

For details, see [Reward Loop and Generative Reward Models](#16.2).

**Diagram: Reward Loop Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GeneratedResponse"] --> B["RewardRouter"]
    end

    subgraph "CodeEntitySpace"
        B_code["MessageQueueClient"] -- "dispatch" --> C_code["RewardModelManager"]
        C_code -- "forward" --> D_code["TrainingWorker"]
        D_code -- "score" --> E_code["FullyAsyncTrainer"]
    end
```
Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:82-83](), [verl/experimental/separation/ray_trainer.py:116-116]()

## Transfer Queue and Streaming Training

The Transfer Queue mechanism powers a fully asynchronous training pipeline by decoupling rollout workers from training execution. Instead of synchronizing batch-by-batch, `FullyAsyncRollouter` [verl/experimental/fully_async_policy/fully_async_rollouter.py:53-56]() generates rollout trajectories and pushes them into a `MessageQueue` [verl/experimental/fully_async_policy/fully_async_main.py:98-98](), while `FullyAsyncTrainer` [verl/experimental/fully_async_policy/fully_async_trainer.py:54-60]() retrieves them asynchronously via `MessageQueueClient` [verl/experimental/fully_async_policy/fully_async_main.py:99-99](). Parameter synchronization is managed via the `CheckpointEngineManager` [verl/experimental/separation/ray_trainer.py:127-130](). The `RolloutSample` dataclass [verl/experimental/fully_async_policy/detach_utils.py:28-40]() encapsulates the original batch information, sample ID, epoch, and rollout status for each sample.

For details, see [Transfer Queue and Streaming Training](#16.3).

**Diagram: Transfer Queue Dataflow**
```mermaid
graph LR
    subgraph "RolloutSpace"
        A["FullyAsyncRollouter"] -- "RolloutSample" --> B["MessageQueue"]
        A -- "load_checkpoint" --> C["CheckpointEngineManager"]
    end

    subgraph "TrainingSpace"
        B -- "MessageQueueClient.fetch" --> D["FullyAsyncTrainer"]
        D -- "_fit_update_weights" --> C
    end
```
Sources: [verl/experimental/fully_async_policy/fully_async_main.py:97-103](), [verl/experimental/fully_async_policy/fully_async_trainer.py:54-60](), [verl/experimental/fully_async_policy/detach_utils.py:28-40](), [verl/experimental/fully_async_policy/fully_async_rollouter.py:53-56](), [verl/experimental/fully_async_policy/fully_async_main.py:98-98](), [verl/experimental/fully_async_policy/fully_async_main.py:99-99](), [verl/experimental/separation/ray_trainer.py:127-130]()

## Trainer Separation and One-Step Off-Policy

Beyond standard PPO trainers, `verl` provides specialized classes for resource-separated training topologies:
*   **`SeparateRayPPOTrainer`**: This base class [verl/experimental/separation/ray_trainer.py:52-57]() extends `RayPPOTrainer` to support resource-separated scenarios, including fully asynchronous policy training and one-step off-policy training. It manages initialization and fitting for Ray trainers in decoupled environments.
*   **`OneStepOffRayTrainer`**: This trainer [verl/experimental/one_step_off_policy/ray_trainer.py:49-50]() enables one-step off-policy training by consuming trajectories generated from slightly older policy weights, running on the driver process on a single CPU/GPU node [verl/experimental/one_step_off_policy/ray_trainer.py:65-66](). The `OneStepTaskRunner` [verl/experimental/one_step_off_policy/main_ppo.py:34-35]() orchestrates its execution.
*   **`FullyAsyncTrainer`**: This class [verl/experimental/fully_async_policy/fully_async_trainer.py:54-60]() handles fully asynchronous optimization loops, obtaining samples from a `MessageQueue` for training based on an improved implementation of `OneStepOffRayTrainer` [verl/experimental/fully_async_policy/fully_async_trainer.py:58-60](). The `FullyAsyncTaskRunner` [verl/experimental/fully_async_policy/fully_async_main.py:36-37]() executes these tasks.

Sources: [verl/experimental/separation/ray_trainer.py:52-57](), [verl/experimental/one_step_off_policy/ray_trainer.py:49-50](), [verl/experimental/fully_async_policy/fully_async_trainer.py:54-60](), [verl/experimental/one_step_off_policy/ray_trainer.py:65-66](), [verl/experimental/one_step_off_policy/main_ppo.py:34-35](), [verl/experimental/fully_async_policy/fully_async_main.py:36-37]()

---

