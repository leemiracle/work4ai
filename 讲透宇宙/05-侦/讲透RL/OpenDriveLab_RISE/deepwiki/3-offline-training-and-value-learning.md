<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 3 Offline Training and Value Learning · fetched 2026-11-13 -->

# Offline Training and Value Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/norm.py](dynamics/dynamics_model/norm.py)
- [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py](policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py)
- [policy_and_value/policy_offline_and_value/scripts/serve_policy.py](policy_and_value/policy_offline_and_value/scripts/serve_policy.py)
- [policy_and_value/policy_offline_and_value/scripts/train.py](policy_and_value/policy_offline_and_value/scripts/train.py)
- [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py](policy_and_value/policy_offline_and_value/scripts/train_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py](policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py)
- [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py](policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py)

</details>



This section provides an overview of the offline training pipeline within the RISE framework. The pipeline supports both standard imitation learning (behavior cloning) and the training of value models used for reinforcement learning. The system is designed to be framework-agnostic, providing both JAX/Flax and PyTorch entry points for training Vision-Language-Action (VLA) models.

### Pipeline Overview

The offline pipeline bridges the gap between raw robotic datasets and deployable policies. It encompasses dataset normalization, model optimization, and the serving of trained checkpoints for real-time inference.

```mermaid
graph TD
    subgraph "Data Preparation"
        A["LeRobot Datasets"] --> B["compute_norm_stats_fast.py"]
        B --> C["Normalization Stats (JSON)"]
    end

    subgraph "Training Engines"
        C --> D["train.py (JAX/Flax)"]
        C --> E["train_pytorch.py (PyTorch)"]
        F["TrainConfig"] --> D
        F --> E
    end

    subgraph "Model Output & Serving"
        D --> G["Checkpoints (Safetensors/PT)"]
        E --> G
        G --> H["serve_policy.py"]
        H --> I["WebsocketPolicyServer"]
    end

    I -- "Inference Requests" --> J["Robot Deployment"]
```
Sources: [policy_and_value/policy_offline_and_value/scripts/train.py:1-30](), [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:1-48](), [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:1-18]()

---

### Training Scripts and Configuration

The repository provides two primary training entry points. `train.py` leverages JAX and Flax NNX for high-performance training with FSDP sharding [policy_and_value/policy_offline_and_value/scripts/train.py:86-134](). `train_pytorch.py` provides a DDP-enabled PyTorch alternative that uses the `PI0Pytorch` model implementation [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:1-24]().

Both trainers are driven by a unified `TrainConfig` which defines:
*   **Model Architecture**: Configurations for Pi0 or Pi0.5 backbones.
*   **Optimizer Settings**: AdamW or SGD configurations including weight decay masks [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:66-102]().
*   **Learning Rate Schedules**: Support for `CosineDecaySchedule` and `RsqrtDecaySchedule` [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:16-53]().

For details, see [Offline Training Scripts and Configuration](#3.1).

### Dataset Loading and Normalization

RISE utilizes the **LeRobot** format for dataset management. Before training, normalization statistics (mean/std or min/max) must be computed for robot states and actions to ensure stable convergence.

*   **Normalization**: `compute_norm_stats_fast.py` processes datasets to generate `RunningStats` [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:189-200]().
*   **Data Transforms**: The `CustomAgilexInputs` class handles the mapping of camera streams (e.g., `top_head`, `hand_left`) and proprioceptive states into the model's input space [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:13-55]().
*   **Filtering**: The pipeline includes logic to filter out unnormalized or extreme state/action values (e.g., values outside $[-\pi, \pi]$) [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:104-117]().

For details, see [Dataset Loading: LeRobot Format](#3.2).

### Policy Serving

Once trained, policies are served via a WebSocket interface using `serve_policy.py`. This allows remote robot hardware or simulators to query the model for actions without requiring local GPU resources.

*   **Server**: `WebsocketPolicyServer` handles incoming observation batches and returns action chunks [policy_and_value/policy_offline_and_value/scripts/serve_policy.py:111-116]().
*   **Checkpoint Loading**: The script supports loading specific experiment directories or using environment-specific defaults (e.g., `pi0_aloha_sim`) [policy_and_value/policy_offline_and_value/scripts/serve_policy.py:59-76]().

For details, see [Policy Serving and Client Interface](#3.3).

---

### System Entity Mapping

The following diagram maps the high-level training concepts to the specific code entities and data structures used in the implementation.

**Training Logic to Code Mapping**
```mermaid
classDiagram
    class TrainState {
        +step: int
        +params: nnx.State
        +opt_state: optax.OptState
        +ema_params: nnx.State
    }
    class TrainConfig {
        +model: BaseModelConfig
        +optimizer: OptimizerConfig
        +lr_schedule: LRScheduleConfig
        +checkpoint_dir: Path
    }
    class DataTransformFn {
        +__call__(data: dict) dict
    }
    
    TrainConfig --> TrainState : "initializes"
    TrainState --> train_step : "updated by"
    DataTransformFn <|-- CustomAgilexInputs : "implements"
    CustomAgilexInputs --> create_data_loader : "used in"
```
Sources: [policy_and_value/policy_offline_and_value/scripts/train.py:107-115](), [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:10-12](), [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:13-20]()

**Data Flow and Normalization Mapping**
```mermaid
graph LR
    subgraph "Raw Data"
        PQ["Parquet Files"]
    end

    subgraph "Normalization Logic"
        OS["OnlineStatistics (Welford's)"]
        CN["compute_norm_stats_fast.py"]
    end

    subgraph "Runtime Transform"
        CAI["CustomAgilexInputs"]
        PTD["pad_to_dim"]
    end

    PQ --> CN
    CN --> OS
    OS --> JSON["norm_stats.json"]
    JSON --> CAI
    CAI --> PTD
```
Sources: [dynamics/dynamics_model/norm.py:13-42](), [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:189-196](), [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:70-73]()

---

