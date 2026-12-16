<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 5 Training System (Megatron Backend) · fetched 2026-11-26 -->

# Training System (Megatron Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



## Purpose and Scope

The Training System manages model weight updates during reinforcement learning (RL) and supervised fine-tuning (SFT). This page provides a high-level overview of the **Megatron-LM** backend implementation, which delivers high-performance 3D parallelism (Tensor, Pipeline, Data) and Context Parallelism for scaling LLM post-training.

Core responsibilities of the Megatron training backend include:
- **Distributed Orchestration**: Managing `MegatronTrainRayActor` instances within a Ray cluster.
- **Parallelism Strategies**: Implementing TP, PP, DP, CP, and EP (Expert Parallelism) via Megatron Core (`mcore`).
- **Loss Computation**: Dispatching to policy (PPO/GRPO/REINFORCE++/CISPO/GSPO), value, or SFT loss functions via `loss_function`.
- **Advantage Estimation**: Computing training signals using GAE, GRPO, or REINFORCE++ baseline methods.
- **Weight Management**: Handling multi-model snapshots (Actor, Reference, Critic, Teacher, Old Actor) and synchronizing updates to rollout engines.
- **Multi-Model Support**: Bridging HuggingFace configurations to Megatron via model bridge plugins.

Sources: [slime/backends/megatron_utils/actor.py:63-171](), [slime/backends/megatron_utils/model.py:37-38](), [slime/backends/megatron_utils/loss.py:39-60]()

---

## Training Actor Architecture

The system uses `MegatronTrainRayActor` to wrap Megatron-specific initialization and execution logic, inheriting from `TrainRayActor` to maintain compatibility with the broader Slime framework.

### Actor Hierarchy and Code Mapping
The following diagram bridges the high-level training concepts to the specific classes and functions in the codebase.

Title: "Training System Code Entities"
```mermaid
graph TB
    subgraph "Actor_Layer"
        Actor["MegatronTrainRayActor"]
    end
    
    subgraph "Initialization_and_Setup"
        Init["init"]
        ModelSetup["initialize_model_and_optimizer"]
        GroupInit["init"]
    end
    
    subgraph "Execution_Core"
        TrainLoop["train"]
        Step["train_one_step"]
        FwdStep["forward_step"]
        LossDisp["loss_function"]
    end
    
    subgraph "Weight_Management"
        Backup["TensorBackuper"]
        UpdateT["create_weight_updater"]
        BackupFunc["backup"]
    end

    Actor --> Init
    Init --> ModelSetup
    Init --> GroupInit
    
    Actor --> TrainLoop
    TrainLoop --> Step
    Step --> FwdStep
    FwdStep --> LossDisp
    
    Actor --> Backup
    Actor --> UpdateT
    Actor --> BackupFunc
```
Sources: [slime/backends/megatron_utils/actor.py:63-171](), [slime/backends/megatron_utils/actor.py:87-87](), [slime/backends/megatron_utils/model.py:54-54](), [slime/backends/megatron_utils/loss.py:39-60]()

---

## Sub-System Overviews

### 5.1 Megatron Actor Initialization and Model Setup
The initialization process configures the distributed environment, setting up NCCL process groups and monkey-patching `torch.distributed` via `monkey_patch_torch_dist` [slime/backends/megatron_utils/actor.py:76-78](). It uses `initialize_model_and_optimizer` [slime/backends/megatron_utils/actor.py:103-105]() to build model chunks (wrapped in Megatron `DDP`), configure the `MegatronOptimizer` [slime/backends/megatron_utils/model.py:18-19](), and set up the `OptimizerParamScheduler` [slime/backends/megatron_utils/model.py:20-20]().

