<!-- source: DeepWiki mcp.deepwiki.com · repo quantumiracle/Popular-RL-Algorithms · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Popular RL Algorithms repository is a comprehensive collection of state-of-the-art model-free reinforcement learning algorithm implementations using PyTorch. This repository serves as a research and educational resource, providing multiple variants and extensions of major RL algorithms for both continuous and discrete action spaces. The implementations target OpenAI Gym environments and include a custom Reacher environment.

This overview covers the repository's structure, algorithm families, and key capabilities. For detailed implementation specifics of individual algorithms, see [Algorithm Implementations](#2). For information about shared components and infrastructure, see [Common Infrastructure](#3).

## Repository Architecture

The repository is organized around core algorithm families with extensive variants and extensions. The following diagram illustrates the primary components and their relationships using actual file names from the codebase:

**Repository Structure and Core Components**

```mermaid
graph TB
    subgraph "Popular-RL-Algorithms Repository"
        README["README.md"]
        REQ["requirements.txt"]
        
        subgraph "SAC Family"
            SAC1["sac.py"]
            SAC2["sac_v2.py"] 
            SACD["sac_discrete.py"]
            SACDPER["sac_discrete_per.py"]
            SACLSTM["sac_v2_lstm.py"]
            SACGRU["sac_v2_gru.py"]
            SACMP["sac_v2_multiprocess.py"]
            SACMGPU["sac_v2_multiprocess_multi_gpu.py"]
        end
        
        subgraph "PPO Family"
            PPO1["ppo_continuous.py"]
            PPO2["ppo_continuous2.py"]
            PPOMP["ppo_continuous_multiprocess.py"]
            PPOGAE1["ppo_gae_continuous.py"]
            PPOGAE2["ppo_gae_continuous2.py"]
            PPOGAE3["ppo_gae_continuous3.py"]
            PPOD["ppo_discrete.py"]
            PPOGAED["ppo_gae_discrete.py"]
            PPOUNIFIED["ppo_continous_discrete.py"]
        end
        
        subgraph "Other Core Algorithms"
            TD3["td3.py"]
            DDPG["ddpg.py"]
            AC["ac.py"]
            DQN["dqn.py"]
            QMIX["qmix.py"]
        end
        
        subgraph "Recurrent Extensions"
            RDPG["rdpg.py"]
            TD3LSTM["td3_lstm.py"]
        end
        
        subgraph "Research Extensions"
            PMOESAC["pmoe_sac.py"]
            PMOEPPO["pmoe_ppo.py"]
            SDTPPO["sdt_ppo_gae_discrete.py"]
        end
        
        subgraph "Environment"
            REACHER["reacher.py"]
        end
    end
    
    README --> SAC2
    README --> PPO1
    README --> TD3
    README --> DDPG
    
    SAC1 --> SAC2  
    SAC2 --> SACD
    SAC2 --> SACLSTM
    SAC2 --> SACMP
    
    PPO1 --> PPO2
    PPO1 --> PPOMP
    PPO1 --> PPOGAE1
    PPOGAE1 --> PPOGAE2
    PPOGAE2 --> PPOGAE3
    
    DDPG --> RDPG
    TD3 --> TD3LSTM
    SAC2 --> PMOESAC
    PPOGAED --> SDTPPO
```

Sources: [README.md:1-282]()

## Algorithm Implementation Hierarchy

The repository implements algorithms across multiple categories with clear inheritance and extension patterns:

**Algorithm Categories and Variants**

