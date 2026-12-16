<!-- source: DeepWiki mcp.deepwiki.com · repo sfujim/TD3 · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the TD3 (Twin Delayed Deep Deterministic Policy Gradients) repository, a PyTorch implementation designed for reproducing research results in continuous control reinforcement learning. The repository implements three related actor-critic algorithms and provides a complete experimental framework for systematic evaluation across multiple MuJoCo environments.

This overview covers the high-level architecture, key algorithms, and experimental capabilities of the codebase. For detailed algorithm implementations, see [Algorithm Implementations](#2). For specific training procedures and experiment management, see [Training and Experimentation](#3). For practical usage instructions, see [Getting Started](#5).

## System Architecture

The TD3 repository implements a modular research platform centered around systematic algorithm comparison and reproducible experimentation. The system consists of four main layers: experiment orchestration, algorithm implementations, supporting infrastructure, and data persistence.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Experiment Orchestration"
        A[run_experiments.sh] --> B[main.py]
        B --> C["Policy Selection Logic"]
    end
    
    subgraph "Algorithm Implementations"
        D[TD3.py] --> E["TD3 Class"]
        F[DDPG.py] --> G["DDPG Class"]
        H[OurDDPG.py] --> I["OurDDPG Class"]
    end
    
    subgraph "Supporting Infrastructure"
        J[utils.py] --> K["ReplayBuffer Class"]
        L["Device Management"] --> M["torch.cuda availability"]
    end
    
    subgraph "Environment Interface"
        N["OpenAI Gym"] --> O["gym.make()"]
        O --> P["MuJoCo Environments"]
    end
    
    subgraph "Data Persistence"
        Q[learning_curves/] --> R["Environment Directories"]
        R --> S["Algorithm Result Files"]
        S --> T["NumPy Arrays (.npy)"]
    end
    
    A --> D
    A --> F  
    A --> H
    B --> N
    B --> J
    C --> E
    C --> G
    C --> I
    E --> K
    G --> K
    I --> K
    B --> Q
```

**Sources:** [README.md:1-40](), [run_experiments.sh](), [main.py](), [TD3.py](), [DDPG.py](), [OurDDPG.py](), [utils.py]()

### Core Algorithm Relationships

The repository implements three related actor-critic algorithms that share common foundations but differ in their specific enhancements and target use cases.

```mermaid
graph TD
    subgraph "Base Algorithm Foundation"
        A["Actor-Critic Architecture"] --> B["Deep Deterministic Policy Gradients"]
    end
    
    subgraph "Implementation Variants"
        C["DDPG.py"] --> D["Reference DDPG Implementation"]
        E["OurDDPG.py"] --> F["Paper-Specific DDPG Variant"]
        G["TD3.py"] --> H["Twin Delayed DDPG"]
    end
    
    subgraph "TD3 Enhancements"
        H --> I["Twin Critic Networks"]
        H --> J["Delayed Policy Updates"]
        H --> K["Target Policy Smoothing"]
    end
    
    subgraph "Shared Components"
        L["Actor Network"] --> M["policy_net"]
        N["Critic Network"] --> O["critic_net"]
        P["Target Networks"] --> Q["target updates"]
    end
    
    B --> C
    B --> E
    B --> G
    
    D --> L
    D --> N
    D --> P
    
    F --> L
    F --> N
    F --> P
    
    I --> N
    J --> L
    K --> L
```

**Sources:** [TD3.py](), [DDPG.py](), [OurDDPG.py](), [README.md:18-19]()

## Key System Components

### Algorithm Implementations

The repository provides three distinct algorithm implementations, each serving different research and comparison purposes:

| Algorithm | File | Purpose | Key Features |
|-----------|------|---------|--------------|
| **TD3** | `TD3.py` | Primary algorithm implementation | Twin critics, delayed updates, target smoothing |
| **DDPG** | `DDPG.py` | Baseline comparison | Standard DDPG implementation for hyperparameter comparison |
| **OurDDPG** | `OurDDPG.py` | Paper-specific variant | Modified DDPG as used in TD3 paper comparisons |

### Training Infrastructure

The training system implements a comprehensive pipeline for reproducible experimentation:

- **Orchestration:** `run_experiments.sh` manages systematic execution across multiple environments and random seeds
- **Training Loop:** `main.py` handles environment interaction, policy updates, and evaluation protocols
- **Replay Buffer:** `utils.py` provides efficient experience storage and sampling for off-policy learning
- **Evaluation:** Standardized 10-episode evaluation runs every 5000 timesteps

### Environment Support

The system supports eight MuJoCo continuous control environments through OpenAI Gym:

**Continuous Control Environments:**
- HalfCheetah-v2, Hopper-v2, Walker2d-v2, Ant-v2, Humanoid-v2

**Classic Control Environments:**
- InvertedPendulum-v2, InvertedDoublePendulum-v2, Reacher-v2

## Experimental Framework

### Training and Evaluation Pipeline

```mermaid
flowchart TD
    A["main.py execution"] --> B["Environment initialization"]
    B --> C["Agent instantiation"]
    C --> D["ReplayBuffer creation"]
    
    D --> E["Training loop start"]
    E --> F{"Timestep < start_timesteps?"}
    F -->|"Yes"| G["Random action sampling"]
    F -->|"No"| H["Policy action + noise"]
    
    G --> I["env.step()"]
    H --> I
    I --> J["replay_buffer.add()"]
    J --> K["agent.train()"]
    K --> L{"Timestep % eval_freq == 0?"}
    
    L -->|"Yes"| M["Evaluation episode"]
    L -->|"No"| N{"Timestep < max_timesteps?"}
    
    M --> O["10 episodes no exploration"]
    O --> P["Average reward calculation"]
    P --> Q["np.save() to learning_curves/"]
    Q --> N
    
    N -->|"Yes"| E
    N -->|"No"| R["Training complete"]
```

**Sources:** [main.py](), [utils.py](), [README.md:25-26]()

### Data Organization and Results

The system generates systematic experimental data with the following structure:

- **Evaluation Protocol:** 201 data points per experiment (every 5000 timesteps over 1M timesteps)
- **Data Format:** NumPy arrays storing average rewards from 10-episode evaluations
- **Organization:** Results stored in `learning_curves/` directory with environment-specific subdirectories
- **Reproducibility:** Fixed random seeds and standardized evaluation procedures

## Research Capabilities

The TD3 repository is designed as a complete research platform with several key capabilities:

1. **Algorithm Comparison:** Three implementations enable systematic comparison of DDPG variants and TD3 improvements
2. **Reproducible Experiments:** Automated experiment execution with fixed seeds and standardized protocols
3. **Comprehensive Evaluation:** Eight diverse MuJoCo environments test algorithm performance across different control tasks
4. **Data Analysis:** Structured result storage enables statistical analysis and learning curve visualization
5. **Extensibility:** Modular design supports integration of new algorithms and environments

The system prioritizes experimental rigor and reproducibility, making it well-suited for reinforcement learning research, algorithm development, and performance benchmarking in continuous control domains.

**Sources:** [README.md:1-40](), [run_experiments.sh](), [main.py](), system architecture diagrams

---

