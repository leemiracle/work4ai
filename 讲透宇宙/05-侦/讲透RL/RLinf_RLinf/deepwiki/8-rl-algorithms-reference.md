<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 8 RL Algorithms Reference · fetched 2026-11-13 -->

# RL Algorithms Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/reference/algorithms/reinforce.rst](docs/source-en/rst_source/reference/algorithms/reinforce.rst)
- [docs/source-zh/rst_source/reference/algorithms/reinforce.rst](docs/source-zh/rst_source/reference/algorithms/reinforce.rst)
- [rlinf/algorithms/advantages.py](rlinf/algorithms/advantages.py)

</details>



This page provides a technical reference and high-level overview for the Reinforcement Learning (RL) algorithms implemented in RLinf. RLinf decouples algorithm logic into two orthogonal axes configured via Hydra: `adv_type` for reward-to-advantage transformation and `loss_type` for the policy gradient optimization objective [rlinf/algorithms/registry.py:30-74]().

For deep technical details, mathematical derivations, and hyperparameter guidance, please refer to the child pages:
- [Advantage Estimation Methods](#8.1)
- [Policy Loss Functions](#8.2)
- [Value and Q-Function Training](#8.3)

---

## Overview

Algorithm selection, advantage computation, and policy loss calculation are wired through a modular registry pattern located in `rlinf/algorithms/registry.py`. Workers such as actor and rollout components query the registry dynamically based on user configurations (`cfg.algorithm`) [rlinf/algorithms/registry.py:77-124]().

| Algorithm | `adv_type` | `loss_type` | Primary Domain |
|:---|:---|:---|:---|
| **PPO** | `gae` | `actor_critic` | Embodied AI & Single-Turn Reasoning |
| **GRPO** | `grpo` | `actor` | LLM Reasoning Tasks |
| **GRPO Video** | `grpo_video` | `actor` | Embodied Video/Chunk Rewards [rlinf/algorithms/advantages.py:124-164]() |
| **REINFORCE++** | `reinpp` | `reinforce` | Reasoning & Agentic Workflows |
| **SAC / RLPD** | `embodied_sac` | `embodied_sac` | Off-Policy Robotic Control |
| **Decoupled PPO** | `gae` | `decoupled_actor_critic` | Large-Scale Distributed Actors [rlinf/algorithms/registry.py:77-124]() |

### Algorithm Dispatch Architecture

The following diagram bridges the natural language configuration space to concrete code entities in the registry and advantage modules.

Registry Dispatch and Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AlgorithmConfig["AlgorithmConfig"] --> AdvRegistry["ADV_REGISTRY"]
        AlgorithmConfig --> LossRegistry["LOSS_REGISTRY"]
    end

    subgraph "CodeEntitySpace"
        AdvImpl["rlinf/algorithms/advantages.py"] --> GaeImpl["compute_gae_advantages_and_returns"]
        AdvImpl --> GrpoImpl["compute_grpo_advantages"]
        UtilsImpl["rlinf/algorithms/utils.py"] --> PreprocessImpl["preprocess_embodied_advantages_inputs"]
    end

    AdvRegistry --> GaeImpl
    AdvRegistry --> GrpoImpl

    GaeImpl -.-> AdvImpl
    GrpoImpl -.-> AdvImpl
    PreprocessImpl -.-> UtilsImpl
```
Sources: [rlinf/algorithms/registry.py:30-74](), [rlinf/algorithms/advantages.py:24-121](), [rlinf/algorithms/utils.py:115-179]()

---

## Advantage Estimation Methods (#8.1)

Advantage estimation converts raw trajectory rewards into credit assignment signals. RLinf supports generalized formulations for both temporal-difference-based embodied control and group-relative sequence comparison for reasoning models. Functions like `compute_gae_advantages_and_returns` [rlinf/algorithms/advantages.py:24-87]() and `compute_grpo_advantages` [rlinf/algorithms/advantages.py:89-121]() normalize and shape returns. The `ADV_REGISTRY` in `rlinf/algorithms/registry.py` manages the registration and retrieval of these advantage functions [rlinf/algorithms/registry.py:30-54](). The `preprocess_embodied_advantages_inputs` utility [rlinf/algorithms/utils.py:115-179]() handles input reshaping and type unification for embodied tasks before advantage computation.

For full documentation on Generalized Advantage Estimation (GAE), GRPO variants (including frame-level video and dynamic multi-turn advantage calculation), the algorithm registry, and hyperparameter tuning, see [Advantage Estimation Methods](#8.1).

Sources: [rlinf/algorithms/advantages.py:24-181](), [rlinf/algorithms/registry.py:30-54](), [rlinf/algorithms/utils.py:115-179]()

---

## Policy Loss Functions (#8.2)

Policy loss functions optimize the actor network using clipped surrogate objectives, entropy bonuses, and KL divergence constraints to prevent destructive policy updates. RLinf implements standard PPO objectives, decoupled PPO variants with proximal policy anchors, and specialized actor losses for off-policy and reasoning algorithms [rlinf/algorithms/registry.py:56-94](). The `LOSS_REGISTRY` in `rlinf/algorithms/registry.py` provides a unified entry point for policy loss computation via the `policy_loss` function [rlinf/algorithms/registry.py:77-94]().

The `compute_entropy_loss` utility function [rlinf/algorithms/utils.py:571]() handles various entropy aggregation strategies, such as `chunk_level`, `token_level`, and `action_level`, adapting to different model output shapes and masking requirements [tests/unit_tests/test_utils.py:130-189](). The `kl_penalty` function [rlinf/algorithms/utils.py:74-112]() provides different KL divergence formulations, including `kl` (k1), `abs`, `mse` (k2), and `low_var_kl` (k3).

For detailed mathematical formulations of clipped objectives, KL penalty types (`kl`, `abs`, `mse`, `low_var_kl`), and entropy regularization, see [Policy Loss Functions](#8.2).

### Algorithm Logic and Code Mapping

The following diagram maps high-level algorithm configurations to their respective code entities and loss helper functions.

Algorithm Logic and Code Entity Mapping
```mermaid
graph LR
    subgraph "SystemConfigSpace"
        ActorWorker["EmbodiedFSDPActor"] --> AlgoCfg["cfg.algorithm"]
        AlgoCfg --> AdvDispatch["ADV_REGISTRY"]
        AlgoCfg --> LossDispatch["LOSS_REGISTRY"]
    end

    subgraph "CodeEntitySpace"
        Utils["rlinf/algorithms/utils.py"] --> KlPenalty["kl_penalty"]
        Utils --> PreprocessAdv["preprocess_embodied_advantages_inputs"]
        Utils --> CalcScores["calculate_scores"]
        Adv["rlinf/algorithms/advantages.py"] --> Gae["compute_gae_advantages_and_returns"]
        Adv --> GrpoDynamic["compute_grpo_dynamic_advantages"]
        Registry["rlinf/algorithms/registry.py"] --> PolicyLossFn["policy_loss"]
        Registry --> CalcAdvReturns["calculate_adv_and_returns"]
        EntropyUtils["rlinf/algorithms/utils.py"] --> ComputeEntropy["compute_entropy_loss"]
    end

    AdvDispatch -- "calls" --> CalcAdvReturns
    CalcAdvReturns -- "uses" --> PreprocessAdv
    CalcAdvReturns -- "uses" --> Gae
    CalcAdvReturns -- "uses" --> GrpoDynamic
    CalcAdvReturns -- "uses" --> CalcScores

    LossDispatch -- "calls" --> PolicyLossFn
    PolicyLossFn -- "uses" --> KlPenalty
    PolicyLossFn -- "uses" --> ComputeEntropy

    ActorWorker -- "configures" --> AlgoCfg
    ActorWorker -- "calls" --> CalcAdvReturns[rlinf/workers/actor/embodied_fsdp_actor_worker.py:22]()
    ActorWorker -- "calls" --> PolicyLossFn[rlinf/workers/actor/embodied_fsdp_actor_worker.py:22]()
    ActorWorker -- "calls" --> ComputeEntropy[rlinf/workers/actor/embodied_fsdp_actor_worker.py:23]()
```
Sources: [rlinf/algorithms/utils.py:74-112](), [rlinf/algorithms/utils.py:115-179](), [rlinf/algorithms/utils.py:183-201](), [rlinf/algorithms/registry.py:77-94](), [rlinf/algorithms/registry.py:100-124](), [rlinf/algorithms/advantages.py:24-87](), [rlinf/algorithms/advantages.py:167-181](), [tests/unit_tests/test_utils.py:130-189](), [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-23]()

---

## Value and Q-Function Training (#8.3)

Value and Q-function networks provide baseline estimators for policy gradient algorithms and drive off-policy training loops. RLinf manages critic loss computation, Huber loss error handling [rlinf/algorithms/utils.py:68-71](), explained variance diagnostics, and soft updates for target networks. The `rlinf/utils/metric_utils.py` module defines keys like `CRITIC_EXPLAINED_VARIANCE_KEY` and related statistics for tracking critic performance [rlinf/utils/metric_utils.py:143-166](). These metrics help assess how well the value function explains the variance in observed returns.

For details on critic architectures, explained variance metrics, target network synchronization, and Q-head aggregation strategies, see [Value and Q-Function Training](#8.3).

Sources: [rlinf/utils/metric_utils.py:143-166](), [rlinf/algorithms/utils.py:68-71]()

---

