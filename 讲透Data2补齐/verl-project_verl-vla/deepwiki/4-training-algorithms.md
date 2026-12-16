<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 4 Training Algorithms · fetched 2026-11-22 -->

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/entrypoints/train/recap.py](src/verl_vla/entrypoints/train/recap.py)
- [src/verl_vla/entrypoints/train/sft.py](src/verl_vla/entrypoints/train/sft.py)
- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/trainer/fpo/fpo_ray_trainer.py](src/verl_vla/trainer/fpo/fpo_ray_trainer.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/config.py](src/verl_vla/trainer/sft/config.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workflows/config/actor/profiler/default.yaml](src/verl_vla/workflows/config/actor/profiler/default.yaml)
- [src/verl_vla/workflows/config/base/sft.yaml](src/verl_vla/workflows/config/base/sft.yaml)
- [src/verl_vla/workflows/config/train/recap.yaml](src/verl_vla/workflows/config/train/recap.yaml)
- [src/verl_vla/workflows/config/train/recap/train_policy.yaml](src/verl_vla/workflows/config/train/recap/train_policy.yaml)
- [src/verl_vla/workflows/config/train/sft.yaml](src/verl_vla/workflows/config/train/sft.yaml)
- [src/verl_vla/workflows/config/trainer/sft_trainer.yaml](src/verl_vla/workflows/config/trainer/sft_trainer.yaml)
- [src/verl_vla/workflows/train/recap/workflow.py](src/verl_vla/workflows/train/recap/workflow.py)
- [src/verl_vla/workflows/train/sft.py](src/verl_vla/workflows/train/sft.py)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)
- [tests/workflows/test_configs.py](tests/workflows/test_configs.py)
- [tests/workflows/train/recap/test_workflow.py](tests/workflows/train/recap/test_workflow.py)

</details>



This page provides a high-level overview of the four primary training paradigms supported in `verl-vla`: **Supervised Fine-Tuning (SFT)**, **Soft Actor-Critic (SAC)** based Reinforcement Learning, **RECAP** (Iterative Post-Training), and **Flow-Matching Policy Optimization (FPO)**. These algorithms leverage the `TrainCluster` abstraction to scale across distributed resources while maintaining a consistent interface for model updates and data ingestion.

### Algorithm Overview

| Paradigm | Primary Trainer | Key Mechanism | Typical Use Case |
| :--- | :--- | :--- | :--- |
| **SFT** | `RobRaySFTTrainer` | Imitation Learning on offline datasets. | Base model fine-tuning, behavior cloning. |
| **SAC** | `RobRaySACTrainer` | Online/Offline RL with entropy autotuning. | Policy optimization, DSRL steering. |
| **RECAP** | Workflow-driven | Iterative value estimation and policy refinement. | Multi-stage post-training, ACP. |
| **FPO** | `FPORayTrainer` | On-policy Flow-Matching RL with GAE. | Optimizing flow-matching VLAs (PI0, GR00T). |

## Supervised Fine-Tuning (SFT)

The SFT paradigm is implemented via the `RobRaySFTTrainer`, which extends the base `RayPPOTrainer` from the `verl` core but simplifies it for actor-only updates [src/verl_vla/trainer/sft/sft_ray_trainer.py:38-58](). It uses a `LeRobot` compatible dataloader pipeline to stream robotic demonstration data into the `TrainCluster` [src/verl_vla/trainer/sft/sft_ray_trainer.py:54-58]().

Key features include:
*   **Asynchronous Updates**: The trainer submits updates to the `SFTTrainingWorker` and can prefetch the next batch while the current update is processing [src/verl_vla/trainer/sft/sft_ray_trainer.py:113-135]().
*   **Stateful Resumption**: It supports saving and restoring `StatefulDataLoader` progress, ensuring that training resumes exactly where it left off in the dataset [src/verl_vla/trainer/sft/sft_ray_trainer.py:61-76]().
*   **EMA Support**: The `SFTTrainingWorker` maintains an Exponential Moving Average (EMA) of the actor parameters to improve training stability [src/verl_vla/workers/engine/sft/training_worker.py:33-36]().

