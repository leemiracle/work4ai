<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/LightZero · page 2 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [lzero/entry/train_muzero.py](lzero/entry/train_muzero.py)
- [lzero/mcts/buffer/game_buffer.py](lzero/mcts/buffer/game_buffer.py)
- [lzero/mcts/tree_search/mcts_ctree.py](lzero/mcts/tree_search/mcts_ctree.py)
- [lzero/model/sampled_muzero_model_mlp.py](lzero/model/sampled_muzero_model_mlp.py)
- [lzero/model/unizero_world_models/tokenizer.py](lzero/model/unizero_world_models/tokenizer.py)
- [lzero/policy/efficientzero.py](lzero/policy/efficientzero.py)
- [lzero/policy/muzero.py](lzero/policy/muzero.py)
- [lzero/policy/sampled_efficientzero.py](lzero/policy/sampled_efficientzero.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)
- [zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py](zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py)

</details>



This document provides a comprehensive overview of the core architecture of LightZero, explaining the primary components and their interactions within the framework. LightZero is a lightweight, efficient, and easy-to-understand open-source algorithm toolkit that combines Monte Carlo Tree Search (MCTS) and Deep Reinforcement Learning (RL).

For specific algorithm implementations, see [Algorithms](#3). For details about environment integration, see [Environments](#4).

## System Overview

LightZero's architecture follows a modular three-tier design (Model, Policy, MCTS) supported by advanced experience replay and worker components. This design enables the framework to support various algorithms in the MCTS+RL family, including AlphaZero, MuZero, EfficientZero, and their variants like UniZero and ReZero.

```mermaid
graph TD
    subgraph "LightZero Architecture"
        Model["Model Layer (lzero.model)"]
        Policy["Policy Layer (lzero.policy)"]
        MCTS["MCTS Layer (lzero.mcts)"]
        Buffer["Game Buffers (lzero.mcts.buffer)"]
        Worker["Workers (lzero.worker)"]
        Env["Environments (zoo)"]
        
        Policy --> |"orchestrates"| Model
        Policy --> |"calls"| MCTS
        Worker --> |"wraps"| Env
        Worker --> |"executes"| Policy
        Worker --> |"pushes to"| Buffer
        Policy --> |"samples from"| Buffer
    end
```

Sources: [README.md:109-121](), [lzero/policy/muzero.py:24-34](), [lzero/entry/train_muzero.py:107-127]()

## Core Components

### Model Layer
The Model layer defines the neural network architectures. In the MuZero family, this typically involves a representation network, a dynamics network (world model), and a prediction network.

*   **Representation**: $s_0 = h_{\theta}(o_1, \dots, o_t)$
*   **Dynamics**: $r_k, s_k = g_{\theta}(s_{k-1}, a_k)$
*   **Prediction**: $p_k, v_k = f_{\theta}(s_k)$

For details, see [Model Layer](#2.1).

```mermaid
graph LR
    subgraph "Model Entity Space"
        obs["Observation"] --> Rep["RepresentationNetwork"]
        Rep --> latent["LatentState"]
        latent --> Pred["PredictionNetwork"]
        Pred --> V["Value"]
        Pred --> P["PolicyLogits"]
        latent --> Dyn["DynamicsNetwork"]
        Dyn --> next_S["NextLatentState"]
        Dyn --> R["Reward"]
    end
```
Sources: [lzero/policy/muzero.py:38-78](), [lzero/policy/efficientzero.py:32-62](), [lzero/policy/sampled_efficientzero.py:34-73]()

### Policy Layer
The Policy layer (e.g., `MuZeroPolicy`, `EfficientZeroPolicy`) orchestrates the interaction between the Model and MCTS. It handles three main modes: `learn` (training), `collect` (data gathering), and `eval` (performance testing).

*   **Learning**: Implements the loss functions (value, reward, policy, and consistency losses).
*   **Collecting**: Uses MCTS to select actions and stores `GameSegment` objects.
*   **Reanalysis**: Updates old search statistics using the latest model parameters.

For details, see [Policy Layer](#2.2).

Sources: [lzero/policy/muzero.py:24-120](), [lzero/policy/efficientzero.py:23-31](), [lzero/policy/sampled_efficientzero.py:25-31]()

### MCTS Layer
The MCTS layer provides the planning engine. LightZero supports both a Python implementation (`ptree`) for debugging and a high-performance C++ implementation (`ctree`) for production training.

*   **Selection**: Uses PUCT (Predictor Upper Confidence Bound applied to Trees) or Gumbel selection.
*   **Expansion**: Uses the Dynamics network to create new nodes.
*   **Backpropagation**: Updates the value and visit counts of the search path.

For details, see [MCTS Layer](#2.3).

Sources: [lzero/mcts/tree_search/mcts_ctree.py:19-135](), [lzero/mcts/tree_search/mcts_ptree.py:1-20](), [lzero/policy/muzero.py:14-15]()

### Game Buffers and Replay
Experience is managed through specialized buffers like `MuZeroGameBuffer`. Unlike standard RL buffers, these store `GameSegment` objects containing sequences of observations, actions, rewards, and the search statistics (visit counts and root values) generated by MCTS.

*   **Prioritized Replay**: Uses search errors to prioritize samples.
*   **Unrolling**: Supports n-step unrolling for training dynamics models.

For details, see [Game Buffers and Replay](#2.4).

Sources: [lzero/mcts/buffer/game_buffer.py:16-102](), [lzero/entry/train_muzero.py:53-65]()

### Workers (Collector and Evaluator)
Workers are the operational units that bridge the Policy and the Environment.
*   **MuZeroCollector**: Manages multiple environments in parallel to collect data.
*   **MuZeroEvaluator**: Periodically tests the agent's performance without exploration noise.

For details, see [Workers (Collector and Evaluator)](#2.5).

Sources: [lzero/worker/muzero_collector.py:1-50](), [lzero/worker/muzero_evaluator.py:1-50](), [lzero/entry/train_muzero.py:111-127]()

## Data Flow and Interaction

The training pipeline is managed by entry points like `train_muzero`, which connects all components into a unified loop.

```mermaid
sequenceDiagram
    participant C as MuZeroCollector
    participant P as MuZeroPolicy
    participant M as MCTS (ctree/ptree)
    participant B as GameBuffer
    participant L as BaseLearner

    C->>P: request_action(obs)
    P->>M: search(latent_state)
    M->>P: return_search_stats
    P->>C: selected_action
    C->>B: push(GameSegment)
    
    loop Training
        B->>L: sample_batch
        L->>P: learn_step(data)
        P->>P: update_weights
    end
```

Sources: [lzero/entry/train_muzero.py:132-170](), [lzero/mcts/buffer/game_buffer.py:75-87](), [lzero/mcts/tree_search/mcts_ctree.py:75-91]()

## Component Registration
LightZero leverages the `ding` registry system to allow flexible configuration of components via strings in the config files.

| Component | Registry | Example Registration |
| :--- | :--- | :--- |
| **Policy** | `POLICY_REGISTRY` | `@POLICY_REGISTRY.register('muzero')` |
| **Buffer** | `BUFFER_REGISTRY` | `@BUFFER_REGISTRY.register('game_buffer')` |

Sources: [lzero/policy/muzero.py:23](), [lzero/mcts/buffer/game_buffer.py:15](), [lzero/policy/sampled_efficientzero.py:25]()

---
*Next Page: [Model Layer](#2.1)*

---

