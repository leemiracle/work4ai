<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 6 Preference Alignment and Reinforcement Learning · fetched 2026-11-19 -->

# Preference Alignment and Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/rl-structure.jpg](images/rl-structure.jpg)

</details>



## Purpose and Scope

This page provides a high-level overview of the reinforcement learning (RL) and preference alignment strategies implemented in MiniMind. These methods represent the final stage of the LLM training pipeline, where the model is aligned with human or AI preferences to improve helpfulness, safety, and reasoning capabilities. MiniMind adopts a unified approach to policy optimization, providing native PyTorch implementations for several state-of-the-art algorithms. The project aims to provide a complete training pipeline, including RLHF (DPO) and RLAIF (PPO / GRPO / CISPO), as well as Agentic RL [README.md:87-89]().

This page covers:
- The conceptual "Policy + Advantage - Regularization" framework.
- Comparison of offline (DPO) vs. online (PPO, GRPO) alignment.
- Integration of specialized components like the Rollout Engine and Reward Models.
- Introduction to Agentic RL for tool-use optimization.

For detailed implementation of specific algorithms, see the child pages:
- [Direct Preference Optimization (DPO)](#6.1)
- [Proximal Policy Optimization (PPO)](#6.2)
- [Group Relative Policy Optimization (GRPO)](#6.3)
- [Agentic Reinforcement Learning](#6.4)
- [Rollout Engine](#6.5)
- [Reward Model Integration](#6.6)

Sources: [README.md:34-40](), [README.md:87-97]()

---

## The Unified Policy Optimization Framework

MiniMind treats preference alignment through a unified mathematical lens. Whether using offline contrastive learning or online reinforcement learning, the objective typically balances three components:

1.  **Policy Term**: Maximizes the probability of "good" responses.
2.  **Advantage Term**: Weights the policy update by how much better a response is compared to a baseline.
3.  **Regularization Term**: Prevents the model from collapsing or drifting too far from the original SFT model (usually via KL divergence).

### Comparison of Alignment Paradigms

| Feature | DPO | PPO | GRPO / Agentic RL |
| :--- | :--- | :--- | :--- |
| **Data Type** | Static (Chosen/Rejected pairs) | Dynamic (On-policy rollouts) | Dynamic (Group rollouts) |
| **Model Count** | 2 (Policy + Reference) | 4 (Policy, Ref, Critic, Reward) | 3 (Policy, Ref, Reward) |
| **Complexity** | Low (Offline) | High (Online + Value Network) | Medium (Online, no Critic) |
| **Use Case** | General Preference | Fine-grained Alignment | Reasoning & Tool-use |

Sources: [README.md:87-89](), [README.md:137-138]()

---

## System Architecture: From Code to Alignment

The following diagram illustrates how the codebase entities interact during the reinforcement learning process, bridging the gap between high-level RL concepts and the actual script implementations.

### RL Training Entity Map
```mermaid
graph TD
    subgraph "Data & Environment"
        D_RLAIF["rlaif.jsonl"] -->|"Prompts"| Trainer
        D_AGENT["agent_rl.jsonl"] -->|"Trajectories"| AgentTrainer["train_agent.py"]
    end

    subgraph "Core Training Scripts"
        Trainer["train_ppo.py / train_grpo.py"]
        AgentTrainer
    end

    subgraph "Rollout Infrastructure"
        Trainer -->|"calls"| RE["rollout_engine.py"]
        AgentTrainer -->|"calls"| RE
        RE -->|"TorchRolloutEngine"| GEN["Generation Loop"]
        RE -->|"SGLangRolloutEngine"| API["Remote Inference"]
    end

    subgraph "Evaluation & Scoring"
        GEN -->|"Output Tokens"| RM["Reward Model (LMForRewardModel)"]
        API -->|"Output Tokens"| RM
        RM -->|"get_score()"| ADV["Advantage Calculation"]
        Trainer -->|"calculate_rewards()"| ADV
        AgentTrainer -->|"calculate_rewards()"| ADV
    end

    subgraph "Optimization"
        ADV -->|"Loss Function"| OPT["Optimizer (AdamW)"]
        OPT -->|"Update Weights"| MODEL["MiniMindForCausalLM"]
    end

    style Trainer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AgentTrainer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RE fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [README.md:125-126](), [README.md:137-138]()

---

## Core Components of the Alignment Pipeline

### 1. Rollout Engine
The `RolloutEngine` is a pluggable component that handles the generation of responses (rollouts) during training. It supports local execution via `TorchRolloutEngine` for simplicity and `SGLangRolloutEngine` for high-throughput distributed generation. This decoupling allows for flexible switching of generation backends [README.md:125-126]().
*   For details, see [Rollout Engine](#6.5).

### 2. Reward Models and Rule-Based Scoring
Alignment requires a signal of "goodness." MiniMind supports:
*   **Model-based rewards**: Using `LMForRewardModel` (e.g., InternLM2-1.8B-Reward) to score natural language quality via the `get_score` method.
*   **Rule-based rewards**: Programmatic checks implemented in `calculate_rewards` functions, including formatting checks (e.g., `<think>` tags), repetition penalties, and length bonuses.
*   For details, see [Reward Model Integration](#6.6).

### 3. Direct Preference Optimization (DPO)
DPO is an offline method implemented in `train_dpo.py` that avoids the complexity of RL by optimizing the policy directly on a dataset of preferred and non-preferred pairs. It uses the `dpo_loss` function and a frozen reference model.
*   For details, see [Direct Preference Optimization (DPO)](#6.1).

### 4. Group Relative Policy Optimization (GRPO)
GRPO is an online RL method implemented in `train_grpo.py` that eliminates the need for a Critic (Value) network. Instead, it computes advantages by comparing a group of outputs for the same prompt, significantly reducing GPU memory requirements. This algorithm was added in the 2025-10-24 update [README.md:137]().
*   For details, see [Group Relative Policy Optimization (GRPO)](#6.3).

### 5. Agentic RL
Agentic RL, implemented in `train_agent.py`, extends GRPO to multi-turn interactions. It trains the model to use tools by executing code or API calls in a mock environment and receiving rewards based on the final outcome of the trajectory. This native `Agentic RL` training script was added in the 2026-04-01 update [README.md:124]().
*   For details, see [Agentic Reinforcement Learning](#6.4).

---

## Logic Flow of Online RL (PPO/GRPO/Agentic)

The following diagram maps the logical flow of the online RL trainers to the underlying model components.

### Online RL Sequence Diagram
```mermaid
sequenceDiagram
    participant D as RLAIFDataset / AgentRLDataset
    participant T as Trainer (PPO/GRPO/Agent)
    participant R as RolloutEngine
    participant M as MiniMindForCausalLM
    participant RM as Reward System

    D->>T: Provide Prompts / Trajectories
    T->>R: Request Rollouts (num_generations)
    R->>M: generate() tokens
    M-->>R: Return Sequences
    R-->>T: Return RolloutResult
    T->>RM: calculate_rewards(sequences)
    RM-->>T: Return Reward Scores
    T->>T: Compute Advantage (GAE or Group-Relative)
    T->>M: Backpropagate Policy Loss
    M->>M: Update Weights
```
Sources: [README.md:124-126](), [README.md:137-138]()

---

## Summary of Training Scripts

| Script | Algorithm | Primary Objective | Key Data |
| :--- | :--- | :--- | :--- |
| `train_dpo.py` | DPO | Offline preference learning | `rlaif.jsonl` (simplified DPO dataset added in 2025-10-24 update) [README.md:139]() |
| `train_ppo.py` | PPO | On-policy RL (Actor-Critic) | `rlaif.jsonl` |
| `train_grpo.py` | GRPO | Group-relative RL (No Critic) | `rlaif.jsonl` |
| `train_agent.py` | Agentic RL | Multi-turn Tool-use RL | `agent_rl.jsonl` / `agent_rl_math.jsonl` (default training data updated in 2026-04-01) [README.md:122]() |

Sources: [README.md:120-130](), [README.md:137-143]()

---

