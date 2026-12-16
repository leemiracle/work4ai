<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 4 Direct Preference Optimization (DPO) · fetched 2026-11-13 -->

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/dpo_trainer.md](docs/source/dpo_trainer.md)
- [docs/source/kto_trainer.md](docs/source/kto_trainer.md)
- [docs/source/reducing_memory_usage.md](docs/source/reducing_memory_usage.md)
- [docs/source/reward_trainer.md](docs/source/reward_trainer.md)
- [docs/source/sft_trainer.md](docs/source/sft_trainer.md)
- [docs/source/speeding_up_training.md](docs/source/speeding_up_training.md)
- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)

</details>



This page documents the Direct Preference Optimization (DPO) training method in TRL, including the `DPOTrainer`, `DPOConfig`, loss types, reference model handling, and advanced features like PEFT integration, Liger kernel optimization, and padding-free training.

For supervised fine-tuning without preference data, see [Supervised Fine-Tuning (SFT)](#3). For outcome-supervised reward modeling, see [Reward Modeling](#4.2).

---

## Overview

Direct Preference Optimization (DPO) is an offline preference learning method that directly optimizes a language model based on human preference data, without requiring a separate reward model or reinforcement learning loop. Unlike RLHF approaches that train a reward model then optimize a policy with RL (e.g., PPO), DPO reparameterizes the reward model as a function of the policy itself, enabling direct optimization from preference pairs.

**Key characteristics:**
- **Offline training**: Uses precomputed preference pairs (`chosen` vs. `rejected` completions).
- **No reward model**: Implicitly defines rewards through the policy and reference model log-probabilities.
- **Stable training**: Avoids instabilities common in RL-based methods by using a classification loss.
- **Multiple loss variants**: Supports numerous loss formulations including sigmoid, IPO, robust variants, and f-divergence regularizers.

**Original paper**: [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://huggingface.co/papers/2305.18290)

Sources: [trl/trainer/dpo_trainer.py:189-269](), [docs/source/dpo_trainer.md:7-13]()

---

## Architecture and Training Flow

The following diagram maps natural language preference alignment concepts to the specific code entities within `trl/trainer/dpo_trainer.py` and `trl/trainer/dpo_config.py`.

Title: "DPO Training Flow and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        InputData["Preference Dataset<br/>{prompt, chosen, rejected}"]
        PolicyModel["Policy Model<br/>(Trainable weights)"]
        RefModel["Reference Model<br/>(Frozen / Adapter-disabled)"]
        LossComputation["Preference Loss<br/>(Sigmoid, IPO, Robust)"]
    end

    subgraph "Code Entity Space"
        DatasetSpace["datasets.Dataset / IterableDataset"]
        Collator["DataCollatorForPreference<br/>trl/trainer/dpo_trainer.py:88-147"]
        PolicyForward["DPOTrainer.concatenated_forward()<br/>trl/trainer/dpo_trainer.py:1422-1511"]
        LogProbs["DPOTrainer.get_batch_logps()<br/>trl/trainer/dpo_trainer.py:1513-1637"]
        LossFn["DPOTrainer.dpo_loss()<br/>trl/trainer/dpo_trainer.py:1639-1934"]
        Config["DPOConfig<br/>trl/trainer/dpo_config.py:23-236"]
    end

    InputData --> DatasetSpace
    DatasetSpace --> Collator
    PolicyModel --> PolicyForward
    RefModel --> LogProbs
    PolicyForward --> LogProbs
    LogProbs --> LossFn
    Config --> LossFn
```

Sources: [trl/trainer/dpo_trainer.py:88-147](), [trl/trainer/dpo_trainer.py:1422-1782](), [trl/trainer/dpo_config.py:23-236]()

---

## Core Components

### DPOTrainer Class

The `DPOTrainer` manages preference data processing, reference model synchronization, loss calculations, and optimizer steps. It acts as a specialized subclass of `_BaseTrainer` designed for offline preference optimization.

**Key methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `__init__` | Initialize trainer with policy model, reference model, and `DPOConfig` | [trl/trainer/dpo_trainer.py:271-560]() |
| `get_batch_loss_metrics` | Compute DPO loss and logging metrics for a batch | [trl/trainer/dpo_trainer.py:1215-1420]() |
| `concatenated_forward` | Forward pass evaluating both chosen and rejected sequences in one batch | [trl/trainer/dpo_trainer.py:1422-1511]() |
| `get_batch_logps` | Compute token-level log probabilities for completion tokens | [trl/trainer/dpo_trainer.py:1513-1637]() |
| `dpo_loss` | Central implementation of loss variants and f-divergence regularizers | [trl/trainer/dpo_trainer.py:1639-1782]() |

Sources: [trl/trainer/dpo_trainer.py:189-252]()

### DPOConfig Class

`DPOConfig` extends `TrainingArguments` with parameters specific to preference tuning.

**Key Parameters:**
- `loss_type`: Formulations such as `"sigmoid"`, `"ipo"`, `"robust"`, `"sppo_hard"`, etc. [trl/trainer/dpo_config.py:72-76]().
- `beta`: Controls the KL divergence penalty weighting relative to the reference model (default `0.1`) [trl/trainer/dpo_config.py:95-98]().
- `precompute_ref_log_probs`: Caches reference log probabilities ahead of time to conserve VRAM [trl/trainer/dpo_config.py:61-64]().
- `sync_ref_model`: Enables TR-DPO style reference model weight synchronization [trl/trainer/dpo_config.py:107-111]().
- `padding_free`: Enables padding-free batching with FlashAttention [trl/trainer/dpo_config.py:55-58]().

Sources: [trl/trainer/dpo_config.py:23-236]()

---

## Loss Variants and Reference Models

DPO in TRL supports diverse loss functions, reference model caching, and regularization strategies.

### Loss Variants and Regularization
- **Sigmoid DPO**: Standard binary cross-entropy over implicit rewards.
- **IPO (Identity Policy Optimization)**: Regularized variant preventing policy overfitting.
- **Robust DPO & Label Smoothing**: Accounts for noisy annotations via label smoothing.
- **f-Divergence Regularizers**: Generalizes the KL divergence constraint [trl/trainer/dpo_config.py:80-90]().
- **TR-DPO Synchronization (`sync_ref_model`)**: Periodically updates the reference model weights from the active policy [trl/trainer/dpo_config.py:107-111]().

For a deep dive into these loss variants, adapter switching, caching, and TR-DPO synchronization, see **[DPO Loss Variants and Reference Model](#4.1)**.

Sources: [trl/trainer/dpo_config.py:72-111](), [trl/trainer/dpo_trainer.py:1639-1782]()

---

## Data Processing and Preprocessing

### DataCollatorForPreference
`DataCollatorForPreference` handles dynamic padding and formatting for preference pairs. It expects dictionaries containing `"prompt_ids"`, `"chosen_ids"`, and `"rejected_ids"` [trl/trainer/dpo_trainer.py:90-106](). It produces concatenated inputs where the first half represents chosen completions and the second half represents rejected completions.

```python
from trl.trainer.dpo_trainer import DataCollatorForPreference

collator = DataCollatorForPreference(pad_token_id=0)
```

For multimodal inputs, `DPOTrainer` supports vision preference data through `DataCollatorForVisionPreference` [trl/trainer/dpo_trainer.py:906-918]().

Sources: [trl/trainer/dpo_trainer.py:88-140](), [trl/trainer/dpo_trainer.py:906-918]()

---

## Memory and Performance Optimization

TRL includes built-in mechanisms to reduce memory consumption during DPO training:

- **Precomputed Reference Log Probs**: Setting `precompute_ref_log_probs=True` evaluates the reference model once before training starts, caching log probabilities and unloading the reference model from memory [trl/trainer/dpo_config.py:61-64]().
- **Liger Kernel Integration**: Supports `LigerFusedLinearDPOLoss` to fuse linear layers and loss calculation [trl/trainer/dpo_trainer.py:71-72]().
- **Padding-Free Training**: Flattens token sequences to bypass padding overhead when paired with FlashAttention [trl/trainer/dpo_config.py:55-58]().
- **Activation Offloading**: Offloads intermediate activations to CPU RAM to support larger batch sizes or sequence lengths [trl/trainer/dpo_config.py:105-106]().

Sources: [trl/trainer/dpo_trainer.py:71-72](), [trl/trainer/dpo_config.py:55-64](), [trl/trainer/dpo_config.py:105-106]()

---

## Child Pages

- **[DPO Loss Variants and Reference Model](#4.1)** — Deep dive into DPO loss types, f-divergence regularizers, WPO weighting, LD-DPO alpha, precompute_ref_log_probs caching, PEFT adapter switching, and BEMA reference model.
- **[Reward Modeling](#4.2)** — Guide to RewardTrainer for outcome-supervised reward models, dataset formats, center_rewards_coefficient, DataCollatorForPreference, and integration with RL trainers.

Sources: [trl/trainer/dpo_trainer.py:1-50](), [trl/trainer/reward_trainer.py:1-50]()

---

