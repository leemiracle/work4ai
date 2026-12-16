<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page DPO, KTO, and Other Offline Methods · fetched 2026-11-19 -->

# DPO, KTO, and Other Offline Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Pre-training-and-Fine-tuning.md](docs/source/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source/Instruction/RLHF.md](docs/source/Instruction/RLHF.md)
- [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md](docs/source_en/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source_en/Instruction/RLHF.md](docs/source_en/Instruction/RLHF.md)
- [swift/megatron/trainers/dpo_trainer.py](swift/megatron/trainers/dpo_trainer.py)
- [swift/megatron/trainers/kto_trainer.py](swift/megatron/trainers/kto_trainer.py)
- [swift/megatron/trainers/reward_trainer.py](swift/megatron/trainers/reward_trainer.py)
- [swift/megatron/trainers/trainer.py](swift/megatron/trainers/trainer.py)
- [swift/rlhf_trainers/dpo_trainer.py](swift/rlhf_trainers/dpo_trainer.py)
- [swift/rlhf_trainers/kto_trainer.py](swift/rlhf_trainers/kto_trainer.py)
- [swift/rlhf_trainers/ppo_trainer.py](swift/rlhf_trainers/ppo_trainer.py)
- [swift/rlhf_trainers/reward_trainer.py](swift/rlhf_trainers/reward_trainer.py)
- [swift/rlhf_trainers/rlhf_mixin.py](swift/rlhf_trainers/rlhf_mixin.py)
- [tests/general/test_selective_log_softmax.py](tests/general/test_selective_log_softmax.py)
- [tests/test_align/test_dpo_exo_loss.py](tests/test_align/test_dpo_exo_loss.py)
- [tests/test_align/test_rlhf_loss.py](tests/test_align/test_rlhf_loss.py)
- [tests/utils/test_dpo_discopop_loss.py](tests/utils/test_dpo_discopop_loss.py)
- [tests/utils/test_dpo_precompute.py](tests/utils/test_dpo_precompute.py)

</details>



This page documents offline preference optimization methods available in `ms-swift`: **DPO**, **KTO**, **CPO**, **SimPO**, and **ORPO**. These methods train directly from pre-collected preference datasets without requiring online model rollouts. For online RL methods (PPO, GRPO), refer to [docs/source_en/Instruction/RLHF.md:67]() and [docs/source_en/Instruction/RLHF.md:15](). For GKD, see [docs/source_en/Instruction/RLHF.md:9](). For dataset formatting, see [docs/source_en/Instruction/RLHF.md:5](). For PEFT adapter configuration, see [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:49]().

Sources: [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:49](), [docs/source_en/Instruction/RLHF.md:5]()

---

## Overview

All offline RLHF methods share a unified CLI entry point (`swift rlhf`) and argument structure, selected via `--rlhf_type`. They differ in their objective functions, required dataset formats, hyperparameters, and dispatched trainer classes.

`ms-swift` wraps Hugging Face TRL trainer implementations using `SwiftMixin` and `RLHFTrainerMixin` to handle template decoding, PEFT integration, distributed execution, and uniform configuration.

Sources: [swift/rlhf_trainers/rlhf_mixin.py:20-47](), [swift/rlhf_trainers/dpo_trainer.py:49]()

---

## Invocation and Trainer Dispatch

Offline methods are launched via `swift rlhf`. The `--rlhf_type` argument maps to specific trainer classes across standard PyTorch/DeepSpeed and Megatron execution paths.

