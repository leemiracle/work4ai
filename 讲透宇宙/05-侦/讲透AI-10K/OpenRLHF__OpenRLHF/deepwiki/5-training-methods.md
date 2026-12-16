<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 5 Training Methods · fetched 2026-11-19 -->

# Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/dpo_trainer.py](openrlhf/trainer/dpo_trainer.py)
- [openrlhf/trainer/rm_trainer.py](openrlhf/trainer/rm_trainer.py)
- [openrlhf/trainer/sft_trainer.py](openrlhf/trainer/sft_trainer.py)

</details>



OpenRLHF implements several distinct training methods for language model fine-tuning and alignment: Supervised Fine-Tuning (SFT), Reward Model Training, and Direct Preference Optimization (DPO). Each method follows a consistent architecture where CLI scripts invoke trainer classes in `openrlhf/trainer/` that apply specific loss functions to datasets processed via DeepSpeed strategies.

**Sub-pages:**
- [Supervised Fine-Tuning (SFT)](#5.1) — Initial instruction tuning with `SFTTrainer`.
- [Reward Model Training](#5.2) — Preference learning with `RewardModelTrainer`.
- [Direct Preference Optimization (DPO)](#5.3) — Direct alignment using `DPOTrainer`.
- [Loss Functions and Optimization](#5.4) — Detailed documentation of all loss implementations including `aggregate_loss` normalization.

For distributed PPO/REINFORCE++ training, see [PPO Training System](#4). For data processing, see [Data Processing Pipeline](#6). For CLI usage, see [Command Line Interface](#7).

## Training Method Architecture

All training methods follow a layered architecture. CLI entrypoints parse arguments and instantiate trainer classes with DeepSpeed strategies, which orchestrate the training loop by consuming datasets and computing losses.

**Training Method Component Mapping**

```mermaid
graph TB
    subgraph "CLI Layer"
        train_sft["openrlhf/cli/train_sft.py"]
        train_rm["openrlhf/cli/train_rm.py"]
        train_dpo["openrlhf/cli/train_dpo.py"]
    end
    
    subgraph "Trainer Layer"
        SFTTrainer["openrlhf.trainer.sft_trainer.SFTTrainer"]
        RewardModelTrainer["openrlhf.trainer.rm_trainer.RewardModelTrainer"]
        DPOTrainer["openrlhf.trainer.dpo_trainer.DPOTrainer"]
    end
    
    subgraph "Loss Computation"
        SFTLoss["openrlhf.models.loss.SFTLoss"]
        PairWiseLoss["openrlhf.models.loss.PairWiseLoss"]
        LogExpLoss["openrlhf.models.loss.LogExpLoss"]
        DPOLoss["openrlhf.models.loss.DPOLoss"]
        aggregate_loss["openrlhf.utils.loss_utils.aggregate_loss"]
    end
    
    subgraph "Dataset Layer"
        SFTDataset["openrlhf.datasets.sft_dataset.SFTDataset"]
        RewardDataset["openrlhf.datasets.reward_dataset.RewardDataset"]
    end
    
    train_sft --> SFTTrainer
    SFTTrainer --> SFTLoss
    
    train_rm --> RewardModelTrainer
    RewardModelTrainer --> PairWiseLoss
    RewardModelTrainer --> LogExpLoss
    
    train_dpo --> DPOTrainer
    DPOTrainer --> DPOLoss
    
    SFTLoss --> aggregate_loss
    
    SFTTrainer -. "uses" .-> SFTDataset
    RewardModelTrainer -. "uses" .-> RewardDataset
    DPOTrainer -. "uses" .-> RewardDataset
```
Sources: [openrlhf/trainer/sft_trainer.py:13-65]() [openrlhf/trainer/rm_trainer.py:12-64]() [openrlhf/trainer/dpo_trainer.py:12-64]()

## Training Method Comparison

Each method differs in data requirements, model components, and computational characteristics:

| Method | Trainer Class | Loss Function | Data Format | Reference Model |
|--------|--------------|---------------|-------------|-----------------|
| **SFT** | `SFTTrainer` | `SFTLoss` | `(prompt, response)` | None |
| **RM** | `RewardModelTrainer` | `PairWiseLoss` or `LogExpLoss` | `(prompt, chosen, rejected)` | None |
| **DPO** | `DPOTrainer` | `DPOLoss` | `(prompt, chosen, rejected)` | Frozen policy |

**Key Implementation Differences:**

- **SFT**: Uses `SFTLoss` which wraps `aggregate_loss` to handle token-level or sample-level reduction. Supports `pretrain_mode` for full-sequence loss [openrlhf/trainer/sft_trainer.py:42]().
- **RM**: Adds a value head for sequence regression. Uses `concatenated_forward` to process chosen and rejected pairs in a single batch [openrlhf/trainer/rm_trainer.py:152-154]().
- **DPO**: Requires a reference model (`ref_model`) for KL regularization [openrlhf/trainer/dpo_trainer.py:55](). The `DPOLoss` supports label smoothing and the IPO variant [openrlhf/trainer/dpo_trainer.py:64]().

Sources: [openrlhf/trainer/sft_trainer.py:13-48]() [openrlhf/trainer/rm_trainer.py:12-43]() [openrlhf/trainer/dpo_trainer.py:12-47]()

## RLHF Training Pipeline Options

OpenRLHF supports multiple paths for alignment. The traditional path involves training a Reward Model followed by PPO. Direct alignment methods like DPO bypass explicit reward modeling.

**RLHF Pipeline Variants**

```mermaid
graph TB
    BaseModel["Model Entity"]
    
    subgraph "Stage 1: SFT"
        SFTTrainer["openrlhf.trainer.sft_trainer.SFTTrainer"]
        SFTModel["ActorModel"]
    end
    
    subgraph "Stage 2A: RM + PPO"
        RewardModelTrainer["openrlhf.trainer.rm_trainer.RewardModelTrainer"]
        RMModel["RewardModel"]
        PPOTrainer["openrlhf.trainer.ppo.actor.ActorPPOTrainer"]
        RLHFModel["PPO Aligned ActorModel"]
    end
    
    subgraph "Stage 2B: DPO"
        DPOTrainer["openrlhf.trainer.dpo_trainer.DPOTrainer"]
        DPOModel["DPO Aligned ActorModel"]
    end
    
    BaseModel --> SFTTrainer
    SFTTrainer --> SFTModel
    SFTModel --> RewardModelTrainer
    RewardModelTrainer --> RMModel
    RMModel --> PPOTrainer
    SFTModel --> PPOTrainer
    PPOTrainer --> RLHFModel
    SFTModel --> DPOTrainer
    DPOTrainer --> DPOModel
```
Sources: [openrlhf/trainer/sft_trainer.py:13-48]() [openrlhf/trainer/rm_trainer.py:12-43]() [openrlhf/trainer/dpo_trainer.py:12-47]()

## Trainer Class Implementation

All trainer classes share a common structure for initialization and execution. The `.fit()` method orchestrates the training loop, including gradient accumulation and periodic evaluation.

**Trainer Execution Flow**

```mermaid
flowchart TD
    Init["Trainer.__init__<br/>Setup Loss, Optim, Strategy"]
    Fit["Trainer.fit()<br/>Epoch Loop"]
    Data["Dataloader Loop<br/>iter_grad_accum_global_norm"]
    Forward["Forward Pass<br/>Model / Reference"]
    Loss["Compute Loss<br/>SFT / PairWise / DPO"]
    Backward["strategy.backward(loss)"]
    Step["strategy.optimizer_step()"]
    Eval["Evaluate & Save Checkpoint"]

    Init --> Fit
    Fit --> Data
    Data --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Step
    Step --> Eval
    Eval -- "Next Batch" --> Data
    Eval -- "Next Epoch" --> Fit
```
Sources: [openrlhf/trainer/sft_trainer.py:104-160]() [openrlhf/trainer/rm_trainer.py:105-165]() [openrlhf/trainer/dpo_trainer.py:106-165]()

**Method-Specific Logic:**

- **SFTTrainer**: Computes log probabilities and applies `SFTLoss` using a loss mask to ignore prompt tokens [openrlhf/trainer/sft_trainer.py:151-166](). It utilizes gradient accumulation utilities to ensure correct loss normalization across the entire gradient accumulation window [openrlhf/trainer/sft_trainer.py:155-157]().
- **RewardModelTrainer**: Compares scalar rewards of chosen vs. rejected responses. It supports `margin_loss` to enforce a minimum reward gap and `compute_fp32_loss` for numerical stability [openrlhf/trainer/rm_trainer.py:156-166]().
- **DPOTrainer**: Performs a concatenated forward pass for both the policy and reference models to compute the preference loss based on log-probability ratios [openrlhf/trainer/dpo_trainer.py:157-168](). It also supports an optional NLL loss term for regularization [openrlhf/trainer/dpo_trainer.py:70]().

Sources: [openrlhf/trainer/sft_trainer.py:146-172]() [openrlhf/trainer/rm_trainer.py:143-175]() [openrlhf/trainer/dpo_trainer.py:146-175]()

## Training Method Implementations

### Supervised Fine-Tuning (SFT) — See [Supervised Fine-Tuning (SFT)](#5.1)
SFT is the initial instruction-tuning phase. `SFTTrainer` manages training epochs, data loading via `SFTDataset`, and optimization [openrlhf/trainer/sft_trainer.py:13-48](). For deep technical details including loss mask generation, pretrain mode, and multi-turn conversation handling, see [Supervised Fine-Tuning (SFT)](#5.1).

Sources: [openrlhf/trainer/sft_trainer.py:13-48]()

### Reward Model Training — See [Reward Model Training](#5.2)
Reward modeling trains a scoring model on human preference pairs. `RewardModelTrainer` coordinates pairwise loss computations using `RewardDataset` [openrlhf/trainer/rm_trainer.py:12-43](). For details on loss formulations, pairwise ranking objectives, and reward normalization, see [Reward Model Training](#5.2).

Sources: [openrlhf/trainer/rm_trainer.py:12-43]()

### Direct Preference Optimization (DPO) — See [Direct Preference Optimization (DPO)](#5.3)
DPO optimizes language models directly on preference pairs without an explicit reward model. `DPOTrainer` contrasts the policy against a frozen reference model [openrlhf/trainer/dpo_trainer.py:12-47](). For details on `DPOLoss`, IPO variants, cDPO, and concatenated forward optimizations, see [Direct Preference Optimization (DPO)](#5.3).

Sources: [openrlhf/trainer/dpo_trainer.py:12-47]()

### Loss Functions and Optimization — See [Loss Functions and Optimization](#5.4)
OpenRLHF provides robust loss classes for all training paradigms. For comprehensive documentation on formulations, Ring Attention support, loss aggregation, and per-optimizer-step gradient norm scaling, see [Loss Functions and Optimization](#5.4).

Sources: [openrlhf/trainer/sft_trainer.py:65]() [openrlhf/trainer/rm_trainer.py:58-63]() [openrlhf/trainer/dpo_trainer.py:64]()

---

