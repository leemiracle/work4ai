<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page Knowledge Distillation (GKD) · fetched 2026-11-19 -->

# Knowledge Distillation (GKD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Distillation.md](docs/source/Instruction/Distillation.md)
- [docs/source_en/Instruction/Distillation.md](docs/source_en/Instruction/Distillation.md)
- [swift/megatron/trainers/gkd_trainer.py](swift/megatron/trainers/gkd_trainer.py)
- [swift/megatron/trainers/grpo_trainer.py](swift/megatron/trainers/grpo_trainer.py)
- [swift/megatron/trainers/rollout_mixin.py](swift/megatron/trainers/rollout_mixin.py)
- [swift/pipelines/infer/rollout.py](swift/pipelines/infer/rollout.py)
- [swift/pipelines/train/rlhf.py](swift/pipelines/train/rlhf.py)
- [swift/ray/megatron/gkd_trainer.py](swift/ray/megatron/gkd_trainer.py)
- [swift/ray/megatron/grpo_trainer.py](swift/ray/megatron/grpo_trainer.py)
- [swift/rl_core/data.py](swift/rl_core/data.py)
- [swift/rlhf_trainers/gkd_helpers.py](swift/rlhf_trainers/gkd_helpers.py)
- [swift/rlhf_trainers/gkd_trainer.py](swift/rlhf_trainers/gkd_trainer.py)
- [swift/rlhf_trainers/grpo_trainer.py](swift/rlhf_trainers/grpo_trainer.py)
- [swift/rlhf_trainers/rollout_mixin.py](swift/rlhf_trainers/rollout_mixin.py)
- [swift/rlhf_trainers/utils.py](swift/rlhf_trainers/utils.py)
- [swift/rlhf_trainers/vllm_client.py](swift/rlhf_trainers/vllm_client.py)
- [swift/utils/import_utils.py](swift/utils/import_utils.py)
- [tests/train/test_vllm_weight_sync.py](tests/train/test_vllm_weight_sync.py)
- [tests/utils/test_import_utils.py](tests/utils/test_import_utils.py)
- [tests/utils/test_teacher_adapters.py](tests/utils/test_teacher_adapters.py)

</details>



This page covers **Generalized Knowledge Distillation (GKD)** and its self-distillation variants (including OPSD, RLSD, and SDAR) as implemented in `ms-swift`: their loss functions, teacher adapters, training modes, and how they differ from standard Supervised Fine-Tuning (SFT). GKD is accessible via `swift rlhf --rlhf_type gkd`. For an overview of all RLHF methods, see [4.3](). For GRPO-specific details, see [4.3.1]().

---

## 1. Overview and Scope

Standard SFT trains models on discrete ground-truth labels using cross-entropy loss, which punishes any deviation from the target token regardless of probability mass elsewhere [docs/source_en/Megatron-SWIFT/GKD.md:28-29](). In contrast, Knowledge Distillation (GKD) transfers soft probability distributions from a **teacher model** to a **student model** across the entire vocabulary at each token position [docs/source_en/Megatron-SWIFT/GKD.md:5-6](). 

`ms-swift` implements GKD via `GKDTrainer` (`[swift/rlhf_trainers/gkd_trainer.py:50-54]()`) and `MegatronGKDTrainer` (`[swift/megatron/trainers/gkd_trainer.py:32-35]()`), supporting:
- **Online (On-Policy) Generation**: Using `vLLM` rollout engines to have the student generate responses dynamically during training (`[swift/rlhf_trainers/gkd_trainer.py:73-74]()`, `[swift/megatron/trainers/gkd_trainer.py:63-64]()`).
- **Self-Distillation Variants**: OPSD (On-Policy Self-Distillation), RLSD (Reinforcement Learning Self-Distillation), and SDAR (Self-Distillation with Advantage Reweighting) (`[swift/rlhf_trainers/gkd_helpers.py:23-48]()`, `[swift/rl_core/advantage.py:42-44]()`).
- **Teacher Adapters**: Leveraging frozen teacher models, external API endpoints, or base models via adapter disabling (`[swift/megatron/trainers/gkd_trainer.py:44-46]()`, `[swift/rlhf_trainers/gkd_trainer.py:57-58]()`).

