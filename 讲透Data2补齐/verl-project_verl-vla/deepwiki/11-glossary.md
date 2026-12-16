<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 11 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [src/verl_vla/envs/action_executor.py](src/verl_vla/envs/action_executor.py)
- [src/verl_vla/envs/base.py](src/verl_vla/envs/base.py)
- [src/verl_vla/models/__init__.py](src/verl_vla/models/__init__.py)
- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/models/gr00t_n1d6/trainable_model.py](src/verl_vla/models/gr00t_n1d6/trainable_model.py)
- [src/verl_vla/models/pi0_torch/adapter_config.py](src/verl_vla/models/pi0_torch/adapter_config.py)
- [src/verl_vla/models/pi0_torch/critic/__init__.py](src/verl_vla/models/pi0_torch/critic/__init__.py)
- [src/verl_vla/models/pi0_torch/critic/critic_cnn.py](src/verl_vla/models/pi0_torch/critic/critic_cnn.py)
- [src/verl_vla/models/pi0_torch/trainable_model.py](src/verl_vla/models/pi0_torch/trainable_model.py)
- [src/verl_vla/teleop/__init__.py](src/verl_vla/teleop/__init__.py)
- [src/verl_vla/teleop/config.py](src/verl_vla/teleop/config.py)
- [src/verl_vla/teleop/devices/__init__.py](src/verl_vla/teleop/devices/__init__.py)
- [src/verl_vla/teleop/obs_server/html/index.html](src/verl_vla/teleop/obs_server/html/index.html)
- [src/verl_vla/teleop/obs_server/html/xr_renderer.js](src/verl_vla/teleop/obs_server/html/xr_renderer.js)
- [src/verl_vla/teleop/obs_server/server.py](src/verl_vla/teleop/obs_server/server.py)
- [src/verl_vla/teleop/obs_server/teleop_server.py](src/verl_vla/teleop/obs_server/teleop_server.py)
- [src/verl_vla/teleop/strategies/__init__.py](src/verl_vla/teleop/strategies/__init__.py)
- [src/verl_vla/teleop/strategies/registry.py](src/verl_vla/teleop/strategies/registry.py)
- [src/verl_vla/teleop/strategies/xr_controller_arena.py](src/verl_vla/teleop/strategies/xr_controller_arena.py)
- [src/verl_vla/teleop/teleop_controller.py](src/verl_vla/teleop/teleop_controller.py)
- [src/verl_vla/train_cluster/cluster.py](src/verl_vla/train_cluster/cluster.py)
- [src/verl_vla/trainer/fpo/fpo_ray_trainer.py](src/verl_vla/trainer/fpo/fpo_ray_trainer.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/fsdp/fsdp_utils.py](src/verl_vla/workers/engine/fsdp/fsdp_utils.py)
- [src/verl_vla/workers/engine/fsdp/vla_impl.py](src/verl_vla/workers/engine/fsdp/vla_impl.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workers/env/config.py](src/verl_vla/workers/env/config.py)
- [src/verl_vla/workflows/common/__init__.py](src/verl_vla/workflows/common/__init__.py)
- [src/verl_vla/workflows/common/collection.py](src/verl_vla/workflows/common/collection.py)
- [src/verl_vla/workflows/config/env/env.yaml](src/verl_vla/workflows/config/env/env.yaml)
- [src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml](src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml)
- [src/verl_vla/workflows/config/model/adapter/pi0.yaml](src/verl_vla/workflows/config/model/adapter/pi0.yaml)
- [src/verl_vla/workflows/config/model/hf_model.yaml](src/verl_vla/workflows/config/model/hf_model.yaml)
- [src/verl_vla/workflows/dagger.py](src/verl_vla/workflows/dagger.py)
- [src/verl_vla/workflows/train/recap/collect_data.py](src/verl_vla/workflows/train/recap/collect_data.py)
- [src/verl_vla/workflows/train/recap/compute_return.py](src/verl_vla/workflows/train/recap/compute_return.py)
- [src/verl_vla/workflows/train/recap/config.py](src/verl_vla/workflows/train/recap/config.py)
- [src/verl_vla/workflows/train/recap/train_policy.py](src/verl_vla/workflows/train/recap/train_policy.py)
- [tests/envs/test_action_executor.py](tests/envs/test_action_executor.py)
- [tests/envs/test_base_env_teleop_recording.py](tests/envs/test_base_env_teleop_recording.py)
- [tests/envs/test_recorder_mode.py](tests/envs/test_recorder_mode.py)
- [tests/models/pi0_torch/test_dsrl_cnn_critic.py](tests/models/pi0_torch/test_dsrl_cnn_critic.py)
- [tests/models/test_dsrl_noise_actor.py](tests/models/test_dsrl_noise_actor.py)
- [tests/models/test_lora.py](tests/models/test_lora.py)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific concepts used within the `verl-vla` codebase. It serves as a bridge between high-level robotics/RL terminology and the specific implementations in the source code.

