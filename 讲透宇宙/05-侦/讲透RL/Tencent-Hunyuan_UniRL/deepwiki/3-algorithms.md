<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 3 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [FlowDPPO/README.md](FlowDPPO/README.md)
- [README.md](README.md)

</details>



UniRL unifies Reinforcement Learning (RL) across multimodal domains by abstracting algorithm logic from model architectures. The framework supports four primary algorithm families: **GRPO** (and its flow-matching variants), **DRPO**, **FlowDPPO**, and **DiffusionNFT**.

All algorithms in UniRL implement the `StageAlgorithm` contract, which defines how an algorithm interacts with the training loop, handles multi-update replays, and manages policy anchors.

### The StageAlgorithm Contract

The `StageAlgorithm` base class [unirl/algorithms/base.py:11-45]() defines the interface for all RL methods. It manages the relationship between the policy being trained and the "anchor" (old policy) used for trust-region constraints.

| Attribute | Role |
| :--- | :--- |
| `anchor_fields` | List of fields (e.g., `sde_logp`, `sde_means`) to be frozen in the `RolloutSegment` before training. |
| `supports_multi_update` | Boolean indicating if the algorithm can perform multiple gradient steps per rollout batch. |
| `requires_ema_rollout` | Boolean indicating if rollouts should use an EMA version of the model (common in DiffusionNFT). |

**Algorithm Execution Flow**
The `TrainStack` [unirl/train/stack.py:15-30]() orchestrates the algorithm lifecycle through three primary hooks:
1.  **`prepare_segment`**: Called once per rollout batch to populate anchor fields (e.g., calculating the behavior policy's log-probs).
2.  **`compute_loss_and_backward`**: Called for every mini-batch to calculate the RL loss and execute backpropagation.
3.  **`on_rollout_end`**: Optional cleanup or state update after a full rollout-train cycle.

Sources: [unirl/algorithms/base.py:11-45](), [unirl/train/stack.py:134-165]()

---

### Algorithm Families

#### GRPO and FlowGRPO (DanceGRPO, MixGRPO)
**GRPO** (Group Relative Policy Optimization) is the default algorithm for Autoregressive (AR) models, utilizing a critic-free approach where advantages are computed relative to a group of completions for the same prompt. **FlowGRPO** (also known as **DanceGRPO** or **MixGRPO** in specific recipes) extends this logic to Diffusion models by treating the SDE denoising steps as a sequence of actions, applying PPO-style ratio clipping to the transition probabilities.

For details, see [GRPO and FlowGRPO (DanceGRPO, MixGRPO)](#3.1).

#### DRPO: Divergence-Regularized Policy Optimization
**DRPO** is a specialized algorithm for LLM training that replaces the hard ratio clipping of PPO/GRPO with a smooth, advantage-weighted quadratic regularizer. It addresses the "long-tail" vocabulary problem where rare tokens can cause destabilizingly large importance ratios even with small probability shifts.

For details, see [DRPO: Divergence-Regularized Policy Optimization](#3.2).

#### FlowDPPO and DiffusionNFT
These algorithms focus on high-fidelity Diffusion model alignment:
*   **FlowDPPO**: Implements a Divergence Proximal Policy Optimization using an exact Gaussian KL-divergence mask instead of uniform clipping, providing a mathematically grounded trust region for flow-matching models.
*   **DiffusionNFT**: A ratio-free algorithm that uses a "Noise Fine-Tuning" approach. It minimizes the reconstruction MSE between the trained model and a reward-weighted noise target, often utilizing a dual-adapter EMA architecture.

For details, see [FlowDPPO and DiffusionNFT](#3.3).

---

### Mapping Algorithms to Code Entities

The following diagram illustrates how the abstract algorithm concepts map to specific classes and data structures within the UniRL codebase.

**Algorithm Architecture: Concept to Code Map**
```mermaid
graph TD
    subgraph "Algorithm Logic (unirl/algorithms/)"
        BASE["StageAlgorithm (base.py)"]
        GRPO_C["GRPO (grpo.py)"]
        DRPO_C["DRPO (drpo.py)"]
        FDPPO_C["FlowDPPO (flowdppo.py)"]
        NFT_C["DiffusionNFT (diffusion_nft.py)"]
    end

    subgraph "Data Entities (unirl/types/)"
        SEG["RolloutSegment"]
        TRACK["RolloutTrack"]
        COND["Conditions"]
    end

    subgraph "Execution (unirl/train/)"
        STACK["TrainStack"]
    end

    BASE -- "defines" --> SEG
    STACK -- "calls prepare_segment()" --> BASE
    STACK -- "calls compute_loss_and_backward()" --> GRPO_C
    STACK -- "calls compute_loss_and_backward()" --> DRPO_C
    
    GRPO_C -- "reads" --> TRACK
    DRPO_C -- "reads" --> SEG
    FDPPO_C -- "uses" --> COND
```
Sources: [unirl/algorithms/base.py:11-45](), [unirl/train/stack.py:134-165](), [unirl/types/rollout.py:65-90]()

---

### Domain and Algorithm Compatibility

Algorithms are generally tied to specific model domains (AR or Diffusion) based on the nature of their loss functions (token-level vs. SDE-step-level).

| Algorithm | Domain | Key File | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **GRPO** | AR | `unirl/algorithms/grpo.py` | LLM/VLM Group-relative RL |
| **FlowGRPO** | Diffusion | `unirl/algorithms/grpo.py` | Image/Video Diffusion PPO |
| **DRPO** | AR | `unirl/algorithms/drpo.py` | Stable LLM Math/Reasoning |
| **FlowDPPO** | Diffusion | `unirl/algorithms/flowdppo.py` | High-fidelity Flow-matching |
| **DiffusionNFT** | Diffusion | `unirl/algorithms/diffusion_nft.py` | Ratio-free reward alignment |

**Algorithm Dispatch in Trainer**
```mermaid
graph LR
    subgraph "Trainer Initialization"
        ART["ARTrainer"]
        DIFT["DiffusionTrainer"]
    end

    subgraph "Algorithm Selection"
        RECIPE["Hydra Recipe (.yaml)"]
        TARGET["_target_: unirl.algorithms..."]
    end

    RECIPE -- "instantiates" --> TARGET
    TARGET -- "injected into" --> ART
    TARGET -- "injected into" --> DIFT
```
Sources: [unirl/train/ar_trainer.py:45-60](), [unirl/train/diffusion_trainer.py:50-65](), [README.md:85-98]()

---

