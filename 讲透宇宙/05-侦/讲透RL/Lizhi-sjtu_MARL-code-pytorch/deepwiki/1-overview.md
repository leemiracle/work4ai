<!-- source: DeepWiki mcp.deepwiki.com · repo Lizhi-sjtu/MARL-code-pytorch · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an overview of the **MARL-code-pytorch** repository, which implements five multi-agent reinforcement learning (MARL) algorithms in PyTorch. The repository is structured into four self-contained implementation directories, each targeting specific algorithm-environment combinations. This page covers the repository's purpose, organizational structure, implemented algorithms, supported environments, and technology stack.

For specific implementation details of individual algorithms, see:
- MAPPO: [#4](#4)
- MADDPG and MATD3: [#5](#5)
- QMIX and VDN: [#6](#6)

For environment-specific information, see [#3](#3).

## Purpose and Scope

The MARL-code-pytorch repository provides concise, educational implementations of five prominent MARL algorithms across two multi-agent environments. The primary goals are:

1. **Algorithm Coverage**: Implement representative algorithms from three major MARL paradigms:
   - Policy gradient methods (MAPPO)
   - Deterministic policy gradient methods (MADDPG, MATD3)
   - Value decomposition methods (QMIX, VDN)

2. **Environment Diversity**: Test algorithms in both cooperative particle environments (MPE) and complex strategy scenarios (SMAC)

3. **Action Space Flexibility**: Support both discrete and continuous action spaces through environment modifications

4. **Reproducibility**: Provide working implementations with documented training results

**Sources**: [README.md:1-11]()

## Repository Structure

The repository follows a flat directory structure with four main implementation directories. Each directory is self-contained with its own README, main execution script, and supporting implementation files.

### Directory Organization

```mermaid
graph TB
    Root["MARL-code-pytorch/"]
    
    subgraph "Implementation Directories"
        Dir1["1.MAPPO_MPE/"]
        Dir2["2.MAPPO_SMAC/"]
        Dir3["3.QMIX_VDN_SMAC/"]
        Dir4["4.MADDPG_MATD3_MPE/"]
    end
    
    Root --> Dir1
    Root --> Dir2
    Root --> Dir3
    Root --> Dir4
    
    Dir1 --> Main1["MAPPO_MPE_main.py"]
    Dir1 --> README1["README.md"]
    Dir1 --> Impl1["normalization.py<br/>ppo_discrete.py<br/>runner_discrete.py<br/>..."]
    
    Dir2 --> Main2["MAPPO_SMAC_main.py"]
    Dir2 --> README2["README.md"]
    Dir2 --> Impl2["normalization.py<br/>ppo_continuous.py<br/>runner_smac.py<br/>..."]
    
    Dir3 --> Main3["QMIX_SMAC_main.py"]
    Dir3 --> README3["README.md"]
    Dir3 --> Impl3["qmix.py<br/>vdn.py<br/>replay_buffer.py<br/>..."]
    
    Dir4 --> Main4["MADDPG_MATD3_main.py"]
    Dir4 --> README4["README.md"]
    Dir4 --> Impl4["maddpg.py<br/>matd3.py<br/>networks.py<br/>..."]
```

**Directory Naming Convention**: Each directory name follows the pattern `{number}.{ALGORITHM}_{ENVIRONMENT}`, where:
- `number` provides ordering (1-4)
- `ALGORITHM` identifies the implemented algorithm(s)
- `ENVIRONMENT` specifies the target environment (MPE or SMAC)

**Sources**: [README.md:1-2]()

## Implemented Algorithms

The repository implements five MARL algorithms, categorized by their theoretical foundations and action space support.

| Algorithm | Full Name | Category | Action Space | Learning Type | Primary Use Case |
|-----------|-----------|----------|--------------|---------------|------------------|
| **MAPPO** | Multi-Agent Proximal Policy Optimization | Policy Gradient | Discrete | On-Policy | General cooperative tasks |
| **MADDPG** | Multi-Agent Deep Deterministic Policy Gradient | Deterministic Policy Gradient | Continuous | Off-Policy | Continuous control |
| **MATD3** | Multi-Agent Twin Delayed DDPG | Deterministic Policy Gradient | Continuous | Off-Policy | Continuous control with stability |
| **QMIX** | Q-Mixing Network | Value Decomposition | Discrete | Off-Policy | StarCraft II micromanagement |
| **VDN** | Value Decomposition Network | Value Decomposition | Discrete | Off-Policy | Simple value decomposition |

### Algorithm Classification

```mermaid
graph TB
    subgraph "MARL Algorithms"
        direction LR
        
        subgraph "Policy Gradient"
            MAPPO["MAPPO"]
        end
        
        subgraph "Deterministic Policy Gradient"
            MADDPG["MADDPG"]
            MATD3["MATD3"]
        end
        
        subgraph "Value Decomposition"
            QMIX["QMIX"]
            VDN["VDN"]
        end
    end
    
    subgraph "Action Space Support"
        Discrete["Discrete Actions"]
        Continuous["Continuous Actions"]
    end
    
    MAPPO --> Discrete
    MADDPG --> Continuous
    MATD3 --> Continuous
    QMIX --> Discrete
    VDN --> Discrete
```

### Key Algorithm Characteristics

**MAPPO** (Multi-Agent PPO):
- Extends PPO to multi-agent settings
- Uses centralized critic during training, decentralized actor during execution
- Implemented in both MPE and SMAC environments
- Applies clipped surrogate objective for stable policy updates

**MADDPG** (Multi-Agent DDPG):
- Adapts DDPG for multi-agent continuous control
- Centralized critic observes all agents' observations and actions
- Each agent maintains its own actor network for decentralized execution
- Uses experience replay and target networks

**MATD3** (Multi-Agent TD3):
- Extends MADDPG with TD3 improvements
- Employs double critics to reduce overestimation bias
- Implements delayed policy updates and target policy smoothing
- More stable than MADDPG in continuous action spaces

**QMIX**:
- Learns monotonic mixing of individual agent Q-values
- Uses hypernetwork to generate mixing network weights
- Guarantees consistency between joint and individual action selections
- Effective for complex SMAC scenarios

**VDN**:
- Simplest value decomposition method
- Additively decomposes global Q-value into individual Q-values
- No expressiveness constraints like QMIX's monotonicity
- Serves as baseline for value decomposition methods

**Sources**: [README.md:1-2]()

## Supported Environments

The repository tests algorithms in two distinct multi-agent environments, each designed for different aspects of MARL research.

### Environment Overview

```mermaid
graph LR
    subgraph "MPE Environment"
        MPE["Multi-Agent Particle Environment"]
        MPE_Scenarios["Scenarios:<br/>- simple_spread<br/>- simple_speaker_listener"]
        MPE_Type["Cooperative navigation<br/>and communication"]
        MPE --> MPE_Scenarios
        MPE --> MPE_Type
    end
    
    subgraph "SMAC Environment"
        SMAC["StarCraft Multi-Agent Challenge"]
        SMAC_Maps["Maps:<br/>- 3m<br/>- 8m<br/>- 2s_3z"]
        SMAC_Type["Micromanagement<br/>combat scenarios"]
        SMAC --> SMAC_Maps
        SMAC --> SMAC_Type
    end
    
    subgraph "Action Space Modes"
        Discrete["Discrete Actions"]
        Continuous["Continuous Actions"]
    end
    
    MPE --> Discrete
    MPE --> Continuous
    SMAC --> Discrete
```

**Multi-Agent Particle Environment (MPE)**:
- Simple 2D physics-based environment
- Modified to support both discrete and continuous action spaces via `discrete` parameter
- Used for testing MAPPO (discrete), MADDPG, and MATD3 (continuous)
- Primary scenarios: `simple_spread` (navigation) and `simple_speaker_listener` (communication)

**StarCraft Multi-Agent Challenge (SMAC)**:
- Based on StarCraft II game engine
- Focuses on micromanagement tasks
- Discrete action space only
- Used for testing MAPPO, QMIX, and VDN
- Test maps: `3m` (3 Marines), `8m` (8 Marines), `2s_3z` (2 Stalkers, 3 Zealots)

### MPE Environment Modification

A critical repository feature is the modification of the standard MPE environment to support action space switching. This enables testing both discrete and continuous action algorithms in the same environment framework.

**Modified Files**:
- `make_env.py`: Added `discrete` boolean parameter
- `environment.py`: Added `discrete` parameter for action space configuration

**Usage**:
- Discrete mode: `make_env(scenario_name, discrete=True)`
- Continuous mode: `make_env(scenario_name, discrete=False)`

For detailed information on this modification, see [#3.3](#3.3).

**Sources**: [README.md:10-11](), [README.md:26-36]()

## Algorithm-Environment Matrix

The following table shows which algorithms are implemented for which environments, along with their corresponding directory locations.

| Algorithm | MPE (Discrete) | MPE (Continuous) | SMAC (Discrete) | Implementation Directory |
|-----------|----------------|------------------|-----------------|--------------------------|
| **MAPPO** | ✓ | - | ✓ | `1.MAPPO_MPE/`, `2.MAPPO_SMAC/` |
| **MADDPG** | - | ✓ | - | `4.MADDPG_MATD3_MPE/` |
| **MATD3** | - | ✓ | - | `4.MADDPG_MATD3_MPE/` |
| **QMIX** | - | - | ✓ | `3.QMIX_VDN_SMAC/` |
| **VDN** | - | - | ✓ | `3.QMIX_VDN_SMAC/` |

### Algorithm-Environment Mapping

```mermaid
graph TB
    subgraph "Algorithms"
        MAPPO["MAPPO"]
        MADDPG["MADDPG"]
        MATD3["MATD3"]
        QMIX["QMIX"]
        VDN["VDN"]
    end
    
    subgraph "Environment Configurations"
        MPE_D["MPE<br/>discrete=True"]
        MPE_C["MPE<br/>discrete=False"]
        SMAC_D["SMAC<br/>(inherently discrete)"]
    end
    
    subgraph "Implementation Directories"
        Dir1["1.MAPPO_MPE/"]
        Dir2["2.MAPPO_SMAC/"]
        Dir3["3.QMIX_VDN_SMAC/"]
        Dir4["4.MADDPG_MATD3_MPE/"]
    end
    
    MAPPO --> MPE_D
    MAPPO --> SMAC_D
    MADDPG --> MPE_C
    MATD3 --> MPE_C
    QMIX --> SMAC_D
    VDN --> SMAC_D
    
    MPE_D --> Dir1
    SMAC_D --> Dir2
    SMAC_D --> Dir3
    MPE_C --> Dir4
    
    Dir1 --> Main1["MAPPO_MPE_main.py"]
    Dir2 --> Main2["MAPPO_SMAC_main.py"]
    Dir3 --> Main3["QMIX_SMAC_main.py"]
    Dir4 --> Main4["MADDPG_MATD3_main.py"]
```

**Key Observations**:
- **MAPPO** is the only algorithm tested in both environments, demonstrating its versatility
- **Deterministic policy gradient methods** (MADDPG, MATD3) are specialized for continuous control in MPE
- **Value decomposition methods** (QMIX, VDN) target discrete action problems in SMAC
- Each directory contains a main script that serves as the entry point for training

**Sources**: [README.md:14-24]()

## Technology Stack

The repository uses a consistent technology stack across all implementations, centered on PyTorch for deep learning.

### Core Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.7.9 | Runtime environment |
| **PyTorch** | 1.5.0 - 1.12.0 | Neural network implementation |
| **NumPy** | 1.19.4 | Numerical operations |
| **TensorBoard** | 0.6.0 | Training visualization and logging |
| **Gym** | 0.10.5 | MPE environment interface |
| **MPE** | Custom | Multi-Agent Particle Environment |
| **SMAC** | Custom | StarCraft Multi-Agent Challenge |

### Dependency Hierarchy

```mermaid
graph TB
    subgraph "Application Layer"
        App1["1.MAPPO_MPE/MAPPO_MPE_main.py"]
        App2["2.MAPPO_SMAC/MAPPO_SMAC_main.py"]
        App3["3.QMIX_VDN_SMAC/QMIX_SMAC_main.py"]
        App4["4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py"]
    end
    
    subgraph "Framework Layer"
        PyTorch["torch<br/>(1.5.0-1.12.0)"]
        NumPy["numpy<br/>(1.19.4)"]
        TensorBoard["tensorboard<br/>(0.6.0)"]
        Gym["gym<br/>(0.10.5)"]
    end
    
    subgraph "Environment Layer"
        MPE["MPE<br/>(modified)"]
        SMAC["SMAC"]
    end
    
    subgraph "Runtime"
        Python["Python 3.7.9"]
    end
    
    App1 --> PyTorch
    App1 --> TensorBoard
    App1 --> Gym
    
    App2 --> PyTorch
    App2 --> TensorBoard
    App2 --> SMAC
    
    App3 --> PyTorch
    App3 --> TensorBoard
    App3 --> SMAC
    
    App4 --> PyTorch
    App4 --> TensorBoard
    App4 --> Gym
    
    PyTorch --> NumPy
    PyTorch --> Python
    NumPy --> Python
    TensorBoard --> Python
    Gym --> Python
    Gym --> MPE
    MPE --> Python
    SMAC --> Python
```

**Version Considerations**:
- **PyTorch 1.5.0**: Used in earlier implementations; supports basic neural network operations
- **PyTorch 1.12.0**: Used in newer implementations; provides improved performance and features
- **Gym 0.10.5**: Older version required for compatibility with modified MPE
- **Python 3.7.9**: Ensures compatibility across all dependencies

**Sources**: [README.md:4-11]()

## Training Results Overview

The repository includes documented training results for all algorithm-environment combinations, demonstrating successful implementations.

### Results Summary

| Implementation | Environment | Result Visualization |
|----------------|-------------|----------------------|
| MAPPO in MPE | `simple_spread`, `simple_speaker_listener` | [MAPPO_MPE_training_result.png]() |
| MAPPO in SMAC | `3m`, `8m`, `2s_3z` | [MAPPO_SMAC_training_result.png]() |
| QMIX/VDN in SMAC | `3m`, `8m`, `2s_3z` | [QMIX_SMAC_training_result.png]() |
| MADDPG/MATD3 in MPE | `simple_spread`, `simple_speaker_listener` | [MADDPG_MATD3_training_result.png]() |

Each implementation directory contains:
- Trained model checkpoints
- Training curve visualizations
- TensorBoard logs for detailed metric analysis

For specific training procedures and evaluation workflows, see [#7](#7).

**Sources**: [README.md:13-24]()

## Common Design Patterns

All implementations share common architectural patterns that enable consistent experimentation and comparison.

### Centralized Training, Decentralized Execution (CTDE)

All implemented algorithms follow the CTDE paradigm:

```mermaid
graph LR
    subgraph "Training Phase (Centralized)"
        GlobalInfo["Global State/<br/>Joint Observations"]
        CentralizedCritic["Centralized Critic/<br/>Value Function"]
        GlobalInfo --> CentralizedCritic
    end
    
    subgraph "Execution Phase (Decentralized)"
        LocalObs1["Agent 1<br/>Local Observation"]
        LocalObs2["Agent 2<br/>Local Observation"]
        LocalObsN["Agent N<br/>Local Observation"]
        
        Actor1["Actor 1<br/>Policy Network"]
        Actor2["Actor 2<br/>Policy Network"]
        ActorN["Actor N<br/>Policy Network"]
        
        LocalObs1 --> Actor1
        LocalObs2 --> Actor2
        LocalObsN --> ActorN
        
        Actor1 --> Action1["Action 1"]
        Actor2 --> Action2["Action 2"]
        ActorN --> ActionN["Action N"]
    end
    
    CentralizedCritic -.->|"trains"| Actor1
    CentralizedCritic -.->|"trains"| Actor2
    CentralizedCritic -.->|"trains"| ActorN
```

**CTDE Implementation Variations**:
- **MAPPO**: Centralized value function estimates global state value
- **MADDPG/MATD3**: Centralized critic evaluates joint actions
- **QMIX/VDN**: Centralized mixing network combines individual Q-values

### Main Script Pattern

Each implementation directory contains a main script following a consistent pattern:

1. **Environment creation**: Initialize MPE or SMAC environment
2. **Agent initialization**: Create algorithm-specific agent(s)
3. **Training loop**: Collect experience and update networks
4. **Evaluation**: Periodically test learned policies
5. **Logging**: Record metrics to TensorBoard and files

**Example Entry Points**:
- [1.MAPPO_MPE/MAPPO_MPE_main.py]()
- [2.MAPPO_SMAC/MAPPO_SMAC_main.py]()
- [3.QMIX_VDN_SMAC/QMIX_SMAC_main.py]()
- [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py]()

**Sources**: [README.md:1-38]()

## Repository Navigation

For detailed information on specific components:

- **Installation and Setup**: See [Getting Started](#2) for environment setup and dependencies
- **Environment Details**: See [Environments](#3) for MPE and SMAC specifications
- **Algorithm Implementations**: 
  - [MAPPO](#4) for policy gradient methods
  - [MADDPG and MATD3](#5) for deterministic policy gradient methods
  - [QMIX and VDN](#6) for value decomposition methods
- **Training Workflows**: See [Training and Evaluation Workflows](#7) for execution patterns

**Sources**: [README.md:1-38]()

---

