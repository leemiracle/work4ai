<!-- source: DeepWiki mcp.deepwiki.com · repo marlbenchmark/on-policy · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [environment.yaml](environment.yaml)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive introduction to the On-Policy Multi-Agent Reinforcement Learning (MARL) framework, which primarily implements MAPPO (Multi-Agent Proximal Policy Optimization) and its variants. The codebase represents an implementation of the algorithms described in the paper "The Surprising Effectiveness of PPO in Cooperative Multi-Agent Games".

## Purpose and Scope

The On-Policy repository is designed to:

1. Provide implementations of multi-agent reinforcement learning algorithms, with a focus on MAPPO
2. Support various cooperative multi-agent environments 
3. Enable both centralized and decentralized training approaches
4. Serve as a research platform for advancing MARL techniques

For detailed installation instructions, see [Installation & Requirements](#1.1).

## System Architecture Overview

The system follows a modular design with several key components:

```mermaid
graph TD
    subgraph "Training System"
        Scripts["Training Scripts"]
        Runners["Runner Classes"]
        Config["Configuration System"]
    end
    
    subgraph "Core Components"
        Algorithms["Algorithm Implementations"]
        Policies["Policy Networks"]
        ReplayBuffers["Replay Buffers"]
    end
    
    subgraph "Environment Interfaces"
        EnvWrappers["Environment Wrappers"]
        SMAC["StarCraft II (SMAC)"]
        MPE["Multi-Particle Environments"]
        Hanabi["Hanabi"]
        GRF["Google Research Football"]
    end
    
    Scripts --> Config
    Scripts --> Runners
    Runners --> Algorithms
    Runners --> EnvWrappers
    Runners --> ReplayBuffers
    Algorithms --> Policies
    EnvWrappers --> SMAC
    EnvWrappers --> MPE
    EnvWrappers --> Hanabi
    EnvWrappers --> GRF
```

Sources: [README.md:25-38]()

## Supported Algorithms

The codebase implements several MARL algorithms:

1. **MAPPO (Multi-Agent PPO)**: The primary algorithm with both recurrent and non-recurrent variants
2. **HAPPO (Heterogeneous-Agent PPO)**: An extension for heterogeneous agent settings
3. **HATRPO (Heterogeneous-Agent TRPO)**: TRPO variant for heterogeneous agents
4. **MAT (Multi-Agent Transformer)**: Transformer-based architecture for MARL

```mermaid
graph TD
    subgraph "Algorithm Selection"
        AlgoSelect["algorithm_name parameter"]
    end
    
    subgraph "Algorithm Variants"
        RMAPPO["rmappo: Recurrent MAPPO"]
        MAPPO["mappo: Non-recurrent MAPPO"]
        IPPO["ippo: Independent PPO"]
        HAPPO["happo/hatrpo: Heterogeneous agents"]
        MAT["mat/mat_dec: Transformer policy"]
    end
    
    AlgoSelect --> RMAPPO
    AlgoSelect --> MAPPO
    AlgoSelect --> IPPO
    AlgoSelect --> HAPPO
    AlgoSelect --> MAT
    
    RMAPPO --> |"use_recurrent_policy=True"| PolicyNetwork["Policy Network"]
    MAPPO --> |"use_recurrent_policy=False"| PolicyNetwork
    IPPO --> |"use_centralized_V=False"| PolicyNetwork
    HAPPO --> |"Uses SeparatedRunner"| PolicyNetwork
    MAT --> |"Transformer architecture"| PolicyNetwork
```

Sources: [README.md:7-11](), [README.md:23-24]()

## Supported Environments

The framework supports multiple cooperative multi-agent environments:

| Environment | Description | Key Features |
|-------------|-------------|--------------|
| StarCraftII (SMAC) | StarCraft Multi-Agent Challenge | Micromanagement scenarios with partial observability |
| SMAC v2 | Updated version of SMAC | Environment distributions and expanded capabilities |
| Multi-Particle Environments (MPEs) | Simple 2D physics scenarios | Includes spread, speaker-listener, and reference scenarios |
| Hanabi | Cooperative card game | Partial observability and implicit communication |
| Google Research Football (GRF) | Football (soccer) simulator | Complex team coordination in dynamic environment |

Sources: [README.md:14-20](), [README.md:95-100]()

## Training Pipeline

The training pipeline follows this sequence:

```mermaid
sequenceDiagram
    participant Scripts as "Training Scripts"
    participant Runner as "Runner"
    participant Env as "Environment"
    participant Policy as "Policy Network"
    participant Buffer as "Replay Buffer"
    
    Scripts->>Runner: Initialize with config
    Runner->>Env: Create environment
    Runner->>Policy: Initialize policy network
    Runner->>Buffer: Create replay buffer
    
    loop Training Loop
        Runner->>Env: Reset environment
        loop Episode
            Runner->>Policy: Get actions
            Policy-->>Runner: Return actions
            Runner->>Env: Execute actions
            Env-->>Runner: Return observations/rewards
            Runner->>Buffer: Store experiences
        end
        Runner->>Buffer: Compute returns & advantages
        Runner->>Policy: Update policy (PPO updates)
        
        alt Evaluation Interval
            Runner->>Env: Evaluate current policy
        end
        
        alt Save Interval
            Runner->>Runner: Save model checkpoint
        end
    end
```

Sources: [README.md:30-34]()

## Key Components in Detail

### Actor-Critic Architecture

MAPPO uses an actor-critic architecture implemented as follows:

```mermaid
graph TD
    subgraph "R_MAPPOPolicy"
        Actor["R_Actor"]
        Critic["R_Critic"]
    end
    
    subgraph "Actor Components"
        BaseNet1["Base Network"] --> RNN1["RNN Layer"]
        RNN1 --> ActionDist["Action Distribution"]
        ActionDist --> Categorical["Categorical"]
        ActionDist --> Gaussian["DiagGaussian"]
        ActionDist --> Bernoulli["Bernoulli"]
    end
    
    subgraph "Critic Components"
        BaseNet2["Base Network"] --> RNN2["RNN Layer"]
        RNN2 --> ValueOut["Value Output"]
    end
    
    Actor --> BaseNet1
    Critic --> BaseNet2
```

Sources: [README.md:25-32]()

### Training Configuration

The codebase uses a centralized configuration system with command-line arguments to customize training:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `--algorithm_name` | Algorithm selection | rmappo, mappo, ippo, happo, hatrpo, mat |
| `--env_name` | Environment selection | SMAC, MPE, Hanabi, GRF |
| `--share_policy` | Whether to use shared policy | True (centralized), False (decentralized) |
| `--use_centralized_V` | Whether to use centralized value function | True (MAPPO), False (IPPO) |
| `--use_recurrent_policy` | Whether to use RNN in policy | True (rmappo), False (mappo) |

Sources: [README.md:37-38](), [README.md:105-111]()

### Training and Evaluation Scripts

The repository provides ready-to-use scripts for training and evaluation:

- Training scripts located in `scripts/` folder with naming convention `train_<algo>_<environment>.sh`
- Python training scripts can be found in `scripts/train/` folder
- Evaluation scripts, like `eval_hanabi_forward.sh` for Hanabi

Results are stored in `scripts/results/` and can be visualized using either Weights & Biases or Tensorboard.

Sources: [README.md:34-35](), [README.md:105-114]()

## Environment Integration

The framework integrates with multiple environments through dedicated wrapper classes:

```mermaid
graph TD
    subgraph "Environment Wrapper System"
        EnvWrapper["Base Environment Wrapper"]
        
        SMAC_Wrapper["StarCraftEnv"] 
        MPE_Wrapper["MPEEnv"]
        Hanabi_Wrapper["HanabiEnv"]
        GRF_Wrapper["GRFEnv"]
        
        EnvWrapper --> SMAC_Wrapper
        EnvWrapper --> MPE_Wrapper
        EnvWrapper --> Hanabi_Wrapper
        EnvWrapper --> GRF_Wrapper
    end
    
    subgraph "StarCraft Components"
        SMAC_Wrapper --> SMACEnv["SMAC"]
        SMAC_Wrapper --> SMACv2Env["SMACv2"]
        SMAC_Wrapper --> StarCraft2v2["StarCraft2v2"]
    end
    
    subgraph "MPE Components"
        MPE_Wrapper --> Spread["simple_spread"]
        MPE_Wrapper --> SpeakerListener["simple_speaker_listener"]
        MPE_Wrapper --> Reference["simple_reference"]
    end
```

Sources: [README.md:28-29](), [README.md:95-100]()

## Centralized vs. Decentralized Approaches

The framework supports two fundamental approaches to multi-agent learning:

```mermaid
graph TD
    subgraph "Training Approaches"
        Config["Configuration"]
        Config --> |"share_policy=True"| Shared["Shared Policy"]
        Config --> |"share_policy=False"| Separated["Separated Policy"]
    end
    
    subgraph "Runners"
        Shared --> SharedRunner["Shared Runner"]
        Separated --> SeparatedRunner["Separated Runner"]
    end
    
    subgraph "Buffer Types"
        SharedRunner --> SharedBuffer["SharedReplayBuffer"]
        SeparatedRunner --> SeparatedBuffer["SeparatedReplayBuffer"]
    end
    
    subgraph "Policy Types"
        SharedRunner --> |"One policy for all agents"| CentralizedPolicy["Centralized Policy"]
        SeparatedRunner --> |"Different policy per agent"| DecentralizedPolicy["Decentralized Policies"]
    end
```

Sources: [README.md:23-24](), [README.md:30-31]()

## Getting Started

To use this codebase, follow these steps:

1. Install the necessary dependencies (see [Installation & Requirements](#1.1))
2. Configure the experiment using the configuration parameters
3. Run one of the provided training scripts or create your own
4. Visualize results using Weights & Biases or Tensorboard

For detailed examples and configurations specific to different environments, see the Training & Evaluation section.

Sources: [README.md:41-58](), [README.md:105-112]()

---

