# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LightZero.png](LightZero.png)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/algo_overview/alphazero_overview.pdf](assets/algo_overview/alphazero_overview.pdf)
- [assets/algo_overview/mcts_overview.pdf](assets/algo_overview/mcts_overview.pdf)
- [assets/contributor_tutorial.pdf](assets/contributor_tutorial.pdf)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



LightZero is a lightweight, efficient, and easy-to-understand open-source algorithm toolkit that combines Monte Carlo Tree Search (MCTS) with Deep Reinforcement Learning (RL). This document provides a comprehensive overview of the LightZero framework, its architecture, key components, and their relationships.

Sources: [README.md:34-34](), [README.md:57-61]()

## Purpose and Key Features

LightZero aims to **promote the standardization of the MCTS+RL algorithm family** to accelerate related research and applications. It provides a unified framework for state-of-the-art algorithms, allowing for fair benchmarking and comparison.

The key features of LightZero include:

1.  **Lightweight**: Integrates multiple MCTS algorithm families (AlphaZero, MuZero, etc.) into a single, cohesive framework capable of solving diverse decision-making problems. [README.md:103-103]()
2.  **Efficient**: Employs mixed heterogeneous computing programming to optimize the most computationally expensive segments of MCTS, particularly the tree search operations. [README.md:105-105]()
3.  **Easy-to-understand**: Provides detailed documentation, algorithm framework diagrams, function call graphs, and network structure diagrams to help users locate critical code. [README.md:107-107]()

Sources: [README.md:57-64](), [README.md:101-107]()

## Framework Architecture

### High-Level System Architecture

LightZero is built upon the [DI-engine](https://github.com/opendilab/DI-engine) framework and extends it with specialized MCTS capabilities.

```mermaid
graph TD
    subgraph "Core_Components"
        Model["Model (lzero.model)"]
        Policy["Policy (lzero.policy)"]
        MCTS["MCTS (lzero.mcts)"]
        Buffer["Game Buffer (lzero.worker)"]
    end

    subgraph "Algorithms"
        AZ["AlphaZero"]
        MZ["MuZero"]
        EZ["EfficientZero"]
        SMZ["Stochastic MuZero"]
        GMZ["Gumbel MuZero"]
        UZ["UniZero"]
        RZ["ReZero"]
    end

    subgraph "Infrastructure"
        Worker["Collector & Evaluator"]
        Env["zoo (Environment Registry)"]
        EntryPoint["Entry Points (lzero.entry)"]
        Config["Config System"]
    end

    EntryPoint --> Policy
    EntryPoint --> Worker
    EntryPoint --> Env
    
    Worker --> MCTS
    Worker --> Buffer
    
    Policy --> Model
    Policy --> MCTS
    
    AZ --> Policy
    MZ --> Policy
    EZ --> Policy
    SMZ --> Policy
    GMZ --> Policy
    UZ --> Policy
    RZ --> Policy

    Env --> Worker
```

Sources: [README.md:109-123](), [setup.py:109-114]()

### Core Modules

The framework is organized into three primary technical tiers:

1.  **Model**: Defines the neural network architectures. This includes the `__init__` for structure definition and `forward` for computation. In MCTS+RL, models typically include representation, dynamics, and prediction components. [README.zh.md:110-111]()
2.  **Policy**: Orchestrates the interaction between the network and the environment. It manages the three core RL phases: training (`learn`), data collection (`collect`), and agent assessment (`evaluate`). [README.zh.md:113-114]()
3.  **MCTS**: Implements the search tree logic. LightZero provides two versions: a Python-based implementation (`ptree`) for flexibility and a C++-based implementation (`ctree`) for high-performance simulation. [README.zh.md:116-118]()

Sources: [README.zh.md:108-118](), [README.md:109-128]()

## Algorithm Ecosystem

LightZero implements an evolving family of MCTS-based algorithms, ranging from the foundational AlphaZero to recent advancements like UniZero and ScaleZero.

### Algorithm Hierarchy and Evolution

The following diagram maps the relationships between the implemented algorithms and their specific code entities.

```mermaid
flowchart TD
    MCTS["MCTS Engine (ptree/ctree)"]
    
    MCTS --> AZ["AlphaZero"]
    MCTS --> MZ["MuZero"]
    
    AZ --> |"Board Games"| AZP["AlphaZeroPolicy"]
    
    MZ --> |"Learned Dynamics"| MZP["MuZeroPolicy"]
    MZP --> EZP["EfficientZeroPolicy"]
    MZP --> SMZP["StochasticMuZeroPolicy"]
    MZP --> GMZP["GumbelMuZeroPolicy"]
    
    EZP --> |"Continuous Actions"| SEZP["SampledEfficientZeroPolicy"]
    
    MZP --> |"Transformer World Model"| UZP["UniZeroPolicy"]
    UZP --> RZP["ReZeroPolicy"]
    
    subgraph "lzero/policy"
        AZP
        MZP
        EZP
        SMZP
        GMZP
        SEZP
        UZP
        RZP
    end
```

Sources: [README.md:129-131](), [CHANGELOG.md:41-42](), [README.md:40-43]()

### Algorithm Capabilities Matrix

| Algorithm | World Model | Continuous Action | Stochastic Env | Planning Type |
| :--- | :--- | :--- | :--- | :--- |
| **AlphaZero** | No (Env Provided) | No | No | MCTS |
| **MuZero** | MLP/Conv | No | No | MCTS |
| **EfficientZero** | MLP/Conv + LSTM | No | No | MCTS + Value Prefix |
| **Stochastic MuZero**| MLP/Conv | No | **Yes** | MCTS + Chance Nodes |
| **Gumbel MuZero** | MLP/Conv | No | No | Gumbel MCTS |
| **UniZero** | **Transformer** | **Yes** | No | Transformer-based |
| **ReZero** | Transformer | **Yes** | No | Reanalyze-enhanced |

Sources: [README.md:135-146](), [CHANGELOG.md:1-11]()

## Training and Data Flow

The training pipeline is designed for both single-machine and distributed (DDP) execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Collection["Experience Collection"]
        Storage["Experience Replay"]
        Learning["Network Optimization"]
    end

    subgraph "Code Entity Space"
        Collector["lzero.worker.MuZeroCollector"]
        Buffer["lzero.worker.MuZeroGameBuffer"]
        Learner["lzero.policy.MuZeroPolicy._forward_learn"]
    end

    Collection -.-> Collector
    Storage -.-> Buffer
    Learning -.-> Learner

    Collector --> |"GameSegment"| Buffer
    Buffer --> |"Batch Sample"| Learner
    Learner --> |"Updated Weights"| Collector
```

Sources: [README.md:123-128](), [CHANGELOG.md:123-124](), [CHANGELOG.md:59-59]()

## Environment Support

LightZero supports a vast "zoo" of environments categorized by their complexity and action spaces.

*   **Board Games**: TicTacToe, Gomoku, Connect4, Chess, Go. [zoo/README.md:9-13]()
*   **Classic Control**: CartPole, Pendulum, MountainCar. [zoo/README.md:15-17]()
*   **Atari**: Support for the Atari 2600 suite (57 games). [zoo/README.md:20-20]()
*   **Continuous Control**: MuJoCo, DeepMind Control (DMC), Box2D (BipedalWalker). [zoo/README.md:19-24]()
*   **Advanced**: Jericho (Text-based), MetaDrive (Driving), MiniGrid. [zoo/README.md:22-28]()

Sources: [zoo/README.md:7-32](), [CHANGELOG.md:2-5]()

## Installation and Technical Stack

LightZero is built for **PyTorch** and leverages **Cython** and **C++** for performance-critical components.

*   **Core**: PyTorch. [README.md:57-57]()
*   **Performance**: Cython extensions for MCTS. [setup.py:18-19](), [setup.py:85-92]()
*   **OS Support**: Linux, macOS, and Windows (limited). [setup.py:52-59](), [setup.py:134-136]()
*   **Python Version**: >= 3.7. [setup.py:119-119]()

Sources: [setup.py:1-144](), [lzero/config/meta.py:1-20]()

---

# Page: Core Architecture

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

# Page: Model Layer

# Model Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/agent/config/gumbel_muzero/tictactoe_play_with_bot.py](lzero/agent/config/gumbel_muzero/tictactoe_play_with_bot.py)
- [lzero/agent/config/muzero/tictactoe_play_with_bot.py](lzero/agent/config/muzero/tictactoe_play_with_bot.py)
- [lzero/model/alphazero_model.py](lzero/model/alphazero_model.py)
- [lzero/model/efficientzero_model.py](lzero/model/efficientzero_model.py)
- [lzero/model/efficientzero_model_mlp.py](lzero/model/efficientzero_model_mlp.py)
- [lzero/model/muzero_context_model.py](lzero/model/muzero_context_model.py)
- [lzero/model/muzero_model.py](lzero/model/muzero_model.py)
- [lzero/model/muzero_model_mlp.py](lzero/model/muzero_model_mlp.py)
- [lzero/model/muzero_rnn_full_obs_model.py](lzero/model/muzero_rnn_full_obs_model.py)
- [lzero/model/sampled_efficientzero_model.py](lzero/model/sampled_efficientzero_model.py)
- [lzero/model/sampled_efficientzero_model_mlp.py](lzero/model/sampled_efficientzero_model_mlp.py)
- [lzero/model/stochastic_muzero_model.py](lzero/model/stochastic_muzero_model.py)
- [lzero/model/unizero_world_models/transformer.py](lzero/model/unizero_world_models/transformer.py)
- [lzero/model/unizero_world_models/utils.py](lzero/model/unizero_world_models/utils.py)
- [lzero/model/utils.py](lzero/model/utils.py)

</details>



The Model Layer is one of the three core tiers in LightZero's architecture (alongside Policy Layer and MCTS Layer). Models define the neural network architectures that transform observations into latent representations, predict future states and rewards, and guide policy decisions through value estimation. This layer is used by both the Policy Layer during training and the MCTS Layer during planning.

## Model Architecture Overview

All models in LightZero follow a modular three-network design, though the specific implementations vary by algorithm:

```mermaid
graph TD
    subgraph "Core Model Components"
        RepNet["RepresentationNetwork"]
        DynNet["DynamicsNetwork"]
        PredNet["PredictionNetwork"]
    end
    
    Obs["Observation"] --> RepNet
    RepNet --> LatentState["latent_state"]
    
    LatentState --> PredNet
    PredNet --> Value["value"]
    PredNet --> PolicyLogits["policy_logits"]
    
    LatentState --> |"+Action"| DynNet
    DynNet --> NextState["next_latent_state"]
    DynNet --> Reward["reward"]
    
    NextState --> PredNet2["PredictionNetwork"]
    PredNet2 --> Value2["value"]
    PredNet2 --> PolicyLogits2["policy_logits"]
```

Sources:
- [lzero/model/muzero_model.py:53-56]() - `MuZeroModel` component overview
- [lzero/model/efficientzero_model.py:54-57]() - `EfficientZeroModel` component overview
- [lzero/model/muzero_model_mlp.py:44-46]() - `MuZeroModelMLP` component overview
- [lzero/model/sampled_efficientzero_model.py:62-65]() - `SampledEfficientZeroModel` component overview

## Model Inference Flow

All models expose two key methods for inference: `initial_inference` and `recurrent_inference`. These are called by the Policy Layer during data collection and by MCTS during planning.

### Initial Inference

```mermaid
flowchart TD
    Obs["obs: torch.Tensor"] --> InitInf["model.initial_inference(obs)"]
    InitInf --> RepNet["representation_network"]
    RepNet --> LatentState["latent_state"]
    LatentState --> PredNet["prediction_network"]
    PredNet --> Output["MZNetworkOutput / EZNetworkOutput"]
    Output --> Value["value"]
    Output --> PolicyLogits["policy_logits"]
    Output --> Reward["reward (zero in initial)"]
```

### Recurrent Inference

```mermaid
flowchart TD
    State["latent_state"] --> RecurInf["model.recurrent_inference(state, action)"]
    Action["action"] --> RecurInf
    RecurInf --> DynNet["dynamics_network"]
    DynNet --> NextState["next_latent_state"]
    DynNet --> Reward["reward / value_prefix"]
    NextState --> PredNet["prediction_network"]
    PredNet --> Output["MZNetworkOutput / EZNetworkOutput"]
    Output --> Value["value"]
    Output --> PolicyLogits["policy_logits"]
```

Sources:
- [lzero/model/muzero_model.py:195-214]() - `initial_inference` in MuZero
- [lzero/model/muzero_model.py:216-240]() - `recurrent_inference` in MuZero
- [lzero/model/efficientzero_model.py:207-228]() - `recurrent_inference` in EfficientZero (returning `value_prefix`)

## Representation Networks

Representation networks transform raw observations into latent state representations. LightZero provides different implementations based on input type:

| Class | Input Type | Architecture | Used By |
|-------|------------|--------------|---------|
| `RepresentationNetwork` | Image (C,H,W) | Conv + ResBlocks + optional downsampling | MuZero, EfficientZero, Stochastic MuZero |
| `RepresentationNetworkMLP` | Vector (N,) | MLP with configurable layers | MuZero MLP, EfficientZero MLP |

Sources:
- [lzero/model/muzero_model.py:136-142]() - Conv-based `RepresentationNetwork` instantiation
- [lzero/model/muzero_model_mlp.py:104-106]() - MLP-based `RepresentationNetworkMLP` instantiation
- [lzero/model/stochastic_muzero_model.py:120-125]() - `RepresentationNetwork` in Stochastic MuZero

## Dynamics Networks

Dynamics networks predict the next latent state and rewards. In MuZero, it predicts the immediate reward; in EfficientZero, it uses an LSTM to predict the `value_prefix`.

### Concrete Implementations

| Class | Input | Output | Architecture | Used By |
|-------|-------|--------|--------------|---------|
| `DynamicsNetwork` | Latent state + action | Next state + reward | Conv + ResBlocks | MuZero (images) |
| `DynamicsNetworkMLP` | Latent state + action | Next state + reward | MLP with optional residual | MuZero (vectors) |
| `DynamicsNetwork` (EZ) | Latent state + action + LSTM state | Next state + value_prefix + LSTM state | Conv + ResBlocks + LSTM | EfficientZero (images) |

**Key Differences:**
- MuZero dynamics outputs single-step `reward` [lzero/model/muzero_model.py:237-238]().
- EfficientZero dynamics outputs cumulative `value_prefix` and maintains LSTM hidden state [lzero/model/efficientzero_model.py:225-227]().

Sources:
- [lzero/model/muzero_model.py:144-152]() - MuZero `DynamicsNetwork`
- [lzero/model/muzero_model_mlp.py:108-117]() - MuZero `DynamicsNetworkMLP`
- [lzero/model/efficientzero_model.py:149-161]() - EfficientZero `DynamicsNetwork` with LSTM

## Prediction Networks

Prediction networks estimate values and policy logits from latent states.

| Class | Output | Features | Used By |
|-------|--------|----------|---------|
| `PredictionNetwork` | Value + Policy logits | Conv/MLP Heads | MuZero, AlphaZero |
| `PredictionNetworkMLP` | Value + Policy logits | Pure MLP Heads | MuZero MLP |
| `ReparameterizationHead` | Continuous mu/sigma | Gaussian policy | Sampled EfficientZero |

Sources:
- [lzero/model/muzero_model.py:154-162]() - MuZero `PredictionNetwork`
- [lzero/model/sampled_efficientzero_model.py:144-162]() - `ReparameterizationHead` for continuous actions
- [lzero/model/alphazero_model.py:119-137]() - AlphaZero `PredictionNetwork`

## Model Registry and Variants

Models are registered via `@MODEL_REGISTRY.register()` and instantiated by policies.

```mermaid
flowchart TD
    Registry["MODEL_REGISTRY"]
    Registry --> AlphaZeroModel["'AlphaZeroModel'"]
    Registry --> MuZeroModel["'MuZeroModel'"]
    Registry --> EfficientZeroModel["'EfficientZeroModel'"]
    Registry --> SampledEfficientZeroModel["'SampledEfficientZeroModel'"]
    Registry --> StochasticMuZeroModel["'StochasticMuZeroModel'"]
    Registry --> MuZeroRNNFullObsModel["'MuZeroRNNFullObsModel'"]
    
    subgraph "Specialized Backbones"
        MuZeroModel --> ConvRes["Convolutional Residual"]
        MuZeroModelMLP["'MuZeroModelMLP'"] --> MLP["MLP Layers"]
        MuZeroRNNFullObsModel --> GRU["GRU Backbone"]
    end
```

### AlphaZeroModel
Specialized for board games where the environment dynamics are known. It lacks a dynamics network because MCTS uses the environment's actual transition function.
Sources: [lzero/model/alphazero_model.py:19-20](), [lzero/model/alphazero_model.py:139-146]()

### EfficientZero variants
Adds an LSTM hidden state to the dynamics network to predict the `value_prefix` (cumulative reward).
Sources: [lzero/model/efficientzero_model.py:19-20](), [lzero/model/efficientzero_model_mlp.py:13-14]()

### Sampled MuZero/EfficientZero
Designed for continuous action spaces. It uses a `ReparameterizationHead` to sample actions during planning.
Sources: [lzero/model/sampled_efficientzero_model.py:16-17](), [lzero/model/sampled_efficientzero_model_mlp.py:14-15]()

### Stochastic MuZero
Introduces a `ChanceEncoder` and afterstates to handle stochastic environments by separating deterministic actions from stochastic outcomes.
Sources: [lzero/model/stochastic_muzero_model.py:14-15](), [lzero/model/stochastic_muzero_model.py:127-129]()

### MuZero RNN Full Observation
A variant using a GRU backbone that utilizes full observation history, proposed in the UniZero paper.
Sources: [lzero/model/muzero_rnn_full_obs_model.py:18-19](), [lzero/model/muzero_rnn_full_obs_model.py:56-60]()

## Special Techniques

### Categorical Distributions
LightZero represents values and rewards as discrete probability distributions over a fixed support range to improve stability.
- `reward_support_range`: Range for categorical reward output [lzero/model/muzero_model.py:34]().
- `value_support_range`: Range for categorical value output [lzero/model/muzero_model.py:35]().

### Self-Supervised Learning (SSL) Loss
Auxiliary loss proposed in EfficientZero to improve representation learning. It uses projection and prediction heads to ensure consistency between predicted latent states and actual observation encodings.
Sources: [lzero/model/efficientzero_model.py:163-178](), [lzero/model/muzero_model.py:164-179]()

### SimNorm and Learnable Scales
Advanced normalization and curriculum learning tools used in transformer-based world models (UniZero).
- `SimNorm`: Simplicial Normalization for stable latent activations [lzero/model/unizero_world_models/transformer.py:24]().
- `LearnableScale`: A scalar parameter constrained via tanh [lzero/model/unizero_world_models/transformer.py:27-37]().
- `CurriculumLoRALinear`: Low-Rank Adaptation with multiple stages for fine-tuning [lzero/model/unizero_world_models/transformer.py:70-86]().

Sources:
- [lzero/model/unizero_world_models/transformer.py]()
- [lzero/model/unizero_world_models/utils.py]()

---

# Page: Policy Layer

# Policy Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/entry/__init__.py](lzero/entry/__init__.py)
- [lzero/entry/train_muzero.py](lzero/entry/train_muzero.py)
- [lzero/mcts/buffer/game_buffer_sampled_unizero.py](lzero/mcts/buffer/game_buffer_sampled_unizero.py)
- [lzero/model/sampled_muzero_model_mlp.py](lzero/model/sampled_muzero_model_mlp.py)
- [lzero/policy/efficientzero.py](lzero/policy/efficientzero.py)
- [lzero/policy/muzero.py](lzero/policy/muzero.py)
- [lzero/policy/muzero_multitask.py](lzero/policy/muzero_multitask.py)
- [lzero/policy/sampled_efficientzero.py](lzero/policy/sampled_efficientzero.py)
- [lzero/policy/sampled_muzero.py](lzero/policy/sampled_muzero.py)
- [lzero/policy/sampled_unizero_multitask.py](lzero/policy/sampled_unizero_multitask.py)
- [lzero/policy/scaling_transform.py](lzero/policy/scaling_transform.py)
- [lzero/policy/unizero_multitask.py](lzero/policy/unizero_multitask.py)
- [lzero/policy/utils.py](lzero/policy/utils.py)
- [zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py](zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py)

</details>



The Policy Layer in LightZero serves as the orchestration layer that coordinates the Model Layer and MCTS Layer to implement complete MCTS+RL algorithms. It defines how agents interact with environments during collection, how models are trained during learning, and how performance is evaluated. The Policy Layer implements various algorithms including AlphaZero, MuZero, EfficientZero, and their variants.

**Three-Tier Architecture Position:**
- **Model Layer (2.1)**: Provides neural network architectures (representation, dynamics, prediction networks).
- **Policy Layer (2.2)**: Orchestrates training, collection, and evaluation workflows.
- **MCTS Layer (2.3)**: Provides tree search algorithms guided by policy and value predictions.

The Policy Layer bridges these components by managing neural network models (learn, target, collect, eval), integrating MCTS for action selection, implementing loss computation, and coordinating data flow between replay buffers and model updates [lzero/policy/muzero.py:24-34]().

Sources:
- [lzero/policy/muzero.py:1-34]()
- [lzero/entry/train_muzero.py:1-50]()

## Policy Layer Architecture

**Diagram: Policy Layer Integration with Model and MCTS Layers**
```mermaid
graph TB
    subgraph "Policy_Layer_-_lzero/policy/"
        direction TB
        MuZeroPolicy["MuZeroPolicy\n_init_learn()\n_init_collect()\n_init_eval()"]
        
        subgraph "Policy_Modes"
            LearnMode["_forward_learn(data)\nLoss_Computation\nModel_Update"]
            CollectMode["_forward_collect(obs)\nMCTS-guided\nAction_Selection"]
            EvalMode["_forward_eval(obs)\nPerformance\nAssessment"]
        end
        
        MuZeroPolicy --> LearnMode
        MuZeroPolicy --> CollectMode
        MuZeroPolicy --> EvalMode
    end
    
    subgraph "Model_Layer_-_lzero/model/"
        ModelInstance["MuZeroModel\ninitial_inference()\nrecurrent_inference()"]
        TargetModel["_target_model\nStable_Targets"]
    end
    
    subgraph "MCTS_Layer_-_lzero/mcts/"
        MCTSCtree["MCTSCtree\nsearch()"]
        MCTSPtree["MCTSPtree\nsearch()"]
    end
    
    LearnMode --> |"Forward_Pass"| ModelInstance
    LearnMode --> |"Target_Values"| TargetModel
    CollectMode --> |"Inference"| ModelInstance
    CollectMode --> |"Tree_Search"| MCTSCtree
    CollectMode --> |"Tree_Search"| MCTSPtree
    EvalMode --> |"Inference"| ModelInstance
    EvalMode --> |"Tree_Search"| MCTSCtree
    EvalMode --> |"Tree_Search"| MCTSPtree
    
    TargetModel -.-> |"Periodic_Update"| ModelInstance
```

**Diagram: Policy Class Implementations**
```mermaid
graph LR
    subgraph "Algorithm_Implementations"
        AlphaZero["AlphaZeroPolicy\nlzero/policy/alphazero.py"]
        MuZero["MuZeroPolicy\nlzero/policy/muzero.py"]
        EfficientZero["EfficientZeroPolicy\nlzero/policy/efficientzero.py"]
        SampledEZ["SampledEfficientZeroPolicy\nlzero/policy/sampled_efficientzero.py"]
        GumbelMZ["GumbelMuZeroPolicy\nlzero/policy/gumbel_muzero.py"]
        UniZero["UniZeroPolicy\nlzero/policy/unizero.py"]
        UniZeroMT["UniZeroMTPolicy\nlzero/policy/unizero_multitask.py"]
    end
    
    subgraph "Use_Cases"
        BoardGames["Board_Games\nPerfect_Info"]
        GeneralRL["General_RL\nImage/Vector_Obs"]
        ContinuousCtrl["Continuous_Control\nSampled_Actions"]
        MultiTask["Multi-Task_Learning\nShared_Backbone"]
    end
    
    AlphaZero --> BoardGames
    MuZero --> GeneralRL
    EfficientZero --> GeneralRL
    SampledEZ --> ContinuousCtrl
    UniZero --> GeneralRL
    UniZeroMT --> MultiTask
```

Sources:
- [lzero/policy/muzero.py:24-34]()
- [lzero/policy/efficientzero.py:23-28]()
- [lzero/policy/sampled_efficientzero.py:25-30]()
- [lzero/policy/unizero_multitask.py:154-162]()

## Policy Class Hierarchy

**Diagram: Policy Class Inheritance and Key Methods**
```mermaid
classDiagram
    class Policy {
        <<ding.policy.base_policy>>
        +learn_mode
        +collect_mode
        +eval_mode
        +_init_learn()
        +_init_collect()
        +_init_eval()
    }
    
    class MuZeroPolicy {
        +_model
        +_target_model
        +_optimizer
        +_collect_mcts
        +value_support
        +reward_support
        +_forward_learn(data)
        +_forward_collect(data)
    }
    
    class EfficientZeroPolicy {
        +_compute_target_reward_value()
        +_forward_learn(data)
    }
    
    class SampledEfficientZeroPolicy {
        +_calculate_policy_loss_cont()
        +_calculate_policy_loss_disc()
    }
    
    class UniZeroPolicy {
        +world_model_cfg
        +_forward_learn(data)
    }

    class UniZeroMTPolicy {
        +task_num
        +_forward_learn(data)
    }
    
    Policy <|-- MuZeroPolicy
    MuZeroPolicy <|-- EfficientZeroPolicy
    MuZeroPolicy <|-- UniZeroPolicy
    EfficientZeroPolicy <|-- SampledEfficientZeroPolicy
    UniZeroPolicy <|-- UniZeroMTPolicy
```

The hierarchy shows that most policies inherit from `MuZeroPolicy` [lzero/policy/muzero.py:24](). `EfficientZeroPolicy` extends MuZero with value prefix prediction [lzero/policy/efficientzero.py:24-28](). `SampledEfficientZeroPolicy` further extends this to support continuous action spaces through action sampling [lzero/policy/sampled_efficientzero.py:26-30]().

Sources:
- [lzero/policy/muzero.py:24-25]()
- [lzero/policy/efficientzero.py:23-28]()
- [lzero/policy/sampled_efficientzero.py:25-30]()
- [lzero/policy/unizero_multitask.py:154-162]()

## Core Policy Components

### Neural Network Model Management
Policies manage multiple versions of the neural network to ensure training stability and efficiency:
- `_model`: The primary network being updated [lzero/policy/muzero.py:272]().
- `_target_model`: A wrapped version of `_model` used for stable bootstrap targets, updated every `target_update_freq` [lzero/policy/muzero.py:280](), [lzero/policy/efficientzero.py:126]().
- `_optimizer`: Configured via `configure_optimizers`, supporting AdamW, SGD, and Adam [lzero/policy/muzero.py:20](), [lzero/policy/utils.py:22]().

### Value Transformation and Support
To handle high-variance rewards and values, LightZero uses categorical distributions over discrete supports:
- `DiscreteSupport`: Defines a range of atoms (e.g., -300 to 301) for value/reward prediction [lzero/policy/scaling_transform.py:6-14]().
- `phi_transform`: Maps a scalar to a categorical distribution using linear interpolation [lzero/policy/scaling_transform.py:111-148]().
- `InverseScalarTransform`: Converts categorical predictions back to scalar values for environment interaction [lzero/policy/scaling_transform.py:64-92]().

### Multi-Task Components
For multi-task variants like `UniZeroMTPolicy`, the policy manages task-specific gradients and parameters:
- `WrappedModel`: Groups shared parameters (tokenizer, transformer, embeddings) for gradient correction methods like MoCo [lzero/policy/unizero_multitask.py:51-84]().
- `generate_task_loss_dict`: Formats individual task losses for logging and weighting [lzero/policy/unizero_multitask.py:29-48]().

Sources:
- [lzero/policy/muzero.py:48-62]()
- [lzero/policy/scaling_transform.py:6-148]()
- [lzero/policy/unizero_multitask.py:51-84]()

## Policy Operation Modes

### Learn Mode
The learning process coordinates data unrolling and loss calculation:
1. **Initial Inference**: Uses the representation network to get the initial latent state from the first observation [lzero/policy/muzero.py:400-420]().
2. **Recurrent Unrolling**: Iteratively applies the dynamics network for `num_unroll_steps` to predict future states, rewards, and values [lzero/policy/muzero.py:430-450]().
3. **Loss Aggregation**: Combines policy loss, value loss, and reward loss. Variants like EfficientZero add a self-supervised consistency loss [lzero/policy/efficientzero.py:41-43]().

### Collect Mode
Collection uses MCTS to select actions that balance exploration and exploitation:
- **Tree Search**: `_forward_collect` triggers `MCTSCtree.search()` to build a search tree [lzero/policy/muzero.py:674-811]().
- **Action Selection**: Actions are sampled based on the visit count distribution, modified by `visit_count_temperature` [lzero/policy/scaling_transform.py:95-107]().
- **Random Collection**: Initial data can be gathered using `LightZeroRandomPolicy` to seed the replay buffer [lzero/entry/train_muzero.py:16-144]().

### Eval Mode
Evaluation focuses on deterministic performance:
- Disables exploration noise and sets temperature to a low value or 1.0 for greedy selection [lzero/policy/muzero.py:926-973]().

Sources:
- [lzero/policy/muzero.py:360-811]()
- [lzero/policy/scaling_transform.py:95-107]()
- [lzero/entry/train_muzero.py:140-151]()

## Policy Algorithm Variants

| Algorithm | Key Features | Target Environments |
|-----------|--------------|---------------------|
| **MuZero** | Learned dynamics, discrete actions [lzero/policy/muzero.py:24]() | Atari, Board Games |
| **EfficientZero** | Value prefix, SSL loss, LSTM states [lzero/policy/efficientzero.py:24]() | Sample-efficient RL |
| **Sampled MuZero** | Action sampling for large spaces [lzero/policy/sampled_muzero.py:26]() | Large discrete/continuous |
| **Sampled EfficientZero** | Continuous action support via Gaussian heads [lzero/policy/sampled_efficientzero.py:26]() | Box2D, MuJoCo |
| **UniZero** | Transformer-based world model [lzero/policy/unizero_multitask.py:155]() | Complex long-horizon tasks |

Sources:
- [lzero/policy/muzero.py:24-34]()
- [lzero/policy/efficientzero.py:23-28]()
- [lzero/policy/sampled_efficientzero.py:25-30]()
- [lzero/policy/unizero_multitask.py:154-162]()

## Training Orchestration

The policy is the central entity in the `train_muzero` entry point, which connects the policy to workers and buffers [lzero/entry/train_muzero.py:24-31]().

**Diagram: Training Loop Data Flow**
```mermaid
graph TD
    subgraph "Entry_Point_-_lzero/entry/train_muzero.py"
        Collector["MuZeroCollector\n(policy.collect_mode)"]
        Learner["BaseLearner\n(policy.learn_mode)"]
        Buffer["GameBuffer\n(e.g., MuZeroGameBuffer)"]
    end

    Collector -->|"Collect_Transitions"| Buffer
    Buffer -->|"Sample_Batch"| Learner
    Learner -->|"Update_Weights"| Policy["Policy_Instance"]
    Policy -->|"Sync_Weights"| Collector
    
    subgraph "Policy_Internal_Logic"
        Search["MCTS_Search\n(MCTSCtree)"]
        Transform["Scalar_Transform\n(phi_transform)"]
    end
    
    Collector -.-> Search
    Learner -.-> Transform
```

Sources:
- [lzero/entry/train_muzero.py:100-128]()
- [lzero/mcts/buffer/game_buffer_sampled_unizero.py:18-22]()
- [lzero/policy/scaling_transform.py:111-124]()

---

# Page: MCTS Layer

# MCTS Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/mcts/buffer/game_buffer.py](lzero/mcts/buffer/game_buffer.py)
- [lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt](lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt)
- [lzero/mcts/ctree/ctree_alphazero/CMakeLists_mcts.txt](lzero/mcts/ctree/ctree_alphazero/CMakeLists_mcts.txt)
- [lzero/mcts/ctree/ctree_alphazero/CMakeLists_node.txt](lzero/mcts/ctree/ctree_alphazero/CMakeLists_node.txt)
- [lzero/mcts/ctree/ctree_efficientzero/ez_tree.pxd](lzero/mcts/ctree/ctree_efficientzero/ez_tree.pxd)
- [lzero/mcts/ctree/ctree_efficientzero/ez_tree.pyx](lzero/mcts/ctree/ctree_efficientzero/ez_tree.pyx)
- [lzero/mcts/ctree/ctree_efficientzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_efficientzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_efficientzero/lib/cnode.h](lzero/mcts/ctree/ctree_efficientzero/lib/cnode.h)
- [lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.h](lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.h)
- [lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_muzero/lib/cnode.h](lzero/mcts/ctree/ctree_muzero/lib/cnode.h)
- [lzero/mcts/ctree/ctree_muzero/mz_tree.pxd](lzero/mcts/ctree/ctree_muzero/mz_tree.pxd)
- [lzero/mcts/ctree/ctree_muzero/mz_tree.pyx](lzero/mcts/ctree/ctree_muzero/mz_tree.pyx)
- [lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pxd](lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pxd)
- [lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pyx](lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pyx)
- [lzero/mcts/ctree/ctree_sampled_efficientzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_sampled_efficientzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_sampled_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_sampled_muzero/lib/cnode.cpp)
- [lzero/mcts/ptree/ptree_ez.py](lzero/mcts/ptree/ptree_ez.py)
- [lzero/mcts/ptree/ptree_mz.py](lzero/mcts/ptree/ptree_mz.py)
- [lzero/mcts/ptree/ptree_sez.py](lzero/mcts/ptree/ptree_sez.py)
- [lzero/mcts/ptree/ptree_stochastic_mz.py](lzero/mcts/ptree/ptree_stochastic_mz.py)
- [lzero/mcts/tree_search/mcts_ctree.py](lzero/mcts/tree_search/mcts_ctree.py)
- [lzero/mcts/tree_search/mcts_ctree_sampled.py](lzero/mcts/tree_search/mcts_ctree_sampled.py)
- [lzero/mcts/tree_search/mcts_ptree.py](lzero/mcts/tree_search/mcts_ptree.py)
- [lzero/mcts/tree_search/mcts_ptree_sampled.py](lzero/mcts/tree_search/mcts_ptree_sampled.py)
- [lzero/model/unizero_world_models/tokenizer.py](lzero/model/unizero_world_models/tokenizer.py)
- [lzero/worker/__init__.py](lzero/worker/__init__.py)

</details>



## Purpose and Scope

The MCTS Layer is one of the three core components of LightZero's architecture, responsible for implementing Monte Carlo Tree Search algorithms that guide action selection during both training and inference. This layer defines the tree data structures (nodes and roots), implements the four MCTS phases (selection, expansion, simulation, backpropagation), and provides both Python and C++ implementations for flexibility and performance.

For information about how MCTS interacts with neural network models, see **2.1 Model Layer**. For information about how MCTS is used within the training pipeline, see **2.2 Policy Layer**. For details on how MCTS search statistics are stored in replay buffers, see **2.4 Game Buffers and Replay**.

## Architecture Overview

The MCTS Layer sits between the Policy Layer and Model Layer, using model predictions to guide tree search and returning search statistics to inform action selection and policy improvement.

```mermaid
graph TB
    subgraph "MCTS Layer Architecture"
        subgraph "Core Data Structures"
            Node["Node (ptree_mz.py / cnode.cpp)<br/>- prior<br/>- visit_count<br/>- value_sum<br/>- children<br/>- reward"]
            Roots["Roots (ptree_mz.py / mz_tree.pyx)<br/>- roots: List[Node]<br/>- prepare()<br/>- get_distributions()"]
            SearchResults["SearchResults (ptree_mz.py / cnode.cpp)<br/>- nodes<br/>- search_paths<br/>- latent_state_index"]
        end
        
        subgraph "Core Algorithms"
            SelectChild["select_child() (cnode.cpp)<br/>UCB score computation"]
            BatchTraverse["batch_traverse() (ptree_mz.py / mz_tree.pyx)<br/>Selection + Expansion"]
            Backprop["backpropagate() (ptree_mz.py / mz_tree.pyx)<br/>Value propagation"]
            ComputeUCB["compute_ucb_score() (ptree_mz.py)<br/>Prior + Value scores"]
        end
        
        subgraph "Implementation Variants"
            PythonMCTS["Python Implementation (ptree)<br/>ptree_mz.py<br/>ptree_ez.py<br/>ptree_sez.py<br/>ptree_stochastic_mz.py"]
            CppMCTS["C++ Implementation (ctree)<br/>ctree_muzero<br/>ctree_efficientzero<br/>ctree_gumbel_muzero"]
        end
        
        subgraph "Supporting Components"
            MinMaxStats["MinMaxStats (minimax.py)<br/>Value normalization"]
            GameSegment["GameSegment (game_segment.py)<br/>Search statistics storage"]
        end
    end
    
    subgraph "External Interfaces"
        PolicyLayer["Policy Layer<br/>Orchestrates search"]
        ModelLayer["Model Layer<br/>Provides predictions"]
    end
    
    PolicyLayer -->|"initial_inference()<br/>recurrent_inference()"| ModelLayer
    ModelLayer -->|"policy_logits<br/>value<br/>reward"| Roots
    Roots --> Node
    Node --> SelectChild
    SelectChild --> ComputeUCB
    ComputeUCB --> MinMaxStats
    BatchTraverse --> SearchResults
    Backprop --> Node
    SearchResults -->|"visit counts<br/>root values"| PolicyLayer
    Node -->|"store_search_stats()"| GameSegment
    
    PythonMCTS -.->|"implements"| SelectChild
    PythonMCTS -.->|"implements"| BatchTraverse
    PythonMCTS -.->|"implements"| Backprop
    CppMCTS -.->|"optimized version"| PythonMCTS
```

**Diagram 1: MCTS Layer Architecture**

Sources: [lzero/mcts/ptree/ptree_mz.py:14-115](), [lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp:45-147](), [lzero/mcts/tree_search/mcts_ctree.py:19-135]()

## Core Data Structures

### Node Class

The `Node` class represents a single node in the MCTS tree. LightZero provides both Python (`ptree`) and C++ (`ctree`) implementations. Each node stores statistics accumulated during search and maintains references to its child nodes.

| Attribute | Type | Description |
|-----------|------|-------------|
| `prior` | `float` | Prior probability from policy network [lzero/mcts/ptree/ptree_mz.py:32]() |
| `visit_count` | `int` | Number of times this node has been visited [lzero/mcts/ptree/ptree_mz.py:35]() |
| `value_sum` | `float` | Cumulative value from backpropagation [lzero/mcts/ptree/ptree_mz.py:36]() |
| `children` | `Dict` | Child nodes indexed by action [lzero/mcts/ptree/ptree_mz.py:41]() |
| `legal_actions` | `List` | Valid actions from this node [lzero/mcts/ptree/ptree_mz.py:33]() |
| `reward` | `float` | Immediate reward (MuZero) [lzero/mcts/ptree/ptree_mz.py:39]() |
| `value_prefix` | `float` | Cumulative reward (EfficientZero) [lzero/mcts/ptree/ptree_ez.py:41]() |
| `to_play` | `int` | Player turn indicator [lzero/mcts/ptree/ptree_mz.py:38]() |

**Key Node Methods:**

```mermaid
graph LR
    Node["Node (ptree/ctree)"]
    
    Node --> Expand["expand()<br/>Create child nodes<br/>from policy logits"]
    Node --> AddNoise["add_exploration_noise()<br/>Add Dirichlet noise<br/>to root priors"]
    Node --> ComputeMeanQ["compute_mean_q()<br/>Calculate mean Q-value<br/>of children"]
    Node --> GetTraj["get_trajectory()<br/>Return best action<br/>sequence"]
    Node --> GetDist["get_children_distribution()<br/>Return visit count<br/>distribution"]
    
    Expand -->|"MuZero"| RewardBased["Uses reward [lzero/mcts/ptree/ptree_mz.py:46]"]
    Expand -->|"EfficientZero"| ValuePrefixBased["Uses value_prefix [lzero/mcts/ptree/ptree_ez.py:47]"]
```

**Diagram 2: Node Class Methods**

Sources: [lzero/mcts/ptree/ptree_mz.py:46-115](), [lzero/mcts/ptree/ptree_ez.py:47-124](), [lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp:83-147]()

### Roots Class

The `Roots` class manages a batch of root nodes simultaneously, enabling efficient batch processing during MCTS.

| Method | Purpose |
|--------|---------|
| `__init__(root_num, legal_actions)` | Initialize batch of root nodes [lzero/mcts/tree_search/mcts_ctree.py:64]() |
| `prepare()` | Expand roots with exploration noise [lzero/mcts/ptree/ptree_mz.py:209]() |
| `get_trajectories()` | Get best action sequences from all roots [lzero/mcts/ptree/ptree_mz.py:284]() |
| `get_distributions()` | Get visit count distributions from all roots [lzero/mcts/ptree/ptree_mz.py:261]() |

Sources: [lzero/mcts/ptree/ptree_mz.py:189-304](), [lzero/mcts/tree_search/mcts_ctree.py:64-73]()

### SearchResults Class

The `SearchResults` class (or `ResultsWrapper` in C++) records the outcomes of MCTS simulations for a batch of roots, facilitating data transport between C++ and Python.

| Attribute | Purpose |
|-----------|---------|
| `nodes` | Leaf nodes reached in each simulation [lzero/mcts/ptree/ptree_mz.py:306]() |
| `search_paths` | Full paths from root to leaf [lzero/mcts/ptree/ptree_mz.py:306]() |
| `latent_state_index_in_search_path` | Search depth (x-index) of leaf nodes [lzero/mcts/tree_search/mcts_ctree.py:117]() |
| `latent_state_index_in_batch` | Batch index (y-index) of leaf nodes [lzero/mcts/tree_search/mcts_ctree.py:118]() |

Sources: [lzero/mcts/ptree/ptree_mz.py:306-328](), [lzero/mcts/tree_search/mcts_ctree.py:115-135]()

## MCTS Search Algorithm

The MCTS algorithm consists of four phases executed repeatedly for a fixed number of simulations.

### Selection Phase: UCB Score Computation

The Upper Confidence Bound (UCB) formula balances exploration and exploitation. In LightZero, this is implemented in `compute_ucb_score` [lzero/mcts/ptree/ptree_mz.py:370]().

**UCB Score Logic:**
1.  **Prior Score**: Calculated using the node's prior probability, visit count, and a polynomial exploration constant `pb_c` [lzero/mcts/ptree/ptree_mz.py:393-397]().
2.  **Value Score**: Derived from the mean Q-value of the child. If the child hasn't been visited, a `parent_mean_q` is used [lzero/mcts/ptree/ptree_mz.py:402-409]().
3.  **Normalization**: Value scores are normalized using `MinMaxStats` to ensure they are on the same scale as the prior score [lzero/mcts/ptree/ptree_mz.py:412]().

### Expansion Phase: Node Creation

Expansion occurs when a simulation reaches a leaf node.
1.  **Batch Traverse**: `batch_traverse` is called to find leaf nodes for the entire batch [lzero/mcts/tree_search/mcts_ctree.py:126]().
2.  **Model Inference**: The `recurrent_inference` of the world model predicts the `policy_logits`, `value`, and `reward` for the new states [lzero/mcts/tree_search/mcts_ctree.py:155]().
3.  **Node Expansion**: The `expand` method creates child nodes and initializes their priors using a softmax of the predicted `policy_logits` [lzero/mcts/ptree/ptree_mz.py:66-69]().

### Backpropagation Phase

The `batch_backpropagate` function updates node statistics along the search path [lzero/mcts/tree_search/mcts_ctree.py:175]().
-   **Visit Count**: Incremented for every node in the path.
-   **Value Sum**: The predicted value (and rewards/value prefixes) are propagated upwards to update the `value_sum` of parent nodes [lzero/mcts/ptree/ptree_mz.py:551-615]().
-   **MinMax Stats**: The running minimum and maximum values seen during search are updated to support UCB normalization [lzero/mcts/tree_search/mcts_ctree.py:106]().

## Implementation Variants

### Python (ptree) vs C++ (ctree)

LightZero provides two parallel implementations. The Python implementation (`ptree`) is used for debugging and algorithm prototyping, while the C++ implementation (`ctree`) provides high-performance execution via Cython bindings.

| Feature | Python (`ptree`) | C++ (`ctree`) |
|---------|-----------------|---------------|
| **Core Files** | `ptree_mz.py`, `ptree_ez.py` | `cnode.cpp`, `mz_tree.pyx` |
| **Performance** | Standard | High (Optimized C++) |
| **Flexibility** | High (Pure Python) | Medium (Requires Re-compilation) |
| **Algorithms** | All variants | MuZero, EfficientZero, Gumbel |

Sources: [lzero/mcts/ptree/ptree_mz.py:1-13](), [lzero/mcts/ctree/ctree_muzero/mz_tree.pyx:1-10](), [lzero/mcts/tree_search/mcts_ctree.py:8-10]()

### Algorithm-Specific Variants

1.  **MuZero MCTS**: Uses standard rewards and values [lzero/mcts/ptree/ptree_mz.py:1-13]().
2.  **EfficientZero MCTS**: Uses `value_prefix` (cumulative rewards) and supports `is_reset` for environment resets within search [lzero/mcts/ptree/ptree_ez.py:1-13]().
3.  **Sampled MCTS**: Handles continuous or large discrete action spaces by sampling `K` actions per node using `torch.multinomial` or Gaussian sampling [lzero/mcts/ptree/ptree_sez.py:101-145]().
4.  **Stochastic MuZero**: Introduces `is_chance` nodes to model environmental stochasticity [lzero/mcts/ptree/ptree_stochastic_mz.py:23-51]().
5.  **Gumbel MuZero**: Implements the Gumbel-Max trick for deterministic search without Dirichlet noise [lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.cpp:62-90]().

## Integration with Buffer Layer

MCTS results are critical for training. The `GameBuffer` samples transitions and prepares targets based on MCTS search statistics [lzero/mcts/buffer/game_buffer.py:16-43]().

```mermaid
graph LR
    MCTS["MCTS Search"] --> Stats["Search Statistics<br/>(Visit Counts, Root Value)"]
    Stats --> GameSegment["GameSegment<br/>(game_segment.py)"]
    GameSegment --> Buffer["GameBuffer<br/>(game_buffer.py)"]
    Buffer --> Training["Policy Training<br/>(Target Policy & Value)"]
```

**Diagram 3: MCTS Data Flow to Training**

Sources: [lzero/mcts/buffer/game_buffer.py:105-155](), [lzero/mcts/tree_search/mcts_ctree.py:175-185]()

---

# Page: Game Buffers and Replay

# Game Buffers and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/mcts/buffer/game_buffer.py](lzero/mcts/buffer/game_buffer.py)
- [lzero/mcts/buffer/game_buffer_efficientzero.py](lzero/mcts/buffer/game_buffer_efficientzero.py)
- [lzero/mcts/buffer/game_buffer_gumbel_muzero.py](lzero/mcts/buffer/game_buffer_gumbel_muzero.py)
- [lzero/mcts/buffer/game_buffer_muzero.py](lzero/mcts/buffer/game_buffer_muzero.py)
- [lzero/mcts/buffer/game_buffer_rezero_ez.py](lzero/mcts/buffer/game_buffer_rezero_ez.py)
- [lzero/mcts/buffer/game_buffer_rezero_mz.py](lzero/mcts/buffer/game_buffer_rezero_mz.py)
- [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py](lzero/mcts/buffer/game_buffer_sampled_efficientzero.py)
- [lzero/mcts/buffer/game_buffer_sampled_muzero.py](lzero/mcts/buffer/game_buffer_sampled_muzero.py)
- [lzero/mcts/buffer/game_buffer_stochastic_muzero.py](lzero/mcts/buffer/game_buffer_stochastic_muzero.py)
- [lzero/mcts/buffer/game_buffer_unizero.py](lzero/mcts/buffer/game_buffer_unizero.py)
- [lzero/mcts/buffer/game_segment.py](lzero/mcts/buffer/game_segment.py)
- [lzero/mcts/ptree/ptree_az_sampled.py](lzero/mcts/ptree/ptree_az_sampled.py)
- [lzero/mcts/tests/test_game_segment.py](lzero/mcts/tests/test_game_segment.py)
- [lzero/mcts/tests/test_muzero_game_buffer.py](lzero/mcts/tests/test_muzero_game_buffer.py)
- [lzero/mcts/tree_search/mcts_ctree.py](lzero/mcts/tree_search/mcts_ctree.py)
- [lzero/model/unizero_world_models/tokenizer.py](lzero/model/unizero_world_models/tokenizer.py)
- [lzero/policy/tests/config/atari_muzero_config_for_test.py](lzero/policy/tests/config/atari_muzero_config_for_test.py)
- [lzero/policy/tests/config/cartpole_muzero_config_for_test.py](lzero/policy/tests/config/cartpole_muzero_config_for_test.py)
- [zoo/atari/config/atari_unizero_segment_ddp_config.py](zoo/atari/config/atari_unizero_segment_ddp_config.py)
- [zoo/board_games/connect4/envs/test_rule_bot.py](zoo/board_games/connect4/envs/test_rule_bot.py)
- [zoo/classic_control/cartpole/config/cartpole_unizero_config.py](zoo/classic_control/cartpole/config/cartpole_unizero_config.py)

</details>



Game Buffers are a core component in the LightZero framework that store and manage game experiences for training MCTS+RL algorithms like MuZero, EfficientZero, and UniZero. These buffers provide efficient storage, prioritized experience replay, reanalysis mechanisms, and target computation essential for model training.

For information about the Monte Carlo Tree Search component, see page 2.3. For information about data collection workers, see page 2.5.

## Buffer System Overview

The game buffer system consists of two main classes:
1. **`GameSegment`**: Stores individual segments of game trajectories with observations, actions, rewards, and MCTS search statistics [lzero/mcts/buffer/game_segment.py:10-32]().
2. **`GameBuffer`**: Manages collections of `GameSegment` objects and provides operations for sampling and reanalysis [lzero/mcts/buffer/game_buffer.py:16-43]().

### High-Level Architecture

```mermaid
graph TD
    subgraph "Training Loop"
        Collector["Collector"] -->|"push_game_segments()"| Buffer["GameBuffer"]
        Buffer -->|"sample(batch_size, policy)"| Learner["Learner"]
        Learner -->|"update_priority()"| Buffer
        Learner -->|"update model"| Policy["Policy"]
        Policy -->|"guide collection"| Collector
        
        Buffer -->|"reanalyze_buffer()"| Reanalyze["Buffer Reanalysis"]
        Reanalyze -->|"update child_visit_segment"| Buffer
    end
    
    subgraph "GameBuffer Internals"
        Buffer --> game_segment_buffer["game_segment_buffer: List[GameSegment]"]
        Buffer --> game_pos_priorities["game_pos_priorities: np.ndarray"]
        Buffer --> game_segment_game_pos_look_up["game_segment_game_pos_look_up: List[Tuple]"]
        
        game_segment_buffer --> Storage["Storage Management<br/>remove_oldest_data_to_fit()"]
        game_pos_priorities --> Sampling["Priority-based Sampling<br/>_sample_orig_data()"]
        Sampling --> TargetComputation["Target Computation<br/>_compute_target_reward_value()<br/>_compute_target_policy_*()"]
    end
```
Sources: [lzero/mcts/buffer/game_segment.py:10-32](), [lzero/mcts/buffer/game_buffer.py:60-72](), [lzero/mcts/buffer/game_buffer_muzero.py:18-62]()

## GameSegment Structure

A `GameSegment` is the basic building block of the buffer system. It stores observations, actions, rewards, and MCTS search information from a segment of game trajectory. Each segment represents a trajectory slice, often split to manage memory in long episodes [lzero/mcts/buffer/game_segment.py:10-16]().

```mermaid
classDiagram
    class GameSegment {
        +obs_segment: List
        +action_segment: List
        +reward_segment: List
        +child_visit_segment: List
        +root_value_segment: List
        +action_mask_segment: List
        +to_play_segment: List
        +timestep_segment: List
        +improved_policy_probs: List
        +root_sampled_actions: List
        +chance_segment: List
        +game_segment_length: int
        +frame_stack_num: int
        +num_unroll_steps: int
        +td_steps: int
        +reanalyze_time: int
        +append(action, obs, reward, action_mask, to_play, timestep, chance)
        +get_unroll_obs(timestep, num_unroll_steps, padding)
        +get_obs()
        +zero_obs()
        +get_targets(timestep)
        +store_search_stats(visit_counts, root_value, root_sampled_actions, improved_policy, idx)
        +pad_over(next_segment_observations, next_segment_rewards, ...)
        +game_segment_to_array()
        +reset(init_observations)
        +is_full()
    }
```

### Core Data Components

The `GameSegment` class stores the following key components [lzero/mcts/buffer/game_segment.py:77-100]():

1.  **Game State Information**: `obs_segment`, `action_segment`, `reward_segment`, and `timestep_segment`.
2.  **MCTS Search Results**: `child_visit_segment` (visit counts for policy targets), `root_value_segment` (value estimates), and `improved_policy_probs` (for Gumbel MuZero).
3.  **Environment-specific Information**: `action_mask_segment` (valid actions), `to_play_segment` (player turn), and `chance_segment` (for Stochastic MuZero).
4.  **Metadata**: `game_segment_length`, `frame_stack_num`, `num_unroll_steps`, and `td_steps`.

### Key Methods

*   **`append(...)`**: Adds a transition tuple (action, observation, reward, etc.) to the segment [lzero/mcts/buffer/game_segment.py:147-171]().
*   **`get_unroll_obs(...)`**: Retrieves stacked observations `o[t, t + stack frames + num_unroll_steps]` for model unrolling [lzero/mcts/buffer/game_segment.py:101-118]().
*   **`store_search_stats(...)`**: Stores MCTS statistics (visit counts, root values) into the segment after a search is completed [lzero/mcts/buffer/game_segment.py:31-32]().
*   **`pad_over(...)`**: Appends data from the subsequent segment to allow computing n-step returns for transitions at the end of the current segment [lzero/mcts/buffer/game_segment.py:22-23]().
*   **`zero_obs()`**: Returns a frame filled with zeros, used for initialization [lzero/mcts/buffer/game_segment.py:120-127]().

Sources: [lzero/mcts/buffer/game_segment.py:34-100](), [lzero/mcts/buffer/game_segment.py:101-171]()

## Buffer Hierarchy and Implementations

LightZero uses a specialized buffer hierarchy to handle different algorithm requirements:

```mermaid
classDiagram
    GameBuffer <|-- MuZeroGameBuffer
    MuZeroGameBuffer <|-- UniZeroGameBuffer
    MuZeroGameBuffer <|-- SampledMuZeroGameBuffer
    MuZeroGameBuffer <|-- GumbelMuZeroGameBuffer
    
    class GameBuffer {
        <<Abstract>>
        +sample(batch_size, policy)*
        +_make_batch(orig_data, reanalyze_ratio)*
        +_sample_orig_data(batch_size)
    }
    
    class MuZeroGameBuffer {
        +reanalyze_buffer(batch_size, policy)
        +_compute_target_reward_value()
        +_compute_target_policy_reanalyzed()
    }
    
    class UniZeroGameBuffer {
        +sample_type: str
        +_sample_orig_data_episode(batch_size)
    }
```

### Specialized Implementations

1.  **`MuZeroGameBuffer`**: The base implementation for MuZero algorithms. It handles the core logic for sampling transitions and computing targets [lzero/mcts/buffer/game_buffer_muzero.py:18-22]().
2.  **`UniZeroGameBuffer`**: Extends MuZero to support transformer-based world models. It supports both transition and episode-based sampling and manages temporal context (timesteps) [lzero/mcts/buffer/game_buffer_unizero.py:18-50]().
3.  **`SampledEfficientZeroGameBuffer`**: Specialized for continuous or large discrete action spaces. It manages `root_sampled_actions` which are updated during reanalysis [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py:15-21](), [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py:89-101]().

Sources: [lzero/mcts/buffer/game_buffer_muzero.py:18-77](), [lzero/mcts/buffer/game_buffer_unizero.py:18-65](), [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py:15-50]()

## Key Operations

### Prioritized Experience Replay (PER)

The `GameBuffer` implements PER to sample transitions with higher TD-error more frequently [lzero/mcts/buffer/game_buffer.py:105-117]().

1.  **Sampling Probabilities**: Computed as $P(i) = \frac{p_i^\alpha}{\sum_k p_k^\alpha}$ where $p_i$ is the priority [lzero/mcts/buffer/game_buffer.py:125-126]().
2.  **Importance Sampling Weights**: Calculated to correct the bias introduced by non-uniform sampling: $w_i = (N \cdot P(i))^{-\beta}$ [lzero/mcts/buffer/game_buffer.py:136-137]().
3.  **Lookup**: The `game_segment_game_pos_look_up` table maps the global transition index to the specific `GameSegment` and local position [lzero/mcts/buffer/game_buffer.py:142-143]().

### Reanalysis Mechanism

Reanalysis improves sample efficiency by updating target policies using the latest model parameters [lzero/mcts/buffer/game_buffer_muzero.py:89-92]().

*   **Online Reanalysis**: A fraction of the training batch (defined by `reanalyze_ratio`) is re-processed through MCTS during the `sample()` call [lzero/mcts/buffer/game_buffer_muzero.py:151-160]().
*   **Offline Buffer Reanalysis**: The `reanalyze_buffer()` method iterates through stored segments to update their `child_visit_segment` statistics using the latest `target_model` [lzero/mcts/buffer/game_buffer_muzero.py:89-108]().

### Target Computation

Target computation transforms stored experiences into training labels:

1.  **Value Targets**: Computed using TD(n) bootstrapping. The target is the sum of discounted rewards plus the discounted value of the state $n$ steps ahead [lzero/mcts/buffer/game_buffer_muzero.py:75-76]().
2.  **Reward Targets**: The immediate rewards stored in the segment [lzero/mcts/buffer/game_buffer_muzero.py:155-157]().
3.  **Policy Targets**:
    *   **Non-reanalyzed**: Uses the `child_visit_segment` (visit counts) stored during the original collection [lzero/mcts/buffer/game_buffer_muzero.py:162-164]().
    *   **Reanalyzed**: Generated by running fresh MCTS simulations with the current model [lzero/mcts/buffer/game_buffer_muzero.py:158-160]().

Sources: [lzero/mcts/buffer/game_buffer.py:105-143](), [lzero/mcts/buffer/game_buffer_muzero.py:89-164]()

## Configuration Options

Game buffers are configured via the `policy` section of the configuration [zoo/classic_control/cartpole/config/cartpole_unizero_config.py:62-81]().

| Parameter | Description | Default |
| :--- | :--- | :--- |
| `replay_buffer_size` | Capacity in terms of transitions [lzero/mcts/buffer/game_buffer.py:31]() | `1e6` |
| `reanalyze_ratio` | Ratio of batch to reanalyze [lzero/mcts/buffer/game_buffer.py:33]() | `0` |
| `batch_size` | Size of mini-batch for training [lzero/mcts/buffer/game_buffer.py:61]() | - |
| `priority_prob_alpha` | Power factor for prioritization [lzero/mcts/buffer/game_buffer.py:62]() | - |
| `sample_type` | Sampling granularity ('transition' or 'episode') [lzero/mcts/buffer/game_buffer.py:42]() | `'transition'` |

Sources: [lzero/mcts/buffer/game_buffer.py:29-43](), [zoo/classic_control/cartpole/config/cartpole_unizero_config.py:62-81]()

---

# Page: Workers (Collector and Evaluator)

# Workers (Collector and Evaluator)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/worker/alphazero_collector.py](lzero/worker/alphazero_collector.py)
- [lzero/worker/alphazero_evaluator.py](lzero/worker/alphazero_evaluator.py)
- [lzero/worker/muzero_collector.py](lzero/worker/muzero_collector.py)
- [lzero/worker/muzero_evaluator.py](lzero/worker/muzero_evaluator.py)
- [lzero/worker/muzero_segment_collector.py](lzero/worker/muzero_segment_collector.py)

</details>



Workers in LightZero are specialized components responsible for data collection during training and policy evaluation. They implement the interaction loop between policies and environments, managing episode execution, data storage, and performance assessment. This document covers the `Collector` and `Evaluator` implementations for both MuZero and AlphaZero algorithm families.

For information about policies that workers interact with, see page 2.2. For information about game buffers used by collectors, see page 2.4.

## Worker Types and Responsibilities

LightZero provides two worker types registered in DI-engine's worker registries:

1. **Collectors** (`ISerialCollector`): Implement the data collection loop, executing policies in environments and storing transitions for training. Registered via `@SERIAL_COLLECTOR_REGISTRY.register()`. [lzero/worker/muzero_collector.py:20-21](), [lzero/worker/alphazero_collector.py:13-14]().
2. **Evaluators** (`ISerialEvaluator`): Execute policies for performance assessment without data collection. Registered via `@SERIAL_EVALUATOR_REGISTRY.register()`. [lzero/worker/alphazero_evaluator.py:14-15]().

| Worker Class | Registry Key | Base Class | Primary Purpose |
|--------------|--------------|------------|-----------------|
| `MuZeroCollector` | `'episode_muzero'` | `ISerialCollector` | Collect game segments for MuZero-family algorithms [lzero/worker/muzero_collector.py:20-21]() |
| `MuZeroSegmentCollector` | `'segment_muzero'` | `ISerialCollector` | Collect a fixed number of segments per call [lzero/worker/muzero_segment_collector.py:19-20]() |
| `AlphaZeroCollector` | `'episode_alphazero'` | `ISerialCollector` | Collect trajectories for AlphaZero [lzero/worker/alphazero_collector.py:13-14]() |
| `MuZeroEvaluator` | N/A | `ISerialEvaluator` | Evaluate MuZero-family policies [lzero/worker/muzero_evaluator.py:22]() |
| `AlphaZeroEvaluator` | `'alphazero'` | `ISerialEvaluator` | Evaluate AlphaZero policies [lzero/worker/alphazero_evaluator.py:14-15]() |

```mermaid
flowchart TD
    subgraph "Worker System"
        direction TB
        
        subgraph "Collectors"
            MC["MuZeroCollector<br/>@SERIAL_COLLECTOR_REGISTRY<br/>'episode_muzero'"]
            MSC["MuZeroSegmentCollector<br/>@SERIAL_COLLECTOR_REGISTRY<br/>'segment_muzero'"]
            AC["AlphaZeroCollector<br/>@SERIAL_COLLECTOR_REGISTRY<br/>'episode_alphazero'"]
        end
        
        subgraph "Evaluators"
            ME["MuZeroEvaluator"]
            AE["AlphaZeroEvaluator<br/>@SERIAL_EVALUATOR_REGISTRY<br/>'alphazero'"]
        end
    end
    
    ENV["BaseEnvManager<br/>(env)"] <-->|"step(actions)<br/>ready_obs"| Collectors
    Collectors -->|"game_segment_pool<br/>TrajBuffer"| BUF["GameBuffer<br/>ReplayBuffer"]
    ENV <-->|"step(actions)<br/>ready_obs"| Evaluators
    POL["Policy<br/>(forward, reset)"] -->|"policy_output"| Collectors
    POL -->|"policy_output"| Evaluators
    
    Evaluators --> LOG["TensorBoard<br/>wandb<br/>Logger"]
    BUF --> TRN["Learner._forward_learn"]
```

**Diagram 1: Worker System Architecture with Code Entities**

Sources: [lzero/worker/muzero_collector.py:20-27](), [lzero/worker/alphazero_collector.py:13-23](), [lzero/worker/muzero_evaluator.py:22-30](), [lzero/worker/alphazero_evaluator.py:14-23](), [lzero/worker/muzero_segment_collector.py:19-34]()

## Collector Workers

Collectors execute the policy-environment interaction loop and store collected transitions. They manage parallel environments via `BaseEnvManager`, handle episode boundaries, and format data appropriately for training.

### Collector Interface

Both collectors inherit from `ISerialCollector` (from DI-engine) and implement:

| Method | Purpose | Returns |
|--------|---------|---------|
| `reset(policy, env)` | Initialize/reset collector with policy and environment | `None` |
| `reset_env(env)` | Reset or replace the environment | `None` |
| `reset_policy(policy)` | Reset or replace the policy | `None` |
| `collect(n_episode, train_iter, policy_kwargs)` | Collect data (episodes or segments) | `List[Any]` |
| `close()` | Clean up resources | `None` |
| `envstep` (property) | Get total environment steps collected | `int` |

```mermaid
classDiagram
    class ISerialCollector {
        <<DI-engine Interface>>
        +reset(policy, env)
        +reset_env(env)
        +reset_policy(policy)
        +collect(n_episode, train_iter, policy_kwargs) List~Any~
        +close()
        +envstep int
    }
    
    class MuZeroCollector {
        +game_segment_pool: deque
        +policy_config: EasyDict
        +unroll_plus_td_steps: int
        -_env: BaseEnvManager
        -_policy: namedtuple
        -_total_envstep_count: int
        -_rank: int
        -_world_size: int
        +__init__(collect_print_freq, env, policy, tb_logger, exp_name, instance_name, policy_config)
        +collect(n_episode, train_iter, policy_kwargs) List~Any~
        -_compute_priorities(i, pred_values_lst, search_values_lst) ndarray
        -pad_and_save_last_trajectory(i, last_game_segments, last_game_priorities, game_segments, done) None
    }
    
    class AlphaZeroCollector {
        -_traj_buffer: Dict[int, TrajBuffer]
        -_obs_pool: CachePool
        -_policy_output_pool: CachePool
        -_env: BaseEnvManager
        -_policy: namedtuple
        -_total_envstep_count: int
        +__init__(collect_print_freq, env, policy, tb_logger, exp_name, instance_name, env_config)
        +collect(n_episode, train_iter, policy_kwargs) List~Any~
        -reward_shaping(transitions, eval_episode_return) List~dict~
    }
    
    ISerialCollector <|-- MuZeroCollector
    ISerialCollector <|-- AlphaZeroCollector
```

**Diagram 2: Collector Class Hierarchy with Key Attributes**

Sources: [lzero/worker/muzero_collector.py:21-160](), [lzero/worker/alphazero_collector.py:14-148]()

### MuZeroCollector and MuZeroSegmentCollector

`MuZeroCollector` is designed for MCTS+RL algorithms including MuZero, EfficientZero, Sampled EfficientZero, and Gumbel MuZero. It collects experiences in `GameSegment` objects. [lzero/worker/muzero_collector.py:22-27]().

**Key Implementation Details:**

| Attribute/Method | Type/Signature | Description |
|------------------|----------------|-------------|
| `game_segment_pool` | `deque(maxlen=int(1e6))` | Pool storing completed `GameSegment` objects [lzero/worker/muzero_collector.py:157]() |
| `unroll_plus_td_steps` | `int` | `num_unroll_steps + td_steps` for padding [lzero/worker/muzero_collector.py:158]() |
| `collect(...)` | `→ List[Any]` | Main loop; returns `[game_segments, metadata]` [lzero/worker/muzero_collector.py:317]() |
| `_compute_priorities(...)` | `→ np.ndarray` | Computes L1 loss between predicted and search values for PER [lzero/worker/muzero_collector.py:204]() |

`MuZeroSegmentCollector` differs by returning after collecting a specified number of segments (`num_segments`), rather than complete games, providing more flexibility in data collection frequency. [lzero/worker/muzero_segment_collector.py:27-29]().

Sources: [lzero/worker/muzero_collector.py:21-160](), [lzero/worker/muzero_segment_collector.py:20-128]()

### AlphaZeroCollector

`AlphaZeroCollector` is specialized for AlphaZero, focusing on board games and self-play. It collects complete episode trajectories using `TrajBuffer` and performs reward shaping based on game outcomes. [lzero/worker/alphazero_collector.py:14-23]().

**Key Implementation Details:**

| Attribute/Method | Type/Signature | Description |
|------------------|----------------|-------------|
| `_traj_buffer` | `Dict[int, TrajBuffer]` | Per-environment trajectory buffers [lzero/worker/alphazero_collector.py:139]() |
| `reward_shaping(...)` | `→ List[dict]` | Shapes rewards based on player perspective and game outcome [lzero/worker/alphazero_collector.py:363]() |

Sources: [lzero/worker/alphazero_collector.py:14-148](), [lzero/worker/alphazero_collector.py:363-383]()

## Evaluator Workers

Evaluators execute policies for performance assessment without training data collection.

### MuZeroEvaluator

`MuZeroEvaluator` evaluates MuZero-family algorithms by running test episodes with greedy action selection and computing performance metrics. [lzero/worker/muzero_evaluator.py:22-25]().

**Key Implementation Details:**

| Attribute/Method | Type/Signature | Description |
|------------------|----------------|-------------|
| `eval_freq` | `int` | Frequency of evaluation in training iterations [lzero/worker/muzero_evaluator.py:35]() |
| `eval(...)` | `→ Tuple[bool, Dict]` | Runs evaluation; returns `(stop_flag, episode_info)` [lzero/worker/muzero_evaluator.py:193]() |

Sources: [lzero/worker/muzero_evaluator.py:22-107](), [lzero/worker/muzero_evaluator.py:193-514]()

### AlphaZeroEvaluator

`AlphaZeroEvaluator` handles evaluation for AlphaZero, typically involving self-play or play against bots in board games. [lzero/worker/alphazero_evaluator.py:15-18]().

**Key Implementation Details:**

| Attribute/Method | Type/Signature | Description |
|------------------|----------------|-------------|
| `_max_eval_reward` | `float` | Best observed mean episode reward [lzero/worker/alphazero_evaluator.py:126]() |
| `eval(...)` | `→ Tuple[bool, dict]` | Runs evaluation and handles checkpoint saving [lzero/worker/alphazero_evaluator.py:167]() |

Sources: [lzero/worker/alphazero_evaluator.py:15-77](), [lzero/worker/alphazero_evaluator.py:167-284]()

## Data Collection Flow

The following diagram shows the detailed data collection process with code-level method calls:

```mermaid
sequenceDiagram
    participant Env as BaseEnvManager
    participant Col as MuZeroCollector
    participant Pol as Policy
    participant GS as GameSegment
    participant Pool as game_segment_pool
    
    Col->>Env: _env.ready_obs
    Env-->>Col: init_obs (dict)
    Col->>GS: GameSegment.__init__()
    
    loop Until collected_episode >= n_episode
        Col->>GS: game_segments[env_id].get_obs()
        GS-->>Col: stack_obs
        Col->>Col: prepare_observation(stack_obs)
        Col->>Pol: _policy.forward(stack_obs, ...)
        
        Pol-->>Col: policy_output{action, ...}
        Col->>Env: _env.step(actions)
        Env-->>Col: timesteps{obs, reward, done, info}
        
        Col->>GS: game_segments[env_id].store_search_stats(...)
        Col->>GS: game_segments[env_id].append(...)
        
        alt game_segments[env_id].is_full()
            Col->>Col: pad_and_save_last_trajectory(...)
            Col->>Col: _compute_priorities(...)
            Col->>Pool: game_segment_pool.append(...)
            Col->>GS: GameSegment.__init__() (new)
        end
    end
```

**Diagram 3: MuZeroCollector Data Flow with Method Calls**

Sources: [lzero/worker/muzero_collector.py:317-784](), [lzero/mcts/buffer/game_segment.py]()

## Worker Integration in Training Pipeline

Workers integrate into LightZero's training pipeline through entrypoint functions like `train_muzero`.

```mermaid
flowchart TD
    subgraph "Training Loop (train_muzero)"
        init["Initialize:<br/>MuZeroCollector<br/>MuZeroEvaluator<br/>GameBuffer"]
        
        collect["MuZeroCollector.collect()<br/>(n_episode)"]
        
        store["Push GameSegments<br/>to GameBuffer"]
        
        sample["GameBuffer.sample()<br/>(batch)"]
        
        update["Policy._forward_learn(batch)"]
        
        eval_check["Evaluator.should_eval(train_iter)?"]
        
        eval_run["MuZeroEvaluator.eval()"]
        
        save["save_ckpt_fn('ckpt_best.pth.tar')"]
    end
    
    init --> collect
    collect --> store
    store --> sample
    sample --> update
    update --> eval_check
    
    eval_check -->|Yes| eval_run
    eval_check -->|No| collect
    
    eval_run --> save
    save --> collect
```

**Diagram 4: Worker Integration in Training Pipeline**

Sources: [lzero/worker/muzero_collector.py:317-784](), [lzero/worker/muzero_evaluator.py:193-514]()

## Summary

Workers in LightZero bridge the gap between environments and policies:
- **Collectors** (`MuZeroCollector`, `AlphaZeroCollector`) handle the generation of training data through interaction.
- **Evaluators** (`MuZeroEvaluator`, `AlphaZeroEvaluator`) provide performance assessment and manage the saving of the best-performing models.

Sources: [lzero/worker/muzero_collector.py:21-33](), [lzero/worker/alphazero_collector.py:14-23](), [lzero/worker/muzero_evaluator.py:22-30](), [lzero/worker/alphazero_evaluator.py:15-23]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [assets/paper_notes/AlphaZero.pdf](assets/paper_notes/AlphaZero.pdf)
- [assets/paper_notes/EfficientZero.pdf](assets/paper_notes/EfficientZero.pdf)
- [assets/paper_notes/MuZero.pdf](assets/paper_notes/MuZero.pdf)
- [assets/paper_notes/SampledMuZero.pdf](assets/paper_notes/SampledMuZero.pdf)
- [assets/paper_notes/StochasticMuZero.pdf](assets/paper_notes/StochasticMuZero.pdf)
- [lzero/config/meta.py](lzero/config/meta.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



This page provides an overview of the MCTS+RL (Monte Carlo Tree Search + Reinforcement Learning) algorithm family implemented in LightZero. It describes the evolutionary relationships between algorithms, their key innovations, and implementation architecture.

For detailed information about specific algorithms, see:
- [AlphaZero and Variants](#3.1) — Document AlphaZero, Sampled AlphaZero, and Gumbel AlphaZero algorithms, their use cases, and implementation details
- [MuZero and Variants](#3.2) — Document MuZero base algorithm, Sampled MuZero, and Gumbel MuZero, explaining learned dynamics models and variants
- [EfficientZero and Sampled Variants](#3.3) — Document EfficientZero and Sampled EfficientZero, covering value prefix, LSTM states, self-supervised learning, and continuous action handling
- [UniZero and ReZero](#3.4) — Document UniZero's transformer-based world model, KV caching mechanism, and ReZero extensions for memory and planning
- [Stochastic MuZero](#3.5) — Document Stochastic MuZero for stochastic environments, covering afterstates, chance nodes, and chance encoders
- [Multitask and Advanced Extensions](#3.6) — Document multitask MuZero/UniZero policies, the RND reward model for exploration, and the MuZero RNN full-observation variant

## Algorithm Family Overview

LightZero implements eight major MCTS+RL algorithms and their variants, spanning from perfect-information games (AlphaZero) to learned dynamics models (MuZero family) to unified world models (UniZero). Each algorithm is implemented as a policy class that inherits from a common base and integrates with the three-tier architecture (Model, Policy, MCTS).

The algorithms are organized in the policy registry under the following keys:
- `alphazero` - [lzero/policy/alphazero.py]()
- `muzero` - [lzero/policy/muzero.py]()
- `efficientzero` - [lzero/policy/efficientzero.py]()
- `sampled_efficientzero` - [lzero/policy/sampled_efficientzero.py]()
- `sampled_muzero` - [lzero/policy/sampled_muzero.py]()
- `gumbel_muzero` - [lzero/policy/gumbel_muzero.py]()
- `stochastic_muzero` - [lzero/policy/stochastic_muzero.py]()
- `unizero` - [lzero/policy/unizero.py]()

**Sources:** [README.md:124-131](), [README.md:135-147](), [CHANGELOG.md:41-42]()

## Algorithm Evolutionary Tree

The following diagram illustrates the evolutionary relationships and key innovations introduced by each algorithm variant:

MCTS RL Evolution Overview
```mermaid
graph TB
    MCTS["Core MCTS Principles<br/>UCB, Selection, Expansion, Backprop"]
    
    subgraph Perfect_Info["Perfect Information Branch"]
        AlphaGo["AlphaGo/AlphaZero<br/>2016-2017"]
        AZ["AlphaZeroPolicy<br/>lzero/policy/alphazero.py"]
        SAZ["Sampled AlphaZero<br/>Large action spaces"]
        GAZ["Gumbel AlphaZero<br/>Sequential halving"]
    end
    
    subgraph MuZero_Branch["MuZero Family - Learned Dynamics"]
        MZ["MuZeroPolicy<br/>lzero/policy/muzero.py<br/>+ Learned model"]
        SMZ["Sampled MuZero<br/>+ Continuous actions"]
        GMZ["GumbelMuZeroPolicy<br/>lzero/policy/gumbel_muzero.py<br/>+ Improved exploration"]
        StochMZ["StochasticMuZeroPolicy<br/>lzero/policy/stochastic_muzero.py<br/>+ Chance nodes"]
    end
    
    subgraph EZ_Branch["EfficientZero Branch - Sample Efficiency"]
        EZ["EfficientZeroPolicy<br/>lzero/policy/efficientzero.py<br/>+ SSL + Reanalysis + LSTM"]
        SEZ["SampledEfficientZeroPolicy<br/>lzero/policy/sampled_efficientzero.py<br/>+ Continuous SSL"]
    end
    
    subgraph UniZero_Branch["UniZero Branch - Unified World Model"]
        UZ["UniZeroPolicy<br/>lzero/policy/unizero.py<br/>+ Transformer + KV cache"]
        SUZ["Sampled UniZero<br/>+ Continuous actions"]
        RZ["ReZero<br/>+ Memory + Planning"]
    end
    
    MCTS --> AlphaGo
    AlphaGo --> AZ
    AZ --> SAZ
    AZ --> GAZ
    
    AZ -->|"Add learned dynamics"| MZ
    MZ --> SMZ
    MZ --> GMZ
    MZ --> StochMZ
    
    MZ -->|"Add SSL + reanalyze"| EZ
    EZ --> SEZ
    
    MZ -->|"Add transformer"| UZ
    UZ --> SUZ
    UZ --> RZ
```

**Sources:** [README.md:48-54](), [README.md:135-147](), [CHANGELOG.md:41-42](), [CHANGELOG.md:86-88]()

## Key Innovations by Algorithm

| Algorithm | Key Innovation | Primary Use Case | Policy Class |
|-----------|---------------|------------------|--------------|
| **AlphaZero** | Self-play + MCTS for perfect information | Board games (Go, Chess) | `AlphaZeroPolicy` |
| **MuZero** | Learned dynamics model (representation, dynamics, prediction) | General discrete action spaces | `MuZeroPolicy` |
| **EfficientZero** | SSL + reanalysis + LSTM hidden states | Sample-efficient Atari learning | `EfficientZeroPolicy` |
| **Sampled EfficientZero** | Action sampling for large/continuous spaces | Continuous control (MuJoCo, DMC) | `SampledEfficientZeroPolicy` |
| **Sampled MuZero** | Action sampling for dynamics models | Continuous control baseline | `SampledMuZeroPolicy` |
| **Gumbel MuZero** | Gumbel-based selection + sequential halving | Improved exploration efficiency | `GumbelMuZeroPolicy` |
| **Stochastic MuZero** | Chance nodes + afterstates for stochasticity | Stochastic games (2048) | `StochasticMuZeroPolicy` |
| **UniZero** | Transformer-based world model + KV caching | Long-horizon + text-based tasks | `UniZeroPolicy` |
| **ReZero** | Extended planning + memory mechanisms | Complex planning tasks | `ReZeroPolicy` |

**Sources:** [README.md:124-131](), [CHANGELOG.md:41-42](), [CHANGELOG.md:119-120]()

## Algorithm-Environment Support Matrix

LightZero supports a wide variety of environments, from simple board games to complex continuous control and text-based adventures.

| Environment | AlphaZero | MuZero | Sampled MuZero | EfficientZero | Gumbel MuZero | Stochastic MuZero | UniZero | ReZero |
|-------------|-----------|--------|----------------|---------------|---------------|-------------------|---------|--------|
| TicTacToe | ✔ | ✔ | 🔒 | 🔒 | ✔ | 🔒 | ✔ | 🔒 |
| Gomoku | ✔ | ✔ | 🔒 | 🔒 | ✔ | 🔒 | ✔ | ✔ |
| Connect4 | ✔ | ✔ | 🔒 | 🔒 | 🔒 | 🔒 | ✔ | ✔ |
| 2048 | --- | ✔ | 🔒 | 🔒 | 🔒 | ✔ | ✔ | 🔒 |
| CartPole | --- | ✔ | 🔒 | ✔ | ✔ | ✔ | ✔ | ✔ |
| Atari | --- | ✔ | 🔒 | ✔ | ✔ | ✔ | ✔ | ✔ |
| MuJoCo | --- | ✔ | 🔒 | ✔ | 🔒 | 🔒 | 🔒 | 🔒 |
| DMC | --- | --- | ✔ | --- | 🔒 | 🔒 | 🔒 | 🔒 |
| Jericho | --- | 🔒 | 🔒 | 🔒 | 🔒 | 🔒 | ✔ | 🔒 |

Legend: ✔ = Implemented, 🔒 = Work in progress / Supported in variants, --- = Not applicable

**Sources:** [README.md:135-178](), [CHANGELOG.md:3-5]()

## Implementation Architecture

The following diagram shows how algorithm policy classes integrate with the core LightZero architecture and their specific buffer/MCTS dependencies:

Policy and Code Entity Mapping
```mermaid
graph TB
    subgraph Policy_Registry["POLICY_REGISTRY"]
        AlphaZeroReg["'alphazero'"]
        MuZeroReg["'muzero'"]
        EfficientZeroReg["'efficientzero'"]
        SampledEZReg["'sampled_efficientzero'"]
        GumbelMZReg["'gumbel_muzero'"]
        StochMZReg["'stochastic_muzero'"]
        UniZeroReg["'unizero'"]
    end
    
    subgraph Policy_Classes["Policy Implementations"]
        AZP["AlphaZeroPolicy"]
        MZP["MuZeroPolicy"]
        EZP["EfficientZeroPolicy"]
        SEZP["SampledEfficientZeroPolicy"]
        GMZP["GumbelMuZeroPolicy"]
        StochMZP["StochasticMuZeroPolicy"]
        UZP["UniZeroPolicy"]
    end
    
    subgraph MCTS_Implementation["MCTS Core"]
        PTree["ptree (Python)"]
        CTree["ctree (C++)"]
    end
    
    subgraph GameBuffers["GameBuffer Variants"]
        MZBuf["MuZeroGameBuffer"]
        EZBuf["EfficientZeroGameBuffer"]
        SEZBuf["SampledEfficientZeroGameBuffer"]
    end
    
    AlphaZeroReg --> AZP
    MuZeroReg --> MZP
    EfficientZeroReg --> EZP
    SampledEZReg --> SEZP
    GumbelMZReg --> GMZP
    StochMZReg --> StochMZP
    UniZeroReg --> UZP
    
    AZP --> PTree
    AZP --> CTree
    MZP --> PTree
    MZP --> CTree
    
    MZP -.-> MZBuf
    EZP -.-> EZBuf
    SEZP -.-> SEZBuf
```

**Sources:** [README.zh.md:110-120](), [README.zh.md:123-131](), [CHANGELOG.md:8-10]()

## Algorithm Categories

### Perfect Information Algorithms
**AlphaZero** and its variants (Sampled, Gumbel) operate on environments where the full state is observable. These use the environment's rules directly for MCTS simulations rather than a learned dynamics model.
- **Primary Policy**: `AlphaZeroPolicy` [lzero/policy/alphazero.py]()
- **Use Cases**: Chess, Go, Gomoku.

### Learned Dynamics Algorithms
**MuZero** and its descendants learn a "World Model" consisting of representation, dynamics, and prediction networks. This allows planning in environments where rules are unknown or too complex to simulate directly.
- **Primary Policy**: `MuZeroPolicy` [lzero/policy/muzero.py]()
- **Variants**: `StochasticMuZeroPolicy` [lzero/policy/stochastic_muzero.py]() for environments like 2048 with random transitions.

### Sample-Efficient Algorithms
**EfficientZero** optimizes MuZero for low-data regimes (e.g., Atari 100k) by introducing self-supervised consistency losses and temporal modeling.
- **Primary Policy**: `EfficientZeroPolicy` [lzero/policy/efficientzero.py]()
- **Key Mechanism**: Reanalysis, where historical data is re-processed with the latest model to provide better targets.

### Unified World Model Algorithms
**UniZero** and **ReZero** utilize transformer architectures to model environment dynamics. This approach is highly effective for multi-task learning and long-horizon planning.
- **Primary Policy**: `UniZeroPolicy` [lzero/policy/unizero.py]()
- **Innovation**: KV caching for fast autoregressive planning and RoPE (Rotary Positional Embeddings) for temporal indexing [CHANGELOG.md:10]().

## Training Entry Points

LightZero provides standardized entry points for training these algorithms.

Training Pipeline and Entrypoints
```mermaid
graph LR
    Config["Config (YAML/Dict)"] --> Entry["train_muzero() / train_alphazero()"]
    Entry --> Policy["Policy Instance"]
    Entry --> Collector["MuZeroCollector"]
    Entry --> Learner["BaseLearner"]
    
    Collector --> Buffer["GameBuffer"]
    Buffer --> Learner
    Learner --> Policy
```

**Sources:** [README.md:105-107](), [CHANGELOG.md:17](), [CHANGELOG.md:124]()

---

# Page: AlphaZero and Variants

# AlphaZero and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/entry/train_alphazero.py](lzero/entry/train_alphazero.py)
- [lzero/entry/train_muzero_with_gym_env.py](lzero/entry/train_muzero_with_gym_env.py)
- [lzero/entry/train_muzero_with_reward_model.py](lzero/entry/train_muzero_with_reward_model.py)
- [lzero/mcts/ctree/ctree_alphazero/make.sh](lzero/mcts/ctree/ctree_alphazero/make.sh)
- [lzero/mcts/ctree/ctree_alphazero/mcts_alphazero.cpp](lzero/mcts/ctree/ctree_alphazero/mcts_alphazero.cpp)
- [lzero/mcts/ctree/ctree_alphazero/node_alphazero.cpp](lzero/mcts/ctree/ctree_alphazero/node_alphazero.cpp)
- [lzero/mcts/ctree/ctree_alphazero/node_alphazero.h](lzero/mcts/ctree/ctree_alphazero/node_alphazero.h)
- [lzero/mcts/ctree/ctree_alphazero/test/eval_alphazero_ctree.py](lzero/mcts/ctree/ctree_alphazero/test/eval_alphazero_ctree.py)
- [lzero/mcts/ctree/ctree_alphazero/test/eval_alphazero_ctree_zh.py](lzero/mcts/ctree/ctree_alphazero/test/eval_alphazero_ctree_zh.py)
- [lzero/mcts/ctree/ctree_gumbel_alphazero/CMakeLists.txt](lzero/mcts/ctree/ctree_gumbel_alphazero/CMakeLists.txt)
- [lzero/mcts/ctree/ctree_gumbel_alphazero/make.sh](lzero/mcts/ctree/ctree_gumbel_alphazero/make.sh)
- [lzero/mcts/ctree/ctree_gumbel_alphazero/mcts_gumbel_alphazero.cpp](lzero/mcts/ctree/ctree_gumbel_alphazero/mcts_gumbel_alphazero.cpp)
- [lzero/mcts/ctree/ctree_gumbel_alphazero/node_gumbel_alphazero.h](lzero/mcts/ctree/ctree_gumbel_alphazero/node_gumbel_alphazero.h)
- [lzero/mcts/ctree/ctree_gumbel_alphazero/test/eval_mcts_gumbel_alphazero.py](lzero/mcts/ctree/ctree_gumbel_alphazero/test/eval_mcts_gumbel_alphazero.py)
- [lzero/mcts/ctree/ctree_gumbel_alphazero/test/eval_node_gumbel_alphazero.py](lzero/mcts/ctree/ctree_gumbel_alphazero/test/eval_node_gumbel_alphazero.py)
- [lzero/mcts/ptree/ptree_az.py](lzero/mcts/ptree/ptree_az.py)
- [lzero/policy/alphazero.py](lzero/policy/alphazero.py)
- [lzero/policy/gumbel_alphazero.py](lzero/policy/gumbel_alphazero.py)
- [lzero/policy/sampled_alphazero.py](lzero/policy/sampled_alphazero.py)
- [zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py](zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py)
- [zoo/board_games/gomoku/config/gomoku_alphazero_sp_mode_config.py](zoo/board_games/gomoku/config/gomoku_alphazero_sp_mode_config.py)
- [zoo/board_games/gomoku/config/gomoku_gumbel_alphazero_bot_mode_config.py](zoo/board_games/gomoku/config/gomoku_gumbel_alphazero_bot_mode_config.py)
- [zoo/board_games/tictactoe/config/tictactoe_alphazero_bot_mode_config.py](zoo/board_games/tictactoe/config/tictactoe_alphazero_bot_mode_config.py)
- [zoo/board_games/tictactoe/config/tictactoe_alphazero_sp_mode_config.py](zoo/board_games/tictactoe/config/tictactoe_alphazero_sp_mode_config.py)

</details>



## Purpose and Scope

This document provides a technical overview of the AlphaZero algorithm family in the LightZero framework, including:
- **AlphaZero**: The base algorithm for perfect information games.
- **Sampled AlphaZero**: A variant designed for large or continuous action spaces using action sampling.
- **Gumbel AlphaZero**: A variant with improved exploration through Gumbel-based action selection and sequential halving.

For model-based algorithms like MuZero, see [MuZero and Variants](3.2), and for sample-efficient variants like EfficientZero, see [EfficientZero and Sampled Variants](3.3).

## Introduction to AlphaZero Family

AlphaZero is a general-purpose reinforcement learning algorithm that combines Monte Carlo Tree Search (MCTS) with deep neural networks. Unlike previous approaches that relied on human knowledge, AlphaZero learns through self-play, using only the game rules as input.

LightZero implements three variants of AlphaZero, each addressing different challenges:

| Variant | Key Innovation | Primary Use Case | Policy Class |
|---------|---------------|------------------|--------------|
| AlphaZero | Self-play + MCTS | Perfect information board games | `AlphaZeroPolicy` |
| Sampled AlphaZero | Action sampling | Large/continuous action spaces | `SampledAlphaZeroPolicy` |
| Gumbel AlphaZero | Gumbel-based selection | Improved exploration efficiency | `GumbelAlphaZeroPolicy` |

Sources: [lzero/policy/alphazero.py:18-23](), [lzero/policy/sampled_alphazero.py:19-24](), [lzero/policy/gumbel_alphazero.py:19-24]()

## Architecture Overview

### AlphaZero Family in LightZero Framework

The following diagram maps the logical components of the AlphaZero variants to their corresponding code entities.

Diagram: AlphaZero Variant Architecture Mapping

```mermaid
graph TB
    subgraph "AlphaZero_Base"
        AP["AlphaZeroPolicy<br/>(lzero/policy/alphazero.py)"]
        AM["AlphaZeroModel<br/>(lzero/model/alphazero_model.py)"]
        MCTS_std["Standard MCTS<br/>(lzero/mcts/ctree/ctree_alphazero)"]
    end

    subgraph "Sampled_AlphaZero"
        SAP["SampledAlphaZeroPolicy<br/>(lzero/policy/sampled_alphazero.py)"]
        SAM["AlphaZeroModel"]
        MCTS_sample["Sampled MCTS<br/>(lzero/mcts/ptree/ptree_az_sampled.py)"]
    end

    subgraph "Gumbel_AlphaZero"
        GAP["GumbelAlphaZeroPolicy<br/>(lzero/policy/gumbel_alphazero.py)"]
        GAM["AlphaZeroModel"]
        MCTS_gumbel["Gumbel MCTS<br/>(lzero/mcts/ctree/ctree_gumbel_alphazero)"]
    end

    AP --> AM
    AP --> MCTS_std
    SAP --> SAM
    SAP --> MCTS_sample
    GAP --> GAM
    GAP --> MCTS_gumbel
    
    subgraph "Worker_Layer"
        AZC["AlphaZeroCollector<br/>(lzero/worker/alphazero_collector.py)"]
        AZE["AlphaZeroEvaluator<br/>(lzero/worker/alphazero_evaluator.py)"]
    end
    
    AZC --> AP
    AZE --> AP
```

All three AlphaZero variants share the same neural network architecture but differ in their MCTS implementation and training targets.

Sources: [lzero/policy/alphazero.py:18-106](), [lzero/policy/sampled_alphazero.py:19-117](), [lzero/policy/gumbel_alphazero.py:19-125](), [lzero/entry/train_alphazero.py:77-91]()

### Data Flow Comparison

The following diagram illustrates how different variants process action selection and compute training targets.

Diagram: Data Flow in AlphaZero Variants

```mermaid
flowchart TB
    subgraph "Common_Flow"
        GS["Game State"]
        Rep["representation_network"]
        Pred["prediction_network"]
        PL["Policy Logits"]
        V["Value"]
    end

    subgraph "AlphaZero_Logic"
        MCTS_std["MCTS::_ucb_score<br/>(mcts_alphazero.cpp)"]
        Action_std["All Legal Actions"]
    end

    subgraph "Sampled_AlphaZero_Logic"
        Sample["Sample K Actions<br/>(num_of_sampled_actions)"]
        MCTS_sample["MCTS on Sampled Subset"]
    end

    subgraph "Gumbel_AlphaZero_Logic"
        Gumbel["Add Gumbel Noise<br/>(gumbel_scale)"]
        MCTS_gumbel["Sequential Halving<br/>(max_num_considered_actions)"]
    end

    GS --> Rep
    Rep --> Pred
    Pred --> PL
    Pred --> V
    
    PL --> MCTS_std
    PL --> Sample
    PL --> Gumbel
    
    MCTS_std --> Action_std
    Sample --> MCTS_sample
    Gumbel --> MCTS_gumbel
```

Sources: [lzero/policy/alphazero.py:156-212](), [lzero/policy/sampled_alphazero.py:169-240](), [lzero/policy/gumbel_alphazero.py:178-240](), [lzero/mcts/ctree/ctree_alphazero/mcts_alphazero.cpp:72-81]()

## Core Components

### AlphaZeroPolicy

The `AlphaZeroPolicy` class implements the standard AlphaZero pipeline. It handles the interface between the training loop and the search tree.

| Method | File:Line | Description |
|--------|-----------|-------------|
| `_init_learn` | [lzero/policy/alphazero.py:118]() | Initializes optimizers (SGD/Adam/AdamW) and LR schedulers. |
| `_forward_learn` | [lzero/policy/alphazero.py:156]() | Computes cross-entropy policy loss and MSE value loss. |
| `_forward_collect` | [lzero/policy/alphazero.py:239]() | Orchestrates MCTS simulations during self-play data collection. |
| `_policy_value_fn` | [lzero/policy/alphazero.py:393]() | The bridge function providing model predictions to MCTS. |

Sources: [lzero/policy/alphazero.py:118-403]()

### MCTS Implementations (ctree vs ptree)

LightZero provides both Python (`ptree`) and C++ (`ctree`) implementations for performance optimization.

- **C++ MCTS (`ctree_alphazero`)**: Uses `Node` objects defined in C++ to minimize overhead during simulations.
- **Selection**: Uses the PUCT formula with `pb_c_base` and `pb_c_init` constants [lzero/mcts/ctree/ctree_alphazero/mcts_alphazero.cpp:72-81]().
- **Backpropagation**: Supports `self_play_mode` (negating values) and `play_with_bot_mode` [lzero/mcts/ctree/ctree_alphazero/node_alphazero.h:35-60]().

Sources: [lzero/mcts/ctree/ctree_alphazero/mcts_alphazero.cpp:33-81](), [lzero/mcts/ptree/ptree_az.py:24-154]()

## Sampled AlphaZero Details

### Motivation and Design

Sampled AlphaZero addresses the challenge of large action spaces where evaluating all actions is computationally prohibitive.

**Key Innovation**: Instead of evaluating the entire action space, it samples `num_of_sampled_actions` from the policy distribution and performs search only on that subset.

- **Policy Loss**: Can be configured as `cross_entropy` or `KL` [lzero/policy/sampled_alphazero.py:34]().
- **Target Calculation**: The target is calculated over the sampled actions, and probabilities are normalized if `normalize_prob_of_sampled_actions` is True [lzero/policy/sampled_alphazero.py:33]().

Sources: [lzero/policy/sampled_alphazero.py:26-117](), [lzero/policy/sampled_alphazero.py:242-308]()

## Gumbel AlphaZero Details

### Motivation and Design

Gumbel AlphaZero improves exploration by using the Gumbel-Top-k trick and sequential halving.

- **Sequential Halving**: It starts with a set of `max_num_considered_actions` and progressively narrows them down [lzero/policy/gumbel_alphazero.py:119]().
- **Training Target**: Unlike standard AlphaZero which uses visit counts, Gumbel AlphaZero uses an `improved_probs` target calculated from the search [lzero/policy/gumbel_alphazero.py:228-232]().
- **Loss Function**: Uses `KLDivLoss` to match the predicted policy with the improved search policy [lzero/policy/gumbel_alphazero.py:14]().

Sources: [lzero/policy/gumbel_alphazero.py:89-125](), [lzero/policy/gumbel_alphazero.py:272-314]()

## Training Process

The training entry point is `train_alphazero`. It initializes the environment, policy, and workers.

1. **Collection**: `AlphaZeroCollector` uses `visit_count_temperature` to control exploration during self-play [lzero/entry/train_alphazero.py:104-109]().
2. **Buffer**: Data is stored in a replay buffer. The `update_per_collect` parameter determines the training intensity [lzero/entry/train_alphazero.py:124-127]().
3. **Learning**: The learner samples mini-batches and performs gradient descent [lzero/entry/train_alphazero.py:131-141]().

Sources: [lzero/entry/train_alphazero.py:17-148]()

## Configuration Example

A typical configuration for a board game (e.g., Gomoku) involves setting the board size and MCTS simulation count.

```python
gomoku_alphazero_config = dict(
    policy=dict(
        model=dict(
            observation_shape=(3, board_size, board_size),
            num_res_blocks=1,
            num_channels=32,
        ),
        mcts=dict(num_simulations=50),
        batch_size=256,
        learning_rate=0.003,
    ),
)
```

Sources: [zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py:53-74](), [zoo/board_games/tictactoe/config/tictactoe_alphazero_bot_mode_config.py:49-73]()

---

# Page: MuZero and Variants

# MuZero and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/entry/__init__.py](lzero/entry/__init__.py)
- [lzero/entry/train_muzero.py](lzero/entry/train_muzero.py)
- [lzero/mcts/buffer/game_buffer_sampled_unizero.py](lzero/mcts/buffer/game_buffer_sampled_unizero.py)
- [lzero/mcts/tests/eval_tree_speed.py](lzero/mcts/tests/eval_tree_speed.py)
- [lzero/mcts/tests/test_mcts_ctree.py](lzero/mcts/tests/test_mcts_ctree.py)
- [lzero/mcts/tests/test_mcts_ptree.py](lzero/mcts/tests/test_mcts_ptree.py)
- [lzero/model/alphazero_model.py](lzero/model/alphazero_model.py)
- [lzero/model/efficientzero_model.py](lzero/model/efficientzero_model.py)
- [lzero/model/efficientzero_model_mlp.py](lzero/model/efficientzero_model_mlp.py)
- [lzero/model/muzero_model.py](lzero/model/muzero_model.py)
- [lzero/model/muzero_model_mlp.py](lzero/model/muzero_model_mlp.py)
- [lzero/model/sampled_efficientzero_model.py](lzero/model/sampled_efficientzero_model.py)
- [lzero/model/sampled_efficientzero_model_mlp.py](lzero/model/sampled_efficientzero_model_mlp.py)
- [lzero/model/sampled_muzero_model_mlp.py](lzero/model/sampled_muzero_model_mlp.py)
- [lzero/model/stochastic_muzero_model.py](lzero/model/stochastic_muzero_model.py)
- [lzero/policy/efficientzero.py](lzero/policy/efficientzero.py)
- [lzero/policy/gumbel_muzero.py](lzero/policy/gumbel_muzero.py)
- [lzero/policy/muzero.py](lzero/policy/muzero.py)
- [lzero/policy/muzero_multitask.py](lzero/policy/muzero_multitask.py)
- [lzero/policy/sampled_efficientzero.py](lzero/policy/sampled_efficientzero.py)
- [lzero/policy/sampled_muzero.py](lzero/policy/sampled_muzero.py)
- [lzero/policy/sampled_unizero_multitask.py](lzero/policy/sampled_unizero_multitask.py)
- [lzero/policy/stochastic_muzero.py](lzero/policy/stochastic_muzero.py)
- [lzero/policy/unizero_multitask.py](lzero/policy/unizero_multitask.py)
- [lzero/policy/utils.py](lzero/policy/utils.py)
- [zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py](zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py)

</details>



## Purpose and Scope

This page documents the MuZero algorithm family in LightZero, focusing on the base MuZero algorithm and two important variants: Sampled MuZero and Gumbel MuZero. MuZero is a model-based reinforcement learning algorithm that combines Monte Carlo Tree Search (MCTS) with learned dynamics models, enabling planning without an explicit environment model.

**Key variants covered:**
- **MuZero**: Base algorithm with learned dynamics for discrete action spaces [lzero/policy/muzero.py:24-34]().
- **Sampled MuZero**: Extension to continuous and large discrete action spaces via action sampling [lzero/policy/sampled_muzero.py:11-20]().
- **Gumbel MuZero**: Improved exploration and policy updates using Gumbel-based action selection [lzero/policy/gumbel_muzero.py:22-27]().

For algorithms that add sample efficiency improvements (EfficientZero, Sampled EfficientZero), see page 3.3. For perfect-information board games (AlphaZero), see page 3.1. For stochastic environments (Stochastic MuZero), see page 3.5. For transformer-based world models (UniZero), see page 3.4.

## Algorithm Overview

MuZero combines model-based planning with reinforcement learning by learning three key functions:
- A representation function that encodes observations into latent states.
- A dynamics function that predicts the next latent state and reward given the current state and action.
- A prediction function that outputs a policy and value from a latent state.

Title: MuZero Algorithm Flow
```mermaid
flowchart LR
    subgraph "MuZero Algorithm Flow"
        A["Observation"] --> B["Representation Network"]
        B --> C["Latent State"]
        C --> D["Prediction Network"]
        D --> E["Policy & Value"]
        
        C --> F["Dynamics Network"]
        G["Action"] --> F
        F --> H["Next Latent State & Reward"]
        H --> D2["Prediction Network"]
        D2 --> I["Policy & Value (t+1)"]
        
        H --> F2["Dynamics Network"]
        J["Action (t+1)"] --> F2
        F2 --> K["Next Latent State & Reward (t+2)"]
        K --> L["..."]
    end
```

Sources: [lzero/policy/muzero.py:24-34](), [lzero/model/muzero_model.py:19-51]().

## Implementation Architecture

MuZero in LightZero is implemented through the `MuZeroPolicy` class, which integrates with model components and the MCTS search algorithm.

Title: MuZero Policy Class Diagram
```mermaid
classDiagram
    class MuZeroPolicy {
        +model: MuZeroModel
        +mcts: MCTSCtree/MCTSPtree
        +config: dict
        +initial_inference()
        +recurrent_inference()
        +_forward_learn()
        +_forward_collect()
        +_forward_evaluate()
    }
    
    class MuZeroModel {
        +representation_network: RepresentationNetwork
        +dynamics_network: DynamicsNetwork
        +prediction_network: PredictionNetwork
        +initial_inference()
        +recurrent_inference()
    }
    
    class MCTS {
        +search()
        +get_action_distribution()
    }
    
    class MuZeroGameBuffer {
        +sample()
        +_compute_target_reward_value()
        +_compute_target_policy_reanalyzed()
    }
    
    MuZeroPolicy --> MuZeroModel: uses
    MuZeroPolicy --> MCTS: uses for planning
    MuZeroPolicy --> MuZeroGameBuffer: stores experiences
```

Sources: [lzero/policy/muzero.py:24-237](), [lzero/entry/train_muzero.py:53-54](), [lzero/entry/train_muzero.py:107-127]().

## Model Architecture

The MuZero model architecture consists of three key neural network components:

Title: MuZero Neural Network Architecture
```mermaid
flowchart TD
    subgraph "MuZero Neural Network Architecture"
        subgraph "Representation Network"
            obs["Observation"] --> conv["RepresentationNetwork (Conv/MLP)"]
            conv --> latent["Latent State"]
        end
        
        subgraph "Dynamics Network"
            ls1["Latent State"] --> |"Concat with Action"| dyn_core["DynamicsNetwork (ResBlocks/MLP)"]
            action["Action"] --> |"Encoding"| dyn_core
            dyn_core --> next_latent["Next Latent State"]
            dyn_core --> reward_head["Reward Head"]
            reward_head --> reward["Reward"]
        end
        
        subgraph "Prediction Network"
            ls2["Latent State"] --> pred_core["PredictionNetwork (ResBlocks/MLP)"]
            pred_core --> value_head["Value Head"]
            pred_core --> policy_head["Policy Head"]
            value_head --> value["Value"]
            policy_head --> policy["Policy Logits"]
        end
    end
```

The model supports both CNN-based architectures for visual inputs (`MuZeroModel`) [lzero/model/muzero_model.py:19-242]() and MLP-based architectures for vector observations (`MuZeroModelMLP`) [lzero/model/muzero_model_mlp.py:12-146]().

Sources: [lzero/model/muzero_model.py:53-89](), [lzero/model/muzero_model_mlp.py:41-69]().

## Key Components

### MuZeroPolicy Class

The `MuZeroPolicy` class in `lzero/policy/muzero.py` serves as the core implementation. It handles the interaction between the neural network model and the MCTS planning process.

Title: MuZeroPolicy Method Execution
```mermaid
flowchart TD
    subgraph "MuZeroPolicy Key Methods"
        init["__init__() - Initialize policy"]
        init_learn["_init_learn() - Initialize learning components"]
        init_collect["_init_collect() - Initialize collection components"]
        forward_learn["_forward_learn() - Training process"]
        forward_collect["_forward_collect() - Experience collection"]
        forward_eval["_forward_evaluate() - Policy evaluation"]
    end
    
    init --> init_learn
    init --> init_collect
    init_learn --> forward_learn
    init_collect --> forward_collect
    init_collect --> forward_eval
```

Key behaviors:
- `_forward_learn()`: Processes batches and computes `value_loss`, `reward_loss`, and `policy_loss` [lzero/policy/muzero.py:449-458]().
- `_forward_collect()`: Executes `MCTSCtree` or `MCTSPtree` to select actions during data gathering [lzero/policy/muzero.py:674-752]().

Sources: [lzero/policy/muzero.py:24-237](), [lzero/policy/muzero.py:260-672]().

## Training Process

### Learning Workflow

MuZero training involves unrolling the dynamics model over `num_unroll_steps` [lzero/policy/muzero.py:165-166]().

Title: MuZero Training Loop
```mermaid
flowchart TD
    subgraph "MuZero Training Process"
        sample["Sample batch from GameBuffer"]
        initial["Initial inference (Representation)"]
        compute1["Compute root policy/value losses"]
        unroll["Unroll dynamics for K steps"]
        compute2["Compute reward, value, policy losses for each step"]
        backward["Backward pass (optimizer.step)"]
        update_target["Update target network"]
        
        sample --> initial
        initial --> compute1
        compute1 --> unroll
        unroll --> compute2
        compute2 --> backward
        backward --> update_target
    end
```

Sources: [lzero/policy/muzero.py:360-652]().

### Loss Functions

The total loss is a weighted sum of multiple components:
1. **Value Loss**: Cross-entropy for categorical value distributions [lzero/policy/muzero.py:554-555]().
2. **Policy Loss**: Cross-entropy between MCTS visit counts and model policy [lzero/policy/muzero.py:533-534]().
3. **Reward Loss**: Cross-entropy for categorical reward distributions [lzero/policy/muzero.py:504-505]().

Sources: [lzero/policy/muzero.py:577-583]().

## Sampled MuZero

### Overview

Sampled MuZero extends the base algorithm to handle continuous action spaces by sampling $K$ actions at each MCTS node [lzero/model/sampled_efficientzero_model.py:100]().

Title: Sampled MuZero Action Expansion
```mermaid
flowchart TD
    subgraph "Standard MuZero Node"
        root1["Root Node"]
        a1["Action 1"] 
        a2["Action 2"]
        aN["Action N (Full Space)"]
        root1 --> a1
        root1 --> a2
        root1 --> aN
    end
    
    subgraph "Sampled MuZero Node"
        root2["Root Node"]
        sample["Sample K actions via ReparameterizationHead"]
        s1["Sampled Action 1"]
        s2["Sampled Action 2"]
        sK["Sampled Action K"]
        root2 --> sample
        sample --> s1
        sample --> s2
        sample --> sK
    end
```

Sources: [lzero/policy/sampled_efficientzero.py:25-30](), [lzero/model/sampled_efficientzero_model.py:102-104]().

### Continuous Action Handling

For continuous spaces, the `SampledEfficientZeroModel` uses a `ReparameterizationHead` to output Gaussian parameters ($\mu, \sigma$) [lzero/model/sampled_efficientzero_model.py:102-104](). During search, $K$ actions are sampled to form the available transitions in the MCTS tree.

Sources: [lzero/model/sampled_efficientzero_model.py:16-107](), [lzero/policy/sampled_efficientzero.py:33-73]().

## Gumbel MuZero

### Overview

Gumbel MuZero utilizes Gumbel-based action selection and sequential halving to improve exploration and ensure convergence to the optimal policy [lzero/policy/gumbel_muzero.py:22-27]().

Title: Gumbel MuZero Sequential Halving
```mermaid
flowchart TD
    start["Initial Set: max_num_considered_actions"]
    phase1["Phase 1: Simulate all actions"]
    halve1["Halve: Keep top 50% based on Q + Gumbel"]
    phase2["Phase 2: Simulate remaining actions"]
    halve2["Halve: Keep top 50%"]
    final["Select Action with max Q + Gumbel"]
    
    start --> phase1
    phase1 --> halve1
    halve1 --> phase2
    phase2 --> halve2
    halve2 --> final
```

Sources: [lzero/policy/gumbel_muzero.py:137-138](), [lzero/mcts/tree_search/mcts_ctree.py]().

### Policy Loss: KL Divergence

Unlike standard MuZero which uses visit counts, Gumbel MuZero computes an improved policy $\pi'$ from completed Q-values and uses KL Divergence as the loss [lzero/policy/gumbel_muzero.py:358-361]().

Sources: [lzero/policy/gumbel_muzero.py:275-412]().

## Configuration Summary

The primary configurations for the MuZero family are defined in the `config` dictionary of each policy class.

| Parameter | Policy Class | Description | Default |
| :--- | :--- | :--- | :--- |
| `model_type` | `MuZeroPolicy` | Architecture type ('conv' or 'mlp') | 'conv' [lzero/policy/muzero.py:40]() |
| `num_simulations` | `MuZeroPolicy` | MCTS simulation budget | 50 [lzero/policy/muzero.py:157]() |
| `gumbel_algo` | `GumbelMuZeroPolicy` | Enable Gumbel-based search | True [lzero/policy/gumbel_muzero.py:71]() |
| `sampled_algo` | `SampledEfficientZeroPolicy` | Enable sampled-based search | True [lzero/policy/sampled_efficientzero.py:78]() |
| `num_unroll_steps` | `MuZeroPolicy` | BPTT steps for dynamics model | 5 [lzero/policy/muzero.py:165]() |

Sources: [lzero/policy/muzero.py:37-238](), [lzero/policy/gumbel_muzero.py:30-200](), [lzero/policy/sampled_efficientzero.py:33-219]().

---

# Page: EfficientZero and Sampled Variants

# EfficientZero and Sampled Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/entry/train_muzero.py](lzero/entry/train_muzero.py)
- [lzero/mcts/buffer/game_buffer_muzero.py](lzero/mcts/buffer/game_buffer_muzero.py)
- [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py](lzero/mcts/buffer/game_buffer_sampled_efficientzero.py)
- [lzero/mcts/buffer/game_buffer_unizero.py](lzero/mcts/buffer/game_buffer_unizero.py)
- [lzero/model/alphazero_model.py](lzero/model/alphazero_model.py)
- [lzero/model/efficientzero_model.py](lzero/model/efficientzero_model.py)
- [lzero/model/efficientzero_model_mlp.py](lzero/model/efficientzero_model_mlp.py)
- [lzero/model/muzero_model.py](lzero/model/muzero_model.py)
- [lzero/model/muzero_model_mlp.py](lzero/model/muzero_model_mlp.py)
- [lzero/model/sampled_efficientzero_model.py](lzero/model/sampled_efficientzero_model.py)
- [lzero/model/sampled_efficientzero_model_mlp.py](lzero/model/sampled_efficientzero_model_mlp.py)
- [lzero/model/sampled_muzero_model_mlp.py](lzero/model/sampled_muzero_model_mlp.py)
- [lzero/model/stochastic_muzero_model.py](lzero/model/stochastic_muzero_model.py)
- [lzero/policy/efficientzero.py](lzero/policy/efficientzero.py)
- [lzero/policy/muzero.py](lzero/policy/muzero.py)
- [lzero/policy/sampled_efficientzero.py](lzero/policy/sampled_efficientzero.py)
- [zoo/atari/config/atari_unizero_segment_ddp_config.py](zoo/atari/config/atari_unizero_segment_ddp_config.py)
- [zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py](zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py)
- [zoo/classic_control/cartpole/config/cartpole_unizero_config.py](zoo/classic_control/cartpole/config/cartpole_unizero_config.py)

</details>



This page describes the implementation of EfficientZero and its variants in LightZero, including Sampled EfficientZero. These algorithms extend MuZero with innovations for sample efficiency, continuous action spaces, and improved reward modeling.

## Overview

EfficientZero is a model-based reinforcement learning algorithm that improves MuZero's sample efficiency through three primary mechanisms: **Value Prefix Prediction** using LSTMs, **Self-Supervised Consistency Loss**, and **Off-policy Correction**. Sampled EfficientZero further generalizes this approach to continuous action spaces by sampling actions during the MCTS search process.

```mermaid
flowchart TD
    subgraph "Algorithm Relationships"
        MZ["MuZero"] --> EZ["EfficientZero"]
        EZ --> |"Continuous Actions"| SEZ["Sampled EfficientZero"]
    end

    subgraph "EfficientZero Core Innovations"
        VP["Value Prefix (LSTM)"]
        SSL["Self-Supervised Learning"]
        OPC["Off-policy Correction"]
    end

    EZ -.-> VP
    EZ -.-> SSL
    EZ -.-> OPC
```

Sources:
- [lzero/policy/efficientzero.py:25-28]()
- [lzero/policy/sampled_efficientzero.py:28-30]()

## EfficientZero Model Architecture

EfficientZero modifies the standard MuZero architecture by introducing an LSTM into the Dynamics Network to predict the value prefix (cumulative reward) and adding a projection/prediction head for self-supervised learning.

### Data Flow and Component Interaction

The following diagram bridges the high-level logic to the specific code entities in `lzero/model/efficientzero_model.py`.

```mermaid
flowchart LR
    subgraph "EfficientZero Model Pipeline"
        direction TB
        Input["Observation"] --> RepNet["RepresentationNetwork"]
        RepNet --> Latent["Latent State (s_0)"]
        
        subgraph "Prediction Head"
            Latent --> PredNet["PredictionNetwork"]
            PredNet --> V["Value (v)"]
            PredNet --> P["Policy (pi)"]
        end
        
        subgraph "Dynamics & Value Prefix"
            Latent --> |"Action (a)"| DynNet["DynamicsNetwork"]
            DynNet --> NextLatent["Next Latent State (s_1)"]
            DynNet --> LSTM["LSTM Cell"]
            LSTM --> VP["Value Prefix (r)"]
        end

        subgraph "Self-Supervised Head"
            Latent --> Proj["project()"]
            NextLatent --> Pred["predict()"]
            Proj --> SSL["Consistency Loss"]
            Pred --> SSL
        end
    end
```

### Key Implementation Details

1.  **Value Prefix Prediction**: Unlike MuZero which predicts immediate rewards, EfficientZero uses an LSTM to predict the value prefix. In `DynamicsNetwork`, the LSTM hidden state tracks the history of transitions [lzero/model/efficientzero_model.py:233-242]().
2.  **Self-Supervised Learning (SSL)**: The model implements a consistency loss. It projects the latent state using a `projection` network and predicts it using a `prediction` network, then calculates the negative cosine similarity [lzero/policy/efficientzero.py:448-460]().
3.  **Categorical Support**: Value, Reward, and Value Prefix are represented using discrete supports to handle a wide range of values via categorical distributions [lzero/policy/efficientzero.py:43-51]().

Sources:
- [lzero/model/efficientzero_model.py:22-116]()
- [lzero/model/common.py:10-15]()
- [lzero/policy/efficientzero.py:432-460]()

## Sampled EfficientZero

Sampled EfficientZero extends the framework to continuous action spaces. Instead of evaluating all possible actions (which is impossible in continuous spaces), it samples a fixed number of actions $K$ to use within the MCTS tree.

### Architecture for Continuous Actions

The policy uses a Gaussian distribution (mean and variance) for the policy head instead of a softmax over discrete actions.

```mermaid
flowchart TD
    subgraph "SampledEfficientZeroPolicy (lzero/policy/sampled_efficientzero.py)"
        direction TB
        Latent["Latent State"] --> PolicyHead["ReparameterizationHead"]
        PolicyHead --> Dist["Normal(mu, sigma)"]
        Dist --> |"Sample K actions"| SampledActions["root_sampled_actions"]
        SampledActions --> MCTS["MCTS Search (SampledEfficientZeroMCTSCtree)"]
    end
```

### Code Entity Mapping

| Feature | Code Entity | File |
| :--- | :--- | :--- |
| **Model** | `SampledEfficientZeroModel` | [lzero/model/sampled_efficientzero_model.py:17]() |
| **Policy** | `SampledEfficientZeroPolicy` | [lzero/policy/sampled_efficientzero.py:26]() |
| **Buffer** | `SampledEfficientZeroGameBuffer` | [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py:15]() |
| **MCTS** | `SampledEfficientZeroMCTSCtree` | [lzero/mcts/tree_search/mcts_ctree_sampled.py]() |

Sources:
- [lzero/model/sampled_efficientzero_model.py:47-53]()
- [lzero/policy/sampled_efficientzero.py:62-64]()
- [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py:92-101]()

## Data Flow and Training

The training process involves unrolling the model for $N$ steps and calculating multiple loss components.

### Loss Components

EfficientZero's total loss is a weighted sum of four parts:
1.  **Policy Loss**: Cross-entropy between predicted policy and MCTS visit counts [lzero/policy/efficientzero.py:414-420]().
2.  **Value Loss**: Cross-entropy between predicted value and target value [lzero/policy/efficientzero.py:421-427]().
3.  **Value Prefix Loss**: Cross-entropy between predicted value prefix and target rewards [lzero/policy/efficientzero.py:432-438]().
4.  **Consistency Loss**: Self-supervised loss between predicted and actual latent states [lzero/policy/efficientzero.py:448-460]().

### Buffer and Reanalysis

The `EfficientZeroGameBuffer` and its sampled variant handle the storage of `GameSegment` objects. A critical feature is **Reanalysis**, where the target policy and value are recomputed using the latest model parameters to reduce off-policy divergence [lzero/mcts/buffer/game_buffer_muzero.py:89-108]().

```mermaid
sequenceDiagram
    participant B as GameBuffer
    participant P as Policy (Target Model)
    participant L as Learner
    
    B->>B: Sample orig_data (GameSegments)
    B->>P: Request Reanalysis (latent states)
    P->>P: Run MCTS with Target Model
    P-->>B: Updated target_policy, target_value
    B->>L: Return Train Batch (Current + Target)
```

Sources:
- [lzero/mcts/buffer/game_buffer_muzero.py:135-166]()
- [lzero/mcts/buffer/game_buffer_sampled_efficientzero.py:65-82]()
- [lzero/policy/efficientzero.py:285-300]()

## Configuration and Usage

EfficientZero variants are configured through the `policy` section of the config files. Key parameters include `lstm_hidden_size`, `self_supervised_learning_loss`, and `num_of_sampled_actions` for the sampled variant.

### Example Config Structure
```python
policy = dict(
    type='efficientzero',
    model=dict(
        model_type='conv',
        lstm_hidden_size=512,
        self_supervised_learning_loss=True,
        categorical_distribution=True,
    ),
    cuda=True,
    num_unroll_steps=5,
    num_simulations=50,
    batch_size=256,
)
```

Sources:
- [lzero/policy/efficientzero.py:31-62]()
- [lzero/policy/sampled_efficientzero.py:33-73]()
- [zoo/classic_control/cartpole/config/cartpole_unizero_config.py:29-58]()

---

# Page: UniZero and ReZero

# UniZero and ReZero

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/entry/train_muzero_segment.py](lzero/entry/train_muzero_segment.py)
- [lzero/entry/train_rezero.py](lzero/entry/train_rezero.py)
- [lzero/entry/train_unizero.py](lzero/entry/train_unizero.py)
- [lzero/entry/train_unizero_segment.py](lzero/entry/train_unizero_segment.py)
- [lzero/entry/utils.py](lzero/entry/utils.py)
- [lzero/model/common.py](lzero/model/common.py)
- [lzero/model/sampled_unizero_model.py](lzero/model/sampled_unizero_model.py)
- [lzero/model/unizero_model.py](lzero/model/unizero_model.py)
- [lzero/model/unizero_world_models/transformer.py](lzero/model/unizero_world_models/transformer.py)
- [lzero/model/unizero_world_models/world_model.py](lzero/model/unizero_world_models/world_model.py)
- [lzero/policy/sampled_unizero.py](lzero/policy/sampled_unizero.py)
- [lzero/policy/unizero.py](lzero/policy/unizero.py)
- [zoo/atari/config/atari_efficientzero_ddp_config.py](zoo/atari/config/atari_efficientzero_ddp_config.py)
- [zoo/atari/config/atari_muzero_ddp_config.py](zoo/atari/config/atari_muzero_ddp_config.py)
- [zoo/atari/config/atari_unizero_config.py](zoo/atari/config/atari_unizero_config.py)
- [zoo/atari/config/atari_unizero_ddp_config.py](zoo/atari/config/atari_unizero_ddp_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_sampled_unizero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_sampled_unizero_config.py)

</details>



## Purpose and Scope

This document covers **UniZero** and **ReZero**, advanced MCTS-based reinforcement learning algorithms implemented in LightZero. UniZero extends the MuZero family by replacing the standard MLP/CNN dynamics model with a **transformer-based world model** that uses KV caching for efficient long-horizon planning. ReZero builds upon these foundations with specific extensions for memory and planning.

**Key Distinguishing Features:**
- **Transformer-based world model** instead of recurrent networks for dynamics.
- **KV caching mechanism** to maintain attention context during MCTS search.
- **Differentiated Optimizers** for transformer backbone, tokenizers, and heads.
- **Sampled Variant** support for continuous action spaces.
- **Flexible Observation Encoders** supporting image, text (LLMs), and vector observations.

**Sources:** [lzero/policy/unizero.py:96-102](), [lzero/model/unizero_model.py:22-45](), [lzero/entry/train_rezero.py:32-32]()

---

## Algorithm Overview

UniZero is designed to address limitations in capturing long-term dependencies by utilizing a scalable latent world model. It processes sequences of observations and actions as tokens through a transformer architecture.

### Relationship to MuZero Family

```mermaid
graph TB
    MuZero["MuZero Policy<br/>lzero/policy/muzero.py"]
    UniZero["UniZero Policy<br/>lzero/policy/unizero.py"]
    SampledUniZero["Sampled UniZero Policy<br/>lzero/policy/sampled_unizero.py"]
    ReZero["ReZero<br/>lzero/entry/train_rezero.py"]
    
    MuZero -->|"Inherit"| UniZero
    UniZero -->|"Inherit"| SampledUniZero
    UniZero -.->|"Basis for"| ReZero
    
    subgraph "Model Space"
        UniZeroModel["UniZeroModel<br/>lzero/model/unizero_model.py"]
        SampledUniZeroModel["SampledUniZeroModel<br/>lzero/model/sampled_unizero_model.py"]
    end
    
    UniZero --> UniZeroModel
    SampledUniZero --> SampledUniZeroModel
```

**Sources:** [lzero/policy/unizero.py:94-102](), [lzero/policy/sampled_unizero.py:30-38](), [lzero/entry/train_rezero.py:23-32]()

---

## Architecture Components

### UniZeroModel and WorldModel

The `UniZeroModel` encapsulates the `Tokenizer` and the `WorldModel`. The `WorldModel` contains the transformer backbone and prediction heads.

```mermaid
graph TD
    subgraph "UniZeroModel [lzero/model/unizero_model.py]"
        direction TB
        Tokenizer["Tokenizer<br/>lzero/model/unizero_world_models/tokenizer.py"]
        WorldModel["WorldModel<br/>lzero/model/unizero_world_models/world_model.py"]
        
        subgraph "Heads in WorldModel"
            head_rewards["head_rewards"]
            head_observations["head_observations"]
            head_policy["head_policy"]
            head_value["head_value"]
        end
    end

    Input["Observation / Action"] --> Tokenizer
    Tokenizer -->|"Embeddings"| WorldModel
    WorldModel -->|"Transformer Latents"| head_rewards
    WorldModel -->|"Transformer Latents"| head_observations
    WorldModel -->|"Transformer Latents"| head_policy
    WorldModel -->|"Transformer Latents"| head_value
```

**Sources:** [lzero/model/unizero_model.py:22-70](), [lzero/model/unizero_world_models/world_model.py:32-51](), [lzero/model/unizero_world_models/world_model.py:103-114]()

### KV Caching Mechanism

To ensure efficient planning during MCTS simulations, UniZero implements a KV (Key-Value) caching mechanism. This avoids re-computing the attention context for previously visited nodes in the search tree.

1. **KeysValues Class**: A data structure to store key and value tensors for transformer layers [lzero/model/unizero_world_models/kv_caching.py:1-22]().
2. **Cache Initialization**: The `WorldModel` initializes `_initialize_transformer_keys_values` to manage caches for initial inference, recurrent inference, and training [lzero/model/unizero_world_models/world_model.py:151-153]().
3. **Cache Management**: Methods like `custom_copy_kv_cache_to_shared_recur` allow the model to move specific simulation context into shared memory pools for parallel MCTS [lzero/model/unizero_world_models/world_model.py:186-213]().

**Sources:** [lzero/model/unizero_world_models/world_model.py:126-153](), [lzero/model/unizero_world_models/kv_caching.py:1-40]()

### Differentiated Optimization

UniZero uses a specialized optimizer configuration to handle the varying learning requirements of the encoder, transformer backbone, and prediction heads.

- **`configure_optimizer_unizero`**: Divides parameters into three groups: `transformer_params`, `tokenizer_params`, and `head_params`. This allows for fine-tuned weight decay and learning rates [lzero/policy/unizero.py:49-92]().
- **Weight Scaling**: `scale_module_weights_vectorized` is used to efficiently scale module weights using vectorized operations [lzero/policy/unizero.py:28-46]().

**Sources:** [lzero/policy/unizero.py:49-92]()

---

## ReZero Extensions

ReZero is a training entry point designed for high-performance MuZero and EfficientZero variants, emphasizing memory efficiency and planning.

- **ReZero Buffers**: Uses specialized game buffers like `ReZeroMZGameBuffer` and `ReZeroEZGameBuffer` [lzero/entry/train_rezero.py:50-53]().
- **Buffer Reanalysis**: Periodically reanalyzes the buffer to update targets based on the most recent policy, improving sample efficiency [lzero/entry/train_rezero.py:162-171]().
- **Offline Evaluation**: Supports `eval_offline` modes where checkpoints are saved for later assessment [lzero/entry/train_rezero.py:72-74]().

**Sources:** [lzero/entry/train_rezero.py:23-100](), [lzero/entry/train_rezero.py:162-171]()

---

## Implementation Details

### UniZeroPolicy Configuration

The policy configuration defines the world model's transformer hyperparameters.

| Parameter | Default/Example | Description |
| :--- | :--- | :--- |
| `max_blocks` | 10 | Maximum number of unroll blocks. |
| `max_tokens` | 20 | Total tokens (2 per block: obs + action). |
| `context_length` | 8 | The attention context window size. |
| `num_layers` | 2 | Number of transformer layers. |
| `num_heads` | 8 | Number of attention heads. |
| `embed_dim` | 768 | Dimension of latent embeddings. |

**Sources:** [lzero/policy/unizero.py:140-170](), [zoo/atari/config/atari_unizero_config.py:56-71]()

### Data Flow in Training

1. **Collection**: `MuZeroCollector` (or `MuZeroSegmentCollector`) collects data and stores it in `UniZeroGameBuffer` [lzero/entry/train_unizero.py:110-111](), [lzero/entry/train_unizero_segment.py:18-18]().
2. **Batch Conversion**: Data is converted using `convert_to_batch_for_unizero` to format it for the transformer [lzero/entry/utils.py:28-28]().
3. **Loss Computation**: The `WorldModel` computes a combined loss including `loss_obs`, `loss_rewards`, `loss_policy`, and `loss_value` [lzero/model/unizero_world_models/world_model.py:458-500]().
4. **Gradient Update**: Gradients are applied using the differentiated optimizer configured for UniZero [lzero/policy/unizero.py:49-92]().

**Sources:** [lzero/entry/train_unizero.py:108-115](), [lzero/model/unizero_world_models/world_model.py:458-550]()

### Sampled UniZero

For environments with continuous action spaces or very large discrete spaces, `SampledUniZeroPolicy` is used.

- **MCTS**: Uses `SampledUniZeroMCTSCtree` [lzero/policy/sampled_unizero.py:11-11]().
- **Action Selection**: Samples `K` actions and evaluates them through the world model [zoo/classic_control/pendulum/config/pendulum_cont_sampled_unizero_config.py:5-6]().
- **Continuous Heads**: Uses `PolicyHeadCont` in the world model for continuous distribution parameters [lzero/model/unizero_world_models/world_model.py:111-111]().

**Sources:** [lzero/policy/sampled_unizero.py:30-42](), [zoo/classic_control/pendulum/config/pendulum_cont_sampled_unizero_config.py:30-71]()

---

# Page: Stochastic MuZero

# Stochastic MuZero

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/mcts/buffer/game_buffer_stochastic_muzero.py](lzero/mcts/buffer/game_buffer_stochastic_muzero.py)
- [lzero/mcts/ctree/ctree_stochastic_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_stochastic_muzero/lib/cnode.cpp)
- [lzero/mcts/ptree/minimax.py](lzero/mcts/ptree/minimax.py)
- [lzero/mcts/tests/eval_tree_speed.py](lzero/mcts/tests/eval_tree_speed.py)
- [lzero/mcts/tests/test_mcts_ctree.py](lzero/mcts/tests/test_mcts_ctree.py)
- [lzero/mcts/tests/test_mcts_ptree.py](lzero/mcts/tests/test_mcts_ptree.py)
- [lzero/mcts/tree_search/mcts_ctree_stochastic.py](lzero/mcts/tree_search/mcts_ctree_stochastic.py)
- [lzero/mcts/tree_search/mcts_ptree_stochastic.py](lzero/mcts/tree_search/mcts_ptree_stochastic.py)
- [lzero/model/stochastic_muzero_model_mlp.py](lzero/model/stochastic_muzero_model_mlp.py)
- [lzero/policy/gumbel_muzero.py](lzero/policy/gumbel_muzero.py)
- [lzero/policy/stochastic_muzero.py](lzero/policy/stochastic_muzero.py)
- [zoo/classic_control/cartpole/config/cartpole_stochastic_muzero_config.py](zoo/classic_control/cartpole/config/cartpole_stochastic_muzero_config.py)

</details>



## Overview

Stochastic MuZero is an extension of MuZero designed for environments with **stochastic dynamics** (e.g., games with dice, card draws, or noisy transitions). It explicitly models environment randomness by introducing **afterstates** and **chance nodes** into the planning process, allowing the agent to reason about uncertainty during MCTS.

**When to use**: Environments where outcomes are non-deterministic due to environmental stochasticity (not action-dependent randomness). Examples include board games like 2048, environments with stochastic transitions, or games with chance elements.

**For standard deterministic environments**, see [MuZero and Variants](#3.2). **For improved sample efficiency in deterministic environments**, see [EfficientZero and Sampled Variants](#3.3).

Sources: [lzero/policy/stochastic_muzero.py:22-27](), [lzero/model/stochastic_muzero_model.py:14-48]()

---

## Key Concepts

### Afterstates and Chance Nodes

Stochastic MuZero decomposes each environment step into two phases:

1. **Decision Phase**: Agent selects action `a`, transitioning from state `s` to **afterstate** `s'`
2. **Chance Phase**: Environment samples chance outcome `c`, transitioning from afterstate `s'` to next state `s_{t+1}`

This decomposition allows the model to:
- Predict action consequences before randomness occurs
- Explicitly model probability distributions over chance outcomes
- Plan through stochastic transitions during MCTS

**Mermaid Diagram: State Transition Flow**

```mermaid
graph LR
    S["State s<sub>t</sub>"] -->|"action a"| AS["Afterstate s'"]
    AS -->|"chance c ~ P(c)"| S2["State s<sub>t+1</sub>"]
    
    S -.->|"MuZero (deterministic)"| S2_direct["State s<sub>t+1</sub>"]
```

Sources: [lzero/policy/stochastic_muzero.py:233-273](), [lzero/model/stochastic_muzero_model.py:233-273]()

### Network Components

Stochastic MuZero utilizes specialized networks to handle the stochastic transition model:

| Network | Input | Output | Purpose |
|---------|-------|--------|---------|
| `representation_network` | Observation `o_t` | Latent state `s` | Encode observations [lzero/model/stochastic_muzero_model_mlp.py:109-111]() |
| `afterstate_dynamics_network` | State `s`, Action `a` | Afterstate `s'`, Reward `r` | Predict afterstate after action [lzero/model/stochastic_muzero_model.py:134-142]() |
| `afterstate_prediction_network` | Afterstate `s'` | Chance policy `π_c`, Afterstate value `v'` | Predict chance distribution and value [lzero/model/stochastic_muzero_model.py:151-158]() |
| `chance_encoder` | Observation pair `(o_t, o_{t+1})` | Chance encoding `c` | Learn chance representation [lzero/model/stochastic_muzero_model_mlp.py:114-114]() |
| `dynamics_network` | Afterstate `s'`, Chance `c` | Next state `s_{t+1}`, Reward `r` | Transition from afterstate via chance [lzero/model/stochastic_muzero_model_mlp.py:115-124]() |
| `prediction_network` | State `s` | Action policy `π`, Value `v` | Predict action policy and value [lzero/model/stochastic_muzero_model_mlp.py:126-130]() |

Sources: [lzero/model/stochastic_muzero_model.py:120-175](), [lzero/model/stochastic_muzero_model_mlp.py:109-154]()

---

## Architecture

### Model Structure

**Diagram: StochasticMuZeroModel Component Relationships**

```mermaid
graph TB
    subgraph "Observation Encoding"
        Obs["obs_t"] --> RepNet["RepresentationNetworkMLP"]
        RepNet --> LatentState["latent_state s"]
    end
    
    subgraph "Decision Node Processing"
        LatentState --> PredNet["PredictionNetworkMLP"]
        PredNet --> ActionPolicy["action_policy π"]
        PredNet --> Value["value v"]
    end
    
    subgraph "Action → Afterstate"
        LatentState --> AftDyn["AfterstateDynamicsNetwork"]
        Action["action a"] --> AftDyn
        AftDyn --> Afterstate["afterstate s'"]
        AftDyn --> Reward1["reward r"]
    end
    
    subgraph "Chance Node Processing"
        Afterstate --> AftPred["AfterstatePredictionNetwork"]
        AftPred --> ChancePolicy["chance_policy π_c"]
        AftPred --> AftValue["afterstate_value v'"]
    end
    
    subgraph "Chance → Next State"
        Afterstate --> DynNet["DynamicsNetwork"]
        Chance["chance c"] --> DynNet
        DynNet --> NextState["next_latent_state s_{t+1}"]
        DynNet --> Reward2["reward r"]
    end
    
    subgraph "Chance Encoder (for training)"
        ObsPair["(obs_t, obs_{t+1})"] --> ChanceEnc["ChanceEncoder"]
        ChanceEnc --> ChanceLabel["chance_encoding"]
    end
```

Sources: [lzero/model/stochastic_muzero_model.py:16-200](), [lzero/policy/stochastic_muzero.py:206-223](), [lzero/model/stochastic_muzero_model_mlp.py:109-130]()

### Code Structure

**Core Classes**:

- **Policy**: `StochasticMuZeroPolicy` in [lzero/policy/stochastic_muzero.py:22-23]()
- **Model (Base)**: `StochasticMuZeroModel` in [lzero/model/stochastic_muzero_model.py:14-15]()
- **Model (MLP)**: `StochasticMuZeroModelMLP` in [lzero/model/stochastic_muzero_model_mlp.py:13-14]()
- **MCTS (C++)**: `StochasticMuZeroMCTSCtree` in [lzero/mcts/tree_search/mcts_ctree_stochastic.py:12-12]()
- **MCTS (Python)**: `StochasticMuZeroMCTSPtree` in [lzero/mcts/tree_search/mcts_ptree_stochastic.py:16-16]()
- **Buffer**: `StochasticMuZeroGameBuffer` in [lzero/mcts/buffer/game_buffer_stochastic_muzero.py:10-11]()

Sources: [lzero/policy/stochastic_muzero.py:1-23](), [lzero/model/stochastic_muzero_model.py:1-15](), [lzero/mcts/buffer/game_buffer_stochastic_muzero.py:10-11]()

---

## Policy and Learning

### Forward Inference

The `recurrent_inference` method handles both decision-to-afterstate and afterstate-to-state transitions by checking the `afterstate` flag:

**Diagram: Recurrent Inference Flow**

```mermaid
graph TD
    Input["StochasticMuZeroPolicy.recurrent_inference"]
    
    Input -->|"afterstate=False"| DecisionPhase["Decision Phase"]
    DecisionPhase --> AftDyn["model._afterstate_dynamics"]
    AftDyn --> Afterstate["afterstate, reward"]
    Afterstate --> AftPred["model._afterstate_prediction"]
    AftPred --> ChanceOutput["chance_policy, afterstate_value"]
    
    Input -->|"afterstate=True"| ChancePhase["Chance Phase"]
    ChancePhase --> Dyn["model._dynamics"]
    Dyn --> NextState["next_state, reward"]
    NextState --> Pred["model._prediction"]
    Pred --> ActionOutput["action_policy, value"]
```

Sources: [lzero/policy/stochastic_muzero.py:233-273](), [lzero/model/stochastic_muzero_model.py:233-273]()

### Loss Computation

Stochastic MuZero trains multiple loss components to synchronize the afterstate and next-state predictions:

| Loss Type | Config Weight | Description |
|-----------|----------------|-------------|
| `policy_loss` | `policy_loss_weight` (1.0) | Cross-entropy between action policy and MCTS visit counts [lzero/policy/stochastic_muzero.py:143-143]() |
| `value_loss` | `value_loss_weight` (0.25) | Cross-entropy between value and TD targets [lzero/policy/stochastic_muzero.py:141-141]() |
| `afterstate_policy_loss` | `afterstate_policy_loss_weight` (1.0) | Cross-entropy between chance policy and targets [lzero/policy/stochastic_muzero.py:144-144]() |
| `afterstate_value_loss` | `afterstate_value_loss_weight` (0.25) | Cross-entropy between afterstate value and targets [lzero/policy/stochastic_muzero.py:142-142]() |
| `reward_loss` | `reward_loss_weight` (1.0) | Cross-entropy between predicted and actual rewards [lzero/policy/stochastic_muzero.py:139-139]() |
| `ssl_loss` | `ssl_loss_weight` (0.0) | Self-supervised consistency loss [lzero/policy/stochastic_muzero.py:145-145]() |

Sources: [lzero/policy/stochastic_muzero.py:29-204](), [lzero/policy/stochastic_muzero.py:275-603]()

---

## MCTS with Chance Nodes

### Tree Structure (C++)

The C++ implementation of the tree node (`CNode`) explicitly tracks whether it is a chance node.

**Diagram: C++ Node Structure**

```mermaid
graph TB
    subgraph "CNode Class (C++)"
        Node["CNode"]
        Node -->|"bool"| is_chance["is_chance"]
        Node -->|"int"| chance_size["chance_space_size"]
        Node -->|"expand()"| ExpandFunc["expand() logic"]
    end
    
    ExpandFunc -->|"if is_chance == true"| ChildDecision["Child: Decision Node (is_chance=false)"]
    ExpandFunc -->|"else"| ChildChance["Child: Chance Node (is_chance=true)"]
```

Sources: [lzero/mcts/ctree/ctree_stochastic_muzero/lib/cnode.cpp:52-92](), [lzero/mcts/ctree/ctree_stochastic_muzero/lib/cnode.cpp:116-122]()

### Search Algorithm

The MCTS implementation in `StochasticMuZeroMCTSCtree` extends standard MCTS by alternating between decision and chance layers:

1. **Selection**: `batch_traverse` navigates through decision nodes (using PUCT) and chance nodes (sampling chance outcomes).
2. **Expansion**: When a leaf is reached, `CNode::expand` is called. If the current node is a decision node, it creates chance node children. If it is a chance node, it creates decision node children.
3. **Backpropagation**: `batch_backpropagate` updates values and `MinMaxStatsList` through the search path.

Sources: [lzero/mcts/tree_search/mcts_ctree_stochastic.py:117-146](), [lzero/mcts/ctree/ctree_stochastic_muzero/lib/cnode.cpp:96-173]()

---

## Configuration and Usage

### Model Configuration

Example configuration for Stochastic MuZero with MLP model:

```python
model=dict(
    observation_shape=4,              # State dimension
    action_space_size=2,              # Number of actions
    chance_space_size=3,              # Number of chance outcomes
    model_type='mlp',                 # 'mlp' or 'conv'
    latent_state_dim=128,            # Latent state dimension
    self_supervised_learning_loss=True,
    categorical_distribution=True,
)
```

Sources: [zoo/classic_control/cartpole/config/cartpole_stochastic_muzero_config.py:32-42]()

### Game Buffer

The `StochasticMuZeroGameBuffer` extends the base MuZero buffer to handle the additional `chance_segment` and `use_ture_chance_label_in_chance_encoder` logic during batch creation.

**Batch Creation Logic**:
- It samples `chance_tmp` from the `game.chance_segment` [lzero/mcts/buffer/game_buffer_stochastic_muzero.py:74-76]().
- It pads random chance outcomes if the trajectory is shorter than the unroll steps [lzero/mcts/buffer/game_buffer_stochastic_muzero.py:87-90]().

Sources: [lzero/mcts/buffer/game_buffer_stochastic_muzero.py:45-149]()

### Comparison with Standard MuZero

| Aspect | MuZero | Stochastic MuZero |
|--------|--------|-------------------|
| **Environment** | Deterministic | Stochastic |
| **Networks** | 3 (repr, dyn, pred) | 6 (repr, aft_dyn, dyn, pred, aft_pred, chance_enc) |
| **MCTS Nodes** | `is_chance` always `false` | `is_chance` alternates [lzero/mcts/ctree/ctree_stochastic_muzero/lib/cnode.cpp:116-122]() |
| **Transitions** | Direct: s → s' | Two-phase: s → afterstate → s' |
| **Buffer** | `MuZeroGameBuffer` | `StochasticMuZeroGameBuffer` |

Sources: [lzero/policy/stochastic_muzero.py:22-27](), [lzero/mcts/ctree/ctree_stochastic_muzero/lib/cnode.cpp:116-122](), [lzero/mcts/buffer/game_buffer_stochastic_muzero.py:10-11]()

---

# Page: Multitask and Advanced Extensions

# Multitask and Advanced Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/entry/README.md](lzero/entry/README.md)
- [lzero/entry/README_zh.md](lzero/entry/README_zh.md)
- [lzero/entry/__init__.py](lzero/entry/__init__.py)
- [lzero/entry/train_muzero_multitask_segment_ddp.py](lzero/entry/train_muzero_multitask_segment_ddp.py)
- [lzero/entry/train_unizero_multitask_balance_segment_ddp.py](lzero/entry/train_unizero_multitask_balance_segment_ddp.py)
- [lzero/entry/train_unizero_multitask_segment_ddp.py](lzero/entry/train_unizero_multitask_segment_ddp.py)
- [lzero/mcts/buffer/game_buffer_sampled_unizero.py](lzero/mcts/buffer/game_buffer_sampled_unizero.py)
- [lzero/model/muzero_model_multitask.py](lzero/model/muzero_model_multitask.py)
- [lzero/model/sampled_unizero_model_multitask.py](lzero/model/sampled_unizero_model_multitask.py)
- [lzero/policy/muzero_multitask.py](lzero/policy/muzero_multitask.py)
- [lzero/policy/muzero_rnn_full_obs.py](lzero/policy/muzero_rnn_full_obs.py)
- [lzero/policy/sampled_muzero.py](lzero/policy/sampled_muzero.py)
- [lzero/policy/sampled_unizero_multitask.py](lzero/policy/sampled_unizero_multitask.py)
- [lzero/policy/unizero_multitask.py](lzero/policy/unizero_multitask.py)
- [lzero/policy/utils.py](lzero/policy/utils.py)

</details>



This page documents the advanced extensions of the LightZero framework, focusing on multi-task learning architectures for MuZero and UniZero, the integration of intrinsic exploration models (RND), and specialized variants like the MuZero RNN with full observations.

## 1. Multi-Task Learning Architecture

LightZero supports simultaneous training across multiple environments or tasks using specialized policy classes and distributed training entries. This is achieved by sharing the core world model (representation and dynamics) while maintaining task-specific heads or using task embeddings to condition the latent space.

### 1.1 Multi-Task Policies
The multi-task implementation is primarily handled by the following classes:
*   `MuZeroMTPolicy`: Extends standard MuZero to handle multiple task losses and optimization [lzero/policy/muzero_multitask.py:90-95]().
*   `UniZeroMTPolicy`: A multi-task variant of UniZero, designed for generalized planning across diverse task distributions [lzero/policy/unizero_multitask.py:155-163]().
*   `SampledUniZeroMTPolicy`: Combines multi-task learning with sampled MCTS for environments with large action spaces [lzero/policy/sampled_unizero_multitask.py:129-135]().

### 1.2 Gradient Management and Parameter Wrapping
To manage gradients across tasks, LightZero utilizes wrapper classes that group shared parameters (like tokenizers and transformers) separately from task-specific components. This is crucial for gradient correction methods like **MoCo** (Motion Correction) provided by the `LibMTL` library [lzero/policy/unizero_multitask.py:20-27]().

| Component | Class Name | Responsibility |
| :--- | :--- | :--- |
| **Parameter Wrapper** | `WrappedModel` | Groups tokenizer, transformer, and embeddings for shared gradient updates [lzero/policy/unizero_multitask.py:51-57](). |
| **Optimizer Config** | `configure_optimizer_unizero` | Sets differentiated learning rates for transformer, tokenizer, and heads [lzero/policy/unizero_multitask.py:100-104](). |
| **Loss Dictionary** | `generate_task_loss_dict` | Formats individual task losses for logging and multi-objective optimization [lzero/policy/muzero_multitask.py:29-39](). |

### 1.3 Data Flow in Multi-Task Training
Multi-task training typically uses Distributed Data Parallel (DDP) where tasks are partitioned across available ranks.

**Multi-Task System Data Flow**
```mermaid
graph TD
    subgraph "Distributed Ranks (DDP)"
        Rank0["Rank 0: Task A, B"]
        Rank1["Rank 1: Task C, D"]
    end

    Rank0 --> Coll0["MuZeroCollector (Task A, B)"]
    Rank1 --> Coll1["MuZeroCollector (Task C, D)"]

    Coll0 --> Buf0["GameBuffer (Task A, B)"]
    Coll1 --> Buf1["GameBuffer (Task C, D)"]

    Buf0 --> Learn0["BaseLearner (Shared Model)"]
    Buf1 --> Learn1["BaseLearner (Shared Model)"]

    Learn0 <--> Sync["DDP Gradient Sync"]
    Learn1 <--> Sync
    
    Sync --> GlobalModel["Updated Shared World Model"]
```
Sources: `[lzero/entry/train_muzero_multitask_segment_ddp.py:34-90]()`, `[lzero/policy/unizero_multitask.py:155-170]()`

## 2. Advanced Extensions

### 2.1 MuZero RNN Full-Observation Variant
The `MuZeroRNNFullObsPolicy` is a specialized variant proposed in the UniZero paper. Unlike standard MuZero which might use a simplified representation, this variant employs a Recurrent Neural Network (specifically a **GRU**) backbone that fully utilizes observation information throughout the unrolled sequence [lzero/policy/muzero_rnn_full_obs.py:21-28]().

*   **Backbone**: Uses `rnn_hidden_size` (default 512) for the GRU state [lzero/policy/muzero_rnn_full_obs.py:52]().
*   **Inference**: The hidden state is reset and cleared every $H_{infer}$ steps to maintain planning stability [lzero/policy/muzero_rnn_full_obs.py:26-27]().
*   **Implementation**: Utilizes `mz_rnn_fullobs_network_output_unpack` to process the recurrent outputs for MCTS [lzero/policy/muzero_rnn_full_obs.py:12-15]().

### 2.2 RND Reward Model for Exploration
LightZero integrates the **Random Network Distillation (RND)** model to provide intrinsic rewards. This is particularly useful in sparse-reward environments.
*   **Configuration**: Enabled via `use_rnd_model=True` in the policy config [lzero/policy/muzero_multitask.py:120]().
*   **Mechanism**: The RND model calculates the error between a predictor network and a fixed target network, using this error as an intrinsic reward signal to encourage exploration of novel states.

### 2.3 Curriculum Learning in UniZero
For complex multi-task scenarios (e.g., ScaleZero), a `CurriculumController` manages training stages [lzero/entry/train_unizero_multitask_balance_segment_ddp.py:38-45]().

*   **Stage Transitions**: Transitions occur based on `min_stage0_iters` or the number of "solved" tasks [lzero/entry/train_unizero_multitask_balance_segment_ddp.py:55-60]().
*   **LoRA Integration**: In later stages, the controller can freeze the main backbone and activate **LoRA** (Low-Rank Adaptation) layers to fine-tune on specific tasks without catastrophic forgetting [lzero/entry/train_unizero_multitask_balance_segment_ddp.py:103-112]().

**Curriculum Control Logic**
```mermaid
graph TD
    Start["Start Training (Stage 0)"] --> IterCheck{"Iter > min_stage0_iters?"}
    IterCheck -- No --> Continue["Continue Stage 0"]
    IterCheck -- Yes --> TaskCheck{"Newly Solved Tasks >= TPS?"}
    TaskCheck -- Yes --> Switch["Switch to Stage N+1"]
    TaskCheck -- No --> MaxIterCheck{"Iter - LastSwitch > max_stage_iters?"}
    MaxIterCheck -- Yes --> Switch
    Switch --> Freeze["Freeze Backbone (if Stage 1)"]
    Freeze --> ActivateLoRA["Activate Stage-Specific LoRA"]
```
Sources: `[lzero/entry/train_unizero_multitask_balance_segment_ddp.py:70-146]()`

## 3. Utility Functions for Multitask Operations

The framework provides several utilities to handle the varying data shapes and requirements of multi-task planning.

| Function | File Path | Purpose |
| :--- | :--- | :--- |
| `initialize_zeros_batch` | `[lzero/policy/utils.py:45-49]()` | Prepares initial hidden states or observation tensors for UniZero. |
| `initialize_pad_batch` | `[lzero/policy/utils.py:14-20]()` | Handles both textual and non-textual padding for consistent batch sizes. |
| `pad_and_get_lengths` | `[lzero/policy/utils.py:86-90]()` | Ensures `root_sampled_actions` match the required sample count for batching. |
| `compute_bleu` | `[lzero/policy/utils.py:74-77]()` | Evaluates performance in text-based multi-task environments (Jericho). |

Sources: `[lzero/policy/utils.py:1-111]()`

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tutorials/algos/customize_algos.md](docs/source/tutorials/algos/customize_algos.md)
- [docs/source/tutorials/algos/customize_algos_zh.md](docs/source/tutorials/algos/customize_algos_zh.md)
- [docs/source/tutorials/envs/customize_envs.md](docs/source/tutorials/envs/customize_envs.md)
- [docs/source/tutorials/envs/customize_envs_zh.md](docs/source/tutorials/envs/customize_envs_zh.md)
- [lzero/agent/config/gumbel_muzero/gomoku_play_with_bot.py](lzero/agent/config/gumbel_muzero/gomoku_play_with_bot.py)
- [lzero/agent/config/muzero/gomoku_play_with_bot.py](lzero/agent/config/muzero/gomoku_play_with_bot.py)
- [lzero/envs/tests/test_ding_env_wrapper.py](lzero/envs/tests/test_ding_env_wrapper.py)
- [zoo/board_games/chess/envs/chess_env.py](zoo/board_games/chess/envs/chess_env.py)
- [zoo/board_games/go/envs/go_env.py](zoo/board_games/go/envs/go_env.py)

</details>



## Overview

The Environments system in LightZero provides a standardized interface for integrating diverse reinforcement learning environments with MCTS-based algorithms. LightZero supports a broad range of environments spanning board games, classic control, Atari, continuous control, text-based games, and specialized domains.

The environment system bridges external environment libraries (Gymnasium, BSuite, MiniGrid, Jericho) with LightZero's algorithms through:
- **ENV_REGISTRY**: Centralized registration system for environment lookup and instantiation [docs/source/tutorials/envs/customize_envs.md:148-156]().
- **Standardized Interface**: Common methods (`reset()`, `step()`, etc.) and observation format across all environments [docs/source/tutorials/envs/customize_envs.md:43-77]().
- **Action Space Handling**: Support for native discrete/continuous actions and discretization strategies [docs/source/tutorials/envs/customize_envs.md:14-18]().
- **Environment Wrappers**: Adapters for observation formatting, action scaling, and frame stacking [docs/source/tutorials/envs/customize_envs.md:204-210]().

This page provides an overview of the environment architecture and registry system. Detailed documentation for specific environment categories is available in the sub-pages:
- [Board Games](#4.1) — TicTacToe, Gomoku, Connect4, Chess, Go, 2048.
- [Atari Games](#4.2) — 57 Atari games with image observations.
- [Classic Control and Box2D](#4.3) — CartPole, Pendulum, LunarLander, BipedalWalker.
- [Text-Based Games (Jericho)](#4.4) — Jericho interactive fiction environments.
- [Other Environments](#4.5) — MuJoCo, DeepMind Control, MiniGrid, BSuite, MetaDrive, Memory, and Pooltool.

Sources: [docs/source/tutorials/envs/customize_envs.md:1-21](), [docs/source/tutorials/algos/customize_algos.md:13-21]()

## Environment Registry System

### ENV_REGISTRY and Registration

LightZero uses `ENV_REGISTRY` from DI-engine to manage environment registration and lookup. Each environment class registers itself using the `@ENV_REGISTRY.register()` decorator [docs/source/tutorials/envs/customize_envs.md:148-156]():

```python
from ding.utils import ENV_REGISTRY

@ENV_REGISTRY.register('my_custom_env')
class MyCustomEnv(BaseEnv):
    # Implementation
    pass
```

During training initialization, the configuration's `env.type` field is used to look up and instantiate the registered environment [docs/source/tutorials/envs/customize_envs.md:158-171]().

**Environment Registration Examples:**
- `'Chess'` → `ChessEnv` ([zoo/board_games/chess/envs/chess_env.py:20-21]())
- `'Go'` → `GoEnv` ([zoo/board_games/go/envs/go_env.py:28-29]())
- `'gomoku'` → `GomokuEnv` ([lzero/agent/config/muzero/gomoku_play_with_bot.py:77-80]())

Sources: [docs/source/tutorials/envs/customize_envs.md:148-171](), [zoo/board_games/chess/envs/chess_env.py:20-21](), [zoo/board_games/go/envs/go_env.py:28-29]()

### Environment Architecture

The following diagram bridges the high-level configuration to the concrete environment classes instantiated in the training pipeline.

```mermaid
flowchart TB
    subgraph "Environment Definition Space"
        EnvClass["Environment Class\n(e.g., ChessEnv)"]
        Decorator["@ENV_REGISTRY.register\n('Chess')"]
    end
    
    subgraph "Registry Space"
        Registry["ENV_REGISTRY\n(ding.utils.ENV_REGISTRY)"]
        Mapping["Type String → Class Mapping"]
    end
    
    subgraph "Configuration Space"
        CreateCfg["create_config\n{env: {type: 'Chess'}}"]
        ImportNames["import_names\n['zoo.board_games.chess.envs.chess_env']"]
    end
    
    subgraph "Runtime Space"
        Entry["entry/train_muzero.py"]
        CollectorEnvs["Collector Environments\n(Parallel instances)"]
        EvaluatorEnvs["Evaluator Environments\n(Parallel instances)"]
    end
    
    Decorator --> EnvClass
    EnvClass --> Registry
    Registry --> Mapping
    
    CreateCfg --> Entry
    ImportNames --> Entry
    Entry -- "ENV_REGISTRY.build()" --> Mapping
    Mapping -- "Instantiate" --> CollectorEnvs
    Mapping -- "Instantiate" --> EvaluatorEnvs
```

Sources: [docs/source/tutorials/envs/customize_envs.md:148-171](), [docs/source/tutorials/algos/customize_algos.md:17-21]()

### BaseEnv Interface

All LightZero environments inherit from `BaseEnv` and implement a standardized interface to ensure compatibility with MCTS collectors [docs/source/tutorials/envs/customize_envs.md:26-35]().

```mermaid
classDiagram
    class BaseEnv {
        <<abstract>>
        +reset() dict
        +step(action) BaseEnvTimestep
        +render(mode) void
        +observation_space property
        +action_space property
        +legal_actions property
    }
    
    class ChessEnv {
        +board Board
        +reset() dict
        +step(action) BaseEnvTimestep
        +observe(agent) dict
    }
    
    class GoEnv {
        +_go Position
        +reset() dict
        +step(action) BaseEnvTimestep
        +observe(agent) dict
    }
    
    BaseEnv <|-- ChessEnv
    BaseEnv <|-- GoEnv
```

Sources: [docs/source/tutorials/envs/customize_envs.md:26-103](), [zoo/board_games/chess/envs/chess_env.py:21](), [zoo/board_games/go/envs/go_env.py:29]()

## Standardized Observation Format

In LightZero, the observation `obs` is a dictionary rather than a simple array. This allows for the inclusion of metadata required for MCTS, such as action masks and player turns [docs/source/tutorials/envs/customize_envs.md:7-13]().

### Observation Dictionary Structure

```python
lightzero_obs_dict = {
    'observation': obs,           # The raw state/image data
    'action_mask': action_mask,   # Binary mask of legal actions (1=legal, 0=illegal)
    'to_play': player_id,         # Current player (-1 for single-player, N for multi-player)
    'board': board_info,          # (Optional) Specific board state for games
}
```

- **Non-board games**: `to_play` is set to `-1`. If discrete, `action_mask` is an array of ones. If continuous, `action_mask` is `None` [docs/source/tutorials/envs/customize_envs.md:14-18]().
- **Board games**: `to_play` indicates the current player index. `action_mask` changes dynamically based on the game state [docs/source/tutorials/envs/customize_envs.md:19]().

Sources: [docs/source/tutorials/envs/customize_envs.md:7-21](), [zoo/board_games/chess/envs/chess_env.py:149-152](), [zoo/board_games/go/envs/go_env.py:150-154]()

## Board Game Specializations

Board games in LightZero implement additional logic to handle adversarial play:
1. **Modes**: Envs support `self_play_mode`, `play_with_bot_mode`, and `eval_mode` [docs/source/tutorials/envs/customize_envs.md:177-180]().
2. **Legal Actions**: A `legal_actions` method must be implemented to generate child nodes in the MCTS tree [docs/source/tutorials/envs/customize_envs.md:183-188]().
3. **Bots**: Environments often include `bot_action` (e.g., rule-based or MCTS-based) for evaluation against a baseline [docs/source/tutorials/envs/customize_envs.md:193-201]().

For details, see [Board Games](#4.1).

Sources: [docs/source/tutorials/envs/customize_envs.md:175-202]()

## Action Space Handling

LightZero supports diverse action types:
- **Discrete**: Handled via standard integer indices and action masks [docs/source/tutorials/envs/customize_envs.md:17]().
- **Continuous**: Indicated by `action_mask = None`. Algorithms like Sampled MuZero handle these by sampling candidate actions [docs/source/tutorials/envs/customize_envs.md:18]().
- **Varied Action Space**: Specifically for games like Chess or Go where the number of legal moves changes every step [lzero/agent/config/muzero/gomoku_play_with_bot.py:52]().

For details on specific games, see [Atari Games](#4.2) or [Classic Control and Box2D](#4.3).

Sources: [docs/source/tutorials/envs/customize_envs.md:14-18](), [lzero/agent/config/muzero/gomoku_play_with_bot.py:52]()

## Environment Configuration

Environments are configured within the `main_config` and `create_config` blocks of an experiment [lzero/agent/config/muzero/gomoku_play_with_bot.py:22-87]().

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `env_id` | `str` | The ID of the environment instance [lzero/agent/config/muzero/gomoku_play_with_bot.py:27](). |
| `battle_mode` | `str` | Mode for board games (e.g., `play_with_bot_mode`) [lzero/agent/config/muzero/gomoku_play_with_bot.py:28](). |
| `render_mode` | `str` | Rendering mode (e.g., `image_savefile_mode`) [lzero/agent/config/muzero/gomoku_play_with_bot.py:29](). |
| `collector_env_num` | `int` | Number of parallel environments for data collection [lzero/agent/config/muzero/gomoku_play_with_bot.py:35](). |
| `evaluator_env_num` | `int` | Number of parallel environments for evaluation [lzero/agent/config/muzero/gomoku_play_with_bot.py:36](). |

Sources: [lzero/agent/config/muzero/gomoku_play_with_bot.py:22-40](), [docs/source/tutorials/envs/customize_envs.md:101-125]()

## Environment Wrappers

LightZero utilizes wrappers to standardize external environments to the `BaseEnv` requirements. 
- **DingEnvWrapper**: Adapts standard Gymnasium environments to the DI-engine/LightZero interface [lzero/envs/tests/test_ding_env_wrapper.py:6-15]().
- **LightZeroEnvWrapper**: Specifically handles the dictionary-based observation format and MCTS-specific metadata [docs/source/tutorials/envs/customize_envs.md:204-210]().

Sources: [lzero/envs/tests/test_ding_env_wrapper.py:6-15](), [docs/source/tutorials/envs/customize_envs.md:204-210]()

---

# Page: Board Games

# Board Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/agent/config/muzero/gym_cartpole_v0.py](lzero/agent/config/muzero/gym_cartpole_v0.py)
- [lzero/agent/mcts_tictactoe.py](lzero/agent/mcts_tictactoe.py)
- [lzero/agent/mcts_tictactoe_zh.py](lzero/agent/mcts_tictactoe_zh.py)
- [lzero/envs/tests/test_ding_env_wrapper.py](lzero/envs/tests/test_ding_env_wrapper.py)
- [lzero/mcts/ptree/ptree_az.py](lzero/mcts/ptree/ptree_az.py)
- [zoo/board_games/alphabeta_pruning_bot.py](zoo/board_games/alphabeta_pruning_bot.py)
- [zoo/board_games/chess/envs/chess_env.py](zoo/board_games/chess/envs/chess_env.py)
- [zoo/board_games/connect4/config/connect4_alphazero_bot_mode_config.py](zoo/board_games/connect4/config/connect4_alphazero_bot_mode_config.py)
- [zoo/board_games/connect4/config/connect4_muzero_bot_mode_config.py](zoo/board_games/connect4/config/connect4_muzero_bot_mode_config.py)
- [zoo/board_games/connect4/config/connect4_muzero_sp_mode_config.py](zoo/board_games/connect4/config/connect4_muzero_sp_mode_config.py)
- [zoo/board_games/connect4/envs/connect4_env.py](zoo/board_games/connect4/envs/connect4_env.py)
- [zoo/board_games/connect4/envs/test_bots.py](zoo/board_games/connect4/envs/test_bots.py)
- [zoo/board_games/go/envs/go_env.py](zoo/board_games/go/envs/go_env.py)
- [zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py](zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py)
- [zoo/board_games/gomoku/config/gomoku_alphazero_sp_mode_config.py](zoo/board_games/gomoku/config/gomoku_alphazero_sp_mode_config.py)
- [zoo/board_games/gomoku/envs/gomoku_env.py](zoo/board_games/gomoku/envs/gomoku_env.py)
- [zoo/board_games/gomoku/envs/test_gomoku_mcts_bot.py](zoo/board_games/gomoku/envs/test_gomoku_mcts_bot.py)
- [zoo/board_games/mcts_bot.py](zoo/board_games/mcts_bot.py)
- [zoo/board_games/tictactoe/config/tictactoe_alphazero_bot_mode_config.py](zoo/board_games/tictactoe/config/tictactoe_alphazero_bot_mode_config.py)
- [zoo/board_games/tictactoe/config/tictactoe_alphazero_sp_mode_config.py](zoo/board_games/tictactoe/config/tictactoe_alphazero_sp_mode_config.py)
- [zoo/board_games/tictactoe/envs/test_tictactoe_rule_bot_v0.py](zoo/board_games/tictactoe/envs/test_tictactoe_rule_bot_v0.py)
- [zoo/board_games/tictactoe/envs/tictactoe_env.py](zoo/board_games/tictactoe/envs/tictactoe_env.py)
- [zoo/game_2048/entry/2048_bot_eval.py](zoo/game_2048/entry/2048_bot_eval.py)
- [zoo/game_2048/envs/game_2048_env.py](zoo/game_2048/envs/game_2048_env.py)
- [zoo/game_2048/envs/test_game_2048_env.py](zoo/game_2048/envs/test_game_2048_env.py)

</details>



## Purpose and Scope

This page documents the board game environments supported by LightZero. Board games serve as fundamental testbeds for MCTS+RL algorithms due to their well-defined rules, perfect or near-perfect information structure, and strategic depth. These environments are particularly suitable for AlphaZero and MuZero algorithms.

For information about other game environments such as Atari and classic control tasks, see [Atari Games](4.2) and [Classic Control and Box2D](4.3).

## Overview

Board games in LightZero are discrete action space environments that fall into two main categories:

1.  **Perfect Information Games**: Games where all players have complete knowledge of the game state (TicTacToe, Gomoku, Connect4, Chess, Go).
2.  **Stochastic Games**: Games with chance elements that introduce uncertainty (2048).

These environments are critical for validating MCTS+RL algorithms because they provide clear win/loss/draw outcomes, support self-play training, and offer varying complexity levels.

Sources: [zoo/board_games/tictactoe/envs/tictactoe_env.py:40-69](), [zoo/board_games/connect4/envs/connect4_env.py:1-29](), [zoo/game_2048/envs/game_2048_env.py:22-87]()

## Supported Board Games

### Game Catalog

| Game | Action Space Size | Board Size | Status | Key Characteristics |
| :--- | :--- | :--- | :--- | :--- |
| TicTacToe | 9 | 3×3 | ✔ Complete | Simple rules, perfect information, deterministic. [zoo/board_games/tictactoe/envs/tictactoe_env.py:88-90]() |
| Gomoku | 36-225 | 6x6 to 15x15 | ✔ Complete | Five-in-a-row, perfect information, larger search space. [zoo/board_games/gomoku/envs/gomoku_env.py:62-153]() |
| Connect4 | 7 | 7×6 | ✔ Complete | Gravity-based, vertical stacking. [zoo/board_games/connect4/envs/connect4_env.py:4-6]() |
| Chess | ~4672 | 8×8 | 🔒 WIP | Complex rules, deep strategy. [zoo/board_games/chess/envs/chess_env.py:1-10]() |
| Go | 361 | 19×19 | 🔒 WIP | Extremely large search space, territory control. [zoo/board_games/go/envs/go_env.py:1-10]() |
| 2048 | 4 | 4×4 | ✔ Complete | Stochastic tile spawning, single-player puzzle. [zoo/game_2048/envs/game_2048_env.py:38-58]() |

### Code Entity Mapping

The following diagram bridges the natural language game names to their specific environment classes and configuration entry points.

**Game Environment Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TTT["TicTacToe"]
        GMK["Gomoku"]
        C4["Connect4"]
        G2048["2048"]
    end

    subgraph "Code Entity Space (zoo/board_games/)"
        TicTacToeEnv["TicTacToeEnv<br/>(tictactoe_env.py)"]
        GomokuEnv["GomokuEnv<br/>(gomoku_env.py)"]
        Connect4Env["Connect4Env<br/>(connect4_env.py)"]
        Game2048Env["Game2048Env<br/>(game_2048_env.py)"]
        
        AZ_Entry["train_alphazero<br/>(lzero.entry)"]
        MZ_Entry["train_muzero<br/>(lzero.entry)"]
    end

    TTT --> TicTacToeEnv
    GMK --> GomokuEnv
    C4 --> Connect4Env
    G2048 --> Game2048Env

    TicTacToeEnv -.-> AZ_Entry
    GomokuEnv -.-> AZ_Entry
    Connect4Env -.-> MZ_Entry
    Game2048Env -.-> MZ_Entry
```
Sources: [zoo/board_games/tictactoe/envs/tictactoe_env.py:40-40](), [zoo/board_games/gomoku/envs/gomoku_env.py:47-47](), [zoo/board_games/connect4/envs/connect4_env.py:51-51](), [zoo/game_2048/envs/game_2048_env.py:22-22]()

## Game Modes

Board game environments in LightZero support two primary interaction modes:

### Self-Play Mode (`self_play_mode`)
Used primarily for AlphaZero and MuZero training where the agent plays against itself.
*   **Perspective**: Rewards are alternating (1 for win, -1 for loss) based on the current player. [lzero/mcts/ptree/ptree_az.py:78-100]()
*   **Player Indicator**: The `to_play` field in the observation indicates which player's turn it is (1 or 2). [zoo/board_games/connect4/envs/connect4_env.py:23-23]()

### Play-with-Bot Mode (`play_with_bot_mode`)
The agent plays against a pre-defined bot. This is useful for evaluation and stable data collection.
*   **Bot Types**: Includes `AlphaBetaPruningBot`, `GomokuRuleBotV1`, and `Connect4RuleBot`. [zoo/board_games/gomoku/envs/gomoku_env.py:154-161](), [zoo/board_games/connect4/envs/connect4_env.py:46-47]()
*   **Configuration**: Set via `battle_mode='play_with_bot_mode'` and `bot_action_type`. [zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py:23-24]()

## Environment Implementation Details

### Observation Space
Most board games use a multi-channel image-like representation (C, H, W). For example, in TicTacToe/Gomoku:
*   **Channel 0**: Current player's pieces.
*   **Channel 1**: Opponent's pieces.
*   **Channel 2**: Empty positions or player indicator. [zoo/board_games/tictactoe/envs/tictactoe_env.py:154-162]()

### Action Masking
To prevent the agent from choosing illegal moves (e.g., placing a piece on an occupied square), environments provide a `legal_actions` property and an `action_mask`.
*   **Cython Optimization**: Gomoku and TicTacToe use Cython-accelerated functions `legal_actions_cython` and `get_done_winner_cython` for performance. [zoo/board_games/gomoku/envs/gomoku_env.py:20-21](), [zoo/board_games/tictactoe/envs/tictactoe_env.py:15-16]()

**Data Flow: Action Selection and Environment Step**
```mermaid
sequenceDiagram
    participant P as Policy (AlphaZero/MuZero)
    participant M as MCTS (ptree/ctree)
    participant E as Environment (e.g., TicTacToeEnv)
    
    E->>P: observation (with action_mask)
    P->>M: root_latent_state & action_mask
    loop num_simulations
        M->>M: selection (UCB)
        M->>M: expansion & evaluation
        M->>M: backpropagation
    end
    M->>P: visit_counts (pi)
    P->>E: step(action)
    E->>E: _get_done_winner_func_lru
    E->>P: reward, done, next_observation
```
Sources: [lzero/mcts/ptree/ptree_az.py:154-180](), [zoo/board_games/tictactoe/envs/tictactoe_env.py:133-135]()

## Specific Game Characteristics

### Gomoku
*   **Variable Board Size**: Configurable via `board_size` (default is 15, often trained on 6x6 or 9x9 for speed). [zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py:6]()
*   **Strong Bots**: Supports `v1` rule-based bot which is stronger than `v0`. [zoo/board_games/gomoku/envs/gomoku_env.py:81-81]()

### Connect4
*   **Action Space**: 7 columns. [zoo/board_games/connect4/envs/connect4_env.py:24-25]()
*   **Bots**: Includes `MCTSBot` (high performance) and `RuleBot`. [zoo/board_games/connect4/envs/connect4_env.py:10-13]()
*   **Observation**: Shape (3, 6, 7). [zoo/board_games/connect4/envs/connect4_env.py:16-18]()

### 2048
*   **Observation**: One-hot encoded board of shape (4, 4, 16) by default. [zoo/game_2048/envs/game_2048_env.py:41-44]()
*   **Reward Types**: `raw` score or `merged_tiles_plus_log_max_tile_num`. [zoo/game_2048/envs/game_2048_env.py:59-69]()
*   **Chance Nodes**: Models the stochastic appearance of 2 or 4 tiles. [zoo/game_2048/envs/game_2048_env.py:119-120]()

## Configuration Examples

### AlphaZero TicTacToe (Bot Mode)
The configuration defines the model architecture (ResNet blocks), MCTS simulation count, and the bot mode settings.
[zoo/board_games/tictactoe/config/tictactoe_alphazero_bot_mode_config.py:20-74]()

### MuZero Connect4 (Self-Play)
Defines the `game_segment_length` and `td_steps` which are typically set to the maximum possible moves (6*7=42) to ensure the value target reflects the final game outcome.
[zoo/board_games/connect4/config/connect4_muzero_sp_mode_config.py:42-54]()

Sources:
*   [zoo/board_games/tictactoe/envs/tictactoe_env.py:1-135]()
*   [zoo/board_games/gomoku/envs/gomoku_env.py:1-161]()
*   [zoo/board_games/connect4/envs/connect4_env.py:1-125]()
*   [zoo/game_2048/envs/game_2048_env.py:1-120]()
*   [lzero/mcts/ptree/ptree_az.py:1-180]()
*   [zoo/board_games/gomoku/config/gomoku_alphazero_bot_mode_config.py:1-100]()
*   [zoo/board_games/connect4/config/connect4_muzero_sp_mode_config.py:1-82]()

---

# Page: Atari Games

# Atari Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [lzero/entry/train_unizero_with_loss_landscape.py](lzero/entry/train_unizero_with_loss_landscape.py)
- [lzero/mcts/tests/cprofile_mcts_ptree.py](lzero/mcts/tests/cprofile_mcts_ptree.py)
- [lzero/mcts/utils.py](lzero/mcts/utils.py)
- [lzero/policy/random_policy.py](lzero/policy/random_policy.py)
- [lzero/policy/tests/test_utils.py](lzero/policy/tests/test_utils.py)
- [zoo/atari/compute_normalized_mean_and_median_atari100k.py](zoo/atari/compute_normalized_mean_and_median_atari100k.py)
- [zoo/atari/config/atari_efficientzero_config.py](zoo/atari/config/atari_efficientzero_config.py)
- [zoo/atari/config/atari_env_action_space_map.py](zoo/atari/config/atari_env_action_space_map.py)
- [zoo/atari/config/atari_gumbel_muzero_config.py](zoo/atari/config/atari_gumbel_muzero_config.py)
- [zoo/atari/config/atari_muzero_config.py](zoo/atari/config/atari_muzero_config.py)
- [zoo/atari/config/atari_rezero_ez_config.py](zoo/atari/config/atari_rezero_ez_config.py)
- [zoo/atari/config/atari_rezero_mz_config.py](zoo/atari/config/atari_rezero_mz_config.py)
- [zoo/atari/config/atari_sampled_efficientzero_config.py](zoo/atari/config/atari_sampled_efficientzero_config.py)
- [zoo/atari/config/atari_stochastic_muzero_config.py](zoo/atari/config/atari_stochastic_muzero_config.py)
- [zoo/atari/config/atari_unizero_segment_config.py](zoo/atari/config/atari_unizero_segment_config.py)
- [zoo/atari/envs/atari_lightzero_env.py](zoo/atari/envs/atari_lightzero_env.py)
- [zoo/atari/read_atari_results_from_txt.py](zoo/atari/read_atari_results_from_txt.py)
- [zoo/atari/tests/test_atari_lightzero_env.py](zoo/atari/tests/test_atari_lightzero_env.py)
- [zoo/atari/tests/test_atari_lightzero_env_visualization.py](zoo/atari/tests/test_atari_lightzero_env_visualization.py)
- [zoo/atari/tests/test_atari_sampled_efficientzero_config.py](zoo/atari/tests/test_atari_sampled_efficientzero_config.py)
- [zoo/dmc2gym/envs/dmc2gym_lightzero_env.py](zoo/dmc2gym/envs/dmc2gym_lightzero_env.py)

</details>



## Overview

The Atari environment integration provides support for 57 Atari 2600 games as standard benchmarks for MCTS+RL algorithms. The implementation handles high-dimensional image observations (typically 64x64 or 96x96 grayscale frames) with frame stacking for temporal context. Supported algorithms include MuZero, EfficientZero, Sampled EfficientZero, Gumbel MuZero, Stochastic MuZero, UniZero, and ReZero.

The core environment wrapper is `AtariEnvLightZero`, which interfaces with `ale-py` and Gymnasium Atari environments, providing standardized preprocessing and observation formatting for LightZero's policy implementations.

Sources: [zoo/atari/envs/atari_lightzero_env.py:16-26](), [zoo/atari/config/atari_muzero_config.py:4-5](), [zoo/atari/config/atari_unizero_segment_config.py:132-137]()

## Environment Wrapper Implementation

### AtariEnvLightZero Class Structure

The `AtariEnvLightZero` class in [zoo/atari/envs/atari_lightzero_env.py:17]() wraps the Atari environments. It provides the necessary interfaces to interact with the environment, including `reset`, `step`, `seed`, and `close`.

**Observation Processing Pipeline:**
The environment utilizes `wrap_lightzero` from `zoo.atari.envs.atari_wrappers` to apply standard Atari preprocessing [zoo/atari/envs/atari_lightzero_env.py:13]().

```mermaid
graph LR
    RawFrame["Raw Atari Frame<br/>210x160x3"] --> Wrap["wrap_lightzero<br/>(atari_wrappers.py)"]
    Wrap --> Warp["WarpFrame<br/>Resizes to 64x64/96x96"]
    Warp --> Gray["Grayscale<br/>if gray_scale=True"]
    Gray --> Scale["ScaledFloatFrame<br/>Normalize to [0,1]"]
    Scale --> Stack["FrameStack<br/>Concatenate N frames"]
    Stack --> Output["AtariEnvLightZero Output<br/>Dict Observation"]
```

**Key Components and Attributes:**
- `reset()`: Creates the wrapped environment using `wrap_lightzero` [zoo/atari/envs/atari_lightzero_env.py:117](). It defines the `observation_space` as a `gym.spaces.Dict` containing `observation`, `action_mask`, `to_play`, and `timestep` [zoo/atari/envs/atari_lightzero_env.py:127-140]().
- `step(action)`: Executes the action and returns a `BaseEnvTimestep` [zoo/atari/envs/atari_lightzero_env.py:165-180]().
- `config`: Default settings include `frame_skip=4`, `episode_life=True`, and `clip_rewards=True` [zoo/atari/envs/atari_lightzero_env.py:57-61]().

**Configuration Parameters:**
| Parameter | Default | Description |
|-----------|---------|-------------|
| `env_id` | 'PongNoFrameskip-v4' | Any Atari game specified in `atari_env_action_space_map` [zoo/atari/config/atari_muzero_config.py:4-5]() |
| `observation_shape` | (4, 96, 96) | Final shape after preprocessing and stacking [zoo/atari/envs/atari_lightzero_env.py:39]() |
| `frame_stack_num` | 1 (env) / 4 (policy) | Number of consecutive frames to stack [zoo/atari/envs/atari_lightzero_env.py:55]() |
| `full_action_space`| False | Use full 18 actions if True [zoo/atari/envs/atari_lightzero_env.py:29]() |
| `warp_frame` | True | Crop and resize frames [zoo/atari/envs/atari_lightzero_env.py:68]() |

Sources: [zoo/atari/envs/atari_lightzero_env.py:27-78](), [zoo/atari/envs/atari_lightzero_env.py:115-149]()

## Data Flow and Component Integration

### Training Pipeline Architecture

The Atari training pipeline bridges the high-level policy logic with the low-level environment interactions.

```mermaid
graph TB
    subgraph "Data Generation (Collector)"
        Env["AtariEnvLightZero"]
        PolicyColl["Policy._forward_collect"]
        MCTS["MCTSCtree/Ptree"]
        Env --> PolicyColl
        PolicyColl --> MCTS
    end
    
    subgraph "Data Preparation (Buffer)"
        GameSegment["GameSegment"]
        GameBuffer["MuZeroGameBuffer"]
        MCTS --> GameSegment
        GameSegment --> GameBuffer
    end
    
    subgraph "Learning (Learner)"
        Batch["_make_batch"]
        PolicyLearn["Policy._forward_learn"]
        Model["MuZeroModel/EfficientZeroModel"]
        GameBuffer --> Batch
        Batch --> PolicyLearn
        PolicyLearn --> Model
    end

    Model -- "Updates Weights" --> PolicyColl
```

**Data Flow Stages:**

1. **Observation Preparation:** Observations are reshaped in `prepare_observation` [lzero/mcts/utils.py:81](). For Atari (`model_type='conv'`), it converts `[B, S, C, W, H]` to `[B, S x C, W, H]` [lzero/mcts/utils.py:110-111]().
2. **Action Selection:** During collection, `_forward_collect` performs initial inference [lzero/policy/random_policy.py:126]() and uses MCTS to select actions based on visit counts.
3. **Training Batch:** The learner samples sequences from the buffer. In `atari_efficientzero_config.py`, `num_unroll_steps` is typically 5 [zoo/atari/config/atari_efficientzero_config.py:19]().

Sources: [lzero/mcts/utils.py:81-120](), [lzero/policy/random_policy.py:121-134](), [zoo/atari/config/atari_muzero_config.py:65-71]()

## Configuration System

### Configuration Structure

Atari configurations utilize `EasyDict` to define environment and policy parameters. The system distinguishes between `main_config` (parameters) and `create_config` (class registrations).

**Critical Parameters for Atari:**
- **Downsampling**: `model.downsample=True` is used for Atari to handle image inputs efficiently [zoo/atari/config/atari_muzero_config.py:56]().
- **Self-Supervised Learning**: `self_supervised_learning_loss=True` is enabled by default in EfficientZero/MuZero Atari configs to improve representation learning [zoo/atari/config/atari_efficientzero_config.py:45]().
- **Support Ranges**: Reward and value supports are discretized, e.g., `(-50., 51., 1.)` [zoo/atari/config/atari_efficientzero_config.py:48-49]().

**Sample Configuration (MuZero):**
Sources: [zoo/atari/config/atari_muzero_config.py:31-101]()

### Entry Points and Visualization

Training is initiated via entry points like `train_muzero` [zoo/atari/config/atari_muzero_config.py:105](). For UniZero, a segment-based training approach is used [zoo/atari/config/atari_unizero_segment_config.py:123-126]().

**Visualization:**
LightZero supports rendering Atari games during evaluation.
- `render_mode_human = True` enables real-time display [zoo/atari/tests/test_atari_lightzero_env_visualization.py:28]().
- `save_video = True` allows saving gameplay videos using `RecordVideo` wrappers [zoo/atari/tests/test_atari_lightzero_env_visualization.py:29]().

Sources: [zoo/atari/tests/test_atari_lightzero_env_visualization.py:24-41]()

## Supported Games

The action space for Atari games is managed via a central map.

| Game | Env ID | Actions |
| :--- | :--- | :--- |
| Pong | `PongNoFrameskip-v4` | 6 |
| Breakout | `BreakoutNoFrameskip-v4` | 4 |
| Seaquest | `SeaquestNoFrameskip-v4` | 18 |

Sources: [zoo/atari/config/atari_env_action_space_map.py:1-5](), [zoo/atari/config/atari_muzero_config.py:4-5]()

## Result Analysis

LightZero includes utilities to parse training logs and compute benchmark metrics.
- `parse_eval_return_mean`: Extracts performance data from `evaluator_logger.txt` [zoo/atari/read_atari_results_from_txt.py:3]().
- `get_eval_means_for_games`: Aggregates results across multiple Atari game directories [zoo/atari/read_atari_results_from_txt.py:81]().

Sources: [zoo/atari/read_atari_results_from_txt.py:1-111]()

---

# Page: Classic Control and Box2D

# Classic Control and Box2D

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py](zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py)
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py](zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py)
- [zoo/box2d/lunarlander/envs/lunarlander_cont_disc_env.py](zoo/box2d/lunarlander/envs/lunarlander_cont_disc_env.py)
- [zoo/box2d/lunarlander/envs/lunarlander_env.py](zoo/box2d/lunarlander/envs/lunarlander_env.py)
- [zoo/bsuite/envs/bsuite_lightzero_env.py](zoo/bsuite/envs/bsuite_lightzero_env.py)
- [zoo/classic_control/cartpole/config/cartpole_efficientzero_config.py](zoo/classic_control/cartpole/config/cartpole_efficientzero_config.py)
- [zoo/classic_control/cartpole/config/cartpole_muzero_config.py](zoo/classic_control/cartpole/config/cartpole_muzero_config.py)
- [zoo/classic_control/cartpole/config/cartpole_sampled_efficientzero_config.py](zoo/classic_control/cartpole/config/cartpole_sampled_efficientzero_config.py)
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py](zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py)
- [zoo/classic_control/mountain_car/config/mountain_car_muzero_config.py](zoo/classic_control/mountain_car/config/mountain_car_muzero_config.py)
- [zoo/classic_control/mountain_car/entry/mountain_car_eval.py](zoo/classic_control/mountain_car/entry/mountain_car_eval.py)
- [zoo/classic_control/mountain_car/envs/mtcar_lightzero_env.py](zoo/classic_control/mountain_car/envs/mtcar_lightzero_env.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_disc_efficientzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_disc_efficientzero_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_disc_muzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_disc_muzero_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_disc_sampled_efficientzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_disc_sampled_efficientzero_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_sampled_efficientzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_sampled_efficientzero_config.py)
- [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py](zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py)
- [zoo/minigrid/envs/minigrid_lightzero_env.py](zoo/minigrid/envs/minigrid_lightzero_env.py)
- [zoo/mujoco/envs/mujoco_disc_lightzero_env.py](zoo/mujoco/envs/mujoco_disc_lightzero_env.py)
- [zoo/mujoco/envs/mujoco_lightzero_env.py](zoo/mujoco/envs/mujoco_lightzero_env.py)

</details>



This page documents Classic Control (CartPole, Pendulum, MountainCar) and Box2D (LunarLander, BipedalWalker) environment implementations in LightZero. These environments are Gymnasium wrappers that implement the `BaseEnv` interface for compatibility with LightZero's MCTS+RL algorithms.

For Atari environments, see page 4.2. For MuJoCo, DeepMind Control, and other environments, see page 4.5.

## Environment Overview

Classic Control and Box2D environments wrap Gymnasium environments to provide standardized observations, actions, and rewards compatible with LightZero's data collection and training pipeline. The implementations support both discrete and continuous action spaces, with manual discretization available for continuous spaces.

### Environment Class Hierarchy

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>(ding.envs)"]
    CartPoleEnv["CartPoleEnv<br/>cartpole_lightzero_env.py"]
    PendulumEnv["PendulumEnv<br/>pendulum_lightzero_env.py"]
    MountainCarEnv["MountainCarEnv<br/>mtcar_lightzero_env.py"]
    LunarLanderEnv["LunarLanderEnv<br/>lunarlander_env.py"]
    BipedalWalkerEnv["BipedalWalkerEnv<br/>bipedalwalker_env.py"]
    LunarLanderDiscEnv["LunarLanderDiscEnv<br/>lunarlander_cont_disc_env.py"]
    BipedalWalkerDiscEnv["BipedalWalkerDiscEnv<br/>bipedalwalker_cont_disc_env.py"]
    
    BaseEnv --> CartPoleEnv
    BaseEnv --> MountainCarEnv
    CartPoleEnv --> PendulumEnv
    CartPoleEnv --> LunarLanderEnv
    CartPoleEnv --> BipedalWalkerEnv
    LunarLanderEnv --> LunarLanderDiscEnv
    BipedalWalkerEnv --> BipedalWalkerDiscEnv
    
    ENV_REGISTRY["ENV_REGISTRY<br/>(ding.utils)"]
    ENV_REGISTRY -.->|"'cartpole_lightzero'"| CartPoleEnv
    ENV_REGISTRY -.->|"'pendulum_lightzero'"| PendulumEnv
    ENV_REGISTRY -.->|"'mountain_car_lightzero'"| MountainCarEnv
    ENV_REGISTRY -.->|"'lunarlander'"| LunarLanderEnv
    ENV_REGISTRY -.->|"'bipedalwalker'"| BipedalWalkerEnv
    ENV_REGISTRY -.->|"'lunarlander_cont_disc'"| LunarLanderDiscEnv
    ENV_REGISTRY -.->|"'bipedalwalker_cont_disc'"| BipedalWalkerDiscEnv
```

Sources:
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:19-20]()
- [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py:16-17]()
- [zoo/classic_control/mountain_car/envs/mtcar_lightzero_env.py:9-10]()
- [zoo/box2d/lunarlander/envs/lunarlander_env.py:18-19]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:17-18]()
- [zoo/box2d/lunarlander/envs/lunarlander_cont_disc_env.py:19-20]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:17-18]()

## Classic Control Environments

Classic Control environments represent fundamental control problems with simplified dynamics, making them ideal for testing basic RL algorithms.

### CartPole Environment

The `CartPoleEnv` class wraps Gymnasium's CartPole-v0/v1 environments. The agent controls a cart to balance a pole by moving left or right.

**CartPoleEnv Class Structure**

```mermaid
classDiagram
    class BaseEnv {
        <<interface>>
        +reset() Dict
        +step(action) BaseEnvTimestep
        +close() void
        +seed(seed, dynamic_seed) void
        +observation_space
        +action_space
        +reward_space
    }
    
    class CartPoleEnv {
        -_cfg: dict
        -_env: gym.Env
        -_init_flag: bool
        -_enable_chance: bool
        -_save_replay_gif: bool
        -_frames: list
        -_timestep: int
        +reset() Dict
        +step(action) BaseEnvTimestep
        +close() void
        +seed(seed, dynamic_seed) void
        +save_gif_replay() void
        +display_frames_as_gif(frames, path) void
        +random_action() np.ndarray
    }
    
    BaseEnv <|-- CartPoleEnv
```

Sources:
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:20-26]()
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:48-156]()

**Spaces Configuration**

| Space | Type | Dimensions | Description |
|-------|------|------------|-------------|
| Observation | Box | (4,) | [cart_pos, cart_vel, pole_angle, pole_vel] |
| Action | Discrete | 2 | {0: left, 1: right} |
| Reward | Box | (1,) | [0.0, 1.0] per step |

**Stochastic MuZero Support**

The `enable_chance` configuration enables artificial stochasticity for testing Stochastic MuZero. When enabled, one of the first 3 observation values is randomly multiplied by 2, with the chance outcome recorded in `obs['chance']`.

Sources:
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:31-35]()
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:63-70]()
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:101-104]()

### Pendulum Environment

The `PendulumEnv` class wraps Gymnasium's Pendulum-v0/v1. The agent applies torque to swing up and balance an inverted pendulum. Supports both continuous and discretized action spaces.

**PendulumEnv Class Structure**

```mermaid
classDiagram
    class CartPoleEnv {
        +reset() Dict
        +step(action) BaseEnvTimestep
        +close() void
        +seed(seed, dynamic_seed) void
    }
    
    class PendulumEnv {
        -_cfg: dict
        -_env: gym.Env
        -_continuous: bool
        -_act_scale: bool
        -discrete_action_num: int
        +reset() Dict
        +step(action) BaseEnvTimestep
        +random_action() np.ndarray
    }
    
    CartPoleEnv <|-- PendulumEnv
```

Sources:
- [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py:17-23]()
- [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py:41-155]()

**Spaces Configuration**

| Space | Type | Continuous Mode | Discrete Mode |
|-------|------|-----------------|---------------|
| Observation | Box | (3,) [cos(θ), sin(θ), θ_dot] | Same |
| Action | Box/Discrete | Box(-2.0, 2.0, shape=(1,)) | Discrete(11) |
| Reward | Box | (-π²-0.1×8²-0.001×2², 0.0) | Same |

**Action Space Handling**

In discrete mode, actions are linearly interpolated:
```python
# [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py:134-134]
action = (action / (self.discrete_action_num - 1)) * 2 - 1
```
This maps discrete actions {0, 1, ..., 10} to continuous range [-1, 1], then scaled to [-2, 2] via `affine_transform` if `act_scale=True`.

Sources:
- [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py:31-39]()
- [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py:55-66]()
- [zoo/classic_control/pendulum/envs/pendulum_lightzero_env.py:130-137]()

### Mountain Car Environment

The `MountainCarEnv` implements the deterministic MDP where an underpowered car must climb a steep hill by building momentum.

**Spaces Configuration**

| Space | Type | Dimensions | Description |
|-------|------|------------|-------------|
| Observation | Box | (2,) | [position, velocity] |
| Action | Discrete | 3 | {0: left, 1: neutral, 2: right} |
| Reward | Box | (1,) | [-1.0, 0.0] per step |

Sources:
- [zoo/classic_control/mountain_car/envs/mtcar_lightzero_env.py:30-34]()

## Box2D Environments

Box2D environments provide more complex physics-based simulations with continuous control challenges. LightZero implements both continuous and discretized versions of these environments.

### LunarLander Environment

The `LunarLanderEnv` and `LunarLanderDiscEnv` classes wrap Gymnasium's LunarLander environments. The agent controls a lander to safely land on a pad using thrusters.

**LunarLander Class Hierarchy**

```mermaid
classDiagram
    class CartPoleEnv {
        +reset() Dict
        +step(action) BaseEnvTimestep
    }
    
    class LunarLanderEnv {
        -_cfg: dict
        -_env_id: str
        -_act_scale: bool
        +reset() Dict
        +step(action) BaseEnvTimestep
    }
    
    class LunarLanderDiscEnv {
        -disc_to_cont: list
        -m: int
        -n: int
        -K: int
        +reset() Dict
        +step(action) BaseEnvTimestep
    }
    
    CartPoleEnv <|-- LunarLanderEnv
    LunarLanderEnv <|-- LunarLanderDiscEnv
```

Sources:
- [zoo/box2d/lunarlander/envs/lunarlander_env.py:19-24]()
- [zoo/box2d/lunarlander/envs/lunarlander_cont_disc_env.py:20-26]()

**Environment Variants**

| Environment | env_id | Observation | Action Space |
|-------------|--------|-------------|--------------|
| LunarLanderEnv (discrete) | LunarLander-v2 | Box(8,) | Discrete(4) |
| LunarLanderEnv (continuous) | LunarLanderContinuous-v2 | Box(8,) | Box(2,) |
| LunarLanderDiscEnv | LunarLanderContinuous-v2 | Box(8,) | Discrete(n²) |

**Action Discretization in LunarLanderDiscEnv**

The discretization creates a Cartesian product of bins across action dimensions:
- `m = 2` (action dimensions)
- `n = each_dim_disc_size` (bins per dimension, default 4)
- `K = n^m = 16` total discrete actions

Mapping from discrete to continuous:
```python
# [zoo/box2d/lunarlander/envs/lunarlander_cont_disc_env.py:147-147]
action = [-1 + 2 / self.n * k for k in self.disc_to_cont[int(action)]]
```

Sources:
- [zoo/box2d/lunarlander/envs/lunarlander_env.py:26-42]()
- [zoo/box2d/lunarlander/envs/lunarlander_cont_disc_env.py:40-57]()
- [zoo/box2d/lunarlander/envs/lunarlander_cont_disc_env.py:123-129]()

### BipedalWalker Environment

The `BipedalWalkerEnv` and `BipedalWalkerDiscEnv` classes wrap Gymnasium's BipedalWalker environments. The agent controls a bipedal robot to walk forward across terrain.

**Environment Variants**

| Environment | env_type | Observation | Action Space |
|-------------|----------|-------------|--------------|
| BipedalWalkerEnv | 'normal' | Box(24,) | Box(4,) range [-1, 1] |
| BipedalWalkerEnv | 'hardcore' | Box(24,) | Box(4,) range [-1, 1] |
| BipedalWalkerDiscEnv | 'hardcore' | Box(24,) | Discrete(n^4) |

**Reward Clipping**: `rew_clip=True` (default) clips rewards to [-10, +inf] to prevent large negative rewards from dominating training.

**Action Discretization in BipedalWalkerDiscEnv**

Similar to LunarLander:
- `m = 4` (action dimensions: 2 legs × 2 joints)
- `n = each_dim_disc_size` (default 4)
- `K = n^m = 256` total discrete actions

Sources:
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:25-45]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:86-89]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:38-57]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:114-121]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:139-147]()

## Environment Integration with LightZero

Classic Control and Box2D environments integrate with LightZero through `ENV_REGISTRY` and the `BaseEnv` interface.

**Environment Creation Flow**

```mermaid
graph TB
    create_config["create_config dict<br/>env.type='cartpole_lightzero'<br/>env.import_names"]
    main_config["main_config dict<br/>env.env_id='CartPole-v0'<br/>env.collector_env_num=8"]
    
    train_muzero["train_muzero()<br/>lzero/entry/train_muzero.py"]
    
    ENV_REGISTRY["ENV_REGISTRY.build()<br/>ding.utils"]
    
    CartPoleEnv["CartPoleEnv instance<br/>with config"]
    
    create_config --> train_muzero
    main_config --> train_muzero
    train_muzero --> ENV_REGISTRY
    ENV_REGISTRY --> CartPoleEnv
```

Sources:
- [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:18-78]()

### Observation Dictionary Format

All environments return observations as dictionaries with standardized keys:

```python
# [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:97-97]
obs = {'observation': obs, 'action_mask': action_mask, 'to_play': -1, 'timestep': self._timestep}
```

**BaseEnvTimestep Return Format**

The `step()` method returns a `BaseEnvTimestep` object:
- `obs`: observation dictionary (as above)
- `rew`: np.ndarray reward value
- `done`: bool indicating episode termination
- `info`: dict with metadata (e.g., `'eval_episode_return'` on episode end)

Sources:
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:156-156]()
- [zoo/box2d/lunarlander/envs/lunarlander_env.py:169-169]()

## Visualization and Debugging

All environments support saving replays as GIF files for visualization and debugging purposes.

### GIF Recording Process

1. During environment initialization, configure `save_replay_gif=True` and provide a `replay_path_gif`
2. The environment stores rendered frames during each episode
3. When an episode ends, frames are compiled into a GIF animation

```python
# [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:139-142]
if done:
    info['eval_episode_return'] = self._eval_episode_return
    if self._save_replay_gif:
        self.save_gif_replay()
```

Sources:
- [zoo/classic_control/cartpole/envs/cartpole_lightzero_env.py:158-172]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:154-166]()

## Conclusion

The Classic Control and Box2D environments in LightZero provide a range of challenges from simple discrete control problems to complex continuous control tasks. These environments share a common interface structure that makes them easy to use with various LightZero algorithms. The environments also offer flexibility in action space representation (continuous or discretized) and support for visualization to aid debugging and analysis.

---

# Page: Text-Based Games (Jericho)

# Text-Based Games (Jericho)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zoo/jericho/__init__.py](zoo/jericho/__init__.py)
- [zoo/jericho/configs/jericho_ppo_config.py](zoo/jericho/configs/jericho_ppo_config.py)
- [zoo/jericho/configs/jericho_unizero_config.py](zoo/jericho/configs/jericho_unizero_config.py)
- [zoo/jericho/configs/jericho_unizero_ddp_config.py](zoo/jericho/configs/jericho_unizero_ddp_config.py)
- [zoo/jericho/configs/jericho_unizero_segment_config.py](zoo/jericho/configs/jericho_unizero_segment_config.py)
- [zoo/jericho/envs/jericho_env.py](zoo/jericho/envs/jericho_env.py)
- [zoo/jericho/envs/test_jericho_env.py](zoo/jericho/envs/test_jericho_env.py)

</details>



This page documents the integration of text-based games into LightZero using the Jericho environment. Text-based games are interactive fiction where agents navigate game worlds using natural language commands and receive textual observations. These environments present unique challenges: natural language state representation, variable-sized action spaces, partial observability, and long-horizon planning requirements.

## System Architecture

LightZero integrates text-based games through `JerichoEnv`, which wraps the Jericho library's `FrotzEnv` for Z-machine games (.z5 files). The implementation uses transformer-based tokenization to convert text observations into fixed-size token sequences suitable for neural network processing.

**Architecture Overview: JerichoEnv Component Interaction**

```mermaid
graph TB
    subgraph "JerichoEnv Class"
        JerichoEnv["JerichoEnv
        (zoo/jericho/envs/jericho_env.py)"]
        FrotzEnv["FrotzEnv
        (Jericho library)"]
        TokenizerClass["AutoTokenizer
        (HuggingFace transformers)"]
    end
    
    subgraph "Observation Pipeline"
        RawText["Raw text observation
        (str)"]
        ValidActions["get_valid_actions()
        → List[str]"]
        FormattedObs["Formatted observation
        + valid actions"]
        Tokenized["tokenize()
        → input_ids, attention_mask"]
        ObsDict["observation dict:
        {observation, obs_attn_mask, action_mask}"]
    end
    
    subgraph "Action Pipeline"
        ActionIdx["Action index (int)"]
        ActionList["self._action_list
        List[str]"]
        TextCmd["Text command (str)"]
        FrotzStep["FrotzEnv.step()"]
    end
    
    subgraph "UniZero Integration"
        UniZeroPolicy["UniZeroPolicy"]
        WorldModel["WorldModel
        (transformer-based)"]
        MCTSCtree["UniZeroMCTSCtree"]
    end
    
    FrotzEnv --> RawText
    FrotzEnv --> ValidActions
    RawText --> FormattedObs
    ValidActions --> FormattedObs
    FormattedObs --> TokenizerClass
    TokenizerClass --> Tokenized
    Tokenized --> ObsDict
    
    ObsDict --> UniZeroPolicy
    UniZeroPolicy --> WorldModel
    WorldModel --> MCTSCtree
    MCTSCtree --> ActionIdx
    
    ActionIdx --> ActionList
    ActionList --> TextCmd
    TextCmd --> FrotzStep
    FrotzStep --> RawText
```

Sources: [zoo/jericho/envs/jericho_env.py:20-22](), [zoo/jericho/envs/jericho_env.py:106-116](), [zoo/jericho/envs/jericho_env.py:133-145]()

## JerichoEnv Class

`JerichoEnv` (registered as `'jericho'` in `ENV_REGISTRY`) provides the primary interface for text-based games in LightZero. It inherits from `BaseEnv` and wraps Jericho's `FrotzEnv`.

### Class Structure

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `tokenizer` | `AutoTokenizer` (class-level) | Shared tokenizer loaded from `tokenizer_path` |
| `_env` | `FrotzEnv` | Underlying Jericho environment instance |
| `_action_list` | `List[str]` | Current valid actions from `_env.get_valid_actions()` |
| `max_action_num` | `int` | Maximum number of actions (fixed action mask size) |
| `max_seq_len` | `int` | Maximum tokenization sequence length |
| `blocked_actions` | `set` | Actions that do not change observation (optional) |
| `cache_buffer` | `OrderedDict` | LRU cache for valid actions based on world state hash |

Sources: [zoo/jericho/envs/jericho_env.py:43-43](), [zoo/jericho/envs/jericho_env.py:70-132]()

### Performance Optimization: Action Caching

To accelerate environment interactions, `JerichoEnv` implements an optional LRU cache for valid actions. Since calculating valid actions in Jericho can be computationally expensive, the environment hashes the world state and stores the results.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_cache` | Enable/disable action caching | `True` |
| `cache_size` | Maximum number of states to cache | 100,000 |

Sources: [zoo/jericho/envs/jericho_env.py:98-102](), [zoo/jericho/envs/jericho_env.py:146-159]()

### Observation Processing Pipeline

**JerichoEnv.prepare_obs() Flow**

```mermaid
flowchart TD
    InputObs["Input: obs (str)"]
    
    GetValidActions["self._env.get_valid_actions()
    or cache_buffer lookup"]
    
    FilterStuck["Filter blocked_actions
    (if remove_stuck_actions=True)"]
    
    FormatText["Format observation text:
    Location: {location}
    Inventory: {inventory}
    {obs}
    Valid actions: {available_actions}"]
    
    TokenizeStep["JerichoEnv.tokenizer(
    [full_obs],
    truncation=True,
    padding='max_length',
    max_length=max_seq_len)"]
    
    ExtractTokens["Extract:
    - input_ids → observation
    - attention_mask → obs_attn_mask"]
    
    CreateActionMask["Create action_mask:
    [1]*len(available_actions) + [0]*padding"]
    
    OutputDict["Output dict:
    {observation, obs_attn_mask, action_mask,
    to_play, timestep}"]
    
    InputObs --> GetValidActions
    GetValidActions --> FilterStuck
    FilterStuck --> FormatText
    FormatText --> TokenizeStep
    TokenizeStep --> ExtractTokens
    GetValidActions --> CreateActionMask
    ExtractTokens --> OutputDict
    CreateActionMask --> OutputDict
```

Sources: [zoo/jericho/envs/jericho_env.py:133-214]()

The `prepare_obs()` method performs several key steps:
1. Retrieves valid actions via `self._env.get_valid_actions()` or the `cache_buffer`.
2. Optionally filters stuck actions (actions that don't change the observation).
3. Optionally adds location and inventory information.
4. Tokenizes the formatted text using `JerichoEnv.tokenizer`.
5. Creates an action mask indicating which of the `max_action_num` slots are valid actions.

Sources: [zoo/jericho/envs/jericho_env.py:146-192]()

### Action Execution

**JerichoEnv.step() Method**

```mermaid
flowchart LR
    ActionInput["Input: action (int or str)"]
    
    IndexToStr["Convert action index
    to action string:
    action_str = self._action_list[action]"]
    
    FrotzStep["self._env.step(action_str)
    → (observation, reward, done, info)"]
    
    PrepareObs["self.prepare_obs(observation)
    → processed_obs"]
    
    DetectStuck["Detect stuck actions:
    if observation == previous_obs:
    blocked_actions.add(action_str)"]
    
    OutputTimestep["Return BaseEnvTimestep:
    (processed_obs, reward, done, info)"]
    
    ActionInput --> IndexToStr
    IndexToStr --> FrotzStep
    FrotzStep --> DetectStuck
    FrotzStep --> PrepareObs
    PrepareObs --> OutputTimestep
```

The `step()` method:
1. Converts action index to text command via `self._action_list[action]`.
2. Executes the command in `FrotzEnv`.
3. Detects ineffective actions (if `remove_stuck_actions=True`).
4. Tokenizes the new observation.
5. Returns a `BaseEnvTimestep`.

Sources: [zoo/jericho/envs/jericho_env.py:287-369]()

**Error Handling**: If an illegal action index is provided, the method randomly selects a valid action from `self._action_list` or defaults to `'go'` if the action list is empty.

Sources: [zoo/jericho/envs/jericho_env.py:308-324]()

## Supported Games

LightZero provides pre-configured settings for several Z-machine games:

| Game | `action_space_size` | `max_steps` | Path |
|------|---------------------|-------------|------|
| detective.z5 | 12 | 100 | `zoo/jericho/envs/z-machine-games-master/jericho-game-suite/detective.z5` |
| omniquest.z5 | 25 | 100 | `zoo/jericho/envs/z-machine-games-master/jericho-game-suite/omniquest.z5` |
| acorncourt.z5 | 45 | 50 | `zoo/jericho/envs/z-machine-games-master/jericho-game-suite/acorncourt.z5` |
| zork1.z5 | 55 | 500 | `zoo/jericho/envs/z-machine-games-master/jericho-game-suite/zork1.z5` |

These configurations are defined in `env_configurations` dicts within the config files.

Sources: [zoo/jericho/configs/jericho_unizero_config.py:29-34](), [zoo/jericho/configs/jericho_unizero_ddp_config.py:45-50](), [zoo/jericho/configs/jericho_unizero_segment_config.py:11-16]()

## Integration with UniZero

Text-based games in LightZero primarily use the UniZero algorithm, which provides transformer-based world modeling and planning suitable for long-horizon text environments.

### Encoder Options

UniZero supports two encoder configurations for text observations (specified via `encoder_option`):

**Encoder Configuration Table**

| Encoder Option | Model Path | Type | Embedding Dim | Use Case |
|----------------|------------|------|---------------|----------|
| `'legacy'` | `"BAAI/bge-base-en-v1.5"` | BERT-based encoder | 768 | Default, stable training |
| `'qwen'` | `"Qwen/Qwen3-0.6B"` | Qwen language model | 896 | Advanced, larger model |

Sources: [zoo/jericho/configs/jericho_unizero_config.py:62-69](), [zoo/jericho/configs/jericho_unizero_ddp_config.py:24-35]()

### World Model Configuration

The `world_model_cfg` dict configures the transformer-based world model for text games:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `obs_type` | Observation type | `"text"` |
| `max_blocks` | Max unroll steps | `num_unroll_steps` (e.g., 10) |
| `max_tokens` | Max tokens (2 per step: obs+action) | `2 * num_unroll_steps` |
| `context_length` | Inference context length | `2 * infer_context_length` (e.g., 8) |
| `num_layers` | Transformer layers | 2 |
| `num_heads` | Attention heads | 24 |
| `embed_dim` | Embedding dimension | 768 |
| `decode_loss_mode` | Decoder loss mode | `None` or `'after_backbone'` |

Sources: [zoo/jericho/configs/jericho_unizero_config.py:120-139](), [zoo/jericho/configs/jericho_unizero_ddp_config.py:126-145]()

**Note**: Each timestep in the transformer sequence contains 2 tokens: one for the observation and one for the action. This is why `max_tokens = 2 * num_unroll_steps`.

Sources: [zoo/jericho/configs/jericho_unizero_ddp_config.py:133-134]()

## Training Configurations

### Standard Single-GPU Training

**Config**: `zoo/jericho/configs/jericho_unizero_config.py`

This configuration is suitable for single-GPU training. It sets `multi_gpu=False` and uses a standard `batch_size` of 64.

Sources: [zoo/jericho/configs/jericho_unizero_config.py:23-103]()

### Distributed Multi-GPU Training (DDP)

**Config**: `zoo/jericho/configs/jericho_unizero_ddp_config.py`

This configuration uses PyTorch DDP for multi-GPU training, scaling batch size and update frequency with GPU count. It specifically adjusts `accumulation_steps` based on the encoder choice (e.g., 64 for `qwen` to handle memory constraints).

Sources: [zoo/jericho/configs/jericho_unizero_ddp_config.py:19-35](), [zoo/jericho/configs/jericho_unizero_ddp_config.py:109-118]()

### Segment-Based Training

**Config**: `zoo/jericho/configs/jericho_unizero_segment_config.py`

This configuration collects and trains on game segments rather than full episodes, using the `train_unizero_segment` entry point. This is beneficial for long-horizon text games where full episodes may be very lengthy.

| Parameter | Description | Value |
|-----------|-------------|-------|
| `game_segment_length` | Length of each collected segment | 20 |
| `num_segments` | Number of segments to collect per loop | 8 |

Sources: [zoo/jericho/configs/jericho_unizero_segment_config.py:36-38](), [zoo/jericho/configs/jericho_unizero_segment_config.py:172-180]()

## Example Usage

To train a UniZero agent on a text-based game:

```bash
# Standard training
python -u zoo/jericho/configs/jericho_unizero_config.py --env detective.z5 --seed 0

# Segment-based training
python -u zoo/jericho/configs/jericho_unizero_segment_config.py --env zork1.z5 --seed 0
```

To run a PPO baseline on Jericho:

```bash
python -u zoo/jericho/configs/jericho_ppo_config.py
```

Sources: [zoo/jericho/configs/jericho_ppo_config.py:87-100]()

---

# Page: Other Environments

# Other Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements-build.txt](requirements-build.txt)
- [requirements-doc.txt](requirements-doc.txt)
- [requirements-test.txt](requirements-test.txt)
- [zoo/box2d/bipedalwalker/entry/bipedalwalker_eval.py](zoo/box2d/bipedalwalker/entry/bipedalwalker_eval.py)
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py](zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py)
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py](zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py)
- [zoo/bsuite/config/bsuite_muzero_config.py](zoo/bsuite/config/bsuite_muzero_config.py)
- [zoo/bsuite/entry/bsuite_eval_config.py](zoo/bsuite/entry/bsuite_eval_config.py)
- [zoo/bsuite/envs/bsuite_lightzero_env.py](zoo/bsuite/envs/bsuite_lightzero_env.py)
- [zoo/bsuite/envs/check_bsuite_config.py](zoo/bsuite/envs/check_bsuite_config.py)
- [zoo/memory/envs/memory_lightzero_env.py](zoo/memory/envs/memory_lightzero_env.py)
- [zoo/memory/envs/pycolab_tvt/common.py](zoo/memory/envs/pycolab_tvt/common.py)
- [zoo/memory/envs/pycolab_tvt/human_player.py](zoo/memory/envs/pycolab_tvt/human_player.py)
- [zoo/memory/envs/pycolab_tvt/key_to_door.py](zoo/memory/envs/pycolab_tvt/key_to_door.py)
- [zoo/memory/envs/pycolab_tvt/objects.py](zoo/memory/envs/pycolab_tvt/objects.py)
- [zoo/memory/envs/pycolab_tvt/visual_match.py](zoo/memory/envs/pycolab_tvt/visual_match.py)
- [zoo/metadrive/README.md](zoo/metadrive/README.md)
- [zoo/metadrive/config/metadrive_sampled_efficientzero_config.py](zoo/metadrive/config/metadrive_sampled_efficientzero_config.py)
- [zoo/metadrive/env/drive_env.py](zoo/metadrive/env/drive_env.py)
- [zoo/metadrive/env/metadrive_env.py](zoo/metadrive/env/metadrive_env.py)
- [zoo/minigrid/entry/minigrid_eval.py](zoo/minigrid/entry/minigrid_eval.py)
- [zoo/minigrid/envs/minigrid_lightzero_env.py](zoo/minigrid/envs/minigrid_lightzero_env.py)
- [zoo/mujoco/config/mujoco_disc_sampled_efficientzero_config.py](zoo/mujoco/config/mujoco_disc_sampled_efficientzero_config.py)
- [zoo/mujoco/config/mujoco_sampled_efficientzero_config.py](zoo/mujoco/config/mujoco_sampled_efficientzero_config.py)
- [zoo/mujoco/envs/mujoco_disc_lightzero_env.py](zoo/mujoco/envs/mujoco_disc_lightzero_env.py)
- [zoo/mujoco/envs/mujoco_lightzero_env.py](zoo/mujoco/envs/mujoco_lightzero_env.py)
- [zoo/pooltool/sum_to_three/envs/sum_to_three_env.py](zoo/pooltool/sum_to_three/envs/sum_to_three_env.py)
- [zoo/pooltool/sum_to_three/envs/test_sum_to_three_env.py](zoo/pooltool/sum_to_three/envs/test_sum_to_three_env.py)

</details>



This page documents MuJoCo, DeepMind Control Suite, MiniGrid, BSuite, MetaDrive, Memory, and Pooltool environments supported by LightZero. These environments extend beyond board games, Atari, classic control, and text-based games covered in pages 4.1-4.4.

## Environment Class Hierarchy

All specialized environments register with `ENV_REGISTRY` and inherit from either `BaseEnv` or extend existing environment wrappers like `CartPoleEnv` or `MujocoEnv`.

**Environment Registry and Inheritance Structure**

```mermaid
graph TB
    subgraph "Registry"
        REGISTRY["ENV_REGISTRY"]
    end
    
    subgraph "Base Classes"
        BaseEnv["BaseEnv<br/>ding.envs.BaseEnv"]
        CartPoleEnv["CartPoleEnv<br/>zoo/classic_control/cartpole"]
        MujocoEnv["MujocoEnv<br/>dizoo.mujoco.envs"]
        MujocoDiscEnv["MujocoDiscEnv<br/>dizoo.mujoco.envs"]
        MiniGridEnv["MiniGridEnv<br/>dizoo.minigrid.envs"]
    end
    
    subgraph "MuJoCo Wrappers"
        MujocoEnvLZ["@ENV_REGISTRY.register<br/>'mujoco_lightzero'<br/>MujocoEnvLightZero"]
        MujocoDiscEnvLZ["@ENV_REGISTRY.register<br/>'mujoco_disc_lightzero'<br/>MujocoDiscEnvLZ"]
    end
    
    subgraph "Box2D Wrappers"
        BipedalWalkerEnv["@ENV_REGISTRY.register<br/>'bipedalwalker'<br/>BipedalWalkerEnv"]
        BipedalWalkerDiscEnv["@ENV_REGISTRY.register<br/>'bipedalwalker_cont_disc'<br/>BipedalWalkerDiscEnv"]
    end
    
    subgraph "Grid and Benchmark Wrappers"
        MiniGridEnvLZ["@ENV_REGISTRY.register<br/>'minigrid_lightzero'<br/>MiniGridEnvLightZero"]
        BSuiteEnv["@ENV_REGISTRY.register<br/>'bsuite_lightzero'<br/>BSuiteEnv"]
        MemoryEnvLZ["@ENV_REGISTRY.register<br/>'memory_lightzero'<br/>MemoryEnvLightZero"]
    end
    
    REGISTRY -.-> MujocoEnvLZ
    REGISTRY -.-> MujocoDiscEnvLZ
    REGISTRY -.-> BipedalWalkerEnv
    REGISTRY -.-> BipedalWalkerDiscEnv
    REGISTRY -.-> MiniGridEnvLZ
    REGISTRY -.-> BSuiteEnv
    REGISTRY -.-> MemoryEnvLZ
    
    MujocoEnv --> MujocoEnvLZ
    MujocoDiscEnv --> MujocoDiscEnvLZ
    CartPoleEnv --> BipedalWalkerEnv
    BipedalWalkerEnv --> BipedalWalkerDiscEnv
    MiniGridEnv --> MiniGridEnvLZ
    BaseEnv --> BSuiteEnv
    BaseEnv --> MemoryEnvLZ
```

Sources:
- [zoo/mujoco/envs/mujoco_lightzero_env.py:13-14]()
- [zoo/mujoco/envs/mujoco_disc_lightzero_env.py:14-15]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:17-18]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:17-18]()
- [zoo/minigrid/envs/minigrid_lightzero_env.py:20-21]()
- [zoo/bsuite/envs/bsuite_lightzero_env.py:23-24]()
- [zoo/memory/envs/memory_lightzero_env.py:17-18]()

## Action Space Discretization

Continuous action environments (like MuJoCo or BipedalWalker) can be discretized using a Cartesian product method. Each continuous dimension is divided into `each_dim_disc_size` bins, and the total action space becomes $K = n^m$ where $n$ is bins per dimension and $m$ is action dimensionality.

**Discretization Implementation in Disc Environments**

```mermaid
graph LR
    subgraph "Continuous Action Space"
        ContSpace["gym.spaces.Box<br/>shape=(m,)"]
    end
    
    subgraph "Discretization Logic"
        Config["each_dim_disc_size = n"]
        CartProduct["itertools.product<br/>disc_to_cont list"]
        DiscSpace["gym.spaces.Discrete<br/>K = n^m"]
    end
    
    subgraph "Action Conversion"
        DiscAction["Discrete action index"]
        Lookup["disc_to_cont[action]"]
        Formula["-1 + 2/n * k"]
        ContAction["Continuous action vector"]
    end
    
    ContSpace --> Config
    Config --> CartProduct
    CartProduct --> DiscSpace
    
    DiscAction --> Lookup
    Lookup --> Formula
    Formula --> ContAction
    ContAction --> EnvStep["env.step(action)"]
```

The conversion formula maps discrete action index to continuous values:
`action = [-1 + 2 / self.n * k for k in self.disc_to_cont[int(action)]]` [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:140]().

Sources:
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:114-121]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:139-141]()
- [zoo/mujoco/envs/mujoco_disc_lightzero_env.py:86-93]()
- [zoo/mujoco/envs/mujoco_disc_lightzero_env.py:110-112]()

## MuJoCo Environments

MuJoCo (Multi-Joint dynamics with Contact) provides physics-based continuous control tasks. LightZero wraps MuJoCo via `MujocoEnvLightZero` (continuous) and `MujocoDiscEnvLZ` (discretized).

### Implementation Classes

| Class | Registry Key | File Path | Action Space |
|-------|-------------|-----------|--------------|
| `MujocoEnvLightZero` | `'mujoco_lightzero'` | [zoo/mujoco/envs/mujoco_lightzero_env.py:14]() | Continuous |
| `MujocoDiscEnvLZ` | `'mujoco_disc_lightzero'` | [zoo/mujoco/envs/mujoco_disc_lightzero_env.py:15]() | Discretized |

### Configuration Parameters

Both classes support the following `config` dictionary:
- `action_clip`: (bool) If True, clip actions to [-1, 1] [zoo/mujoco/envs/mujoco_lightzero_env.py:22]().
- `save_replay_gif`: (bool) If True, save the replay as a gif file [zoo/mujoco/envs/mujoco_lightzero_env.py:27]().
- `action_bins_per_branch`: Used for multi-discrete mapping [zoo/mujoco/envs/mujoco_lightzero_env.py:31]().

For `MujocoDiscEnvLZ`, the `each_dim_disc_size` parameter in config determines discretization granularity. The environment automatically creates `disc_to_cont` mapping in the `reset()` method [zoo/mujoco/envs/mujoco_disc_lightzero_env.py:86-90]().

Sources:
- [zoo/mujoco/envs/mujoco_lightzero_env.py:20-34]()
- [zoo/mujoco/envs/mujoco_disc_lightzero_env.py:23-32]()

## BipedalWalker (Box2D)

LightZero wraps the BipedalWalker environment from Box2D.

| Class | Registry Key | Action Space |
|-------|-------------|--------------|
| `BipedalWalkerEnv` | `'bipedalwalker'` | Continuous (4D) |
| `BipedalWalkerDiscEnv` | `'bipedalwalker_cont_disc'` | Discretized |

`BipedalWalkerEnv` supports `env_type='hardcore'` for the challenging variant [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:88-89](). `BipedalWalkerDiscEnv` with `each_dim_disc_size=4` creates $K = 4^4 = 256$ discrete actions [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:117-118]().

Sources:
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:25-45]()
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_cont_disc_env.py:38-57]()

## MiniGrid Environments

`MiniGridEnvLightZero` wraps the MiniGrid suite for grid-world navigation and exploration tasks.

**Wrapper Chain:**
1. `gym.make(env_id)` [zoo/minigrid/envs/minigrid_lightzero_env.py:85-87]().
2. `ViewSizeWrapper`: Customizes the agent field of view (e.g., size 5 for AKTDT) [zoo/minigrid/envs/minigrid_lightzero_env.py:91-94]().
3. `FlatObsWrapper`: Flattens observations to a shape of `(2835,)` if `flat_obs=True` [zoo/minigrid/envs/minigrid_lightzero_env.py:97-98]().
4. `ObsPlusPrevActRewWrapper`: (Optional) Appends previous action and reward to observation [zoo/minigrid/envs/minigrid_lightzero_env.py:101-102]().

Sources:
- [zoo/minigrid/envs/minigrid_lightzero_env.py:34-44]()
- [zoo/minigrid/envs/minigrid_lightzero_env.py:83-103]()

## BSuite Environments

`BSuiteEnv` wraps BSuite (Behavior Suite for RL) diagnostic environments.

**Data Flow:**
- Initialization: Loads via `bsuite.load_from_id(bsuite_id=self._env_id)` and wraps with `gym_wrapper.GymFromDMEnv` [zoo/bsuite/envs/bsuite_lightzero_env.py:74-75]().
- Metadata: Accesses specific environment settings via `sweep.SETTINGS[self._env_id]` [zoo/bsuite/envs/bsuite_lightzero_env.py:158]().
- Step: Returns standard `BaseEnvTimestep` containing observation, reward, done, and info [zoo/bsuite/envs/bsuite_lightzero_env.py:155]().

Sources:
- [zoo/bsuite/envs/bsuite_lightzero_env.py:31-42]()
- [zoo/bsuite/envs/bsuite_lightzero_env.py:73-90]()

## Memory Environments

`MemoryEnvLightZero` is based on the Visual-Match and Key-to-Door tasks from DeepMind's `pycolab_tvt`.

**Configuration Options:**
- `env_id`: Options include `'visual_match'` or `'key_to_door'` [zoo/memory/envs/memory_lightzero_env.py:33]().
- `rgb_img_observation`: Whether to return RGB image observations (3, 5, 5) [zoo/memory/envs/memory_lightzero_env.py:49]().
- `max_frames`: Defines phases like "explore", "distractor", and "reward" [zoo/memory/envs/memory_lightzero_env.py:40-44]().

The environment manages a `pycolab` game episode internally and translates the `its_showtime()` observation into a LightZero-compatible dictionary [zoo/memory/envs/memory_lightzero_env.py:122-138]().

Sources:
- [zoo/memory/envs/memory_lightzero_env.py:32-52]()
- [zoo/memory/envs/memory_lightzero_env.py:95-120]()

## MetaDrive Environment

`MetaDrive` provides a simulator for autonomous driving.

**Architecture:**
- Observation: Default top-down multi-channel observation [zoo/metadrive/env/drive_env.py:8]().
- Configuration: Extensive config for map generation, traffic density, and reward schemes [zoo/metadrive/env/drive_env.py:20-90]().
- Action Space: `gym.spaces.Box(-1, 1, shape=(2, ))` for steering and acceleration/braking [zoo/metadrive/env/drive_env.py:113-114]().

The `MetaDrive` class inherits from the simulator's `BaseEnv` and provides properties for `observation_space`, `action_space`, and `reward_space` compatible with LightZero's training pipeline [zoo/metadrive/env/drive_env.py:108-119]().

Sources:
- [zoo/metadrive/env/drive_env.py:93-119]()
- [zoo/metadrive/README.md:1-6]()

## Common Observation Interface

All environments documented here return observations as a dictionary to be compatible with MCTS-based algorithms.

| Key | Description | Implementation |
|-----|-------------|----------------|
| `observation` | Raw state or pixel data | `to_ndarray(obs).astype(np.float32)` |
| `action_mask` | Valid actions bitmask | `np.ones(K, 'int8')` or `None` |
| `to_play` | Current player index | Always `-1` for single-player |
| `timestep` | Current step index | `self._timestep` (reset in `reset()`) |

**Example Observation Mapping:**

```mermaid
classDiagram
    class BaseEnv {
        +reset() Dict
        +step(action) BaseEnvTimestep
    }
    class ObsDict {
        +observation: np.ndarray
        +action_mask: np.ndarray
        +to_play: int
        +timestep: int
    }
    BaseEnv ..> ObsDict : returns
```

Sources:
- [zoo/box2d/bipedalwalker/envs/bipedalwalker_env.py:120]()
- [zoo/mujoco/envs/mujoco_lightzero_env.py:89-91]()
- [zoo/minigrid/envs/minigrid_lightzero_env.py:133]()
- [zoo/bsuite/envs/bsuite_lightzero_env.py:106]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/index_zh.rst](docs/source/index_zh.rst)
- [docs/source/tutorials/config/config.md](docs/source/tutorials/config/config.md)
- [docs/source/tutorials/config/config_zh.md](docs/source/tutorials/config/config_zh.md)
- [docs/source/tutorials/logs/logs.md](docs/source/tutorials/logs/logs.md)
- [docs/source/tutorials/logs/logs_zh.md](docs/source/tutorials/logs/logs_zh.md)
- [lzero/config/meta.py](lzero/config/meta.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



## Purpose and Scope

This guide explains how to use LightZero for training MCTS+RL algorithms. It covers the complete workflow from configuration setup through training execution to monitoring results. This page provides an overview of the practical usage patterns, while detailed information about each subsystem can be found in:

- Configuration details: see [Configuration System](#5.1)
- Training pipeline internals: see [Training Pipeline](#5.2)  
- Monitoring and logging: see [Logging and Monitoring](#5.3)
- Simplified Agent API: see [Agent API and HuggingFace Integration](#5.4)

For algorithm-specific details, see [Algorithms](#3). For environment setup, see [Environments](#4).

## Training Workflow Overview

The typical LightZero training workflow follows three stages:

```mermaid
graph LR
    A["1. Configure<br/>(main_config + create_config)"] --> B["2. Train<br/>(train_muzero entry)"]
    B --> C["3. Monitor<br/>(logs + checkpoints)"]
```

**Sources:** [lzero/entry/train_muzero.py:1-241](), [docs/source/tutorials/config/config.md:1-166]()

## End-to-End Training Flow

The following diagram shows how user configuration flows through the training system, mapping high-level concepts to concrete code entities:

```mermaid
graph TB
    subgraph "Configuration Phase"
        UserConfig["User Config Files<br/>zoo/*/config/*_config.py"]
        MainConfig["main_config dict<br/>env + policy params"]
        CreateConfig["create_config dict<br/>class types + import paths"]
        
        UserConfig --> MainConfig
        UserConfig --> CreateConfig
    end
    
    subgraph "Initialization (train_muzero)"
        CompileConfig["compile_config()<br/>line 72"]
        EnvManager["create_env_manager()<br/>collector_env + evaluator_env<br/>lines 75-76"]
        Policy["create_policy()<br/>line 95"]
        GameBuffer["GameBuffer instance<br/>MuZeroGameBuffer /<br/>EfficientZeroGameBuffer<br/>line 111"]
        Learner["BaseLearner<br/>line 103"]
        Collector["MuZeroCollector<br/>lines 112-118"]
        Evaluator["MuZeroEvaluator<br/>lines 119-128"]
        
        MainConfig --> CompileConfig
        CreateConfig --> CompileConfig
        CompileConfig --> EnvManager
        CompileConfig --> Policy
        CompileConfig --> GameBuffer
        CompileConfig --> Learner
        Policy --> Collector
        Policy --> Evaluator
    end
    
    subgraph "Main Training Loop (lines 153-235)"
        CalcTemp["visit_count_temperature()<br/>lines 159-164"]
        CollectData["collector.collect()<br/>line 188"]
        PushBuffer["replay_buffer.push_game_segments()<br/>line 194"]
        SampleBatch["replay_buffer.sample()<br/>line 202"]
        LearnStep["learner.train()<br/>line 216"]
        UpdatePriority["replay_buffer.update_priority()<br/>line 219"]
        EvalCheck["evaluator.should_eval()<br/>line 178"]
        EvalRun["evaluator.eval()<br/>line 183"]
        
        CalcTemp --> CollectData
        CollectData --> PushBuffer
        PushBuffer --> SampleBatch
        SampleBatch --> LearnStep
        LearnStep --> UpdatePriority
        UpdatePriority --> EvalCheck
        EvalCheck -->|periodic| EvalRun
        EvalRun --> CalcTemp
    end
    
    subgraph "Output Artifacts"
        TBLogger["SummaryWriter<br/>(Tensorboard)<br/>line 102"]
        Checkpoints["Model Checkpoints<br/>ckpt_best.pth.tar<br/>iteration_*.pth.tar"]
        Logs["Component Logs<br/>collector_logger.txt<br/>evaluator_logger.txt<br/>learner_logger.txt"]
        
        Learner --> TBLogger
        Learner --> Checkpoints
        Collector --> Logs
        Evaluator --> Logs
        LearnStep --> Logs
    end
    
    Learner --> LearnStep
    EnvManager --> Collector
    EnvManager --> Evaluator
    GameBuffer --> SampleBatch
```

**Sources:** [lzero/entry/train_muzero.py:25-241](), [docs/source/tutorials/config/config.md:1-166]()

## Training Entry Points by Algorithm

LightZero provides a unified training entry point that supports multiple algorithms through configuration. The table below shows how to select different algorithms:

| Algorithm | Policy Type (`create_config.policy.type`) | GameBuffer Class | Policy File |
|-----------|-------------------------------------------|------------------|-------------|
| MuZero | `'muzero'` | `MuZeroGameBuffer` | [lzero/policy/muzero.py]() |
| EfficientZero | `'efficientzero'` | `EfficientZeroGameBuffer` | [lzero/policy/efficientzero.py]() |
| Sampled EfficientZero | `'sampled_efficientzero'` | `SampledEfficientZeroGameBuffer` | [lzero/policy/sampled_efficientzero.py]() |
| Gumbel MuZero | `'gumbel_muzero'` | `GumbelMuZeroGameBuffer` | [lzero/policy/gumbel_muzero.py]() |
| Stochastic MuZero | `'stochastic_muzero'` | `StochasticMuZeroGameBuffer` | [lzero/policy/stochastic_muzero.py]() |
| UniZero | `'unizero'` | `UniZeroGameBuffer` | [lzero/policy/unizero.py]() |

**Sources:** [lzero/entry/train_muzero.py:51-65](), [CHANGELOG.md:41-42]()

## Minimal Working Example

The following code structure shows the minimal components needed to train a policy:

```python
# 1. Define configuration dictionaries
main_config = dict(
    env=dict(
        env_id='CartPole-v0',
        observation_shape=(4,),
        action_space_size=2,
        collector_env_num=8,
        evaluator_env_num=3,
        # ... other env params
    ),
    policy=dict(
        model=dict(
            observation_shape=(4,),
            action_space_size=2,
            # ... model architecture params
        ),
        # ... learning hyperparameters
        cuda=True,
        batch_size=256,
        num_simulations=50,
        # ... other policy params
    )
)

create_config = dict(
    env=dict(
        type='cartpole_lightzero',
        import_names=['zoo.classic_control.cartpole.envs.cartpole_lightzero_env'],
    ),
    policy=dict(
        type='muzero',
        import_names=['lzero.policy.muzero'],
    )
)

# 2. Launch training
from lzero.entry import train_muzero
train_muzero([main_config, create_config], seed=0, max_env_step=100000)
```

**Sources:** [docs/source/tutorials/config/config.md:1-166](), [lzero/entry/train_muzero.py:25-48]()

## Configuration Structure

Configuration in LightZero uses two dictionaries that work together:

```mermaid
graph TB
    subgraph "main_config"
        EnvConfig["env:<br/>- env_id<br/>- observation_shape<br/>- collector_env_num<br/>- evaluator_env_num<br/>- frame_stack_num"]
        PolicyConfig["policy:<br/>- model (architecture)<br/>- cuda, multi_gpu<br/>- batch_size<br/>- learning_rate<br/>- num_simulations<br/>- discount_factor<br/>- td_steps<br/>- num_unroll_steps"]
    end
    
    subgraph "create_config"
        EnvType["env:<br/>- type (class name)<br/>- import_names (path)"]
        PolicyType["policy:<br/>- type (class name)<br/>- import_names (path)"]
    end
    
    subgraph "Runtime Resolution"
        EnvRegistry["ENV_REGISTRY.get(type)"]
        PolicyRegistry["POLICY_REGISTRY.get(type)"]
        ModelRegistry["MODEL_REGISTRY.get(model_type)"]
    end
    
    EnvConfig --> CompileConfig["compile_config()"]
    PolicyConfig --> CompileConfig
    EnvType --> EnvRegistry
    PolicyType --> PolicyRegistry
    PolicyConfig --> ModelRegistry
    
    CompileConfig --> FinalConfig["Merged Configuration"]
    EnvRegistry --> EnvInstance["Environment Instances"]
    PolicyRegistry --> PolicyInstance["Policy Instance"]
    ModelRegistry --> ModelInstance["Model Instance"]
    
    FinalConfig --> EnvInstance
    FinalConfig --> PolicyInstance
    FinalConfig --> ModelInstance
```

**Sources:** [docs/source/tutorials/config/config.md:9-120](), [lzero/policy/muzero.py:38-238]()

## Key Configuration Parameters

The most frequently adjusted parameters during experimentation:

| Parameter | Location | Purpose | Typical Range |
|-----------|----------|---------|---------------|
| `collector_env_num` | `main_config.env` | Parallel collection environments | 4-16 |
| `batch_size` | `main_config.policy` | Training batch size | 64-512 |
| `num_simulations` | `main_config.policy` | MCTS simulations per step | 10-800 |
| `update_per_collect` | `main_config.policy` | Updates after each collection | 50-200 |
| `learning_rate` | `main_config.policy` | Optimizer learning rate | 1e-4 to 0.2 |
| `reanalyze_ratio` | `main_config.policy` | Reuse factor for collected data | 0.0-1.0 |
| `num_unroll_steps` | `main_config.policy` | Unroll depth for dynamics | 3-10 |
| `td_steps` | `main_config.policy` | Bootstrap horizon | 3-10 |

**Sources:** [lzero/policy/muzero.py:38-238](), [docs/source/tutorials/config/config_zh.md:105-118]()

## Policy Lifecycle

Each policy implementation follows a three-mode lifecycle managed by the training entry point:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> CollectMode: policy.collect_mode
    Initialization --> LearnMode: policy.learn_mode
    Initialization --> EvalMode: policy.eval_mode
    
    state CollectMode {
        [*] --> _init_collect
        _init_collect --> _forward_collect
        _forward_collect --> MCTS_Search
        MCTS_Search --> Action_Selection
        Action_Selection --> _forward_collect
    }
    
    state LearnMode {
        [*] --> _init_learn
        _init_learn --> _forward_learn
        _forward_learn --> Model_Update
        Model_Update --> Target_Update
        Target_Update --> _forward_learn
    }
    
    state EvalMode {
        [*] --> _init_eval
        _init_eval --> _forward_eval
        _forward_eval --> MCTS_Search_Eval
        MCTS_Search_Eval --> _forward_eval
    }
```

**Sources:** [lzero/policy/muzero.py:272-673](), [lzero/policy/muzero.py:675-1129]()

## Output Directory Structure

After training starts, LightZero creates the following directory structure:

```
<exp_name>/
├── ckpt/
│   ├── ckpt_best.pth.tar          # Best model by eval performance
│   ├── iteration_0.pth.tar        # Initial checkpoint
│   └── iteration_<N>.pth.tar      # Periodic checkpoints
├── log/
│   ├── collector/
│   │   └── collector_logger.txt   # Collection metrics
│   ├── evaluator/
│   │   └── evaluator_logger.txt   # Evaluation metrics
│   ├── learner/
│   │   └── learner_logger.txt     # Learning metrics
│   └── serial/
│       └── events.out.tfevents.*  # Tensorboard logs
├── total_config.py                # Full config (dict format)
└── formatted_total_config.py      # Formatted config
```

**Sources:** [docs/source/tutorials/logs/logs.md:6-28](), [lzero/entry/train_muzero.py:102]()

## Monitoring Training Progress

LightZero provides three monitoring mechanisms:

1. **Console Logs**: Real-time text output from each component.
2. **Tensorboard**: Interactive visualization of training curves.
3. **Weights & Biases (optional)**: Cloud-based experiment tracking, enabled via `use_wandb`.

```mermaid
graph LR
    subgraph "Data Sources"
        Collector["Collector<br/>collector.collect()"]
        Learner["Learner<br/>learner.train()"]
        Evaluator["Evaluator<br/>evaluator.eval()"]
    end
    
    subgraph "Logging Infrastructure"
        TBLogger["SummaryWriter<br/>(Tensorboard)"]
        TextLogger["Component Loggers<br/>(txt files)"]
        Wandb["wandb logger<br/>(optional)"]
    end
    
    Collector --> TextLogger
    Collector --> TBLogger
    Learner --> TextLogger
    Learner --> TBLogger
    Learner --> Wandb
    Evaluator --> TextLogger
    Evaluator --> TBLogger
```

**Sources:** [lzero/entry/train_muzero.py:102-103](), [lzero/entry/train_muzero.py:85-93](), [docs/source/tutorials/logs/logs.md:1-115](), [CHANGELOG.md:13]()

## Key Metrics to Monitor

During training, monitor these critical metrics:

| Metric | Source | What It Indicates |
|--------|--------|-------------------|
| `reward_mean` | Collector/Evaluator | Episode return (primary objective) |
| `weighted_total_loss_avg` | Learner | Overall training loss |
| `policy_loss_avg` | Learner | Policy head accuracy |
| `value_loss_avg` | Learner | Value head accuracy |
| `reward_loss_avg` | Learner | Reward head accuracy |
| `consistency_loss_avg` | Learner | Self-supervised learning (EfficientZero/UniZero) |
| `visit_entropy` | Collector | MCTS exploration diversity |
| `cur_lr_avg` | Learner | Current learning rate |

**Sources:** [docs/source/tutorials/logs/logs.md:73-99](), [lzero/policy/muzero.py:619-651]()

## Temperature and Exploration Scheduling

Action selection temperature decays during training to shift from exploration to exploitation:

```python
# Automatic temperature scheduling in main loop
collect_kwargs['temperature'] = visit_count_temperature(
    policy_config.manual_temperature_decay,  # Enable manual decay
    policy_config.fixed_temperature_value,    # Fixed value if not decaying
    policy_config.threshold_training_steps_for_final_temperature,
    trained_steps=learner.train_iter
)
```

**Sources:** [lzero/entry/train_muzero.py:159-164](), [lzero/policy/muzero.py:159-163]()

## Next Steps

For detailed information about specific subsystems:
- Configuration file format and parameters: see [Configuration System](#5.1)
- Training loop implementation details: see [Training Pipeline](#5.2)
- Log file formats and monitoring setup: see [Logging and Monitoring](#5.3)
- High-level Agent API for deployment: see [Agent API and HuggingFace Integration](#5.4)

For algorithm-specific details, refer to [Algorithms](#3).

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/index_zh.rst](docs/source/index_zh.rst)
- [docs/source/tutorials/config/config.md](docs/source/tutorials/config/config.md)
- [docs/source/tutorials/config/config_zh.md](docs/source/tutorials/config/config_zh.md)
- [docs/source/tutorials/logs/logs.md](docs/source/tutorials/logs/logs.md)
- [docs/source/tutorials/logs/logs_zh.md](docs/source/tutorials/logs/logs_zh.md)
- [lzero/config/utils.py](lzero/config/utils.py)
- [zoo/classic_control/cartpole/config/cartpole_efficientzero_config.py](zoo/classic_control/cartpole/config/cartpole_efficientzero_config.py)
- [zoo/classic_control/cartpole/config/cartpole_muzero_config.py](zoo/classic_control/cartpole/config/cartpole_muzero_config.py)
- [zoo/classic_control/cartpole/config/cartpole_sampled_efficientzero_config.py](zoo/classic_control/cartpole/config/cartpole_sampled_efficientzero_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_disc_efficientzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_disc_efficientzero_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_disc_muzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_disc_muzero_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_disc_sampled_efficientzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_disc_sampled_efficientzero_config.py)
- [zoo/classic_control/pendulum/config/pendulum_cont_sampled_efficientzero_config.py](zoo/classic_control/pendulum/config/pendulum_cont_sampled_efficientzero_config.py)

</details>



The Configuration system in LightZero provides a flexible and structured way to set up and manage experiment parameters for different algorithms and environments. It utilizes a dual-dictionary pattern where user-specified parameters are merged with sensible defaults through a registry system.

## Configuration Overview

Every LightZero experiment requires two key configuration dictionaries:

1.  **`main_config`**: Contains all algorithm and environment parameters that the user wants to specify.
2.  **`create_config`**: Specifies which classes to instantiate via their registry names and import paths [docs/source/tutorials/config/config.md:3-5]().

```mermaid
flowchart TD
    subgraph "Configuration Files"
        UserConfigFile["User Config File\n(e.g., cartpole_muzero_config.py)"]
        UserConfigFile --> MainConfig["main_config\ndict()"]
        UserConfigFile --> CreateConfig["create_config\ndict()"]
    end

    subgraph "Registry System"
        EnvRegistry["ENV_REGISTRY\n@ENV_REGISTRY.register('cartpole_lightzero')"]
        PolicyRegistry["POLICY_REGISTRY\n@POLICY_REGISTRY.register('muzero')"]
    end

    CreateConfig --> EnvRegistry
    CreateConfig --> PolicyRegistry

    subgraph "Component Instantiation"
        EnvRegistry --> EnvClass["CartPoleEnv\nDEFAULT_CONFIG"]
        PolicyRegistry --> PolicyClass["MuZeroPolicy\ndefault_config()"]
    end

    MainConfig --> ConfigMerge["Configuration Merge\ndefault_config.update(cfg)"]
    EnvClass --> ConfigMerge
    PolicyClass --> ConfigMerge

    ConfigMerge --> TrainEntry["Entry Point\ntrain_muzero([main_config, create_config])"]
    
    TrainEntry --> RunComponents["Instantiated Components\nEnvironments, Policy, Buffer, Collector, Evaluator"]
```
Sources: [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:18-78](), [docs/source/tutorials/config/config.md:3-11]()

## Configuration Structure

### Main Config (`main_config`)
The `main_config` is typically an `EasyDict` that allows attribute-style access. It is divided into two primary sections: `env` and `policy` [docs/source/tutorials/config/config.md:11-12]().

**Core Hierarchy:**
*   **`exp_name`**: The directory name where logs and checkpoints are saved [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:19]().
*   **`env`**: Environment-specific settings such as `env_id`, `observation_shape`, and parallel environment counts (`collector_env_num`, `evaluator_env_num`) [docs/source/tutorials/config/config.md:13-34]().
*   **`policy`**: Algorithm-specific settings, including the `model` architecture, optimization parameters (`learning_rate`, `batch_size`), and MCTS settings (`num_simulations`) [docs/source/tutorials/config/config.md:36-101]().

### Create Config (`create_config`)
The `create_config` defines the mapping between the configuration and the actual code entities to be instantiated.

```mermaid
flowchart LR
    subgraph "Natural Language / Config Space"
        CType["type: 'muzero'"]
        EType["type: 'cartpole_lightzero'"]
    end

    subgraph "Code Entity Space"
        CPolicy["lzero.policy.muzero.MuZeroPolicy"]
        CEnv["zoo.classic_control.cartpole.envs.CartPoleEnv"]
    end

    CType -- "POLICY_REGISTRY" --> CPolicy
    EType -- "ENV_REGISTRY" --> CEnv
```
Sources: [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:66-76](), [docs/source/tutorials/config/config.md:120-145]()

## Key Configuration Parameters

### Environment Parameters (`env`)
| Parameter | Description | Source |
| :--- | :--- | :--- |
| `collector_env_num` | Number of parallel environments for data collection. | [config.md:17]() |
| `evaluator_env_num` | Number of parallel environments for evaluation. | [config.md:18]() |
| `stop_value` | The target score that stops the training. | [config.md:29]() |
| `continuous` | Whether the environment has a continuous action space. | [cartpole_muzero_config.py:23]() |
| `manager` | Type of environment manager (e.g., `subprocess` or `base`). | [config.md:34]() |

### Policy Parameters (`policy`)
| Parameter | Description | Source |
| :--- | :--- | :--- |
| `model_type` | Architecture type (e.g., `mlp`, `conv`, `vits`). | [config.md:39]() |
| `num_simulations` | Number of MCTS simulations per move. | [config.md:90]() |
| `update_per_collect` | Model updates per data collection phase. | [config.md:79]() |
| `batch_size` | Training batch size. | [config.md:80]() |
| `reanalyze_ratio` | Probability of using reanalysis on sampled data. | [config.md:82]() |
| `ssl_loss_weight` | Weight for self-supervised learning loss (EfficientZero). | [cartpole_muzero_config.py:52]() |

## Distributed Training Configuration
LightZero supports Distributed Data Parallel (DDP) training. The utility function `lz_to_ddp_config` is used to automatically scale parameters like `batch_size` and `n_episode` based on the world size (number of GPUs) [lzero/config/utils.py:6-21]().

```python
# From lzero/config/utils.py:15-21
w = get_world_size()
keys_to_scale = ['batch_size', 'n_episode', 'num_segments']
for key in keys_to_scale:
    if key in cfg.policy:
        cfg.policy[key] = int(np.ceil(cfg.policy[key] / w))
```

## Logging and Configuration Persistence
When an experiment starts, LightZero saves the complete configuration to the experiment directory to ensure reproducibility.

*   **`total_config.py`**: The raw configuration dictionary used for the run [docs/source/tutorials/logs/logs.md:27-30]().
*   **`formatted_total_config.py`**: A human-readable version of the configuration [docs/source/tutorials/logs/logs.md:27-30]().

The directory structure follows this pattern:
```text
exp_name/
├── total_config.py
├── formatted_total_config.py
├── ckpt/          # Model checkpoints
└── log/           # Detailed component logs (collector, learner, etc.)
```
Sources: [docs/source/tutorials/logs/logs.md:9-30]()

## Implementation Flow
The following diagram illustrates how the configuration flows from the user-defined file to the execution entry point.

```mermaid
flowchart TD
    Start["User runs: python cartpole_muzero_config.py"]
    
    subgraph "Configuration Phase"
        Define["Define main_config & create_config"]
        EasyDictConv["Convert to EasyDict for attribute access"]
    end

    subgraph "Entry Point Phase"
        ImportEntry["from lzero.entry import train_muzero"]
        CallEntry["train_muzero([main_config, create_config], seed=0)"]
    end

    Start --> Define
    Define --> EasyDictConv
    EasyDictConv --> ImportEntry
    ImportEntry --> CallEntry
```
Sources: [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:63-93](), [docs/source/tutorials/config/config.md:148-157]()

## Best Practices
1.  **Frequently Changed Parameters**: LightZero config files typically place highly dynamic parameters (like `batch_size`, `num_simulations`, `max_env_step`) at the top of the file for easy access [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:3-16]().
2.  **Environment Discretization**: For continuous environments like Pendulum, the configuration allows for manual discretization to make them compatible with discrete MCTS algorithms [zoo/classic_control/pendulum/config/pendulum_cont_disc_muzero_config.py:22-33]().
3.  **Entry Type Selection**: Users can choose between standard training (`train_muzero`) or training with specific wrappers (`train_muzero_with_gym_env`) by modifying the `entry_type` in the config script [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:80-91]().

Sources: [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:3-16](), [zoo/classic_control/pendulum/config/pendulum_cont_disc_muzero_config.py:22-33](), [zoo/classic_control/cartpole/config/cartpole_muzero_config.py:80-91]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/entry/eval_muzero.py](lzero/entry/eval_muzero.py)
- [lzero/entry/train_alphazero.py](lzero/entry/train_alphazero.py)
- [lzero/entry/train_muzero.py](lzero/entry/train_muzero.py)
- [lzero/entry/train_muzero_segment.py](lzero/entry/train_muzero_segment.py)
- [lzero/entry/train_muzero_with_gym_env.py](lzero/entry/train_muzero_with_gym_env.py)
- [lzero/entry/train_muzero_with_reward_model.py](lzero/entry/train_muzero_with_reward_model.py)
- [lzero/entry/train_rezero.py](lzero/entry/train_rezero.py)
- [lzero/entry/train_unizero.py](lzero/entry/train_unizero.py)
- [lzero/entry/train_unizero_segment.py](lzero/entry/train_unizero_segment.py)
- [lzero/model/sampled_muzero_model_mlp.py](lzero/model/sampled_muzero_model_mlp.py)
- [lzero/policy/efficientzero.py](lzero/policy/efficientzero.py)
- [lzero/policy/gumbel_alphazero.py](lzero/policy/gumbel_alphazero.py)
- [lzero/policy/muzero.py](lzero/policy/muzero.py)
- [lzero/policy/sampled_alphazero.py](lzero/policy/sampled_alphazero.py)
- [lzero/policy/sampled_efficientzero.py](lzero/policy/sampled_efficientzero.py)
- [requirements.txt](requirements.txt)
- [zoo/atari/config/atari_efficientzero_ddp_config.py](zoo/atari/config/atari_efficientzero_ddp_config.py)
- [zoo/atari/config/atari_muzero_ddp_config.py](zoo/atari/config/atari_muzero_ddp_config.py)
- [zoo/atari/config/atari_unizero_config.py](zoo/atari/config/atari_unizero_config.py)
- [zoo/atari/config/atari_unizero_ddp_config.py](zoo/atari/config/atari_unizero_ddp_config.py)
- [zoo/atari/entry/atari_eval.py](zoo/atari/entry/atari_eval.py)
- [zoo/atari/envs/atari_wrappers.py](zoo/atari/envs/atari_wrappers.py)
- [zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py](zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py)
- [zoo/classic_control/pendulum/entry/pendulum_eval.py](zoo/classic_control/pendulum/entry/pendulum_eval.py)

</details>



## Purpose and Scope

This page documents the complete training flow in LightZero, explaining how the system orchestrates initialization, data collection, model learning, and policy evaluation for MCTS+RL algorithms such as MuZero, AlphaZero, EfficientZero, UniZero, and their variants. The pipeline is designed to be modular, leveraging the `DI-engine` worker abstraction (Collector, Learner, Evaluator) while implementing MCTS-specific logic for game segments and buffer management.

## Overall Training Flow

The training process follows a cyclic pattern: collecting data via MCTS-guided interaction, storing it in specialized buffers, sampling for gradient descent updates, and periodic evaluation.

```mermaid
flowchart TB
    subgraph "Initialization Phase"
        Config["Configuration\n(main_config, create_config)"] --> EntryPoint["Algorithm Entry Point\n(train_muzero, train_alphazero, train_unizero)"]
        EntryPoint --> |"Initialize"| Components["Core Components"]
    end

    subgraph "Core Components"
        Env["Environment Manager\n(Collector & Evaluator)"]
        Policy["Policy\n(MuZeroPolicy, AlphaZeroPolicy, etc.)"]
        Buffer["Game Buffer\n(MuZeroGameBuffer, UniZeroGameBuffer, etc.)"]
        Collector["Collector\n(MuZeroCollector, AlphaZeroCollector)"]
        Evaluator["Evaluator\n(MuZeroEvaluator, AlphaZeroEvaluator)"]
        Learner["Learner\n(BaseLearner)"]
    end

    subgraph "Training Loop"
        direction LR
        CollectData["Collect Data\n(MCTS Search)"] --> StoreData["Store in Buffer\n(GameSegment)"]
        StoreData --> SampleData["Sample Batch\n(Prioritized)"]
        SampleData --> UpdateModel["Update Model\n(Learner.train)"]
        UpdateModel --> PeriodicEval["Periodic Evaluation\n(Evaluator.eval)"]
        PeriodicEval --> CollectData
        
        Reanalyze["Reanalyze Buffer\n(Optional Reanalysis)"] -.-> SampleData
    end
    
    Components --> Training["Training Loop"]
    
    subgraph "Termination"
        ConvergenceCriteria["Max Train Iter\nor Max Env Step"]
        SaveModel["Save Final Model\n(Checkpoint)"]
    end
    
    Training --> ConvergenceCriteria
    ConvergenceCriteria --> SaveModel
```

Sources:
- [lzero/entry/train_muzero.py:24-152]()
- [lzero/entry/train_alphazero.py:17-100]()
- [lzero/entry/train_unizero.py:26-138]()

## Entry Points and Initialization

LightZero provides specialized entry points based on the algorithm family. These functions manage the lifecycle of the training process.

### Major Entry Points
- `train_muzero`: Supports MuZero, EfficientZero, Sampled variants, and Gumbel MuZero [lzero/entry/train_muzero.py:24-51]().
- `train_alphazero`: Supports AlphaZero and its sampled/gumbel variants [lzero/entry/train_alphazero.py:17-45]().
- `train_unizero`: Specifically for UniZero (transformer-based world models) [lzero/entry/train_unizero.py:26-58]().

### Initialization Steps
1. **Config Compilation**: Merges user config with default policy/env configs using `compile_config` [lzero/entry/train_muzero.py:71-71]().
2. **Environment Setup**: Creates vectorized environment managers for both collection and evaluation [lzero/entry/train_muzero.py:73-75]().
3. **Policy Creation**: Instantiates the policy (e.g., `MuZeroPolicy`) which contains the neural network and MCTS logic [lzero/entry/train_muzero.py:94-94]().
4. **Buffer Selection**: Chooses the correct `GameBuffer` (e.g., `MuZeroGameBuffer`, `EfficientZeroGameBuffer`) based on the algorithm type [lzero/entry/train_muzero.py:53-64]().
5. **Worker Setup**: Initializes `MuZeroCollector`, `MuZeroEvaluator`, and `BaseLearner` [lzero/entry/train_muzero.py:111-127]().

Sources:
- [lzero/entry/train_muzero.py:49-128]()
- [lzero/entry/train_alphazero.py:43-91]()

## Worker Components

The pipeline bridges "Natural Language Space" to "Code Entity Space" through three primary workers that orchestrate the `Policy` and `Model`.

```mermaid
flowchart TB
    subgraph "Worker to Code Mapping"
        direction TB
        
        subgraph "Collector (MuZeroCollector)"
            direction LR
            CollectFunc["collector.collect()"]
            MCTS_Logic["Policy.collect_mode\n(MCTS Search)"]
            GameSeg["GameSegment\n(Transition Storage)"]
        end
        
        subgraph "Evaluator (MuZeroEvaluator)"
            direction LR
            EvalFunc["evaluator.eval()"]
            Eval_Policy["Policy.eval_mode\n(Deterministic MCTS)"]
            Checkpointer["learner.save_checkpoint()"]
        end
        
        subgraph "Learner (BaseLearner)"
            direction LR
            TrainFunc["learner.train()"]
            Optim["Optimizer\n(AdamW/SGD)"]
            Loss["Policy._forward_learn\n(K-step Unroll Loss)"]
        end
        
        subgraph "Buffer (MuZeroGameBuffer)"
            direction LR
            Storage["GameBuffer.game_segments"]
            Sampling["GameBuffer.sample_batch()"]
            Priority["Priority Management"]
        end
    end
    
    CollectFunc -->|Push Segments| Storage
    Storage -->|Sample Batch| TrainFunc
    TrainFunc -->|Update Weights| Eval_Policy
    Eval_Policy -->|Report Metrics| EvalFunc
```

Sources:
- [lzero/worker/muzero_collector.py:20-30]()
- [lzero/worker/muzero_evaluator.py:18-30]()
- [lzero/entry/train_muzero.py:111-127]()

### Collector Details
The collector is responsible for generating data. In MuZero-style algorithms, this involves:
- **MCTS Search**: At each step, the policy performs MCTS simulations to produce a search policy ($\pi$) and value ($v$) [lzero/policy/muzero.py:136-136]().
- **Temperature Control**: `visit_count_temperature` is used to control exploration in the action selection from MCTS [lzero/entry/train_muzero.py:15-15]().
- **Random Collection**: Optionally, `random_collect` seeds the buffer with random actions before training begins [lzero/entry/train_muzero.py:143-144]().

### Learner Details
The learner performs the optimization:
- **Batch Sampling**: It samples `batch_size` transitions (often 256 or 1024) from the buffer [lzero/policy/muzero.py:141-141]().
- **Update Frequency**: `update_per_collect` defines how many gradient steps are taken per collection cycle. If `None`, it is calculated based on `replay_ratio` [lzero/entry/train_muzero.py:137-138]().

## Training Loop Execution

The main loop orchestrates the interaction between components until `max_env_step` or `max_train_iter` is reached.

```mermaid
sequenceDiagram
    participant ENT as Entry Point (train_muzero)
    participant COL as MuZeroCollector
    participant BUF as GameBuffer
    participant LRN as BaseLearner
    participant EVL as MuZeroEvaluator
    
    ENT->>BUF: Initial Random Collection (Optional)
    
    loop Training
        ENT->>EVL: eval(train_iter, envstep)
        EVL-->>ENT: return stop_flag, reward
        
        ENT->>COL: collect(n_episode, temperature)
        COL->>COL: MCTS Search & Env Step
        COL-->>BUF: Push GameSegments
        
        ENT->>ENT: calculate_update_per_collect()
        
        loop update_per_collect times
            BUF->>ENT: sample(batch_size)
            ENT->>LRN: train(data)
            LRN->>LRN: Backprop & Update
            LRN-->>ENT: log metrics
        end
        
        ENT->>ENT: Check max_env_step / max_train_iter
    end
```

Sources:
- [lzero/entry/train_muzero.py:131-187]()
- [lzero/entry/train_alphazero.py:100-145]()

## Data Flow: From Env to Loss

The following diagram maps the data flow from the environment through the buffer to the loss calculation in the learner.

| Stage | Component | Key Code Entity | Data Description |
| :--- | :--- | :--- | :--- |
| **Collection** | Collector | `GameSegment` | Sequence of obs, action, reward, root_values, child_visits [lzero/policy/muzero.py:108-108]() |
| **Storage** | Buffer | `MuZeroGameBuffer` | Priority queue of GameSegments with reanalysis support [lzero/entry/train_muzero.py:53-54]() |
| **Sampling** | Buffer | `sample()` | Batches of unrolled sequences (length $K+1$) [lzero/policy/muzero.py:141-141]() |
| **Learning** | Policy | `_forward_learn` | Computation of Value, Reward, and Policy losses [lzero/policy/muzero.py:131-131]() |

Sources:
- [lzero/entry/train_muzero.py:107-110]()
- [lzero/policy/muzero.py:107-145]()

## Distributed Training (DDP)

LightZero supports Distributed Data Parallel (DDP) for scaling training across multiple GPUs. This is typically configured in specific DDP config files (e.g., `atari_muzero_ddp_config.py`).

- **Multi-GPU Flag**: `cfg.policy.multi_gpu` enables distributed synchronization [lzero/policy/muzero.py:84-85]().
- **Batch Scaling**: In DDP mode, the effective batch size is often scaled by the number of workers [zoo/atari/config/atari_muzero_ddp_config.py:1-111]().
- **UniZero Distributed**: `train_unizero` explicitly checks `world_size` and `rank` for distributed world model training [lzero/entry/train_unizero.py:130-136]().

Sources:
- [lzero/entry/train_unizero.py:130-136]()
- [zoo/atari/config/atari_muzero_ddp_config.py:1-111]()
- [lzero/policy/muzero.py:84-85]()

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/index_zh.rst](docs/source/index_zh.rst)
- [docs/source/tutorials/config/config.md](docs/source/tutorials/config/config.md)
- [docs/source/tutorials/config/config_zh.md](docs/source/tutorials/config/config_zh.md)
- [docs/source/tutorials/logs/logs.md](docs/source/tutorials/logs/logs.md)
- [docs/source/tutorials/logs/logs_zh.md](docs/source/tutorials/logs/logs_zh.md)
- [lzero/entry/__init__.py](lzero/entry/__init__.py)
- [lzero/mcts/buffer/game_buffer_sampled_unizero.py](lzero/mcts/buffer/game_buffer_sampled_unizero.py)
- [lzero/policy/muzero_multitask.py](lzero/policy/muzero_multitask.py)
- [lzero/policy/sampled_muzero.py](lzero/policy/sampled_muzero.py)
- [lzero/policy/sampled_unizero_multitask.py](lzero/policy/sampled_unizero_multitask.py)
- [lzero/policy/unizero_multitask.py](lzero/policy/unizero_multitask.py)
- [lzero/policy/utils.py](lzero/policy/utils.py)

</details>



This document covers the logging and monitoring system in LightZero, detailing how the framework records training progress, evaluates agent performance, and provides visualization tools for analysis.

## Overview

LightZero provides a comprehensive logging and monitoring system that captures essential metrics throughout the reinforcement learning training process. It generates detailed logs and visualizations to help track progress, identify issues, and optimize performance.

The logging system records:
- **Collection process metrics**: Environment interactions and MCTS search statistics.
- **Evaluation results**: Periodic assessment of agent performance on fresh environments.
- **Learning progress**: Loss values (policy, value, reward, consistency), learning rates, and neural network health (e.g., dormant neuron ratios).
- **Model checkpoints**: Periodic saves and high-watermark "best" models.

Sources: [docs/source/tutorials/logs/logs.md:1-32](), [docs/source/tutorials/logs/logs_zh.md:1-32]()

## Logger System Architecture

The logging system is distributed across the primary workers of the framework. Each worker is responsible for its own telemetry, which is then aggregated by the primary process (rank 0).

```mermaid
flowchart TD
    subgraph "Workers"
        Collector["MuZeroCollector"]
        Evaluator["MuZeroEvaluator"]
        Learner["Learner"]
        Buffer["GameBuffer"]
    end

    subgraph "Logger Interfaces"
        TextLogger["Text Logger\n(Terminal/File Output)"]
        TBLogger["TensorBoard Logger\n(Events File)"]
        WandbLogger["Wandb Logger\n(Cloud Sync)"]
    end

    subgraph "Storage"
        LogFiles["Log Files (.txt)"]
        TBEvents["events.out.tfevents"]
        Checkpoints["Checkpoints (.pth.tar)"]
    end

    Collector --> TextLogger
    Collector --> TBLogger
    Evaluator --> TextLogger
    Evaluator --> TBLogger
    Learner --> TextLogger
    Learner --> TBLogger
    Buffer --> TextLogger

    TextLogger --> LogFiles
    TBLogger --> TBEvents
    TBLogger -.-> WandbLogger
    Learner --> Checkpoints
```

Sources: [lzero/worker/muzero_collector.py:58-83](), [lzero/worker/muzero_evaluator.py:78-92](), [docs/source/tutorials/logs/logs.md:101-103]()

## Directory Structure

LightZero organizes output files into a standardized directory structure within the experiment folder defined in the configuration.

```markdown
experiment_name/
├── ckpt/
│   ├── ckpt_best.pth.tar          # Best performance model
│   └── iteration_1000.pth.tar     # Periodic checkpoint
├── log/
│   ├── buffer/
│   │   └── buffer_logger.txt      # Buffer status/memory usage
│   ├── collector/
│   │   └── collector_logger.txt   # Interaction metrics
│   ├── evaluator/
│   │   └── evaluator_logger.txt   # Performance metrics
│   ├── learner/
│   │   └── learner_logger.txt     # Training losses/NN stats
│   └── serial/
│       └── events.out.tfevents... # TensorBoard data
├── total_config.py                # Raw configuration
└── formatted_total_config.py      # Readable configuration
```

Sources: [docs/source/tutorials/logs/logs.md:6-28](), [docs/source/tutorials/logs/logs_zh.md:6-28]()

## Key Metrics and Log Analysis

### Collector Metrics
The `MuZeroCollector` logs data gathered during the collection phase, including MCTS-specific exploration metrics.

| Metric | Code Entity | Description |
|:---|:---|:---|
| `reward_mean` | `reward_mean` | Average reward obtained in the collection stage. |
| `visit_entropy` | `visit_entropy` | Entropy of the MCTS root node visit distribution. |
| `envstep_count` | `envstep_count` | Steps collected in the current stage. |
| `avg_envstep_per_sec` | `avg_envstep_per_sec` | Collection throughput speed. |

Sources: [docs/source/tutorials/logs/logs.md:36-52](), [lzero/worker/muzero_collector.py:338-351]()

### Learner Metrics
The Learner provides deep insights into the optimization process and model internal state.

| Metric | Description |
|:---|:---|
| `total_loss_avg` | Weighted sum of all MuZero/UniZero loss components. |
| `policy_loss_avg` | Cross-entropy between MCTS policy and network policy. |
| `value_loss_avg` | Error in value prediction (usually using scalar transform). |
| `consistency_loss_avg` | Error between predicted and actual latent states (EfficientZero/MuZero). |
| `dormant_ratio_dynamics_avg` | Percentage of inactive neurons in the dynamics network. |
| `cur_lr_avg` | Current learning rate after scheduler adjustments. |

Sources: [docs/source/tutorials/logs/logs.md:77-99](), [lzero/policy/muzero_multitask.py:116-117]()

## Multi-Task Monitoring
For multi-task algorithms like `UniZeroMTPolicy` or `MuZeroMTPolicy`, the logging system tracks individual task performance using a task-ID mapping.

```python
# From lzero/policy/muzero_multitask.py
def generate_task_loss_dict(multi_task_losses: List[float], task_name_template: str, task_id: int) -> Dict[str, float]:
    task_loss_dict = {}
    for task_idx, task_loss in enumerate(multi_task_losses):
        task_name = task_name_template.format(task_idx + task_id)
        task_loss_dict[task_name] = task_loss.item() if hasattr(task_loss, 'item') else task_loss
    return task_loss_dict
```

Sources: [lzero/policy/muzero_multitask.py:29-48](), [lzero/policy/unizero_multitask.py:29-48]()

## Visualization and Checkpoint Management

### TensorBoard and WandB
LightZero integrates with `TensorBoard` by default. When `use_wandb` is set to `True` in the `main_config`, the system automatically syncs these metrics to the Weights & Biases dashboard.

- **Softmax Visualization**: The utility `visualize_avg_softmax` can be used to export bar plots of average policy distributions to `avg_softmax_probabilities.png`. [lzero/policy/utils.py:114-138]()
- **Accuracy Metrics**: `calculate_topk_accuracy` is used to monitor how well the model predicts the MCTS-selected actions. [lzero/policy/utils.py:141-165]()

### Checkpoint Flow
Checkpoints are managed by the `MuZeroEvaluator`. A checkpoint is saved as `ckpt_best.pth.tar` only when the `eval_episode_return_mean` exceeds the previous `_max_eval_reward`.

```mermaid
sequenceDiagram
    participant Evaluator as MuZeroEvaluator
    participant Model as PolicyModel
    participant Disk as FileSystem

    Evaluator->>Model: Run evaluation episodes
    Model-->>Evaluator: Return rewards
    Evaluator->>Evaluator: Calculate reward_mean
    alt reward_mean > max_eval_reward
        Evaluator->>Disk: Save ckpt_best.pth.tar
        Evaluator->>Evaluator: Update max_eval_reward
    end
    Note over Evaluator, Disk: Periodic saves occur via Learner iterations
```

Sources: [lzero/worker/muzero_evaluator.py:456-459](), [docs/source/tutorials/logs/logs.md:106-111]()

## Logging Configuration Parameters

The following parameters in `policy.learn` and `policy.eval` control logging behavior:

- `use_wandb`: (bool) Whether to enable WandB sync. [docs/source/tutorials/config/config.md:69]()
- `collect_print_freq`: (int) Interval for printing collector logs to terminal. [docs/source/tutorials/config/config.md:62]()
- `eval_freq`: (int) Frequency of evaluation iterations. [docs/source/tutorials/config/config.md:96]()
- `monitor_extra_statistics`: (bool) Whether to calculate additional stats like dormant ratios or entropy. [lzero/policy/sampled_muzero.py:96]()

Sources: [docs/source/tutorials/config/config.md:62-96](), [lzero/policy/sampled_muzero.py:74-104]()

---

# Page: Agent API and HuggingFace Integration

# Agent API and HuggingFace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lzero/agent/__init__.py](lzero/agent/__init__.py)
- [lzero/agent/config/__init__.py](lzero/agent/config/__init__.py)
- [lzero/agent/config/muzero/__init__.py](lzero/agent/config/muzero/__init__.py)
- [lzero/agent/config/muzero/gym_cartpole_v0.py](lzero/agent/config/muzero/gym_cartpole_v0.py)
- [lzero/agent/mcts_tictactoe.py](lzero/agent/mcts_tictactoe.py)
- [lzero/agent/mcts_tictactoe_zh.py](lzero/agent/mcts_tictactoe_zh.py)
- [lzero/agent/muzero.py](lzero/agent/muzero.py)
- [zoo/board_games/gomoku/entry/gomoku_alphazero_eval.py](zoo/board_games/gomoku/entry/gomoku_alphazero_eval.py)
- [zoo/board_games/mcts_bot.py](zoo/board_games/mcts_bot.py)
- [zoo/board_games/tictactoe/entry/tictactoe_alphazero_eval.py](zoo/board_games/tictactoe/entry/tictactoe_alphazero_eval.py)
- [zoo/board_games/tictactoe/entry/tictactoe_muzero_eval.py](zoo/board_games/tictactoe/entry/tictactoe_muzero_eval.py)
- [zoo/box2d/lunarlander/entry/lunarlander_eval.py](zoo/box2d/lunarlander/entry/lunarlander_eval.py)
- [zoo/classic_control/cartpole/entry/cartpole_eval.py](zoo/classic_control/cartpole/entry/cartpole_eval.py)
- [zoo/game_2048/entry/2048_eval.py](zoo/game_2048/entry/2048_eval.py)

</details>



The LightZero Agent API provides a high-level, object-oriented interface for interacting with MCTS-based reinforcement learning algorithms. It simplifies the transition from training to deployment and enables seamless integration with the HuggingFace Model Zoo for sharing and downloading pre-trained models.

## Overview of the Agent API

The Agent API encapsulates the complexity of the underlying training pipelines, policy management, and environment orchestration. It is designed for users who want to use LightZero algorithms like MuZero, AlphaZero, or EfficientZero with minimal boilerplate code.

Key classes in this layer include:
- `MuZeroAgent`: High-level wrapper for the MuZero algorithm [lzero/agent/muzero.py:29-42]().
- `AlphaZeroAgent`: High-level wrapper for AlphaZero [lzero/agent/__init__.py:1]().
- `EfficientZeroAgent`: High-level wrapper for EfficientZero [lzero/agent/__init__.py:2]().
- `GumbelMuZeroAgent`, `SampledAlphaZeroAgent`, `SampledEfficientZeroAgent`: Specialized variants for sampled actions or Gumbel search [lzero/agent/__init__.py:3-6]().

### Data Flow and Architecture
The Agent API bridges the gap between the low-level `Policy` and `Worker` components and the end-user. It manages the lifecycle of `Learner`, `Collector`, and `Evaluator` internally.

### Agent-Policy Interaction Diagram
The following diagram illustrates how the `MuZeroAgent` coordinates internal DI-engine and LightZero components.

**Title: MuZeroAgent Component Orchestration**
```mermaid
graph TD
    subgraph "Agent Layer"
        Agent["MuZeroAgent"]
    end

    subgraph "Core Components"
        Policy["MuZeroPolicy"]
        Learner["BaseLearner"]
        Collector["MuZeroCollector"]
        Evaluator["MuZeroEvaluator"]
        Buffer["MuZeroGameBuffer"]
    end

    subgraph "Environment Layer"
        EnvManager["EnvManager (Subprocess/Base)"]
    end

    Agent -->|"initializes"| Policy
    Agent -->|"coordinates"| Learner
    Agent -->|"manages"| Collector
    Agent -->|"manages"| Evaluator
    
    Collector -->|"collects data"| Buffer
    Buffer -->|"provides samples"| Learner
    Learner -->|"updates weights"| Policy
    Evaluator -->|"tests"| Policy
    
    Collector -->|"interacts"| EnvManager
    Evaluator -->|"interacts"| EnvManager
```
Sources: [lzero/agent/muzero.py:119-124](), [lzero/agent/muzero.py:155-165](), [lzero/agent/muzero.py:21-26]()

---

## Key Interfaces and Methods

### Initialization
The `MuZeroAgent` can be initialized using an `env_id`, a custom `model`, or a specific configuration `cfg`. It automatically maps `env_id` to supported configurations if not explicitly provided [lzero/agent/muzero.py:75-87]().

```python
# Example initialization
agent = MuZeroAgent(env_id="CartPole-v0", exp_name="CartPole-Exp")
```

### Training
The `train()` method executes the complete RL loop, including random collection, environment interaction, and model optimization [lzero/agent/muzero.py:126-140](). It handles the setup of `MuZeroGameBuffer` and manages the `update_per_collect` logic [lzero/agent/muzero.py:176-180]().

### Deployment and Evaluation
- `deploy()`: Used for running the agent in "inference" mode. It can save replays as GIFs or videos for visualization [lzero/agent/muzero.py:261-265]().
- `batch_evaluate()`: Facilitates evaluating the agent across multiple environments or seeds to obtain statistically significant performance metrics [lzero/agent/muzero.py:228-232]().

### Code Entity Mapping
The following diagram maps the logical "Agent Operations" to the specific classes and methods implemented in the codebase.

**Title: Agent Operation to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Operation"
        StartTrain["Start Training"]
        RunInference["Run Inference/Deployment"]
        LoadWeights["Load Pretrained Weights"]
    end

    subgraph "Code Entity Space"
        TrainMethod["MuZeroAgent.train()"]
        DeployMethod["MuZeroAgent.deploy()"]
        LoadDict["MuZeroPolicy.learn_mode.load_state_dict()"]
        SupportedCfg["supported_env_cfg"]
    end

    StartTrain --> TrainMethod
    RunInference --> DeployMethod
    LoadWeights --> LoadDict
    
    TrainMethod -.->|"uses"| SupportedCfg
```
Sources: [lzero/agent/muzero.py:126-129](), [lzero/agent/muzero.py:261-264](), [lzero/agent/muzero.py:121-122](), [lzero/agent/config/muzero/__init__.py:11-20]()

---

## HuggingFace Integration

LightZero integrates with the HuggingFace Model Zoo via the `huggingface_ding` library. This allows users to download pre-trained model weights and their corresponding configurations with a single command.

### Workflow for HuggingFace Integration
1. **Pull Model**: Use `pull_model_from_hub` to retrieve the `policy_state_dict` and `cfg` [lzero/agent/config/muzero/gym_cartpole_v0.py:87-90]().
2. **Instantiate Agent**: Pass the retrieved state dict and config into the `MuZeroAgent` [lzero/agent/config/muzero/gym_cartpole_v0.py:93-98]().
3. **Deploy/Fine-tune**: Use the agent for immediate deployment or further training [lzero/agent/config/muzero/gym_cartpole_v0.py:101-104]().

### Integration Example
The integration is typically demonstrated using standard environments like CartPole:

| Component | Description |
| :--- | :--- |
| **Repo ID** | `OpenDILabCommunity/CartPole-v0-MuZero` |
| **Helper Function** | `pull_model_from_hub` |
| **State Loading** | `agent.policy.learn_mode.load_state_dict(policy_state_dict)` |

Sources: [lzero/agent/config/muzero/gym_cartpole_v0.py:79-104](), [lzero/agent/muzero.py:120-122]()

---

## Evaluation Entry Points

While the Agent API provides a high-level `deploy` method, LightZero also includes dedicated evaluation scripts in the `zoo` directory for various environments. These scripts use `eval_muzero` or `eval_alphazero` entry points to perform rigorous testing.

### Evaluation Parameters
Standard evaluation scripts (e.g., for CartPole, LunarLander, or 2048) configure the following:
- `num_episodes_each_seed`: Number of episodes per random seed [zoo/classic_control/cartpole/entry/cartpole_eval.py:25]().
- `env_manager.type`: Set to `'base'` for visualization/rendering [zoo/box2d/lunarlander/entry/lunarlander_eval.py:27-32]().
- `save_replay_gif`: Enables visual output for qualitative analysis [zoo/game_2048/entry/2048_eval.py:32-35]().

### Evaluation Process Flow
1. **Config Compilation**: `main_config` and `create_config` are merged.
2. **Model Loading**: The `model_path` (pointing to a `.pth.tar` file) is loaded into the policy [zoo/classic_control/cartpole/entry/cartpole_eval.py:20-21]().
3. **Execution**: The `eval_muzero` function runs the specified number of episodes and returns mean rewards [zoo/classic_control/cartpole/entry/cartpole_eval.py:38-44]().

Sources: [zoo/classic_control/cartpole/entry/cartpole_eval.py:1-44](), [zoo/box2d/lunarlander/entry/lunarlander_eval.py:1-64](), [zoo/game_2048/entry/2048_eval.py:1-51]()

---

# Page: Developer Information

# Developer Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/badge.yml](.github/workflows/badge.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_test.yml](.github/workflows/release_test.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [lzero/mcts/tests/test_game_buffer.py](lzero/mcts/tests/test_game_buffer.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



This section provides comprehensive information for developers who wish to contribute to LightZero, extend its functionality, or understand its internal build and deployment processes. It covers the installation and setup procedures, the Cython-based build system, and the CI/CD pipeline that ensures code quality and automates releases.

**Scope**: This page provides an overview of the development infrastructure and workflows. For detailed information on specific topics, see:
- [Installation and Setup](#6.1) — Complete guide to setting up a development environment
- [Build System and Cython](#6.2) — In-depth explanation of the compilation process and Cython extensions
- [CI/CD Pipeline](#6.3) — Detailed documentation of automated testing and release workflows
- [Loss Landscape Visualization](#6.4) — Toolkit for analyzing neural network optimization geometry

## Development Workflow Overview

The LightZero development workflow follows a standard open-source model with automated quality checks and multi-platform builds. The following diagram illustrates the complete development lifecycle:

```mermaid
graph TB
    Dev["Developer<br/>Local Development"]
    
    subgraph "Local Environment"
        Clone["git clone<br/>LightZero"]
        Install["pip install -e .<br/>setup.py"]
        Code["Code Changes"]
        Test["make clean build unittest"]
        Commit["git commit & push"]
    end
    
    subgraph "GitHub Repository"
        MainBranch["main branch"]
        DevBranch["dev/* branches"]
        FixBranch["fix/* branches"]
        Release["Release Tag"]
    end
    
    subgraph "CI: test.yml"
        TriggerTest["Trigger on push<br/>main, dev/*, fix/*"]
        MatrixTest["Test Matrix<br/>OS: self-hosted, macos-15<br/>Python: 3.8, 3.9, 3.10"]
        RunTests["make clean build unittest"]
        Codecov["Upload to Codecov"]
    end
    
    subgraph "CD: release.yml"
        TriggerRelease["Trigger on<br/>release published"]
        SourceBuild["source_build job<br/>ubuntu-20.04, Python 3.8.17"]
        WheelBuild["wheel_build job<br/>Multi-platform matrix"]
        WheelAggregate["wheel_aggregate job"]
        Publish["wheel_publish job<br/>PyPI & GitHub Release"]
    end
    
    Dev --> Clone
    Clone --> Install
    Install --> Code
    Code --> Test
    Test --> Commit
    Commit --> MainBranch
    Commit --> DevBranch
    Commit --> FixBranch
    
    MainBranch --> TriggerTest
    DevBranch --> TriggerTest
    FixBranch --> TriggerTest
    TriggerTest --> MatrixTest
    MatrixTest --> RunTests
    RunTests --> Codecov
    
    Release --> TriggerRelease
    TriggerRelease --> SourceBuild
    TriggerRelease --> WheelBuild
    SourceBuild --> WheelAggregate
    WheelBuild --> WheelAggregate
    WheelAggregate --> Publish
```

**Development Cycle**: Developers clone the repository, install dependencies in editable mode, make changes, run local tests using `make unittest`, and push to feature branches. Automated CI testing validates the changes, and successful releases trigger the CD pipeline to build and publish packages.

Sources: [README.md:180-217](), [.github/workflows/test.yml:1-111](), [.github/workflows/release.yml:1-232]()

## Repository Structure for Developers

Understanding the repository structure is essential for contributing to LightZero. The following table outlines the key directories and files relevant to development:

| Path | Purpose | Key Files |
|------|---------|-----------|
| `lzero/` | Core framework implementation | Policy, model, MCTS, buffer implementations |
| `zoo/` | Environment implementations and configurations | Environment wrappers, configs for 20+ environments |
| `.github/workflows/` | CI/CD pipeline definitions | `test.yml`, `release.yml`, `release_test.yml`, `badge.yml` |
| `setup.py` | Build configuration | Cython extension setup, dependency management |
| `requirements.txt` | Core runtime dependencies | PyTorch, DI-engine, NumPy, etc. |
| `requirements-build.txt` | Build-time dependencies | Cython, setuptools, wheel |
| `requirements-test.txt` | Testing dependencies | pytest, coverage tools |
| `Dockerfile` | Docker image definition | Ubuntu 20.04 + Python 3.8 environment |
| `Makefile` | Build automation | `clean`, `build`, `unittest`, `zip` targets |
| `CHANGELOG.md` | Version history | Release notes for each version |

Sources: [README.md:112-136](), [setup.py:1-145](), [zoo/README.md:1-43]()

## Build System Architecture

LightZero uses a hybrid build system that combines pure Python code with Cython-compiled C++ extensions for performance-critical components. The build process is orchestrated by `setup.py` and utilizes platform-specific compilation flags.

```mermaid
graph TB
    subgraph "setup.py Build Configuration"
        EntryPoint["setup.py"]
        
        subgraph "Dependency Discovery"
            LoadReq["_load_req()<br/>Parse requirements*.txt"]
            ReqPattern["_REQ_PATTERN<br/>Match requirements-*.txt"]
            CoreReq["requirements.txt"]
            GroupReq["requirements-build.txt<br/>requirements-test.txt"]
        end
        
        subgraph "Cython Extension Discovery"
            FindPyx["find_pyx()<br/>Locate *.pyx in lzero/ and zoo/"]
            FindExt["find_cython_extensions()<br/>Create Extension objects"]
            CompileFlags["Platform-specific flags<br/>Win: /std:c++11<br/>Linux/Mac: -std=c++11"]
            IncludeDirs["include_dirs<br/>numpy, Python.h"]
        end
        
        subgraph "Cython Compilation"
            Cythonize["cythonize()<br/>language_level=3<br/>linetrace=LINETRACE"]
            ExtModules["ext_modules<br/>Compiled .so/.pyd"]
        end
        
        subgraph "Package Discovery"
            FindPackages["find_packages()<br/>lzero, lzero.*<br/>zoo, zoo.*"]
            PackageData["package_data<br/>*.yaml files"]
        end
    end
    
    EntryPoint --> LoadReq
    LoadReq --> CoreReq
    LoadReq --> GroupReq
    
    EntryPoint --> FindPyx
    FindPyx --> FindExt
    FindExt --> CompileFlags
    FindExt --> IncludeDirs
    CompileFlags --> Cythonize
    IncludeDirs --> Cythonize
    Cythonize --> ExtModules
    
    EntryPoint --> FindPackages
    FindPackages --> PackageData
    
    Setup["setup()<br/>name='LightZero'<br/>version='0.2.0'"]
    
    CoreReq --> Setup
    GroupReq --> Setup
    ExtModules --> Setup
    FindPackages --> Setup
    PackageData --> Setup
```

**Key Functions**:
- `find_pyx()` at [setup.py:62-76](): Recursively discovers all `.pyx` files in `lzero/` and `zoo/` directories.
- `find_cython_extensions()` at [setup.py:79-94](): Creates `Extension` objects for each `.pyx` file with C++11 compilation flags.
- `_load_req()` at [setup.py:36-38](): Parses dependency files like `requirements.txt`.

**Compilation Process**: The build system compiles Cython files to C++ with `language_level=3`, includes NumPy and Python headers, and applies platform-specific C++11 flags. The `LINETRACE` environment variable enables line tracing for coverage analysis during testing.

Sources: [setup.py:12-145](), [README.md:180-193]()

## CI/CD Pipeline Architecture

LightZero employs a comprehensive CI/CD pipeline that ensures code quality through automated testing and streamlines the release process with multi-platform wheel building.

```mermaid
graph TB
    subgraph "CI: test.yml Workflow"
        PushTrigger["Push Event<br/>branches: main, dev/*, fix/*"]
        
        TestMatrix["Test Matrix<br/>os: self-hosted, macos-15<br/>python: 3.8, 3.9, 3.10"]
        
        subgraph "Setup Steps"
            SetupPython["actions/setup-python"]
            InstallSystemDeps["Linux: clang, boost, opencv<br/>macOS: llvm, opencv"]
            InstallPyDeps["pip install<br/>requirements.txt<br/>requirements-build.txt<br/>requirements-test.txt"]
            InstallDIEngine["pip install DI-engine<br/>from GitHub main"]
        end
        
        RunUnittest["make clean build unittest<br/>CI=true, LINETRACE=1"]
        UploadCoverage["codecov/codecov-action<br/>MacOS only"]
    end
    
    subgraph "CD: release.yml Workflow"
        ReleaseTrigger["Release Published Event<br/>or workflow_dispatch"]
        
        subgraph "source_build Job"
            SrcOS["ubuntu-20.04<br/>python: 3.8.17"]
            MakeZip["make zip<br/>Build source distribution"]
            UploadSrc["Upload artifact<br/>build-artifacts-source"]
        end
        
        subgraph "wheel_build Job"
            WheelMatrix["Matrix<br/>os: ubuntu-20.04, macos-15<br/>python: 3.7-3.11<br/>arch: x86_64, arm64, aarch64"]
            SetupQEMU["docker/setup-qemu-action<br/>Linux cross-arch"]
            Cibuildwheel["cibuildwheel@v2.11.4<br/>CIBW_SKIP: pp* *musllinux*<br/>CIBW_ARCHS: matrix.architecture"]
            UploadWheel["Upload artifacts<br/>per OS-Python-Arch"]
        end
        
        subgraph "wheel_aggregate Job"
            DownloadAll["Download all wheel artifacts"]
            AggregateWheels["Aggregate to single dir"]
            UploadCombined["Upload unified artifact<br/>build-artifacts-wheels"]
        end
        
        subgraph "wheel_publish Job"
            DownloadUnified["Download unified wheels"]
            PublishGitHub["svenstaro/upload-release-action<br/>Upload to GitHub Release"]
            PublishPyPI["pypa/gh-action-pypi-publish<br/>Publish to PyPI"]
        end
    end
    
    PushTrigger --> TestMatrix
    TestMatrix --> SetupPython
    SetupPython --> InstallSystemDeps
    InstallSystemDeps --> InstallPyDeps
    InstallPyDeps --> InstallDIEngine
    InstallDIEngine --> RunUnittest
    RunUnittest --> UploadCoverage
    
    ReleaseTrigger --> SrcOS
    ReleaseTrigger --> WheelMatrix
    
    SrcOS --> MakeZip
    MakeZip --> UploadSrc
    
    WheelMatrix --> SetupQEMU
    SetupQEMU --> Cibuildwheel
    Cibuildwheel --> UploadWheel
    
    UploadSrc --> DownloadAll
    UploadWheel --> DownloadAll
    DownloadAll --> AggregateWheels
    AggregateWheels --> UploadCombined
    
    UploadCombined --> DownloadUnified
    DownloadUnified --> PublishGitHub
    DownloadUnified --> PublishPyPI
```

**CI Testing Workflow** ([.github/workflows/test.yml]()):
- Triggers on pushes to `main`, `dev/*`, `fix/*` branches.
- Runs on self-hosted Linux and `macos-15` runners.
- Tests Python 3.8, 3.9, and 3.10.
- Installs system dependencies: `clang`, `libboost-python-dev`, `libeigen3-dev`, `libopencv-dev` (Linux); `llvm`, `opencv` (macOS).
- Installs DI-engine from GitHub main branch at [.github/workflows/test.yml:84]().
- Executes `make clean build unittest` with coverage enabled.
- Uploads coverage to Codecov for macOS runs only.

**CD Release Workflow** ([.github/workflows/release.yml]()):
- Triggers on release publication or manual workflow dispatch.
- **source_build job**: Creates source distribution on Ubuntu 20.04 with Python 3.8.17 using `make zip`.
- **wheel_build job**: Builds binary wheels for multiple platforms using `cibuildwheel`:
  - Linux: x86_64, aarch64 (via QEMU).
  - macOS: x86_64, arm64.
  - Python versions: 3.7-3.11.
  - Skips PyPy and musllinux builds via `CIBW_SKIP` at [.github/workflows/release.yml:97]().
- **wheel_aggregate job**: Downloads all wheel artifacts and combines them into a unified artifact.
- **wheel_publish job**: Publishes to both GitHub Releases and PyPI.

Sources: [.github/workflows/test.yml:1-111](), [.github/workflows/release.yml:1-232](), [.github/workflows/release_test.yml:1-144](), [.github/workflows/badge.yml:1-49]()

## Platform Support and Compatibility

LightZero supports multiple platforms with varying levels of maturity:

| Platform | Support Status | Notes |
|----------|----------------|-------|
| **Linux** | ✅ Full Support | Primary development platform; self-hosted CI runner |
| **macOS** | ✅ Full Support | Tested on macos-15; supports both x86_64 and arm64 (M1/M2) |
| **Windows** | ⚠️ Limited | Compilation infrastructure in place but not officially supported yet |

**Platform-Specific Details**:
- **Linux**: Uses system packages for dependencies (`clang`, `libboost-python-dev`, `libeigen3-dev`, `libopencv-dev`) installed via apt at [.github/workflows/test.yml:37-42]().
- **macOS**: Uses Homebrew for dependencies (`llvm`, `opencv`) at [.github/workflows/test.yml:64-68]().
- **Cross-compilation**: QEMU is used for Linux aarch64 builds at [.github/workflows/release.yml:89-93]().

**Python Version Support**: LightZero officially supports Python 3.7 through 3.11 as specified in [setup.py:119]() and [.github/workflows/release.yml:57-62]().

Sources: [README.md:190-193](), [setup.py:48-59](), [.github/workflows/test.yml:20-68]()

## Docker-Based Development

LightZero provides a Docker image for consistent development environments. The Dockerfile creates an Ubuntu 20.04-based image with Python 3.8 and all necessary dependencies pre-installed.

**Docker Usage**:
1. Build the image: `docker build -t ubuntu-py38-lz:latest -f ./Dockerfile .`
2. Run a container: `docker run -dit --rm ubuntu-py38-lz:latest /bin/bash`
3. Execute code: `python ./LightZero/zoo/classic_control/cartpole/config/cartpole_muzero_config.py`

The Docker approach is particularly useful for developers who want to avoid platform-specific configuration issues or need a reproducible environment for testing.

Sources: [README.md:194-217]()

## Environment Variables and Build Flags

The build system and CI/CD pipeline use several environment variables to control behavior:

| Variable | Purpose | Values | Used In |
|----------|---------|--------|---------|
| `LINETRACE` | Enable line tracing for coverage | `1` or unset | [setup.py:97](), [.github/workflows/test.yml:98]() |
| `CI` | Indicate CI environment | `true` or unset | [.github/workflows/test.yml:97]() |
| `CIBW_SKIP` | Skip wheel builds | `"pp* *musllinux*"` | [.github/workflows/release.yml:97]() |
| `CIBW_ARCHS` | Target architectures | `x86_64`, `arm64`, `aarch64` | [.github/workflows/release.yml:98]() |
| `CIBW_PROJECT_REQUIRES_PYTHON` | Python version constraint | `>=3.7` | [.github/workflows/release.yml:99]() |
| `CC` | C compiler | `clang` | [.github/workflows/test.yml:71]() |
| `CXX` | C++ compiler | `clang++` | [.github/workflows/test.yml:72]() |

Sources: [setup.py:97-98](), [.github/workflows/test.yml:69-99](), [.github/workflows/release.yml:95-99]()

## Dependency Management

LightZero uses a modular dependency system with multiple requirements files:

```mermaid
graph LR
    subgraph "Dependency Files"
        ReqMain["requirements.txt<br/>Core runtime deps<br/>PyTorch, DI-engine, etc."]
        ReqBuild["requirements-build.txt<br/>Build-time deps<br/>Cython, setuptools"]
        ReqTest["requirements-test.txt<br/>Testing deps<br/>pytest, coverage"]
        ReqOther["requirements-*.txt<br/>Optional feature groups"]
    end
    
    subgraph "setup.py Processing"
        LoadReq["_load_req(file)<br/>Parse each file"]
        Pattern["_REQ_PATTERN<br/>Match requirements-*.txt"]
        CoreDeps["install_requires<br/>Core dependencies"]
        GroupDeps["extras_require<br/>Optional dependencies"]
    end
    
    ReqMain --> LoadReq
    ReqBuild --> Pattern
    ReqTest --> Pattern
    ReqOther --> Pattern
    
    LoadReq --> CoreDeps
    Pattern --> GroupDeps
    
    CoreDeps --> Setup["setup()<br/>Package configuration"]
    GroupDeps --> Setup
```

**Installation Commands**:
- Core installation: `pip install -e .` (reads `requirements.txt`)
- With build dependencies: `pip install -r requirements-build.txt`
- With test dependencies: `pip install -r requirements-test.txt`
- Optional feature groups: `pip install -e .[group_name]`

The pattern matching at [setup.py:42-46]() automatically discovers all `requirements-*.txt` files and makes them available as optional extras.

Sources: [setup.py:36-46](), [.github/workflows/test.yml:76-86]()

## Getting Started as a Developer

To begin contributing to LightZero:

1. **Set up your environment**: Follow the detailed instructions in [Installation and Setup](#6.1).
2. **Understand the build system**: Review [Build System and Cython](#6.2) to learn about Cython compilation and performance optimization.
3. **Learn the CI/CD pipeline**: Study [CI/CD Pipeline](#6.3) to understand how testing and releases work.
4. **Explore the codebase**: Start with the core modules in `lzero/` (Policy, Model, MCTS) as documented in [Core Architecture](#2).
5. **Review environment wrappers**: Understand the environment interface through wrappers used in the zoo.

**Development Commands**:
```bash
# Install in editable mode
pip install -e .

# Build Cython extensions
make build

# Run tests
make unittest

# Clean build artifacts
make clean

# Create source distribution
make zip
```

Sources: [README.md:180-217](), [.github/workflows/test.yml:95-101]()

## Version History and Releases

LightZero follows semantic versioning with major releases documented in `CHANGELOG.md`. Key milestones include:

- **v0.2.0** (2025.04.09): Added MetaDrive, Jericho, DMC environments; Sampled MuZero/UniZero; Harmony Dream loss balance; Wandb support.
- **v0.1.0** (2024.07.12): UniZero and ReZero algorithms; SumToThree environment.
- **v0.0.5** (2024.04.12): Gumbel AlphaZero; Memory environments; visualization features.
- **v0.0.4** (2024.02.08): Agent configurations; replay video support.
- **v0.0.3** (2023.12.07): MiniGrid, Bsuite environments; RND+MuZero; Multi-Agent support.
- **v0.0.2** (2023.09.21): MuJoCo, 2048, Connect4; Gumbel MuZero; Stochastic MuZero; DDP support.
- **v0.0.1** (2023.04.14): Initial release.

Each release triggers the automated CD pipeline to build and publish packages to PyPI and GitHub Releases.

Sources: [CHANGELOG.md:1-134](), [README.md:31-45](), [setup.py:101]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.Dockerfile](.gitpod.Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [Dockerfile](Dockerfile)
- [lzero/entry/eval_muzero.py](lzero/entry/eval_muzero.py)
- [requirements-build.txt](requirements-build.txt)
- [requirements-doc.txt](requirements-doc.txt)
- [requirements-test.txt](requirements-test.txt)
- [requirements.txt](requirements.txt)
- [zoo/atari/entry/atari_eval.py](zoo/atari/entry/atari_eval.py)
- [zoo/atari/envs/atari_wrappers.py](zoo/atari/envs/atari_wrappers.py)
- [zoo/classic_control/pendulum/entry/pendulum_eval.py](zoo/classic_control/pendulum/entry/pendulum_eval.py)
- [zoo/metadrive/README.md](zoo/metadrive/README.md)
- [zoo/metadrive/config/metadrive_sampled_efficientzero_config.py](zoo/metadrive/config/metadrive_sampled_efficientzero_config.py)
- [zoo/metadrive/env/drive_env.py](zoo/metadrive/env/drive_env.py)
- [zoo/metadrive/env/metadrive_env.py](zoo/metadrive/env/metadrive_env.py)

</details>



This page provides detailed technical instructions for installing LightZero and its dependencies. LightZero is a lightweight, efficient toolkit that combines Monte Carlo Tree Search (MCTS) with Deep Reinforcement Learning (RL). It leverages a hybrid Python/C++ architecture to achieve high performance while maintaining ease of use.

## System Requirements

Before installing LightZero, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| **Operating Systems** | Linux (Ubuntu 20.04+ recommended) and macOS officially supported |
| **Python Version** | Python 3.8 to 3.11 |
| **Compiler** | C++ compiler with C++11 support (gcc, g++, or clang) |
| **Core Libraries** | `swig`, `git`, `gcc`, `g++` |

Sources: [.gitpod.Dockerfile:2-13](), [Dockerfile:24-35]()

## Installation Methods

### Installation from Source (Recommended)

Installing from source in "editable" mode is the preferred method for researchers and developers. This allows for immediate code modifications without re-installation.

```bash
# Clone the repository
git clone https://github.com/opendilab/LightZero.git
cd LightZero

# Install in editable mode with core dependencies
pip install -e .
```

Sources: [.gitpod.Dockerfile:26-30](), [Dockerfile:48-52]()

### Installation with Docker

LightZero provides a `Dockerfile` for creating isolated, reproducible environments. The image is based on Ubuntu 20.04 and pre-configures Python 3.8 and all necessary system-level compilers.

**Build Command:**
```bash
docker build -t ubuntu-py38-lz:latest -f ./Dockerfile .
```

**Run Command:**
```bash
docker run -dit --rm ubuntu-py38-lz:latest /bin/bash
```

Once inside the container, you can verify the installation by running a classic control example:
```bash
python ./LightZero/zoo/classic_control/cartpole/config/cartpole_muzero_config.py
```

Sources: [Dockerfile:1-52]()

## Dependencies Overview

The LightZero dependency tree is categorized into core execution, environment simulation, and development tools.

### Core and Environment Dependencies
The primary requirements are defined in `requirements.txt`. Key components include:
*   **`DI-engine>=0.5.3`**: The underlying reinforcement learning engine providing policy abstractions and distributed training utilities.
*   **`gymnasium[atari]>=1.0.0`**: The standard interface for reinforcement learning environments, specifically for Atari 57 support.
*   **`ale-py>=0.10.1`**: Arcade Learning Environment for Atari emulation.
*   **`numpy>=1.24.1,<2`**: High-performance numerical computation.
*   **`einops`**: For tensor manipulations in transformer-based models like UniZero.

Sources: [requirements.txt:1-17]()

### Development and Build Dependencies
For compiling C++ extensions and running tests, additional packages are required:
*   **Build**: `cython>=0.29`, `swig>=4.1.1`, `setuptools>=66.1.1`.
*   **Testing**: `pytest`, `pytest-cov`, `mock`.
*   **Documentation**: `sphinx`, `sphinx_rtd_theme`.

Sources: [requirements-build.txt:1-4](), [requirements-test.txt:1-16](), [requirements-doc.txt:1-10]()

## Dependency Architecture

The following diagram maps the relationship between system-level dependencies, Python libraries, and the internal LightZero modules.

```mermaid
graph TD
    subgraph "System Layer"
        GCC["gcc/g++"]
        SWIG["swig"]
        PYTHON["Python 3.8+"]
    end

    subgraph "Python Dependency Space"
        DI["DI-engine (Policy/Learner)"]
        GYM["Gymnasium (Env Interface)"]
        ALE["ale-py (Atari)"]
        NP["numpy (Numerical)"]
        TRANS["transformers (UniZero)"]
    end

    subgraph "LightZero Entity Space"
        LZERO_ENTRY["lzero.entry (eval_muzero)"]
        LZERO_WORKER["lzero.worker (MuZeroEvaluator)"]
        ZOO_ENV["zoo.atari.envs (AtariWrappers)"]
    end

    GCC --> LZERO_WORKER
    SWIG --> LZERO_WORKER
    PYTHON --> DI
    DI --> LZERO_ENTRY
    GYM --> ZOO_ENV
    ALE --> ZOO_ENV
    NP --> LZERO_WORKER
    TRANS --> LZERO_ENTRY
    LZERO_ENTRY --> LZERO_WORKER
```

Sources: [requirements.txt:1-5](), [lzero/entry/eval_muzero.py:10-16](), [zoo/atari/envs/atari_wrappers.py:7-12]()

## Installation Workflow

The installation process involves setting up the Python environment, resolving system-level dependencies for C++ extensions, and configuring environment-specific wrappers.

```mermaid
flowchart TD
    A["Start: git clone LightZero"] --> B["System Check: apt install gcc g++ swig"]
    B --> C["Python Setup: pip install --upgrade pip setuptools"]
    C --> D["Install Core: pip install -e ."]
    D --> E["Cython Compilation: Build C++ MCTS Extensions"]
    E --> F{"Environment Selection"}
    F -->|"Atari"| G["pip install gymnasium[atari] ale-py"]
    F -->|"MetaDrive"| H["pip install metadrive-simulator==0.3.0.1"]
    F -->|"Classic Control"| I["No extra steps"]
    G --> J["Verify: python zoo/atari/entry/atari_eval.py"]
    H --> K["Verify: python zoo/metadrive/env/drive_env.py"]
    I --> L["Verify: python zoo/classic_control/cartpole/config/cartpole_muzero_config.py"]
```

Sources: [Dockerfile:32-52](), [zoo/metadrive/README.md:1-5](), [zoo/atari/entry/atari_eval.py:4-20]()

## Environment-Specific Setup

### Atari Games
LightZero uses `gymnasium` and `ale-py` for Atari. It includes custom wrappers to convert `gymnasium` environments to the `gym` interface used by some legacy components.
*   **Key Function**: `wrap_lightzero` in `zoo/atari/envs/atari_wrappers.py` handles frame skipping, grayscale conversion, and reward clipping.

Sources: [zoo/atari/envs/atari_wrappers.py:109-162]()

### MetaDrive
For autonomous driving simulations, specific versions of MetaDrive and Panda3D are required:
```bash
pip install metadrive-simulator==0.3.0.1
pip install panda3d-simplepbr==0.9
```

Sources: [zoo/metadrive/README.md:1-5]()

## Troubleshooting

### Compilation Failures
If the installation fails during the "Building wheel for LightZero" stage, ensure `gcc` and `g++` are accessible in your PATH. On Ubuntu:
```bash
sudo apt-get update && sudo apt-get install -y gcc g++ swig
```

### Gymnasium/Gym Compatibility
LightZero bridges the gap between `gymnasium` and `gym` using the `GymnasiumToGymWrapper`. If you encounter observation shape errors, ensure this wrapper is applied in your environment creation script.

Sources: [zoo/atari/envs/atari_wrappers.py:139-140]()

### Evaluation Setup
To verify a successful setup with a pre-trained model, use the evaluation entry point:
```python
from lzero.entry import eval_muzero
# Requires a compiled policy and environment manager
returns_mean, returns = eval_muzero([main_config, create_config], seed=0, model_path=path)
```

Sources: [lzero/entry/eval_muzero.py:19-43](), [zoo/atari/entry/atari_eval.py:54-62]()

---

# Page: Build System and Cython

# Build System and Cython

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt](lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt)
- [lzero/mcts/ctree/ctree_alphazero/CMakeLists_mcts.txt](lzero/mcts/ctree/ctree_alphazero/CMakeLists_mcts.txt)
- [lzero/mcts/ctree/ctree_alphazero/CMakeLists_node.txt](lzero/mcts/ctree/ctree_alphazero/CMakeLists_node.txt)
- [lzero/mcts/ctree/ctree_efficientzero/ez_tree.pxd](lzero/mcts/ctree/ctree_efficientzero/ez_tree.pxd)
- [lzero/mcts/ctree/ctree_efficientzero/ez_tree.pyx](lzero/mcts/ctree/ctree_efficientzero/ez_tree.pyx)
- [lzero/mcts/ctree/ctree_efficientzero/lib/cnode.h](lzero/mcts/ctree/ctree_efficientzero/lib/cnode.h)
- [lzero/mcts/ctree/ctree_muzero/lib/cnode.h](lzero/mcts/ctree/ctree_muzero/lib/cnode.h)
- [lzero/mcts/ctree/ctree_muzero/mz_tree.pxd](lzero/mcts/ctree/ctree_muzero/mz_tree.pxd)
- [lzero/mcts/ctree/ctree_muzero/mz_tree.pyx](lzero/mcts/ctree/ctree_muzero/mz_tree.pyx)
- [lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pxd](lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pxd)
- [lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pyx](lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pyx)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



## Purpose and Scope

This page documents LightZero's build system, focusing on the Cython compilation process, platform-specific build configurations, and the automated wheel building pipeline. LightZero utilizes mixed heterogeneous computing programming to improve computational efficiency for the most time-consuming part of MCTS algorithms: the tree search itself [README.md:105-106]().

## Overview

LightZero uses **Cython** to compile performance-critical components written in `.pyx` files into C++ extensions. This compilation provides significant performance improvements for computationally intensive operations, particularly in the MCTS tree search implementations located in `lzero/mcts/ctree/` [README.zh.md:118-119]().

The build system accomplishes the following:
- Automatically discovers all `.pyx` files in the codebase [setup.py:62-76]().
- Compiles them to C++ with platform-specific optimizations [setup.py:48-60]().
- Creates Python extension modules (`.so` files on Linux/macOS, `.pyd` on Windows) [setup.py:85-92]().
- Packages them for distribution via PyPI [setup.py:12-144]().

**Key Performance Modules:** The C++ MCTS implementations (`ctree`) provide significant speedup over pure Python implementations (`ptree`) during tree search operations [README.zh.md:118-123]().

Sources: [setup.py:1-145](), [README.md:105-107](), [README.zh.md:118-123]()

## Setup.py Architecture

The build configuration is centralized in `setup.py`, which uses Python's `setuptools` and Cython's build tools to manage compilation.

```mermaid
graph TB
    setup["setup.py<br/>Main Build Script"]
    find_pyx["find_pyx()<br/>Discover .pyx Files"]
    find_ext["find_cython_extensions()<br/>Create Extension Objects"]
    cythonize["cythonize()<br/>Compile to C++"]
    
    setup --> find_pyx
    find_pyx --> find_ext
    find_ext --> cythonize
    
    pyx_files["*.pyx Files<br/>lzero/**/*.pyx<br/>zoo/**/*.pyx"]
    ext_objects["Extension Objects<br/>C++ settings<br/>Include paths<br/>Compile flags"]
    compiled["Compiled Extensions<br/>.so (Linux/macOS)<br/>.pyd (Windows)"]
    
    pyx_files --> find_pyx
    find_ext --> ext_objects
    cythonize --> compiled
    
    numpy["numpy.get_include()"]
    python_h["Python.h path<br/>get_python_inc()"]
    
    numpy --> ext_objects
    python_h --> ext_objects
```

Sources: [setup.py:62-94](), [setup.py:99-144]()

## Cython Extension Discovery

The build system uses two key functions to automatically locate and configure Cython extensions:

### find_pyx()

This function recursively walks the directory tree to find all `.pyx` files [setup.py:62-64]().

**Search Paths:**
- `lzero/` directory - Core algorithm implementations [setup.py:63]().
- `zoo/` directory - Environment-specific code (e.g., board games) [setup.py:70]().

**Returns:** List of absolute paths to all `.pyx` files [setup.py:76]().

### find_cython_extensions()

Converts discovered `.pyx` files into `Extension` objects for compilation [setup.py:79-85]().

**Process:**
1. Iterates through paths from `find_pyx()` [setup.py:81]().
2. Converts file paths to Python module names (e.g., `lzero/mcts/ctree/ctree_muzero/mz_tree.pyx` → `lzero.mcts.ctree.ctree_muzero.mz_tree`) [setup.py:82-84]().
3. Creates `Extension` object with:
   - Source file path [setup.py:86]().
   - Include directories (NumPy, Python headers) [setup.py:88]().
   - Language specification (`c++`) [setup.py:89]().
   - Platform-specific compile and link flags [setup.py:90-91]().

Sources: [setup.py:62-94]()

## Performance Optimization through C++ Extensions

The core of LightZero's efficiency lies in the C++ implementations of the MCTS tree. These are bridged to Python using Cython `.pxd` and `.pyx` files.

### MCTS Tree Implementation Mapping

| Algorithm | Python Wrapper (.pyx) | C++ Header (.h) | C++ Implementation (.cpp) |
| :--- | :--- | :--- | :--- |
| **MuZero** | `mz_tree.pyx` | `lib/cnode.h` | `lib/cnode.cpp` |
| **EfficientZero** | `ez_tree.pyx` | `lib/cnode.h` | `lib/cnode.cpp` |
| **Sampled EfficientZero** | `ezs_tree.pyx` | `lib/cnode.h` | `lib/cnode.cpp` |

```mermaid
graph LR
    subgraph "Python Space"
        PY_ROOT["Roots (Cython Class)"]
        PY_NODE["Node (Cython Class)"]
        PY_TRAV["batch_traverse (Function)"]
    end

    subgraph "C++ Space (Performance)"
        CPP_ROOT["tree::CRoots"]
        CPP_NODE["tree::CNode"]
        CPP_TRAV["tree::cbatch_traverse"]
    end

    PY_ROOT -- "wraps" --> CPP_ROOT
    PY_NODE -- "wraps" --> CPP_NODE
    PY_TRAV -- "calls" --> CPP_TRAV

    style CPP_ROOT stroke-dasharray: 5 5
    style CPP_NODE stroke-dasharray: 5 5
```

Sources: [lzero/mcts/ctree/ctree_muzero/mz_tree.pxd:32-49](), [lzero/mcts/ctree/ctree_efficientzero/lib/cnode.h:20-46](), [lzero/mcts/ctree/ctree_efficientzero/ez_tree.pyx:27-122](), [lzero/mcts/ctree/ctree_sampled_efficientzero/ezs_tree.pyx:38-120]()

## Platform-Specific Compilation Settings

The build system adapts compilation parameters based on the target platform to ensure C++11 compatibility [setup.py:48-51]().

| Platform | Compiler Standard | Compile Args | Link Args | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Windows** | Visual Studio | `/std:c++11` | `/std:c++11` | [setup.py:52-55]() |
| **Linux** | GCC/Clang | `-std=c++11` | `-std=c++11` | [setup.py:58-59]() |
| **macOS** | Clang | `-std=c++11` | `-std=c++11` | [setup.py:58-59]() |

### macOS Special Handling
On macOS, the build system specifically looks for Homebrew-installed Python paths to ensure headers are correctly located [setup.py:28-31]().

### Include Directories
The compilation requires headers from multiple sources:
- **NumPy**: `np.get_include()` [setup.py:27]().
- **Python**: `get_python_inc()` [setup.py:26]().

Sources: [setup.py:23-33](), [setup.py:48-60]()

## Cythonize Configuration

The `cythonize()` function converts `.pyx` files to C++ with specific settings:

**Invocation:** [setup.py:123-129]()

**Key Parameters:**
- `language_level`: `3` (Use Python 3 syntax) [setup.py:125]().
- `linetrace`: Controlled by `LINETRACE` environment variable [setup.py:97-98]().
- `compiler_directives`: Passes the linetrace flag to enable performance profiling and coverage [setup.py:126-128]().

## CMake Support for AlphaZero
While most extensions use `setup.py`, the AlphaZero C++ implementation also includes `CMakeLists.txt` for standalone or integrated C++ builds [lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt:1-30]().

- **Requirements**: CMake 3.4 - 3.18 [lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt:3]().
- **Dependencies**: `pybind11` and `Python3` [lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt:10-13]().
- **Module**: Creates `mcts_alphazero` from `mcts_alphazero.cpp` and `node_alphazero.cpp` [lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt:17]().

Sources: [lzero/mcts/ctree/ctree_alphazero/CMakeLists.txt:1-30]()

## Build Verification

The package defines its identity and versioning in `lzero/config/meta.py`, which is then utilized by `setup.py` [lzero/config/meta.py:7-13]().

- **Package Name**: `LightZero` [setup.py:100]().
- **Version**: `0.2.0` [setup.py:101]().
- **Python Requirements**: `>=3.7` [setup.py:119]().
- **OS Classifiers**: Linux and macOS are explicitly supported in the build metadata [setup.py:134-136]().

Sources: [lzero/config/meta.py:1-20](), [setup.py:99-144]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/badge.yml](.github/workflows/badge.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_test.yml](.github/workflows/release_test.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/Makefile](docs/Makefile)
- [docs/source/api_doc/config/index.rst](docs/source/api_doc/config/index.rst)
- [docs/source/api_doc/entry/index.rst](docs/source/api_doc/entry/index.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [lzero/mcts/tests/test_game_buffer.py](lzero/mcts/tests/test_game_buffer.py)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for LightZero. The CI/CD system automates testing, building, and publishing workflows using GitHub Actions. It ensures code quality through automated testing across multiple platforms and Python versions, and handles the release process including building platform-specific wheels and publishing to PyPI.

For information about the build system and Cython compilation, see [6.2 Build System and Cython](). For installation methods, see [6.1 Installation and Setup]().

## Workflow Overview

LightZero implements five GitHub Actions workflows:

| Workflow | File | Triggers | Purpose |
|----------|------|----------|---------|
| Code Test | `.github/workflows/test.yml` | Push to main/dev/fix branches | Run unit tests and upload coverage |
| Package Release | `.github/workflows/release.yml` | Release published or manual dispatch | Build and publish to PyPI and GitHub Releases |
| Release Test | `.github/workflows/release_test.yml` | Manual dispatch | Test release pipeline without publishing |
| Badge Creation | `.github/workflows/badge.yml` | Push to main/badge/doc/dev branches | Generate code statistics badges |
| Deploy Docs | `.github/workflows/deploy.yml` | Push to main branch | Deploy Sphinx documentation to GitHub Pages |

### Workflow Trigger and Execution Flow

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main/dev/fix branches"]
        ReleaseEvent["Release Published"]
        ManualDispatch["workflow_dispatch"]
    end
    
    subgraph "test.yml"
        TestJob["unittest job"]
        TestMatrix["Matrix: OS (self-hosted, macos-15)<br/>Python (3.8, 3.9, 3.10)"]
        TestSteps["Steps:<br/>1. System setup<br/>2. Install dependencies<br/>3. Build and test<br/>4. Upload coverage"]
        
        TestJob --> TestMatrix
        TestMatrix --> TestSteps
    end
    
    subgraph "release.yml"
        SrcJob["source_build job"]
        WheelJob["wheel_build job"]
        AggJob["wheel_aggregate job"]
        PubJob["wheel_publish job"]
        
        SrcJob --> AggJob
        WheelJob --> AggJob
        AggJob --> PubJob
    end
    
    subgraph "release_test.yml"
        TestSrcJob["source_build job"]
        TestWheelJob["wheel_build job"]
        FakeJob["fake_publish job"]
        
        TestSrcJob --> FakeJob
        TestWheelJob --> FakeJob
    end
    
    subgraph "badge.yml"
        BadgeJob["update-badges job"]
        ClocStep["Run cloc for stats"]
        GistStep["Update GitHub Gist"]
        
        BadgeJob --> ClocStep
        ClocStep --> GistStep
    end
    
    PushMain --> TestJob
    PushMain --> BadgeJob
    ReleaseEvent --> SrcJob
    ReleaseEvent --> WheelJob
    ManualDispatch --> SrcJob
    ManualDispatch --> WheelJob
    ManualDispatch --> TestSrcJob
    ManualDispatch --> TestWheelJob
```

Sources: [.github/workflows/test.yml:1-12](), [.github/workflows/release.yml:1-7](), [.github/workflows/release_test.yml:1-5](), [.github/workflows/badge.yml:1-5]()

## Testing Workflow (test.yml)

The `test.yml` workflow runs automated tests on every push to main, dev, and fix branches. It can be skipped by including "ci skip" in the commit message [[.github/workflows/test.yml:17-17]]().

### Test Matrix Configuration

The workflow uses a matrix strategy to test across multiple configurations:

| Dimension | Values |
|-----------|--------|
| Operating System | `self-hosted`, `macos-15` |
| Python Version | `3.8`, `3.9`, `3.10` |

Sources: [.github/workflows/test.yml:21-27]()

### Test Job Steps and Dependencies

```mermaid
graph TB
    subgraph "Environment Setup Phase"
        SetupPython["actions/setup-python@v5<br/>Set Python version"]
        CheckOS{"OS Type?"}
        LinuxSetup["Linux Setup:<br/>- apt update/upgrade<br/>- Install: clang, boost, opencv<br/>- Install: libeigen3, swig<br/>- Set CFLAGS/LDFLAGS"]
        MacSetup["macOS Setup:<br/>- brew install llvm<br/>- brew install opencv<br/>- Update PATH for llvm"]
        SetCC["Set CC and CXX:<br/>CC=which clang<br/>CXX=which clang++"]
        
        SetupPython --> CheckOS
        CheckOS -->|Linux| LinuxSetup
        CheckOS -->|macOS| MacSetup
        LinuxSetup --> SetCC
        MacSetup --> SetCC
    end
    
    subgraph "Dependency Installation"
        UpgradePip["pip install --upgrade<br/>pip setuptools wheel cython"]
        InstallBase["pip install -r requirements.txt<br/>from Tsinghua mirror"]
        InstallBuild["pip install -r requirements-build.txt"]
        InstallTest["pip install -r requirements-test.txt"]
        UninstallDI["pip uninstall DI-engine -y"]
        InstallDIMain["pip install from GitHub:<br/>git+https://github.com/opendilab/DI-engine.git@main"]
        InstallExtra["pip install transformers opencv-python"]
        
        SetCC --> UpgradePip
        UpgradePip --> InstallBase
        InstallBase --> InstallBuild
        InstallBuild --> InstallTest
        InstallTest --> UninstallDI
        UninstallDI --> InstallDIMain
        InstallDIMain --> InstallExtra
    end
    
    subgraph "Verification and Testing"
        VerifyPython["Verify Python.h availability"]
        RunTests["make clean build unittest<br/>with CI=true, LINETRACE=1"]
        Coverage{"OS == macOS?"}
        UploadCodecov["Upload to Codecov:<br/>codecov/codecov-action@v4<br/>with CODECOV_TOKEN"]
        
        InstallExtra --> VerifyPython
        VerifyPython --> RunTests
        RunTests --> Coverage
        Coverage -->|Yes| UploadCodecov
    end
```

**Key Details:**

1. **System Dependencies (Linux)**: [.github/workflows/test.yml:34-48]()
   - Build tools: `clang`, `libboost-python-dev`, `libeigen3-dev`
   - Computer vision: `libopencv-dev`
   - Other: `swig`, `tzdata`
   - Python dev headers: `python${{ matrix.python-version }}-dev`

2. **System Dependencies (macOS)**: [.github/workflows/test.yml:60-68]()
   - LLVM toolchain (includes clang)
   - OpenCV
   - PATH updated for LLVM binaries

3. **Python Dependencies**: [.github/workflows/test.yml:76-86]()
   - Base packages installed from Tsinghua mirror for speed
   - `DI-engine` installed from GitHub main branch (not PyPI) [[.github/workflows/test.yml:84-84]]()
   - Includes `transformers` and `opencv-python`

4. **Testing Execution**: [.github/workflows/test.yml:94-101]()
   - Uses `make clean build unittest` command
   - Environment variables: `CI: 'true'`, `LINETRACE: 1`
   - Runs on both Linux and macOS

5. **Coverage Upload**: [.github/workflows/test.yml:102-110]()
   - Only uploads from macOS runners
   - Uses Codecov token from secrets
   - File: `./coverage.xml`

Sources: [.github/workflows/test.yml:1-111]()

## Release Workflow (release.yml)

The `release.yml` workflow builds and publishes distribution packages. It triggers on release publication or manual dispatch [[.github/workflows/release.yml:3-7]](), and only runs for the official repository (`opendilab/LightZero`) [[.github/workflows/release.yml:12-12]]().

### Source Build Process

The `source_build` job creates the source distribution:

**Configuration**: [.github/workflows/release.yml:9-19]()
- Runs on: `ubuntu-20.04`
- Python version: `3.8.17`

**Steps**: [.github/workflows/release.yml:20-45]()
1. Checkout with `fetch-depth: 20`
2. Install build dependencies: `setuptools`, `wheel`, `twine`, `build`
3. Execute `make zip` to create source package [[.github/workflows/release.yml:39-39]]()
4. Upload artifact named `build-artifacts-source`

### Wheel Build Matrix

The `wheel_build` job builds binary wheels for multiple platforms:

**Platform Matrix**: [.github/workflows/release.yml:51-82]()

| OS | Python Versions | Architectures |
|----|-----------------|---------------|
| ubuntu-20.04 | 3.7, 3.8, 3.9, 3.10, 3.11 | x86_64, aarch64 |
| macos-15 | 3.7, 3.8, 3.9, 3.10, 3.11 | x86_64, arm64 |

**Cross-compilation**: [.github/workflows/release.yml:89-93]()
- Linux builds use QEMU (`docker/setup-qemu-action@v1`) for cross-architecture support

**Build Configuration**: [.github/workflows/release.yml:94-109]()
- Uses `cibuildwheel@v2.11.4`
- Environment variables:
  - `CIBW_SKIP: "pp* *musllinux*"` - Skip PyPy and musllinux
  - `CIBW_ARCHS: ${{ matrix.architecture }}`
  - `CIBW_PROJECT_REQUIRES_PYTHON: ">=${{ matrix.python }}"`

### Wheel Aggregation and Publication

The `wheel_aggregate` job collects all platform-specific wheels into a single unified artifact named `build-artifacts-wheels` [[.github/workflows/release.yml:111-195]]().

The `wheel_publish` job performs the final distribution [[.github/workflows/release.yml:198-232]]():
1. Downloads the unified wheels artifact.
2. Publishes to PyPI using `pypa/gh-action-pypi-publish@master` with `PYPI_API_TOKEN` [[.github/workflows/release.yml:226-232]]().

Sources: [.github/workflows/release.yml:1-232]()

## Release Test Workflow (release_test.yml)

The `release_test.yml` workflow validates the release pipeline without publishing:

```mermaid
graph TB
    subgraph "Purpose"
        Manual["workflow_dispatch<br/>(manual trigger only)"]
        Testing["Test release pipeline<br/>without actual publication"]
    end
    
    subgraph "source_build Job"
        SrcTest["Same as release.yml<br/>source_build"]
        SrcUpload["Upload to:<br/>- build-artifacts-source-pack<br/>- build-artifacts-all"]
    end
    
    subgraph "wheel_build Job"
        WheelTestMatrix["Matrix: ubuntu-20.04, macos-15<br/>Python: 3.7.17 - 3.10.17"]
        WheelUpload["Upload to:<br/>- build-artifacts-{os}-cp{py}-{arch}<br/>- build-artifacts-all"]
    end
    
    subgraph "fake_publish Job"
        FakeJob["needs: wheel_build, source_build"]
        Download["Download build-artifacts-all"]
        ListOnly["ls -al ./dist<br/>(no actual publishing)"]
    end
    
    Manual --> SrcTest
    Manual --> WheelTestMatrix
    SrcTest --> SrcUpload
    WheelTestMatrix --> WheelUpload
    SrcUpload --> FakeJob
    WheelUpload --> FakeJob
    FakeJob --> Download
    Download --> ListOnly
```

**Key Differences from release.yml**:

1. **Trigger**: Only `workflow_dispatch` [[.github/workflows/release_test.yml:3-5]]().
2. **Python Version Constraint**: Uses `~=${{ matrix.python }}.0` [[.github/workflows/release_test.yml:104-104]]().
3. **No Publication**: The `fake_publish` job only lists files in `./dist` and does not upload to PyPI [[.github/workflows/release_test.yml:122-144]]().

Sources: [.github/workflows/release_test.yml:1-144]()

## Badge and Documentation Workflows

### Badge Generation (badge.yml)
Generates dynamic badges for "Lines of Code" and "Comments" percentage.
- **Tools**: Uses `cloc` and a custom script `./cloc.sh` [[.github/workflows/badge.yml:25-30]]().
- **Storage**: Updates a GitHub Gist using `schneegans/dynamic-badges-action@v1.0.0` [[.github/workflows/badge.yml:32-48]]().

### Documentation Deployment (deploy.yml)
Automates Sphinx documentation building and deployment to GitHub Pages.
- **Trigger**: Push to `main` branch [[.github/workflows/deploy.yml:3-6]]().
- **Build**: Executes `make html` inside the `docs` directory [[.github/workflows/deploy.yml:28-32]]().
- **Deploy**: Uses `peaceiris/actions-gh-pages@v3` to publish the `./docs/build/html` directory [[.github/workflows/deploy.yml:34-38]]().

Sources: [.github/workflows/badge.yml:1-49](), [.github/workflows/deploy.yml:1-38]()

---

# Page: Loss Landscape Visualization

# Loss Landscape Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [lzero/entry/train_unizero_with_loss_landscape.py](lzero/entry/train_unizero_with_loss_landscape.py)
- [lzero/loss_landscape/README.md](lzero/loss_landscape/README.md)
- [lzero/loss_landscape/README_zh.md](lzero/loss_landscape/README_zh.md)
- [lzero/loss_landscape/__init__.py](lzero/loss_landscape/__init__.py)
- [lzero/loss_landscape/core/__init__.py](lzero/loss_landscape/core/__init__.py)
- [lzero/loss_landscape/core/direction.py](lzero/loss_landscape/core/direction.py)
- [zoo/atari/config/atari_muzero_config.py](zoo/atari/config/atari_muzero_config.py)
- [zoo/atari/config/atari_unizero_segment_config.py](zoo/atari/config/atari_unizero_segment_config.py)
- [zoo/atari/envs/atari_lightzero_env.py](zoo/atari/envs/atari_lightzero_env.py)
- [zoo/dmc2gym/envs/dmc2gym_lightzero_env.py](zoo/dmc2gym/envs/dmc2gym_lightzero_env.py)

</details>



The Loss Landscape Visualization toolkit in LightZero provides a modular and robust framework for analyzing the optimization geometry of neural networks. By perturbing model weights along specific directions in parameter space, developers can visualize the loss surface in 1D or 2D, helping to diagnose training stability, flatness of minima, and convergence behavior.

## Overview and Purpose

Neural network training occurs in a high-dimensional parameter space that is difficult to intuit. The Loss Landscape toolkit projects this space onto 1D lines or 2D planes using random or target directions [lzero/loss_landscape/__init__.py:1-12](). This allows for the generation of:
- **1D Loss Curves**: Visualizing loss along a single direction (e.g., between two checkpoints).
- **2D Loss Surfaces**: Generating contour plots, heatmaps, and 3D surfaces to see the "sharpness" or "flatness" of a solution.
- **Optimization Path Visualization**: Tracking how a model traverses the landscape during training.

### Key Features
- **Filter-wise Normalization**: Implements the normalization scheme from "Visualizing the Loss Landscape of Neural Nets" (Li et al., 2018) to ensure that layer-wise weight scales do not distort the visualization [lzero/loss_landscape/core/direction.py:143-163]().
- **Multi-Metric Support**: Capable of plotting total loss, individual loss components (e.g., policy loss, value loss in UniZero), and accuracy [lzero/loss_landscape/README.md:93-107]().
- **Export Formats**: Supports `.h5` for raw data, `.pdf` for publication-quality charts, and `.vtp` for professional 3D rendering in ParaView [lzero/loss_landscape/README.md:109-119]().

---

## Architecture and Data Flow

The visualization process follows a structured pipeline: direction generation, grid-based evaluation via weight perturbation, and final rendering.

### System Components Diagram
This diagram bridges the conceptual "Natural Language Space" of loss analysis to the "Code Entity Space" of the `lzero.loss_landscape` module.

```mermaid
graph TD
    subgraph "Direction Generation"
        A["Random/Target Direction"] --> B["normalize_direction()"]
        B --> C["Direction Tensors"]
    end

    subgraph "Sampling Loop"
        C --> D["set_weights() / set_states()"]
        E["Original Model Weights"] --> D
        D --> F["eval_loss()"]
        F --> G["HDF5 Storage"]
    end

    subgraph "Visualization"
        G --> H["LossLandscape API"]
        H --> I["plot_2d_contour()"]
        H --> J["plot_2d_surface()"]
        H --> K["export_paraview()"]
    end

    style A stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
**Sources:** [lzero/loss_landscape/core/__init__.py:19-26](), [lzero/loss_landscape/loss_landscape_api.py:40-45](), [lzero/loss_landscape/core/direction.py:143-145]()

### Implementation Detail: Weight Perturbation
To compute the loss at a point $(x, y)$ on a 2D plane, the model weights $\theta$ are modified as follows:
$$\theta(x, y) = \theta^* + x \cdot \delta + y \cdot \eta$$
Where $\theta^*$ is the original weight set, and $\delta, \eta$ are normalized direction vectors [lzero/loss_landscape/core/perturbation.py:37-40]().

---

## Key API: LossLandscape

The `LossLandscape` class is the primary interface for users. It encapsulates the model, data loader, and loss criterion.

| Method | Description | Source |
| :--- | :--- | :--- |
| `__init__` | Initializes with `net`, `dataloader`, and `criterion`. | [lzero/loss_landscape/loss_landscape_api.py:18-25]() |
| `compute_1d` | Samples loss along a 1D line defined by a range. | [lzero/loss_landscape/loss_landscape_api.py:23-24]() |
| `compute_2d` | Samples loss on a 2D grid (e.g., 21x21 or 51x51). | [lzero/loss_landscape/loss_landscape_api.py:27-31]() |
| `plot_2d_contour` | Generates 2D contour lines using Matplotlib. | [lzero/loss_landscape/loss_landscape_api.py:34-34]() |
| `export_paraview` | Exports a `.vtp` file for 3D visualization. | [lzero/loss_landscape/loss_landscape_api.py:36-36]() |

**Sources:** [lzero/loss_landscape/loss_landscape_api.py:1-46](), [lzero/loss_landscape/__init__.py:14-33]()

---

## UniZero Loss Landscape Analysis

LightZero includes specialized support for visualizing the complex loss landscapes of transformer-based world models like UniZero. Because UniZero involves multiple loss components (Policy, Value, Reward, Latent Reconstruction), the toolkit can visualize how these individual components behave across training iterations.

### Batch Evaluation Workflow
The script `run_loss_landscape_batch.sh` automates the analysis of multiple checkpoints [lzero/loss_landscape/README.md:61-71]().

```mermaid
sequenceDiagram
    participant S as Shell Script (run_loss_landscape_batch.sh)
    participant E as Entry Point (train_unizero_with_loss_landscape)
    participant C as Collector
    participant L as LossLandscape API

    S->>E: Execute for Iteration N
    E->>C: collect_mode.collect() (Get Fresh Data)
    C-->>E: Return GameSegments
    E->>E: convert_to_batch_for_unizero()
    E->>L: compute_2d(batch_data)
    L->>L: Save results to data_unizero/log/
    S->>E: Execute for Iteration N+10000
```
**Sources:** [lzero/entry/train_unizero_with_loss_landscape.py:141-158](), [lzero/loss_landscape/README.md:82-88]()

### Implementation: UniZero Specifics
- **Data Handling**: The entry point `train_unizero_with_loss_landscape.py` loads a pre-trained model and uses a `MuZeroCollector` to gather real environment transitions into a `UniZeroGameBuffer` before evaluation [lzero/entry/train_unizero_with_loss_landscape.py:108-113]().
- **Batch Processing**: Collected data is converted into the format expected by the Transformer world model using `convert_to_batch_for_unizero` [lzero/entry/train_unizero_with_loss_landscape.py:155-156]().
- **Visualization Results**: Applied to Atari games (Pong, MsPacman), showing the transition from highly non-convex landscapes at 10k iterations to smoother, flatter minima at 100k iterations [lzero/loss_landscape/README.md:93-107]().

---

## Usage Example

To visualize the loss landscape of a UniZero model trained on Atari:

1. **Configure the script**: Set `CKPT_BASE_DIR` and `ENV_ID` in `run_loss_landscape_batch.sh` [lzero/loss_landscape/README.md:72-77]().
2. **Run Batch Analysis**:
   ```bash
   bash lzero/loss_landscape/run_loss_landscape_batch.sh
   ```
3. **Check Outputs**:
   - Raw data: `loss_landscape_PongNoFrameskip_21x21.h5`
   - Visuals: `*_2dcontour.pdf`, `*_3dsurface.pdf` [lzero/loss_landscape/README.md:111-119]().

**Sources:** [lzero/loss_landscape/README.md:57-77](), [lzero/entry/train_unizero_with_loss_landscape.py:28-56]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [lzero/entry/train_muzero.py](lzero/entry/train_muzero.py)
- [lzero/entry/utils.py](lzero/entry/utils.py)
- [lzero/mcts/buffer/game_buffer.py](lzero/mcts/buffer/game_buffer.py)
- [lzero/mcts/ctree/ctree_efficientzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_efficientzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_sampled_efficientzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_sampled_efficientzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_sampled_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_sampled_muzero/lib/cnode.cpp)
- [lzero/mcts/ptree/ptree_ez.py](lzero/mcts/ptree/ptree_ez.py)
- [lzero/mcts/ptree/ptree_mz.py](lzero/mcts/ptree/ptree_mz.py)
- [lzero/mcts/ptree/ptree_sez.py](lzero/mcts/ptree/ptree_sez.py)
- [lzero/mcts/ptree/ptree_stochastic_mz.py](lzero/mcts/ptree/ptree_stochastic_mz.py)
- [lzero/mcts/tree_search/mcts_ctree.py](lzero/mcts/tree_search/mcts_ctree.py)
- [lzero/model/common.py](lzero/model/common.py)
- [lzero/model/sampled_muzero_model_mlp.py](lzero/model/sampled_muzero_model_mlp.py)
- [lzero/model/unizero_model.py](lzero/model/unizero_model.py)
- [lzero/model/unizero_world_models/tokenizer.py](lzero/model/unizero_world_models/tokenizer.py)
- [lzero/model/unizero_world_models/world_model.py](lzero/model/unizero_world_models/world_model.py)
- [lzero/policy/efficientzero.py](lzero/policy/efficientzero.py)
- [lzero/policy/muzero.py](lzero/policy/muzero.py)
- [lzero/policy/sampled_efficientzero.py](lzero/policy/sampled_efficientzero.py)
- [lzero/policy/unizero.py](lzero/policy/unizero.py)
- [lzero/worker/alphazero_collector.py](lzero/worker/alphazero_collector.py)
- [lzero/worker/alphazero_evaluator.py](lzero/worker/alphazero_evaluator.py)
- [lzero/worker/muzero_collector.py](lzero/worker/muzero_collector.py)
- [lzero/worker/muzero_evaluator.py](lzero/worker/muzero_evaluator.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)
- [zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py](zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the LightZero framework. It serves as a reference for onboarding engineers to understand the implementation details and theoretical foundations of the MCTS+RL algorithm family.

## Core Concepts & Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ctree** | The C++ implementation of the MCTS tree structure, used for high-performance simulations. | [lzero/mcts/tree_search/mcts_ctree.py:1-10]() |
| **ptree** | The Python implementation of the MCTS tree structure, primarily used for debugging or smaller-scale tests. | [lzero/mcts/ptree/ptree_mz.py:1-15]() |
| **GameSegment** | A sequence of transitions (observations, actions, rewards) representing a portion of an episode, used as the unit of storage in replay buffers. | [lzero/mcts/buffer/game_segment.py:1-20]() |
| **Latent State** | The hidden representation of the environment state produced by the Representation Network. | [lzero/model/common.py:131-141]() |
| **Value Prefix** | The cumulative reward predicted by the model for a sequence of transitions, often used in EfficientZero to handle multi-step returns. | [lzero/model/common.py:118-129]() |
| **Categorical Distribution** | A method of representing continuous values (like reward or value) as a discrete probability distribution over a range of "supports". | [lzero/policy/muzero.py:48-50]() |
| **Symlog** | A symmetric logarithmic transformation used to compress the range of target values while preserving sign. | [lzero/entry/utils.py:95-108]() |
| **Reanalysis** | The process of re-computing MCTS search statistics (policy and value targets) using the latest network weights for older data in the buffer. | [lzero/mcts/buffer/game_buffer.py:32-38]() |

**Sources:**
- [lzero/mcts/buffer/game_segment.py]()
- [lzero/model/common.py]()
- [lzero/policy/muzero.py]()
- [lzero/entry/utils.py]()

---

## Technical Component Mapping

The following diagram maps high-level conceptual modules to their specific class implementations and file locations within the LightZero repository.

### Natural Language to Code Entity Space: Architecture
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Data Collection"]
        B["Policy Evaluation"]
        C["Neural Network Model"]
        D["Replay Buffer"]
    end

    subgraph "Code Entity Space"
        A --> E["MuZeroCollector"]
        B --> F["MuZeroEvaluator"]
        C --> G["MZNetworkOutput"]
        D --> H["GameBuffer"]
    end

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5

    E_ref["lzero/worker/muzero_collector.py"] -.-> E
    F_ref["lzero/worker/muzero_evaluator.py"] -.-> F
    G_ref["lzero/model/common.py"] -.-> G
    H_ref["lzero/mcts/buffer/game_buffer.py"] -.-> H
```
**Sources:**
- [lzero/worker/muzero_collector.py:20-33]()
- [lzero/worker/muzero_evaluator.py:22-30]()
- [lzero/model/common.py:131-141]()
- [lzero/mcts/buffer/game_buffer.py:15-20]()

---

## MCTS Implementation Details

LightZero utilizes a dual-language approach for MCTS to balance developer flexibility and execution speed.

### Python vs C++ Tree Nodes
The system defines different node structures depending on whether it is using the Python `ptree` or the C++ `ctree` (compiled via Cython).

*   **Selection Logic**: Uses UCB (Upper Confidence Bound) to navigate the tree.
*   **Expansion**: Adding new leaf nodes based on policy logits.
*   **Backpropagation**: Updating the value and visit counts of parent nodes.

### Logic Flow: Search & Policy Interaction
```mermaid
sequenceDiagram
    participant P as MuZeroPolicy
    participant M as MCTSCtree
    participant N as CNode (C++)

    P->>M: search(state, policy_logits, value)
    M->>N: create_root()
    loop simulations
        M->>N: selection(UCB)
        M->>P: dynamics_forward(latent_state, action)
        P-->>M: next_latent_state, reward, policy, value
        M->>N: expansion_and_backpropagation()
    end
    M-->>P: root_values, visit_counts
```
**Sources:**
- [lzero/policy/muzero.py:14-15]()
- [lzero/mcts/tree_search/mcts_ctree.py:1-20]()
- [lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp:1-50]()

---

## Domain Specific Vocabulary

### 1. Discrete Support
Used in `CategoricalDistribution` to map a scalar value $x$ to a discrete probability vector. This is implemented in `phi_transform` and `scalar_transform`.
*   **File Pointer**: [lzero/policy/muzero.py:48-62]()

### 2. World Model (UniZero)
A transformer-based architecture that replaces the standard MuZero dynamics. It consists of a `Tokenizer` and a `Transformer` backbone.
*   **File Pointer**: [lzero/policy/unizero.py:56-64]()

### 3. Priority Prob Alpha/Beta
Parameters for Prioritized Experience Replay (PER). `alpha` determines how much prioritization is used, and `beta` is for importance sampling correction.
*   **File Pointer**: [lzero/mcts/buffer/game_buffer.py:62-64]()

### 4. SimNorm (Simplicial Normalization)
A normalization technique that groups features and applies softmax, helping to stabilize the latent state representations in world models.
*   **File Pointer**: [lzero/model/common.py:145-180]()

### 5. LoRA (Low-Rank Adaptation)
Used in curriculum learning (specifically for UniZero/ReZero) to freeze the backbone and only train small adapter weights.
*   **File Pointer**: [lzero/entry/utils.py:130-188]()

---

## Configuration Jargon

| Key | Meaning | Context |
| :--- | :--- | :--- |
| `update_per_collect` | Number of gradient steps per collection cycle. | Training Loop |
| `num_unroll_steps` | Number of future steps the model predicts during training. | MuZero/EfficientZero |
| `td_steps` | Temporal Difference steps for value target calculation. | Learning |
| `mcts_ctree` | Boolean flag to toggle C++ tree search. | Policy Config |
| `sampled_algo` | Flag for algorithms that sample actions in MCTS (e.g., Sampled MuZero). | Collector |

**Sources:**
- [lzero/policy/muzero.py:126-140]()
- [lzero/policy/sampled_efficientzero.py:77-82]()
- [lzero/mcts/buffer/game_buffer.py:158-159]()