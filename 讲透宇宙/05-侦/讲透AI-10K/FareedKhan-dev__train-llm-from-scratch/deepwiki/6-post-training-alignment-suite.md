<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 6 Post-Training Alignment Suite · fetched 2026-11-19 -->

# Post-Training Alignment Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/03_sft.md](docs/03_sft.md)
- [sft_rlhf_guide.ipynb](sft_rlhf_guide.ipynb)

</details>



The Post-Training Alignment Suite provides a comprehensive pipeline to transform a raw pretrained `Transformer` into an instruction-following, preference-aligned, and reasoning-capable assistant. This suite implements five distinct alignment stages, all written in pure PyTorch without external alignment libraries like `trl` or `peft`.

The pipeline follows a standard progression:
1.  **SFT**: Teaching the model to follow instructions and format responses.
2.  **Reward Model**: Training a scalar evaluator to distinguish "good" from "bad" responses.
3.  **DPO**: Directly optimizing the policy using preference pairs without a separate reward model.
4.  **PPO**: Online reinforcement learning using the Reward Model to guide the policy.
5.  **GRPO**: Group-relative optimization (DeepSeek-R1 style) for verifiable reasoning tasks.

### Pipeline Orchestration

The entire suite can be orchestrated via `run_posttraining.sh`, which chains these stages together, ensuring that the output checkpoint of one stage (e.g., SFT) is used as the initialization for the next (e.g., Reward Model or DPO).

#### Post-Training Data Flow
The following diagram illustrates how data entities and model weights flow through the alignment pipeline.

```mermaid
graph TD
    subgraph "Data Space"
        SFT_H5["sft_packed.h5"]
        PREF_H5["preference_packed.h5"]
        PROMPT_H5["prompt_only.h5"]
        GSM_DATA["gsm8k_train.jsonl"]
    end

    subgraph "Code & Execution"
        BASE_CKPT["base_model.pt"]
        
        SFT["train_sft.py"]
        RM["train_reward.py"]
        DPO["train_dpo.py"]
        PPO["train_ppo.py"]
        GRPO["train_grpo.py"]
        
        SFT_CKPT["sft.pt"]
        RM_CKPT["reward_model.pt"]
        DPO_CKPT["dpo_model.pt"]
        PPO_CKPT["ppo_model.pt"]
        GRPO_CKPT["grpo_model.pt"]
    end

    BASE_CKPT --> SFT
    SFT_H5 --> SFT
    SFT --> SFT_CKPT

    SFT_CKPT --> RM
    PREF_H5 --> RM
    RM --> RM_CKPT

    SFT_CKPT --> DPO
    PREF_H5 --> DPO
    DPO --> DPO_CKPT

    SFT_CKPT --> PPO
    RM_CKPT --> PPO
    PROMPT_H5 --> PPO
    PPO --> PPO_CKPT

    SFT_CKPT --> GRPO
    GSM_DATA --> GRPO
    GRPO --> GRPO_CKPT
```
**Sources:** [README.md:16-21](), [docs/03_sft.md:92-93]()

---

### [Supervised Fine-Tuning (SFT)](#6.1)
SFT is the first stage of alignment. It uses `(instruction, response)` pairs to teach the model the assistant role. The implementation uses a masked cross-entropy loss, defined in `sft_loss`, which ensures the model is only penalized for its generated response and not the provided prompt.

*   **Key Component:** `sft_loss` in `src/post_training/sft.py` [docs/03_sft.md:37-49]().
*   **Data Handling:** Uses `get_sft_batch_iterator` to load packed sequences [docs/03_sft.md:72-73]().
*   **For details, see [Supervised Fine-Tuning (SFT)](#6.1).**

### [Reward Model](#6.2)
The Reward Model (RM) is a regression model that learns to output a scalar score representing human preference. It initializes from the SFT checkpoint but replaces the language modeling head with a `RewardModel` head (a linear layer mapping to a single scalar).

*   **Key Component:** `RewardModel` class and Bradley-Terry pairwise loss.
*   **Purpose:** Provides the "reward" signal for PPO.
*   **For details, see [Reward Model](#6.2).**

### [Direct Preference Optimization (DPO)](#6.3)
DPO is an alternative to RLHF that optimizes the policy directly on preference data without training an explicit reward model. The suite includes `dpo_loss`, `orpo_loss`, and `kto_loss` variants. It requires a "reference model" (usually a frozen SFT model) to calculate log-probability ratios.

*   **Key Component:** `dpo_loss` function comparing policy vs. reference logprobs.
*   **Script:** `scripts/train_dpo.py`.
*   **For details, see [Direct Preference Optimization (DPO)](#6.3).**

### [Proximal Policy Optimization (PPO)](#6.4)
PPO is the most complex alignment stage, involving four models (Policy, Value, Reference, and Reward). The implementation uses a `TransformerWithValueHead` to share the backbone between the policy and the value function. It generates rollouts, computes Generalized Advantage Estimation (GAE), and applies the PPO-Clip objective.

*   **Key Component:** `PPOTrainer` and `GAE` computation.
*   **Infrastructure:** Uses `RolloutBatch` to manage experience buffers.
*   **For details, see [Proximal Policy Optimization (PPO)](#6.4).**

### [Group Relative Policy Optimization (GRPO)](#6.5)
GRPO is a modern RL algorithm (popularized by DeepSeek-R1) that eliminates the need for a separate Value model. It optimizes the policy by comparing the rewards of a group of responses generated from the same prompt. This implementation specifically supports "Reinforcement Learning from Verifiable Rewards" (RLVR) for math tasks like GSM8K.

*   **Key Component:** `grpo_loss` and group-based advantage normalization.
*   **Verifiers:** Includes math reward functions to check `<answer>` tags.
*   **For details, see [Group Relative Policy Optimization (GRPO)](#6.5).**

---

### [Shared Post-Training Infrastructure](#6.6)

All stages share a common foundation of utilities located in `src/post_training/`. This infrastructure ensures consistency in how models are loaded, how text is generated during RL rollouts, and how distributed training is handled.

#### Infrastructure Logic Flow
This diagram shows how the shared components are utilized by the various training scripts.

```mermaid
graph LR
    subgraph "Shared Utilities"
        CT["chat_template.py<br/>(encode_chat)"]
        RO["rollouts.py<br/>(RolloutBatch)"]
        UT["utils.py<br/>(load_backbone_from_ckpt)"]
        DDP["distributed.py<br/>(DDPContext)"]
    end

    subgraph "Alignment Stages"
        SFT_S["train_sft.py"]
        DPO_S["train_dpo.py"]
        PPO_S["train_ppo.py"]
        GRPO_S["train_grpo.py"]
    end

    CT --> SFT_S
    CT --> DPO_S
    UT --> SFT_S
    UT --> DPO_S
    UT --> PPO_S
    RO --> PPO_S
    RO --> GRPO_S
    DDP --> SFT_S
    DDP --> DPO_S
    DDP --> PPO_S
    DDP --> GRPO_S
```

*   **Rollout Utilities:** `generate_with_logprobs` and `compute_logprobs` provide the heavy lifting for RL stages [sft_rlhf_guide.ipynb:113-114]().
*   **Optimization Helpers:** `cosine_lr` and `configure_optimizer` provide standard scheduling across all scripts [sft_rlhf_guide.ipynb:116-128]().
*   **Distributed Training:** `DDPContext` manages process groups and device allocation for multi-GPU setups.
*   **For details, see [Shared Post-Training Infrastructure](#6.6).**

**Sources:** [README.md:16-21](), [docs/03_sft.md:58-60](), [sft_rlhf_guide.ipynb:12-22]()

---

