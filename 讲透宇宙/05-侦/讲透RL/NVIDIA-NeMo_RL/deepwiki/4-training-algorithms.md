<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 4 Training Algorithms · fetched 2026-11-13 -->

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/ppo.md](docs/guides/ppo.md)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/ppo_math_1B.yaml](examples/configs/ppo_math_1B.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/ppo.py](nemo_rl/algorithms/ppo.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [tests/functional/L1_Functional_Tests_PPO.sh](tests/functional/L1_Functional_Tests_PPO.sh)
- [tests/functional/ppo_megatron_non_colocated.sh](tests/functional/ppo_megatron_non_colocated.sh)
- [tests/functional/ppo_non_colocated.sh](tests/functional/ppo_non_colocated.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/algorithms/test_ppo.py](tests/unit/algorithms/test_ppo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/reference_configs/distillation_math.yaml](tests/unit/reference_configs/distillation_math.yaml)
- [tests/unit/reference_configs/dpo.yaml](tests/unit/reference_configs/dpo.yaml)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/reference_configs/ppo_math_1B_megatron.yaml](tests/unit/reference_configs/ppo_math_1B_megatron.yaml)
- [tests/unit/reference_configs/sft.yaml](tests/unit/reference_configs/sft.yaml)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of all training algorithms supported by NeMo RL, their architectural integration, configuration patterns, and usage. For detailed guides on individual algorithms, see the sub-pages: [GRPO (Group Relative Policy Optimization)](#4.1), [Asynchronous GRPO](#4.2), [SFT (Supervised Fine-Tuning)](#4.3), [DPO (Direct Preference Optimization)](#4.4), [Reward Model Training](#4.5), [Distillation](#4.6), [Loss Functions](#4.7), [DAPO and ProRLv2](#4.8), and [PPO and CISPO](#4.9).

For information about the underlying training backends (DTensor, Megatron), see [Training Backends](#3.5). For generation backends used during rollouts, see [Generation Backends](#3.6).

---

## Algorithm Catalog

NeMo RL supports several primary training algorithms, each designed for different post-training objectives:

| Algorithm | Entry Point | Implementation | Primary Use Case | Key Features |
|-----------|-------------|----------------|------------------|--------------|
| **GRPO** | `examples/run_grpo.py` | `nemo_rl/algorithms/grpo.py` | Reinforcement learning from environment rewards | Group relative policy optimization, multi-turn support, async training |
| **SFT** | `examples/run_sft.py` | `nemo_rl/algorithms/sft.py` | Supervised fine-tuning from demonstrations | Sequence packing, loss masking, LoRA support |
| **DPO** | `examples/run_dpo.py` | `nemo_rl/algorithms/dpo.py` | Learning from preference pairs | Bradley-Terry preference learning, reference model management |
| **RM** | `examples/run_rm.py` | `nemo_rl/algorithms/rm.py` | Training reward models | Bradley-Terry loss, preference dataset support |
| **Distillation** | `examples/run_distillation.py` | `nemo_rl/algorithms/distillation.py` | Knowledge transfer from teacher to student | Top-k logit matching, on-policy generation |
| **GDPO** | `examples/configs/gdpo_math_1B.yaml` | `nemo_rl/algorithms/grpo.py` | Multi-reward RL training | Group reward-Decoupled Normalization Policy Optimization |
| **CISPO** | `examples/configs/recipes/llm/grpo-cispo-mm1-async-lag1-highoffpolicy-qwen3-30ba3b-3n8g-megatron-cispo.yaml` | `nemo_rl/algorithms/loss/loss_functions.py` | Off-policy RL stability | Clipped IS-weight Policy Optimization from MiniMax-M1 |

Each algorithm follows a consistent structure with two main functions:
- `setup(master_config, ...)`: Initializes all components (policy, cluster, dataloaders, loss function, logger, checkpointer).
- `*_train(...)`: Executes the training loop with validation, checkpointing, and logging.

**Sources:** [nemo_rl/algorithms/grpo.py:215-220](), [nemo_rl/algorithms/sft.py:88-103](), [nemo_rl/algorithms/dpo.py:106-121](), [nemo_rl/algorithms/rm.py:93-108](), [nemo_rl/algorithms/distillation.py:157-180]()

---

## Architecture Integration

Training algorithms in NeMo RL are layered on top of the core architecture, utilizing the `Policy` abstraction, distributed infrastructure, and backend systems.

### System Layer Diagram: Natural Language to Code Entity Mapping

This diagram bridges the conceptual training steps to the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Algorithm Logic (Code Space)"
        GRPO_TRAIN["grpo.grpo_train()<br/>nemo_rl/algorithms/grpo.py"]
        GRPO_SYNC["grpo_sync.grpo_train_sync()<br/>nemo_rl/algorithms/grpo_sync.py"]
        SFT_TRAIN["sft.sft_train()<br/>nemo_rl/algorithms/sft.py"]
        DPO_TRAIN["dpo.dpo_train()<br/>nemo_rl/algorithms/dpo.py"]
        RM_TRAIN["rm.rm_train()<br/>nemo_rl/algorithms/rm.py"]
        DIST_TRAIN["distillation.distillation_train()<br/>nemo_rl/algorithms/distillation.py"]
    end
    
    subgraph "Loss Computation (Code Space)"
        CLIPPED_PG["ClippedPGLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        NLL["NLLLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        DPO_LOSS["DPOLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        PREF_LOSS["PreferenceLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        DIST_LOSS["DistillationLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        DRAFT_CE["DraftCrossEntropyLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
    end
    
    subgraph "Advantage Estimation (Code Space)"
        GRPO_ADV["GRPOAdvantageEstimator<br/>nemo_rl/algorithms/advantage_estimator.py"]
        GDPO_ADV["GDPOAdvantageEstimator<br/>nemo_rl/algorithms/advantage_estimator.py"]
        RPLUS_ADV["ReinforcePlusPlusAdvantageEstimator<br/>nemo_rl/algorithms/advantage_estimator.py"]
    end
    
    subgraph "Model Interface (Code Space)"
        POLICY["Policy<br/>nemo_rl/models/policy/lm_policy.py"]
        TQ_POLICY["TQPolicy<br/>nemo_rl/models/policy/tq_policy.py"]
        GEN_INTERFACE["GenerationInterface<br/>nemo_rl/models/generation/interfaces.py"]
    end
    
    GRPO_TRAIN --> CLIPPED_PG
    GRPO_TRAIN --> GRPO_ADV
    GRPO_SYNC --> CLIPPED_PG
    GRPO_SYNC --> TQ_POLICY
    SFT_TRAIN --> NLL
    DPO_TRAIN --> DPO_LOSS
    RM_TRAIN --> PREF_LOSS
    DIST_TRAIN --> DIST_LOSS
    
    GRPO_TRAIN --> POLICY
    GRPO_TRAIN --> GEN_INTERFACE
    SFT_TRAIN --> POLICY
    DPO_TRAIN --> POLICY
    RM_TRAIN --> POLICY
    DIST_TRAIN --> POLICY
```

**Sources:** [nemo_rl/algorithms/grpo.py:1924-1930](), [nemo_rl/algorithms/grpo_sync.py:14-30](), [nemo_rl/algorithms/sft.py:352-360](), [nemo_rl/algorithms/dpo.py:492-500](), [nemo_rl/algorithms/rm.py:336-345](), [nemo_rl/algorithms/distillation.py:672-680](), [nemo_rl/algorithms/advantage_estimator.py:16-33](), [nemo_rl/algorithms/loss/loss_functions.py:49-161]()

---

## Configuration Structure

All training algorithms share a common configuration pattern with algorithm-specific extensions. The root configuration structure typically includes `policy`, `data`, `logger`, `cluster`, and `checkpointing`.

### MasterConfig Mapping

The following diagram shows how high-level configuration sections map to code-level `TypedDict` definitions.

```mermaid
graph LR
    subgraph "Configuration Entities (Code Space)"
        M_CONFIG["MasterConfig<br/>nemo_rl/algorithms/grpo.py:199"]
        P_CONFIG["PolicyConfig<br/>nemo_rl/models/policy/interfaces.py"]
        D_CONFIG["DataConfig<br/>nemo_rl/data/interfaces.py"]
        L_CONFIG["LoggerConfig<br/>nemo_rl/utils/logger.py:101"]
        C_CONFIG["ClusterConfig<br/>nemo_rl/distributed/virtual_cluster.py:68"]
    end
    
    M_CONFIG --> P_CONFIG
    M_CONFIG --> D_CONFIG
    M_CONFIG --> L_CONFIG
    M_CONFIG --> C_CONFIG
    
    subgraph "Algorithm Specifics"
        GRPO_C["GRPOConfig<br/>nemo_rl/algorithms/grpo.py:157"]
        SFT_C["SFTConfig<br/>nemo_rl/algorithms/sft.py:62"]
        DPO_C["DPOConfig<br/>nemo_rl/algorithms/dpo.py:58"]
        ASYNC_GRPO_C["AsyncGRPOConfig<br/>nemo_rl/algorithms/grpo.py:182"]
        RM_C["RMConfig<br/>nemo_rl/algorithms/rm.py:78"]
        DIST_C["DistillationConfig<br/>nemo_rl/algorithms/distillation.py:100"]
    end
    
    M_CONFIG --> GRPO_C
    M_CONFIG --> SFT_C
    M_CONFIG --> DPO_C
    M_CONFIG --> RM_C
    M_CONFIG --> DIST_C
    GRPO_C --> ASYNC_GRPO_C
```

Each algorithm defines its own configuration and state tracking:

| Algorithm | Config Type | SaveState Type | Key Config Parameters |
|-----------|-------------|----------------|----------------------|
| **GRPO** | `GRPOConfig` [nemo_rl/algorithms/grpo.py:157]() | `GRPOSaveState` [nemo_rl/algorithms/grpo.py:215]() | `num_prompts_per_step`, `num_generations_per_prompt`, `use_dynamic_sampling`, `async_grpo` |
| **SFT** | `SFTConfig` [nemo_rl/algorithms/sft.py:80]() | `SFTSaveState` [nemo_rl/algorithms/sft.py:50]() | `max_num_steps`, `val_period`, `val_global_batch_size` |
| **DPO** | `DPOConfig` [nemo_rl/algorithms/dpo.py:77]() | `DPOSaveState` [nemo_rl/algorithms/dpo.py:48]() | `reference_policy_kl_penalty`, `preference_loss_weight`, `sft_loss_weight` |
| **RM** | `RMConfig` [nemo_rl/algorithms/rm.py:78]() | `RMSaveState` [nemo_rl/algorithms/rm.py:49]() | `max_num_steps`, `val_period` |
| **Distillation** | `DistillationConfig` [nemo_rl/algorithms/distillation.py:100]() | `DistillationSaveState` [nemo_rl/algorithms/distillation.py:119]() | `num_prompts_per_step`, `topk_logits_k`, `max_rollout_turns` |

**Sources:** [nemo_rl/algorithms/grpo.py:133-215](), [nemo_rl/algorithms/sft.py:43-84](), [nemo_rl/algorithms/dpo.py:40-90](), [nemo_rl/algorithms/rm.py:41-81](), [nemo_rl/algorithms/distillation.py:72-125]()

---

## Algorithm Overviews

### GRPO (Group Relative Policy Optimization)
GRPO is a reinforcement learning algorithm that computes advantages relative to a group of completions for the same prompt, eliminating the need for a separate value function model. It supports both synchronous and asynchronous training modes. NeMo RL provides a specialized `grpo_train_sync` path for high-throughput `TransferQueue`-mediated execution [nemo_rl/algorithms/grpo_sync.py:14-30]().
For details, see [GRPO (Group Relative Policy Optimization)](#4.1) and [Asynchronous GRPO](#4.2).

### SFT (Supervised Fine-Tuning)
SFT is the standard supervised learning path where the model is trained to minimize negative log-likelihood (NLL) on target assistant responses. It features advanced optimizations like sequence packing and loss masking for efficiency.
For details, see [SFT (Supervised Fine-Tuning)](#4.3).

### DPO (Direct Preference Optimization)
DPO directly optimizes the policy using preference pairs (chosen vs. rejected responses) without training an explicit reward model. It uses a Bradley-Terry model formulation and a reference policy to stabilize training.
For details, see [DPO (Direct Preference Optimization)](#4.4).

### Reward Model Training
This algorithm trains a reward model to score responses based on preference data. It uses the `PreferenceLossFn` to ensure the reward for a "chosen" response is higher than for a "rejected" response [nemo_rl/algorithms/loss/loss_functions.py:758-760]().
For details, see [Reward Model Training](#4.5).

### Distillation
Distillation transfers knowledge from a larger teacher model to a smaller student model. It supports on-policy generation by the student and aligns student logits to teacher logits using KL divergence.
For details, see [Distillation](#4.6).

### DAPO and ProRLv2
DAPO (Decoupled Clip and Dynamic Sampling Policy Optimization) introduces stability techniques like Clip-Higher and Dynamic Sampling to GRPO. ProRLv2 bundles these techniques with Reinforce++ baselines for robust RL training.
For details, see [DAPO and ProRLv2](#4.8).

### PPO and CISPO
PPO (Proximal Policy Optimization) is supported with an actor-critic setup. CISPO (Clipped Importance Sampling Policy Optimization) is a GRPO-family objective that clips IS weights as detached coefficients instead of hard ratio clipping, specifically useful for off-policy stability [nemo_rl/algorithms/loss/loss_functions.py:170-170]().
For details, see [PPO and CISPO](#4.9).

---

## Loss Functions and Advantage Estimation

Training algorithms utilize a suite of modular loss functions and advantage estimators:

- **Loss Functions**: Includes `ClippedPGLossFn` (RL), `NLLLossFn` (SFT), `DPOLossFn` (DPO), `DistillationLossFn`, and `DraftCrossEntropyLossFn` for speculative decoding draft training.
- **Advantage Estimators**: `GRPOAdvantageEstimator`, `GDPOAdvantageEstimator` (for multi-reward), and `ReinforcePlusPlusAdvantageEstimator` are available to compute policy gradients.
- **Importance Sampling**: Supports techniques like Truncated Importance Sampling (TIS), ICE-POP, and `seq-mask-tis` for off-policy stability [nemo_rl/algorithms/loss/loss_functions.py:121-131]().

For details, see [Loss Functions](#4.7).

**Sources:** [nemo_rl/algorithms/loss/loss_functions.py:49-1012](), [nemo_rl/algorithms/advantage_estimator.py:16-191]()

---

