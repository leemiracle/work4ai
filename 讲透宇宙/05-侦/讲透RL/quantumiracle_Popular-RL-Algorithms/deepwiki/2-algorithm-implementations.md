<!-- source: DeepWiki mcp.deepwiki.com · repo quantumiracle/Popular-RL-Algorithms · page 2 Algorithm Implementations · fetched 2026-12-07 -->

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of all reinforcement learning algorithms implemented in the Popular RL Algorithms repository. The repository contains PyTorch implementations of state-of-the-art model-free reinforcement learning algorithms, with multiple variants and extensions for each core algorithm family.

For detailed documentation of specific algorithm implementations, see the dedicated pages: [SAC](#2.1), [PPO](#2.2), [TD3](#2.3), [DDPG and Recurrent Variants](#2.4), [Actor-Critic Methods](#2.5), [Multi-Agent RL](#2.6), and [Optimization Methods](#2.7). For information about shared infrastructure and utilities, see [Common Infrastructure](#3).

## Algorithm Categories

The repository implements algorithms across four main categories of reinforcement learning approaches:

| Category | Algorithms | Key Characteristics |
|----------|------------|-------------------|
| **Actor-Critic Methods** | SAC, A2C/AC | Learn both policy and value functions |
| **Policy Gradient Methods** | PPO, DDPG, TD3 | Direct policy optimization |
| **Value-Based Methods** | DQN, Q-learning, SARSA | Learn action-value functions |
| **Multi-Agent Methods** | QMIX | Cooperative multi-agent learning |

Sources: [README.md:7-23]()

## Core Algorithm Implementations

### Algorithm Family Structure

```mermaid
graph TB
    subgraph "Actor-Critic Family"
        SAC["SAC (Soft Actor-Critic)"]
        SAC_V1["sac.py"]
        SAC_V2["sac_v2.py"]
        SAC_DISCRETE["sac_discrete.py"] 
        SAC_DISCRETE_PER["sac_discrete_per.py"]
        AC["ac.py"]
        
        SAC --> SAC_V1
        SAC --> SAC_V2
        SAC --> SAC_DISCRETE
        SAC_DISCRETE --> SAC_DISCRETE_PER
    end
    
    subgraph "Policy Gradient Family"
        PPO["PPO (Proximal Policy Optimization)"]
        PPO_CONT["ppo_continuous.py"]
        PPO_CONT2["ppo_continuous2.py"]
        PPO_GAE_CONT["ppo_gae_continuous.py"]
        PPO_GAE_DISCRETE["ppo_gae_discrete.py"]
        
        DDPG["ddpg.py"]
        TD3["td3.py"]
        
        PPO --> PPO_CONT
        PPO --> PPO_CONT2
        PPO --> PPO_GAE_CONT
        PPO --> PPO_GAE_DISCRETE
    end
    
    subgraph "Value-Based Family"
        DQN["dqn.py"]
        QLEARNING["qlearning_sarsa_mc.ipynb"]
    end
    
    subgraph "Multi-Agent Family"
        QMIX["qmix.py"]
    end
```

Sources: [README.md:40-148]()

### Implementation Variants by Algorithm

```mermaid
graph LR
    subgraph "SAC Implementations"
        SAC_CORE["Core SAC Algorithm"]
        SAC_BASIC["sac.py<br/>sac_v2.py"]
        SAC_ACTION["sac_discrete.py<br/>sac_discrete_per.py"]
        SAC_RNN["sac_v2_lstm.py<br/>sac_v2_gru.py"]
        SAC_PARALLEL["sac_v2_multiprocess.py<br/>sac_v2_multiprocess_multi_gpu.py"]
        
        SAC_CORE --> SAC_BASIC
        SAC_CORE --> SAC_ACTION  
        SAC_CORE --> SAC_RNN
        SAC_CORE --> SAC_PARALLEL
    end
    
    subgraph "PPO Implementations"
        PPO_CORE["Core PPO Algorithm"]
        PPO_BASIC["ppo_continuous.py<br/>ppo_continuous2.py"]
        PPO_GAE["ppo_gae_continuous.py<br/>ppo_gae_discrete.py"]
        PPO_PARALLEL["ppo_continuous_multiprocess.py"]
        
        PPO_CORE --> PPO_BASIC
        PPO_CORE --> PPO_GAE
        PPO_CORE --> PPO_PARALLEL
    end
    
    subgraph "DDPG Family"
        DDPG_CORE["DDPG Algorithm"]
        DDPG_BASIC["ddpg.py"]
        TD3_IMPL["td3.py"]
        RDPG_IMPL["rdpg.py"]
        TD3_LSTM["td3_lstm.py"]
        
        DDPG_CORE --> DDPG_BASIC
        DDPG_CORE --> TD3_IMPL
        DDPG_CORE --> RDPG_IMPL
        DDPG_CORE --> TD3_LSTM
    end
```

Sources: [README.md:42-119]()

## Advanced Extensions and Research Features

The repository includes several advanced extensions that enhance the core algorithms:

### Extension Categories

| Extension Type | Implementation Files | Applied To |
|----------------|---------------------|------------|
| **Recurrent Networks** | `sac_v2_lstm.py`, `sac_v2_gru.py`, `rdpg.py`, `td3_lstm.py` | SAC, DDPG, TD3 |
| **Multiprocessing** | `sac_v2_multiprocess.py`, `ppo_continuous_multiprocess.py` | SAC, PPO |
| **Multi-GPU** | `sac_v2_multiprocess_multi_gpu.py` | SAC |
| **Experience Replay** | `sac_discrete_per.py` | SAC Discrete |
| **Mixture of Experts** | `pmoe_sac.py`, `pmoe_ppo.py` | SAC, PPO |
| **Soft Decision Trees** | `sdt_ppo_gae_discrete.py` | PPO |

Sources: [README.md:110-142]()

### Research Extension Architecture

```mermaid
graph TB
    subgraph "Base Algorithms"
        BASE_SAC["Base SAC"]
        BASE_PPO["Base PPO"] 
        BASE_DDPG["Base DDPG"]
        BASE_TD3["Base TD3"]
    end
    
    subgraph "Memory Extensions"
        LSTM_EXT["LSTM Extensions"]
        GRU_EXT["GRU Extensions"]
        SAC_LSTM["sac_v2_lstm.py"]
        SAC_GRU["sac_v2_gru.py"]
        RDPG["rdpg.py"]
        TD3_LSTM["td3_lstm.py"]
        
        LSTM_EXT --> SAC_LSTM
        LSTM_EXT --> RDPG
        LSTM_EXT --> TD3_LSTM
        GRU_EXT --> SAC_GRU
    end
    
    subgraph "Multi-Modal Extensions"
        PMOE_EXT["Mixture of Experts"]
        SDT_EXT["Soft Decision Trees"]
        PMOE_SAC["pmoe_sac.py"]
        PMOE_PPO["pmoe_ppo.py"]
        SDT_PPO["sdt_ppo_gae_discrete.py"]
        
        PMOE_EXT --> PMOE_SAC
        PMOE_EXT --> PMOE_PPO
        SDT_EXT --> SDT_PPO
    end
    
    subgraph "Parallelization Extensions"
        MP_EXT["Multiprocessing"]
        GPU_EXT["Multi-GPU"]
        SAC_MP["sac_v2_multiprocess.py"]
        SAC_GPU["sac_v2_multiprocess_multi_gpu.py"]
        PPO_MP["ppo_continuous_multiprocess.py"]
        
        MP_EXT --> SAC_MP
        MP_EXT --> PPO_MP
        GPU_EXT --> SAC_GPU
    end
    
    BASE_SAC --> LSTM_EXT
    BASE_SAC --> GRU_EXT
    BASE_SAC --> PMOE_EXT
    BASE_SAC --> MP_EXT
    BASE_SAC --> GPU_EXT
    
    BASE_PPO --> PMOE_EXT
    BASE_PPO --> SDT_EXT
    BASE_PPO --> MP_EXT
    
    BASE_DDPG --> LSTM_EXT
    BASE_TD3 --> LSTM_EXT
```

Sources: [README.md:110-142]()

## File-to-Algorithm Mapping

### Core Algorithm Files

The following table maps each algorithm to its primary implementation files:

| Algorithm | Primary Files | Variants |
|-----------|---------------|----------|
| **SAC** | `sac.py`, `sac_v2.py` | `sac_discrete.py`, `sac_discrete_per.py` |
| **PPO** | `ppo_continuous.py`, `ppo_continuous2.py` | `ppo_gae_continuous.py`, `ppo_gae_discrete.py` |
| **DDPG** | `ddpg.py` | `rdpg.py` (with LSTM) |
| **TD3** | `td3.py` | `td3_lstm.py` (with LSTM) |
| **A2C/AC** | `ac.py` | - |
| **DQN** | `dqn.py` | - |
| **QMIX** | `qmix.py` | - |

Sources: [README.md:44-147]()

### Implementation File Structure

```mermaid
graph TD
    subgraph "Continuous Control Algorithms"
        CONT_GROUP["Continuous Action Space"]
        SAC_V2_FILE["sac_v2.py"]
        PPO_CONT_FILE["ppo_continuous.py"] 
        DDPG_FILE["ddpg.py"]
        TD3_FILE["td3.py"]
        AC_FILE["ac.py"]
        
        CONT_GROUP --> SAC_V2_FILE
        CONT_GROUP --> PPO_CONT_FILE
        CONT_GROUP --> DDPG_FILE
        CONT_GROUP --> TD3_FILE
        CONT_GROUP --> AC_FILE
    end
    
    subgraph "Discrete Control Algorithms"
        DISC_GROUP["Discrete Action Space"]
        SAC_DISC_FILE["sac_discrete.py"]
        PPO_DISC_FILE["ppo_gae_discrete.py"]
        DQN_FILE["dqn.py"]
        
        DISC_GROUP --> SAC_DISC_FILE
        DISC_GROUP --> PPO_DISC_FILE
        DISC_GROUP --> DQN_FILE
    end
    
    subgraph "Multi-Agent Algorithms"
        MA_GROUP["Multi-Agent"]
        QMIX_FILE["qmix.py"]
        
        MA_GROUP --> QMIX_FILE
    end
    
    subgraph "Classical Methods"
        CLASSICAL_GROUP["Tabular Methods"]
        QL_FILE["qlearning_sarsa_mc.ipynb"]
        
        CLASSICAL_GROUP --> QL_FILE
    end
```

Sources: [README.md:42-147]()

## Algorithm Characteristics Summary

### Learning Paradigms

Each algorithm family employs different learning strategies:

- **SAC Family**: Entropy-regularized actor-critic with automatic temperature tuning
- **PPO Family**: Clipped policy optimization with optional Generalized Advantage Estimation
- **DDPG/TD3 Family**: Deterministic policy gradients with target networks
- **A2C/AC Family**: Vanilla actor-critic methods supporting both continuous and discrete actions
- **Value-Based**: Q-learning variants for discrete action spaces
- **Multi-Agent**: Centralized training with decentralized execution

### Action Space Support

| Algorithm Family | Continuous Actions | Discrete Actions | Implementation Files |
|------------------|-------------------|------------------|-------------------|
| **SAC** | ✓ | ✓ | `sac_v2.py`, `sac_discrete.py` |
| **PPO** | ✓ | ✓ | `ppo_continuous.py`, `ppo_gae_discrete.py` |
| **DDPG/TD3** | ✓ | ✗ | `ddpg.py`, `td3.py` |
| **A2C/AC** | ✓ | ✓ | `ac.py` |
| **DQN** | ✗ | ✓ | `dqn.py` |
| **QMIX** | ✗ | ✓ | `qmix.py` |

Sources: [README.md:44-147]()

---