## Core System Entities

### TrainCluster
The central abstraction for managing distributed resources. It organizes workers into functional groups (actor, rollout, environment) regardless of their physical location.
*   **Implementation**: Manages the lifecycle of Ray-based worker groups and provides a unified API for training workflows to interact with distributed components.
*   **Key Methods**: `rollout()`, `train()`, `update_weights()`, `save_checkpoint()`.
*   **Sources**: [src/verl_vla/trainer/sac/sac_ray_trainer.py:27-27](), [README.md:37-44]()

### Workflow
A high-level script or class that defines the sequence of operations for a specific post-training task (e.g., SFT, SAC, RECAP). Workflows orchestrate data movement between the `TrainCluster` and `Trainer`.
*   **Sources**: [README.md:30-35]()

### DataProto
The primary data container used for communication between workers. It encapsulates tensors, non-tensor data (like text strings), and metadata (like global steps).
*   **Implementation**: A specialized data structure for VLA-specific fields such as `obs.image` and `info.success_mask`.
*   **Key Functions**: `dataloader_batch_to_dataproto`, `get_dataproto_from_prefix`, `slice_dataproto_batch`.
*   **Sources**: [src/verl_vla/utils/data.py:17-17](), [src/verl_vla/utils/data.py:114-133](), [src/verl_vla/utils/data.py:136-151]()

## Training & Reinforcement Learning

### ACP (Advantage-Conditioned Prompting)
A technique used in the RECAP workflow where task descriptions are augmented with advantage tags (e.g., "Advantage: positive") to condition the policy on high-reward outcomes during SFT.
*   **Implementation**: Managed by `SFTTrainingWorker._apply_acp_prompt_tags`.
*   **Sources**: [src/verl_vla/workers/engine/sft/training_worker.py:77-95](), [src/verl_vla/workers/config/actor.py:163-175]()

### DSRL (Decoupled Steering Reinforcement Learning)
A method for fine-tuning large VLA models by freezing the base policy and training a lightweight "steering" actor that modifies the initial noise or latent representations.
*   **Implementation**: Defined in `DSRLSteering` and integrated into model adapters like `PI0TrainableModel`.
*   **Sources**: [src/verl_vla/models/pi0_torch/trainable_model.py:34-34](), [src/verl_vla/models/pi0_torch/trainable_model.py:152-159]()

### RLPD (Reinforcement Learning from Prior Data)
A strategy to accelerate RL training by pre-filling the replay buffer with offline demonstration data and sampling a balanced ratio of online and offline transitions.
*   **Implementation**: Handled by `iter_rlpd_replay_prefill_batches` and `SACTrainingWorker._sample_rlpd_batch`.
*   **Sources**: [src/verl_vla/trainer/sac/sac_ray_trainer.py:33-36](), [src/verl_vla/workers/engine/sac/training_worker.py:131-155]()

### SACReplayPool
A task-aware replay buffer that stores transitions for off-policy RL. It maintains separate pools for "positive" (successful) and "negative" (failed) trajectories.
*   **Implementation**: `SACReplayPool` supports per-task sampling and persistence to disk.
*   **Sources**: [src/verl_vla/workers/engine/sac/training_worker.py:30-30](), [src/verl_vla/workers/engine/sac/training_worker.py:65-73]()

### FPO (Flow-Matching Policy Optimization)
A reinforcement learning algorithm for flow-matching policies that applies a clipped PPO-style surrogate objective to the conditional flow matching (CFM) loss.
*   **Implementation**: Managed by `FPOTrainingWorker`.
*   **Sources**: [src/verl_vla/workers/engine/engine_workers.py:35-37](), [src/verl_vla/workers/config/actor.py:177-192]()