For details, see [Megatron Actor Initialization and Model Setup](#5.1).

Sources: [slime/backends/megatron_utils/actor.py:63-118](), [slime/backends/megatron_utils/model.py:18-20]()

### 5.2 Megatron Parallelism Strategies
Slime leverages Megatron Core's advanced parallelism strategies, including **Context Parallelism (CP)** for long sequences, **Expert Parallelism (EP)** for MoE models, and standard **Tensor (TP)** and **Pipeline (PP)** parallelism [slime/backends/megatron_utils/actor.py:114-118](). The backend handles complex communication patterns, such as slicing tokens for CP-ready micro-batches in `get_batch` [slime/backends/megatron_utils/data.py:28-53](). It supports layout formats like **THD** to optimize attention kernels [slime/backends/megatron_utils/data.py:107-115]() and **DSA** style attention via `--allgather-cp` [slime/backends/megatron_utils/data.py:69-87]().

For details, see [Megatron Parallelism Strategies](#5.2).

Sources: [slime/backends/megatron_utils/data.py:28-164](), [slime/backends/megatron_utils/cp_utils.py:33-38](), [slime/backends/megatron_utils/actor.py:114-118]()

### 5.3 Training Loop and Loss Computation
The training loop executes training micro-batches, invoking Megatron's `get_forward_backward_func` [slime/backends/megatron_utils/model.py:21-21](). The `loss_function` [slime/backends/megatron_utils/model.py:37-37]() dispatches requests to policy, value, or SFT loss logic, supporting advanced RL algorithms like **CISPO** [slime/utils/ppo_utils.py:11-22]() while ensuring gradient finalization across distributed groups via `finalize_model_grads` [slime/backends/megatron_utils/model.py:15-15](). The `_maybe_capture_log_probs` function [slime/backends/megatron_utils/loss.py:69-87]() can optionally capture per-sample policy log-probabilities during the forward pass for debugging.

For details, see [Training Loop and Loss Computation](#5.3).

Sources: [slime/backends/megatron_utils/model.py:15-21](), [slime/backends/megatron_utils/loss.py:37-87](), [slime/utils/ppo_utils.py:11-22]()

### 5.4 Data Pipeline and Iterators
Training data is managed by `DataIterator` [slime/backends/megatron_utils/data.py:167-174](), supporting sequence packing into **THD** format and performing CP-aware slicing of tokens and loss masks [slime/backends/megatron_utils/data.py:28-53](). Multimodal data inputs are processed via `multimodal_train_inputs` [slime/backends/megatron_utils/data.py:152-162](). The `get_batch` function [slime/backends/megatron_utils/data.py:28-53]() handles the transformation of raw data into a CP-ready micro-batch with packed sequence parameters.

For details, see [Data Pipeline and Iterators](#5.4).

Sources: [slime/backends/megatron_utils/data.py:28-174](), [slime/backends/megatron_utils/actor.py:20-21]()

### 5.5 Advantage Computation and RL Algorithms
Advantage estimation is handled by `compute_advantages_and_returns` [slime/backends/megatron_utils/actor.py:48-48](). The implementation is CP-aware, reassembling sequences across ranks via communication hooks like `slice_log_prob_with_cp` [slime/backends/megatron_utils/actor.py:43-43](), and supports multiple RL variants including **GRPO** [slime/utils/ppo_utils.py:11-22](), **REINFORCE++** [slime/utils/ppo_utils.py:25-27](), and **GSPO** [slime/utils/ppo_utils.py:19-20](). The `importance_weights` function [slime/utils/ppo_utils.py:25-35]() provides token-wise importance sampling weights.

For details, see [Advantage Computation and RL Algorithms](#5.5).

Sources: [slime/backends/megatron_utils/actor.py:43-48](), [slime/utils/ppo_utils.py:11-35]()

### 5.6 Multi-Model Weight Management
The training backend manages multiple model versions concurrently. The `TensorBackuper` [slime/backends/megatron_utils/actor.py:128-130]() system creates snapshots of actor weights to serve as reference, teacher, or old actor models [slime/backends/megatron_utils/actor.py:134-140](), while weight updates are pushed to rollout engines via `create_weight_updater` [slime/backends/megatron_utils/actor.py:153-159]().

For details, see [Multi-Model Weight Management](#5.6).

Sources: [slime/backends/megatron_utils/actor.py:128-159]()

### 5.7 Train-Rollout Numerical Alignment
For large-scale architectures, Slime includes a specialized layerwise alignment subsystem to ensure numerical consistency between the Megatron training backend and SGLang rollout engine. This includes support for forward alignment and deterministic routing kernels. The `_critic_output_layer_needs_reinit` function [slime/backends/megatron_utils/model.py:139-167]() handles reinitialization of critic output layers when loading checkpoints with shape mismatches.

For details, see [Train-Rollout Numerical Alignment](#5.7).

Sources: [slime/backends/megatron_utils/actor.py:21-25](), [slime/backends/megatron_utils/model.py:139-167]()

---

## Data Flow: From Rollout to Loss
This diagram illustrates how data retrieved from the rollout system is processed through the Megatron training backend to produce gradients.

Title: "Training Data Flow"
```mermaid
graph LR
    subgraph "Input"
        RB["RolloutBatch"]
    end

    subgraph "Data_Preparation"
        DIter["DataIterator"]
        GetBatch["get_batch"]
    end

    subgraph "Model_Execution"
        Fwd["GPTModel.forward"]
        LogP["calculate_log_probs_and_entropy"]
    end

    subgraph "Optimization"
        Adv["compute_advantages_and_returns"]
        Loss["loss_function"]
        Grad["optimizer_step"]
    end

    RB --> DIter
    DIter --> GetBatch
    GetBatch --> Fwd
    Fwd --> LogP
    LogP --> Adv
    Adv --> Loss
    Loss --> Grad
```
Sources: [slime/backends/megatron_utils/data.py:28-164](), [slime/backends/megatron_utils/model.py:17-17](), [slime/backends/megatron_utils/actor.py:48-48](), [slime/utils/ppo_utils.py:11-29]()

---

