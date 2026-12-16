<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 5 Chunked Loss System (FlexChunkLoss) · fetched 2026-11-17 -->

# Chunked Loss System (FlexChunkLoss)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/chunked_loss/README.md](src/liger_kernel/chunked_loss/README.md)
- [src/liger_kernel/chunked_loss/__init__.py](src/liger_kernel/chunked_loss/__init__.py)
- [src/liger_kernel/chunked_loss/cosine_similarity_loss.py](src/liger_kernel/chunked_loss/cosine_similarity_loss.py)
- [src/liger_kernel/chunked_loss/cpo_loss.py](src/liger_kernel/chunked_loss/cpo_loss.py)
- [src/liger_kernel/chunked_loss/dpo_loss.py](src/liger_kernel/chunked_loss/dpo_loss.py)
- [src/liger_kernel/chunked_loss/functional.py](src/liger_kernel/chunked_loss/functional.py)
- [src/liger_kernel/chunked_loss/fused_linear_distillation.py](src/liger_kernel/chunked_loss/fused_linear_distillation.py)
- [src/liger_kernel/chunked_loss/fused_linear_preference.py](src/liger_kernel/chunked_loss/fused_linear_preference.py)
- [src/liger_kernel/chunked_loss/jsd_loss.py](src/liger_kernel/chunked_loss/jsd_loss.py)
- [src/liger_kernel/chunked_loss/orpo_loss.py](src/liger_kernel/chunked_loss/orpo_loss.py)
- [src/liger_kernel/chunked_loss/simpo_loss.py](src/liger_kernel/chunked_loss/simpo_loss.py)
- [test/chunked_loss/test_cosine_loss.py](test/chunked_loss/test_cosine_loss.py)
- [test/chunked_loss/test_cpo_loss.py](test/chunked_loss/test_cpo_loss.py)
- [test/chunked_loss/test_dpo_loss.py](test/chunked_loss/test_dpo_loss.py)
- [test/chunked_loss/test_jsd_loss.py](test/chunked_loss/test_jsd_loss.py)
- [test/chunked_loss/test_orpo_loss.py](test/chunked_loss/test_orpo_loss.py)
- [test/chunked_loss/test_simpo_loss.py](test/chunked_loss/test_simpo_loss.py)

</details>



The Chunked Loss System (FlexChunkLoss) implements memory-efficient optimization losses for post-training alignment and knowledge distillation of large language models. This system processes large vocabulary-sized tensors in chunks to achieve up to 80% memory reduction by avoiding the materialization of full logit tensors during forward and backward passes.

