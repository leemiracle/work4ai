<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/data_collection/collect_data.py](deploy/data_collection/collect_data.py)
- [deploy/data_collection/collect_inference_data.py](deploy/data_collection/collect_inference_data.py)
- [deploy/packages/openpi-client/src/openpi_client/image_tools.py](deploy/packages/openpi-client/src/openpi_client/image_tools.py)
- [deploy/piper_deploy.py](deploy/piper_deploy.py)
- [dynamics/dynamics_model/models/action_patches/patches.py](dynamics/dynamics_model/models/action_patches/patches.py)
- [dynamics/dynamics_model/models/ltx_models/action_encoder_control.py](dynamics/dynamics_model/models/ltx_models/action_encoder_control.py)
- [dynamics/dynamics_model/models/pipeline/custom_pipeline.py](dynamics/dynamics_model/models/pipeline/custom_pipeline.py)
- [dynamics/dynamics_model/utils/data_utils.py](dynamics/dynamics_model/utils/data_utils.py)
- [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/dataset.py](policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/dataset.py)
- [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py](policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py](policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py)
- [policy_and_value/policy_online/rlinf/algorithms/advantages.py](policy_and_value/policy_online/rlinf/algorithms/advantages.py)
- [policy_and_value/policy_online/rlinf/algorithms/registry.py](policy_and_value/policy_online/rlinf/algorithms/registry.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/fsdp_model_manager.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/fsdp_model_manager.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/base.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/base.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/checkpoint.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/checkpoint.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp2.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp2.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py](policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py)
- [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py](policy_and_value/policy_online/rlinf/scheduler/channel/channel.py)
- [policy_and_value/policy_online/rlinf/scheduler/channel/channel_worker.py](policy_and_value/policy_online/rlinf/scheduler/channel/channel_worker.py)
- [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py](policy_and_value/policy_online/rlinf/scheduler/worker/worker.py)
- [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py](policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py)
- [policy_and_value/policy_online/rlinf/utils/distributed.py](policy_and_value/policy_online/rlinf/utils/distributed.py)
- [policy_and_value/policy_online/rlinf/utils/initialize.py](policy_and_value/policy_online/rlinf/utils/initialize.py)
- [policy_and_value/policy_online/rlinf/utils/metric_utils.py](policy_and_value/policy_online/rlinf/utils/metric_utils.py)
- [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py)
- [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/utils.py](policy_and_value/policy_online/rlinf/workers/rollout/utils.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py)

</details>



This page provides definitions and technical details for core terms, architectural components, and domain concepts within the RISE codebase. It serves as a reference for understanding how high-level robotic and reinforcement learning (RL) concepts are mapped to specific code entities.

## Core Domain Concepts

### Action Chunking
A technique where the policy predicts a sequence of future actions (a "chunk") instead of a single step. This improves temporal consistency and handles multi-modal action distributions.
*   **Implementation**: Controlled by `action_chunk` in `OpenPi0Config` [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:97-97]().
*   **Management**: Handled during deployment by the `StreamActionBuffer` which integrates new chunks into a continuous execution stream [deploy/piper_deploy.py:126-132]().

### Vision-Language-Action (VLA) Model
A multimodal model that takes images (vision) and text prompts (language) to produce robot control signals (action).
*   **Primary Model**: `PI0Pytorch` [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py:28-28]().
*   **RL Variant**: `OpenPi0ForRLActionPrediction` extends the base model for reinforcement learning tasks [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-125]().

### Flow Matching / Flow-SDE
A generative modeling framework used for action prediction. It learns a vector field that "flows" noise into the desired action distribution.
*   **Methods**: Supports `flow_sde`, `flow_noise`, and `flow_cps` [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:85-85]().
*   **Denoising**: The number of iterative steps is defined by `num_steps_get_action` [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:100-100]().

---

## Code Entity Mapping: Training & Inference

The following diagram illustrates the relationship between high-level system roles and the specific classes that implement them within the `rlinf` (Reinforcement Learning Infrastructure) and `openpi` frameworks.