Sources: [swift/rlhf_trainers/gkd_trainer.py:50-54](), [swift/megatron/trainers/gkd_trainer.py:32-35](), [swift/rlhf_trainers/gkd_helpers.py:23-48]()

---

## 2. Loss Function and JSD Divergence

The core optimization objective in GKD is a generalized Jensen-Shannon Divergence (JSD) loss between student logits $P_S$ and teacher logits $P_T$, parameterized by the interpolation coefficient $\beta \in [0, 1]$ (`[swift/megatron/trainers/gkd_trainer.py:39-42]()`, `[swift/rlhf_trainers/gkd_loss.py:46-95]()`):

$$D_{\text{JSD}(\beta)}(P_T, P_S) = \beta \cdot \text{KL}(P_T \| M) + (1-\beta) \cdot \text{KL}(P_S \| M)$$

where the mixture distribution is $M = \beta \cdot P_T + (1-\beta) \cdot P_S$.

| $\beta$ Value | Divergence Type | Behavior & Focus |
|---|---|---|
| `0.0` | Forward KL | Mode-covering: student covers the full teacher distribution (`[docs/source_en/Megatron-SWIFT/GKD.md:28]()`) |
| `0.5` | Symmetric JSD | Balanced interpolation between mode-covering and mode-seeking (Default, `[docs/source_en/Megatron-SWIFT/GKD.md:29]()`) |
| `1.0` | Reverse KL | Mode-seeking: student concentrates on teacher's probability peaks (`[docs/source_en/Megatron-SWIFT/GKD.md:29]()`) |

When using local teachers, `ms-swift` integrates with `liger_kernel` via `LigerFusedLinearJSDLoss` for memory-efficient fused JSD computation (`[swift/rlhf_trainers/gkd_trainer.py:29-33]`, `[swift/rlhf_trainers/gkd_trainer.py:146-151]()`).

Sources: [swift/rlhf_trainers/gkd_loss.py:46-95](), [swift/megatron/trainers/gkd_trainer.py:39-42](), [swift/rlhf_trainers/gkd_trainer.py:29-33]()

---

## 3. Teacher Adapters and Self-Distillation

GKD supports multiple configurations for obtaining teacher distributions:

1. **Explicit Teacher Model**: A separate model loaded via `--teacher_model` with optional `--teacher_adapters` (`[swift/pipelines/train/rlhf.py:89-106]()`).
2. **External Teacher API**: Fetching top-$k$ logprobs from an external vLLM server via `build_teacher_requests` and `assemble_teacher_output` (`[swift/rlhf_trainers/gkd_helpers.py:83-140]()`).
3. **Self-Distillation**: Using the student model itself as a teacher. In Megatron and HF trainers, this is activated via `disable_adapter()` on the student model, avoiding the memory overhead of loading a second full model (`[swift/megatron/trainers/gkd_trainer.py:44-46]`, `[swift/pipelines/train/rlhf.py:126-145]()`).

Sources: [swift/pipelines/train/rlhf.py:89-145](), [swift/rlhf_trainers/gkd_helpers.py:83-140](), [swift/megatron/trainers/gkd_trainer.py:44-46]()

---

## 4. Self-Distillation Variants (OPSD, RLSD, SDAR)

In addition to standard token-level JSD distillation, `ms-swift` implements specialized self-distillation algorithms:

- **OPSD (On-Policy Self-Distillation)**: Encodes a privileged "teacher view" (`teacher_prompt` + shared on-policy response) separately from the student view (`[swift/rlhf_trainers/gkd_helpers.py:23-48]`, `[swift/rlhf_trainers/gkd_helpers.py:65-80]()`). The student generates tokens on-policy, but the teacher evaluates them under a more informative prompt context.
- **RLSD (Reinforcement Learning Self-Distillation)**: Applies reinforcement learning reweighting adjustments to distillation samples via `apply_rlsd_reweight` (`[swift/rl_core/advantage.py:42-44]()`).
- **SDAR (Self-Distillation with Advantage Reweighting)**: Computes specialized loss scaling using advantage estimates via `compute_sdar_loss` (`[swift/rl_core/advantage.py:42-44]()`).