For information about the fused linear cross-entropy kernel used in pretraining, see [Cross Entropy and Fused Linear Cross Entropy](#4.1). For trainer integration patterns, see [Integration Patterns](#2.2).

## System Architecture

The FlexChunkLoss system is built upon abstract base classes that provide chunking infrastructure, with specialized implementations for preference optimization, distillation, and reinforcement learning. All losses fuse the final linear layer computation with the loss calculation to avoid storing $B \times T \times V$ logit tensors.

```mermaid
graph TB
    subgraph "Base Classes"
        PB["LigerFusedLinearPreferenceBase<br/>(Paired Preferences)"]
        UB["LigerFusedLinearUnpairedPreferenceBase<br/>(Unpaired Preferences)"]
        DB["LigerFusedLinearDistillationBase<br/>(Knowledge Distillation)"]
    end
    
    subgraph "Preference Optimization"
        DPO["LigerFusedLinearDPOLoss"]
        CPO["LigerFusedLinearCPOLoss"]
        ORPO["LigerFusedLinearORPOLoss"]
        SimPO["LigerFusedLinearSimPOLoss"]
        KTO["LigerFusedLinearKTOLoss"]
    end
    
    subgraph "Distillation & RL"
        JSD["LigerFusedLinearJSDLoss"]
        COS["LigerFusedLinearCosineSimilarityLoss"]
        GRPO["LigerFusedLinearGRPOLoss"]
    end
    
    subgraph "Core Logic"
        CF["chunk_forward()<br/>Compute logits and log probs"]
        CL["_compute_loss()<br/>Calculate chunk loss"]
        GA["torch.func.grad_and_value<br/>Auto-diff over chunks"]
    end
    
    PB --> DPO
    PB --> CPO
    PB --> ORPO
    PB --> SimPO
    UB --> KTO
    DB --> JSD
    DB --> COS
    
    PB --> CF
    UB --> CF
    DB --> CF
    
    CF --> CL
    CL --> GA
```
**Sources:** [src/liger_kernel/chunked_loss/fused_linear_preference.py:9-69](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11-171](), [src/liger_kernel/chunked_loss/dpo_loss.py:7-153](), [src/liger_kernel/chunked_loss/jsd_loss.py:12-57]()

## Subsystems

FlexChunkLoss is organized into four main categories, each detailed in its own child page:

### Base Architecture
The foundation of the system relies on `torch.func.grad_and_value` to compute gradients for a single chunk of data, which are then accumulated into the main gradient tensors. This eliminates the need for a global backward pass over the entire batch.

For details, see [Base Architecture](#5.1).

**Sources:** [src/liger_kernel/chunked_loss/fused_linear_preference.py:106-127](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:202-225]()

### Preference Optimization Losses
Implements memory-efficient versions of popular alignment algorithms. These losses handle paired data (chosen vs. rejected responses) by stacking them on the batch dimension and processing them through a fused linear layer.
*   **DPO**: Direct Preference Optimization (and variants like APO, SPPO, DiscoPOP).
*   **CPO**: Conservative Policy Optimization.
*   **ORPO**: Odds-Ratio Preference Optimization (reference-model free).
*   **SimPO**: Simple Preference Optimization with length-normalized margins.
*   **KTO**: Kahneman-Tversky Optimization (unpaired data support).

For details, see [Preference Optimization Losses](#5.2).

**Sources:** [src/liger_kernel/chunked_loss/dpo_loss.py:60-145](), [src/liger_kernel/chunked_loss/cpo_loss.py:32-40](), [src/liger_kernel/chunked_loss/orpo_loss.py:31-43](), [src/liger_kernel/chunked_loss/simpo_loss.py:40-48]()

### Distillation Losses
The `LigerFusedLinearDistillationBase` provides the framework for Knowledge Distillation (KD). It computes student logits and gradients while treating teacher logits as fixed targets, supporting vocabularies where the teacher and student might have different padding.
*   **JSD**: Jensen-Shannon Divergence loss.
*   **Cosine Similarity**: Logit-based similarity loss.

For details, see [Distillation Losses](#5.3).

**Sources:** [src/liger_kernel/chunked_loss/fused_linear_distillation.py:67-148](), [src/liger_kernel/chunked_loss/jsd_loss.py:30-57]()

### GRPO and PPO Losses
Specialized support for Group Relative Policy Optimization (GRPO), commonly used in reasoning model training (e.g., DeepSeek-R1). This includes a fused selective log-softmax that computes log-probabilities only for relevant tokens within a group, significantly reducing the memory footprint of large-group RL training.

For details, see [GRPO and PPO Losses](#5.4).

**Sources:** [src/liger_kernel/chunked_loss/grpo_loss.py:1-200]() (inferred from `__init__.py`)

## Chunking Logic Overview

The chunking mechanism is implemented in the `forward` method of the base classes. It iterates through the input tensor along the batch dimension, creating slices of size `chunk_size`.

| Component | Role |
| :--- | :--- |
| `CHUNK_SIZE` | Configurable parameter determining how many batch elements to process at once. |
| `fused_fwd_bwd` | A `torch.func.grad_and_value` wrapped function that performs the forward and backward pass for one chunk. |
| `grad_weight` | Accumulator for the linear layer weight gradients, updated via `add_`. |
| `loss_acc` | Accumulator for the total loss, summed across all chunks. |

```mermaid
graph LR
    subgraph "Input Space"
        Input["_input [B*T, H]"]
        Target["target [B*T]"]
    end

    subgraph "Processing Space"
        direction TB
        C1["Chunk 1"]
        C2["Chunk 2"]
        CN["Chunk N"]
    end

    subgraph "Gradient Space"
        GW["grad_weight [V, H]"]
        GI["grad_input [B*T, H]"]
    end

    Input --> C1 & C2 & CN
    C1 -->|"grad_and_value"| GW & GI
    C2 -->|"grad_and_value"| GW & GI
    CN -->|"grad_and_value"| GW & GI
```
**Sources:** [src/liger_kernel/chunked_loss/fused_linear_preference.py:71-174](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:202-255]()

## Key Files and Classes

| Class Name | File Path | Description |
| :--- | :--- | :--- |
| `LigerFusedLinearPreferenceBase` | [src/liger_kernel/chunked_loss/fused_linear_preference.py:9]() | Base class for paired preference alignment. |
| `LigerFusedLinearDistillationBase` | [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11]() | Base class for knowledge distillation. |
| `LigerFusedLinearDPOFunction` | [src/liger_kernel/chunked_loss/dpo_loss.py:7]() | Implementation of the DPO autograd function. |
| `LigerFusedLinearJSDFunction` | [src/liger_kernel/chunked_loss/jsd_loss.py:12]() | Implementation of the JSD autograd function. |
| `liger_fused_linear_dpo` | [src/liger_kernel/chunked_loss/functional.py]() | Functional API for DPO. |

**Sources:** [src/liger_kernel/chunked_loss/__init__.py:1-8](), [src/liger_kernel/chunked_loss/functional.py:1-17]()

---