```mermaid
graph TD
    subgraph "Value-Based Methods"
        DQN_FILE["dqn.py"]
        QLEARN["qlearning_sarsa_mc.ipynb"]
    end
    
    subgraph "Policy-Based Methods"
        PPO_CORE["PPO Core Implementation"]
        PPO_CONT["ppo_continuous.py"]
        PPO_GAE["ppo_gae_continuous.py"]
        PPO_DISC["ppo_discrete.py"]
        PPO_MP["ppo_continuous_multiprocess.py"]
    end
    
    subgraph "Actor-Critic Methods"  
        AC_CORE["ac.py"]
        SAC_V1["sac.py"]
        SAC_V2["sac_v2.py"]
        DDPG_FILE["ddpg.py"]
        TD3_FILE["td3.py"]
    end
    
    subgraph "Multi-Agent Methods"
        QMIX_FILE["qmix.py"]
    end
    
    subgraph "Recurrent Extensions"
        RDPG_FILE["rdpg.py"]
        SAC_LSTM["sac_v2_lstm.py"]
        SAC_GRU["sac_v2_gru.py"]
        TD3_LSTM["td3_lstm.py"]
    end
    
    subgraph "Advanced Extensions"
        PMOE_SAC["pmoe_sac.py"]
        PMOE_PPO["pmoe_ppo.py"] 
        SDT_PPO["sdt_ppo_gae_discrete.py"]
        SAC_PER["sac_discrete_per.py"]
    end
    
    PPO_CORE --> PPO_CONT
    PPO_CORE --> PPO_GAE  
    PPO_CORE --> PPO_DISC
    PPO_CONT --> PPO_MP
    
    AC_CORE --> SAC_V1
    SAC_V1 --> SAC_V2
    AC_CORE --> DDPG_FILE
    DDPG_FILE --> TD3_FILE
    
    SAC_V2 --> SAC_LSTM
    SAC_V2 --> SAC_GRU
    DDPG_FILE --> RDPG_FILE
    TD3_FILE --> TD3_LSTM
    
    SAC_V2 --> PMOE_SAC
    PPO_GAE --> PMOE_PPO
    PPO_DISC --> SDT_PPO
    SAC_V2 --> SAC_PER
```

Sources: [README.md:7-23](), [README.md:40-148]()

## Key Algorithm Families

The repository organizes implementations into several major families:

| Algorithm Family | Core Files | Key Features |
|------------------|------------|--------------|
| **Soft Actor-Critic (SAC)** | `sac.py`, `sac_v2.py` | Entropy regularization, automatic temperature tuning |
| **Proximal Policy Optimization (PPO)** | `ppo_continuous.py`, `ppo_gae_continuous.py` | Policy clipping, Generalized Advantage Estimation |
| **Deep Deterministic Policy Gradient (DDPG)** | `ddpg.py` | Deterministic policies, continuous control |
| **Twin Delayed DDPG (TD3)** | `td3.py` | Twin Q-networks, delayed policy updates |
| **Actor-Critic (AC/A2C)** | `ac.py` | Extensible vanilla AC implementation |
| **Multi-Agent RL** | `qmix.py` | Cooperative multi-agent learning |

Sources: [README.md:40-148]()

## Advanced Features and Extensions

The repository includes several categories of advanced features:

### Recurrent Network Support
- **LSTM Policies**: `sac_v2_lstm.py`, `td3_lstm.py`, `rdpg.py`
- **GRU Policies**: `sac_v2_gru.py`
- **Sequential Memory**: Support for partially observable environments

### Parallelization Capabilities  
- **Multiprocessing**: `sac_v2_multiprocess.py`, `ppo_continuous_multiprocess.py`
- **Multi-GPU Support**: `sac_v2_multiprocess_multi_gpu.py`
- **Distributed Training**: Parallel environment sampling and learning

### Research Extensions
- **Mixture of Experts**: `pmoe_sac.py`, `pmoe_ppo.py` - Multi-modal policy distributions
- **Soft Decision Trees**: `sdt_ppo_gae_discrete.py` - Explainable RL policies  
- **Prioritized Experience Replay**: `sac_discrete_per.py` - Importance sampling

Sources: [README.md:110-142](), [README.md:190-194]()

## Project Characteristics

This repository serves as a research collection rather than a production library. Key characteristics include:

- **Research Focus**: Personal implementation collection for research and study
- **Multiple Variants**: Intentional inclusion of different implementation approaches for comparison
- **PyTorch Implementation**: All algorithms implemented in PyTorch framework
- **Educational Purpose**: Designed for learning and algorithm comparison rather than deployment

The repository emphasizes implementation diversity over code structure optimization, providing researchers with multiple reference implementations for each algorithm family.

Sources: [README.md:25-26]()

## Environment Support

The repository supports both standard and custom environments:

- **OpenAI Gym**: Standard benchmarking environments (`Pendulum-v0`, `CartPole-v0`, etc.)
- **Custom Reacher**: Self-implemented robotic arm environment (`reacher.py`)
- **Multi-Agent**: PettingZoo Atari environments for cooperative learning
- **Action Spaces**: Both continuous and discrete action space support

Sources: [README.md:5](), [README.md:146]()

---