### System Role to Code Entity Mapping
```mermaid
graph TD
    subgraph "Distributed Infrastructure"
        "Worker_Base"["Worker (Base Class)"] --> "Actor_Worker"["MegatronActor / FSDPActor"]
        "Worker_Base" --> "Rollout_Worker"["RolloutWorker"]
    end

    subgraph "Model Components"
        "Actor_Worker" -- "manages" --> "Action_Model"["OpenPi0ForRLActionPrediction"]
        "Action_Model" -- "contains" --> "Value_Head"["ValueHead"]
        "Action_Model" -- "contains" --> "Policy_Backbone"["PI0Pytorch"]
    end

    subgraph "Data & Communication"
        "Channel"["Channel (Queue-based IO)"] -- "transfers" --> "Rollout_Result"["RolloutResult"]
        "Rollout_Result" -- "converts to" --> "Actor_Batch"["Actor Batch (Tensor Dict)"]
    end

    style "Worker_Base" stroke-dasharray: 5 5
```
**Sources:**
*   `Worker` base class: [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py:99-102]()
*   Actor implementations: [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:97-97](), [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:63-63]()
*   Action model: [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-125]()
*   Data structures: [policy_and_value/policy_online/rlinf/data/io_struct.py]() (referenced in [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:175-183]())

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Actor** | A distributed worker responsible for model training (gradient steps) and computing log-probabilities. | `MegatronActor` [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:97]() |
| **Rollout** | The process of running the current policy in an environment (simulated or real) to collect trajectories. | `RolloutResult` [policy_and_value/policy_online/rlinf/data/io_struct.py]() |
| **Middle File** | An intermediate checkpoint format used to convert weights between HuggingFace and Megatron. | `convert_middle_file_to_hf.py` [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:16-19]() |
| **DataTransformFn** | A protocol defining how raw observations are preprocessed into model-ready tensors. | `DataTransformFn` [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:137-138]() |
| **LeRobot Dataset** | A standardized dataset format for robotic trajectories, based on HuggingFace `datasets`. | `CustomLeRobotDataset` [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:82]() |
| **Action Expert** | The specific MLP/Transformer layers in Pi0 dedicated to processing action latents and noise. | `train_expert_only` flag [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:105-105]() |

---

## Data Flow: Deployment & Real-time Control

The deployment pipeline bridges the high-level policy inference with low-level robot hardware (Agilex Piper).

### Deployment Data Flow Diagram
```mermaid
graph LR
    subgraph "Robot Hardware (ROS)"
        "ROS_Obs"["JointState / Image Topics"]
        "ROS_Cmd"["PosCmd / Twist Topics"]
    end

    subgraph "piper_deploy.py"
        "Inference_Loop"["inference_fn_non_blocking_fast"]
        "Buffer"["StreamActionBuffer"]
        "Operator"["RosOperator"]
    end

    subgraph "Remote Server"
        "Policy_Server"["WebsocketPolicyServer"]
    end

    "ROS_Obs" --> "Operator"
    "Operator" --> "Inference_Loop"
    "Inference_Loop" -- "JSON Payload" --> "Policy_Server"
    "Policy_Server" -- "Action Chunk" --> "Inference_Loop"
    "Inference_Loop" --> "Buffer"
    "Buffer" -- "Smoothed Action" --> "Operator"
    "Operator" --> "ROS_Cmd"
```
**Sources:**
*   Inference loop: [deploy/piper_deploy.py:46-52]()
*   Action buffering: [deploy/piper_deploy.py:126-133]()
*   Websocket client: [deploy/piper_deploy.py:17-17]()
*   ROS message types: [deploy/piper_deploy.py:12-20]()

---

## Infrastructure & Parallelism

### Hybrid Engine
A system that allows switching or combining different distributed backends (Megatron-LM vs. FSDP) depending on hardware availability and model size.
*   **Megatron Backend**: Uses Tensor Parallelism (TP) and Pipeline Parallelism (PP) [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:118-120]().
*   **FSDP Backend**: Uses Fully Sharded Data Parallelism for memory efficiency [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:89-91]().

### Weight Resharding
The process of redistributing model weights across a different number of GPUs or parallelism strategies (e.g., from an Actor with TP=4 to a Rollout worker with TP=1).
*   **Implementation**: `MegatronCoreWeightReshard` [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:70-70]().
*   **Mechanism**: Handled during `sync_model_to_rollout` [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:136-143]().

### Channel
A communication abstraction used by the `rlinf` scheduler to pass data (like `RolloutResult`) between different distributed workers.
*   **Definition**: [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py]()
*   **Usage**: `get_batch(channel)` in Actor workers [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:173-176]().

---
**Sources:**
*   `OpenPi0Config`: [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:78-121]()
*   `StreamActionBuffer`: [deploy/piper_deploy.py:126-153]()
*   `MegatronActor`: [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:97-186]()
*   `FSDPActor`: [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:63-109]()
*   `LeRobotDatasetMetadata`: [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:82-105]()
*   `DataTransformFn`: [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:137-149]()
*   Checkpoint conversion: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:15-20]()