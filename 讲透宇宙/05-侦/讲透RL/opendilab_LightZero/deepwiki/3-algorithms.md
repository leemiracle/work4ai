<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/LightZero · page 3 Algorithms · fetched 2026-12-07 -->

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

