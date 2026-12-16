<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 3 System Architecture · fetched 2026-11-26 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/actor_group.py](slime/ray/actor_group.py)
- [slime/ray/placement_group.py](slime/ray/placement_group.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/ray/train_actor.py](slime/ray/train_actor.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the `slime` framework's system architecture, describing the major components, resource management strategies, and training loop orchestration. This is a parent page focusing on the big picture. For detailed technical information, refer to the child pages:
- For module breakdown and data movement, see [Core Components and Data Flow](#3.1) [train.py:13-101]().
- For Ray placement groups, GPU scheduling, and actor allocation, see [Ray Orchestration and Resource Management](#3.2) [slime/ray/placement_group.py:123-154]().
- For synchronous/asynchronous execution and weight synchronization, see [Training Loop Execution](#3.3) [train.py:47-101]().

Sources: [train.py:13-101](), [slime/ray/placement_group.py:123-154](), [slime/ray/actor_group.py:16-147]()

## Overview

Slime orchestrates distributed reinforcement learning training through three primary subsystems coordinated by Ray [train.py:3-8](), [slime/ray/placement_group.py:123-154]():

1. **Training Backend (Megatron)**: Responsible for the main training process encapsulated in `RayTrainGroup` and `MegatronTrainRayActor`, which reads data from the Data Buffer and synchronizes parameters to the rollout module after training [train.py:16-25](), [slime/ray/actor_group.py:16-134](), [slime/backends/megatron_utils/actor.py:63-71]().
2. **Rollout Backend (SGLang + Router)**: Generates new data via `RolloutManager` and `SGLangEngine` instances and stores it in the data buffer [train.py:51](), [slime/ray/rollout.py:36-86](), [slime/backends/sglang_utils/sglang_engine.py:113-182]().
3. **Data Buffer**: A bridge module that manages prompt initialization, custom data, and rollout generation methods [train.py:51]().

Sources: [train.py:13-71](), [slime/ray/placement_group.py:123-154](), [slime/ray/actor_group.py:16-134](), [slime/ray/rollout.py:36-86]()

## Core Components and Data Flow

The slime framework couples Megatron training actors and SGLang rollout engines through an explicit dataflow managed by the orchestration logic in `train()` [train.py:13-101](). The system initializes placement groups, sets up rollout managers, and coordinates asynchronous training steps [train.py:103-128]().

Title: System Component Map
```mermaid
graph TB
    subgraph "Orchestration"
        TRAIN["\"train(args, pgs, rollout_manager) (train.py:13)\""]
    end
    
    subgraph "Ray Infrastructure"
        PG["\"create_placement_groups(args) (slime/ray/placement_group.py:123)\""]
        ROLLMGR["\"RolloutManager (slime/ray/rollout.py:36)\""]
        TRAINGROUP["\"RayTrainGroup (slime/ray/actor_group.py:16)\""]
    end
    
    subgraph "Training Backend"
        TRAINACTOR["\"MegatronTrainRayActor (slime/backends/megatron_utils/actor.py:63)\""]
        BASEACTOR["\"TrainRayActor (slime/ray/train_actor.py:25)\""]
        ACTORGROUP["\"create_training_models(args, pgs, rollout_manager) (slime/ray/placement_group.py:180)\""]
    end
    
    subgraph "Rollout Backend"
        ENGINE["\"SGLangEngine (slime/backends/sglang_utils/sglang_engine.py:113)\""]
    end
    
    TRAIN --> PG
    PG --> ROLLMGR
    PG --> TRAINGROUP
    TRAINGROUP --> ACTORGROUP
    ACTORGROUP --> TRAINACTOR
    TRAINACTOR --|> BASEACTOR
    
    ROLLMGR --> ENGINE
```
Sources: [train.py:13-128](), [slime/ray/placement_group.py:110-180](), [slime/ray/actor_group.py:16-134](), [slime/ray/train_actor.py:25-72](), [slime/ray/rollout.py:36-86](), [slime/backends/sglang_utils/sglang_engine.py:113-182]()

For detailed descriptions of the training, rollout, and data buffer modules, see [Core Components and Data Flow](#3.1).

## Ray Orchestration and Resource Management

Slime relies on Ray placement groups (`create_placement_groups`) to reserve and isolate GPU hardware bundles across nodes [slime/ray/placement_group.py:45-100](). Depending on configuration flags like `--colocate` or `--rollout-external`, the placement group layout accommodates either shared GPU pools or segregated actor/rollout pools [slime/ray/placement_group.py:103-121](). The `RayTrainGroup` class manages the allocation and lifecycle of Ray actors, ensuring proper GPU assignment and environment variable setup for distributed training [slime/ray/actor_group.py:35-147]().

Title: Placement Group Layout and Actor Allocation
```mermaid
sequenceDiagram
    participant Main as "\"train() (train.py:13)\""
    participant PG as "\"_get_placement_group_layout (slime/ray/placement_group.py:103)\""
    participant RM as "\"create_rollout_manager (slime/ray/placement_group.py:110)\""
    participant AG as "\"RayTrainGroup (slime/ray/actor_group.py:16)\""
    participant Actor as "\"MegatronTrainRayActor (slime/backends/megatron_utils/actor.py:63)\""
    
    Main->>PG: "_get_placement_group_layout(args)"
    PG-->>Main: "num_gpus, rollout_offset"
    Main->>PG: "create_placement_groups(args)"
    PG-->>Main: "pgs dict"
    Main->>RM: "create_rollout_manager(args)"
    Main->>AG: "create_training_models(args, pgs, rollout_manager)"
    AG->>Actor: "init(args, role)"
```
Sources: [train.py:13-16](), [slime/ray/placement_group.py:103-154](), [slime/ray/actor_group.py:16-147](), [slime/backends/megatron_utils/actor.py:63-71]()

For deep dives into actor allocation, GPU memory management, and placement strategies, see [Ray Orchestration and Resource Management](#3.2).

## Training Loop Execution

The training orchestrator executes a rollout-train cycle within `train()` [train.py:47-101](). In synchronous mode, generation and training alternate strictly [train.py:51-67](). The `rollout_manager.generate.remote(rollout_id)` call initiates data generation, and the resulting `rollout_data_ref` is passed to `actor_model.async_train()` for training [train.py:51-63](). After training, `actor_model.update_weights()` synchronizes updated parameters back to the rollout workers [train.py:90]().

Title: Rollout-Train Cycle
```mermaid
graph LR
    GEN["\"rollout_manager.generate.remote() (train.py:51)\""]
    BUF["\"rollout_data_ref (train.py:51)\""]
    TRAIN["\"actor_model.async_train() (train.py:63)\""]
    SYNC["\"actor_model.update_weights() (train.py:90)\""]
    ACTOR["\"MegatronTrainRayActor.train() (slime/backends/megatron_utils/actor.py)\""]
    
    GEN --> BUF
    BUF --> TRAIN
    TRAIN --> ACTOR
    ACTOR --> SYNC
    SYNC -.-> GEN
```
Sources: [train.py:47-101](), [slime/ray/actor_group.py:148-156](), [slime/backends/megatron_utils/actor.py:63-71]()

For complete details on synchronous and asynchronous loops, rollout-train cycles, and weight synchronization mechanisms, see [Training Loop Execution](#3.3).

---

