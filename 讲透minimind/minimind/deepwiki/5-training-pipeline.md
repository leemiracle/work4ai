<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 5 Training Pipeline · fetched 2026-11-26 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_pretrain.py](trainer/train_pretrain.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This page provides an overview of MiniMind's complete training lifecycle, from initial pretraining through fine-tuning to alignment. The training pipeline is organized into modular stages, each implemented as a standalone Python script in the `trainer/` directory. All core training algorithms are implemented using native PyTorch without relying on third-party abstractions.

**Scope**: This page covers the high-level training workflow, common infrastructure, and how training stages connect. For detailed information about specific training stages, see:
- [Training Infrastructure](#5.1) for shared utilities in `trainer_utils.py`.
- [Pretraining](#5.2) for next-token prediction on raw corpora.
- [Supervised Fine-Tuning (SFT)](#5.3) for instruction following and conversation training.
- [LoRA Fine-Tuning](#5.4) for parameter-efficient adaptation.
- [Knowledge Distillation](#5.5) for white-box model compression.
- [Reasoning Model Training](#5.6) for structured `<think>`/`<answer>` outputs.
- [Preference Alignment and Reinforcement Learning](#6) for DPO, PPO, and GRPO reinforcement learning.

---

## Training Lifecycle Overview

The MiniMind training pipeline follows a sequential multi-stage approach where each stage builds upon the output of previous stages. The lifecycle is designed to be modular, allowing users to execute only the stages needed for their specific use case.

### Training Flow and Entity Mapping
The following diagram illustrates how the Python training scripts interact with model weights and the transition from pretraining to advanced alignment.

```mermaid
graph TD
    subgraph "Stage 1: Foundation"
        PT["train_pretrain.py<br/>Objective: Next-Token Prediction"]
    end
    
    subgraph "Stage 2: Instruction Following"
        SFT["train_full_sft.py<br/>Objective: Masked CE Loss"]
    end
    
    subgraph "Stage 3: Specialization"
        LORA["train_lora.py<br/>LoRA(A, B) Adaptation"]
        DISTILL["train_distillation.py<br/>KL-Divergence Loss"]
        REASON["SFT Pipeline<br/>reasoning_content field"]
    end
    
    subgraph "Stage 4: Alignment & RL"
        DPO["train_dpo.py<br/>Logits-to-LogProbs"]
        GRPO["train_grpo.py<br/>Group Relative RL"]
        AGENT["train_agent.py<br/>Agentic RL / Tool-Use"]
    end
    
    PT -- "pretrain_*.pth" --> SFT
    SFT -- "full_sft_*.pth" --> LORA
    SFT -- "full_sft_*.pth" --> DISTILL
    SFT -- "full_sft_*.pth" --> REASON
    SFT -- "full_sft_*.pth" --> DPO
    SFT -- "full_sft_*.pth" --> GRPO
    SFT -- "full_sft_*.pth" --> AGENT
    
    LORA -.-> INFERENCE["Inference / Deployment"]
    DISTILL --> INFERENCE
    REASON --> INFERENCE
    DPO --> INFERENCE
    GRPO --> INFERENCE
    AGENT --> INFERENCE
```

**Training Stage Progression**

| Stage | Script | Input Dataset | Base Model | Output Weight | Purpose |
|-------|--------|---------------|------------|---------------|---------|
| Pretraining | `train_pretrain.py` | `pretrain_t2t.jsonl` | Random init | `pretrain_*.pth` | Learn world knowledge and language modeling |
| SFT | `train_full_sft.py` | `sft_t2t.jsonl` | `pretrain_*.pth` | `full_sft_*.pth` | Learn conversation format and tool-use |
| LoRA | `train_lora.py` | Custom JSONL | `full_sft_*.pth` | `lora_*.pth` | Domain adaptation with rank-16 matrices |
| Distillation | `train_distillation.py` | `sft_t2t.jsonl` | `full_sft_*.pth` | `full_sft_*.pth` | White-box student-teacher knowledge transfer |
| Reasoning | SFT Pipeline | `sft_t2t.jsonl` | `full_sft_*.pth` | `full_sft_*.pth` | Learn structured thinking with `<think>` tags |
| DPO | `train_dpo.py` | `rlaif.jsonl` | `full_sft_*.pth` | `dpo_*.pth` | Off-policy preference alignment |
| GRPO | `train_grpo.py` | `rlaif.jsonl` | `full_sft_*.pth` | `grpo_*.pth` | On-policy RL without a critic network |
| Agentic RL | `train_agent.py` | `agent_rl.jsonl` | `full_sft_*.pth` | `agent_*.pth` | Multi-turn tool-use RL with rollouts |

Sources: [trainer/train_pretrain.py:75-98]()

---

## Common Training Infrastructure

All training scripts share a common infrastructure layer provided by `trainer/trainer_utils.py`. This module provides essential utilities for model initialization, distributed training, checkpointing, and logging.

### Infrastructure Utility Mapping
This diagram maps the shared utility functions to their roles in the training lifecycle.

```mermaid
graph LR
    subgraph "trainer_utils.py"
        INIT["init_model()<br/>Factory for MiniMindForCausalLM"]
        CKPT["lm_checkpoint()<br/>Dual-format saving (.pth / _resume.pth)"]
        DIST["init_distributed_mode()<br/>NCCL Backend Setup"]
        LR["get_lr()<br/>Cosine Annealing Schedule"]
        REWARD["LMForRewardModel<br/>InternLM2-1.8B Integration"]
        SKIP["SkipBatchSampler<br/>Mid-epoch Resumption"]
    end
    
    INIT --> |"Loads"| MODEL["model/model_minimind.py"]
    CKPT --> |"Saves to"| OUT["./out/ or ./checkpoints/"]
    DIST --> |"Wraps"| DDP["torch.nn.parallel.DistributedDataParallel"]
    SKIP --> |"Wraps"| LOADER["torch.utils.data.DataLoader"]
```

**Key Infrastructure Components**

| Component | Location | Purpose |
|-----------|----------|---------|
| `init_model` | [trainer/trainer_utils.py:121-133]() | Initializes `MiniMindForCausalLM` and loads weights with `strict=False` for flexible adaptation. |
| `lm_checkpoint` | [trainer/trainer_utils.py:65-117]() | Saves inference weights and full training state (optimizer, step, `wandb_id`) for resumption. |
| `init_distributed_mode` | [trainer/trainer_utils.py:46-53]() | Sets up `nccl` backend for multi-GPU DDP training. |
| `get_lr` | [trainer/trainer_utils.py:43-44]() | Implements a cosine annealing schedule: $lr \times (0.1 + 0.45 \times (1 + \cos(\pi \times \text{step} / \text{total})))$. |
| `SkipBatchSampler` | [trainer/trainer_utils.py:136-159]() | Enables resuming training from a specific batch by skipping processed indices in the `Sampler`. |
| `LMForRewardModel` | [trainer/trainer_utils.py:162-173]() | Wrapper for external reward models (e.g., InternLM2) to provide scores for RL stages. |

Sources: [trainer/trainer_utils.py:1-173]()

---

## Training Execution Workflow

Each training script follows a consistent execution pattern that handles distributed training, mixed precision, gradient accumulation, and checkpoint management.

1.  **Environment Setup**: Calls `init_distributed_mode()` [trainer/trainer_utils.py:46-53]() and `setup_seed()` [trainer/trainer_utils.py:56-64]() for reproducibility.
2.  **Model Loading**: Uses `init_model()` [trainer/trainer_utils.py:121-133]() to load the architecture and existing weights (e.g., loading `pretrain` weights for an `SFT` run).
3.  **Data Loading**: Datasets are loaded via `DataLoader`. If resuming, `SkipBatchSampler` [trainer/trainer_utils.py:136-159]() is used to fast-forward to the last saved step.
4.  **Training Loop**:
    *   **Forward Pass**: Uses `torch.cuda.amp.autocast` for mixed-precision efficiency [trainer/train_pretrain.py:33]().
    *   **Loss Calculation**: Computes stage-specific loss (e.g., CrossEntropy for SFT, KL-Divergence for Distillation) [trainer/train_pretrain.py:35]().
    *   **Backward Pass**: Scales loss and performs backpropagation [trainer/train_pretrain.py:38]().
    *   **Optimization**: Updates weights after `accumulation_steps` using `scaler.step(optimizer)` [trainer/train_pretrain.py:44]().
5.  **Checkpointing**: Periodically calls `lm_checkpoint()` [trainer/trainer_utils.py:65-117]() to save weights to the `out/` directory [trainer/train_pretrain.py:67]().

Sources: [trainer/trainer_utils.py:1-173](), [trainer/train_pretrain.py:24-72]()

---

## Child Pages

For detailed documentation on each component of the training pipeline, please refer to the following sub-pages:

*   **[Training Infrastructure](#5.1)**: Deep dive into `trainer_utils.py`, DDP setup, and checkpointing logic.
*   **[Pretraining](#5.2)**: Details on the `train_pretrain.py` script and next-token prediction on the `pretrain_t2t.jsonl` corpus.
*   **[Supervised Fine-Tuning (SFT)](#5.3)**: Instructions for `train_full_sft.py`, loss masking, and instruction following.
*   **[LoRA Fine-Tuning](#5.4)**: Guide to parameter-efficient tuning using the rank-16 `LoRA` implementation.
*   **[Knowledge Distillation](#5.5)**: Process for distilling knowledge from large teachers into MiniMind student models.
*   **[Reasoning Model Training](#5.6)**: Training for chain-of-thought capabilities using the `<think>` tag and `open_thinking` toggle.

---