## Environment & Interaction

### Action Chunking
The practice of predicting and executing a sequence of $T$ future actions instead of a single step. This is crucial for temporal consistency in VLA models.
*   **Implementation**: `BaseEnv.step` accepts actions of shape `[B, T, D]` and executes them via an `ActionExecutor`.
*   **Sources**: [src/verl_vla/envs/base.py:98-115](), [src/verl_vla/envs/base.py:28-33]()

### TeleopController
Manages the real-time interaction between human input devices and the environment. It handles intervention logic, allowing a human to override policy actions.
*   **Implementation**: Uses `InterventionStrategyBase` to decide when and how to apply human control.
*   **Sources**: [src/verl_vla/teleop/teleop_controller.py:33-67](), [src/verl_vla/teleop/teleop_controller.py:117-124]()

### ActionExecutor
A utility class that manages the execution of action chunks within the environment, supporting both serial and asynchronous execution.
*   **Implementation**: `SerialActionExecutor` and `AsyncActionExecutor`.
*   **Sources**: [src/verl_vla/envs/action_executor.py:28-33](), [src/verl_vla/envs/base.py:94-94]()

## Mapping: Natural Language to Code Entities

### RL Training Pipeline
The following diagram maps RL concepts to the specific classes and functions that implement them in `verl-vla`.

Natural Language Space to Code Entity Space: RL Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Experience Replay"]
        B["Off-policy Update"]
        C["Demonstration Loading"]
        D["Advantage Tagging"]
    end

    subgraph "Code Entity Space"
        A --> E["SACReplayPool"]
        B --> F["SACTrainingWorker.update_sac_critic"]
        C --> G["iter_rlpd_replay_prefill_batches"]
        D --> H["SFTTrainingWorker._apply_acp_prompt_tags"]
    end

    E["SACReplayPool"] --- F
    G --- E
```
**Sources**: [src/verl_vla/workers/engine/sac/training_worker.py:30-30](), [src/verl_vla/trainer/sac/sac_ray_trainer.py:33-36](), [src/verl_vla/workers/engine/sft/training_worker.py:77-95]()

### Environment Loop
The following diagram maps interaction concepts to the specific entities in the environment system.

Natural Language Space to Code Entity Space: Interaction Loop
```mermaid
graph LR
    subgraph "Natural Language Space"
        I["Human Intervention"]
        J["Action Sequence"]
        K["Observation Publishing"]
    end

    subgraph "Code Entity Space"
        I --> L["TeleopController.is_intervening"]
        J --> M["BaseEnv.step (action [B, T, D])"]
        K --> N["TeleopServer.publish_obs"]
    end

    L --- M
    N --- L
```
**Sources**: [src/verl_vla/teleop/teleop_controller.py:111-115](), [src/verl_vla/envs/base.py:98-106](), [src/verl_vla/teleop/teleop_controller.py:93-109]()

## Technical Abbreviations

| Abbreviation | Full Term | Context in verl-vla |
| :--- | :--- | :--- |
| **VLA** | Vision-Language-Action | The class of models handled by the framework (e.g., PI0, ACT, GR00T). |
| **SFT** | Supervised Fine-Tuning | Implemented via `RobRaySFTTrainer` and `SFTTrainingWorker`. |
| **SAC** | Soft Actor-Critic | The primary RL algorithm, implemented in `SACTrainingWorker`. |
| **FSDP** | Fully Sharded Data Parallel | The engine used for distributed model training via `VLAFSDPEngine`. |
| **ESI** | Every Step Interaction | Checkpointing logic that considers interaction steps. |
| **DSRL** | Decoupled Steering RL | Specific steering mechanism for diffusion-based VLAs. |
| **FPO** | Flow-Matching Policy Optimization | RL algorithm for flow-matching models. |

**Sources**: [src/verl_vla/trainer/sac/sac_ray_trainer.py:75-75](), [src/verl_vla/workers/engine/sft/training_worker.py:27-27](), [src/verl_vla/workers/engine/engine_workers.py:40-40](), [src/verl_vla/models/pi0_torch/trainable_model.py:34-34]()