| `--rlhf_type` | Method | Input Format | Standard Trainer | Megatron Trainer |
|---|---|---|---|---|
| `dpo` | Direct Preference Optimization | Chosen/Rejected pairs | `DPOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49]() | `MegatronDPOTrainer` [swift/megatron/trainers/dpo_trainer.py:29]() |
| `kto` | Kahneman-Tversky Optimization | Single response + binary label | `KTOTrainer` [swift/rlhf_trainers/kto_trainer.py:10]() | `MegatronKTOTrainer` [swift/megatron/trainers/kto_trainer.py:38]() |
| `cpo` | Contrastive Preference Optimization | Chosen/Rejected pairs | `CPOTrainer` | — |
| `simpo` | Simple Preference Optimization | Chosen/Rejected pairs | `SimPOTrainer` | — |
| `orpo` | Odds Ratio Preference Optimization | Chosen/Rejected pairs | `ORPOTrainer` | — |

Sources: [swift/rlhf_trainers/dpo_trainer.py:49](), [swift/rlhf_trainers/kto_trainer.py:10](), [swift/megatron/trainers/dpo_trainer.py:29](), [swift/megatron/trainers/kto_trainer.py:38]()

---

## System Architecture: CLI to Code Entities

The following diagram maps natural language commands to codebase entities involved in offline RLHF processing.

**Diagram: Offline RLHF Dispatch and Code Sourcing**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CMD["swift rlhf --rlhf_type dpo"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PIPE["SwiftRLHF Pipeline\nswift/pipelines/train/rlhf.py"]
        MIXIN["RLHFTrainerMixin\nswift/rlhf_trainers/rlhf_mixin.py"]
        DPO_T["DPOTrainer\nswift/rlhf_trainers/dpo_trainer.py"]
        KTO_T["KTOTrainer\nswift/rlhf_trainers/kto_trainer.py"]
        MEG_DPO["MegatronDPOTrainer\nswift/megatron/trainers/dpo_trainer.py"]
        MEG_KTO["MegatronKTOTrainer\nswift/megatron/trainers/kto_trainer.py"]
    end

    CMD --> PIPE
    PIPE --> DPO_T
    PIPE --> KTO_T
    PIPE -- "Megatron Backend" --> MEG_DPO
    PIPE -- "Megatron Backend" --> MEG_KTO
    DPO_T --> MIXIN
    KTO_T --> MIXIN
```

Sources: [swift/rlhf_trainers/rlhf_mixin.py:20-22](), [swift/rlhf_trainers/dpo_trainer.py:49](), [swift/megatron/trainers/dpo_trainer.py:29](), [swift/megatron/trainers/kto_trainer.py:38]()

---

## Dataset Formats and Preprocessing

Dataset requirements vary based on the preference optimization objective:

### Paired Datasets (DPO, CPO, SimPO, ORPO)
Require chosen and rejected completions for each prompt ($x, y_w, y_l$). `RLHFTrainerMixin.concatenated_forward` processes chosen and rejected inputs in a single batched forward pass to maximize hardware utilization [swift/rlhf_trainers/rlhf_mixin.py:84-119](). For `ORPOTrainer`, labels pass through as `concatenated_input_ids` [swift/rlhf_trainers/rlhf_mixin.py:103-104]().

### KTO Datasets (Binary Labeled Responses)
KTO operates on individual responses with a binary label ($x, y, \text{label}$) indicating desirable (`true`) or undesirable (`false`) alignment [docs/source_en/Instruction/RLHF.md:10](). `KTOTrainer` and `MegatronKTOTrainer` split batches into chosen and rejected subsets based on the boolean label tensor [swift/rlhf_trainers/kto_trainer.py:63-68]().

Sources: [docs/source_en/Instruction/RLHF.md:8-11](), [swift/rlhf_trainers/rlhf_mixin.py:84-119](), [swift/rlhf_trainers/kto_trainer.py:63-68]()

---

## Implementation Details and Hyperparameters