For details on the training loop and dataloader configuration, see **[Supervised Fine-Tuning (SFT)](#4.1)**.

**Sources:**
* `[src/verl_vla/trainer/sft/sft_ray_trainer.py:38-166]()`
* `[src/verl_vla/workers/engine/sft/training_worker.py:27-149]()`
* `[src/verl_vla/trainer/sft/config.py:23-39]()`

## Soft Actor-Critic (SAC) and TD3+BC

`RobRaySACTrainer` manages the lifecycle of Reinforcement Learning runs, supporting both online interaction and offline regularization (TD3+BC). The trainer coordinates between rollout workers and the `SACTrainingWorker`, which manages critic/actor updates and the `SACReplayPool` [src/verl_vla/workers/engine/sac/training_worker.py:37-74]().

### Data Flow for SAC Updates

The following diagram illustrates how raw environment transitions are processed into training-ready `DataProto` objects for the SAC workers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Step"]
        B["Episode Completion"]
        C["Transition Masking"]
    end

    subgraph "Code Entity Space"
        A --> E1["DataProto (next.terminated, next.reward)"]
        E1 --> E2["prepare_sac_actor_input"]
        E2 --> E3["_build_sac_transition_masks"]
        E3 --> E4["flatten_trajectories"]
        E4 --> E5["add_transition_prefixes"]
        E5 --> F["SACTrainingWorker._add_data_to_replay_pool"]
        F --> G["SACReplayPool.add_batch"]
    end

    style E2 stroke-dasharray: 5 5
    style E5 stroke-dasharray: 5 5
```
*Sources: [src/verl_vla/trainer/sac/sac_ray_trainer.py:42-72](), [src/verl_vla/utils/data.py:37-59](), [src/verl_vla/workers/engine/sac/training_worker.py:114-123]()*

Key features include:
*   **RLPD Prefilling**: Supports Reinforcement Learning from Prior Data (RLPD) by pre-loading replay pools with offline demonstrations via `iter_rlpd_replay_prefill_batches` [src/verl_vla/trainer/sac/sac_ray_trainer.py:114-131]().
*   **Regularization**: Implements Conservative Q-Learning (CQL) and TD3+BC to handle distribution shift during offline or mixed training [src/verl_vla/workers/engine/sac/training_worker.py:104-110]().
*   **Actor-Critic Interface**: Models must implement the `SupportSACTraining` contract, providing methods like `sac_forward_actor` and `sac_forward_critic` [src/verl_vla/models/base.py:32-157]().

For details on the critic architectures and replay pool management, see **[Soft Actor-Critic (SAC) and TD3+BC](#4.2)**.

**Sources:**
* `[src/verl_vla/trainer/sac/sac_ray_trainer.py:75-173]()`
* `[src/verl_vla/workers/engine/sac/training_worker.py:37-158]()`
* `[src/verl_vla/models/base.py:32-157]()`

## RECAP: Iterative Post-Training

RECAP is a multi-stage workflow that iteratively improves a VLA policy by estimating the value of states and conditioning the policy on high-advantage outcomes using Advantage-Conditioned Prompting (ACP) [src/verl_vla/workflows/config/train/recap/train_policy.yaml:77-81]().

### RECAP Iteration Cycle

The RECAP workflow orchestrates several distinct stages, alternating between data collection, value model training, and policy refinement.

```mermaid
sequenceDiagram
    participant W as Workflow Manager
    participant C as TrainCluster (Env)
    participant S as RobRaySFTTrainer
    
    rect rgb(240, 240, 240)
    Note over W, S: Iteration N
    W->>C: eval_recap_policy (Stage 1)
    W->>C: collect_recap_env_data (Stage 2)
    W->>W: compute_return (Stage 3)
    W->>S: train_recap_value_model (Stage 4)
    W->>C: infer_recap_values (Stage 5)
    W->>S: train_recap_policy (Stage 6)
    end
```
*Sources: [src/verl_vla/workflows/config/train/recap/train_policy.yaml:15-106](), [src/verl_vla/workers/engine/sft/training_worker.py:77-95]()*

Key features include:
*   **ACP Conditioning**: The `SFTTrainingWorker` applies prompt tags (e.g., "Advantage: positive") to the task description based on the advantage indicator in the dataset [src/verl_vla/workers/engine/sft/training_worker.py:77-95]().
*   **Configurable Stages**: The workflow uses Hydra composition to define settings for each stage, such as `train_policy.yaml` [src/verl_vla/workflows/config/train/recap/train_policy.yaml:1-106]().

For details on the ACP prompt tagging and the value critic architecture, see **[RECAP: Iterative Post-Training](#4.3)**.

**Sources:**
* `[src/verl_vla/workflows/config/train/recap/train_policy.yaml:1-106]()`
* `[src/verl_vla/workers/engine/sft/training_worker.py:77-95]()`

## Flow-Matching Policy Optimization (FPO)

FPO is a specialized RL algorithm for Flow-Matching policies. It uses the `FPORayTrainer` to implement an on-policy loop that applies a PPO-style surrogate objective to Conditional Flow Matching (CFM) losses.

Key features include:
*   **GAE for Flow-Matching**: Computes Generalized Advantage Estimation specifically for flow-matching policies, often using a Semi-Markov GAE approach.
*   **Value Head Optimization**: Optimizes a state-value head using the `FPOValueConfig` settings [src/verl_vla/workers/config/actor.py:177-183]().
*   **Model Contract**: Requires the model to implement `SupportFPOTraining`, including `fpo_cfm_loss` and `fpo_forward_value` [src/verl_vla/models/base.py:159-181]().

For details on the FPO training loop and KV-cache prefix reuse, see **[Flow-Matching Policy Optimization (FPO)](#4.5)**.

**Sources:**
* `[src/verl_vla/models/base.py:159-181]()`
* `[src/verl_vla/workers/config/actor.py:177-193]()`

## Data Infrastructure

All algorithms rely on a shared data infrastructure for environment-to-training transitions.

*   **DataProto**: The primary data contract for exchanging tensors and non-tensors between workers [src/verl_vla/utils/data.py:114-133]().
*   **Trajectory Counting**: `update_progress_trajectory_counts` tracks rising edges of `done` signals to count completed episodes across distributed environment lanes [src/verl_vla/utils/data.py:62-113]().
*   **Transition Pipeline**: Functions like `flatten_trajectories` and `add_transition_prefixes` ensure that temporal data is correctly formatted for sequence-based VLA models [src/verl_vla/trainer/sac/sac_ray_trainer.py:72]().

For details on the dual-pool sampling and dataset persistence, see **[Data Infrastructure: Replay Pools and Dataloaders](#4.4)**.

**Sources:**
* `[src/verl_vla/utils/data.py:62-151]()`
* `[src/verl_vla/trainer/sac/sac_ray_trainer.py:42-72]()`

---

