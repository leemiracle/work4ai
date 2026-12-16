<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanochat · page 5 Optimization System · fetched 2026-11-26 -->

# Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/optim.py](nanochat/optim.py)

</details>



**Purpose**: This document covers the hybrid optimization system in `nanochat`, which combines the **Muon** optimizer for matrix parameters with **AdamW** for embeddings and scalars. It details the core algorithms (Polar Express orthogonalization, NorMuon variance reduction, cautious weight decay), parameter grouping strategies, and the distributed implementation using ZeRO-2-style optimizer state sharding.

The system is implemented in `nanochat/optim.py`, providing both single-GPU (`MuonAdamW`) and distributed (`DistMuonAdamW`) versions [nanochat/optim.py:1-10]().

---

## Hybrid Optimizer Architecture

The optimization system splits parameters into groups based on their shape and role, applying different algorithms to each to maximize training efficiency.

### Optimizer Selection Logic

```mermaid
graph TB
    subgraph "GPT Model Structure"
    WTE["wte (Embedding) [nanochat/gpt.py:175]"]
    LM_HEAD["lm_head (Linear) [nanochat/gpt.py:202]"]
    BLOCKS["Transformer Blocks [nanochat/gpt.py:156]"]
    end

    WTE -->|"AdamW Group"| ADAMW["adamw_step_fused [nanochat/optim.py:24]"]
    LM_HEAD -->|"Muon Group"| MUON["muon_step_fused [nanochat/optim.py:112]"]
    BLOCKS -->|"Linear Weights"| MUON
    BLOCKS -->|"Scalars/Norms"| ADAMW
    
    subgraph "Muon Pipeline [nanochat/optim.py:112-155]"
    MUON --> MOMENTUM_M["Nesterov Momentum"]
    MOMENTUM_M --> EQUIL["MuonEq Row Equilibration"]
    EQUIL --> POLAR["Polar Express Orthogonalization"]
    POLAR --> NORMUON["NorMuon Variance Reduction"]
    NORMUON --> CAUTIOUS["Cautious Update/WD"]
    end
    
    subgraph "AdamW Pipeline [nanochat/optim.py:24-64]"
    ADAMW --> WD_DECOUPLE["Decoupled Weight Decay"]
    WD_DECOUPLE --> MOMENTUM_A["Momentum lerp_"]
    MOMENTUM_A --> ADAPTIVE["Second Moment lerp_"]
    ADAPTIVE --> BIAS_CORR["Bias Correction & Update"]
    end
```

**Sources**: [nanochat/optim.py:1-10](), [nanochat/optim.py:24-64](), [nanochat/optim.py:112-155](), [nanochat/gpt.py:175-202]()

### Parameter Groups

The grouping is typically performed by examining `param.ndim` and the parameter name. Matrix parameters (2D) are optimized via Muon, while embeddings and 1D/0D parameters use AdamW.

| Parameter Type | Group | Implementation Details |
|---|---|---|
| **Linear Weights** | Muon | `c_q`, `c_k`, `c_v`, `c_proj`, `c_fc`, `lm_head`. Uses orthogonalization. |
| **Embeddings** | AdamW | `wte`, `value_embeds`. Typically high learning rate. |
| **Scalars/Biases** | AdamW | `ve_gate`, `resid_scale`, `norm` scales. No weight decay usually. |

