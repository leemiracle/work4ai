<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page DPO and ORPO Training · fetched 2026-11-28 -->

# DPO and ORPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/perf_metrics_TB.png](docs/images/perf_metrics_TB.png)
- [docs/images/perf_metrics_perfetto.png](docs/images/perf_metrics_perfetto.png)
- [docs/metrics.md](docs/metrics.md)
- [tests/sft/dpo/dpo_trainer_test.py](tests/sft/dpo/dpo_trainer_test.py)
- [tests/sft/dpo/orpo_trainer_test.py](tests/sft/dpo/orpo_trainer_test.py)
- [tunix/__init__.py](tunix/__init__.py)
- [tunix/sft/dpo/dpo_trainer.py](tunix/sft/dpo/dpo_trainer.py)

</details>



## Purpose and Scope

This document describes Direct Preference Optimization (DPO) and Odds Ratio Preference Optimization (ORPO) training methods in Tunix, implemented via `DPOTrainer` and `ORPOTrainer` in `[tunix/sft/dpo/dpo_trainer.py]`. These supervised fine-tuning approaches learn from preference data containing pairs of preferred and dispreferred responses without requiring a separate reward model or reinforcement learning training loop.

For information about the base training infrastructure shared by all supervised methods, see [PeftTrainer Base Class](#4.1.1). For reinforcement learning approaches like PPO and GRPO, see [Reinforcement Learning (RL)](#4.2).

Sources: `[tunix/sft/dpo/dpo_trainer.py:1-196]()`

## Overview

DPO and ORPO are preference-based optimization algorithms that directly fine-tune language models on human preference data. Unlike reinforcement learning from human feedback (RLHF), these methods optimize the model policy directly using a closed-form loss function derived from the Bradley-Terry preference model.

| Algorithm | Class Name | Key Characteristic | Reference Model Required |
|-----------|------------|-------------------|-------------------------|
| DPO | `DPOTrainer` | KL-constrained preference optimization | Yes (optional reference model handling) |
| ORPO | `ORPOTrainer` | Odds ratio formulation with combined SFT loss | No |

Both algorithms operate on preference datasets where each example contains a prompt, a chosen (preferred) response, and a rejected (dispreferred) response.

Sources: `[tunix/sft/dpo/dpo_trainer.py:105-200]()`

## Theoretical Foundation and Configuration

### Configuration Dataclasses

Training parameters for both algorithms are encapsulated in `DPOTrainingConfig` (which also serves as `ORPOTrainingConfig` when `algorithm="orpo"`), inheriting from `peft_trainer.TrainingConfig` `[tunix/sft/dpo/dpo_trainer.py:105-139]()`.

```python
@dataclasses.dataclass(slots=True, kw_only=True)
class DPOTrainingConfig(peft_trainer.TrainingConfig):
  algorithm: str = "dpo"  # "dpo" or "orpo"
  beta: float = 0.1  # 𝛽 for KL penalty (DPO only)
  lambda_orpo: float = 0.1  # Weight for preference loss (ORPO only)
  label_smoothing: float = 0.0
  enable_prompt_loss_orpo: bool = True
  average_log_prob_orpo: bool = True
  max_prompt_length: int | None = None
  max_response_length: int | None = None
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:105-139]()`

## Architecture and Implementation

### Core Class Entity Mapping

The relationship between configuration dataclasses, data structures, computation utilities, and trainer classes in the codebase is illustrated below.

```mermaid
graph TB
    subgraph "Code Entity Space: tunix/sft/dpo/dpo_trainer.py"
        DataInput["DataInput<br/>Raw strings & images"]
        TrainingInput["TrainingInput<br/>Tokenized arrays & masks"]
        TrainExample["TrainExample<br/>Processed batch structure"]
        
        DPOTrainingConfig["DPOTrainingConfig / ORPOTrainingConfig<br/>Configuration Dataclass"]
        
        ComputeLogps["compute_logps()<br/>NNX JIT Log Probability Function"]
        
        PeftTrainer["peft_trainer.PeftTrainer<br/>Base Training Loop"]
        
        DPOTrainer["DPOTrainer<br/>Direct Preference Optimization"]
        ORPOTrainer["ORPOTrainer<br/>Odds Ratio Preference Optimization"]
    end
    
    DataInput --> TrainingInput
    TrainingInput --> TrainExample
    DPOTrainingConfig --> DPOTrainer
    DPOTrainingConfig --> ORPOTrainer
    DPOTrainer --> PeftTrainer
    ORPOTrainer --> PeftTrainer
    ComputeLogps --> DPOTrainer
    ComputeLogps --> ORPOTrainer
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:42-200]()`

## Data Format Requirements

### Input Datatypes

Tunix supports two input formats via `DataInput` (for raw strings requiring on-the-fly tokenization) and `TrainingInput` (for pre-tokenized arrays) `[tunix/sft/dpo/dpo_trainer.py:43-91]()`:

- **`DataInput`**: Contains raw `prompts`, `chosen_responses`, `rejected_responses`, and optional `images`.
- **`TrainingInput`**: Contains pre-tokenized fields including `prompt_ids`, `prompt_mask`, `chosen_ids`, `chosen_mask`, `rejected_ids`, and `rejected_mask`.

```mermaid
graph LR
    subgraph "Data Flow"
        Raw["DataInput (Strings)"] --> Tokenizer["TokenizerAdapter"]
        PreTokenized["TrainingInput (Arrays)"] --> Prep["TrainExample Batch"]
        Tokenizer --> Prep
        Prep --> Model["compute_logps()"]
    end
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:43-103]()`, `[tests/sft/dpo/dpo_trainer_test.py:32-88]()`

## Log Probability Computation and Loss Logic

### `compute_logps` Function

The core computation of log probabilities across chosen and rejected completions is handled by the `compute_logps` helper function, decorated with `@nnx.jit` `[tunix/sft/dpo/dpo_trainer.py:140-192]()`. It computes per-token log probabilities using `common.get_per_token_logps` and aggregates them over the completion masks.

```mermaid
graph TB
    subgraph "Log Probability Computation Flow"
        Inputs["compute_logps()<br/>input_ids, positions, attention_mask"]
        TokenLogPs["common.get_per_token_logps()<br/>Per-token log probabilities"]
        Masking["Multiply by completion_mask<br/>and sum across axis=-1"]
        Split["Split batch into<br/>chosen_logps and rejected_logps"]
    end
    
    Inputs --> TokenLogPs
    TokenLogPs --> Masking
    Masking --> Split
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:140-192]()`

## Evaluation Metrics

During training, preference alignment metrics are logged via `MetricsLogger` (`[docs/metrics.md:38-51]()`):

- **`rewards/chosen`**: Average implicit reward for chosen responses.
- **`rewards/rejected`**: Average implicit reward for rejected responses.
- **`rewards/margin`**: Difference (`rewards/chosen - rewards/rejected`).
- **`rewards/accuracy`**: Frequency with which chosen reward exceeds rejected reward.
- **`log_probs/chosen`**: Average log probability of chosen responses under policy.
- **`log_probs/rejected`**: Average log probability of rejected responses under policy.
- **`odds_ratio`** *(ORPO only)*: Average odds ratio between chosen and rejected responses.
- **`sft_loss`** / **`or_loss`** *(ORPO only)*: Component losses of ORPO.

Sources: `[docs/metrics.md:38-51]()`, `[tests/sft/dpo/dpo_trainer_test.py:163-182]()`, `[tests/sft/dpo/orpo_trainer_test.py:149-169]()`

---