### DPO (Direct Preference Optimization)
`DPOTrainer` computes implicit rewards by contrasting policy log-probabilities against a frozen reference model.
- **Reference Model**: `precompute_ref_log_probs=True` is disabled in `ms-swift`; reference log-probabilities are calculated dynamically during training [docs/source_en/Instruction/RLHF.md:23]().
- **Loss Types**: Configured via `--loss_type`, supporting `sigmoid`, `hinge`, `ipo`, `bco_pair`, `sppo_hard`, `nca_pair`, `apo_zero`, and `apo_down` [swift/rlhf_trainers/dpo_trainer.py:67-71]().
- **Hyperparameters**: `--beta` (KL penalty coefficient, default `0.1`), `--label_smoothing`, and `--rpo_alpha` (Relative Preference Optimization SFT loss mixing term) [docs/source_en/Instruction/RLHF.md:25-37]().

### KTO (Kahneman-Tversky Optimization)
`KTOTrainer` implements utility-weighted loss functions without requiring paired preference data.
- **Hyperparameters**: `--beta`, `--desirable_weight` ($\lambda_D$, default `1.0`), and `--undesirable_weight` ($\lambda_U$, default `1.0`) [docs/source_en/Instruction/RLHF.md:95-99]().
- **KL Calculation**: Controlled via `--calculate_KL` to determine divergence against the reference distribution [swift/rlhf_trainers/kto_trainer.py:35]().

Sources: [docs/source_en/Instruction/RLHF.md:23-37](), [docs/source_en/Instruction/RLHF.md:95-99](), [swift/rlhf_trainers/dpo_trainer.py:67-71](), [swift/rlhf_trainers/kto_trainer.py:31-36]()

---

## Training Pipeline and Reference Model Handling

Offline methods require coordinating an active policy model and a frozen reference model.

**Diagram: Policy and Reference Model Interaction Flow**

```mermaid
sequenceDiagram
    participant ActivePolicy as "PolicyModel\n(Active Weights)"
    participant FrozenRef as "ReferenceModel\n(Frozen Weights)"
    participant Mixin as "RLHFTrainerMixin\nswift/rlhf_trainers/rlhf_mixin.py"
    participant LossFn as "Loss Function\n(e.g., dpo_loss)"

    Mixin->>ActivePolicy: "concatenated_forward(chosen + rejected)"
    ActivePolicy-->>Mixin: "policy_logits"
    Mixin->>FrozenRef: "concatenated_forward(chosen + rejected)"
    FrozenRef-->>Mixin: "ref_logits"
    Mixin->>LossFn: "Compute logps & reward margins"
    LossFn-->>Mixin: "scalar_loss"
```

In standard backends, `RLHFTrainerMixin` prepares `ref_model` with DeepSpeed ZeRO partitioning or accelerator evaluation mode [swift/rlhf_trainers/rlhf_mixin.py:50-57](). In Megatron, `null_ref_context` manages reference weights during pipeline parallel forward passes [swift/megatron/trainers/dpo_trainer.py:84-85]().

Sources: [swift/rlhf_trainers/rlhf_mixin.py:50-57](), [swift/megatron/trainers/dpo_trainer.py:84-85]()

---

## Advanced Loss Utilities and Sequence Parallelism

### Per-Token Log-Probabilities
`RLHFTrainerMixin.get_per_token_logps` extracts token-level log probabilities. It integrates:
- **Sequence Parallelism**: Synchronization across parallel ranks via `GatherLoss` [swift/rlhf_trainers/rlhf_mixin.py:16]().
- **Padding Masks**: Disregarding pad tokens using `label_pad_token_id` (`-100`) [swift/rlhf_trainers/rlhf_mixin.py:44]().

### Padding-Free and Packed Training
When training with padding-free sequence packing, `_packed_sequence_sum` aggregates contiguous token statistics according to cumulative sequence lengths (`cu_seqlens`) without explicit padding tensors [swift/rlhf_trainers/rlhf_mixin.py:137-141]().

Sources: [swift/rlhf_trainers/rlhf_mixin.py:16](), [swift/rlhf_trainers/rlhf_mixin.py:44](), [swift/rlhf_trainers/rlhf_mixin.py:137-141]()

---