For details, see [Parameter Groups and Learning Rate Scaling](#5.2).

**Sources**: [nanochat/optim.py:158-183](), [nanochat/gpt.py:77-82](), [nanochat/gpt.py:134-135](), [scripts/base_train.py:145-163]()

---

## Core Optimization Algorithms

### 1. Muon: Orthogonalized SGD
Muon replaces standard updates with the nearest orthogonal matrix. This prevents feature collapse and ensures that updates across different dimensions remain uncorrelated.

*   **Nesterov Momentum**: Applied before orthogonalization to maintain directional consistency [nanochat/optim.py:130-133]().
*   **MuonEq Row Equilibration**: Rescales each row to the mean row norm to improve the conditioning of the spectrum entering orthogonalization [nanochat/optim.py:138-141]().
*   **Polar Express**: An iterative method (5 iterations) using precomputed `polar_express_coeffs` to compute the orthogonal update [nanochat/optim.py:102-108](), [nanochat/optim.py:143-147]().
*   **NorMuon**: A variance reduction technique that normalizes update scales per-neuron (row or column) based on historical variance [nanochat/optim.py:84-87](), [nanochat/optim.py:149-152]().
*   **Cautious Update**: Only applies the update if the update and the gradient have the same sign (cautious optimizer logic) [nanochat/optim.py:154-155]().

### 2. AdamW: Fused Adaptive Optimizer
For non-matrix parameters, a standard AdamW implementation is used. It features:
*   **Fused Kernel**: The entire update (weight decay, momentum, bias correction) is wrapped in a `@torch.compile` block (`adamw_step_fused`) to eliminate Python overhead [nanochat/optim.py:23-64]().
*   **0-D CPU Tensors**: Hyperparameters (LR, betas, eps) are passed as 0-D tensors to avoid frequent `torch.compile` recompilations when values change during scheduling [nanochat/optim.py:29-34]().

For details, see [MuonAdamW Hybrid Optimizer](#5.1).

**Sources**: [nanochat/optim.py:24-155]()

---

## Distributed Optimizer (DistMuonAdamW)

The `DistMuonAdamW` class implements a memory-efficient distributed optimizer that shards optimizer states across available GPUs (ZeRO-2 style).

### Communication and Sharding Flow

```mermaid
graph TD
    subgraph "Distributed Pipeline [nanochat/optim.py:321-557]"
    GRAD["Full Gradients"] -- "dist.reduce_scatter" --> GS["Gradient Shards"]
    GS -- "muon_step_fused / adamw_step_fused" --> PS["Updated Param Shards"]
    PS -- "dist.all_gather" --> P_FULL["Full Parameters"]
    end

    subgraph "Code Entities"
    GS_ENTITY["self.sharded_grads [nanochat/optim.py:473]"]
    PS_ENTITY["self.sharded_params [nanochat/optim.py:473]"]
    MOM_BUFFER["self.momentum_buffers [nanochat/optim.py:476]"]
    end

    GS --- GS_ENTITY
    PS --- PS_ENTITY
    PS --- MOM_BUFFER
```

**Key Features**:
*   **Async Overlap**: Uses a three-phase execution (Launch Reduces → Wait/Compute/Launch Gathers → Wait Gathers) to overlap communication with computation [nanochat/optim.py:531-557]().
*   **Small Param Optimization**: Parameters with fewer than 1024 elements (like scalars) use `dist.all_reduce` and replicated states to avoid the overhead of sharding [nanochat/optim.py:393-409]().
*   **Buffer Reuse**: In Muon groups, gradients and parameters are stacked into contiguous buffers to perform collective communications efficiently [nanochat/optim.py:473-489]().

For details, see [Distributed Optimizer (DistMuonAdamW)](#5.3).

**Sources**: [nanochat/optim.py:321-557]()

---

## Learning Rate and Schedules

The optimization system employs a 3-phase schedule and heterogeneous learning rates based on the parameter group.

### LR Scaling and Schedules
*   **3-Phase Schedule**: Training follows a linear warmup, a constant LR phase, and a linear warmdown (decay) to a fraction of the peak LR [scripts/base_train.py:165-175]().
*   **Matrix LR**: The base learning rate for Muon, controlled by `--matrix-lr` [scripts/base_train.py:68]().
*   **Embedding/Scalar Scaling**: Embeddings and scalars often use a different LR scale, defined by `dmodel_lr_scale` or specific CLI flags [scripts/base_train.py:65-69]().
*   **Muon Momentum Ramping**: Muon momentum (`muon_beta1`) is often ramped during training to stabilize the early stages of orthogonalization [scripts/base_train.py:177-181]().

For details, see [Learning Rate and Weight Decay Schedules](#5.4).

**Sources**: [scripts/base_train.py:65-181](), [nanochat/optim.py:117-122]()

---

## Child Pages

- [MuonAdamW Hybrid Optimizer](#5.1) — Deep dive into the mathematical components (Polar Express, NorMuon, Cautious WD).
- [Parameter Groups and Learning Rate Scaling](#5.2) — Rationale and implementation of heterogeneous optimization.
- [Distributed Optimizer (DistMuonAdamW)](#5.3) — Implementation details of ZeRO-2 sharding and async communication.
- [Learning Rate and Weight Decay Schedules](#5.4) — Documentation of the 3-phase training schedule and momentum ramping.

---

