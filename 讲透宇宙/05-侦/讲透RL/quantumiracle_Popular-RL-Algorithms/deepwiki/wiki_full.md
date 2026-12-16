# Page: Overview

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

# Page: Algorithm Implementations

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

# Page: SAC (Soft Actor-Critic)

# SAC (Soft Actor-Critic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sac.py](sac.py)
- [sac_discrete.py](sac_discrete.py)
- [sac_discrete_per.py](sac_discrete_per.py)
- [sac_pendulum.py](sac_pendulum.py)
- [sac_v2.py](sac_v2.py)
- [sac_v2_multiprocess.py](sac_v2_multiprocess.py)
- [sac_v2_multiprocess_multi_gpu.py](sac_v2_multiprocess_multi_gpu.py)
- [sac_v2_multithread.py](sac_v2_multithread.py)
- [td3_multiprocess.py](td3_multiprocess.py)

</details>



## Purpose and Scope

This document covers the Soft Actor-Critic (SAC) algorithm implementations in the repository. SAC is an entropy-regularized reinforcement learning algorithm that learns both a policy and value functions while maintaining exploration through maximum entropy objectives. The implementations include continuous and discrete action variants, multiprocessing support, and advanced features like Prioritized Experience Replay.

For other actor-critic methods, see [Actor-Critic Methods](#2.5). For policy optimization algorithms, see [PPO](#2.2).

## Algorithm Overview

SAC is an off-policy actor-critic algorithm that aims to maximize both expected return and policy entropy. The key innovation is the automatic adjustment of the entropy regularization coefficient (alpha) during training.

### Core Principles

The algorithm maintains the following components:
- **Policy Network**: Outputs stochastic actions with learnable entropy
- **Q-Networks**: Twin critic networks for value estimation  
- **Target Networks**: Slowly updated target networks for stable training
- **Automatic Entropy Tuning**: Learnable temperature parameter (alpha)

```mermaid
graph TB
    subgraph "SAC Algorithm Architecture"
        ENV["Environment"]
        POL["PolicyNetwork"]
        Q1["SoftQNetwork1"] 
        Q2["SoftQNetwork2"]
        TQ1["TargetSoftQNetwork1"]
        TQ2["TargetSoftQNetwork2"]
        ALPHA["log_alpha (learnable)"]
        BUF["ReplayBuffer"]
        
        ENV --> |"state"| POL
        POL --> |"action"| ENV
        ENV --> |"(s,a,r,s')"| BUF
        BUF --> |"batch"| Q1
        BUF --> |"batch"| Q2
        BUF --> |"batch"| POL
        
        Q1 --> |"soft update"| TQ1
        Q2 --> |"soft update"| TQ2
        ALPHA --> |"entropy weight"| POL
        ALPHA --> |"entropy weight"| Q1
        ALPHA --> |"entropy weight"| Q2
    end
```

Sources: [sac_v2.py:1-6](), [sac.py:1-5]()

## Implementation Variants

The repository provides multiple SAC variants optimized for different use cases:

| Variant | File | Key Features |
|---------|------|--------------|
| SAC v1 | `sac.py` | Value network, fixed alpha |
| SAC v2 | `sac_v2.py` | Target Q-networks, learnable alpha |
| Discrete SAC | `sac_discrete.py` | Discrete action spaces |
| SAC + PER | `sac_discrete_per.py` | Prioritized Experience Replay |
| Multiprocess | `sac_v2_multiprocess.py` | Parallel environment sampling |
| Multi-GPU | `sac_v2_multiprocess_multi_gpu.py` | Distributed training |

```mermaid
graph TB
    subgraph "SAC Implementation Family"
        SAC_V1["sac.py<br/>SAC v1<br/>ValueNetwork"]
        SAC_V2["sac_v2.py<br/>SAC v2<br/>Target Q-Networks"]
        SAC_DISCRETE["sac_discrete.py<br/>Discrete Actions<br/>Categorical Policy"]
        SAC_PER["sac_discrete_per.py<br/>+ PER Integration<br/>ReplayBufferPER"]
        SAC_MP["sac_v2_multiprocess.py<br/>+ Multiprocessing<br/>Shared Memory"]
        SAC_GPU["sac_v2_multiprocess_multi_gpu.py<br/>+ Multi-GPU<br/>SharedAdam"]
        
        SAC_V1 --> SAC_V2
        SAC_V2 --> SAC_DISCRETE
        SAC_DISCRETE --> SAC_PER
        SAC_V2 --> SAC_MP
        SAC_MP --> SAC_GPU
    end
```

Sources: [sac.py:1-5](), [sac_v2.py:1-6](), [sac_discrete.py:1-9](), [sac_discrete_per.py:1-9](), [sac_v2_multiprocess.py:1-6](), [sac_v2_multiprocess_multi_gpu.py:1-6]()

## Core Components

### SAC_Trainer Class

The `SAC_Trainer` class orchestrates the entire training process and manages all neural networks:

```mermaid
graph LR
    subgraph "SAC_Trainer Architecture"
        TRAINER["SAC_Trainer"]
        
        subgraph "Networks"
            SQ1["soft_q_net1"]
            SQ2["soft_q_net2"] 
            TSQ1["target_soft_q_net1"]
            TSQ2["target_soft_q_net2"]
            POL["policy_net"]
            ALPHA["log_alpha"]
        end
        
        subgraph "Optimizers"
            SQ1_OPT["soft_q_optimizer1"]
            SQ2_OPT["soft_q_optimizer2"]
            POL_OPT["policy_optimizer"]
            ALPHA_OPT["alpha_optimizer"]
        end
        
        TRAINER --> SQ1
        TRAINER --> SQ2
        TRAINER --> TSQ1
        TRAINER --> TSQ2
        TRAINER --> POL
        TRAINER --> ALPHA
        
        SQ1 --> SQ1_OPT
        SQ2 --> SQ2_OPT
        POL --> POL_OPT
        ALPHA --> ALPHA_OPT
    end
```

Sources: [sac_v2.py:217-246](), [sac_discrete.py:134-162]()

### Neural Network Components

#### Policy Network (Continuous Actions)

The continuous action policy network outputs mean and log standard deviation for a Gaussian distribution, then applies tanh transformation:

Key methods:
- `forward()`: Computes mean and log_std from state input
- `evaluate()`: Samples actions using reparameterization trick
- `get_action()`: Generates actions for environment interaction

Sources: [sac_v2.py:133-215]()

#### Policy Network (Discrete Actions)  

For discrete actions, the policy network outputs action probabilities using softmax:

Key methods:
- `forward()`: Outputs softmax probabilities over actions
- `evaluate()`: Computes log probabilities for all actions
- `get_action()`: Samples actions from categorical distribution

Sources: [sac_discrete.py:86-131]()

#### Soft Q-Network

The Q-network architecture differs between continuous and discrete versions:

**Continuous**: Takes concatenated state-action input
```mermaid
graph LR
    STATE["state"] --> CONCAT["concat"]
    ACTION["action"] --> CONCAT
    CONCAT --> L1["linear1"]
    L1 --> L2["linear2"] 
    L2 --> L3["linear3"]
    L3 --> L4["linear4"]
    L4 --> QVALUE["Q-value"]
```

**Discrete**: Takes only state input, outputs Q-values for all actions
```mermaid  
graph LR
    STATE["state"] --> L1["linear1"]
    L1 --> L2["linear2"]
    L2 --> L4["linear4"] 
    L4 --> QVALUES["Q-values[num_actions]"]
```

Sources: [sac_v2.py:112-130](), [sac_discrete.py:66-83]()

## Training Process

### Update Loop

The SAC training process involves three main update steps performed sequentially:

```mermaid
graph TD
    SAMPLE["Sample batch from ReplayBuffer"] --> ALPHA_UPDATE["Alpha Loss Update"]
    ALPHA_UPDATE --> Q_UPDATE["Q-Network Updates"]
    Q_UPDATE --> POLICY_UPDATE["Policy Network Update"]
    POLICY_UPDATE --> TARGET_UPDATE["Soft Target Update"]
    TARGET_UPDATE --> SAMPLE
    
    subgraph "Alpha Update"
        ALPHA_LOSS["alpha_loss = -(log_alpha * (log_prob + target_entropy))"]
    end
    
    subgraph "Q Updates" 
        Q_LOSS1["q_value_loss1 = MSE(predicted_q1, target_q)"]
        Q_LOSS2["q_value_loss2 = MSE(predicted_q2, target_q)"]
    end
    
    subgraph "Policy Update"
        POL_LOSS["policy_loss = (alpha * log_prob - min(Q1, Q2))"]
    end
```

Sources: [sac_v2.py:248-311](), [sac_discrete.py:165-231]()

### Target Q-Value Computation

The target Q-value computation differs between continuous and discrete implementations:

**Continuous SAC**:
```
target_q_min = min(target_q1(s', a'), target_q2(s', a')) - alpha * log_prob(a')
target_q_value = r + (1 - done) * gamma * target_q_min
```

**Discrete SAC**:
```
target_q_min = (probs * (min(target_q1(s'), target_q2(s')) - alpha * log_probs)).sum()
target_q_value = r + (1 - done) * gamma * target_q_min  
```

Sources: [sac_v2.py:277-278](), [sac_discrete.py:184-186]()

## Advanced Features

### Multiprocessing Support

The multiprocessing variant enables parallel environment sampling with shared neural networks:

```mermaid
graph TB
    subgraph "Multiprocessing Architecture"
        MAIN["Main Process"]
        
        subgraph "Shared Components"
            NETS["Shared Networks<br/>(share_memory())"]
            OPTS["Shared Optimizers<br/>(ShareParameters())"]
            RBUF["Shared ReplayBuffer<br/>(BaseManager)"]
        end
        
        subgraph "Worker Processes"
            W1["Worker 1<br/>Environment 1"]
            W2["Worker 2<br/>Environment 2"] 
            WN["Worker N<br/>Environment N"]
        end
        
        MAIN --> NETS
        MAIN --> OPTS
        MAIN --> RBUF
        
        W1 --> NETS
        W2 --> NETS
        WN --> NETS
        
        W1 --> RBUF
        W2 --> RBUF
        WN --> RBUF
    end
```

Key implementation details:
- `torch.multiprocessing.set_start_method('forkserver')` for multiprocessing compatibility
- `BaseManager.register('ReplayBuffer')` for shared replay buffer
- `ShareParameters()` function for Adam optimizer state sharing

Sources: [sac_v2_multiprocess.py:16](), [sac_v2_multiprocess.py:440-443](), [sac_v2_multiprocess.py:411-423]()

### Prioritized Experience Replay

The PER variant uses importance sampling to prioritize high-error transitions:

Key modifications:
- `ReplayBufferPER` instead of standard `ReplayBuffer`
- Loss computation without reduction: `nn.MSELoss(reduction="none")`
- Weight updates based on TD errors: `replay_buffer.update_weights(weight_update)`

Sources: [sac_discrete_per.py:23](), [sac_discrete_per.py:126-127](), [sac_discrete_per.py:162-163]()

### Multi-GPU Support

The multi-GPU implementation extends multiprocessing with GPU distribution:

- Custom `SharedAdam` optimizer that handles GPU tensor movement
- `Alpha` class wrapping `log_alpha` as `nn.Module` for GPU compatibility  
- `with torch.cuda.device(id % torch.cuda.device_count())` for GPU assignment

Sources: [sac_v2_multiprocess_multi_gpu.py:40-149](), [sac_v2_multiprocess_multi_gpu.py:318-326](), [sac_v2_multiprocess_multi_gpu.py:465-466]()

## Environment Integration

### Action Space Handling

The implementation supports multiple action space configurations:

- **Continuous**: Uses `NormalizedActions` wrapper for action space normalization
- **Discrete**: Direct integration with discrete action environments
- **Custom**: Reacher environment with configurable joint configurations

```mermaid
graph LR
    subgraph "Environment Integration"
        ENV_SELECT["Environment Selection"]
        
        subgraph "Continuous Envs"
            PENDULUM["Pendulum-v0<br/>NormalizedActions"]
            REACHER["Custom Reacher<br/>action_range=10.0"]
        end
        
        subgraph "Discrete Envs"
            CARTPOLE["CartPole-v1<br/>action_dim=2"]
        end
        
        ENV_SELECT --> PENDULUM
        ENV_SELECT --> REACHER
        ENV_SELECT --> CARTPOLE
    end
```

Sources: [sac_v2.py:340-358](), [sac_discrete.py:234-238](), [sac_v2.py:72-89]()

---

# Page: PPO (Proximal Policy Optimization)

# PPO (Proximal Policy Optimization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/reward_compare.pdf](img/reward_compare.pdf)
- [ppo_continous_discrete.py](ppo_continous_discrete.py)
- [ppo_continuous.py](ppo_continuous.py)
- [ppo_continuous2.py](ppo_continuous2.py)
- [ppo_continuous3.py](ppo_continuous3.py)
- [ppo_continuous_multiprocess.py](ppo_continuous_multiprocess.py)
- [ppo_discrete.py](ppo_discrete.py)
- [ppo_gae_continuous.py](ppo_gae_continuous.py)
- [ppo_gae_continuous2.py](ppo_gae_continuous2.py)
- [ppo_gae_continuous3.py](ppo_gae_continuous3.py)
- [ppo_gae_discrete.py](ppo_gae_discrete.py)

</details>



This document covers the PPO (Proximal Policy Optimization) algorithm implementations in the repository, including variants for continuous and discrete action spaces, with and without Generalized Advantage Estimation (GAE), and advanced features like multiprocessing support. For SAC algorithm details, see [SAC (Soft Actor-Critic)](#2.1). For other policy gradient methods, see [Actor-Critic Methods](#2.5).

## Overview

PPO is a policy gradient method that addresses the sample efficiency and stability issues of traditional policy gradient algorithms by using a clipped surrogate objective. The repository provides multiple PPO implementations covering different action space types, network architectures, and optimization strategies.

## PPO Implementation Family

The following diagram shows the relationship between different PPO implementations in the codebase:

```mermaid
graph TB
    subgraph "PPO Family"
        PPO_CORE["PPO Core Concept"]
        
        subgraph "Action Space Variants"
            PPO_CONTINUOUS["ppo_continuous.py<br/>Basic Continuous PPO"]
            PPO_CONTINUOUS2["ppo_continuous2.py<br/>PPO v2 - Single Optimizer"]
            PPO_CONTINUOUS3["ppo_continuous3.py<br/>PPO v3 - Merged Networks"]
            PPO_DISCRETE["ppo_discrete.py<br/>Basic Discrete PPO"]
        end
        
        subgraph "GAE Enhanced Versions"
            PPO_GAE_CONT["ppo_gae_continuous.py<br/>Continuous + GAE"]
            PPO_GAE_CONT2["ppo_gae_continuous2.py<br/>Refined GAE Implementation"]
            PPO_GAE_CONT3["ppo_gae_continuous3.py<br/>MiniBatch + Separate Networks"]
            PPO_GAE_DISCRETE["ppo_gae_discrete.py<br/>Discrete + GAE"]
        end
        
        subgraph "Advanced Features"
            PPO_MULTIPROC["ppo_continuous_multiprocess.py<br/>Multiprocessing Support"]
            PPO_UNIFIED["ppo_continous_discrete.py<br/>Unified Implementation"]
        end
    end
    
    PPO_CORE --> PPO_CONTINUOUS
    PPO_CORE --> PPO_DISCRETE
    PPO_CONTINUOUS --> PPO_CONTINUOUS2
    PPO_CONTINUOUS2 --> PPO_CONTINUOUS3
    PPO_CONTINUOUS --> PPO_MULTIPROC
    
    PPO_CORE --> PPO_GAE_CONT
    PPO_GAE_CONT --> PPO_GAE_CONT2
    PPO_GAE_CONT2 --> PPO_GAE_CONT3
    PPO_CORE --> PPO_GAE_DISCRETE
    
    PPO_CORE --> PPO_UNIFIED
```

Sources: All PPO implementation files in the repository

## Core Components Architecture

```mermaid
graph TB
    subgraph "PPO Core Components"
        subgraph "Neural Networks"
            ACTOR["Actor Network<br/>PolicyNetwork/Actor"]
            CRITIC["Critic Network<br/>ValueNetwork/Critic"]
            ACTOR_OLD["Old Actor Network<br/>actor_old/policy_old"]
        end
        
        subgraph "Training Components"
            OPTIMIZER["Optimizer<br/>Adam"]
            BUFFER["Experience Buffer<br/>data/buffer"]
            GAE["GAE Calculator<br/>advantage computation"]
        end
        
        subgraph "Action Sampling"
            NORMAL_DIST["Normal Distribution<br/>continuous actions"]
            CATEGORICAL["Categorical Distribution<br/>discrete actions"]
        end
    end
    
    ACTOR --> NORMAL_DIST
    ACTOR --> CATEGORICAL
    ACTOR_OLD --> NORMAL_DIST
    ACTOR_OLD --> CATEGORICAL
    
    BUFFER --> GAE
    GAE --> OPTIMIZER
    CRITIC --> GAE
    
    OPTIMIZER --> ACTOR
    OPTIMIZER --> CRITIC
```

Sources: [ppo_continuous.py:187-338](), [ppo_gae_continuous.py:38-166](), [ppo_continuous3.py:42-154]()

## Implementation Variants

### Continuous Action Space Implementations

| Implementation | Key Features | Actor Architecture | Critic Architecture |
|----------------|--------------|-------------------|-------------------|
| `ppo_continuous.py` | Separate actor/critic optimizers, old policy tracking | `PolicyNetwork` with `AddBias` | `ValueNetwork` |
| `ppo_gae_continuous.py` | GAE, shared feature layers | Combined network with branching | Combined network |
| `ppo_gae_continuous2.py` | StableBaselines3 style, value tracking | Combined network with parameters | Combined network |
| `ppo_continuous3.py` | Single optimizer, merged losses | `ActorCritic` with `MultivariateNormal` | Integrated critic |

Sources: [ppo_continuous.py:187-338](), [ppo_gae_continuous.py:38-166](), [ppo_gae_continuous2.py:44-166](), [ppo_continuous3.py:95-154]()

### Discrete Action Space Implementations

```mermaid
graph LR
    subgraph "Discrete PPO Variants"
        PPO_DISC_BASIC["ppo_discrete.py<br/>Basic PPO"]
        PPO_DISC_GAE["ppo_gae_discrete.py<br/>PPO + GAE"]
        
        PPO_DISC_BASIC --> PPO_DISC_GAE
    end
    
    subgraph "Key Differences"
        MONTE_CARLO["Monte Carlo Returns<br/>discounted_r calculation"]
        GAE_ADV["GAE Advantage<br/>lambda-return computation"]
        
        PPO_DISC_BASIC --> MONTE_CARLO
        PPO_DISC_GAE --> GAE_ADV
    end
```

Sources: [ppo_discrete.py:20-98](), [ppo_gae_discrete.py:20-94]()

## Key Classes and Methods

### PPO Class Structure

The main `PPO` class implementations follow different patterns:

**Neural Network Module Pattern** (used in GAE versions):
```python
class PPO(nn.Module):
    def pi(self, x)      # Policy network forward pass
    def v(self, x)       # Value network forward pass
    def get_action(self, x)  # Action sampling with log probabilities
    def train_net()      # Training loop with clipping
```

**Object-Oriented Pattern** (used in basic versions):
```python
class PPO(object):
    def a_train()        # Actor network training
    def c_train()        # Critic network training  
    def update()         # Main update loop
    def choose_action()  # Action selection
```

Sources: [ppo_gae_continuous.py:38-166](), [ppo_continuous.py:187-338]()

### Network Architectures

#### PolicyNetwork Architecture
```mermaid
graph LR
    INPUT["State Input"] --> LINEAR1["Linear Layer<br/>hidden_dim"]
    LINEAR1 --> RELU1["ReLU/Tanh"]
    RELU1 --> LINEAR2["Linear Layer<br/>hidden_dim"]
    LINEAR2 --> RELU2["ReLU/Tanh"]
    RELU2 --> MEAN["Mean Output<br/>num_actions"]
    RELU2 --> LOGSTD["Log Std Output<br/>num_actions or Parameter"]
    
    MEAN --> NORMAL["Normal Distribution"]
    LOGSTD --> NORMAL
    NORMAL --> ACTION["Sampled Action"]
```

Sources: [ppo_continuous.py:110-149](), [ppo_gae_continuous.py:59-70]()

#### ValueNetwork Architecture
```mermaid
graph LR
    INPUT["State Input"] --> LINEAR1["Linear Layer<br/>hidden_dim"]
    LINEAR1 --> RELU1["ReLU/Tanh"]
    RELU1 --> LINEAR2["Linear Layer<br/>hidden_dim"]
    LINEAR2 --> RELU2["ReLU/Tanh"]
    RELU2 --> VALUE["Value Output<br/>1"]
```

Sources: [ppo_continuous.py:91-108](), [ppo_gae_continuous.py:72-79]()

## Training Process Flow

```mermaid
graph TB
    START["Start Episode"] --> COLLECT["Collect Experience<br/>get_action()"]
    COLLECT --> STORE["Store Transition<br/>put_data()"]
    STORE --> CHECK{"Buffer Full or<br/>Episode Done?"}
    CHECK -->|No| COLLECT
    CHECK -->|Yes| BATCH["Make Batch<br/>make_batch()"]
    BATCH --> ADVANTAGE["Compute Advantages<br/>GAE or TD-error"]
    ADVANTAGE --> EPOCHS["K Training Epochs"]
    
    subgraph "Training Loop"
        EPOCHS --> ACTOR_LOSS["Compute Actor Loss<br/>Clipped Surrogate"]
        ACTOR_LOSS --> CRITIC_LOSS["Compute Critic Loss<br/>Value Function"]
        CRITIC_LOSS --> BACKWARD["Backward Pass"]
        BACKWARD --> UPDATE_PARAMS["Update Parameters"]
        UPDATE_PARAMS --> EPOCHS
    end
    
    EPOCHS --> CLEAR["Clear Buffer"]
    CLEAR --> START
```

Sources: [ppo_gae_continuous.py:131-166](), [ppo_continuous.py:264-301]()

## Advanced Features

### Multiprocessing Implementation

The `ppo_continuous_multiprocess.py` provides parallel environment sampling:

```mermaid
graph TB
    MAIN["Main Process<br/>PPO Model"] --> SHARE["Share Memory<br/>ShareParameters()"]
    SHARE --> WORKERS["Worker Processes<br/>worker() function"]
    
    subgraph "Worker Process"
        ENV["Environment"] --> SAMPLE["Sample Actions"]
        SAMPLE --> EXPERIENCE["Collect Experience"]
        EXPERIENCE --> UPDATE["Update Shared Model"]
    end
    
    WORKERS --> QUEUE["Rewards Queue<br/>mp.Queue()"]
    QUEUE --> PLOT["Plot Results<br/>plot() function"]
```

Sources: [ppo_continuous_multiprocess.py:352-411](), [ppo_continuous_multiprocess.py:330-343]()

### Unified Continuous/Discrete Implementation

The `ppo_continous_discrete.py` provides a single implementation handling both action space types:

| Component | Continuous | Discrete |
|-----------|------------|----------|
| Actor Output | `MultivariateNormal` | `Categorical` |
| Action Sampling | `dist.sample()` | `dist.sample()` |
| Log Probability | `dist.log_prob(action)` | `dist.log_prob(action)` |
| Network Architecture | Linear → Tanh layers | Linear → Tanh → Softmax |

Sources: [ppo_continous_discrete.py:88-177]()

## Hyperparameter Configuration

### Common Hyperparameters Across Implementations

| Parameter | Typical Values | Purpose |
|-----------|----------------|---------|
| `learning_rate` | 1e-4 to 3e-4 | Optimizer step size |
| `gamma` | 0.99 | Discount factor |
| `eps_clip` | 0.1 to 0.2 | PPO clipping parameter |
| `K_epoch` | 3 to 80 | Training epochs per update |
| `lmbda` | 0.95 | GAE lambda parameter |
| `batch_size` | 128 to 2048 | Experience batch size |

Sources: [ppo_gae_continuous.py:11-17](), [ppo_continuous.py:56-73](), [ppo_continous_discrete.py:36-66]()

### Environment Wrappers

Several implementations use environment preprocessing:

```python
env = gym.wrappers.RecordEpisodeStatistics(env)
env = gym.wrappers.ClipAction(env)
env = gym.wrappers.NormalizeObservation(env)
env = gym.wrappers.NormalizeReward(env)
```

Sources: [ppo_gae_continuous2.py:172-177](), [ppo_gae_continuous3.py:178-183]()

## Usage Examples

### Basic Continuous PPO
```python
# Initialize PPO
ppo = PPO(state_dim, action_dim, hidden_dim=128)

# Training loop
for episode in range(episodes):
    state = env.reset()
    for step in range(max_steps):
        action = ppo.choose_action(state)
        next_state, reward, done, _ = env.step(action)
        ppo.store_transition(state, action, reward)
        if buffer_full:
            ppo.update()
```

Sources: [ppo_continuous.py:340-435]()

### GAE Continuous PPO
```python
# Initialize model
model = PPO(state_dim, action_dim, hidden_dim)

# Collect experience and train
action, prob = model.get_action(torch.from_numpy(state).float())
model.put_data((state, action, reward, next_state, prob, done))
if batch_ready:
    model.train_net()
```

Sources: [ppo_gae_continuous.py:167-206]()

---

# Page: TD3 (Twin Delayed DDPG)

# TD3 (Twin Delayed DDPG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [td3.py](td3.py)

</details>



## Purpose and Scope

This document covers the Twin Delayed Deep Deterministic Policy Gradient (TD3) algorithm implementation for continuous control reinforcement learning. TD3 addresses overestimation bias in DDPG by using twin Q-networks and delayed policy updates. The implementation supports multiple continuous control environments and includes noise injection mechanisms for exploration and target policy smoothing.

For discrete action space algorithms, see [SAC (Soft Actor-Critic)](#2.1). For the base DDPG algorithm and recurrent variants, see [DDPG and Recurrent Variants](#2.4).

## Algorithm Overview

TD3 enhances DDPG with three key improvements: twin Q-networks (clipped double Q-learning), delayed policy updates, and target policy smoothing. The algorithm maintains six neural networks: two Q-networks, two target Q-networks, one policy network, and one target policy network.

### TD3 Architecture Diagram

```mermaid
graph TB
    subgraph "Twin Q-Networks"
        Q1["q_net1<br/>QNetwork"]
        Q2["q_net2<br/>QNetwork"] 
        TQ1["target_q_net1<br/>QNetwork"]
        TQ2["target_q_net2<br/>QNetwork"]
    end
    
    subgraph "Policy Networks"
        POL["policy_net<br/>PolicyNetwork"]
        TPOL["target_policy_net<br/>PolicyNetwork"]
    end
    
    subgraph "Experience Storage"
        REPLAY["replay_buffer<br/>ReplayBuffer"]
    end
    
    subgraph "Environment Interface"
        ENV["Environment<br/>(Reacher/Pendulum/HalfCheetah)"]
        NORM["NormalizedActions<br/>ActionWrapper"]
    end
    
    POL --> |"get_action()"| ENV
    ENV --> |"(s,a,r,s',done)"| REPLAY
    REPLAY --> |"sample(batch_size)"| Q1
    REPLAY --> Q2
    
    Q1 --> |"min(Q1,Q2)"| TQ1
    Q2 --> TQ2
    POL --> |"delayed update"| TPOL
    
    TQ1 --> |"target_q_value"| Q1
    TQ2 --> Q2
    TPOL --> |"target policy smoothing"| TQ1
    TPOL --> TQ2
    
    ENV -.-> NORM
```

Sources: [td3.py:223-331](), [td3.py:1-5]()

## Core Components

### Neural Network Architectures

The TD3 implementation uses three types of neural networks with specific architectural patterns:

| Network Type | Class | Input Dimensions | Output Dimensions | Key Features |
|--------------|-------|------------------|-------------------|--------------|
| Q-Network | `QNetwork` | state_dim + action_dim | 1 | Concatenates state and action inputs |
| Policy Network | `PolicyNetwork` | state_dim | action_dim * 2 | Outputs mean and log_std for stochastic policy |
| Value Network | `ValueNetwork` | state_dim | 1 | Unused in main TD3 implementation |

#### QNetwork Architecture

The `QNetwork` processes concatenated state-action pairs through a 4-layer fully connected network with ReLU activations:

```mermaid
graph LR
    INPUT["state + action<br/>[state_dim + action_dim]"]
    L1["linear1<br/>ReLU"]
    L2["linear2<br/>ReLU"] 
    L3["linear3<br/>ReLU"]
    L4["linear4<br/>output"]
    OUTPUT["Q-value<br/>[1]"]
    
    INPUT --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> OUTPUT
```

Sources: [td3.py:110-128]()

#### PolicyNetwork Architecture

The `PolicyNetwork` implements a stochastic policy with noise injection capabilities:

```mermaid
graph TB
    INPUT["state<br/>[state_dim]"]
    
    subgraph "Shared Layers"
        L1["linear1<br/>ReLU"]
        L2["linear2<br/>ReLU"]
        L3["linear3<br/>ReLU"] 
        L4["linear4<br/>ReLU"]
    end
    
    subgraph "Output Heads"
        MEAN["mean_linear<br/>tanh"]
        LSTD["log_std_linear<br/>clamp"]
    end
    
    subgraph "Action Generation"
        NORMAL["Normal(0,1)"]
        TANH["tanh(mean + std*z)"]
        NOISE["+ exploration_noise"]
    end
    
    ACTION["action<br/>[action_dim]"]
    
    INPUT --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> MEAN
    L4 --> LSTD
    
    MEAN --> TANH
    LSTD --> TANH
    NORMAL --> TANH
    TANH --> NOISE
    NOISE --> ACTION
```

Sources: [td3.py:131-221]()

### Experience Replay System

The `ReplayBuffer` implements a circular buffer for storing and sampling experience tuples:

```mermaid
graph LR
    subgraph "ReplayBuffer Operations"
        PUSH["push()<br/>Store (s,a,r,s',done)"]
        SAMPLE["sample()<br/>Random batch sampling"]
        BUFFER["buffer[]<br/>Circular array"]
        POS["position<br/>Write pointer"]
    end
    
    ENV_DATA["Environment<br/>Transitions"] --> PUSH
    PUSH --> BUFFER
    BUFFER --> |"position update"| POS
    BUFFER --> SAMPLE
    SAMPLE --> |"batch_size transitions"| TRAINER["TD3_Trainer.update()"]
```

Sources: [td3.py:44-68]()

## TD3 Training Algorithm

### Update Mechanism

The `TD3_Trainer.update()` method implements the core TD3 algorithm with twin Q-networks and delayed policy updates:

```mermaid
graph TB
    START["Sample batch from replay_buffer"]
    
    subgraph "Q-Network Updates (Every Step)"
        QUPDATE1["Update q_net1<br/>MSE loss vs target"]
        QUPDATE2["Update q_net2<br/>MSE loss vs target"]
        TARGET_CALC["target_q_value = reward + γ * min(target_Q1, target_Q2)"]
    end
    
    subgraph "Policy Update (Delayed)"
        POLICY_CHECK{"update_cnt %<br/>policy_target_update_interval == 0?"}
        POLICY_UPDATE["Update policy_net<br/>Maximize Q1(s, π(s))"]
        SOFT_UPDATE["Soft update all target networks"]
    end
    
    INCREMENT["update_cnt += 1"]
    
    START --> TARGET_CALC
    TARGET_CALC --> QUPDATE1
    TARGET_CALC --> QUPDATE2
    QUPDATE1 --> POLICY_CHECK
    QUPDATE2 --> POLICY_CHECK
    
    POLICY_CHECK -->|"Yes"| POLICY_UPDATE
    POLICY_CHECK -->|"No"| INCREMENT
    POLICY_UPDATE --> SOFT_UPDATE
    SOFT_UPDATE --> INCREMENT
```

Sources: [td3.py:265-317]()

### Key TD3 Features Implementation

| Feature | Implementation Details | Code Location |
|---------|----------------------|---------------|
| Twin Q-Networks | Two separate `QNetwork` instances with independent optimizers | [td3.py:228-231]() |
| Clipped Double Q-Learning | `torch.min(target_q_net1, target_q_net2)` for target calculation | [td3.py:283]() |
| Delayed Policy Updates | Update policy every `policy_target_update_interval` steps | [td3.py:296]() |
| Target Policy Smoothing | Add clipped noise to target policy actions | [td3.py:278]() |
| Exploration Noise | Add noise to actions during environment interaction | [td3.py:395]() |

## Training Configuration

### Environment Support

The implementation supports multiple continuous control environments with different action scaling:

```mermaid
graph LR
    subgraph "Environment Types"
        REACHER["Reacher<br/>Custom Environment"]
        PENDULUM["Pendulum-v0<br/>OpenAI Gym"]
        CHEETAH["HalfCheetah-v2<br/>MuJoCo"]
    end
    
    subgraph "Action Processing"
        NORM["NormalizedActions<br/>Wrapper"]
        SCALE["action_range<br/>Scaling Factor"]
    end
    
    REACHER --> |"action_range=10.0"| SCALE
    PENDULUM --> NORM
    CHEETAH --> NORM
    NORM --> |"action_range=1.0"| SCALE
```

Sources: [td3.py:340-360]()

### Hyperparameter Configuration

Key training hyperparameters and their default values:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `batch_size` | 300 | Mini-batch size for network updates |
| `hidden_dim` | 512 | Hidden layer dimensions for all networks |
| `policy_target_update_interval` | 3 | Delayed policy update frequency |
| `explore_noise_scale` | 0.5 | Exploration noise standard deviation |
| `eval_noise_scale` | 0.5 | Target policy smoothing noise |
| `soft_tau` | 1e-2 | Target network soft update rate |
| `reward_scale` | 1.0 | Reward normalization factor |

Sources: [td3.py:365-378]()

## Model Persistence

The TD3 trainer provides model saving and loading functionality for the three main networks:

```mermaid
graph LR
    subgraph "Save Operations"
        SAVE_METHOD["save_model(path)"]
        SAVE_Q1["torch.save(q_net1.state_dict())"]
        SAVE_Q2["torch.save(q_net2.state_dict())"] 
        SAVE_POL["torch.save(policy_net.state_dict())"]
    end
    
    subgraph "Load Operations" 
        LOAD_METHOD["load_model(path)"]
        LOAD_Q1["q_net1.load_state_dict()"]
        LOAD_Q2["q_net2.load_state_dict()"]
        LOAD_POL["policy_net.load_state_dict()"]
        EVAL_MODE["Set networks to eval()"]
    end
    
    SAVE_METHOD --> SAVE_Q1
    SAVE_METHOD --> SAVE_Q2
    SAVE_METHOD --> SAVE_POL
    
    LOAD_METHOD --> LOAD_Q1
    LOAD_METHOD --> LOAD_Q2
    LOAD_METHOD --> LOAD_POL
    LOAD_Q1 --> EVAL_MODE
    LOAD_Q2 --> EVAL_MODE
    LOAD_POL --> EVAL_MODE
```

Sources: [td3.py:319-330]()

## Usage Patterns

### Training Loop

The main training loop demonstrates the standard TD3 training pattern with exploration and experience collection:

1. **Exploration Phase**: Use random actions for initial `explore_steps`
2. **Policy Phase**: Use policy network with exploration noise
3. **Learning Phase**: Update networks when replay buffer has sufficient data
4. **Evaluation Phase**: Periodic model saving and reward plotting

### Action Selection Strategies

| Mode | Method | Noise Type | Use Case |
|------|--------|------------|----------|
| Exploration | `get_action(deterministic=False)` | Exploration noise | Training interaction |
| Evaluation | `get_action(deterministic=True)` | No noise | Performance assessment |
| Random | `sample_action()` | Uniform random | Initial exploration |

Sources: [td3.py:384-448]()

---

# Page: DDPG and Recurrent Variants

# DDPG and Recurrent Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/policy_networks.cpython-36.pyc](common/__pycache__/policy_networks.cpython-36.pyc)
- [common/__pycache__/value_networks.cpython-36.pyc](common/__pycache__/value_networks.cpython-36.pyc)
- [common/policy_networks.py](common/policy_networks.py)
- [common/value_networks.py](common/value_networks.py)
- [model/rdpg_policy](model/rdpg_policy)
- [model/rdpg_q](model/rdpg_q)
- [model/rdpg_target_q](model/rdpg_target_q)
- [rdpg.py](rdpg.py)

</details>



This document covers the Deep Deterministic Policy Gradient (DDPG) algorithm and its recurrent neural network extensions implemented in this repository. These implementations handle continuous control tasks and their recurrent variants address environments with sequential dependencies or partial observability.

For discrete action space algorithms, see [Actor-Critic Methods](#2.5). For other continuous control methods, see [SAC (Soft Actor-Critic)](#2.1) and [TD3 (Twin Delayed DDPG)](#2.3).

## Algorithm Overview

DDPG is an off-policy actor-critic algorithm that combines deterministic policy gradients with deep Q-learning for continuous action spaces. The recurrent variants (RDPG) extend DDPG with LSTM or GRU networks to handle sequential observations and maintain memory across timesteps.

```mermaid
graph TB
    subgraph "DDPG Components"
        DPG_Policy["DPG_PolicyNetwork<br/>Deterministic Policy"]
        QNet["QNetwork<br/>Action-Value Function"]
        TargetPolicy["Target Policy Network"]
        TargetQ["Target Q Network"]
    end
    
    subgraph "RDPG Extensions"
        LSTM_Policy["DPG_PolicyNetworkLSTM/LSTM2<br/>Recurrent Policy"]
        LSTM_Q["QNetworkLSTM/LSTM2<br/>Recurrent Q-Function"]
        GRU_Q["QNetworkGRU<br/>GRU Alternative"]
    end
    
    subgraph "Training Infrastructure"
        RDPG_Class["RDPG<br/>Main Algorithm Class"]
        ReplayBuffer["ReplayBufferLSTM2<br/>Sequential Experience Storage"]
        NormActions["NormalizedActions<br/>Action Space Wrapper"]
    end
    
    DPG_Policy --> LSTM_Policy
    QNet --> LSTM_Q
    QNet --> GRU_Q
    RDPG_Class --> LSTM_Policy
    RDPG_Class --> LSTM_Q
    RDPG_Class --> ReplayBuffer
```

Sources: [rdpg.py:47-139](), [common/policy_networks.py:40-234](), [common/value_networks.py:53-148]()

## Network Architectures

The repository implements both standard feedforward networks and recurrent variants with different architectural approaches for handling sequential data.

### Policy Networks

```mermaid
graph TB
    subgraph "Standard DDPG Policy"
        Input1["State Input"]
        Linear1["Linear Layer 1"]
        Linear2["Linear Layer 2"] 
        Linear3["Linear Layer 3"]
        Output1["Tanh(Action Output)"]
        
        Input1 --> Linear1
        Linear1 --> Linear2
        Linear2 --> Linear3
        Linear3 --> Output1
    end
    
    subgraph "LSTM Policy (Two-Branch)"
        StateIn["State Input"]
        LastAction["Last Action Input"]
        FC_Branch["FC Branch<br/>linear1(state)"]
        LSTM_Branch["LSTM Branch<br/>linear2(state+last_action)"]
        LSTM_Layer["LSTM Layer"]
        Merge["Merge Branches<br/>linear3(concat)"]
        PolicyOut["Tanh(Action Output)"]
        
        StateIn --> FC_Branch
        StateIn --> LSTM_Branch
        LastAction --> LSTM_Branch
        LSTM_Branch --> LSTM_Layer
        FC_Branch --> Merge
        LSTM_Layer --> Merge
        Merge --> PolicyOut
    end
    
    subgraph "LSTM Policy (Single-Branch)"
        StateIn2["State Input"]
        LastAction2["Last Action Input"]
        Concat["Concatenate<br/>linear1(state+last_action)"]
        LSTM2["LSTM Layer"]
        Linear_Out["linear2 → linear3"]
        PolicyOut2["Tanh(Action Output)"]
        
        StateIn2 --> Concat
        LastAction2 --> Concat
        Concat --> LSTM2
        LSTM2 --> Linear_Out
        Linear_Out --> PolicyOut2
    end
```

The `DPG_PolicyNetwork` implements standard DDPG with three linear layers and tanh activation. The LSTM variants add recurrent memory:

- **Two-Branch Architecture** (`DPG_PolicyNetworkLSTM`): Parallel processing of current state and sequential history, inspired by "Sim-to-Real Transfer of Robotic Control with Dynamics Randomization"
- **Single-Branch Architecture** (`DPG_PolicyNetworkLSTM2`): Sequential processing following "Memory-based control with recurrent neural networks"

Sources: [common/policy_networks.py:40-92](), [common/policy_networks.py:93-165](), [common/policy_networks.py:167-234]()

### Q-Network Architectures

```mermaid
graph TB
    subgraph "Standard Q-Network"
        StateAction["State + Action Input"]
        QLinear1["Linear Layer 1"]
        QLinear2["Linear Layer 2"]
        QLinear3["Linear Layer 3"] 
        QOutput["Q-Value Output"]
        
        StateAction --> QLinear1
        QLinear1 --> QLinear2
        QLinear2 --> QLinear3
        QLinear3 --> QOutput
    end
    
    subgraph "LSTM Q-Network (Two-Branch)"
        QState["State Input"]
        QAction["Action Input"]
        QLastAction["Last Action Input"]
        QFC["FC Branch<br/>linear1(state+action)"]
        QLSTM_Input["LSTM Branch<br/>linear2(state+last_action)"]
        QLSTM["LSTM Layer"]
        QMerge["Merge<br/>linear3(concat)"]
        QValueOut["Q-Value Output"]
        
        QState --> QFC
        QState --> QLSTM_Input
        QAction --> QFC
        QLastAction --> QLSTM_Input
        QLSTM_Input --> QLSTM
        QFC --> QMerge
        QLSTM --> QMerge
        QMerge --> QValueOut
    end
```

The Q-networks follow similar patterns to policy networks, with the standard version taking concatenated state-action inputs and LSTM variants processing sequential information.

Sources: [common/value_networks.py:53-71](), [common/value_networks.py:72-113](), [common/value_networks.py:114-148]()

## RDPG Implementation

The main `RDPG` class orchestrates training with recurrent networks, handling the complexities of sequential experience replay and hidden state management.

### Core Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Policy Network | `DPG_PolicyNetworkLSTM2` | Generates actions from state and hidden state |
| Q-Network | `QNetworkLSTM2` | Evaluates state-action values with memory |
| Target Networks | Soft-updated copies | Stable training targets |
| Experience Replay | `ReplayBufferLSTM2` | Stores episodes with hidden states |

```mermaid
graph LR
    subgraph "RDPG Training Loop"
        Env["Environment"]
        Policy["policy_net.get_action()"]
        QNet["qnet.forward()"]
        TargetQ["target_qnet.forward()"]
        TargetPolicy["target_policy_net.evaluate()"]
        Buffer["ReplayBufferLSTM2"]
        
        Env --> Policy
        Policy --> Env
        Env --> Buffer
        Buffer --> QNet
        Buffer --> TargetQ
        Buffer --> TargetPolicy
        QNet --> Policy
    end
```

The RDPG implementation uses single-branch LSTM networks (`LSTM2` variants) by default, with commented alternatives for two-branch architectures.

Sources: [rdpg.py:47-139]()

### Hidden State Management

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant RDPG as "RDPG Agent"
    participant Policy as "Policy Network"
    participant Buffer as "Replay Buffer"
    
    Note over RDPG: Initialize hidden_out = zeros
    
    loop Episode Steps
        RDPG->>Policy: get_action(state, last_action, hidden_in)
        Policy-->>RDPG: action, hidden_out
        RDPG->>Env: step(action)
        Env-->>RDPG: next_state, reward, done
        Note over RDPG: hidden_in = hidden_out
    end
    
    RDPG->>Buffer: push(episode_data, ini_hidden_in, ini_hidden_out)
    
    loop Training Updates
        Buffer-->>RDPG: sample(batch_size) # Returns episodes with hidden states
        RDPG->>RDPG: compute_losses()
        RDPG->>RDPG: update_networks()
    end
```

The algorithm maintains LSTM hidden states across episode steps and stores initial hidden states in the replay buffer for proper sequence reconstruction during training.

Sources: [rdpg.py:206-257]()

### Training Process

The RDPG training process differs from standard DDPG in its handling of sequential data:

1. **Episode Collection**: Each episode is collected with maintained hidden states, storing complete sequences rather than individual transitions
2. **Batch Sampling**: Episodes are sampled as complete sequences with their initial hidden states
3. **Network Updates**: Both policy and Q-networks are updated using sequential data with proper hidden state initialization

```mermaid
graph TB
    subgraph "Training Update Cycle"
        Sample["sample(batch_size)<br/>Get episode sequences"]
        PolicyEval["policy_net.evaluate()<br/>Current policy actions"]
        TargetEval["target_policy_net.evaluate()<br/>Target policy actions"]
        QCurrent["qnet(state, action, last_action)<br/>Current Q-values"]
        QTarget["target_qnet(next_state, new_next_action)<br/>Target Q-values"]
        QLoss["MSE Loss<br/>predict_q vs target_q"]
        PolicyLoss["Policy Loss<br/>-mean(predict_new_q)"]
        Update["Soft update target networks"]
        
        Sample --> PolicyEval
        Sample --> TargetEval
        Sample --> QCurrent
        TargetEval --> QTarget
        QCurrent --> QLoss
        QTarget --> QLoss
        PolicyEval --> PolicyLoss
        QLoss --> Update
        PolicyLoss --> Update
    end
```

Sources: [rdpg.py:85-125]()

## Alternative Architectures

### GRU Networks

The repository includes GRU alternatives to LSTM networks, which can be more computationally efficient while maintaining similar sequential modeling capabilities.

```mermaid
graph LR
    subgraph "GRU vs LSTM Comparison"
        LSTM_Complexity["LSTM<br/>- Hidden + Cell State<br/>- 3 Gates<br/>- More Parameters"]
        GRU_Simplicity["GRU<br/>- Single Hidden State<br/>- 2 Gates<br/>- Fewer Parameters"]
        
        LSTM_Complexity -.->|"Alternative"| GRU_Simplicity
    end
```

The `QNetworkGRU` and `SAC_PolicyNetworkGRU` provide GRU-based alternatives with similar two-branch architectures.

Sources: [common/value_networks.py:150-179](), [common/policy_networks.py:451-533]()

### Network Architecture Trade-offs

| Architecture | Memory Complexity | Computational Cost | Use Case |
|--------------|-------------------|-------------------|-----------|
| Standard DDPG | O(1) | Low | Fully observable environments |
| Two-Branch LSTM | O(sequence_length) | High | Complex sequential dependencies |
| Single-Branch LSTM | O(sequence_length) | Medium | Moderate sequential dependencies |
| GRU Variants | O(sequence_length) | Medium-Low | Balance of memory and efficiency |

## Model Persistence

The RDPG implementation supports model saving and loading for both training checkpoints and deployment:

```python
# Saving models
alg.save_model(model_path)  # Saves policy, q-network, and target networks

# Loading models  
alg.load_model(model_path)  # Loads and sets to eval mode
```

The saved models include:
- `{path}_policy`: Policy network state dict
- `{path}_q`: Q-network state dict  
- `{path}_target_q`: Target Q-network state dict

Sources: [rdpg.py:127-138](), [model/rdpg_policy](), [model/rdpg_q]()

## Environment Integration

The implementation includes environment wrappers for action space normalization:

```python
class NormalizedActions(gym.ActionWrapper):
    def _action(self, action):
        # Maps [-1, 1] to [action_space.low, action_space.high]
    
    def _reverse_action(self, action):
        # Maps [action_space.low, action_space.high] to [-1, 1]
```

This ensures that policy networks can output actions in a normalized range while the environment receives properly scaled actions.

Sources: [rdpg.py:147-165]()

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ac.py](ac.py)

</details>



This document covers the vanilla Actor-Critic and A2C (Advantage Actor-Critic) implementations that support both discrete and continuous action spaces. The implementation provides a foundational approach to policy gradient methods with value function baselines for variance reduction.

For more advanced policy gradient methods with clipping mechanisms, see [PPO (Proximal Policy Optimization)](#2.2). For entropy-regularized actor-critic methods with twin Q-networks, see [SAC (Soft Actor-Critic)](#2.1).

## Algorithm Overview

The Actor-Critic implementation follows the classic dual-network architecture where the actor learns the policy π(a|s) and the critic learns the value function V(s). The key distinction between vanilla Actor-Critic and A2C lies in the policy gradient computation:

- **Vanilla Actor-Critic**: Policy loss = -log_prob(a) × Q(s,a)  
- **A2C**: Policy loss = -log_prob(a) × [Q(s,a) - V(s)] = -log_prob(a) × Advantage(s,a)

```mermaid
graph TB
    subgraph "Actor-Critic Architecture"
        State["state"] --> Actor["ActorNetwork"]
        State --> Critic["CriticNetwork"]
        
        Actor --> ActionProbs["action_probs / mean_log_std"]
        Critic --> StateValue["state_value V(s)"]
        
        ActionProbs --> ActionSampling["Action Sampling"]
        ActionSampling --> Action["selected_action"]
        
        subgraph "Environment Interaction"
            Action --> Env["Environment"]
            Env --> Reward["reward"]
            Env --> NextState["next_state"]
        end
        
        subgraph "Loss Computation"
            StateValue --> TDError["TD Error / Advantage"]
            Reward --> TDError
            NextState --> TDError
            
            TDError --> PolicyLoss["Policy Loss"]
            ActionProbs --> PolicyLoss
            
            StateValue --> ValueLoss["Value Loss"]
            TDError --> ValueLoss
        end
    end
```

Sources: [ac.py:1-10]()

## Network Architectures

### ActorNetwork Class

The `ActorNetwork` supports multiple action space configurations through conditional architecture:

| Configuration | Network Output | Action Selection |
|---------------|----------------|-------------------|
| Discrete + Non-deterministic | Softmax probabilities | Categorical sampling |
| Continuous + Non-deterministic | Mean and log_std | Normal distribution sampling |
| Deterministic | Direct action values | Direct output or argmax |

```mermaid
graph TB
    subgraph "ActorNetwork Forward Pass"
        Input["input_state"] --> Linear1["linear1 (ReLU)"]
        Linear1 --> Linear2["linear2 (ReLU)"]
        
        Linear2 --> DiscreteCheck{"DISCRETE?"}
        
        DiscreteCheck -->|Yes| Linear3Discrete["linear3 → softmax"]
        DiscreteCheck -->|No| ContinuousCheck{"DETERMINISTIC?"}
        
        ContinuousCheck -->|Yes| Linear3Cont["linear3 → direct_action"]
        ContinuousCheck -->|No| MeanLogStd["mean_linear & log_std_linear"]
        
        Linear3Discrete --> CategoricalSample["Categorical.sample()"]
        MeanLogStd --> NormalSample["Normal.sample() with tanh"]
        Linear3Cont --> DirectAction["direct_action"]
        
        CategoricalSample --> FinalAction["final_action"]
        NormalSample --> FinalAction
        DirectAction --> FinalAction
    end
```

The network maintains critical state for gradient tracking through `saved_logprobs` and `saved_entropies` lists.

Sources: [ac.py:88-201]()

### CriticNetwork Class

The `CriticNetwork` implements a simple value function approximator:

```mermaid
graph TB
    subgraph "CriticNetwork Architecture"
        StateInput["state_input"] --> CriticLinear1["linear1 (ReLU)"]
        CriticLinear1 --> CriticLinear2["linear2 (ReLU)"]
        CriticLinear2 --> CriticLinear3["linear3 → scalar_value"]
        
        CriticLinear3 --> SavedValues["saved_values list"]
        CriticLinear3 --> SavedNextValues["saved_nextvalues list"]
    end
```

The critic maintains `saved_values` and `saved_nextvalues` for gradient computation during updates.

Sources: [ac.py:203-223]()

## Update Methods

The implementation provides two distinct update approaches:

### Update0: Monte Carlo Returns Approach

This approach replaces V(s') with actual episode returns R(s'):

```mermaid
graph LR
    subgraph "Update0 Flow"
        Rewards["rewards list"] --> Discounting["Reverse discounting R = r + γR"]
        Discounting --> Normalization["(R - mean) / std"]
        Normalization --> TDCompute["td_error = R - V(s)"]
        
        TDCompute --> PolicyLoss["policy_loss = -log_prob × td_error"]
        TDCompute --> ValueLoss["value_loss = smooth_l1_loss(V(s), R)"]
        
        PolicyLoss --> EntropyBoost["- entropy_lambda × entropy"]
        EntropyBoost --> ActorOptim["actor_optimizer.step()"]
        ValueLoss --> CriticOptim["critic_optimizer.step()"]
    end
```

Key features:
- Uses `smooth_l1_loss` for value function updates
- Includes entropy regularization with coefficient `entropy_lambda=1e-3`
- Advantage computation: `td_error = r - value.detach().item()`

Sources: [ac.py:244-280]()

### Update1: Temporal Difference Approach

This approach uses traditional TD learning with V(s'):

```mermaid
graph LR
    subgraph "Update1 Flow"
        States["saved_values V(s)"] --> TDTarget["TD_target = r + γV(s')"]
        NextStates["saved_nextvalues V(s')"] --> TDTarget
        Rewards["rewards"] --> TDTarget
        
        TDTarget --> ValueLoss["MSE_loss(V(s), TD_target)"]
        TDTarget --> Advantage["advantage = r + γV(s') - V(s)"]
        
        Advantage --> PolicyLoss["policy_loss = -log_prob × advantage"]
        
        PolicyLoss --> ActorUpdate["actor_optimizer.step()"]
        ValueLoss --> CriticUpdate["critic_optimizer.step()"]
    end
```

Key differences from Update0:
- Uses `MSELoss` instead of `smooth_l1_loss`
- No entropy regularization
- Bootstraps from next state value: `r + gamma * next_state_value`

Sources: [ac.py:285-310]()

## Environment Support

The implementation supports three environment types with automatic configuration:

| Environment | Action Space | State Dim | Hidden Dim | Max Steps |
|-------------|--------------|-----------|------------|-----------|
| CartPole-v0 | Discrete (2) | 4 | 30 | 1000 |
| Pendulum-v0 | Continuous (1) | 3 | 128 | 150 |
| Reacher | Continuous (2-4) | Variable | 512 | 20 |

### Environment Configuration Logic

```mermaid
graph TB
    EnvChoice["ENV selection"] --> CartPole{"CartPole-v0?"}
    CartPole -->|Yes| DiscreteConfig["DISCRETE=True, hidden_dim=30"]
    CartPole -->|No| Pendulum{"Pendulum-v0?"}
    
    Pendulum -->|Yes| ContinuousConfig["DISCRETE=False, hidden_dim=128"]
    Pendulum -->|No| ReacherConfig["Custom Reacher env, hidden_dim=512"]
    
    DiscreteConfig --> GymWrap["gym.make(ENV)"]
    ContinuousConfig --> NormalizedWrap["NormalizedActions(gym.make(ENV))"]
    ReacherConfig --> CustomReacher["Reacher(screen_size, num_joints, ...)"]
```

The `NormalizedActions` wrapper transforms continuous actions to the environment's action space bounds:

Sources: [ac.py:314-331](), [ac.py:348-382]()

## Implementation Details

### Key Configuration Flags

| Flag | Purpose | Default |
|------|---------|---------|
| `DISCRETE` | Action space type | True |
| `DETERMINISTIC` | Action selection method | False |
| `ON_POLICY` | Training mode | True |
| `UPDATE` | Update approach | 'Approach0' |

### Training Loop Structure

The main training loop follows an episodic structure:

1. **Episode Initialization**: Reset environment and clear saved tensors
2. **Action Selection**: Use `actor_net.evaluate_action()` for gradient-enabled actions
3. **Environment Step**: Execute action and collect reward/next_state
4. **Value Computation**: Compute `state_value` and `next_state_value` 
5. **Tensor Storage**: Save `log_prob`, `value`, and `entropy` in network lists
6. **Episode Update**: Call `Update0()` or `Update1()` with collected rewards

### Gradient Flow Management

Critical implementation detail: gradients are preserved through saved tensors in network attributes:

- `actor_net.saved_logprobs`: Log probabilities for policy gradient
- `actor_net.saved_entropies`: Entropy values for exploration bonus
- `critic_net.saved_values`: State values V(s) for advantage computation
- `critic_net.saved_nextvalues`: Next state values V(s') for TD learning

Sources: [ac.py:392-473]()

---

# Page: Multi-Agent Reinforcement Learning

# Multi-Agent Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/wrappers.py](common/wrappers.py)
- [qmix.py](qmix.py)

</details>



## Purpose and Scope

This section covers the multi-agent reinforcement learning implementation in the repository, specifically focusing on the QMIX (Monotonic Value Function Factorisation) algorithm. The implementation provides a complete framework for cooperative multi-agent learning where agents share rewards and work toward common objectives.

For single-agent reinforcement learning algorithms, see sections [2.1](#2.1) through [2.5](#2.5). For shared infrastructure components used across algorithms, see [3](#3).

## Algorithm Overview

The QMIX algorithm addresses the challenge of cooperative multi-agent reinforcement learning by learning a centralized action-value function that factorizes into individual agent Q-functions while maintaining monotonicity constraints. This approach enables centralized training with decentralized execution.

### Core QMIX Components

```mermaid
graph TB
    subgraph "QMIX Architecture"
        RNNAgent["RNNAgent<br/>Individual Agent Networks"]
        QMixNetwork["QMix<br/>Mixing Network"]
        ReplayBuffer["ReplayBufferGRU<br/>Episode Storage"]
        Trainer["QMix_Trainer<br/>Training Coordinator"]
    end
    
    subgraph "Environment Layer"
        PettingZoo["PettingZoo Environments<br/>Cooperative Games"]
        Wrapper["Dict2TupleWrapper<br/>Environment Preprocessing"]
    end
    
    subgraph "Training Process"
        Episode["Episode Collection"]
        Mixing["Q-Value Mixing"]
        Update["Network Updates"]
    end
    
    PettingZoo --> Wrapper
    Wrapper --> RNNAgent
    RNNAgent --> QMixNetwork
    QMixNetwork --> ReplayBuffer
    ReplayBuffer --> Trainer
    
    Trainer --> Episode
    Episode --> Mixing
    Mixing --> Update
    Update --> RNNAgent
    Update --> QMixNetwork
```

**Sources:** [qmix.py:1-500]()

## Architecture Components

### Individual Agent Networks

The `RNNAgent` class implements individual agent policies using GRU networks to handle partial observability and sequential dependencies.

```mermaid
graph LR
    subgraph "RNNAgent Forward Pass"
        StateInput["state<br/>[batch, seq, agents, features]"]
        ActionInput["last_action<br/>[batch, seq, agents, action_shape]"]
        HiddenInput["hidden_in<br/>[1, batch, agents, hidden_dim]"]
        
        Concat["Concatenation"]
        Linear1["linear1<br/>Input Processing"]
        Linear2["linear2<br/>Feature Extraction"]
        GRU["rnn (GRU)<br/>Sequential Processing"]
        Linear3["linear3<br/>Hidden Processing"]
        Output["linear4<br/>Q-Values Output"]
        
        StateInput --> Concat
        ActionInput --> Concat
        Concat --> Linear1
        Linear1 --> Linear2
        Linear2 --> GRU
        HiddenInput --> GRU
        GRU --> Linear3
        Linear3 --> Output
        Output --> QValues["Q-Values<br/>[batch, seq, agents, action_shape, num_actions]"]
    end
```

The agent network processes state and previous action information through a GRU layer to produce action-value estimates for each possible action.

**Sources:** [qmix.py:125-175]()

### Mixing Network Architecture

The `QMix` class implements the central mixing network that combines individual agent Q-values into a joint action-value function while maintaining monotonicity.

```mermaid
graph TB
    subgraph "QMix Mixing Network"
        AgentQs["agent_qs<br/>[batch, seq, agents, action_shape]"]
        States["states<br/>[batch, seq, agents, features]"]
        
        HyperW1["hyper_w_1<br/>Hypernetwork for Weights"]
        HyperB1["hyper_b_1<br/>Hypernetwork for Bias"]
        HyperWFinal["hyper_w_final<br/>Final Layer Weights"]
        ValueFunction["V(s)<br/>State Value Function"]
        
        Layer1["First Mixing Layer<br/>ELU Activation"]
        Layer2["Final Mixing Layer"]
        
        States --> HyperW1
        States --> HyperB1
        States --> HyperWFinal
        States --> ValueFunction
        
        AgentQs --> Layer1
        HyperW1 --> Layer1
        HyperB1 --> Layer1
        
        Layer1 --> Layer2
        HyperWFinal --> Layer2
        ValueFunction --> Layer2
        
        Layer2 --> QTotal["q_tot<br/>[batch, seq, 1]"]
    end
```

The mixing network uses hypernetworks to generate mixing weights and biases conditioned on the global state, ensuring monotonicity through absolute value constraints.

**Sources:** [qmix.py:197-279]()

### Replay Buffer for Sequential Data

The `ReplayBufferGRU` class stores complete episodes with hidden states for proper GRU training.

| Component | Shape | Description |
|-----------|--------|-------------|
| `hidden_in` | `[1, batch, agents, hidden_dim]` | Initial GRU hidden states |
| `hidden_out` | `[1, batch, agents, hidden_dim]` | Final GRU hidden states |
| `state` | `[seq_len, agents, features]` | State sequences |
| `action` | `[seq_len, agents, action_shape]` | Action sequences |
| `last_action` | `[seq_len, agents, action_shape]` | Previous action sequences |
| `reward` | `[seq_len, agents]` | Reward sequences |
| `next_state` | `[seq_len, agents, features]` | Next state sequences |

**Sources:** [qmix.py:59-118]()

## Training Process

### Training Loop Architecture

```mermaid
graph TD
    subgraph "Training Episode"
        Initialize["Initialize<br/>hidden_out, last_action"]
        Reset["env.reset()"]
        
        subgraph "Episode Loop"
            GetAction["learner.get_action()<br/>RNNAgent.get_action()"]
            Step["env.step(action)"]
            Store["Store Transition"]
            UpdateState["Update state, last_action"]
        end
        
        BufferPush["replay_buffer.push()<br/>Store Complete Episode"]
    end
    
    subgraph "Network Updates"
        Sample["replay_buffer.sample()"]
        Forward["Forward Pass<br/>agent() + mixer()"]
        Target["Target Computation<br/>target_agent() + target_mixer()"]
        TDLambda["TD-Lambda Target<br/>_build_td_lambda_targets()"]
        Loss["MSE Loss Computation"]
        Backward["loss.backward()"]
        UpdateTargets["Update Target Networks"]
    end
    
    Initialize --> Reset
    Reset --> GetAction
    GetAction --> Step
    Step --> Store
    Store --> UpdateState
    UpdateState --> GetAction
    Store --> BufferPush
    
    BufferPush --> Sample
    Sample --> Forward
    Forward --> Target
    Target --> TDLambda
    TDLambda --> Loss
    Loss --> Backward
    Backward --> UpdateTargets
```

**Sources:** [qmix.py:426-474](), [qmix.py:333-367]()

### TD-Lambda Target Computation

The training process uses TD-Lambda returns for more stable learning with bootstrapping:

```python
# Simplified TD-Lambda computation from _build_td_lambda_targets
ret[:, -1] = target_qs[:, -1]  # Bootstrap from final timestep
for t in range(ret.shape[1] - 2, -1, -1):
    ret[:, t] = td_lambda * gamma * ret[:, t+1] + (rewards[:, t] + (1 - td_lambda) * gamma * target_qs[:, t+1])
```

**Sources:** [qmix.py:369-380]()

## Environment Integration

### PettingZoo Environment Wrapping

The implementation integrates with PettingZoo cooperative environments using the `Dict2TupleWrapper` for standardized interfaces:

```mermaid
graph LR
    subgraph "Environment Pipeline"
        PettingZoo["PettingZoo Environment<br/>entombed_cooperative_v2"]
        SuperSuit["SuperSuit Wrappers<br/>frame_skip, normalize_obs"]
        Dict2Tuple["Dict2TupleWrapper<br/>Dictionary to Tuple Conversion"]
        
        PettingZoo --> SuperSuit
        SuperSuit --> Dict2Tuple
        
        Dict2Tuple --> ObsSpace["observation_space<br/>Unified Observation Space"]
        Dict2Tuple --> ActionSpace["action_space<br/>Unified Action Space"]
        Dict2Tuple --> Agents["agents<br/>Agent List"]
    end
```

The wrapper handles both RAM and RGB image observations, applying appropriate preprocessing including frame skipping, normalization, and format conversion.

**Sources:** [qmix.py:36-57](), [common/wrappers.py:6-80]()

### Supported Environment Types

| Environment Type | Observation Format | Preprocessing |
|------------------|-------------------|---------------|
| `cooperative_pong_v3` | RGB Image | Frame stacking, resizing, normalization |
| `entombed_cooperative_v2` | RAM/RGB | Frame skipping, normalization |

**Sources:** [qmix.py:6-7](), [qmix.py:412-413]()

## Key Implementation Details

### Network Architecture Parameters

The QMIX implementation uses the following key architectural parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_dim` | 64 | GRU hidden state dimension |
| `hypernet_embed` | 128 | Hypernetwork embedding dimension |
| `embed_dim` | 64 | Mixing network embedding dimension |
| `target_update_interval` | 10 | Frequency of target network updates |

**Sources:** [qmix.py:402-409]()

### Training Configuration

```python
# Key training parameters from main execution
replay_buffer_size = 1e4
max_episodes = 1000
batch_size = 2
update_iter = 1
td_lambda = 0.6
gamma = 0.99
```

**Sources:** [qmix.py:401-407](), [qmix.py:369]()

The implementation provides a complete framework for cooperative multi-agent reinforcement learning with proper handling of sequential dependencies, centralized training, and decentralized execution capabilities.

---

# Page: Optimization Methods

# Optimization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cem/.ipynb_checkpoints/CEM_Categorical_test-checkpoint.ipynb](cem/.ipynb_checkpoints/CEM_Categorical_test-checkpoint.ipynb)
- [cem/.ipynb_checkpoints/CEM_Gaussian_test-checkpoint.ipynb](cem/.ipynb_checkpoints/CEM_Gaussian_test-checkpoint.ipynb)
- [cem/CEM_Categorical_test.ipynb](cem/CEM_Categorical_test.ipynb)
- [cem/CEM_Gaussian_test.ipynb](cem/CEM_Gaussian_test.ipynb)
- [sac_pendulum.py](sac_pendulum.py)

</details>



## Purpose and Scope

This document covers optimization methods implemented in the repository that extend beyond standard reinforcement learning algorithm optimizers. The primary focus is on the Cross-Entropy Method (CEM) for parameter search and optimization tasks. For core RL algorithm implementations, see [SAC](#2.1), [PPO](#2.2), and other algorithm-specific pages.

## Cross-Entropy Method Overview

The Cross-Entropy Method (CEM) is an evolutionary optimization algorithm that iteratively refines a probability distribution to focus on high-performing parameter regions. The repository provides implementations for both categorical and continuous (Gaussian) parameter spaces.

### CEM Algorithm Flow

```mermaid
graph TD
    A["Initialize Distribution"] --> B["Sample N Parameters"]
    B --> C["Evaluate Objective Function f(x)"]
    C --> D["Select Top ratio% Samples"]
    D --> E["Update Distribution Parameters"]
    E --> F{"Converged?"}
    F -->|No| B
    F -->|Yes| G["Return Best Parameters"]
```

**CEM Core Process**
- Sample parameters from current distribution
- Evaluate objective function for each sample
- Select elite samples (top performers)
- Update distribution to fit elite samples
- Repeat until convergence

Sources: [cem/CEM_Categorical_test.ipynb:50-85](), [cem/CEM_Gaussian_test.ipynb:34-51]()

## Categorical Distribution CEM

The categorical CEM implementation optimizes discrete parameter spaces using PyTorch's `Categorical` distribution.

### Implementation Architecture

```mermaid
graph LR
    A["torch.distributions.Categorical"] --> B["sample(N,)"]
    B --> C["f(x) evaluation"]
    C --> D["np.argsort()[:num_selected]"]
    D --> E["count_nonzero() for each category"]
    E --> F["Update probability list"]
    F --> A
```

**Key Components:**
- **Distribution**: `Categorical(torch.tensor(prob_list))`
- **Sampling**: `dist.sample((N,)).numpy()`
- **Selection**: Top `ratio%` samples via `argsort()`
- **Update**: Probability recalculation from elite counts

### Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `N` | Number of samples per iteration | 50 |
| `ratio` | Elite selection ratio | 0.5 |
| `num_itr` | Number of CEM iterations | 5 |
| `x_dim` | Dimension of parameter space | 50 |

Sources: [cem/CEM_Categorical_test.ipynb:50-54](), [cem/CEM_Categorical_test.ipynb:66-78]()

## Gaussian Distribution CEM

The Gaussian CEM implementation handles continuous parameter optimization with two distinct approaches.

### Direct Value Fitting (CEM Test 1)

```mermaid
graph TD
    A["samples = np.random.normal(0,1,N)"] --> B["Select elite samples"]
    B --> C["m = np.mean(selected_samples)"]
    C --> D["std = np.std(selected_samples)"]
    D --> E["samples = np.random.normal(m, std, N)"]
    E --> B
```

This approach directly optimizes the objective function values rather than input parameters.

**Characteristics:**
- Directly fits `f-values` from normal distribution
- Cannot handle parameter-dependent functions `f(x,z)`
- Rapid convergence but limited applicability

### Parameter Space Fitting (CEM Test 2)

```mermaid
graph TD
    A["x = np.random.normal(mean, std, N)"] --> B["f_values = f(x)"]
    B --> C["Select elite x samples"]
    C --> D["Update mean = np.mean(elite_x)"]
    D --> E["Update std = np.std(elite_x)"]
    E --> A
```

This approach optimizes in the parameter space, allowing for complex objective functions.

**Implementation Details:**
- Objective function: `f = lambda x: 3*x**2 + x**4 + 1`
- Parameter sampling from `np.random.normal(mean, std, N)`
- Elite selection based on function evaluations
- Distribution update using elite parameter statistics

Sources: [cem/CEM_Gaussian_test.ipynb:34-51](), [cem/CEM_Gaussian_test.ipynb:76-86]()

## Integration with RL Algorithms

### Parameter Search Applications

CEM can be integrated with RL algorithms for:

1. **Hyperparameter Optimization**: Tuning learning rates, network architectures
2. **Policy Parameter Search**: Direct policy optimization without gradients  
3. **Environment Parameter Tuning**: Optimizing simulation parameters

### Code Integration Points

```mermaid
graph LR
    A["RL Algorithm"] --> B["Parameter Vector θ"]
    B --> C["CEM Optimizer"]
    C --> D["Evaluate Performance"]
    D --> E["Update Distribution"]
    E --> B
    E --> F["Converged θ*"]
    F --> A
```

**Integration Pattern:**
- Extract parameters from RL model as vector
- Use CEM to optimize parameter vector
- Evaluate via episode returns or other metrics
- Update parameter distribution based on performance

## Implementation Considerations

### Convergence Properties

| Method | Convergence Speed | Accuracy | Memory Usage |
|--------|------------------|----------|--------------|
| Categorical CEM | Fast | Limited by sample size | Low |
| Gaussian CEM | Moderate | High with sufficient samples | Low |

### Practical Guidelines

**Sample Size Selection:**
- `N*ratio` should not be too small for categorical distributions
- Larger sample sizes improve accuracy but increase computation
- Balance between exploration and exploitation via `ratio` parameter

**Distribution Updates:**
- Categorical: Direct probability recalculation from counts
- Gaussian: Mean and standard deviation from elite samples
- Both approaches can include soft updates for stability

Sources: [cem/CEM_Categorical_test.ipynb:10-12](), [cem/CEM_Gaussian_test.ipynb:58-62]()

---

# Page: Common Infrastructure

# Common Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/buffers.cpython-36.pyc](common/__pycache__/buffers.cpython-36.pyc)
- [common/__pycache__/policy_networks.cpython-36.pyc](common/__pycache__/policy_networks.cpython-36.pyc)
- [common/__pycache__/value_networks.cpython-36.pyc](common/__pycache__/value_networks.cpython-36.pyc)
- [common/buffers.py](common/buffers.py)
- [common/policy_networks.py](common/policy_networks.py)
- [common/value_networks.py](common/value_networks.py)
- [rdpg.py](rdpg.py)

</details>



This document covers the shared components and infrastructure used across multiple reinforcement learning algorithm implementations in the repository. These components provide reusable neural network architectures, experience replay systems, and environment wrappers that form the foundation for various RL algorithms.

For specific algorithm implementations that use this infrastructure, see [Algorithm Implementations](#2). For advanced research extensions built on top of these components, see [Advanced Features and Extensions](#4).

## System Architecture Overview

The common infrastructure serves as the foundational layer that all RL algorithms in the repository depend on. It provides three main categories of shared components:

```mermaid
graph TB
    subgraph "Algorithm Layer"
        SAC["SAC Variants"]
        PPO["PPO Variants"] 
        TD3["TD3"]
        DDPG["DDPG/RDPG"]
        AC["Actor-Critic"]
        DQN["DQN"]
    end
    
    subgraph "Common Infrastructure Layer"
        subgraph "Neural Network Components"
            PolicyNets["Policy Networks<br/>PolicyNetworkBase<br/>DPG_PolicyNetwork<br/>SAC_PolicyNetwork<br/>TD3_PolicyNetwork"]
            ValueNets["Value Networks<br/>ValueNetworkBase<br/>QNetworkBase<br/>ValueNetwork<br/>QNetwork"]
            RecurrentNets["Recurrent Networks<br/>*NetworkLSTM<br/>*NetworkGRU<br/>*NetworkLSTM2"]
        end
        
        subgraph "Experience Replay"
            BasicBuffer["ReplayBuffer"]
            PERBuffer["ReplayBufferPER"]
            LSTMBuffers["ReplayBufferLSTM<br/>ReplayBufferLSTM2<br/>ReplayBufferGRU"]
        end
        
        subgraph "Environment Layer"
            CustomEnvs["Custom Environments<br/>Reacher"]
            Wrappers["Environment Wrappers<br/>NormalizedActions"]
        end
    end
    
    SAC --> PolicyNets
    SAC --> ValueNets
    SAC --> BasicBuffer
    SAC --> PERBuffer
    SAC --> RecurrentNets
    
    PPO --> PolicyNets
    PPO --> ValueNets
    PPO --> BasicBuffer
    
    TD3 --> PolicyNets
    TD3 --> ValueNets
    TD3 --> BasicBuffer
    
    DDPG --> PolicyNets
    DDPG --> ValueNets
    DDPG --> LSTMBuffers
    DDPG --> RecurrentNets
    
    PolicyNets --> CustomEnvs
    ValueNets --> CustomEnvs
    BasicBuffer --> Wrappers
```

**Sources:** [common/policy_networks.py:1-533](), [common/value_networks.py:1-186](), [common/buffers.py:1-221](), [rdpg.py:47-139]()

## Policy Network Architecture

The policy network components provide a hierarchical set of neural network implementations for different types of policies:

```mermaid
graph TB
    subgraph "Policy Network Hierarchy"
        PolicyBase["PolicyNetworkBase<br/>Base class with common functionality"]
        
        subgraph "Deterministic Policies"
            DPG["DPG_PolicyNetwork<br/>Basic deterministic policy"]
            TD3Policy["TD3_PolicyNetwork<br/>TD3-specific deterministic policy"]
        end
        
        subgraph "Stochastic Policies"
            SAC["SAC_PolicyNetwork<br/>Gaussian stochastic policy"]
        end
        
        subgraph "Recurrent Policies"
            DPGLSTM["DPG_PolicyNetworkLSTM<br/>Two-branch LSTM structure"]
            DPGLSTM2["DPG_PolicyNetworkLSTM2<br/>Single-branch LSTM structure"]
            SACLSTM["SAC_PolicyNetworkLSTM<br/>Stochastic LSTM policy"]
            SACGRU["SAC_PolicyNetworkGRU<br/>Stochastic GRU policy"]
        end
    end
    
    PolicyBase --> DPG
    PolicyBase --> TD3Policy
    PolicyBase --> SAC
    PolicyBase --> DPGLSTM
    PolicyBase --> DPGLSTM2
    PolicyBase --> SACLSTM
    PolicyBase --> SACGRU
    
    subgraph "Key Methods"
        Forward["forward(state) -> action/distribution"]
        Evaluate["evaluate(state) -> action + gradients"]
        GetAction["get_action(state) -> action for environment"]
        Sample["sample_action() -> random action"]
    end
    
    PolicyBase -.-> Forward
    PolicyBase -.-> Evaluate
    PolicyBase -.-> GetAction
    PolicyBase -.-> Sample
```

### Core Policy Network Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `PolicyNetworkBase` | Abstract base class | State/action space handling, common interface |
| `DPG_PolicyNetwork` | Deterministic policies | Tanh output activation, noise injection |
| `SAC_PolicyNetwork` | Stochastic policies | Gaussian distribution output, reparameterization trick |
| `TD3_PolicyNetwork` | TD3 algorithm | Deterministic with target policy smoothing |

**Sources:** [common/policy_networks.py:9-38](), [common/policy_networks.py:40-92](), [common/policy_networks.py:299-363](), [common/policy_networks.py:237-296]()

## Value Network Architecture

The value network components provide Q-function and value function approximation:

```mermaid
graph TB
    subgraph "Value Network Hierarchy"
        ValueBase["ValueNetworkBase<br/>Base class for value functions"]
        QBase["QNetworkBase<br/>Base class for Q-functions"]
        
        subgraph "Standard Networks"
            ValueNet["ValueNetwork<br/>State value V(s)"]
            QNet["QNetwork<br/>Action-value Q(s,a)"]
        end
        
        subgraph "Recurrent Networks"
            QLSTM["QNetworkLSTM<br/>Two-branch LSTM Q-network"]
            QLSTM2["QNetworkLSTM2<br/>Single-branch LSTM Q-network"]
            QGRU["QNetworkGRU<br/>GRU-based Q-network"]
        end
    end
    
    ValueBase --> ValueNet
    ValueBase --> QBase
    QBase --> QNet
    QBase --> QLSTM
    QBase --> QLSTM2
    QBase --> QGRU
    
    subgraph "Network Architecture"
        Layers["4-layer MLP<br/>ReLU activations<br/>Linear output"]
        LSTM["LSTM/GRU cells<br/>Sequence processing<br/>Hidden state management"]
        Branching["Two-branch structure<br/>FC + Recurrent branches<br/>Feature fusion"]
    end
    
    ValueNet -.-> Layers
    QNet -.-> Layers
    QLSTM -.-> LSTM
    QLSTM -.-> Branching
    QLSTM2 -.-> LSTM
    QGRU -.-> LSTM
    QGRU -.-> Branching
```

**Sources:** [common/value_networks.py:10-25](), [common/value_networks.py:26-32](), [common/value_networks.py:34-50](), [common/value_networks.py:53-70]()

## Experience Replay Systems

The repository provides multiple replay buffer implementations to support different algorithm requirements:

```mermaid
graph LR
    subgraph "Replay Buffer Types"
        Basic["ReplayBuffer<br/>Standard experience replay<br/>FIFO circular buffer"]
        PER["ReplayBufferPER<br/>Prioritized Experience Replay<br/>TD-error based sampling"]
        
        subgraph "Recurrent Buffers"
            LSTM["ReplayBufferLSTM<br/>Episode-based storage<br/>Previous action tracking"]
            LSTM2["ReplayBufferLSTM2<br/>Hidden state storage<br/>LSTM initialization"]
            GRU["ReplayBufferGRU<br/>GRU hidden states<br/>Episode sequences"]
        end
    end
    
    subgraph "Buffer Operations"
        Push["push() - Store experience"]
        Sample["sample() - Retrieve batch"]
        Update["update_weights() - PER only"]
        Length["get_length() - Buffer size"]
    end
    
    Basic --> Push
    Basic --> Sample
    Basic --> Length
    
    PER --> Push
    PER --> Sample
    PER --> Update
    PER --> Length
    
    LSTM --> Push
    LSTM --> Sample
    LSTM --> Length
    
    LSTM2 --> Push
    LSTM2 --> Sample
    LSTM2 --> Length
    
    GRU --> Push
    GRU --> Sample
    GRU --> Length
```

### Buffer Comparison

| Buffer Type | Storage Unit | Key Features | Use Case |
|-------------|--------------|--------------|----------|
| `ReplayBuffer` | Single transitions | Basic FIFO, uniform sampling | Standard RL algorithms |
| `ReplayBufferPER` | Single transitions | Priority-based sampling | Improved sample efficiency |
| `ReplayBufferLSTM` | Full episodes | Previous action storage | LSTM without hidden states |
| `ReplayBufferLSTM2` | Full episodes | Hidden state initialization | LSTM with state continuity |
| `ReplayBufferGRU` | Full episodes | GRU hidden state support | GRU-based recurrent policies |

**Sources:** [common/buffers.py:8-38](), [common/buffers.py:39-88](), [common/buffers.py:90-125](), [common/buffers.py:126-176](), [common/buffers.py:178-221]()

## Integration Example

The RDPG implementation demonstrates how these common components work together:

```mermaid
graph TB
    subgraph "RDPG Algorithm Integration"
        RDPGClass["RDPG Class<br/>rdpg.py:47-139"]
        
        subgraph "Network Components"
            QNet["QNetworkLSTM2<br/>Q-function approximation"]
            TargetQNet["QNetworkLSTM2<br/>Target Q-network"]
            PolicyNet["DPG_PolicyNetworkLSTM2<br/>Policy network"]
            TargetPolicyNet["DPG_PolicyNetworkLSTM2<br/>Target policy network"]
        end
        
        subgraph "Experience Management"
            Buffer["ReplayBufferLSTM2<br/>Episode storage with hidden states"]
        end
        
        subgraph "Training Loop"
            Sample["Sample episodes from buffer"]
            Forward["Forward pass through networks"]
            Loss["Compute Q-loss and policy loss"]
            Update["Update network parameters"]
            TargetUpdate["Soft update target networks"]
        end
    end
    
    RDPGClass --> QNet
    RDPGClass --> TargetQNet
    RDPGClass --> PolicyNet
    RDPGClass --> TargetPolicyNet
    RDPGClass --> Buffer
    
    Buffer --> Sample
    QNet --> Forward
    PolicyNet --> Forward
    Forward --> Loss
    Loss --> Update
    Update --> TargetUpdate
```

**Key Integration Points:**
- **Network Initialization**: [rdpg.py:52-61]() shows how networks are instantiated with shared parameters
- **Buffer Integration**: [rdpg.py:87-100]() demonstrates sampling and using hidden states
- **Training Loop**: [rdpg.py:85-125]() shows the complete update cycle using common components

**Sources:** [rdpg.py:47-139](), [rdpg.py:52-61](), [rdpg.py:85-125]()

## Component Reusability

The common infrastructure enables code reuse across different algorithm implementations:

| Component Category | Reused By | Benefits |
|-------------------|-----------|----------|
| Policy Networks | SAC variants, TD3, DDPG, PPO | Consistent policy interfaces, shared optimizations |
| Value Networks | All value-based methods | Standardized Q-function approximation |
| Replay Buffers | All off-policy algorithms | Memory-efficient experience storage |
| Recurrent Components | LSTM/GRU variants of any algorithm | Sequential processing capabilities |

The modular design allows algorithms to mix and match components based on their specific requirements, while maintaining consistent interfaces and implementation patterns across the codebase.

**Sources:** [common/policy_networks.py:1-533](), [common/value_networks.py:1-186](), [common/buffers.py:1-221]()

---

# Page: Neural Network Components

# Neural Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/policy_networks.cpython-36.pyc](common/__pycache__/policy_networks.cpython-36.pyc)
- [common/__pycache__/value_networks.cpython-36.pyc](common/__pycache__/value_networks.cpython-36.pyc)
- [common/policy_networks.py](common/policy_networks.py)
- [common/value_networks.py](common/value_networks.py)
- [rdpg.py](rdpg.py)

</details>



This document covers the reusable neural network architectures that serve as building blocks for policy functions, value functions, and Q-networks across multiple reinforcement learning algorithms in the repository. These components provide standardized implementations with support for both feedforward and recurrent architectures.

For algorithm-specific implementations that use these components, see [Algorithm Implementations](#2). For experience replay systems that work with these networks, see [Experience Replay Systems](#3.2).

## Network Architecture Overview

The neural network infrastructure is organized around a hierarchical class structure with base classes that handle common functionality and specialized implementations for different algorithm requirements.

```mermaid
graph TB
    subgraph "Base Classes"
        PolicyBase["PolicyNetworkBase"]
        ValueBase["ValueNetworkBase"] 
        QBase["QNetworkBase"]
    end
    
    subgraph "Policy Networks"
        DPG["DPG_PolicyNetwork"]
        TD3["TD3_PolicyNetwork"]
        SAC["SAC_PolicyNetwork"]
        DPGLSTM["DPG_PolicyNetworkLSTM"]
        DPGLSTM2["DPG_PolicyNetworkLSTM2"]
        SACLSTM["SAC_PolicyNetworkLSTM"]
        SACGRU["SAC_PolicyNetworkGRU"]
    end
    
    subgraph "Value Networks"
        Value["ValueNetwork"]
        QNet["QNetwork"]
        QLSTM["QNetworkLSTM"]
        QLSTM2["QNetworkLSTM2"]
        QGRU["QNetworkGRU"]
    end
    
    PolicyBase --> DPG
    PolicyBase --> TD3
    PolicyBase --> SAC
    PolicyBase --> DPGLSTM
    PolicyBase --> DPGLSTM2
    PolicyBase --> SACLSTM
    PolicyBase --> SACGRU
    
    ValueBase --> Value
    QBase --> QNet
    QBase --> QLSTM
    QBase --> QLSTM2
    QBase --> QGRU
    
    ValueBase --> QBase
```

Sources: [common/policy_networks.py:9-38](), [common/value_networks.py:10-32]()

## Policy Network Components

Policy networks implement action selection mechanisms for different reinforcement learning algorithms. The architecture supports both deterministic and stochastic policies with optional recurrent memory.

### Base Policy Architecture

The `PolicyNetworkBase` class provides common functionality for state and action space handling:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| State Space Processing | Handles both 1D and high-dimensional states | `_state_dim`, `_state_shape` |
| Action Space Processing | Supports discrete and continuous actions | `_action_dim`, `action_range` |
| Action Sampling | Provides random action generation | `sample_action()` |

The base class defines three core interfaces:
- `forward()` - Network forward pass
- `evaluate()` - Action evaluation with gradients
- `get_action()` - Action selection for environment interaction

Sources: [common/policy_networks.py:9-38]()

### Deterministic Policy Networks

```mermaid
graph LR
    subgraph "DPG_PolicyNetwork"
        State["state"] --> Linear1["linear1 (state_dim → hidden)"]
        Linear1 --> ReLU1["ReLU"]
        ReLU1 --> Linear2["linear2 (hidden → hidden)"]
        Linear2 --> ReLU2["ReLU"] 
        ReLU2 --> Linear3["linear3 (hidden → action_dim)"]
        Linear3 --> Tanh["tanh"]
        Tanh --> Action["action"]
    end
```

The `DPG_PolicyNetwork` implements a standard feedforward deterministic policy:
- 3-layer MLP with ReLU activations
- Tanh output activation for bounded actions
- Xavier initialization for final layer weights
- Supports exploration noise during action selection

Sources: [common/policy_networks.py:40-92]()

### Stochastic Policy Networks

The `SAC_PolicyNetwork` implements stochastic policies for maximum entropy reinforcement learning:

```mermaid
graph LR
    subgraph "SAC_PolicyNetwork"
        State["state"] --> Hidden["4-layer MLP + ReLU"]
        Hidden --> Mean["mean_linear"]
        Hidden --> LogStd["log_std_linear"]
        Mean --> TanhNormal["TanhNormal Distribution"]
        LogStd --> TanhNormal
        TanhNormal --> Action["action"]
        TanhNormal --> LogProb["log_prob"]
    end
```

Key features:
- Separate heads for mean and log standard deviation
- TanhNormal distribution for bounded continuous actions
- Reparameterization trick for differentiable sampling
- Entropy regularization support through log probability computation

Sources: [common/policy_networks.py:299-363]()

### Recurrent Policy Networks

Recurrent variants support sequential decision making with memory. Two architectural patterns are implemented:

#### Two-Branch LSTM Architecture
Used in `DPG_PolicyNetworkLSTM` and `SAC_PolicyNetworkLSTM`:

```mermaid
graph TB
    subgraph "Two-Branch LSTM"
        State["state"] --> FCBranch["FC Branch (state → hidden)"]
        State --> LSTMInput["LSTM Input"]
        LastAction["last_action"] --> LSTMInput
        LSTMInput --> LSTMLayer["LSTM (hidden → hidden)"]
        LSTMLayer --> LSTMBranch["LSTM Branch"]
        FCBranch --> Merge["Concatenate"]
        LSTMBranch --> Merge
        Merge --> Output["Output Layer"]
        
        HiddenIn["hidden_in"] --> LSTMLayer
        LSTMLayer --> HiddenOut["hidden_out"]
    end
```

#### Single-Branch LSTM Architecture  
Used in `DPG_PolicyNetworkLSTM2`:

```mermaid
graph TB
    subgraph "Single-Branch LSTM"
        State["state"] --> Concat["Concatenate"]
        LastAction["last_action"] --> Concat
        Concat --> Linear["Linear Layer"]
        Linear --> LSTM["LSTM Layer"]
        LSTM --> Output["Output Layers"]
        
        HiddenIn["hidden_in"] --> LSTM
        LSTM --> HiddenOut["hidden_out"]
    end
```

Sources: [common/policy_networks.py:93-234](), [common/policy_networks.py:366-533]()

## Value Network Components

Value networks estimate state values and state-action values (Q-functions) for policy evaluation and improvement.

### Value Function Networks

The `ValueNetwork` class implements state value estimation:

| Layer | Input Dimension | Output Dimension | Activation |
|-------|----------------|------------------|------------|
| linear1 | state_dim | hidden_dim | ReLU |
| linear2 | hidden_dim | hidden_dim | ReLU |
| linear3 | hidden_dim | hidden_dim | ReLU |
| linear4 | hidden_dim | 1 | None |

Sources: [common/value_networks.py:34-51]()

### Q-Network Architecture

```mermaid
graph LR
    subgraph "QNetwork Forward Pass"
        State["state"] --> Concat["torch.cat([state, action], 1)"]
        Action["action"] --> Concat
        Concat --> Layer1["linear1 + ReLU"]
        Layer1 --> Layer2["linear2 + ReLU"] 
        Layer2 --> Layer3["linear3 + ReLU"]
        Layer3 --> Layer4["linear4"]
        Layer4 --> QValue["Q-value"]
    end
```

The `QNetwork` concatenates state and action inputs before processing through a 4-layer MLP. This architecture is used across multiple algorithms including SAC, TD3, and DDPG.

Sources: [common/value_networks.py:53-71]()

### Recurrent Q-Networks

Recurrent Q-networks support sequential value estimation with the same two architectural patterns as policy networks:

#### LSTM Q-Network (Two-Branch)
`QNetworkLSTM` follows the dual-branch pattern:
- FC branch processes current state-action pair
- LSTM branch processes state and last action with memory
- Branches merge before final value estimation

#### LSTM Q-Network (Single-Branch)  
`QNetworkLSTM2` uses a unified processing path:
- Concatenates state, action, and last action
- Processes through LSTM with memory
- Single path to value output

The `QNetworkGRU` provides a GRU-based alternative with similar two-branch architecture.

Sources: [common/value_networks.py:72-186]()

## Network Integration Patterns

### Algorithm-Specific Usage

Different algorithms utilize these network components in specific patterns:

| Algorithm | Policy Network | Value Network | Key Features |
|-----------|---------------|---------------|---------------|
| DDPG | `DPG_PolicyNetwork` | `QNetwork` | Deterministic policy |
| TD3 | `TD3_PolicyNetwork` | `QNetwork` | Target policy smoothing |
| SAC | `SAC_PolicyNetwork` | `QNetwork` | Stochastic policy + entropy |
| RDPG | `DPG_PolicyNetworkLSTM2` | `QNetworkLSTM2` | Recurrent memory |

Sources: [rdpg.py:52-61]()

### Memory Management for Recurrent Networks

Recurrent networks require careful hidden state management:

```mermaid
graph TB
    subgraph "LSTM State Flow"
        Episode1["Episode Start"] --> InitHidden["Initialize hidden_out = zeros"]
        InitHidden --> Step1["Step 1: hidden_in = hidden_out"]
        Step1 --> Forward1["forward(state, last_action, hidden_in)"]
        Forward1 --> Update1["hidden_out = lstm_output"]
        Update1 --> Step2["Step 2: hidden_in = hidden_out"]
        Step2 --> Forward2["forward(state, last_action, hidden_in)"]
        Forward2 --> Continue["...continue episode"]
    end
```

Hidden states are passed between timesteps and stored in replay buffers for training consistency.

Sources: [rdpg.py:218-230](), [rdpg.py:271-276]()

---

# Page: Experience Replay Systems

# Experience Replay Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/buffers.cpython-36.pyc](common/__pycache__/buffers.cpython-36.pyc)
- [common/buffers.py](common/buffers.py)

</details>



This document covers the experience replay buffer implementations used across reinforcement learning algorithms in the repository. These buffers store and sample past experiences for training neural networks in off-policy RL algorithms.

For neural network architectures that consume the data from these buffers, see [Neural Network Components](#3.1). For information about the algorithms that use these replay systems, see [Algorithm Implementations](#2).

## Purpose and Architecture Overview

The experience replay systems provide memory storage and sampling mechanisms for off-policy reinforcement learning algorithms. The repository implements five distinct buffer types to handle different neural network architectures and sampling strategies.

```mermaid
graph TB
    subgraph "Experience Replay System Architecture"
        subgraph "Base Components"
            RB["ReplayBuffer<br/>Standard FIFO Buffer"]
            PER["ReplayBufferPER<br/>Prioritized Sampling"]
        end
        
        subgraph "Recurrent Network Buffers"
            LSTM1["ReplayBufferLSTM<br/>Episode Storage + Previous Action"]
            LSTM2["ReplayBufferLSTM2<br/>Hidden State Management"]
            GRU["ReplayBufferGRU<br/>GRU Hidden State Management"]
        end
        
        subgraph "Core Operations"
            PUSH["push()<br/>Store Experience"]
            SAMPLE["sample()<br/>Batch Retrieval"]
            LEN["__len__() / get_length()<br/>Buffer Size"]
        end
        
        subgraph "RL Algorithms"
            SAC_ALG["SAC Variants"]
            PPO_ALG["PPO Variants"]
            TD3_ALG["TD3"]
            DDPG_ALG["DDPG"]
        end
    end
    
    RB --> PUSH
    PER --> PUSH
    LSTM1 --> PUSH
    LSTM2 --> PUSH
    GRU --> PUSH
    
    RB --> SAMPLE
    PER --> SAMPLE
    LSTM1 --> SAMPLE
    LSTM2 --> SAMPLE
    GRU --> SAMPLE
    
    SAMPLE --> SAC_ALG
    SAMPLE --> PPO_ALG
    SAMPLE --> TD3_ALG
    SAMPLE --> DDPG_ALG
    
    PER --> |"TD Error Weighting"| SAMPLE
```

Sources: [common/buffers.py:1-221]()

## Standard Replay Buffer

The `ReplayBuffer` class implements the basic experience replay mechanism used in DQN and other off-policy algorithms. It operates as a ring buffer with fixed capacity and uniform random sampling.

### Core Implementation

The buffer stores transition tuples containing state, action, reward, next state, and termination flag:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__(capacity)` | Initialize buffer with fixed size | `capacity`: Maximum buffer size |
| `push(state, action, reward, next_state, done)` | Store single transition | Standard RL transition tuple |
| `sample(batch_size)` | Random batch sampling | `batch_size`: Number of samples |
| `__len__()` / `get_length()` | Buffer size queries | None |

The ring buffer mechanism ensures efficient memory usage by overwriting old experiences when capacity is reached [common/buffers.py:14-18](). The sampling process uses `numpy.stack` to convert lists of experiences into batch tensors [common/buffers.py:22-23]().

```mermaid
graph LR
    subgraph "ReplayBuffer Flow"
        ENV["Environment<br/>Transitions"] --> PUSH["push()"]
        PUSH --> BUFFER["Ring Buffer<br/>capacity positions"]
        BUFFER --> SAMPLE["sample()"]
        SAMPLE --> BATCH["Batched Tensors<br/>(s, a, r, s', done)"]
        BATCH --> ALGO["RL Algorithm<br/>Training"]
    end
    
    BUFFER --> |"position = (position + 1) % capacity"| PUSH
```

Sources: [common/buffers.py:8-37]()

## Prioritized Experience Replay

The `ReplayBufferPER` class implements Prioritized Experience Replay (PER), which samples experiences based on their temporal difference (TD) error magnitude rather than uniform random sampling.

### Priority-Based Sampling

The PER buffer maintains a weights array parallel to the experience buffer, where higher weights indicate more important experiences:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `weights` array | Store sampling priorities | Initialized with zeros, updated with TD errors |
| `max_weight` | Track maximum priority | Updated when new errors exceed current maximum |
| `delta` | Stability constant | Small constant (10^-4) to prevent zero probabilities |

The sampling process converts weights to probabilities and uses `numpy.random.choice` with importance sampling [common/buffers.py:64-66]():

```python
set_weights = self.weights[:self.position] + self.delta
probabilities = set_weights / sum(set_weights)
self.indices = np.random.choice(range(self.position), batch_size, p=probabilities, replace=False)
```

The `update_weights()` method allows algorithms to adjust priorities based on prediction errors [common/buffers.py:78-81]().

Sources: [common/buffers.py:39-88]()

## Recurrent Network Buffers

Three specialized buffers support recurrent neural networks (RNNs) by handling sequential data and hidden states differently from standard replay buffers.

### LSTM Basic Buffer

`ReplayBufferLSTM` extends the standard buffer for LSTM policies by including previous actions in the stored transitions. This enables the network to maintain temporal context without explicitly storing hidden states [common/buffers.py:101-104]():

```mermaid
graph TB
    subgraph "ReplayBufferLSTM Data Flow"
        EPISODE["Complete Episode"] --> STORE["Store as Single Sample"]
        STORE --> TUPLE["(state, action, last_action,<br/>reward, next_state, done)"]
        TUPLE --> BUFFER["Episode Buffer"]
        BUFFER --> SAMPLE_OUT["Episode Batch<br/>for LSTM Training"]
    end
```

### LSTM Advanced Buffer

`ReplayBufferLSTM2` provides full hidden state management for LSTM networks by storing both input and output hidden states. The hidden states are stored as tuples `(h, c)` representing the hidden and cell states [common/buffers.py:139-142]().

The sampling process handles tensor concatenation along the batch dimension [common/buffers.py:160-163]():

```python
hi_lst = torch.cat(hi_lst, dim=-2).detach() # cat along the batch dim
ho_lst = torch.cat(ho_lst, dim=-2).detach()
ci_lst = torch.cat(ci_lst, dim=-2).detach()
co_lst = torch.cat(co_lst, dim=-2).detach()
```

### GRU Buffer

`ReplayBufferGRU` mirrors the LSTM2 implementation but handles GRU's single hidden state instead of the LSTM's (hidden, cell) tuple structure [common/buffers.py:197-213]().

| Buffer Type | Hidden State Format | Use Case |
|-------------|-------------------|----------|
| `ReplayBufferLSTM` | Previous action only | LSTM with arbitrary initialization |
| `ReplayBufferLSTM2` | (h_in, c_in), (h_out, c_out) | LSTM with state persistence |
| `ReplayBufferGRU` | h_in, h_out | GRU with state persistence |

Sources: [common/buffers.py:90-220]()

## Buffer Selection and Usage Patterns

Different RL algorithms and network architectures require specific buffer types based on their memory and sampling requirements:

```mermaid
graph TD
    subgraph "Buffer Selection Decision Tree"
        START["RL Algorithm"] --> ONPOLICY{"On-Policy?"}
        ONPOLICY --> |"No"| RECURRENT{"Recurrent Network?"}
        ONPOLICY --> |"Yes"| NO_BUFFER["No Buffer Needed<br/>(e.g., PPO)"]
        
        RECURRENT --> |"No"| PRIORITY{"Prioritized Sampling?"}
        RECURRENT --> |"Yes"| RNN_TYPE{"Network Type?"}
        
        PRIORITY --> |"No"| STD_BUFFER["ReplayBuffer"]
        PRIORITY --> |"Yes"| PER_BUFFER["ReplayBufferPER"]
        
        RNN_TYPE --> |"LSTM Simple"| LSTM1_BUFFER["ReplayBufferLSTM"]
        RNN_TYPE --> |"LSTM with States"| LSTM2_BUFFER["ReplayBufferLSTM2"]
        RNN_TYPE --> |"GRU"| GRU_BUFFER["ReplayBufferGRU"]
    end
    
    STD_BUFFER --> |"Used by"| SAC_STD["SAC, TD3, DDPG"]
    PER_BUFFER --> |"Used by"| SAC_PER["SAC Discrete PER"]
    LSTM1_BUFFER --> |"Used by"| RDPG["RDPG variants"]
    LSTM2_BUFFER --> |"Used by"| SAC_LSTM["SAC LSTM variants"]
    GRU_BUFFER --> |"Used by"| SAC_GRU["SAC GRU variants"]
```

### Common Interface

All buffer implementations share a consistent interface to enable algorithm code reuse:

| Method Signature | Purpose | Return Type |
|------------------|---------|-------------|
| `push(*args)` | Store experience | None |
| `sample(batch_size)` | Retrieve batch | Tuple of arrays/tensors |
| `__len__()` | Buffer size | Integer |
| `get_length()` | Buffer size (multiprocessing safe) | Integer |

The `get_length()` method addresses multiprocessing limitations where `__len__()` is not available in proxy objects [common/buffers.py:33-34]().

Sources: [common/buffers.py:1-221]()

---

# Page: Environments and Wrappers

# Environments and Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/wrappers.py](common/wrappers.py)
- [qmix.py](qmix.py)
- [reacher.py](reacher.py)

</details>



This document covers the environment infrastructure and preprocessing utilities used across the reinforcement learning algorithms in this repository. The system provides both custom environment implementations and wrapper utilities for integrating with external environment libraries like PettingZoo.

For information about the neural network components that interact with these environments, see [Neural Network Components](#3.1). For details about the algorithms that train on these environments, see [Algorithm Implementations](#2).

## System Architecture

The environment system consists of three main components: custom environment implementations, environment wrappers for external libraries, and preprocessing pipelines that prepare environments for training.

### Environment System Overview

```mermaid
graph TB
    subgraph "External Environment Libraries"
        PZ["PettingZoo Environments<br/>cooperative_pong_v3<br/>entombed_cooperative_v2"]
        SS["SuperSuit Wrappers<br/>Preprocessing Pipeline"]
    end
    
    subgraph "Custom Environments"
        REACHER["Reacher Environment<br/>reacher.py"]
    end
    
    subgraph "Environment Wrappers"
        D2T["Dict2TupleWrapper<br/>common/wrappers.py"]
        WRAP_ENV["wrap_env Function<br/>qmix.py"]
    end
    
    subgraph "RL Algorithms"
        QMIX["QMIX Algorithm"]
        OTHER_ALGOS["Other Algorithms<br/>SAC, PPO, TD3, etc."]
    end
    
    PZ --> SS
    SS --> WRAP_ENV
    WRAP_ENV --> D2T
    D2T --> QMIX
    
    REACHER --> OTHER_ALGOS
    
    style PZ fill:#f9f9f9
    style REACHER fill:#e1f5fe
    style D2T fill:#fff3e0
```

Sources: [qmix.py:1-57](), [reacher.py:1-185](), [common/wrappers.py:1-80]()

## Custom Environment: Reacher

The `Reacher` class implements a custom robotic arm reaching environment with configurable joint count and visualization capabilities.

### Reacher Environment Architecture

```mermaid
graph TB
    subgraph "Reacher Environment Components"
        RC["Reacher Class<br/>__init__, reset, step"]
        
        subgraph "Core Methods"
            RESET["reset()<br/>Initialize joint angles"]
            STEP["step(action)<br/>Update joints, compute reward"]
            DRAW["draw_current_state()<br/>Render visualization"]
        end
        
        subgraph "Configuration"
            SPACES["Action/Observation Spaces<br/>Box(-100,100) actions<br/>Box(-1000,1000) observations"]
            PARAMS["Parameters<br/>num_joints, link_lengths<br/>target_pos, screen_size"]
        end
        
        subgraph "Reward System"
            DENSE["Dense Reward<br/>Inverse distance"]
            SPARSE["Sparse Reward<br/>Binary on proximity"]
        end
    end
    
    RC --> RESET
    RC --> STEP
    RC --> DRAW
    RC --> SPACES
    RC --> PARAMS
    
    STEP --> DENSE
    STEP --> SPARSE
    
    style RC fill:#e1f5fe
    style SPACES fill:#f3e5f5
```

Sources: [reacher.py:8-185]()

### Reacher Environment Interface

| Component | Type | Description |
|-----------|------|-------------|
| `action_space` | `Box(-100, 100, [num_actions])` | Joint angle increments in degrees |
| `observation_space` | `Box(-1000, 1000, [2*(num_actions+2)])` | Joint positions and target coordinates |
| `num_joints` | `int` | Number of arm joints (default: 2) |
| `link_lengths` | `list` | Length of each arm segment |
| `target_pos` | `list` | Target position coordinates |
| `max_episode_steps` | `int` | Episode termination limit (500) |

Sources: [reacher.py:9-36]()

The environment supports both dense and sparse reward modes:
- **Dense reward**: `reward_0 / (distance_to_target + 1)` where `reward_0 = 100.0`
- **Sparse reward**: `20` if within distance threshold `L = 8`, otherwise `-1`

Sources: [reacher.py:136-148]()

## Environment Wrappers

### Dict2TupleWrapper

The `Dict2TupleWrapper` converts PettingZoo environments from dictionary-based agent interfaces to tuple-based interfaces compatible with the training algorithms.

```mermaid
graph LR
    subgraph "PettingZoo Environment"
        PZOBS["Dictionary Observations<br/>{agent_0: obs_0, agent_1: obs_1}"]
        PZACTS["Dictionary Actions<br/>{agent_0: act_0, agent_1: act_1}"]
    end
    
    subgraph "Dict2TupleWrapper"
        D2T_CLASS["Dict2TupleWrapper<br/>__init__, reset, step"]
        
        subgraph "Conversion Logic"
            OBS_CONV["observation_swapaxis()<br/>Handle image observations"]
            STEP_CONV["step() conversion<br/>Dict to tuple format"]
        end
    end
    
    subgraph "Algorithm Interface"
        TUPLE_OBS["Tuple Observations<br/>(obs_0, obs_1)"]
        TUPLE_ACTS["Tuple Actions<br/>(act_0, act_1)"]
    end
    
    PZOBS --> D2T_CLASS
    PZACTS --> D2T_CLASS
    
    D2T_CLASS --> OBS_CONV
    D2T_CLASS --> STEP_CONV
    
    OBS_CONV --> TUPLE_OBS
    STEP_CONV --> TUPLE_ACTS
    
    style D2T_CLASS fill:#fff3e0
```

Sources: [common/wrappers.py:6-80]()

### Dict2TupleWrapper Key Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Observation Type Detection | `len(env.observation_space.shape) > 1` | Distinguish image vs RAM observations |
| Image Preprocessing | `np.swapaxes(observation, 2, 0)` | Convert HWC to CHW format |
| Action Conversion | `{agent_name: action for agent_name, action in zip(self.agents, actions)}` | Convert tuple to dictionary for PettingZoo |
| Observation Conversion | `tuple(obs.values())` | Convert dictionary to tuple for algorithms |

Sources: [common/wrappers.py:13-62]()

## Environment Preprocessing Pipeline

The `wrap_env` function in `qmix.py` demonstrates a comprehensive preprocessing pipeline using SuperSuit wrappers for multi-agent environments.

### Preprocessing Pipeline Architecture

```mermaid
graph TD
    subgraph "wrap_env Pipeline"
        ENV_IN["Raw PettingZoo Environment<br/>cooperative_pong_v3<br/>entombed_cooperative_v2"]
        
        subgraph "Image Processing Branch"
            MAX_OBS["supersuit.max_observation_v0<br/>Max over 2 frames"]
            STICKY["supersuit.sticky_actions_v0<br/>repeat_action_probability=0.25"]
            FRAME_SKIP_IMG["supersuit.frame_skip_v0<br/>skip=4"]
            RESIZE["supersuit.resize_v0<br/>84x84"]
            FRAME_STACK["supersuit.frame_stack_v1<br/>stack=4"]
        end
        
        subgraph "RAM Processing Branch"
            FRAME_SKIP_RAM["supersuit.frame_skip_v0<br/>skip=4"]
        end
        
        subgraph "Common Processing"
            DTYPE["supersuit.dtype_v0<br/>float32"]
            NORMALIZE["supersuit.normalize_obs_v0<br/>env_min=0, env_max=1"]
            SPACE_SETUP["Set observation_space<br/>action_space, agents"]
            D2T_WRAP["Dict2TupleWrapper<br/>Final conversion"]
        end
        
        ENV_OUT["Processed Environment<br/>Ready for training"]
    end
    
    ENV_IN --> |"obs_type=='rgb_image'"| MAX_OBS
    ENV_IN --> |"obs_type=='ram'"| FRAME_SKIP_RAM
    
    MAX_OBS --> STICKY
    STICKY --> FRAME_SKIP_IMG
    FRAME_SKIP_IMG --> RESIZE
    RESIZE --> FRAME_STACK
    
    FRAME_STACK --> DTYPE
    FRAME_SKIP_RAM --> DTYPE
    
    DTYPE --> NORMALIZE
    NORMALIZE --> SPACE_SETUP
    SPACE_SETUP --> D2T_WRAP
    D2T_WRAP --> ENV_OUT
    
    style ENV_IN fill:#f9f9f9
    style D2T_WRAP fill:#fff3e0
    style ENV_OUT fill:#e8f5e8
```

Sources: [qmix.py:36-57]()

### Preprocessing Configuration

| Wrapper | Parameters | Purpose |
|---------|------------|---------|
| `max_observation_v0` | `maxes=2` | Handle Atari frame flickering |
| `sticky_actions_v0` | `repeat_action_probability=0.25` | Add non-determinism |
| `frame_skip_v0` | `skip=4` | Reduce computational load |
| `resize_v0` | `84x84` | Standardize observation dimensions |
| `frame_stack_v1` | `stack=4` | Provide temporal context |
| `dtype_v0` | `'float32'` | Convert from uint8 |
| `normalize_obs_v0` | `env_min=0, env_max=1` | Normalize pixel values |

Sources: [qmix.py:40-50]()

## Integration with External Libraries

The environment system integrates with several external libraries to provide comprehensive environment support:

### External Library Integration

```mermaid
graph TB
    subgraph "External Dependencies"
        PETTING_ZOO["PettingZoo<br/>pettingzoo.butterfly<br/>pettingzoo.atari"]
        SUPERSUIT["SuperSuit<br/>Environment preprocessing"]
        PYGAME["PyGame<br/>Reacher visualization"]
        GYM["OpenAI Gym<br/>Space definitions"]
    end
    
    subgraph "Repository Components"
        QMIX_ENV["qmix.py<br/>Environment usage"]
        REACHER_ENV["reacher.py<br/>Custom environment"]
        WRAPPER_UTILS["common/wrappers.py<br/>Wrapper utilities"]
    end
    
    PETTING_ZOO --> QMIX_ENV
    SUPERSUIT --> QMIX_ENV
    PYGAME --> REACHER_ENV
    GYM --> REACHER_ENV
    GYM --> WRAPPER_UTILS
    
    QMIX_ENV --> WRAPPER_UTILS
    
    style PETTING_ZOO fill:#f9f9f9
    style SUPERSUIT fill:#f9f9f9
    style WRAPPER_UTILS fill:#fff3e0
```

Sources: [qmix.py:5-10](), [reacher.py:1-6](), [common/wrappers.py:2-3]()

### Environment Usage in Algorithms

The QMIX algorithm demonstrates typical environment integration patterns:

1. **Environment Selection**: Choice between different PettingZoo environments
2. **Preprocessing Application**: `wrap_env(env, obs_type='ram')`  
3. **Space Configuration**: Extract `observation_space`, `action_space`, and `agents`
4. **Training Loop Integration**: Standard `reset()` and `step()` interface

Sources: [qmix.py:412-419]()

The environment system provides a flexible foundation for both single-agent custom environments like Reacher and multi-agent environments from PettingZoo, with comprehensive preprocessing capabilities to ensure compatibility across different algorithm implementations.

---

# Page: Advanced Features and Extensions

# Advanced Features and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SDT/SDT.py](SDT/SDT.py)
- [SDT/__pycache__/SDT.cpython-36.pyc](SDT/__pycache__/SDT.cpython-36.pyc)
- [SDT/__pycache__/sdt_train.cpython-36.pyc](SDT/__pycache__/sdt_train.cpython-36.pyc)
- [SDT/sdt_train.py](SDT/sdt_train.py)
- [img/mp.png](img/mp.png)
- [pmoe_ppo.py](pmoe_ppo.py)
- [pmoe_sac.py](pmoe_sac.py)
- [ppo_continuous_multiprocess2.py](ppo_continuous_multiprocess2.py)
- [ppo_multi.png](ppo_multi.png)
- [sac_v2_multiprocess.py](sac_v2_multiprocess.py)
- [sac_v2_multiprocess_multi_gpu.py](sac_v2_multiprocess_multi_gpu.py)
- [sac_v2_multithread.py](sac_v2_multithread.py)
- [sdt_ppo_gae_discrete.py](sdt_ppo_gae_discrete.py)
- [td3_multiprocess.py](td3_multiprocess.py)

</details>



This document covers the advanced features and experimental extensions implemented in the Popular RL Algorithms repository beyond the standard algorithm implementations. These features enhance the core algorithms with cutting-edge research capabilities, parallel training support, and specialized neural architectures.

For basic algorithm implementations, see [Algorithm Implementations](#2). For shared infrastructure components, see [Common Infrastructure](#3).

## Recurrent Neural Networks

The repository implements LSTM and GRU extensions for several core algorithms to handle sequential observations and partial observability scenarios. These recurrent variants maintain hidden states across timesteps, enabling the agents to remember past information.

### LSTM Policy Networks

The LSTM extensions modify policy networks to include memory cells that can retain information across multiple timesteps. The `sac_v2_lstm.py` implementation demonstrates this pattern:

```mermaid
graph TD
    subgraph "LSTM Policy Architecture"
        State["`State Input`"] --> LSTM_Layer["`LSTM Layer
        (hidden_size, num_layers)`"]
        Hidden_State["`Previous Hidden State`"] --> LSTM_Layer
        LSTM_Layer --> Hidden_Output["`Updated Hidden State`"]
        LSTM_Layer --> Policy_Head["`Policy Head
        (mean, log_std)`"]
        Policy_Head --> Actions["`Action Distribution`"]
    end
    
    subgraph "Memory Management"
        Buffer["`LSTM Buffer`"] --> Store_Hidden["`store_hidden_states()`"]
        Store_Hidden --> Retrieve_Hidden["`get_hidden_states()`"]
        Retrieve_Hidden --> LSTM_Layer
    end
```

**LSTM Integration Pattern**

Sources: [sac_v2_lstm.py:1-400](), [sac_v2_gru.py:1-400](), [rdpg.py:1-300]()

### GRU Policy Networks  

GRU (Gated Recurrent Unit) variants provide a lighter alternative to LSTM with fewer parameters while maintaining memory capabilities. The GRU implementation follows similar patterns but with simplified gating mechanisms.

**Key Implementation Classes:**
- `PolicyNetworkLSTM` - LSTM-based policy network
- `PolicyNetworkGRU` - GRU-based policy network  
- `RecurrentBuffer` - Specialized replay buffer for sequential data

Sources: [sac_v2_gru.py:125-200](), [rdpg.py:150-250]()

### Recurrent DDPG (RDPG)

RDPG extends the DDPG algorithm with recurrent policy and Q-networks, designed for environments with partial observability:

```mermaid
graph LR
    subgraph "RDPG Architecture"
        Obs["`Observation Sequence`"] --> Actor_LSTM["`Actor LSTM`"]
        Actor_LSTM --> Action["`Action`"]
        
        State_Action["`State-Action Pair`"] --> Critic_LSTM["`Critic LSTM`"] 
        Critic_LSTM --> Q_Value["`Q-Value`"]
        
        Actor_LSTM --> Target_Actor["`Target Actor LSTM`"]
        Critic_LSTM --> Target_Critic["`Target Critic LSTM`"]
    end
```

**RDPG Components:**
- `Actor_LSTM` class for recurrent policy networks
- `Critic_LSTM` class for recurrent value networks
- Specialized training loops handling sequence batches

Sources: [rdpg.py:100-150](), [rdpg.py:200-300]()

## Multiprocessing and Parallelization

The repository provides extensive multiprocessing support to accelerate training through parallel environment interaction and distributed computation.

### PPO Multiprocessing Architecture

PPO multiprocessing implements parallel environment rollouts with shared parameter updates:

```mermaid
graph TB
    subgraph "PPO Multiprocessing System"
        Main_Process["`Main Process
        ppo_continuous_multiprocess2.py`"] --> Worker_1["`Worker Process 1
        worker() function`"]
        Main_Process --> Worker_2["`Worker Process 2
        worker() function`"]
        Main_Process --> Worker_N["`Worker Process N
        worker() function`"]
        
        Worker_1 --> Env_1["`Environment 1`"]
        Worker_2 --> Env_2["`Environment 2`"] 
        Worker_N --> Env_N["`Environment N`"]
        
        Worker_1 --> Shared_PPO["`Shared PPO Model
        .share_memory()`"]
        Worker_2 --> Shared_PPO
        Worker_N --> Shared_PPO
        
        Shared_PPO --> Shared_Optimizers["`Shared Adam Optimizers
        ShareParameters()`"]
    end
    
    subgraph "Synchronization"
        Rewards_Queue["`mp.Queue()
        rewards_queue`"] --> Plot_Results["`plot() function`"]
        Worker_1 --> Rewards_Queue
        Worker_2 --> Rewards_Queue
        Worker_N --> Rewards_Queue
    end
```

**Key Multiprocessing Functions:**
- `ShareParameters()` - Shares Adam optimizer states across processes
- `worker()` - Individual worker process function
- `mp.Queue()` - Inter-process communication for rewards

Sources: [ppo_continuous_multiprocess2.py:324-460](), [ppo_continuous_multiprocess2.py:347-400]()

### SAC Multiprocessing Variants

SAC supports multiple parallelization strategies including multiprocessing and multi-GPU training:

**Multiprocessing Implementation:**
- Shared replay buffer via `BaseManager`
- Shared network parameters via `.share_memory()`
- Process-based parallel environment interaction

**Multi-GPU Implementation:**  
- `SharedAdam` optimizer for cross-GPU parameter sharing
- Device-aware tensor operations
- Gradient synchronization across GPUs

```mermaid
graph LR
    subgraph "SAC Multi-GPU Architecture"
        GPU_0["`GPU 0
        device='cuda:0'`"] --> SAC_Trainer_0["`SAC_Trainer
        Worker 0`"]
        GPU_1["`GPU 1  
        device='cuda:1'`"] --> SAC_Trainer_1["`SAC_Trainer
        Worker 1`"]
        
        SAC_Trainer_0 --> Shared_Buffer["`Shared ReplayBuffer
        BaseManager`"]
        SAC_Trainer_1 --> Shared_Buffer
        
        SAC_Trainer_0 --> SharedAdam_Opt["`SharedAdam
        Optimizers`"]
        SAC_Trainer_1 --> SharedAdam_Opt
    end
```

Sources: [sac_v2_multiprocess.py:434-544](), [sac_v2_multiprocess_multi_gpu.py:40-150](), [sac_v2_multithread.py:393-475]()

### Critical Multiprocessing Patterns

**Buffer Isolation for On-Policy Algorithms:**
PPO requires careful buffer management since experience must maintain sequential order per process.

**Parameter Sharing:**
The `ShareParameters()` function ensures Adam optimizer states are synchronized across processes.

**Process Synchronization:**
`mp.Queue()` objects coordinate reward reporting and model saving across workers.

Sources: [ppo_continuous_multiprocess2.py:1-25](), [td3_multiprocess.py:13-50]()

## Research Extensions

The repository implements cutting-edge research extensions that enhance the expressiveness and capabilities of standard RL algorithms.

### Probabilistic Mixture of Experts (PMOE)

PMOE replaces standard Gaussian policies with differentiable Gaussian mixture models, providing more expressive action distributions:

```mermaid
graph TD
    subgraph "PMOE Architecture"
        State_Input["`State Input`"] --> Feature_Network["`Feature Networks
        (linear1, linear2, linear3)`"]
        
        Feature_Network --> Mean_Head["`Mean Linear
        (num_actions * mix_num)`"]
        Feature_Network --> LogStd_Head["`LogStd Parameter
        (num_actions * mix_num)`"] 
        State_Input --> Mixing_Coef["`Mixing Coefficient
        nn.Softmax(-1)`"]
        
        Mean_Head --> GMM_Components["`GMM Components
        Normal(mean, std)`"]
        LogStd_Head --> GMM_Components
        Mixing_Coef --> GMM_Components
        
        GMM_Components --> Action_Sampling["`Action Sampling
        Categorical(mix_coef).sample()`"]
        GMM_Components --> Log_Prob["`Log Probability
        mix_coef @ normal.log_prob()`"]
    end
    
    subgraph "Q-Network Training"
        GMM_Components --> Q_Network["`QNetwork
        match_shape=True`"]
        Q_Network --> Best_Expert["`Best Expert Selection
        max(-1)`"]
        Best_Expert --> Coef_Loss["`Coefficient Loss
        F.mse_loss()`"]
    end
```

**PMOE Core Classes:**
- `Actor` class with `mix_num` experts
- `QNetwork` with `match_shape` parameter for expert evaluation
- Mixing coefficient network with softmax output

**PMOE Training Process:**
1. Sample actions from all mixture components
2. Evaluate Q-values for each expert's actions  
3. Train mixing coefficients toward best-performing expert
4. Update policy and Q-networks jointly

Sources: [pmoe_ppo.py:55-130](), [pmoe_ppo.py:175-240](), [pmoe_sac.py:117-200]()

### Soft Decision Trees (SDT)

SDT implements differentiable decision trees that can be integrated into policy networks, providing interpretable decision-making:

```mermaid
graph TD
    subgraph "SDT Structure"
        Input["`Input + Bias
        _data_augment_()`"] --> Inner_Nodes["`Inner Nodes
        Linear + Sigmoid`"]
        
        Inner_Nodes --> Path_Probabilities["`Path Probabilities
        torch.cat((p, 1-p))`"]
        
        Path_Probabilities --> Tree_Traversal["`Tree Traversal
        _forward() loop`"]
        Tree_Traversal --> Leaf_Probabilities["`Leaf Path Probabilities
        mu tensor`"]
        
        Leaf_Probabilities --> Leaf_Distributions["`Leaf Distributions
        softmax(param)`"]
        Leaf_Distributions --> Output["`Final Output
        leaf_nodes()`"]
        
        Path_Probabilities --> Penalty_Calculation["`Penalty Calculation
        _cal_penalty()`"]
        Penalty_Calculation --> Regularization["`Regularization Loss
        penalty_list coefficients`"]
    end
    
    subgraph "PPO-SDT Integration"
        State["`State Input`"] --> Value_Network["`Value Network
        fc1, fc_v`"]
        State --> SDT_Policy["`SDT Policy
        sdt.forward(LogProb=False)`"]
        SDT_Policy --> Action_Dist["`Action Distribution`"]
    end
```

**SDT Implementation Details:**
- `SDT` class with configurable depth and penalty coefficients
- `_forward()` method implementing differentiable tree traversal
- `_cal_penalty()` computing regularization terms for balanced trees
- Integration with PPO via `sdt_ppo_gae_discrete.py`

**SDT Configuration Parameters:**
- `depth`: Tree depth determining number of leaves (2^depth)
- `lamda`: Penalty coefficient for tree regularization
- `beta`: Temperature parameter for soft decisions
- `greatest_path_probability`: Whether to use max probability path or average

Sources: [SDT/SDT.py:8-140](), [sdt_ppo_gae_discrete.py:10-35](), [SDT/sdt_train.py:14-32]()

### Research Extension Integration Patterns

Both PMOE and SDT follow consistent integration patterns:

1. **Modular Design**: Extensions are implemented as separate classes that can be plugged into existing algorithms
2. **Backward Compatibility**: Standard algorithm interfaces are preserved
3. **Additional Loss Terms**: Extensions introduce auxiliary loss functions (coefficient loss for PMOE, penalty loss for SDT)
4. **Hyperparameter Sensitivity**: Both extensions require careful tuning of additional hyperparameters

**Integration Example - PMOE with PPO:**
The `PMOE_PPO` class demonstrates how research extensions integrate with core algorithms while maintaining the standard PPO training loop.

Sources: [pmoe_ppo.py:118-165](), [pmoe_sac.py:40-120](), [sdt_ppo_gae_discrete.py:22-34]()

---

# Page: Recurrent Neural Networks

# Recurrent Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/policy_networks.cpython-36.pyc](common/__pycache__/policy_networks.cpython-36.pyc)
- [common/__pycache__/value_networks.cpython-36.pyc](common/__pycache__/value_networks.cpython-36.pyc)
- [common/policy_networks.py](common/policy_networks.py)
- [common/value_networks.py](common/value_networks.py)
- [rdpg.py](rdpg.py)
- [sac_v2_multiprocess.py](sac_v2_multiprocess.py)
- [sac_v2_multiprocess_multi_gpu.py](sac_v2_multiprocess_multi_gpu.py)
- [sac_v2_multithread.py](sac_v2_multithread.py)
- [td3_multiprocess.py](td3_multiprocess.py)

</details>



## Purpose and Scope

This page documents the recurrent neural network (RNN) extensions implemented in the repository for handling sequential observations and partial observability in reinforcement learning algorithms. The RNN implementations use LSTM and GRU architectures to enable policies and value functions to maintain memory of past states and actions.

For general neural network components, see [Neural Network Components](#3.1). For specific algorithm implementations using these RNN components, see [SAC](#2.1), [DDPG and Recurrent Variants](#2.4), and [Research Extensions](#4.3).

## Architecture Overview

The repository implements recurrent neural networks through specialized policy and value network classes that extend the base network architectures with LSTM and GRU layers. These networks are designed to handle sequential data by maintaining hidden states across time steps.

```mermaid
graph TB
    subgraph "RNN Network Hierarchy"
        PolicyBase["PolicyNetworkBase"]
        ValueBase["ValueNetworkBase"]
        QBase["QNetworkBase"]
        
        subgraph "Policy Networks"
            DPG_LSTM["DPG_PolicyNetworkLSTM"]
            DPG_LSTM2["DPG_PolicyNetworkLSTM2"]
            SAC_LSTM["SAC_PolicyNetworkLSTM"]
            SAC_GRU["SAC_PolicyNetworkGRU"]
        end
        
        subgraph "Value Networks"
            Q_LSTM["QNetworkLSTM"]
            Q_LSTM2["QNetworkLSTM2"]
            Q_GRU["QNetworkGRU"]
        end
        
        PolicyBase --> DPG_LSTM
        PolicyBase --> DPG_LSTM2
        PolicyBase --> SAC_LSTM
        PolicyBase --> SAC_GRU
        
        QBase --> Q_LSTM
        QBase --> Q_LSTM2
        QBase --> Q_GRU
        ValueBase --> QBase
    end
```

Sources: [common/policy_networks.py:9-39](), [common/value_networks.py:10-32]()

## Policy Network Architectures

### LSTM Policy Networks

The repository implements two distinct LSTM architectures for policy networks, following different research papers and design philosophies.

#### Two-Branch LSTM Architecture

The `DPG_PolicyNetworkLSTM` and `SAC_PolicyNetworkLSTM` classes implement a two-branch structure inspired by the "Sim-to-Real Transfer of Robotic Control with Dynamics Randomization" paper.

```mermaid
graph LR
    subgraph "Two-Branch LSTM Policy"
        State["state"] --> FC_Branch["linear1: FC Branch"]
        State --> LSTM_Input["state + last_action"]
        LastAction["last_action"] --> LSTM_Input
        
        LSTM_Input --> Linear2["linear2"]
        Linear2 --> LSTM["LSTM Layer"]
        HiddenIn["hidden_in"] --> LSTM
        
        FC_Branch --> Merge["Concatenate Branches"]
        LSTM --> Merge
        Merge --> Linear3["linear3"]
        Linear3 --> Linear4["linear4"]
        Linear4 --> Output["mean + log_std"]
        
        LSTM --> HiddenOut["hidden_out"]
    end
```

Sources: [common/policy_networks.py:93-112](), [common/policy_networks.py:366-387]()

#### Single-Branch LSTM Architecture

The `DPG_PolicyNetworkLSTM2` implements a simpler single-branch structure based on "Memory-based control with recurrent neural networks".

```mermaid
graph LR
    subgraph "Single-Branch LSTM Policy"
        State["state"] --> Concat["Concatenate"]
        LastAction["last_action"] --> Concat
        
        Concat --> Linear1["linear1"]
        Linear1 --> LSTM["LSTM Layer"]
        HiddenIn["hidden_in"] --> LSTM
        
        LSTM --> Linear2["linear2"]
        Linear2 --> Linear3["linear3 (output)"]
        Linear3 --> Action["action"]
        
        LSTM --> HiddenOut["hidden_out"]
    end
```

Sources: [common/policy_networks.py:167-185]()

### GRU Policy Networks

The `SAC_PolicyNetworkGRU` class provides a GRU-based alternative to LSTM networks, using the same two-branch architecture but with GRU cells instead of LSTM cells.

**Key Implementation Details:**

| Component | LSTM | GRU |
|-----------|------|-----|
| Hidden State | Tuple (hidden, cell) | Single tensor |
| Gate Structure | Input, Forget, Output gates | Update, Reset gates |
| Memory Mechanism | Separate cell state | Integrated in hidden state |
| Implementation | `nn.LSTM` | `nn.GRU` |

Sources: [common/policy_networks.py:451-472]()

## Value Network Architectures

### Q-Network LSTM Variants

The repository includes multiple LSTM-based Q-network implementations for learning state-action value functions with memory.

#### Two-Branch Q-Network (QNetworkLSTM)

```mermaid
graph LR
    subgraph "Two-Branch LSTM Q-Network"
        State["state"] --> FC_Branch["FC Branch: state + action"]
        Action["action"] --> FC_Branch
        
        State --> LSTM_Branch["LSTM Branch: state + last_action"]
        LastAction["last_action"] --> LSTM_Branch
        
        FC_Branch --> Linear1["linear1"]
        LSTM_Branch --> Linear2["linear2"]
        Linear2 --> LSTM["LSTM"]
        HiddenIn["hidden_in"] --> LSTM
        
        Linear1 --> Merge["Concatenate"]
        LSTM --> Merge
        
        Merge --> Linear3["linear3"]
        Linear3 --> Linear4["linear4"]
        Linear4 --> QValue["Q-Value"]
        
        LSTM --> HiddenOut["hidden_out"]
    end
```

Sources: [common/value_networks.py:72-112]()

#### Single-Branch Q-Network (QNetworkLSTM2)

```mermaid
graph LR
    subgraph "Single-Branch LSTM Q-Network"
        State["state"] --> Concat["Concatenate All"]
        Action["action"] --> Concat
        LastAction["last_action"] --> Concat
        
        Concat --> Linear1["linear1"]
        Linear1 --> LSTM["LSTM"]
        HiddenIn["hidden_in"] --> LSTM
        
        LSTM --> Linear2["linear2"]
        Linear2 --> Linear3["linear3 (output)"]
        Linear3 --> QValue["Q-Value"]
        
        LSTM --> HiddenOut["hidden_out"]
    end
```

Sources: [common/value_networks.py:114-147]()

## Data Flow and Tensor Management

### Input Processing

RNN networks require careful tensor dimension management to handle sequential data:

```mermaid
graph TB
    subgraph "Tensor Shape Transformations"
        Input["Input Shape:<br/>(batch_size, sequence_length, feature_dim)"]
        Permute1["Permute to:<br/>(sequence_length, batch_size, feature_dim)"]
        LSTM_Process["LSTM Processing"]
        Permute2["Permute back to:<br/>(batch_size, sequence_length, feature_dim)"]
        Output["Output Shape:<br/>(batch_size, sequence_length, output_dim)"]
        
        Input --> Permute1
        Permute1 --> LSTM_Process
        LSTM_Process --> Permute2
        Permute2 --> Output
    end
```

**Key Tensor Operations:**
- Input permutation: `state.permute(1,0,2)` for LSTM compatibility
- Output permutation: `x.permute(1,0,2)` to restore original dimensions
- Hidden state management: Tuples for LSTM, tensors for GRU

Sources: [common/policy_networks.py:120-121](), [common/value_networks.py:96-98]()

## Algorithm Integration

### Recurrent Deterministic Policy Gradient (RDPG)

The `rdpg.py` file demonstrates complete integration of RNN networks with policy gradient algorithms:

```mermaid
graph TB
    subgraph "RDPG Algorithm Structure"
        ReplayBuffer["ReplayBufferLSTM2<br/>Stores sequential episodes"]
        PolicyNet["DPG_PolicyNetworkLSTM2<br/>Recurrent policy"]
        QNet["QNetworkLSTM2<br/>Recurrent Q-function"]
        TargetNets["Target Networks<br/>Delayed updates"]
        
        ReplayBuffer --> PolicyNet
        ReplayBuffer --> QNet
        PolicyNet --> TargetNets
        QNet --> TargetNets
        
        subgraph "Training Loop"
            HiddenState["Hidden State Management"]
            EpisodeData["Episode-based Sampling"]
            SeqUpdate["Sequential Updates"]
        end
        
        ReplayBuffer --> EpisodeData
        PolicyNet --> HiddenState
        QNet --> HiddenState
    end
```

**RDPG Implementation Features:**
- Episode-based replay buffer for maintaining sequence integrity
- Hidden state initialization and propagation
- Batch processing of complete episodes
- Target network soft updates with recurrent architectures

Sources: [rdpg.py:47-139]()

### SAC with RNN Support

SAC algorithms integrate LSTM and GRU networks through specialized trainer classes:

| Feature | Implementation | File Reference |
|---------|---------------|----------------|
| LSTM Policy | `SAC_PolicyNetworkLSTM` | [common/policy_networks.py:366-448]() |
| GRU Policy | `SAC_PolicyNetworkGRU` | [common/policy_networks.py:451-533]() |
| Hidden State Management | Tuple/Tensor propagation | [rdpg.py:218-219]() |
| Action Selection | Modified `get_action` method | [common/policy_networks.py:435-447]() |

## Network Initialization and Usage Patterns

### Hidden State Management

RNN networks require careful initialization and management of hidden states:

```python
# LSTM hidden state initialization (from rdpg.py)
hidden_out = (torch.zeros([1, 1, hidden_dim], dtype=torch.float).cuda(),
              torch.zeros([1, 1, hidden_dim], dtype=torch.float).cuda())
```

### Forward Pass Patterns

**Policy Network Forward Pass:**
```python
# Two-branch LSTM policy forward
action, hidden_out = policy_net.forward(state, last_action, hidden_in)

# Evaluation mode
action, hidden_out = policy_net.evaluate(state, last_action, hidden_in)

# Action selection
action, hidden_out = policy_net.get_action(state, last_action, hidden_in)
```

**Q-Network Forward Pass:**
```python
# Q-network with memory
q_value, hidden_out = q_net.forward(state, action, last_action, hidden_in)
```

Sources: [rdpg.py:218-219](), [common/policy_networks.py:114-136](), [common/value_networks.py:90-112]()

## Design Patterns and Best Practices

### Episode-Based Training

RNN implementations use episode-based training to maintain temporal consistency:

```mermaid
graph LR
    subgraph "Episode Collection"
        InitHidden["Initialize Hidden State"]
        StepAction["Take Action"]
        UpdateHidden["Update Hidden State"]
        StoreTransition["Store Transition"]
        
        InitHidden --> StepAction
        StepAction --> UpdateHidden
        UpdateHidden --> StoreTransition
        StoreTransition --> StepAction
    end
    
    subgraph "Batch Training"
        SampleEpisodes["Sample Complete Episodes"]
        BatchProcess["Batch Process Sequences"]
        UpdateNetworks["Update Networks"]
        
        StoreTransition --> SampleEpisodes
        SampleEpisodes --> BatchProcess
        BatchProcess --> UpdateNetworks
    end
```

### Memory Efficiency Considerations

**Sequence Length Management:**
- Fixed episode lengths for batch processing
- Memory-efficient replay buffers for sequential data
- Proper tensor dimension handling for LSTM/GRU compatibility

**Computational Optimizations:**
- Detached hidden states for memory efficiency
- Gradient flow management in recurrent computations
- Appropriate use of `retain_graph=True` for multi-loss training

Sources: [rdpg.py:185-257](), [common/policy_networks.py:93-165]()

---

# Page: Multiprocessing and Parallelization

# Multiprocessing and Parallelization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/mp.png](img/mp.png)
- [pmoe_ppo.py](pmoe_ppo.py)
- [pmoe_sac.py](pmoe_sac.py)
- [ppo_continuous_multiprocess2.py](ppo_continuous_multiprocess2.py)
- [ppo_multi.png](ppo_multi.png)
- [sac_v2_multiprocess.py](sac_v2_multiprocess.py)
- [sac_v2_multiprocess_multi_gpu.py](sac_v2_multiprocess_multi_gpu.py)
- [sac_v2_multithread.py](sac_v2_multithread.py)
- [td3_multiprocess.py](td3_multiprocess.py)

</details>



This page covers the multiprocessing and parallelization implementations used to accelerate reinforcement learning training in the repository. The implementations include parallel environment interaction, shared memory neural networks, distributed replay buffers, and multi-GPU training support.

For information about the core algorithm implementations that use these parallelization techniques, see [SAC (Soft Actor-Critic)](#2.1) and [PPO (Proximal Policy Optimization)](#2.2).

## Overview of Parallelization Approaches

The repository implements several parallelization strategies to improve training throughput and sample efficiency:

- **Multiprocessing for Data Collection**: Multiple worker processes collect environment interactions in parallel
- **Shared Memory Neural Networks**: Model parameters are shared across processes to enable synchronized learning
- **Distributed Replay Buffers**: Experience replay buffers are shared using process managers
- **Multi-GPU Training**: Custom optimizers and model distribution for GPU parallelization
- **Multithreading Alternatives**: Thread-based parallelization for simpler memory sharing

```mermaid
graph TB
    subgraph "Parallelization Strategies"
        MP["Multiprocessing"]
        MT["Multithreading"] 
        MGP["Multi-GPU"]
        SM["Shared Memory"]
    end
    
    subgraph "Core Components"
        WF["Worker Functions"]
        RB["Replay Buffer Sharing"]
        PS["Parameter Sharing"]
        QC["Queue Communication"]
    end
    
    subgraph "Algorithm Implementations"
        SAC_MP["sac_v2_multiprocess.py"]
        SAC_MT["sac_v2_multithread.py"]
        SAC_GPU["sac_v2_multiprocess_multi_gpu.py"]
        PPO_MP["ppo_continuous_multiprocess2.py"]
        TD3_MP["td3_multiprocess.py"]
    end
    
    MP --> WF
    MP --> RB
    MP --> PS
    MP --> QC
    
    WF --> SAC_MP
    WF --> PPO_MP
    WF --> TD3_MP
    
    MT --> SAC_MT
    MGP --> SAC_GPU
    
    SM --> PS
    SM --> RB
```

Sources: [ppo_continuous_multiprocess2.py:1-460](), [sac_v2_multiprocess.py:1-544](), [sac_v2_multithread.py:1-475](), [sac_v2_multiprocess_multi_gpu.py:1-397](), [td3_multiprocess.py:1-360]()

## Multiprocessing Architecture

### Process Communication System

The multiprocessing implementations use a hierarchical architecture where a main process coordinates multiple worker processes for parallel environment interaction.

```mermaid
graph TB
    subgraph "Main Process"
        MAIN["main()"]
        SM["Shared Models"]
        RQ["rewards_queue"]
        PLOT["plot()"]
    end
    
    subgraph "Worker Process 1"
        W1["worker(id=0)"]
        ENV1["gym.make(ENV_NAME)"]
        BUF1["buffer_s, buffer_a, buffer_r"]
    end
    
    subgraph "Worker Process 2"
        W2["worker(id=1)"]
        ENV2["gym.make(ENV_NAME)"]
        BUF2["buffer_s, buffer_a, buffer_r"]
    end
    
    subgraph "Shared Components"
        MODELS["PolicyNetwork, ValueNetwork"]
        OPTS["SharedAdam Optimizers"]
        REPLAY["BaseManager.ReplayBuffer"]
    end
    
    MAIN --> W1
    MAIN --> W2
    
    W1 --> RQ
    W2 --> RQ
    RQ --> PLOT
    
    W1 --> MODELS
    W2 --> MODELS
    W1 --> OPTS
    W2 --> OPTS
    
    W1 --> REPLAY
    W2 --> REPLAY
    
    ENV1 --> W1
    ENV2 --> W2
```

Sources: [ppo_continuous_multiprocess2.py:402-461](), [sac_v2_multiprocess.py:434-544]()

### Worker Function Implementation

Worker functions handle parallel environment interaction and local training updates. Each worker maintains its own environment instance but shares model parameters and replay buffers.

| Component | PPO Implementation | SAC Implementation |
|-----------|-------------------|-------------------|
| Environment Setup | `env = gym.make(ENV_NAME)` | `env = NormalizedActions(gym.make("Pendulum-v0"))` |
| Local Buffer | `buffer_s, buffer_a, buffer_r, buffer_d = [], [], [], []` | Uses shared `replay_buffer.push()` |
| Training Trigger | `if (total_t+1) % BATCH == 0:` | `if replay_buffer.get_length() > batch_size:` |
| Update Method | `ppo.update(bs, ba, br)` | `sac_trainer.update(batch_size, ...)` |
| Communication | `rewards_queue.put(ep_r)` | `rewards_queue.put(episode_reward)` |

Sources: [ppo_continuous_multiprocess2.py:347-400](), [sac_v2_multiprocess.py:330-409]()

## Shared Memory Implementation

### Parameter Sharing for Optimizers

The `ShareParameters` function enables sharing of Adam optimizer states across processes, which is critical for synchronized learning.

```mermaid
graph LR
    subgraph "ShareParameters Function"
        SP["ShareParameters(adamoptim)"]
        INIT["Initialize optimizer state"]
        SHARE["share_memory_() calls"]
    end
    
    subgraph "Optimizer State"
        STEP["state['step'] = 0"]
        AVG["state['exp_avg']"]
        AVGSQ["state['exp_avg_sq']"]
    end
    
    subgraph "Shared Tensors"
        SHARED_AVG["exp_avg.share_memory_()"]
        SHARED_AVGSQ["exp_avg_sq.share_memory_()"]
    end
    
    SP --> INIT
    INIT --> STEP
    INIT --> AVG
    INIT --> AVGSQ
    
    AVG --> SHARED_AVG
    AVGSQ --> SHARED_AVGSQ
```

Sources: [ppo_continuous_multiprocess2.py:324-336](), [sac_v2_multiprocess.py:411-423]()

### Model Memory Sharing

Neural network models are shared across processes using PyTorch's `share_memory()` method:

```python
# PPO Example
ppo.actor.share_memory()
ppo.critic.share_memory()
ShareParameters(ppo.actor_optimizer)
ShareParameters(ppo.critic_optimizer)

# SAC Example  
sac_trainer.soft_q_net1.share_memory()
sac_trainer.soft_q_net2.share_memory()
sac_trainer.target_soft_q_net1.share_memory()
sac_trainer.target_soft_q_net2.share_memory()
sac_trainer.policy_net.share_memory()
sac_trainer.log_alpha.share_memory_()
```

Sources: [ppo_continuous_multiprocess2.py:415-418](), [sac_v2_multiprocess.py:482-492]()

## Replay Buffer Sharing

### BaseManager Implementation

SAC implementations use `multiprocessing.BaseManager` to share replay buffers across processes, since off-policy algorithms require centralized experience storage.

```mermaid
graph TB
    subgraph "Replay Buffer Sharing"
        BM["BaseManager.register('ReplayBuffer', ReplayBuffer)"]
        MGR["manager = BaseManager()"]
        START["manager.start()"]
        SHARED["replay_buffer = manager.ReplayBuffer(capacity)"]
    end
    
    subgraph "Worker Access"
        W1_PUSH["worker1: replay_buffer.push(s,a,r,s',done)"]
        W2_PUSH["worker2: replay_buffer.push(s,a,r,s',done)"]
        SAMPLE["sac_trainer.update() samples from shared buffer"]
    end
    
    BM --> MGR
    MGR --> START
    START --> SHARED
    
    SHARED --> W1_PUSH
    SHARED --> W2_PUSH
    SHARED --> SAMPLE
```

**Note**: PPO uses separate local buffers per worker since it's an on-policy algorithm where sequential sample order matters within each worker's trajectory.

Sources: [sac_v2_multiprocess.py:440-443](), [td3_multiprocess.py:51-79]()

## Multi-GPU Implementation

### Custom SharedAdam Optimizer

The multi-GPU implementation includes a custom `SharedAdam` optimizer that handles device placement for distributed training.

```mermaid
graph TB
    subgraph "SharedAdam Optimizer"
        SA["SharedAdam.__init__()"]
        STEP_FN["step() method"]
        DEVICE_CHECK["device = p.device"]
        STATE_MOVE["state[k] = v.to(device)"]
    end
    
    subgraph "Model Distribution"
        CUDA_MODELS["sac_trainer.to_cuda()"]
        Q1["soft_q_net1.cuda()"]
        Q2["soft_q_net2.cuda()"]
        POLICY["policy_net.cuda()"]
        ALPHA["log_alpha.cuda()"]
    end
    
    SA --> STEP_FN
    STEP_FN --> DEVICE_CHECK
    DEVICE_CHECK --> STATE_MOVE
    
    CUDA_MODELS --> Q1
    CUDA_MODELS --> Q2
    CUDA_MODELS --> POLICY
    CUDA_MODELS --> ALPHA
```

The key modification in `SharedAdam` ensures optimizer state tensors are moved to the correct GPU device:

```python
# Critical GPU handling code
device = p.device
for k, v in state.items():
    if isinstance(v, torch.Tensor):
        state[k] = v.to(device)
```

Sources: [sac_v2_multiprocess_multi_gpu.py:40-149](), [sac_v2_multiprocess_multi_gpu.py:360-366]()

## Multithreading Alternative

### Thread-Based Implementation

The threading implementation provides a simpler alternative to multiprocessing by leveraging Python's GIL characteristics for I/O-bound operations like environment interaction.

| Aspect | Multiprocessing | Multithreading |
|--------|----------------|----------------|
| Memory Sharing | Explicit `share_memory()` calls | Automatic via global variables |
| Communication | Queues and managers | Direct global access |
| Setup Complexity | High (BaseManager, parameter sharing) | Low (simple thread creation) |
| Isolation | Full process isolation | Shared memory space |
| Debugging | More difficult | Easier |

```mermaid
graph LR
    subgraph "Thread Implementation"
        MAIN_T["main thread"]
        WORKER_T["worker threads"]
        GLOBAL["global sac_trainer, replay_buffer"]
    end
    
    subgraph "Process Implementation" 
        MAIN_P["main process"]
        WORKER_P["worker processes"]
        SHARED["shared memory objects"]
        QUEUES["mp.Queue()"]
    end
    
    MAIN_T --> WORKER_T
    WORKER_T --> GLOBAL
    
    MAIN_P --> WORKER_P
    WORKER_P --> SHARED
    WORKER_P --> QUEUES
```

Sources: [sac_v2_multithread.py:329-452]()

## Performance Considerations

### Critical Setup Requirements

All multiprocessing implementations require specific PyTorch multiprocessing configuration:

```python
torch.multiprocessing.set_start_method('forkserver', force=True)
```

This setting is critical for proper CUDA context handling and avoiding deadlocks in multiprocessing scenarios.

### Buffer Management Strategies

| Algorithm | Buffer Strategy | Reason |
|-----------|----------------|---------|
| PPO | Local buffers per worker | On-policy: sequence order matters |
| SAC | Shared global buffer | Off-policy: can sample any transitions |
| TD3 | Shared global buffer | Off-policy: benefits from diverse experiences |

### Communication Overhead

The implementations minimize inter-process communication by:
- Using shared memory for model parameters
- Batching reward collection through queues
- Avoiding frequent parameter synchronization

Sources: [ppo_continuous_multiprocess2.py:1-23](), [sac_v2_multiprocess.py:1-37](), [td3_multiprocess.py:1-48]()

---

# Page: Research Extensions

# Research Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SDT/SDT.py](SDT/SDT.py)
- [SDT/__pycache__/SDT.cpython-36.pyc](SDT/__pycache__/SDT.cpython-36.pyc)
- [SDT/__pycache__/sdt_train.cpython-36.pyc](SDT/__pycache__/sdt_train.cpython-36.pyc)
- [SDT/sdt_train.py](SDT/sdt_train.py)
- [img/mp.png](img/mp.png)
- [pmoe_ppo.py](pmoe_ppo.py)
- [pmoe_sac.py](pmoe_sac.py)
- [ppo_continuous_multiprocess2.py](ppo_continuous_multiprocess2.py)
- [ppo_multi.png](ppo_multi.png)
- [sdt_ppo_gae_discrete.py](sdt_ppo_gae_discrete.py)

</details>



This document covers cutting-edge research features and experimental extensions implemented in the repository that go beyond standard reinforcement learning algorithms. These extensions focus on enhancing policy expressiveness, interpretability, and computational efficiency through advanced neural architectures and optimization techniques.

For information about standard algorithm implementations, see [Algorithm Implementations](#2). For basic multiprocessing support, see [Multiprocessing and Parallelization](#4.2). For recurrent network extensions, see [Recurrent Neural Networks](#4.1).

## Overview

The research extensions in this repository implement state-of-the-art techniques for improving reinforcement learning performance and interpretability. These extensions can be broadly categorized into:

- **Probabilistic Mixture of Experts (PMOE)**: Enhanced policy representations using Gaussian mixture models
- **Soft Decision Trees (SDT)**: Interpretable neural network architectures for policy learning
- **Advanced Integration Patterns**: Methods for incorporating research extensions into existing algorithms

## Probabilistic Mixture of Experts (PMOE)

PMOE replaces the standard diagonal Gaussian policy distribution with a differentiable Gaussian mixture model, providing more expressive policy function approximation. This approach allows policies to represent multi-modal action distributions, which is particularly valuable in complex environments with multiple optimal strategies.

### PMOE Architecture

```mermaid
graph TB
    subgraph "PMOE Policy Network"
        Input["State Input"]
        
        subgraph "Shared Feature Extraction"
            FC1["Linear Layer 1"]
            FC2["Linear Layer 2"] 
            FC3["Linear Layer 3"]
        end
        
        subgraph "Expert Components"
            MeanLinear["mean_linear<br/>(num_actions * mix_num)"]
            LogStdLinear["log_std_linear<br/>(num_actions * mix_num)"] 
            MixCoefLinear["mix_coef_linear<br/>(mix_num → Softmax)"]
        end
        
        subgraph "Output Processing"
            MeanReshape["Reshape to<br/>(batch, mix_num, actions)"]
            StdReshape["Reshape to<br/>(batch, mix_num, actions)"]
            MixCoef["Mixing Coefficients<br/>(batch, mix_num)"]
        end
        
        subgraph "Action Sampling"
            GMM["Gaussian Mixture Model"]
            ActionSample["Sampled Action"]
        end
    end
    
    Input --> FC1
    FC1 --> FC2
    FC2 --> FC3
    
    FC3 --> MeanLinear
    FC3 --> LogStdLinear
    Input --> MixCoefLinear
    
    MeanLinear --> MeanReshape
    LogStdLinear --> StdReshape
    MixCoefLinear --> MixCoef
    
    MeanReshape --> GMM
    StdReshape --> GMM
    MixCoef --> GMM
    
    GMM --> ActionSample
```

**Sources:** [pmoe_ppo.py:55-77](), [pmoe_sac.py:117-158]()

### PMOE Implementation Details

The `Actor` class in PMOE implementations contains several key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `mix_num` | Number of expert components | Hyperparameter (typically 5) |
| `mean` | Mean values for each expert | `nn.Linear(hidden_dim, num_actions * mix_num)` |
| `logstd` | Log standard deviations | `nn.Parameter(torch.zeros(1, num_actions * mix_num))` |
| `mix_coef_linear` | Mixing coefficients | `nn.Sequential(nn.Linear(num_inputs, mix_num), nn.Softmax(-1))` |

The forward pass computes actions using a Gaussian mixture model where the final action probability is:

```
log_prob = torch.einsum('ij,ij->i', mix_coef, normal.log_prob(action).sum(-1).exp()).log()
```

**Sources:** [pmoe_ppo.py:119-164](), [pmoe_sac.py:160-201]()

### PMOE Algorithm Variants

```mermaid
graph LR
    subgraph "PMOE Extensions"
        PMOE_Core["PMOE Core Concept<br/>Gaussian Mixture Models"]
        
        subgraph "Algorithm Implementations"
            PMOE_PPO["pmoe_ppo.py<br/>PPO + PMOE"]
            PMOE_SAC["pmoe_sac.py<br/>SAC + PMOE"]
        end
        
        subgraph "Training Components"
            CoefLoss["Coefficient Loss<br/>F.mse_loss(mix_coef, one_hot)"]
            QNet["Q-Network<br/>Expert Selection"]
            PolicyLoss["Policy Loss<br/>Standard PPO/SAC"]
        end
    end
    
    PMOE_Core --> PMOE_PPO
    PMOE_Core --> PMOE_SAC
    
    PMOE_PPO --> CoefLoss
    PMOE_PPO --> PolicyLoss
    PMOE_SAC --> QNet
    PMOE_SAC --> PolicyLoss
```

**Sources:** [pmoe_ppo.py:1-8](), [pmoe_sac.py:1-8]()

## Soft Decision Trees (SDT)

Soft Decision Trees provide an interpretable alternative to standard neural networks for policy representation. SDTs maintain the expressiveness of neural networks while offering decision path interpretability, making them valuable for understanding agent behavior.

### SDT Architecture

```mermaid
graph TB
    subgraph "SDT Structure"
        Input["Input State<br/>(augmented with bias)"]
        
        subgraph "Inner Nodes"
            Linear["linear<br/>nn.Linear(input_dim+1, inner_node_num)"]
            Beta["beta<br/>Temperature Parameter"]
            Sigmoid["sigmoid<br/>Decision Probabilities"]
        end
        
        subgraph "Tree Structure"
            InnerNodes["Inner Nodes<br/>(2^depth - 1)"]
            LeafNodes["Leaf Nodes<br/>(2^depth)"]
            PathProb["Path Probabilities<br/>μ(batch, leaf_num)"]
        end
        
        subgraph "Output Processing"
            Param["param<br/>nn.Parameter(leaf_num, output_dim)"]
            Softmax["softmax<br/>Distribution per Leaf"]
            AvgDist["Average Distribution<br/>torch.mm(μ, distributions)"]
        end
        
        subgraph "Decision Mode"
            MaxPath["Greatest Path Probability"]
            OneHot["One-hot Selection"]
            FinalOutput["Final Policy Output"]
        end
    end
    
    Input --> Linear
    Linear --> Beta
    Beta --> Sigmoid
    Sigmoid --> InnerNodes
    
    InnerNodes --> PathProb
    PathProb --> LeafNodes
    
    LeafNodes --> Param
    Param --> Softmax
    Softmax --> AvgDist
    
    AvgDist --> MaxPath
    MaxPath --> OneHot
    OneHot --> FinalOutput
```

**Sources:** [SDT/SDT.py:8-41](), [SDT/SDT.py:82-104]()

### SDT Core Implementation

The `SDT` class implements the soft decision tree as a PyTorch module:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `inner_node_num` | Number of decision nodes | `2 ** depth - 1` |
| `leaf_num` | Number of leaf nodes | `2 ** depth` |
| `linear` | Decision function | `nn.Linear(input_dim+1, inner_node_num)` |
| `beta` | Temperature parameter | `nn.Parameter` or fixed tensor |
| `param` | Leaf distributions | `nn.Parameter(leaf_num, output_dim)` |
| `penalty_list` | Regularization weights | Depth-dependent coefficients |

The forward pass computes path probabilities through the tree:

```python
path_prob = self.sigmoid(self.beta * self.linear(data))
# Process through layers to compute μ (path probabilities)
# Final output: average over leaf distributions weighted by path probabilities
```

**Sources:** [SDT/SDT.py:10-40](), [SDT/SDT.py:59-80]()

### SDT Training and Regularization

SDT training incorporates penalty terms to encourage balanced tree usage:

```mermaid
graph LR
    subgraph "SDT Training Process"
        Forward["Forward Pass<br/>_forward()"]
        Penalty["Penalty Calculation<br/>_cal_penalty()"]
        
        subgraph "Regularization"
            Alpha["Alpha Calculation<br/>Node Usage Statistics"]
            PenaltyTerm["Penalty Term<br/>-λ * 0.5 * (log(α) + log(1-α))"]
            LayerWeights["Layer-specific Weights<br/>λ * (2^(-depth))"]
        end
        
        Loss["Total Loss<br/>Task Loss + Penalty"]
    end
    
    Forward --> Penalty
    Penalty --> Alpha
    Alpha --> PenaltyTerm
    LayerWeights --> PenaltyTerm
    PenaltyTerm --> Loss
```

**Sources:** [SDT/SDT.py:106-123](), [SDT/SDT.py:19-20]()

## Integration with Base Algorithms

### PPO-SDT Integration

The integration of SDT with PPO demonstrates how research extensions can be incorporated into existing algorithms:

```mermaid
graph TB
    subgraph "PPO-SDT Architecture"
        StateInput["State Input"]
        
        subgraph "Value Function"
            ValueFC1["fc1<br/>nn.Linear(state_dim, hidden_dim)"]
            ValueFC2["fc_v<br/>nn.Linear(hidden_dim, 1)"]
        end
        
        subgraph "Policy Function"
            SDTModule["sdt<br/>SDT(learner_args)"]
            PolicyLambda["pi<br/>lambda x: sdt.forward(x, LogProb=False)[1]"]
        end
        
        subgraph "Training"
            Optimizer["optimizer<br/>Adam(PPO params + SDT params)"]
            PPOLoss["PPO Loss<br/>Policy + Value Loss"]
        end
    end
    
    StateInput --> ValueFC1
    ValueFC1 --> ValueFC2
    
    StateInput --> SDTModule
    SDTModule --> PolicyLambda
    
    PolicyLambda --> PPOLoss
    ValueFC2 --> PPOLoss
    PPOLoss --> Optimizer
```

**Sources:** [sdt_ppo_gae_discrete.py:22-33](), [sdt_ppo_gae_discrete.py:64-89]()

### PMOE Training Extensions

PMOE implementations extend base algorithm training with additional loss components:

| Loss Component | Purpose | Implementation |
|----------------|---------|----------------|
| `coef_loss` | Expert selection | `F.mse_loss(mix_coef, F.one_hot(best_index))` |
| `q_loss` | Q-value prediction | `F.mse_loss(pred_q, td_target)` |
| `policy_loss` | Standard policy loss | PPO clipped surrogate objective |
| `value_loss` | Value function loss | Clipped or smooth L1 loss |

The total loss combines all components:
```python
loss = coef_loss + policy_loss + vf_coef * value_loss + q_loss
```

**Sources:** [pmoe_ppo.py:205-237](), [pmoe_sac.py:300-350]()

## Configuration and Hyperparameters

### SDT Configuration

The SDT configuration is centralized in the `learner_args` dictionary:

```python
learner_args = {
    'input_dim': 8,
    'output_dim': 4, 
    'depth': 3,
    'lamda': 1e-3,
    'lr': 1e-3,
    'beta': True,
    'greatest_path_probability': True
}
```

**Sources:** [SDT/sdt_train.py:14-29]()

### PMOE Configuration

PMOE hyperparameters are typically embedded in the algorithm implementations:

| Parameter | PPO Default | SAC Default | Description |
|-----------|-------------|-------------|-------------|
| `mix_num` | 5 | 5 | Number of expert components |
| `hidden_dim` | 64 | Variable | Hidden layer dimensions |
| `vf_coef` | 0.5 | N/A | Value function loss coefficient |

**Sources:** [pmoe_ppo.py:263](), [pmoe_sac.py:119]()

## Advanced Multiprocessing Features

Advanced multiprocessing implementations provide enhanced parallel training capabilities with careful attention to buffer management and parameter sharing:

```mermaid
graph TB
    subgraph "Advanced Multiprocessing Architecture"
        MainProcess["Main Process<br/>ppo_continuous_multiprocess2.py"]
        
        subgraph "Shared Components"
            SharedActor["Shared Actor<br/>actor.share_memory()"]
            SharedCritic["Shared Critic<br/>critic.share_memory()"]
            SharedOptim["Shared Optimizers<br/>ShareParameters()"]
        end
        
        subgraph "Worker Processes"
            Worker1["Worker 1<br/>worker(id, ppo, rewards_queue)"]
            Worker2["Worker 2<br/>Independent Buffer"]
            WorkerN["Worker N<br/>Sequential Sampling"]
        end
        
        subgraph "Communication"
            RewardsQueue["rewards_queue<br/>mp.Queue()"]
            PlotProcess["Plotting Process<br/>plot(rewards)"]
        end
    end
    
    MainProcess --> SharedActor
    MainProcess --> SharedCritic
    MainProcess --> SharedOptim
    
    SharedActor --> Worker1
    SharedActor --> Worker2
    SharedActor --> WorkerN
    
    SharedCritic --> Worker1
    SharedCritic --> Worker2
    SharedCritic --> WorkerN
    
    Worker1 --> RewardsQueue
    Worker2 --> RewardsQueue
    WorkerN --> RewardsQueue
    
    RewardsQueue --> PlotProcess
```

**Sources:** [ppo_continuous_multiprocess2.py:414-444](), [ppo_continuous_multiprocess2.py:324-336](), [ppo_continuous_multiprocess2.py:347-400]()

---

# Page: Setup and Configuration

# Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [img/drl_book.png](img/drl_book.png)
- [img/pmoe.png](img/pmoe.png)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive guide for setting up the Popular RL Algorithms repository, managing dependencies, and understanding the project structure. It covers environment setup, dependency installation, and configuration management necessary to run the various reinforcement learning algorithms implemented in this codebase.

For detailed dependency information, see [Dependencies and Requirements](#5.1). For information about the codebase organization and model management, see [Project Structure and Model Persistence](#5.2).

## Quick Start Overview

The repository requires a Python environment with deep learning frameworks, reinforcement learning libraries, and scientific computing packages. The setup process involves installing dependencies, configuring environment variables, and understanding the directory structure for training outputs and model persistence.

```mermaid
graph TB
    subgraph "Setup Process"
        ENV["Python Environment<br/>Python 3.6+"]
        DEP["Install Dependencies<br/>requirements.txt"]
        CONFIG["Configure Paths<br/>Model/Log Directories"]
        VERIFY["Verify Installation<br/>Test Imports"]
    end
    
    ENV --> DEP
    DEP --> CONFIG
    CONFIG --> VERIFY
    
    subgraph "Key Components"
        TORCH["torch==1.1.0<br/>torchvision==0.3.0"]
        TF["tensorflow-gpu==2.4.0<br/>tensorboard==1.14.0"]
        GYM["gym==0.10.9<br/>mujoco-py==1.50.1.68"]
        MISC["numpy, scipy<br/>matplotlib"]
    end
    
    DEP --> TORCH
    DEP --> TF
    DEP --> GYM
    DEP --> MISC
```

Sources: [requirements.txt:1-146]()

## Development Environment Setup

### Core Dependencies

The repository requires several categories of dependencies managed through the main requirements file:

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| Deep Learning | `tensorflow-gpu==2.4.0`, `torch==1.1.0` | Neural network training |
| RL Environments | `gym==0.10.9`, `mujoco-py==1.50.1.68` | Environment simulation |
| Scientific Computing | `numpy==1.15.4`, `scipy==1.1.0` | Mathematical operations |
| Visualization | `matplotlib==3.0.2`, `tensorboard==1.14.0` | Training monitoring |
| Optimization | `bayesian-optimization==1.0.0` | Hyperparameter tuning |

### Git Configuration

The repository uses specific ignore patterns to exclude training artifacts and temporary files:

```mermaid
graph LR
    subgraph "Excluded Directories"
        RUNS["runs/<br/>Training logs"]
        MODEL["model/<br/>Saved models"]
        TEST["test/<br/>Test files"]
        CACHE["__pycache__/<br/>Python cache"]
    end
    
    subgraph "Excluded Files"
        NPY["*.npy<br/>NumPy arrays"]
        IPYNB[".ipynb_checkpoints<br/>Jupyter checkpoints"]
        TEMP["ramble_sac.md<br/>Temporary docs"]
    end
    
    GIT[".gitignore"] --> RUNS
    GIT --> MODEL
    GIT --> TEST
    GIT --> CACHE
    GIT --> NPY
    GIT --> IPYNB
    GIT --> TEMP
```

Sources: [.gitignore:1-14]()

## Repository Structure Overview

The codebase follows a modular architecture with algorithm implementations, shared infrastructure, and output directories:

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        SAC_FILES["sac.py, sac_v2.py<br/>sac_discrete.py"]
        PPO_FILES["ppo_continuous.py<br/>ppo_gae_continuous.py"]
        TD3_FILES["td3.py<br/>ddpg.py"]
        OTHER_ALGOS["ac.py, dqn.py<br/>qmix.py"]
    end
    
    subgraph "Shared Infrastructure"
        COMMON["common/<br/>Neural networks, buffers"]
        ENV_FILES["reacher.py<br/>Custom environments"]
        REQUIREMENTS["requirements.txt<br/>Dependencies"]
    end
    
    subgraph "Output Directories"
        RUNS_DIR["runs/<br/>TensorBoard logs"]
        MODEL_DIR["model/<br/>Saved checkpoints"]
        TEST_DIR["test/<br/>Experimental code"]
    end
    
    subgraph "Advanced Features"
        RECURRENT["*_lstm.py, *_gru.py<br/>Sequence models"]
        MULTIPROC["*_multiprocess.py<br/>Parallel training"]
        RESEARCH["pmoe_*.py, sdt_*.py<br/>Research extensions"]
    end
    
    SAC_FILES -.-> COMMON
    PPO_FILES -.-> COMMON
    TD3_FILES -.-> COMMON
    OTHER_ALGOS -.-> COMMON
    
    COMMON --> ENV_FILES
    REQUIREMENTS --> COMMON
    
    SAC_FILES --> RUNS_DIR
    PPO_FILES --> MODEL_DIR
    TD3_FILES --> TEST_DIR
```

Sources: [.gitignore:1-14](), [requirements.txt:1-146]()

## Configuration Management

### Environment Variables

The repository relies on standard paths for model persistence and logging outputs. Key directories are automatically created during training:

- `runs/` - TensorBoard logs and training metrics
- `model/` - Saved model checkpoints and parameters  
- `test/` - Experimental and development code

### Dependency Conflicts

Several packages in the requirements may have version conflicts in modern environments:

```mermaid
graph TB
    subgraph "Potential Conflicts"
        TF_OLD["tensorflow-gpu==2.4.0<br/>Older TF version"]
        TORCH_OLD["torch==1.1.0<br/>Older PyTorch"]
        NUMPY_OLD["numpy==1.15.4<br/>Version constraints"]
        PILLOW["Pillow==8.2.0<br/>Security updates needed"]
    end
    
    subgraph "Resolution Strategy"
        CONDA["Use conda environments<br/>for isolation"]
        DOCKER["Docker containers<br/>for reproducibility"]
        VIRTUAL["Virtual environments<br/>with pip"]
    end
    
    TF_OLD --> CONDA
    TORCH_OLD --> DOCKER
    NUMPY_OLD --> VIRTUAL
    PILLOW --> CONDA
```

### Hardware Requirements

The setup accommodates various hardware configurations through optional dependencies:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| GPU | NVIDIA with CUDA | `tensorflow-gpu`, `torch` acceleration |
| CPU | Multi-core recommended | `*_multiprocess.py` implementations |
| RAM | 8GB+ recommended | Large replay buffers, batch processing |
| Storage | 10GB+ free | Model checkpoints, training logs |

Sources: [requirements.txt:127](), [requirements.txt:134-135]()

## Installation Verification

After dependency installation, verify the setup by testing key imports:

```python
# Core RL frameworks
import torch
import tensorflow as tf
import gym

# Scientific computing
import numpy as np
import scipy

# Visualization
import matplotlib.pyplot as plt
import tensorboard

# Environment simulation  
import mujoco_py
import pybullet
```

Check for GPU availability:
- TensorFlow: `tf.config.list_physical_devices('GPU')`
- PyTorch: `torch.cuda.is_available()`

## Common Setup Issues

### MuJoCo Configuration
The `mujoco-py==1.50.1.68` dependency requires MuJoCo physics engine installation and license configuration. Environment variables must be set for the MuJoCo installation path.

### OpenAI Baselines Integration
The repository includes OpenAI Baselines as a Git dependency, which may require manual installation if the automated process fails.

### Multi-GPU Setup
For multi-GPU training using files like `sac_v2_multiprocess_multi_gpu.py`, ensure proper CUDA device configuration and memory allocation.

Sources: [requirements.txt:8](), [requirements.txt:70](), [.gitignore:4-6]()

---

For detailed dependency analysis and version compatibility, see [Dependencies and Requirements](#5.1).

For information about directory structure, model saving patterns, and development workflow, see [Project Structure and Model Persistence](#5.2).

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive breakdown of the Python packages and their specific versions required to run the reinforcement learning algorithms in this repository. The dependencies are organized by functional category to help understand their role in the overall system architecture.

For information about project structure and development workflow, see [Project Structure and Model Persistence](#5.2).

## Dependency Architecture

The repository's dependency structure is organized around several core functional areas that support the various RL algorithm implementations.

### Core Framework Dependencies

```mermaid
graph TB
    subgraph "Core ML Frameworks"
        TF["tensorflow-gpu==2.4.0"]
        TORCH["torch==1.1.0"]
        TORCHVISION["torchvision==0.3.0"]
    end
    
    subgraph "RL Environment Frameworks"
        GYM["gym==0.10.9"]
        BASELINES["baselines (OpenAI)"]
        MLAGENTS["mlagents==0.4.0"]
    end
    
    subgraph "Physics Simulation"
        MUJOCO["mujoco-py==1.50.1.68"]
        PYBULLET["pybullet==2.5.0"]
        BOX2D["Box2D==2.3.2"]
        ATARI["atari-py==0.2.6"]
    end
    
    subgraph "Scientific Computing"
        NUMPY["numpy==1.15.4"]
        SCIPY["scipy==1.1.0"]
        PANDAS["pandas==0.23.4"]
    end
    
    TF --> |"GPU Acceleration"| TORCH
    GYM --> |"Environment Interface"| MUJOCO
    GYM --> |"Environment Interface"| PYBULLET
    GYM --> |"Environment Interface"| BOX2D
    GYM --> |"Environment Interface"| ATARI
    NUMPY --> |"Foundation"| TF
    NUMPY --> |"Foundation"| TORCH
    SCIPY --> |"Advanced Math"| NUMPY
```

Sources: [requirements.txt:127](), [requirements.txt:134-135](), [requirements.txt:34](), [requirements.txt:8](), [requirements.txt:70](), [requirements.txt:97](), [requirements.txt:11](), [requirements.txt:4](), [requirements.txt:78](), [requirements.txt:119](), [requirements.txt:81]()

### Optimization and Learning Dependencies

```mermaid
graph LR
    subgraph "Optimization Libraries"
        BAYESOPT["bayesian-optimization==1.0.0"]
        GPY["GPy==1.9.6"]
        GPFLOW["gpflow==1.4.1"]
    end
    
    subgraph "Monitoring and Visualization"
        TB["tensorboard==1.14.0"]
        TBX["tensorboardX==1.6"]
        MPL["matplotlib==3.0.2"]
    end
    
    subgraph "Parallel Processing"
        MPI["mpi4py==3.0.0"]
        DASK["dask==1.1.5"]
    end
    
    subgraph "Algorithm Libraries"
        SKLEARN["scikit-learn==0.20.2"]
        SKIMAGE["scikit-image==0.14.2"]
        OPENCV["opencv-python==3.4.5.20"]
    end
    
    BAYESOPT --> |"Hyperparameter Tuning"| GPY
    GPY --> |"Gaussian Processes"| GPFLOW
    TB --> |"Experiment Tracking"| TBX
    MPI --> |"Distributed Training"| DASK
```

Sources: [requirements.txt:9](), [requirements.txt:31](), [requirements.txt:30](), [requirements.txt:125](), [requirements.txt:126](), [requirements.txt:64](), [requirements.txt:69](), [requirements.txt:22](), [requirements.txt:118](), [requirements.txt:117](), [requirements.txt:79]()

## Dependency Categories

### Core Machine Learning Frameworks

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorflow-gpu` | 2.4.0 | Primary deep learning framework with GPU acceleration |
| `torch` | 1.1.0 | PyTorch framework for neural network implementations |
| `torchvision` | 0.3.0 | Computer vision utilities for PyTorch |

These frameworks serve as the foundation for implementing the neural network components in SAC, PPO, TD3, and other algorithms. The GPU-enabled TensorFlow version is particularly important for the computationally intensive training processes.

Sources: [requirements.txt:127](), [requirements.txt:134-135]()

### Reinforcement Learning Environment Stack

| Package | Version | Purpose |
|---------|---------|---------|
| `gym` | 0.10.9 | OpenAI Gym environment interface standard |
| `baselines` | git+openai/baselines | Reference RL algorithm implementations |
| `mujoco-py` | 1.50.1.68 | MuJoCo physics simulation bindings |
| `pybullet` | 2.5.0 | Alternative physics simulation engine |
| `Box2D` | 2.3.2 | 2D physics simulation for continuous control |
| `atari-py` | 0.2.6 | Atari game environment support |

The environment stack provides the simulation backends where RL algorithms are trained and evaluated. MuJoCo is particularly important for continuous control tasks, while Atari environments are used for discrete action benchmarks.

Sources: [requirements.txt:34](), [requirements.txt:8](), [requirements.txt:70](), [requirements.txt:97](), [requirements.txt:11-12](), [requirements.txt:4]()

### Scientific Computing Foundation

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | 1.15.4 | Core numerical computing arrays and operations |
| `scipy` | 1.1.0 | Advanced scientific computing functions |
| `pandas` | 0.23.4 | Data manipulation and analysis |
| `matplotlib` | 3.0.2 | Plotting and visualization |

These packages form the mathematical foundation for all numerical operations in the RL algorithms, from basic array manipulations to statistical analyses and result visualization.

Sources: [requirements.txt:78](), [requirements.txt:119](), [requirements.txt:81](), [requirements.txt:64]()

### Advanced Optimization and Statistics

| Package | Version | Purpose |
|---------|---------|---------|
| `bayesian-optimization` | 1.0.0 | Hyperparameter optimization using Gaussian processes |
| `GPy` | 1.9.6 | Gaussian process modeling framework |
| `gpflow` | 1.4.1 | TensorFlow-based Gaussian process library |
| `scikit-learn` | 0.20.2 | Machine learning utilities and preprocessing |

These libraries support advanced optimization techniques and statistical modeling, particularly useful for hyperparameter tuning and implementing sophisticated RL algorithm variants.

Sources: [requirements.txt:9](), [requirements.txt:31](), [requirements.txt:30](), [requirements.txt:118]()

### Development and Experimentation Tools

| Package | Version | Purpose |
|---------|---------|---------|
| `jupyter` | 1.0.0 | Interactive notebook environment |
| `tensorboard` | 1.14.0 | TensorFlow experiment visualization |
| `tensorboardX` | 1.6 | PyTorch-compatible TensorBoard logging |
| `tqdm` | 4.28.1 | Progress bar utilities for training loops |

These tools facilitate algorithm development, experiment tracking, and result analysis during the research and development process.

Sources: [requirements.txt:51](), [requirements.txt:125](), [requirements.txt:126](), [requirements.txt:137]()

## Framework Integration Map

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        SAC_ALGOS["SAC Family Algorithms"]
        PPO_ALGOS["PPO Family Algorithms"]
        TD3_ALGOS["TD3 Algorithm"]
        DDPG_ALGOS["DDPG/RDPG Algorithms"]
    end
    
    subgraph "Deep Learning Backends"
        TF_BACKEND["tensorflow-gpu==2.4.0"]
        TORCH_BACKEND["torch==1.1.0"]
    end
    
    subgraph "Environment Interfaces"
        GYM_ENV["gym==0.10.9"]
        CUSTOM_ENV["Custom Environments"]
    end
    
    subgraph "Simulation Engines"
        MUJOCO_SIM["mujoco-py==1.50.1.68"]
        BULLET_SIM["pybullet==2.5.0"]
        BOX2D_SIM["Box2D==2.3.2"]
    end
    
    subgraph "Monitoring Stack"
        TB_LOG["tensorboard==1.14.0"]
        TBX_LOG["tensorboardX==1.6"]
        PLOT_VIZ["matplotlib==3.0.2"]
    end
    
    SAC_ALGOS --> TF_BACKEND
    SAC_ALGOS --> TORCH_BACKEND
    PPO_ALGOS --> TF_BACKEND
    PPO_ALGOS --> TORCH_BACKEND
    TD3_ALGOS --> TORCH_BACKEND
    DDPG_ALGOS --> TORCH_BACKEND
    
    SAC_ALGOS --> GYM_ENV
    PPO_ALGOS --> GYM_ENV
    TD3_ALGOS --> GYM_ENV
    DDPG_ALGOS --> GYM_ENV
    
    GYM_ENV --> MUJOCO_SIM
    GYM_ENV --> BULLET_SIM
    GYM_ENV --> BOX2D_SIM
    CUSTOM_ENV --> MUJOCO_SIM
    
    TF_BACKEND --> TB_LOG
    TORCH_BACKEND --> TBX_LOG
    TB_LOG --> PLOT_VIZ
    TBX_LOG --> PLOT_VIZ
```

Sources: [requirements.txt:127](), [requirements.txt:134](), [requirements.txt:34](), [requirements.txt:70](), [requirements.txt:97](), [requirements.txt:11](), [requirements.txt:125-126](), [requirements.txt:64]()

## Version Compatibility Notes

### Critical Version Dependencies

The repository uses specific versions that have been tested for compatibility:

- **TensorFlow GPU 2.4.0**: Required for GPU acceleration in TensorFlow-based implementations
- **PyTorch 1.1.0**: Compatible with the neural network architectures used across algorithms
- **NumPy 1.15.4**: Ensures compatibility with both TensorFlow and PyTorch tensor operations
- **OpenAI Gym 0.10.9**: Provides stable environment interface for all algorithm testing

### Development Environment Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `jupyter-*` | Multiple | Complete Jupyter ecosystem for interactive development |
| `ipython` | 7.5.0 | Enhanced Python interpreter |
| `notebook` | 6.1.5 | Web-based notebook interface |

These packages support the interactive development workflow common in machine learning research.

Sources: [requirements.txt:51-54](), [requirements.txt:43](), [requirements.txt:76]()

## Installation Requirements

The complete dependency list is maintained in [requirements.txt:1-146]() and can be installed using:

```bash
pip install -r requirements.txt
```

Note that some dependencies like `mujoco-py` require additional system-level installations and license setup for the MuJoCo physics engine.

Sources: [requirements.txt:1-146]()

---

# Page: Project Structure and Model Persistence

# Project Structure and Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [img/drl_book.png](img/drl_book.png)
- [img/pmoe.png](img/pmoe.png)
- [model/rdpg_policy](model/rdpg_policy)
- [model/rdpg_q](model/rdpg_q)
- [model/rdpg_target_q](model/rdpg_target_q)

</details>



## Purpose and Scope

This document covers the organizational structure of the Popular RL Algorithms repository codebase and explains how trained models are persisted, saved, and loaded. It focuses on the file system layout, common infrastructure, and model checkpoint management mechanisms used across different algorithm implementations.

For information about specific algorithm implementations and their features, see [Algorithm Implementations](#2). For setup and dependency management, see [Dependencies and Requirements](#5.1).

## Repository Organization

The repository follows a modular structure where each reinforcement learning algorithm has its own directory containing implementation variants, while shared components are organized in common directories.

### High-Level Directory Structure

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
        REQ["requirements.txt"]
        GITIGNORE[".gitignore"]
        
        subgraph "Algorithm Directories"
            SAC_DIR["SAC/"]
            PPO_DIR["PPO/"]
            TD3_DIR["TD3/"]
            DDPG_DIR["DDPG/"]
            DQN_DIR["DQN/"]
            QMIX_DIR["QMIX/"]
        end
        
        subgraph "Infrastructure"
            COMMON_DIR["common/"]
            MODEL_DIR["model/"]
            RUNS_DIR["runs/"]
            TEST_DIR["test/"]
        end
        
        subgraph "Environments"
            REACHER["reacher.py"]
            ENV_FILES["*.py environment files"]
        end
    end
```

**Sources:** [.gitignore:1-15]()

### Ignored Files and Directories

The repository uses `.gitignore` to exclude certain directories and file types from version control:

| Directory/Pattern | Purpose |
|-------------------|---------|
| `runs/` | TensorBoard logging outputs |
| `model/` | Saved model checkpoints |
| `test/` | Test files and temporary outputs |
| `*.npy` | NumPy array files |
| `__pycache__/` | Python bytecode cache |
| `.ipynb_checkpoints/` | Jupyter notebook checkpoints |

**Sources:** [.gitignore:1-15]()

### Algorithm Implementation Structure

Each algorithm directory typically contains multiple implementation variants:

```mermaid
graph TB
    subgraph "Algorithm Directory Pattern"
        BASIC["algorithm.py"]
        CONTINUOUS["algorithm_continuous.py"]
        DISCRETE["algorithm_discrete.py"]
        LSTM["algorithm_lstm.py"]
        GRU["algorithm_gru.py"]
        MULTIPROC["algorithm_multiprocess.py"]
        VARIANTS["...other variants"]
    end
```

**Sources:** Based on the overall repository architecture described in the context

## Model Persistence

The repository implements a comprehensive model persistence system for saving and loading trained neural networks across different algorithms.

### Model Storage Location

Models are saved in the `model/` directory, which is excluded from version control via `.gitignore`. This directory contains PyTorch state dictionaries for different network components.

**Sources:** [.gitignore:2]()

### Neural Network Architecture

Based on the saved model files, the repository uses neural networks with the following common architecture pattern:

```mermaid
graph LR
    INPUT["Input State"] --> LINEAR1["linear1"]
    LINEAR1 --> LSTM["lstm1"]
    LSTM --> LINEAR2["linear2"] 
    LINEAR2 --> LINEAR3["linear3"]
    LINEAR3 --> OUTPUT["Output"]
    
    subgraph "Layer Details"
        LINEAR1_PARAMS["linear1.weight<br/>linear1.bias"]
        LSTM_PARAMS["lstm1.weight_ih_l0<br/>lstm1.weight_hh_l0<br/>lstm1.bias_ih_l0<br/>lstm1.bias_hh_l0"]
        LINEAR2_PARAMS["linear2.weight<br/>linear2.bias"]
        LINEAR3_PARAMS["linear3.weight<br/>linear3.bias"]
    end
```

**Sources:** [model/rdpg_policy:5-17](), [model/rdpg_q:5-17](), [model/rdpg_target_q:5-17]()

### RDPG Model Components

The RDPG (Recurrent Deep Deterministic Policy Gradient) implementation demonstrates the typical model persistence structure:

```mermaid
graph TB
    subgraph "RDPG Model Files"
        POLICY["rdpg_policy"]
        Q_NET["rdpg_q"] 
        TARGET_Q["rdpg_target_q"]
    end
    
    subgraph "Network Architecture"
        POLICY --> POLICY_ARCH["Policy Network<br/>- Linear Layer (64 units)<br/>- LSTM Layer<br/>- Linear Layer (64 units)<br/>- Output Layer"]
        Q_NET --> Q_ARCH["Q-Network<br/>- Linear Layer (64 units)<br/>- LSTM Layer<br/>- Linear Layer (64 units)<br/>- Output Layer (1 unit)"]
        TARGET_Q --> TARGET_ARCH["Target Q-Network<br/>- Same architecture as Q-Network<br/>- Soft-updated weights"]
    end
```

**Sources:** [model/rdpg_policy:1](), [model/rdpg_q:1](), [model/rdpg_target_q:1]()

### PyTorch State Dictionary Format

Models are saved using PyTorch's state dictionary format, which contains:

| Component | Description |
|-----------|-------------|
| `linear1.weight`, `linear1.bias` | First linear transformation layer |
| `lstm1.weight_ih_l0`, `lstm1.weight_hh_l0` | LSTM input-hidden and hidden-hidden weights |
| `lstm1.bias_ih_l0`, `lstm1.bias_hh_l0` | LSTM bias terms |
| `linear2.weight`, `linear2.bias` | Second linear layer |
| `linear3.weight`, `linear3.bias` | Output layer |

**Sources:** [model/rdpg_policy:6-17](), [model/rdpg_q:6-17]()

### Model Loading and Saving Flow

```mermaid
graph TB
    subgraph "Training Process"
        TRAIN["Training Loop"] --> CHECKPOINT["Checkpoint Decision"]
        CHECKPOINT --> SAVE["torch.save()"]
        SAVE --> MODEL_FILE["model/*.pth files"]
    end
    
    subgraph "Loading Process"
        LOAD_REQUEST["Load Model Request"] --> LOAD_FILE["torch.load()"]
        LOAD_FILE --> STATE_DICT["State Dictionary"]
        STATE_DICT --> NETWORK["Neural Network"]
        NETWORK --> INFERENCE["Inference/Continued Training"]
    end
    
    MODEL_FILE --> LOAD_FILE
```

**Sources:** [model/rdpg_policy:1](), [model/rdpg_q:1](), [model/rdpg_target_q:1]()

### Naming Conventions

The repository follows a consistent naming pattern for saved models:

- **Algorithm prefix**: `rdpg_`, `sac_`, `ppo_`, etc.
- **Component type**: `policy`, `q`, `target_q`, `value`, etc.
- **File extension**: Typically no extension for PyTorch state dictionaries

**Sources:** [model/rdpg_policy:1](), [model/rdpg_q:1](), [model/rdpg_target_q:1]()

### GPU/CUDA Support

The saved models contain CUDA device information, indicating GPU training support:

```
X     cuda:0     # Device specification in tensor storage
```

This shows models were trained on GPU device 0 and can be loaded for either CPU or GPU inference depending on availability.

**Sources:** [model/rdpg_policy:10](), [model/rdpg_q:10](), [model/rdpg_target_q:10]()