Sources: [swift/rlhf_trainers/gkd_helpers.py:23-80](), [swift/rl_core/advantage.py:42-44]()

---

## 5. Data Flow and Training Modes

Training steps alternate between on-policy generation and dataset off-policy loading based on the probability parameter `lmbda` (`[swift/megatron/trainers/gkd_trainer.py:42]`, `[swift/megatron/trainers/gkd_trainer.py:133-157]()`):

```mermaid
flowchart TD
    A["_determine_data_source() (swift/megatron/trainers/gkd_trainer.py)"] --> B{"random() < lmbda?"}
    B -- "Yes" --> C{"use_vllm enabled?"}
    C -- "Yes" --> D["DataSource.STUDENT\n(On-Policy generation via vLLM)"]
    C -- "No" --> E["DataSource.DATASET\n(Fallback with warning)"]
    B -- "No" --> F["DataSource.DATASET\n(Off-Policy dataset responses)"]
```
Sources: [swift/megatron/trainers/gkd_trainer.py:133-157](), [swift/rlhf_trainers/gkd_loss.py:18-21]()

### Code Entity Association (Natural Language to Code Space)

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Prompt["User Prompt & Context"]
        Response["Student / Teacher Response"]
    end

    subgraph "Code Entity Space"
        Sample["GKDSample / OnPolicySample (swift/rl_core/data.py)"]
        Encoder["encode_gkd_samples (swift/rlhf_trainers/gkd_helpers.py)"]
        Trainer["GKDTrainer.compute_loss (swift/rlhf_trainers/gkd_trainer.py)"]
        Loss["gkd_loss (swift/rlhf_trainers/gkd_loss.py)"]
    end

    Prompt --> Sample
    Sample --> Encoder
    Encoder --> Trainer
    Trainer --> Loss
    Loss --> Response
```
Sources: [swift/rl_core/data.py:100-120](), [swift/rlhf_trainers/gkd_helpers.py:51-80](), [swift/rlhf_trainers/gkd_trainer.py:117-155](), [swift/rlhf_trainers/gkd_loss.py:46-50]()

---

## 6. Configuration Parameters

The GKD subsystem is configured via `RLHFArguments` (`[swift/arguments/rlhf_args.py:41-90]()`) and exposed through CLI flags under `swift rlhf --rlhf_type gkd`:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `--rlhf_type` | `str` | `gkd` | Must be set to `gkd` to launch distillation training (`[swift/pipelines/train/rlhf.py:24-25]()`). |
| `--teacher_model` | `str` | `None` | Path or model ID for the teacher model (`[swift/pipelines/train/rlhf.py:64-98]()`). |
| `--teacher_model_server` | `str` | `None` | External API URL for fetching teacher logprobs (`[swift/rlhf_trainers/gkd_trainer.py:57-58]()`). |
| `--beta` | `float` | `0.5` | JSD interpolation parameter $\beta$ (`[swift/megatron/trainers/gkd_trainer.py:40]()`). |
| `--lmbda` | `float` | `0.5` | On-policy sampling probability $\lambda$ (`[swift/megatron/trainers/gkd_trainer.py:42]()`). |
| `--temperature` | `float` | `0.9` | Temperature scaling factor for logits (`[swift/megatron/trainers/gkd_trainer.py:41]()`). |
| `--sft_alpha` | `float` | `0.0` | Weight coefficient for supplementary SFT loss (`[swift/megatron/trainers/gkd_trainer.py:47]()`). |
| `--gkd_logits_topk` | `int` | `None` | Restrict teacher logprobs to top-$k$ elements (`[swift/megatron/trainers/gkd_trainer.py:50]()`). |

Sources: [swift/arguments/rlhf_args.py:41-90](), [swift/pipelines/train/rlhf.py:24-98](), [swift/megatron/trainers/gkd_trainer.py:39-50]()

---

