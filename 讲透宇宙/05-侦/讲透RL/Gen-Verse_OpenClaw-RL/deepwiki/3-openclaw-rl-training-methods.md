<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 3 OpenClaw RL Training Methods · fetched 2026-11-13 -->

# OpenClaw RL Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The OpenClaw project provides a suite of online Reinforcement Learning (RL) methods specifically designed for training agentic Large Language Models (LLMs). These methods focus on improving tool-use capabilities and multi-turn reasoning by training against real-world feedback from external environments (e.g., shells, web browsers, or sandboxed code execution).

Unlike standard RL, OpenClaw methods utilize an OpenAI-compatible proxy gateway to intercept agent actions and provide environment feedback as rewards or distillation signals. This allows for seamless integration with various agentic tasks while maintaining a consistent training interface.

## Core Training Paradigms

OpenClaw supports three primary training configurations that leverage the `slime` framework's rollout and advantage estimation capabilities.

### 1. Binary RL (GRPO) — openclaw-rl
The `openclaw-rl` method implements a binary reward system based on Group Relative Policy Optimization (GRPO). It uses an OpenAI-compatible API proxy to facilitate interaction between the model and the task environment. Rewards are typically derived from Process Reward Model (PRM) majority-vote scoring or environment-based success metrics.

*   **Key Feature:** Implements an "at-least-one" guarantee for group sampling to ensure stable advantage computation.
*   **Architecture:** Uses a proxy gateway to capture next-state feedback for turn-level scoring.
*   **For details, see [Binary RL (GRPO) — openclaw-rl](#3.1).**

### 2. On-Policy Distillation (OPD) — openclaw-opd
The `openclaw-opd` method focuses on distilling knowledge from a stronger teacher model or from hindsight feedback. Instead of just binary rewards, it utilizes token-level log-probabilities and "hindsight hints" extracted from environment transitions to guide the student model.

*   **Key Feature:** Implements a Top-K logits distillation variant similar to SDFT/SDPO.
*   **Loss Function:** Utilizes a reverse-KL loss to minimize the divergence between the student and the teacher/hindsight distribution.
*   **For details, see [On-Policy Distillation (OPD) — openclaw-opd](#3.2).**

### 3. Combined RL + OPD — openclaw-combine
The `openclaw-combine` method integrates both Binary RL and On-Policy Distillation into a single training pipeline. This approach balances the exploration benefits of RL with the stability and density of distillation signals.

*   **Key Feature:** A three-way sample dispatcher that handles samples for RL-only, OPD-only, or combined optimization.
*   **Implementation:** Managed via `combine_loss.py`, which calculates a weighted combined advantage.
*   **For details, see [Combined RL + OPD — openclaw-combine](#3.3).**

## Infrastructure and Tooling

### OpenClaw Tinker
`openclaw-tinker` is the unified cloud-native training entry point. It simplifies the deployment of all three training methods on the Tinker platform, providing standardized configuration via the `TinkerConfig` dataclass.

*   **Functionality:** Manages LoRA training clients, teacher/judge sampling, and automated checkpoint versioning.
*   **For details, see [OpenClaw Tinker — Cloud-Native Training](#3.4).**

### OpenClaw Fireworks
The `openclaw-fireworks` sub-project enables serverless RL training by offloading the GPU-intensive Megatron/Slime stack to Fireworks AI. It utilizes a specialized proxy to bridge the training logic with remote inference and training deployments.

*   **For details, see [OpenClaw Fireworks — Serverless RL Training](#3.5).**

### Evaluation Suite
The `openclaw-test` suite provides end-to-end validation for trained models. It features a two-phase evaluation process (student and teacher phases) and integrates directly with the OpenClaw gateway to simulate real agentic role-play.

*   **For details, see [Evaluation Suite — openclaw-test](#3.6).**

## System Interaction Diagram

The following diagram illustrates how the OpenClaw training methods bridge the gap between Natural Language Space (Agent Prompts) and Code Entity Space (Environment/API execution).

**OpenClaw Training Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Agent_Prompt" -- "LLM_Generation" --> "Action_Text_ToolCall"
    end

    subgraph "Code_Entity_Space"
        "Action_Text_ToolCall" -- "API_Proxy" --> "OpenClaw_Gateway"
        "OpenClaw_Gateway" -- "Execute" --> "Environment_Shell_Browser"
        "Environment_Shell_Browser" -- "Observation" --> "Next_State_Feedback"
    end

    subgraph "Training_Logic"
        "Next_State_Feedback" -- "Reward_Scoring" --> "Binary_RL_openclaw_rl"
        "Next_State_Feedback" -- "Hindsight_Hint" --> "OPD_openclaw_opd"
        "Binary_RL_openclaw_rl" & "OPD_openclaw_opd" -- "Loss_Computation" --> "slime_Optimizer"
    end

    "slime_Optimizer" -- "Update_Weights" --> "Agent_Prompt"
```

## Implementation Mapping

The training methods are mapped to specific directory structures and configuration entities within the codebase.

| Method | Code Entity / Path | Primary Purpose |
| :--- | :--- | :--- |
| **Binary RL** | `openclaw-rl/` | Turn-level binary reward training via GRPO. |
| **OPD** | `openclaw-opd/` | Token-level distillation and hindsight learning. |
| **Combined** | `openclaw-combine/` | Simultaneous RL and OPD optimization. |
| **Tinker** | `openclaw-tinker/run.py` | Cloud-native execution and config management. |
| **Fireworks** | `openclaw-fireworks/` | Serverless training integration. |
| **Test** | `openclaw-test/` | Evaluation against agentic benchmarks. |

**Sources:**
- [LICENSE:1-131]()
- [README.md:1-20]()

---

