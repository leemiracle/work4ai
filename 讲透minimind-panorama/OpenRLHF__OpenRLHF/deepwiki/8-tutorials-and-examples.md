<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 8 Tutorials and Examples · fetched 2026-11-26 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ppo_examples.md](docs/ppo_examples.md)
- [examples/scripts/train_rm.sh](examples/scripts/train_rm.sh)
- [examples/scripts/train_sft.sh](examples/scripts/train_sft.sh)

</details>



This page provides a high-level overview of practical workflows using OpenRLHF. It bridges the gap between core architecture and real-world application by showcasing how to orchestrate Supervised Fine-Tuning (SFT), Reward Modeling (RM), and alignment methods like PPO, DPO, and REINFORCE.

The OpenRLHF ecosystem is designed around a unified agent execution paradigm that allows these workflows to scale from single-GPU setups to massive Ray clusters with hundreds of GPUs.

## Workflow Overview: From SFT to Alignment
A typical RLHF pipeline in OpenRLHF follows a sequential progression. Users generally start with SFT to establish a base instruction-following capability, followed by training a Reward Model to capture human preferences, and finally performing RL-based alignment (PPO/REINFORCE) or direct preference optimization (DPO).

### Core Training Flow
The diagram below illustrates the relationship between the different training scripts and the models they produce.

**Training Pipeline and Code Entrypoints**
```mermaid
graph TD
    subgraph "Phase_1_Supervised_Fine_Tuning"
        SFT_DATA["SFT Dataset"] --> SFT_CLI["openrlhf.cli.train_sft"]
        SFT_CLI --> SFT_MODEL["SFT Model (Actor Base)"]
    end

    subgraph "Phase_2_Reward_Modeling"
        PREF_DATA["Preference Dataset"] --> RM_CLI["openrlhf.cli.train_rm"]
        RM_CLI --> RM_MODEL["Reward Model (RM)"]
    end

    subgraph "Phase_3_Alignment"
        SFT_MODEL --> PPO_CLI["openrlhf.cli.train_ppo_ray"]
        RM_MODEL --> PPO_CLI
        PROMPTS["Prompt Dataset"] --> PPO_CLI
        PPO_CLI --> RLHF_MODEL["Final RLHF Model"]
        
        SFT_MODEL --> DPO_CLI["openrlhf.cli.train_dpo"]
        PREF_DATA --> DPO_CLI
        DPO_CLI --> DPO_MODEL["DPO Model"]
    end
```
Sources: [examples/scripts/train_sft.sh:4](), [examples/scripts/train_rm.sh:4]()

---

## Basic Training Pipeline
The basic pipeline covers standard non-distributed or single-node distributed workflows. This includes `openrlhf.cli.train_sft`, `openrlhf.cli.train_rm`, and `openrlhf.cli.train_dpo`. These scripts utilize DeepSpeed for distributed data parallelism across multiple GPUs.

Key features of this pipeline include:
*   **SFT Training:** Fine-tuning on instruction-response pairs (e.g., using `question` and `response` keys), supporting features like sample packing and gradient checkpointing [examples/scripts/train_sft.sh:5-24]().
*   **RM Training:** Training a model to rank responses based on chosen and rejected keys in the dataset [examples/scripts/train_rm.sh:17-20]().
*   **DPO Training:** A simpler alternative to PPO that optimizes the policy directly from preference data.

For details, see [Basic Training Pipeline](#8.1).

Sources: [examples/scripts/train_sft.sh:4-24](), [examples/scripts/train_rm.sh:4-24]()

---

## Distributed PPO Training on Ray Clusters
For large-scale alignment, OpenRLHF utilizes **Ray** to manage multiple model instances (Actor, Critic, Reward, Reference) across a cluster. This allows for high-throughput experience generation using **vLLM** engines while simultaneously training models using DeepSpeed ZeRO-3.

The system supports complex colocation and efficiency strategies to maximize hardware utilization and speed up rollouts.

For details, see [Distributed PPO Training on Ray Clusters](#8.2).

Sources: [docs/ppo_examples.md:1-69]()

---

## Custom Reward Functions and Multi-Turn Agents
Beyond standard preference models, OpenRLHF allows users to define logic-based reward functions or use external agents for feedback through the agent-based execution paradigm.

**System-to-Code Mapping for Rewards and Agents**
```mermaid
graph LR
    subgraph "Ray_Orchestration"
        CLI["openrlhf.cli.train_ppo_ray"]
        SUBMIT["ray job submit"]
    end

    subgraph "Custom_Logic_Entities"
        AGENT_FUNC["Agent Function Logic"]
        REWARD_URL["Remote Reward API"]
        DYNAMIC_FILT["Dynamic Filtering"]
    end

    SUBMIT -- "executes" --> CLI
    CLI -- "utilizes" --> AGENT_FUNC
    CLI -- "calls" --> REWARD_URL
    CLI -- "applies" --> DYNAMIC_FILT
```
Sources: [docs/ppo_examples.md:1-69]()

*   **Agent Functions:** Users can provide custom agent logic to allow for complex multi-turn interactions or specific reasoning steps during rollout.
*   **Remote Rewards:** Support for external reward APIs for flexible reward computation.
*   **Dynamic Filtering:** Fine-grained control over rollout quality using filtering mechanisms during the RL process.

For details, see [Custom Reward Functions and Multi-Turn Agents](#8.3).

Sources: [docs/ppo_examples.md:1-69]()

---

## Example Performance Comparison
OpenRLHF significantly improves model quality over standard SFT. For example, in tasks like introducing complex topics or comparing hardware, PPO-aligned models tend to produce more structured and comprehensive responses compared to their SFT counterparts.

| Feature | SFT Model Output | PPO Aligned Model Output |
| :--- | :--- | :--- |
| **Structure** | Paragraph-based, conversational [docs/ppo_examples.md:14-18]() | Numbered lists, categorized points [docs/ppo_examples.md:24-38]() |
| **Detail** | General overview [docs/ppo_examples.md:49-55]() | Specific technical comparisons (e.g., CUDA vs Stream) [docs/ppo_examples.md:61-69]() |
| **Formatting** | Plain text [docs/ppo_examples.md:49]() | Bold headers and structured summaries [docs/ppo_examples.md:24-38]() |

Sources: [docs/ppo_examples.md:8-69]()

---

