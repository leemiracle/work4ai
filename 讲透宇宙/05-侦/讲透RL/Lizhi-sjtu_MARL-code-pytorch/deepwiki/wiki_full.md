# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/README.md](1.MAPPO_MPE/README.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides installation instructions, dependency requirements, environment setup procedures, and quick start guides for running the MARL algorithms implemented in this repository. After following this guide, you will be able to execute training runs for MAPPO, MADDPG, MATD3, QMIX, and VDN in their respective environments.

For detailed information about specific algorithms, see [MAPPO](#4), [MADDPG and MATD3](#5), or [QMIX and VDN](#6). For environment-specific details, see [Environments](#3).

## Prerequisites

All implementations in this repository require Python 3.7.9 as the base runtime environment. The codebase is designed to run on systems with sufficient computational resources to train deep reinforcement learning models, though GPU acceleration is not strictly required for smaller-scale experiments.

### System Requirements

| Requirement | Specification |
|------------|---------------|
| Operating System | Linux, macOS, or Windows |
| Python Version | 3.7.9 |
| RAM | Minimum 8GB recommended |
| GPU | Optional but recommended for SMAC environments |
| Disk Space | ~5GB for dependencies and environments |

**Sources:** [README.md:4-11](), [1.MAPPO_MPE/README.md:11-17]()

## Core Dependencies

The repository has a unified technology stack with minor version variations between implementations. The following table summarizes the core dependencies required across all implementations:

| Package | Version (Base) | Version (MAPPO-MPE) | Purpose |
|---------|---------------|---------------------|---------|
| Python | 3.7.9 | 3.7.9 | Runtime environment |
| NumPy | 1.19.4 | 1.19.4 | Numerical computation |
| PyTorch | 1.5.0 | 1.12.0 | Deep learning framework |
| TensorBoard | 0.6.0 | 0.6.0 | Training visualization |
| Gym | 0.10.5 | 0.10.5 | RL environment interface |

**Note:** The MAPPO-MPE implementation uses PyTorch 1.12.0, while other implementations use PyTorch 1.5.0. Both versions are compatible with the codebase, but consistency within a single implementation is recommended.

**Sources:** [README.md:4-9](), [1.MAPPO_MPE/README.md:11-16]()

## Installation Workflow

The following diagram illustrates the recommended installation sequence for all dependencies and environments:

**Dependency Installation Flow**

```mermaid
graph TB
    Start["Start Installation"]
    
    Python["Install Python 3.7.9"]
    Pip["Upgrade pip"]
    
    CoreDeps["Install Core Dependencies<br/>numpy==1.19.4<br/>tensorboard==0.6.0"]
    
    PyTorchChoice{"Choose<br/>Implementation"}
    
    PyTorch15["Install PyTorch 1.5.0<br/>(MADDPG/MATD3/QMIX/VDN)"]
    PyTorch112["Install PyTorch 1.12.0<br/>(MAPPO-MPE)"]
    
    Gym["Install Gym 0.10.5"]
    
    EnvChoice{"Required<br/>Environment"}
    
    MPE["Install MPE<br/>github.com/openai/<br/>multiagent-particle-envs"]
    SMAC["Install SMAC<br/>github.com/oxwhirl/smac"]
    Both["Install Both<br/>MPE and SMAC"]
    
    ApplyMods["Apply MPE Modifications<br/>make_env.py<br/>environment.py"]
    
    Verify["Verify Installation<br/>Run test import"]
    
    Complete["Installation Complete"]
    
    Start --> Python
    Python --> Pip
    Pip --> CoreDeps
    CoreDeps --> PyTorchChoice
    
    PyTorchChoice -->|"MAPPO-MPE"| PyTorch112
    PyTorchChoice -->|"Other implementations"| PyTorch15
    
    PyTorch15 --> Gym
    PyTorch112 --> Gym
    
    Gym --> EnvChoice
    
    EnvChoice -->|"MPE only"| MPE
    EnvChoice -->|"SMAC only"| SMAC
    EnvChoice -->|"Both"| Both
    
    MPE --> ApplyMods
    Both --> ApplyMods
    SMAC --> Verify
    ApplyMods --> Verify
    
    Verify --> Complete
```

**Sources:** [README.md:4-11](), [1.MAPPO_MPE/README.md:11-17]()

## Step-by-Step Installation

### Step 1: Install Python and Core Packages

```bash
# Ensure Python 3.7.9 is installed
python --version

# Upgrade pip
pip install --upgrade pip

# Install core dependencies
pip install numpy==1.19.4
pip install tensorboard==0.6.0
```

### Step 2: Install PyTorch

Choose the appropriate PyTorch version based on your target implementation:

**For MAPPO-MPE:**
```bash
pip install torch==1.12.0
```

**For MADDPG, MATD3, QMIX, VDN, and MAPPO-SMAC:**
```bash
pip install torch==1.5.0
```

### Step 3: Install Gym

```bash
pip install gym==0.10.5
```

**Important:** The specific version 0.10.5 is required for compatibility with the modified MPE environment.

**Sources:** [README.md:4-9](), [1.MAPPO_MPE/README.md:11-16]()

## Environment Setup

### MPE Environment Installation

The Multi-Agent Particle Environment must be installed from the OpenAI repository:

```bash
# Clone the MPE repository
git clone https://github.com/openai/multiagent-particle-envs.git

# Navigate to the directory
cd multiagent-particle-envs

# Install the environment
pip install -e .
```

#### Applying MPE Modifications

The repository requires modifications to the MPE source code to support both discrete and continuous action spaces. These modifications involve adding a `discrete` parameter to two key files:

1. **Modify `make_env.py`**: Add the `discrete` parameter to the `make_env` function signature to enable action space switching.

2. **Modify `environment.py`**: Add the `discrete` parameter to the environment initialization to propagate the action space mode.

For detailed instructions on these modifications, see [MPE Environment Modifications](#3.3).

**Sources:** [README.md:26-36](), [1.MAPPO_MPE/README.md:17]()

### SMAC Environment Installation

The StarCraft Multi-Agent Challenge requires both the SMAC Python package and StarCraft II game client:

```bash
# Install SMAC
pip install git+https://github.com/oxwhirl/smac.git

# The StarCraft II client will be automatically downloaded
# on first run, or you can manually install it following
# the SMAC repository instructions
```

**Note:** SMAC requires StarCraft II to be installed. The first execution will trigger an automatic download of the required game files (~8GB).

**Sources:** [README.md:11]()

## Repository Structure and Entry Points

The following diagram shows the main entry points for each implementation and their relationships to environment configurations:

**Quick Start Entry Points**

```mermaid
graph TB
    Repo["MARL-code-pytorch/"]
    
    subgraph "MPE Implementations"
        MAPPO_MPE_Dir["1.MAPPO_MPE/"]
        MAPPO_MPE_Main["MAPPO_MPE_main.py"]
        MAPPO_MPE_Env["Env: simple_spread<br/>discrete=True"]
        
        MADDPG_Dir["4.MADDPG_MATD3_MPE/"]
        MADDPG_Main["MADDPG_MATD3_main.py"]
        MADDPG_Env["Env: simple_spread<br/>discrete=False"]
    end
    
    subgraph "SMAC Implementations"
        MAPPO_SMAC_Dir["2.MAPPO_SMAC/"]
        MAPPO_SMAC_Main["MAPPO_SMAC_main.py"]
        MAPPO_SMAC_Maps["Maps: 3m, 8m, 2s_3z"]
        
        QMIX_Dir["3.QMIX_VDN_SMAC/"]
        QMIX_Main["QMIX_SMAC_main.py"]
        QMIX_Maps["Maps: 3m, 8m, 2s3z"]
    end
    
    Repo --> MAPPO_MPE_Dir
    Repo --> MADDPG_Dir
    Repo --> MAPPO_SMAC_Dir
    Repo --> QMIX_Dir
    
    MAPPO_MPE_Dir --> MAPPO_MPE_Main
    MAPPO_MPE_Main --> MAPPO_MPE_Env
    
    MADDPG_Dir --> MADDPG_Main
    MADDPG_Main --> MADDPG_Env
    
    MAPPO_SMAC_Dir --> MAPPO_SMAC_Main
    MAPPO_SMAC_Main --> MAPPO_SMAC_Maps
    
    QMIX_Dir --> QMIX_Main
    QMIX_Main --> QMIX_Maps
```

**Sources:** [README.md:1-24](), [1.MAPPO_MPE/README.md:1-9]()

## Quick Start Guide

### Running MAPPO in MPE

Navigate to the MAPPO-MPE directory and execute the main script:

```bash
cd 1.MAPPO_MPE
python MAPPO_MPE_main.py
```

The script will automatically:
- Initialize the `simple_spread` environment with discrete action space (`discrete=True`)
- Create 3 homogeneous agents with shared policy architecture
- Begin training with default hyperparameters
- Log training metrics to TensorBoard

**Default Configuration:**
- Environment: `simple_spread`
- Number of agents: 3
- Action space: Discrete
- Episode length: 25 steps
- Training episodes: Configurable in the script

**Monitoring Training:**
```bash
# In a separate terminal
tensorboard --logdir=./runs
```

**Sources:** [1.MAPPO_MPE/README.md:5-9]()

### Running MADDPG or MATD3 in MPE

Navigate to the MADDPG/MATD3 directory and execute the main script:

```bash
cd 4.MADDPG_MATD3_MPE
python MADDPG_MATD3_main.py
```

**Key Differences from MAPPO:**
- Uses continuous action space (`discrete=False` in MPE)
- Employs off-policy learning with replay buffer
- Default environment: `simple_spread` with continuous actions

**Switching between MADDPG and MATD3:**
The implementation allows toggling between algorithms through configuration parameters within the main script. Check the script's hyperparameter section to select the desired algorithm.

**Sources:** [README.md:23-24]()

### Running MAPPO in SMAC

Navigate to the MAPPO-SMAC directory and execute the main script:

```bash
cd 2.MAPPO_SMAC
python MAPPO_SMAC_main.py
```

**Default Configuration:**
- Map: Configurable (e.g., `3m`, `8m`, `2s_3z`)
- StarCraft II will launch automatically
- Training metrics logged to TensorBoard

**Important:** Ensure StarCraft II is properly installed before running SMAC implementations. The first run will download required game files if not present.

**Sources:** [README.md:17-18]()

### Running QMIX or VDN in SMAC

Navigate to the QMIX/VDN directory and execute the main script:

```bash
cd 3.QMIX_VDN_SMAC
python QMIX_SMAC_main.py
```

**Features:**
- Supports both QMIX and VDN algorithms
- Value decomposition for cooperative SMAC scenarios
- Off-policy learning with replay buffer

The script configuration determines whether QMIX or VDN is used for training.

**Sources:** [README.md:20-21]()

## Execution Options Summary

The following table summarizes the execution options for each implementation:

| Implementation | Directory | Main Script | Environment | Action Space | Algorithm Type |
|---------------|-----------|-------------|-------------|--------------|----------------|
| MAPPO-MPE | `1.MAPPO_MPE/` | `MAPPO_MPE_main.py` | `simple_spread` | Discrete | On-policy |
| MAPPO-SMAC | `2.MAPPO_SMAC/` | `MAPPO_SMAC_main.py` | SMAC maps | Discrete | On-policy |
| QMIX/VDN-SMAC | `3.QMIX_VDN_SMAC/` | `QMIX_SMAC_main.py` | SMAC maps | Discrete | Off-policy |
| MADDPG/MATD3-MPE | `4.MADDPG_MATD3_MPE/` | `MADDPG_MATD3_main.py` | `simple_spread` | Continuous | Off-policy |

**Sources:** [README.md:13-24]()

## Verification

After installation, verify that all components are correctly configured:

### Test Python Environment

```bash
python -c "import numpy; import torch; import gym; print('Core packages OK')"
```

### Test MPE Installation

```bash
python -c "from multiagent.environment import MultiAgentEnv; print('MPE OK')"
```

### Test SMAC Installation

```bash
python -c "from smac.env import StarCraft2Env; print('SMAC OK')"
```

### Test TensorBoard

```bash
tensorboard --version
```

**Expected Output:** Each test should print a confirmation message without errors. If any test fails, review the installation steps for that component.

**Sources:** [README.md:4-11](), [1.MAPPO_MPE/README.md:11-17]()

## Common Installation Issues

### PyTorch Version Conflicts

If you need to work with multiple implementations requiring different PyTorch versions, consider using separate virtual environments:

```bash
# For MAPPO-MPE
python -m venv venv_mappo_mpe
source venv_mappo_mpe/bin/activate
pip install torch==1.12.0

# For other implementations
python -m venv venv_other
source venv_other/bin/activate
pip install torch==1.5.0
```

### MPE Discrete Parameter Missing

If you encounter errors related to the `discrete` parameter in MPE, ensure you have applied the required modifications to `make_env.py` and `environment.py` as described in [MPE Environment Modifications](#3.3).

### SMAC StarCraft II Download Issues

If automatic StarCraft II download fails, manually download and install following the SMAC repository instructions at [https://github.com/oxwhirl/smac](). Place the game files in the expected location (`~/StarCraftII/` on Linux/macOS).

**Sources:** [README.md:26-36]()

## Next Steps

After completing the installation:

1. **Review algorithm details**: See [MAPPO](#4), [MADDPG and MATD3](#5), or [QMIX and VDN](#6) for algorithm-specific documentation
2. **Understand environments**: Read [Environments](#3) for detailed environment descriptions
3. **Examine training workflows**: See [Training and Evaluation Workflows](#7) for common patterns
4. **Modify hyperparameters**: Each main script contains configurable hyperparameters for experimentation

**Sources:** [README.md:1-38](), [1.MAPPO_MPE/README.md:1-30]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/README.md](1.MAPPO_MPE/README.md)
- [2.MAPPO_SMAC/README.md](2.MAPPO_SMAC/README.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the two multi-agent reinforcement learning environments used throughout the MARL-code-pytorch repository: **Multi-Agent Particle Environment (MPE)** and **StarCraft Multi-Agent Challenge (SMAC)**. These environments serve as testing platforms for the five implemented algorithms (MAPPO, MADDPG, MATD3, QMIX, VDN).

This page focuses on the high-level characteristics, action space requirements, and algorithm-environment relationships. For detailed information about specific environments, see:
- MPE environment details and scenarios: [MPE: Multi-Agent Particle Environment](#3.1)
- SMAC environment details and maps: [SMAC: StarCraft Multi-Agent Challenge](#3.2)
- MPE modifications for action space flexibility: [MPE Environment Modifications](#3.3)

## Environment Overview

The repository utilizes two distinct multi-agent environments, each designed for different types of cooperative tasks:

| Environment | Source Repository | Primary Use Case | Action Space | Complexity Level |
|-------------|------------------|------------------|--------------|------------------|
| **MPE** | [openai/multiagent-particle-envs](https://github.com/openai/multiagent-particle-envs) | Simple cooperative tasks with particle agents | Discrete or Continuous (modified) | Low to Medium |
| **SMAC** | [oxwhirl/smac](https://github.com/oxwhirl/smac) | Complex military tactics in StarCraft II | Discrete only | High |

Both environments support multi-agent cooperative scenarios where agents must coordinate to achieve shared objectives. The key architectural difference is that MPE has been modified in this repository to support both discrete and continuous action spaces, while SMAC exclusively uses discrete actions.

**Sources:** [README.md:10-11](), [1.MAPPO_MPE/README.md:17](), [2.MAPPO_SMAC/README.md:19]()

## Environment-Algorithm Mapping

The following diagram illustrates how the five implemented algorithms map to the two environments, with action space requirements as the primary determining factor:

```mermaid
graph TB
    subgraph Algorithms["Algorithm Implementations"]
        MAPPO_MPE["1.MAPPO_MPE<br/>MAPPO_MPE_main.py"]
        MAPPO_SMAC["2.MAPPO_SMAC<br/>MAPPO_SMAC_main.py"]
        QMIX_VDN["3.QMIX_VDN_SMAC<br/>QMIX_SMAC_main.py"]
        MADDPG_MATD3["4.MADDPG_MATD3_MPE<br/>MADDPG_MATD3_main.py"]
    end
    
    subgraph Environments["Environment Backends"]
        MPE_Discrete["MPE Environment<br/>discrete=True"]
        MPE_Continuous["MPE Environment<br/>discrete=False"]
        SMAC_Env["SMAC Environment<br/>StarCraft II Backend"]
    end
    
    subgraph ActionSpace["Action Space Type"]
        Discrete["Discrete Actions"]
        Continuous["Continuous Actions"]
    end
    
    MAPPO_MPE --> MPE_Discrete
    MADDPG_MATD3 --> MPE_Continuous
    MAPPO_SMAC --> SMAC_Env
    QMIX_VDN --> SMAC_Env
    
    MPE_Discrete --> Discrete
    MPE_Continuous --> Continuous
    SMAC_Env --> Discrete
```

**Diagram: Algorithm-Environment Mapping with Action Space Configuration**

This mapping reveals a strategic design pattern:
- **MPE-based implementations** (directories 1 and 4) leverage the environment's flexibility to test both discrete and continuous control algorithms
- **SMAC-based implementations** (directories 2 and 3) focus on complex discrete action scenarios
- **MAPPO** is uniquely tested across both environments, demonstrating its versatility

**Sources:** [README.md:14-24](), [1.MAPPO_MPE/README.md:9](), [2.MAPPO_SMAC/README.md:9-12]()

## Action Space Architecture

A critical architectural feature of this repository is the support for both discrete and continuous action spaces. The following table summarizes how each environment handles action spaces:

| Environment | Native Action Space | Modified Support | Instantiation Parameter |
|-------------|---------------------|------------------|------------------------|
| **MPE** | Continuous | Both discrete and continuous | `discrete=True` or `discrete=False` |
| **SMAC** | Discrete | Discrete only | N/A (always discrete) |

### MPE Action Space Instantiation Pattern

The MPE environment in this repository has been modified to support both action space types through a `discrete` boolean parameter. The following diagram shows how this parameter propagates through the environment creation process:

```mermaid
graph LR
    subgraph MainScript["Main Script"]
        MPE_Main["MAPPO_MPE_main.py<br/>or<br/>MADDPG_MATD3_main.py"]
    end
    
    subgraph MakeEnv["make_env.py"]
        MakeEnvFunc["make_env function<br/>scenario_name, discrete"]
        DiscreteParam["discrete parameter"]
    end
    
    subgraph EnvClass["environment.py"]
        MultiAgentEnv["MultiAgentEnv class"]
        ActionSpace["action_space attribute"]
    end
    
    subgraph ActionTypes["Action Space Types"]
        DiscreteSpace["gym.spaces.Discrete"]
        BoxSpace["gym.spaces.Box"]
    end
    
    MPE_Main -->|"make_env('simple_spread', discrete=True/False)"| MakeEnvFunc
    MakeEnvFunc --> DiscreteParam
    DiscreteParam -->|"passed to"| MultiAgentEnv
    MultiAgentEnv -->|"discrete=True"| DiscreteSpace
    MultiAgentEnv -->|"discrete=False"| BoxSpace
    DiscreteSpace --> ActionSpace
    BoxSpace --> ActionSpace
```

**Diagram: MPE Environment Instantiation with Action Space Selection**

The `discrete` parameter enables algorithm developers to instantiate the same environment with different action space paradigms:
- `make_env('simple_spread', discrete=True)` creates a discrete action space version for MAPPO
- `make_env('simple_spread', discrete=False)` creates a continuous action space version for MADDPG/MATD3

**Sources:** [README.md:27-36](), [1.MAPPO_MPE/README.md:17]()

## Environment Dependencies and Requirements

Each environment requires specific dependencies for proper operation:

### MPE Environment Dependencies

```
gym==0.10.5
numpy==1.19.4
python==3.7.9
```

The MPE environment interfaces through OpenAI Gym and requires a specific older version (0.10.5) due to compatibility requirements with the modified environment code. The environment must be installed from the [openai/multiagent-particle-envs](https://github.com/openai/multiagent-particle-envs) repository with the modifications described in [MPE Environment Modifications](#3.3).

**Sources:** [1.MAPPO_MPE/README.md:12-17](), [README.md:9]()

### SMAC Environment Dependencies

```
numpy==1.19.4
python==3.7.9
pytorch==1.12.0
```

SMAC requires installation of the StarCraft II game client and the SMAC Python package from [oxwhirl/smac](https://github.com/oxwhirl/smac). Unlike MPE, SMAC does not use the Gym interface directly and instead provides its own environment API.

**Sources:** [2.MAPPO_SMAC/README.md:14-19]()

## Environment Selection Strategy

The following table summarizes when to use each environment based on algorithm characteristics:

| Algorithm Type | Action Space | Recommended Environment | Directory |
|---------------|--------------|------------------------|-----------|
| On-policy (MAPPO) | Discrete | MPE or SMAC | `1.MAPPO_MPE/` or `2.MAPPO_SMAC/` |
| Off-policy deterministic policy gradient (MADDPG, MATD3) | Continuous | MPE | `4.MADDPG_MATD3_MPE/` |
| Off-policy value decomposition (QMIX, VDN) | Discrete | SMAC | `3.QMIX_VDN_SMAC/` |

**Decision factors:**
- **Action space type**: Continuous control algorithms require MPE with `discrete=False`
- **Environment complexity**: SMAC provides more complex scenarios suitable for testing scalability
- **Homogeneity**: MPE scenarios typically have homogeneous agents with identical observation/action spaces
- **Heterogeneity**: SMAC supports heterogeneous agent teams (e.g., different unit types in `2s_3z` map)

**Sources:** [README.md:14-24](), [1.MAPPO_MPE/README.md:2-3]()

## Environment Access Patterns

The following diagram illustrates the common pattern for environment instantiation and interaction across all implementations:

```mermaid
graph TB
    subgraph Init["Initialization Phase"]
        SetSeed["Set random seeds<br/>seed, np.random.seed, torch.manual_seed"]
        CreateEnv["Create environment instance<br/>make_env or SMACEnv"]
        GetDims["Extract dimensions<br/>obs_dim, action_dim, N_agents"]
    end
    
    subgraph Episode["Episode Execution"]
        Reset["env.reset"]
        GetObs["Receive observations<br/>obs, state"]
        SelectAction["Agent selects actions"]
        Step["env.step actions"]
        GetReward["Receive reward, next_obs, done"]
        CheckDone{"Episode done?"}
    end
    
    subgraph Cleanup["Cleanup"]
        CloseEnv["env.close"]
    end
    
    SetSeed --> CreateEnv
    CreateEnv --> GetDims
    GetDims --> Reset
    Reset --> GetObs
    GetObs --> SelectAction
    SelectAction --> Step
    Step --> GetReward
    GetReward --> CheckDone
    CheckDone -->|"No"| GetObs
    CheckDone -->|"Yes"| Reset
    Reset --> CloseEnv
```

**Diagram: Standard Environment Interaction Loop**

Both MPE and SMAC follow this standard reinforcement learning environment interface pattern, though the specific method signatures and return values differ slightly between implementations. The key commonality is the reset-step-done cycle that all implementations follow.

**Sources:** [1.MAPPO_MPE/README.md:6](), [2.MAPPO_SMAC/README.md:6]()

## Environment Characteristics Summary

The table below provides a comprehensive comparison of the two environments across key dimensions:

| Characteristic | MPE | SMAC |
|----------------|-----|------|
| **Observation Type** | Low-dimensional vectors | High-dimensional state + local observations |
| **Observation Space** | Continuous values | Mixed (unit features, terrain, etc.) |
| **Communication** | Implicit through observations | Implicit through observations |
| **Reward Structure** | Dense (per-step) | Sparse (win/loss) |
| **Episode Length** | Fixed (typically 25 steps) | Variable (until win/loss/timeout) |
| **State Representation** | Concatenated agent observations | Global game state |
| **Partial Observability** | Limited (local sensing radius) | High (fog of war) |
| **Agent Count** | Configurable (typically 3-10) | Map-dependent (3-27+) |
| **Agent Types** | Homogeneous | Can be heterogeneous |

These characteristics influence algorithm design choices and performance. For example:
- MPE's dense rewards make it suitable for algorithms that benefit from frequent feedback
- SMAC's sparse rewards and longer episodes test an algorithm's ability to perform credit assignment over extended time horizons
- MPE's homogeneous agents simplify parameter sharing
- SMAC's heterogeneous agents (in maps like `2s_3z`) require more sophisticated agent representation strategies

**Sources:** [1.MAPPO_MPE/README.md:2-3](), [2.MAPPO_SMAC/README.md:1-2]()

---

# Page: MPE: Multi-Agent Particle Environment

# MPE: Multi-Agent Particle Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/README.md](1.MAPPO_MPE/README.md)
- [4.MADDPG_MATD3_MPE/README.md](4.MADDPG_MATD3_MPE/README.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Multi-Agent Particle Environment (MPE) as used in the MARL-code-pytorch repository. It covers the environment's structure, available scenarios, observation and action space characteristics, and how it integrates with different MARL algorithms implemented in this codebase.

For information about the modifications made to enable both discrete and continuous action spaces, see [MPE Environment Modifications](#3.3). For details on the other environment used in this repository, see [SMAC: StarCraft Multi-Agent Challenge](#3.2).

---

## Overview

The Multi-Agent Particle Environment (MPE) is a lightweight, 2D physics-based simulation environment designed for multi-agent reinforcement learning research. This repository uses MPE from the [OpenAI multiagent-particle-envs](https://github.com/openai/multiagent-particle-envs) project, with modifications to support both discrete and continuous action spaces.

MPE serves as a testing ground for two categories of algorithms in this repository:
- **MAPPO_MPE**: Policy gradient methods using discrete actions
- **MADDPG_MATD3_MPE**: Deterministic policy gradient methods using continuous actions

**Sources:** [1.MAPPO_MPE/README.md:1-3](), [4.MADDPG_MATD3_MPE/README.md:1-2](), [README.md:10]()

---

## Environment Characteristics

### Homogeneous Agent Structure

MPE environments used in this repository assume **homogeneous agents**, meaning all agents share identical observation space dimensions and action space dimensions. This constraint simplifies the implementation and allows for parameter sharing across agents.

| Characteristic | Description |
|---------------|-------------|
| **Agent Type** | Homogeneous (all agents identical) |
| **Observation Space** | Same dimensionality for all agents |
| **Action Space** | Same dimensionality for all agents |
| **Physics** | 2D continuous particle world |
| **Communication** | Supported in some scenarios (e.g., speaker-listener) |

**Sources:** [1.MAPPO_MPE/README.md:3]()

---

## Supported Scenarios

The repository tests MARL algorithms on two specific MPE scenarios:

### simple_spread

The `simple_spread` scenario is a cooperative task where multiple agents must cover a set of landmarks in a 2D space without colliding with each other.

**Objective:** Agents must spread out to occupy all landmarks while minimizing collision with other agents.

**Usage in Repository:**
- Primary scenario for MAPPO_MPE implementation [1.MAPPO_MPE/README.md:9]()
- Also tested with MADDPG_MATD3 [4.MADDPG_MATD3_MPE/README.md:20]()

### simple_speaker_listener

The `simple_speaker_listener` scenario involves communication between agents. One agent (speaker) observes the goal location and must communicate it to another agent (listener) that performs the action.

**Objective:** Speaker agent must communicate goal information to listener agent, which then navigates to the target.

**Usage in Repository:**
- Tested with MADDPG_MATD3 implementations [4.MADDPG_MATD3_MPE/README.md:19]()

```mermaid
graph TB
    subgraph MPE_Scenarios["MPE Scenarios in Repository"]
        SimpleSpread["simple_spread<br/>Cooperative Coverage Task"]
        SimpleSpeakerListener["simple_speaker_listener<br/>Communication Task"]
    end
    
    subgraph Algorithm_Usage["Algorithm Usage"]
        MAPPO_Impl["MAPPO_MPE<br/>1.MAPPO_MPE/"]
        MADDPG_Impl["MADDPG_MATD3_MPE<br/>4.MADDPG_MATD3_MPE/"]
    end
    
    SimpleSpread -->|"Primary training env"| MAPPO_Impl
    SimpleSpread -->|"env_index=1"| MADDPG_Impl
    SimpleSpeakerListener -->|"env_index=0"| MADDPG_Impl
    
    MAPPO_Impl -->|"discrete=True"| DiscreteMode["Discrete Action Space"]
    MADDPG_Impl -->|"discrete=False"| ContinuousMode["Continuous Action Space"]
```

**Diagram: MPE Scenario Usage Across Implementations**

**Sources:** [1.MAPPO_MPE/README.md:9](), [4.MADDPG_MATD3_MPE/README.md:17-20]()

---

## Action Space Modes

A key architectural feature of MPE usage in this repository is the ability to switch between discrete and continuous action spaces through a boolean parameter. This enables testing fundamentally different algorithm families on the same underlying environment.

### Discrete Action Space

When `discrete=True` is passed to the environment constructor, the action space consists of a finite set of discrete actions.

**Used By:** MAPPO_MPE implementation
**Action Format:** Integer indices representing discrete movement directions and communication actions

### Continuous Action Space

When `discrete=False` is passed to the environment constructor, the action space consists of continuous real-valued vectors.

**Used By:** MADDPG_MATD3_MPE implementation  
**Action Format:** Real-valued vectors typically representing force magnitudes and directions

```mermaid
graph TB
    subgraph Environment_Creation["Environment Creation Process"]
        MakeEnvCall["make_env(scenario_name, discrete)"]
        
        DiscreteParam{{"discrete parameter<br/>(Boolean)"}}
        
        MakeEnvCall --> DiscreteParam
    end
    
    subgraph Discrete_Path["Discrete Mode: discrete=True"]
        DiscreteEnv["Environment returns<br/>Discrete action space"]
        MAPPO_Use["Used by:<br/>MAPPO_MPE_main.py"]
    end
    
    subgraph Continuous_Path["Continuous Mode: discrete=False"]
        ContinuousEnv["Environment returns<br/>Continuous action space"]
        MADDPG_Use["Used by:<br/>MADDPG_MATD3_main.py"]
    end
    
    DiscreteParam -->|"True"| DiscreteEnv
    DiscreteParam -->|"False"| ContinuousEnv
    
    DiscreteEnv --> MAPPO_Use
    ContinuousEnv --> MADDPG_Use
```

**Diagram: Action Space Mode Selection**

**Sources:** [README.md:27-36](), [1.MAPPO_MPE/README.md:1-3](), [4.MADDPG_MATD3_MPE/README.md:1-2]()

---

## Environment Interface

### Dependencies and Requirements

MPE requires specific versions of core dependencies to ensure compatibility with the modified environment code:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `python` | 3.7.9 | Runtime environment |
| `numpy` | 1.19.4 | Numerical computations |
| `pytorch` | 1.12.0 (MAPPO_MPE, MADDPG_MATD3) or 1.5.0 (base) | Neural network framework |
| `gym` | 0.10.5 | Environment interface |
| `tensorboard` | 0.6.0 | Training visualization |

**Note:** The specific `gym==0.10.5` version requirement is critical for compatibility with the modified MPE source code.

**Sources:** [1.MAPPO_MPE/README.md:11-17](), [4.MADDPG_MATD3_MPE/README.md:9-15](), [README.md:4-11]()

### Environment Creation

The environment is created through the `make_env()` function, which has been modified to accept a `discrete` parameter:

**Standard Usage Pattern:**
```python
# For discrete action space (MAPPO)
env = make_env(scenario_name, discrete=True)

# For continuous action space (MADDPG/MATD3)
env = make_env(scenario_name, discrete=False)
```

**Sources:** [README.md:34-36]()

---

## Integration with MARL Algorithms

### MAPPO_MPE Integration

The MAPPO implementation in directory `1.MAPPO_MPE/` uses MPE with discrete actions:

**Key Integration Points:**
- Environment initialization with `discrete=True`
- Training on `simple_spread` scenario
- Homogeneous agent assumption enables parameter sharing
- No RNN required due to environment simplicity [1.MAPPO_MPE/README.md:19-21]()

**Entry Point:** `MAPPO_MPE_main.py` [1.MAPPO_MPE/README.md:6]()

### MADDPG_MATD3_MPE Integration

The MADDPG and MATD3 implementations in directory `4.MADDPG_MATD3_MPE/` use MPE with continuous actions:

**Key Integration Points:**
- Environment initialization with `discrete=False`
- Testing on both `simple_speaker_listener` (`env_index=0`) and `simple_spread` (`env_index=1`)
- Centralized critic design leveraging full observability during training
- Exploration noise added to continuous actions

**Entry Point:** `MADDPG_MATD3_main.py` [4.MADDPG_MATD3_MPE/README.md:5]()

**Algorithm Selection:**
- Set `algorithm='MADDPG'` for MADDPG
- Set `algorithm='MATD3'` for MATD3

```mermaid
graph TB
    subgraph MPE_Environment["MPE Environment Layer"]
        MPE_Core["OpenAI MPE<br/>(Modified)"]
        
        SimpleSpreadEnv["simple_spread scenario"]
        SimpleSpeakerEnv["simple_speaker_listener scenario"]
    end
    
    subgraph Implementation_Layer["Implementation Layer"]
        MAPPO_Main["MAPPO_MPE_main.py"]
        MADDPG_Main["MADDPG_MATD3_main.py"]
        
        MAPPO_Runner["MAPPO Runner class"]
        MADDPG_Agent["MADDPG/MATD3 Agent classes"]
    end
    
    subgraph Action_Space_Config["Action Space Configuration"]
        Discrete["discrete=True<br/>Finite action set"]
        Continuous["discrete=False<br/>Real-valued actions"]
    end
    
    MAPPO_Main -->|"creates"| MAPPO_Runner
    MAPPO_Runner -->|"initializes with"| Discrete
    Discrete -->|"configures"| SimpleSpreadEnv
    
    MADDPG_Main -->|"creates"| MADDPG_Agent
    MADDPG_Agent -->|"initializes with"| Continuous
    Continuous -->|"configures"| SimpleSpreadEnv
    Continuous -->|"configures"| SimpleSpeakerEnv
    
    SimpleSpreadEnv --> MPE_Core
    SimpleSpeakerEnv --> MPE_Core
```

**Diagram: MPE Integration Architecture**

**Sources:** [1.MAPPO_MPE/README.md:1-9](), [4.MADDPG_MATD3_MPE/README.md:1-20]()

---

## Observation and Action Space Structure

### Observation Space

In MPE environments, each agent receives:
- **Position information**: Agent's own position in 2D space
- **Velocity information**: Agent's current velocity
- **Landmark positions**: Relative positions of landmarks/goals
- **Other agent positions**: Positions of other agents (for coordination)
- **Communication channels**: In scenarios like `simple_speaker_listener`

**Note:** The exact observation structure varies by scenario but maintains consistent dimensionality across all agents due to the homogeneous assumption.

### Action Space Dimensions

| Mode | Action Type | Description |
|------|------------|-------------|
| **Discrete** | Categorical | Finite set of movement directions and communication actions |
| **Continuous** | Real-valued vectors | Force magnitudes applied in X and Y directions, plus communication values |

**Sources:** [1.MAPPO_MPE/README.md:3]()

---

## Environment Simplicity Considerations

The MAPPO implementation notes that MPE is a relatively simple environment, which influences architectural decisions:

**Simplicity Implications:**
- RNN not required for actor and critic networks [1.MAPPO_MPE/README.md:19-20]()
- Feedforward networks achieve better performance in experimental results
- RNN support is still provided via `use_rnn=True` parameter for experimental purposes [1.MAPPO_MPE/README.md:21]()

This simplicity makes MPE an excellent environment for rapid prototyping and initial algorithm validation before moving to more complex environments like SMAC.

**Sources:** [1.MAPPO_MPE/README.md:19-21]()

---

## Summary

The Multi-Agent Particle Environment (MPE) serves as a foundational testing environment in the MARL-code-pytorch repository, offering:

1. **Dual action space support**: Both discrete and continuous action spaces through a single parameter
2. **Multiple scenarios**: `simple_spread` and `simple_speaker_listener` for different cooperative tasks
3. **Algorithm diversity**: Supports both on-policy (MAPPO) and off-policy (MADDPG/MATD3) algorithms
4. **Simplicity**: Straightforward physics and observation structure for rapid experimentation
5. **Homogeneous agents**: Enables parameter sharing and simplified implementations

The modified MPE implementation is central to the repository's ability to compare fundamentally different algorithm families on standardized benchmarks.

**Sources:** [README.md:1-36](), [1.MAPPO_MPE/README.md:1-30](), [4.MADDPG_MATD3_MPE/README.md:1-28]()

---

# Page: SMAC: StarCraft Multi-Agent Challenge

# SMAC: StarCraft Multi-Agent Challenge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2.MAPPO_SMAC/README.md](2.MAPPO_SMAC/README.md)
- [3.QMIX_VDN_SMAC/README.md](3.QMIX_VDN_SMAC/README.md)

</details>



## Purpose and Scope

This document describes the StarCraft Multi-Agent Challenge (SMAC) environment and its usage within the MARL-code-pytorch repository. SMAC is a cooperative multi-agent reinforcement learning environment built on top of StarCraft II, providing challenging scenarios for testing coordination and cooperation algorithms with discrete action spaces.

For information about the other primary environment in this repository (MPE), see [MPE: Multi-Agent Particle Environment](#3.1). For implementation details of algorithms that use SMAC, see [MAPPO-SMAC Implementation](#4.2) and [QMIX and VDN: Value Decomposition Methods](#6).

## Overview

SMAC (StarCraft Multi-Agent Challenge) is a decentralized multi-agent environment based on Blizzard's StarCraft II game. The environment is provided by the [oxwhirl/smac](https://github.com/oxwhirl/smac) repository and offers a rich testbed for cooperative MARL algorithms.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Action Space** | Discrete (unit actions like move, attack, stop) |
| **Observation Space** | Partial observability per agent |
| **State Space** | Global state available during training |
| **Cooperation Type** | Fully cooperative (shared team reward) |
| **Environment Type** | Real-time strategy game scenarios |
| **Episode Termination** | Win (all enemies eliminated), loss (all allies eliminated), or timeout |

SMAC environments feature:
- **Partial Observability**: Each agent (unit) observes only nearby allies and enemies within its sight range
- **Heterogeneous Agents**: Different unit types (Marines, Zealots, Stalkers) with varying capabilities
- **Micromanagement Challenges**: Requires fine-grained control and coordination
- **Asymmetric Scenarios**: Agents often face numerically superior or compositionally different enemies

**Sources**: [2.MAPPO_SMAC/README.md:1-29](), [3.QMIX_VDN_SMAC/README.md:1-31]()

## Maps Used in This Repository

The repository tests algorithms on three standard SMAC maps, each presenting different coordination challenges:

### Map Details

| Map Name | env_index | Ally Units | Enemy Units | Difficulty | Key Challenge |
|----------|-----------|------------|-------------|------------|---------------|
| **3m** | 0 | 3 Marines | 3 Marines | Easy | Basic coordination in symmetric scenario |
| **8m** | 1 | 8 Marines | 8 Marines | Medium | Scaling to larger team sizes |
| **2s_3z** | 2 | 2 Stalkers + 3 Zealots | 2 Stalkers + 3 Zealots | Hard | Heterogeneous unit coordination |

### Map Selection Diagram

```mermaid
graph TB
    subgraph "Map Configuration"
        EnvIndex["env_index parameter"]
        
        Map3m["env_index = 0<br/>Map: '3m'<br/>3 Marines vs 3 Marines"]
        Map8m["env_index = 1<br/>Map: '8m'<br/>8 Marines vs 8 Marines"]
        Map2s3z["env_index = 2<br/>Map: '2s_3z'<br/>2 Stalkers + 3 Zealots vs same"]
        
        EnvIndex --> Map3m
        EnvIndex --> Map8m
        EnvIndex --> Map2s3z
    end
    
    subgraph "Implementations Using Maps"
        MAPPO_SMAC["2.MAPPO_SMAC/<br/>MAPPO_SMAC_main.py"]
        QMIX_SMAC["3.QMIX_VDN_SMAC/<br/>QMIX_SMAC_main.py"]
        
        Map3m --> MAPPO_SMAC
        Map8m --> MAPPO_SMAC
        Map2s3z --> MAPPO_SMAC
        
        Map3m --> QMIX_SMAC
        Map8m --> QMIX_SMAC
        Map2s3z --> QMIX_SMAC
    end
```

**Sources**: [2.MAPPO_SMAC/README.md:8-12](), [3.QMIX_VDN_SMAC/README.md:9-13]()

### Map Characteristics

#### 3m (3 Marines)
- **Difficulty**: Easy
- **Homogeneous Units**: All units are Marines with identical capabilities
- **Skill Required**: Basic focus fire and positioning
- **Training Time**: Fastest convergence

#### 8m (8 Marines)
- **Difficulty**: Medium
- **Homogeneous Units**: All units are Marines
- **Skill Required**: Scaling coordination to larger groups
- **Challenge**: Credit assignment becomes more difficult with more agents

#### 2s_3z (2 Stalkers + 3 Zealots)
- **Difficulty**: Hard
- **Heterogeneous Units**: Mix of ranged (Stalkers) and melee (Zealots) units
- **Skill Required**: Coordinated attack with different unit types
- **Challenge**: Different movement speeds, attack ranges, and health pools
- **Strategy**: Stalkers provide ranged support while Zealots engage in close combat

**Sources**: [2.MAPPO_SMAC/README.md:8-12](), [3.QMIX_VDN_SMAC/README.md:9-13]()

## SMAC Environment Structure

The following diagram illustrates the internal structure of SMAC and how agents interact with the environment:

```mermaid
graph TB
    subgraph "SMAC Environment Interface"
        SMACEnv["SMAC Environment<br/>StarCraftCapabilityEnvWrapper"]
        
        subgraph "Per-Agent Information"
            Obs["Observations<br/>- Local agent view<br/>- Nearby allies/enemies<br/>- Agent's own features"]
            AvailActions["Available Actions<br/>- move[direction]<br/>- attack[target]<br/>- stop<br/>- no-op"]
        end
        
        subgraph "Global Information"
            State["Global State<br/>- All unit positions<br/>- All unit health<br/>- Complete battlefield view"]
            Reward["Team Reward<br/>- Damage dealt<br/>- Win/loss bonus"]
        end
        
        subgraph "Episode Control"
            Reset["reset()<br/>Returns: initial observations"]
            Step["step(actions)<br/>Returns: obs, state, reward, done, info"]
            GetState["get_state()<br/>Returns: global state"]
            GetObs["get_obs()<br/>Returns: list of agent observations"]
            GetAvail["get_avail_actions()<br/>Returns: list of available action masks"]
        end
    end
    
    subgraph "Algorithm Integration"
        MAPPO["MAPPO Runner<br/>2.MAPPO_SMAC/runner.py"]
        QMIX["QMIX/VDN Agent<br/>3.QMIX_VDN_SMAC/qmix.py"]
        
        MAPPO --> Reset
        MAPPO --> Step
        MAPPO --> GetState
        MAPPO --> GetObs
        MAPPO --> GetAvail
        
        QMIX --> Reset
        QMIX --> Step
        QMIX --> GetState
        QMIX --> GetObs
        QMIX --> GetAvail
    end
    
    Reset --> Obs
    Step --> Obs
    Step --> State
    Step --> Reward
    GetState --> State
    GetObs --> Obs
    GetAvail --> AvailActions
```

**Sources**: [2.MAPPO_SMAC/README.md:1-29](), [3.QMIX_VDN_SMAC/README.md:1-31]()

## Action Space Structure

SMAC provides a discrete action space with the following structure:

| Action Type | Description | Number of Actions |
|------------|-------------|-------------------|
| **no-op** | Do nothing | 1 |
| **stop** | Stop current action | 1 |
| **move** | Move in specified direction | 4 (north, south, east, west) |
| **attack** | Attack specific enemy unit | Variable (number of enemy units) |

The total action space size varies per scenario based on the number of enemy units. For example:
- In **3m**: ~9 actions per agent (no-op + stop + 4 moves + 3 attack targets)
- In **8m**: ~14 actions per agent (no-op + stop + 4 moves + 8 attack targets)

### Available Actions Masking

SMAC implements action masking to prevent invalid actions:
- Agents cannot attack enemies outside their range
- Dead agents have no available actions
- Movement may be restricted based on terrain

**Sources**: [2.MAPPO_SMAC/README.md:1-29](), [3.QMIX_VDN_SMAC/README.md:1-31]()

## Observation Space Structure

Each agent receives a partial observation vector containing:

### Observation Components

| Component | Description | Dimension |
|-----------|-------------|-----------|
| **Agent Features** | Own health, position, weapon cooldown | ~5-8 values |
| **Ally Features** | Relative position, health, type (if heterogeneous) | ~4-6 values per visible ally |
| **Enemy Features** | Relative position, health, type (if heterogeneous) | ~4-6 values per visible enemy |
| **Terrain Features** | Nearby terrain information | Variable |

The observation vector is **agent-specific** and reflects only what that agent can perceive within its sight range. This creates a **partially observable** environment where coordination requires implicit communication through actions.

**Sources**: [2.MAPPO_SMAC/README.md:1-29](), [3.QMIX_VDN_SMAC/README.md:1-31]()

## Integration in the Codebase

The following diagram shows how SMAC is integrated into the two algorithm implementations in this repository:

```mermaid
graph TB
    subgraph "SMAC Environment"
        SMACPackage["SMAC Package<br/>from smac.env import StarCraft2Env"]
    end
    
    subgraph "2.MAPPO_SMAC Implementation"
        MAPPO_Main["MAPPO_SMAC_main.py<br/>- Sets env_index<br/>- Creates environment<br/>- Initializes Runner"]
        MAPPO_Runner["runner.py<br/>- run() method<br/>- Collects episodes<br/>- Trains MAPPO agent"]
        MAPPO_Agent["normalization.py, ppo.py<br/>- MAPPO agent logic<br/>- Uses global state for critic"]
        
        MAPPO_Main --> MAPPO_Runner
        MAPPO_Runner --> MAPPO_Agent
    end
    
    subgraph "3.QMIX_VDN_SMAC Implementation"
        QMIX_Main["QMIX_SMAC_main.py<br/>- Sets env_index<br/>- Sets algorithm: QMIX or VDN<br/>- Initializes runner"]
        QMIX_Runner["runner.py<br/>- run() method<br/>- Collects transitions<br/>- Trains QMIX/VDN"]
        QMIX_Agent["qmix.py, vdn.py<br/>- Value decomposition logic<br/>- Mixing network"]
        
        QMIX_Main --> QMIX_Runner
        QMIX_Runner --> QMIX_Agent
    end
    
    SMACPackage --> MAPPO_Runner
    SMACPackage --> QMIX_Runner
    
    EnvIndexParam["env_index parameter<br/>0: '3m'<br/>1: '8m'<br/>2: '2s_3z'"]
    
    EnvIndexParam --> MAPPO_Main
    EnvIndexParam --> QMIX_Main
```

**Sources**: [2.MAPPO_SMAC/README.md:5-12](), [3.QMIX_VDN_SMAC/README.md:4-13]()

## Algorithms Using SMAC

Two sets of algorithms in this repository are designed for SMAC:

### MAPPO for SMAC

Located in [2.MAPPO_SMAC/]():
- **Algorithm Type**: On-policy, policy gradient
- **Key Feature**: Uses global state for centralized critic during training
- **Execution**: Decentralized actors at execution time
- **Main Entry Point**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py]()
- **Documentation**: See [MAPPO-SMAC Implementation](#4.2)

### QMIX/VDN for SMAC

Located in [3.QMIX_VDN_SMAC/]():
- **Algorithm Type**: Off-policy, value decomposition
- **Key Feature**: Decomposes team Q-function into agent Q-functions
- **Mixing**: QMIX uses monotonic mixing network; VDN uses simple summation
- **Main Entry Point**: [3.QMIX_VDN_SMAC/QMIX_SMAC_main.py]()
- **Documentation**: See [QMIX and VDN: Value Decomposition Methods](#6)

**Sources**: [2.MAPPO_SMAC/README.md:1-29](), [3.QMIX_VDN_SMAC/README.md:1-31]()

## Training Considerations

### Episode Structure

SMAC episodes have the following structure:
1. **Initialization**: All units spawn at starting positions
2. **Combat Phase**: Agents control units until termination
3. **Termination Conditions**:
   - **Win**: All enemy units eliminated
   - **Loss**: All allied units eliminated
   - **Timeout**: Maximum time steps reached (varies by map)

### Reward Structure

SMAC provides a **sparse reward signal**:
- **Damage Reward**: Small reward for dealing damage to enemies
- **Win Bonus**: Large positive reward (+20 or similar) for winning
- **Loss Penalty**: Episode ends with 0 cumulative reward for losing
- **Shared Reward**: All agents receive the same team reward

This sparse reward structure makes SMAC particularly challenging, as agents must learn long-term coordination strategies.

### Evaluation Metrics

The primary metric for SMAC is **win rate**:
- Percentage of episodes won out of total episodes
- Typically evaluated over 32 episodes after training
- Reported in training curves as "win_rate" or "battle_won_mean"

**Sources**: [2.MAPPO_SMAC/README.md:22-23](), [3.QMIX_VDN_SMAC/README.md:23-24]()

## Dependencies and Requirements

To use SMAC in this repository, the following dependencies are required:

| Dependency | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.7.9 | Runtime environment |
| **NumPy** | 1.19.4 | Numerical operations |
| **PyTorch** | 1.12.0 | Neural network framework |
| **TensorBoard** | 0.6.0 | Training visualization |
| **SMAC** | Latest | StarCraft II environment wrapper |

Additionally, SMAC requires:
- **StarCraft II**: The actual game client (can be headless for training)
- **SC2 Maps**: SMAC automatically downloads required maps on first use

Installation of SMAC:
```bash
pip install git+https://github.com/oxwhirl/smac.git
```

**Sources**: [2.MAPPO_SMAC/README.md:14-19](), [3.QMIX_VDN_SMAC/README.md:15-20]()

## SMAC vs MPE Comparison

The following table compares SMAC with the other environment used in this repository:

| Aspect | SMAC | MPE |
|--------|------|-----|
| **Action Space** | Discrete only | Both discrete and continuous |
| **Observation** | Partial observability | Full observability (in most scenarios) |
| **Complexity** | High (real-time strategy) | Low to medium (particle physics) |
| **Unit Types** | Heterogeneous possible | Typically homogeneous |
| **State Size** | Large (many unit features) | Small (particle positions/velocities) |
| **Reward** | Very sparse | Can be shaped |
| **Realism** | Based on real game | Abstract physics simulation |
| **Algorithms Used** | MAPPO, QMIX, VDN | MAPPO, MADDPG, MATD3 |

For MPE details, see [MPE: Multi-Agent Particle Environment](#3.1).

**Sources**: [2.MAPPO_SMAC/README.md:1-29](), [3.QMIX_VDN_SMAC/README.md:1-31]()

## References

The SMAC environment is based on the following work:

- Samvelyan, M., Rashid, T., De Witt, C. S., Farquhar, G., Nardelli, N., Rudner, T. G., ... & Whiteson, S. (2019). The StarCraft Multi-Agent Challenge. arXiv preprint arXiv:1902.04043.
- Official Repository: [https://github.com/oxwhirl/smac](https://github.com/oxwhirl/smac)

Implementation references used in this repository:
- EPyMARL: [https://github.com/uoe-agents/epymarl](https://github.com/uoe-agents/epymarl)
- StarCraft MARL: [https://github.com/starry-sky6688/StarCraft](https://github.com/starry-sky6688/StarCraft)

**Sources**: [2.MAPPO_SMAC/README.md:25-28](), [3.QMIX_VDN_SMAC/README.md:26-30]()

---

# Page: MPE Environment Modifications

# MPE Environment Modifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MPE environment modification.png](MPE environment modification.png)
- [MPE make_env modification.png](MPE make_env modification.png)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the modifications made to the Multi-Agent Particle Environment (MPE) to enable support for both discrete and continuous action spaces through a single `discrete` boolean parameter. These modifications are critical to the repository's architecture, allowing different algorithm families to operate within the same environment framework. For information about the MPE environment itself and its scenarios, see [MPE: Multi-Agent Particle Environment](#3.1). For details on algorithms that use discrete actions, see [MAPPO](#4). For algorithms using continuous actions, see [MADDPG and MATD3](#5).

**Sources:** [README.md:26-37]()

---

## Motivation for Modification

The original MPE environment from OpenAI's multiagent-particle-envs repository was designed primarily for continuous action spaces. However, this repository implements multiple MARL algorithm families that require different action space types:

| Algorithm Family | Action Space Required | Implementation Directory |
|-----------------|----------------------|-------------------------|
| MAPPO | Discrete | `1.MAPPO_MPE/` |
| MADDPG | Continuous | `4.MADDPG_MATD3_MPE/` |
| MATD3 | Continuous | `4.MADDPG_MATD3_MPE/` |

Without modification, implementing these diverse algorithms would require maintaining separate environment codebases or duplicating scenario definitions. The `discrete` parameter modification provides a unified interface that eliminates this duplication.

**Sources:** [README.md:26-37]()

---

## Modified Files Overview

The modification affects two core files in the MPE source code:

```mermaid
graph TB
    subgraph "Original MPE Repository"
        OrigRepo["openai/multiagent-particle-envs"]
    end
    
    subgraph "Modified Files"
        MakeEnv["make_env.py<br/>Environment Factory"]
        EnvFile["environment.py<br/>Core Environment Class"]
    end
    
    subgraph "Key Addition"
        DiscreteParam["discrete: bool parameter<br/>Controls action space type"]
    end
    
    OrigRepo -->|"Modified in fork"| MakeEnv
    OrigRepo -->|"Modified in fork"| EnvFile
    DiscreteParam -->|"Added to"| MakeEnv
    DiscreteParam -->|"Added to"| EnvFile
    
    MakeEnv -->|"Instantiates"| EnvFile
```

**Diagram: Modified MPE File Structure**

### 1. make_env.py

The `make_env()` function serves as the environment factory. The modification adds a `discrete` boolean argument to its signature, which is then propagated to the environment instantiation.

```python
# Modified signature (conceptual)
def make_env(scenario_name, discrete=False, ...):
    # Creates environment with specified action space type
    pass
```

**Sources:** [README.md:28-30]()

### 2. environment.py

The core `MultiAgentEnv` class (or similar) was modified to accept the `discrete` parameter in its constructor and use it to configure the action space type for all agents.

**Sources:** [README.md:31-33]()

---

## The discrete Parameter Mechanism

The `discrete` parameter controls how action spaces are configured for each agent in the environment:

```mermaid
graph LR
    Input["make_env call"]
    
    subgraph "Parameter Value"
        True["discrete=True"]
        False["discrete=False"]
    end
    
    subgraph "Action Space Configuration"
        DiscreteSpace["Discrete Action Space<br/>gym.spaces.Discrete(n)"]
        ContinuousSpace["Continuous Action Space<br/>gym.spaces.Box(...)"]
    end
    
    subgraph "Agent Behavior"
        DiscreteAgent["Agent selects integer index<br/>Range: [0, n-1]"]
        ContinuousAgent["Agent outputs real values<br/>Bounded by Box limits"]
    end
    
    Input --> True
    Input --> False
    True --> DiscreteSpace
    False --> ContinuousSpace
    DiscreteSpace --> DiscreteAgent
    ContinuousSpace --> ContinuousAgent
```

**Diagram: Action Space Selection Flow**

| Parameter Value | Action Space Type | Typical Dimensions | Usage |
|----------------|-------------------|-------------------|-------|
| `discrete=True` | `gym.spaces.Discrete` | 5 actions (e.g., no-op, left, right, up, down) | Policy gradient methods (MAPPO) |
| `discrete=False` | `gym.spaces.Box` | 2-5 continuous dimensions | Deterministic policy gradient (MADDPG/MATD3) |

**Sources:** [README.md:34-36]()

---

## Usage Patterns by Algorithm

Different algorithm implementations use the modified environment with different parameter values:

```mermaid
graph TB
    subgraph "Environment Factory"
        MakeEnvFunc["make_env(scenario_name, discrete)"]
    end
    
    subgraph "MAPPO_MPE Usage"
        MAPPOCall["env = make_env(scenario_name, discrete=True)"]
        MAPPOEnv["Discrete Action Environment"]
        MAPPOAlg["MAPPO Algorithm<br/>Actor outputs categorical distribution"]
    end
    
    subgraph "MADDPG_MATD3_MPE Usage"
        MADDPGCall["env = make_env(scenario_name, discrete=False)"]
        MADDPGEnv["Continuous Action Environment"]
        MADDPGAlg["MADDPG/MATD3 Algorithms<br/>Actor outputs bounded continuous values"]
    end
    
    MakeEnvFunc --> MAPPOCall
    MakeEnvFunc --> MADDPGCall
    
    MAPPOCall --> MAPPOEnv
    MAPPOEnv --> MAPPOAlg
    
    MADDPGCall --> MADDPGEnv
    MADDPGEnv --> MADDPGAlg
```

**Diagram: Algorithm-Specific Environment Instantiation**

### MAPPO with Discrete Actions

In the MAPPO implementations, environments are created with `discrete=True`:

```python
# Conceptual usage in MAPPO_MPE_main.py
env = make_env(scenario_name='simple_spread', discrete=True)
# env.action_space[i] is now gym.spaces.Discrete for each agent i
```

This allows the MAPPO actor network to output a categorical probability distribution over discrete actions, suitable for policy gradient methods.

**Sources:** [README.md:35]()

### MADDPG/MATD3 with Continuous Actions

In the MADDPG and MATD3 implementations, environments are created with `discrete=False`:

```python
# Conceptual usage in MADDPG_MATD3_main.py
env = make_env(scenario_name='simple_spread', discrete=False)
# env.action_space[i] is now gym.spaces.Box for each agent i
```

This allows the deterministic actor networks to output continuous action values, which are then clipped and potentially perturbed with exploration noise.

**Sources:** [README.md:36]()

---

## Implementation Details

### Action Space Construction

The modification likely follows this pattern within the environment initialization:

```mermaid
flowchart TD
    Start["Environment.__init__(discrete)"]
    CheckDiscrete{"discrete == True?"}
    
    CreateDiscrete["For each agent:<br/>action_space = gym.spaces.Discrete(n_actions)"]
    CreateContinuous["For each agent:<br/>action_space = gym.spaces.Box(low, high, shape)"]
    
    StoreSpaces["Store action_space list"]
    Complete["Environment ready"]
    
    Start --> CheckDiscrete
    CheckDiscrete -->|"Yes"| CreateDiscrete
    CheckDiscrete -->|"No"| CreateContinuous
    CreateDiscrete --> StoreSpaces
    CreateContinuous --> StoreSpaces
    StoreSpaces --> Complete
```

**Diagram: Action Space Initialization Logic**

### Compatibility with Gym Interface

The modification maintains full compatibility with the OpenAI Gym interface:

| Gym Method | Behavior | Discrete Mode | Continuous Mode |
|-----------|----------|---------------|-----------------|
| `env.reset()` | Initialize episode | Returns observations (unchanged) | Returns observations (unchanged) |
| `env.step(actions)` | Execute actions | Expects list of integers | Expects list of numpy arrays |
| `env.action_space` | Action space definition | List of `Discrete` spaces | List of `Box` spaces |
| `env.observation_space` | Observation space | Unchanged | Unchanged |

**Sources:** [README.md:26-37]()

---

## Integration with Repository Algorithms

The following table shows how the modification enables the repository's multi-algorithm architecture:

```mermaid
graph TB
    subgraph "Modified MPE Environment"
        MPECore["MPE Core<br/>with discrete parameter"]
    end
    
    subgraph "Discrete Action Algorithms"
        MAPPO["1.MAPPO_MPE/<br/>discrete=True"]
    end
    
    subgraph "Continuous Action Algorithms"
        MADDPG["4.MADDPG_MATD3_MPE/<br/>maddpg.py<br/>discrete=False"]
        MATD3["4.MADDPG_MATD3_MPE/<br/>matd3.py<br/>discrete=False"]
    end
    
    subgraph "Common Scenarios"
        SimpleSpread["simple_spread"]
        SimpleSpeaker["simple_speaker_listener"]
    end
    
    MPECore -->|"discrete=True"| MAPPO
    MPECore -->|"discrete=False"| MADDPG
    MPECore -->|"discrete=False"| MATD3
    
    SimpleSpread --> MPECore
    SimpleSpeaker --> MPECore
```

**Diagram: Environment Modification Enabling Multi-Algorithm Support**

This architectural decision allows:

1. **Code Reuse**: The same scenario definitions (e.g., `simple_spread`, `simple_speaker_listener`) work with both discrete and continuous action algorithms
2. **Fair Comparison**: Algorithms can be compared on identical tasks, differing only in action space discretization
3. **Minimal Maintenance**: Changes to scenario logic automatically propagate to all algorithms using that scenario

**Sources:** [README.md:14-24](), [README.md:26-37]()

---

## Environment Creation Examples

### Basic Usage Pattern

```python
# For discrete action space (MAPPO)
env_discrete = make_env(scenario_name='simple_spread', discrete=True)

# For continuous action space (MADDPG/MATD3)
env_continuous = make_env(scenario_name='simple_spread', discrete=False)
```

### Verification of Action Spaces

After creation, the action space type can be verified:

```python
# Discrete mode
assert isinstance(env_discrete.action_space[0], gym.spaces.Discrete)

# Continuous mode  
assert isinstance(env_continuous.action_space[0], gym.spaces.Box)
```

**Sources:** [README.md:34-36]()

---

## Relationship to Original MPE

The modifications are based on the original OpenAI MPE repository:

| Aspect | Original MPE | Modified MPE (This Repository) |
|--------|-------------|-------------------------------|
| Repository | `openai/multiagent-particle-envs` | Local fork with modifications |
| Action Space | Primarily continuous | Configurable (discrete or continuous) |
| `make_env()` signature | No `discrete` parameter | Includes `discrete` boolean parameter |
| `environment.py` | Single action space type | Conditional action space creation |
| Gym compatibility | Yes | Yes (maintained) |

**Sources:** [README.md:27]()

---

## Summary

The MPE environment modification is a lightweight but essential architectural feature that enables this repository to demonstrate multiple MARL algorithm families within a unified environment framework. By adding a single `discrete` boolean parameter to `make_env.py` and `environment.py`, the modification allows:

- **MAPPO** (`1.MAPPO_MPE/`) to use discrete action spaces with `discrete=True`
- **MADDPG and MATD3** (`4.MADDPG_MATD3_MPE/`) to use continuous action spaces with `discrete=False`
- Fair comparison between algorithms on identical scenarios
- Minimal code duplication across implementations

This design exemplifies a practical approach to supporting heterogeneous algorithm requirements while maintaining a single source of truth for environment definitions.

**Sources:** [README.md:26-37]()

---

# Page: MAPPO: Multi-Agent Proximal Policy Optimization

# MAPPO: Multi-Agent Proximal Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/README.md](1.MAPPO_MPE/README.md)
- [2.MAPPO_SMAC/README.md](2.MAPPO_SMAC/README.md)

</details>



## Purpose and Scope

This page provides an overview of the Multi-Agent Proximal Policy Optimization (MAPPO) algorithm as implemented in this repository. MAPPO is an on-policy, policy gradient method that extends the single-agent Proximal Policy Optimization (PPO) algorithm to multi-agent settings using a Centralized Training with Decentralized Execution (CTDE) paradigm.

This document covers the theoretical foundations, architectural design, and key characteristics of MAPPO. For detailed implementation information, see:
- **MAPPO-MPE Implementation**: [4.1](#4.1) - Implementation details for the Multi-Agent Particle Environment
- **MAPPO-SMAC Implementation**: [4.2](#4.2) - Implementation details for StarCraft Multi-Agent Challenge

For information about the environments used, see [MPE](#3.1) and [SMAC](#3.2). For comparisons with other algorithms, see [MADDPG/MATD3](#5) and [QMIX/VDN](#6).

**Sources:** cluster-README.md, cluster-1.MAPPO_MPE/README.md, cluster-2.MAPPO_SMAC/README.md

## Algorithm Overview

MAPPO (Multi-Agent Proximal Policy Optimization) is a cooperative multi-agent reinforcement learning algorithm that adapts the highly successful single-agent PPO algorithm to multi-agent scenarios. The algorithm maintains the stability and sample efficiency of PPO while addressing the challenges of coordinated multi-agent learning.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Learning Paradigm** | On-policy learning with episode-based training |
| **Action Space** | Discrete actions only |
| **Training Approach** | Centralized Training, Decentralized Execution (CTDE) |
| **Policy Type** | Stochastic policies with categorical distributions |
| **Update Method** | Clipped surrogate objective with multiple epochs |
| **Value Estimation** | Generalized Advantage Estimation (GAE) |
| **Network Architecture** | Individual actors per agent, centralized critic |

### Theoretical Foundation

MAPPO extends PPO's clipped surrogate objective to multi-agent settings. The algorithm uses a centralized value function during training that can access global state information, while maintaining decentralized actor networks that only use local observations during execution. This design enables:

1. **Stable Learning**: PPO's clipped objective prevents destructively large policy updates
2. **Coordination**: Centralized critic learns the value of joint actions
3. **Scalability**: Decentralized execution allows deployment without communication overhead
4. **Sample Efficiency**: On-policy learning with GAE for variance reduction

**Sources:** cluster-README.md, cluster-1.MAPPO_MPE/README.md, cluster-2.MAPPO_SMAC/README.md

## Repository Structure

MAPPO is implemented in two separate directories within the repository, each targeting a different environment with specific adaptations.

```mermaid
graph TB
    subgraph "MARL-code-pytorch Repository"
        Root["Repository Root"]
        
        subgraph "1.MAPPO_MPE"
            MPE_README["README.md"]
            MPE_Main["MAPPO_MPE_main.py"]
            MPE_Runner["runner_mappo_mpe.py"]
            MPE_Agent["mappo_agent_mpe.py"]
            MPE_Network["network.py"]
            MPE_Buffer["replay_buffer.py"]
            MPE_Norm["normalization.py"]
        end
        
        subgraph "2.MAPPO_SMAC"
            SMAC_README["README.md"]
            SMAC_Main["MAPPO_SMAC_main.py"]
            SMAC_Runner["runner_mappo_smac.py"]
            SMAC_Agent["mappo_agent_smac.py"]
            SMAC_Network["network.py"]
            SMAC_Buffer["replay_buffer.py"]
            SMAC_Norm["normalization.py"]
        end
        
        Root --> MPE_README
        Root --> SMAC_README
        
        MPE_Main --> MPE_Runner
        MPE_Runner --> MPE_Agent
        MPE_Agent --> MPE_Network
        MPE_Runner --> MPE_Buffer
        MPE_Agent --> MPE_Norm
        
        SMAC_Main --> SMAC_Runner
        SMAC_Runner --> SMAC_Agent
        SMAC_Agent --> SMAC_Network
        SMAC_Runner --> SMAC_Buffer
        SMAC_Agent --> SMAC_Norm
    end
    
    subgraph "Environments"
        MPE_Env["MPE Environment<br/>discrete=True<br/>simple_spread"]
        SMAC_Env["SMAC Environment<br/>3m, 8m, 2s_3z"]
    end
    
    MPE_Runner --> MPE_Env
    SMAC_Runner --> SMAC_Env
```

**Diagram 1: MAPPO Implementation Structure**

Both implementations share a common architectural pattern with environment-specific adaptations:
- **Main script**: Entry point for training execution
- **Runner**: Orchestrates episode collection and training loops
- **Agent**: Implements MAPPO algorithm logic and network updates
- **Network**: Defines actor and critic neural network architectures
- **Buffer**: Stores episode data for on-policy training
- **Normalization**: Provides observation and value normalization utilities

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Centralized Training, Decentralized Execution Architecture

MAPPO implements the CTDE paradigm through a specific actor-critic architecture where training leverages global information while execution remains decentralized.

```mermaid
graph TB
    subgraph "Training Phase - Centralized"
        GlobalState["Global State<br/>(all observations)"]
        
        subgraph "Individual Actors"
            Actor1["Actor 1<br/>Local Obs → Action"]
            Actor2["Actor 2<br/>Local Obs → Action"]
            ActorN["Actor N<br/>Local Obs → Action"]
        end
        
        CentralizedCritic["Centralized Critic<br/>Global State → Value"]
        
        GlobalState --> CentralizedCritic
        Actor1 -.->|action_log_probs| CentralizedCritic
        Actor2 -.->|action_log_probs| CentralizedCritic
        ActorN -.->|action_log_probs| CentralizedCritic
    end
    
    subgraph "Execution Phase - Decentralized"
        subgraph "Deployed Actors"
            ExecActor1["Actor 1<br/>Local Obs Only"]
            ExecActor2["Actor 2<br/>Local Obs Only"]
            ExecActorN["Actor N<br/>Local Obs Only"]
        end
        
        Env["Environment"]
        
        Env -->|local_obs_1| ExecActor1
        Env -->|local_obs_2| ExecActor2
        Env -->|local_obs_n| ExecActorN
        
        ExecActor1 -->|action_1| Env
        ExecActor2 -->|action_2| Env
        ExecActorN -->|action_n| Env
    end
    
    CentralizedCritic -.->|trains| Actor1
    CentralizedCritic -.->|trains| Actor2
    CentralizedCritic -.->|trains| ActorN
    
    Actor1 -.->|deployed as| ExecActor1
    Actor2 -.->|deployed as| ExecActor2
    ActorN -.->|deployed as| ExecActorN
```

**Diagram 2: CTDE Architecture in MAPPO**

### Centralized Critic

The centralized critic receives the **global state** (concatenation of all agent observations) and produces a single value estimate. This allows the critic to:
- Evaluate the quality of joint actions
- Learn coordinated behavior patterns
- Provide richer training signals to individual actors

### Decentralized Actors

Each agent maintains its own actor network that:
- Takes only **local observations** as input
- Outputs action probabilities (categorical distribution for discrete actions)
- Operates independently during execution without requiring communication

This separation ensures that policies can be deployed in scenarios where agents cannot share observations in real-time.

**Sources:** cluster-README.md, [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Training Process

MAPPO follows an on-policy training procedure that collects complete episodes before performing policy updates. The training process differs from off-policy methods in its batch-based learning approach.

```mermaid
graph TB
    Init["Initialize<br/>- Seed random generators<br/>- Create environment<br/>- Initialize agent networks<br/>- Setup normalization"]
    
    CollectEpisodes["Collect Episodes<br/>- Run agents in environment<br/>- Store transitions in buffer<br/>- Complete full episodes"]
    
    CheckBatch{"Collected<br/>batch_size<br/>episodes?"}
    
    ComputeAdvantages["Compute Advantages<br/>- Calculate returns<br/>- Apply GAE<br/>- Normalize advantages"]
    
    UpdateNetworks["Update Networks<br/>- Multiple training epochs<br/>- Mini-batch sampling<br/>- PPO clipped objective<br/>- Value function loss"]
    
    ClearBuffer["Clear Buffer<br/>(on-policy requirement)"]
    
    Evaluate{"Time to<br/>evaluate?"}
    
    EvalPhase["Evaluation<br/>- Run without exploration<br/>- Calculate win rate/rewards<br/>- Save models"]
    
    CheckDone{"Training<br/>complete?"}
    
    End["Save final model<br/>Close environment"]
    
    Init --> CollectEpisodes
    CollectEpisodes --> CheckBatch
    CheckBatch -->|No| CollectEpisodes
    CheckBatch -->|Yes| ComputeAdvantages
    ComputeAdvantages --> UpdateNetworks
    UpdateNetworks --> ClearBuffer
    ClearBuffer --> Evaluate
    Evaluate -->|Yes| EvalPhase
    Evaluate -->|No| CheckDone
    EvalPhase --> CheckDone
    CheckDone -->|No| CollectEpisodes
    CheckDone -->|Yes| End
```

**Diagram 3: MAPPO Training Loop**

### Key Training Features

**Episode-Based Collection**: Unlike off-policy methods that use replay buffers with random sampling, MAPPO collects `batch_size` complete episodes before each training phase. This ensures that all data used for updates comes from the current policy, satisfying the on-policy requirement.

**Generalized Advantage Estimation (GAE)**: MAPPO computes advantages using GAE, which provides a bias-variance tradeoff controlled by the λ parameter. This improves training stability and sample efficiency.

**Multiple Epochs**: After collecting a batch of episodes, MAPPO performs multiple passes (epochs) over the data, updating the policy and value function with mini-batches. The clipped surrogate objective prevents destructively large updates.

**On-Policy Constraint**: After training on a batch of episodes, the buffer is cleared since the data is no longer valid for the updated policy. This is a fundamental difference from off-policy algorithms like QMIX, VDN, MADDPG, and MATD3.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Implementation Variants

MAPPO is implemented twice in the repository to handle different environment characteristics and requirements.

### MAPPO-MPE Implementation

| Aspect | Details |
|--------|---------|
| **Directory** | `1.MAPPO_MPE/` |
| **Entry Point** | `MAPPO_MPE_main.py` |
| **Environment** | MPE with `discrete=True` parameter |
| **Scenarios** | `simple_spread` (homogeneous agents) |
| **Network Type** | Feed-forward by default, optional RNN support |
| **Agent Homogeneity** | All agents identical (same obs/action dimensions) |

The MPE implementation focuses on simplicity and clarity. Because MPE environments are relatively straightforward, the default configuration uses feed-forward networks without recurrence. However, RNN support is available through the `use_rnn` hyperparameter for users who want to experiment with memory-based policies.

**Key Feature**: The implementation only works with **homogeneous agent settings** where all agents share the same observation and action space dimensions. This simplifies the network architecture and training process.

**Sources:** [1.MAPPO_MPE/README.md]()

### MAPPO-SMAC Implementation

| Aspect | Details |
|--------|---------|
| **Directory** | `2.MAPPO_SMAC/` |
| **Entry Point** | `MAPPO_SMAC_main.py` |
| **Environment** | SMAC (StarCraft II) |
| **Maps** | `3m`, `8m`, `2s_3z` (controlled by `env_index`) |
| **Network Type** | Adapted for SMAC observation structure |
| **Complexity** | Handles partial observability and unit types |

The SMAC implementation handles more complex scenarios including:
- Partially observable environments (fog of war)
- Different unit types with varying capabilities
- Win/loss conditions beyond simple reward accumulation
- More sophisticated state representations

**Environment Selection**: Users can switch between SMAC maps by setting the `env_index` parameter:
- `env_index=0` → `3m` (3 Marines)
- `env_index=1` → `8m` (8 Marines)
- `env_index=2` → `2s_3z` (2 Stalkers + 3 Zealots)

**Sources:** [2.MAPPO_SMAC/README.md]()

## Algorithm Comparison Within Repository

MAPPO's position within the repository's algorithm portfolio highlights its unique characteristics.

```mermaid
graph LR
    subgraph "MAPPO"
        MAPPO_Type["On-Policy<br/>Policy Gradient"]
        MAPPO_Action["Discrete Actions"]
        MAPPO_Env["MPE + SMAC"]
        MAPPO_Arch["Centralized Critic<br/>Individual Actors"]
    end
    
    subgraph "MADDPG/MATD3"
        MADDPG_Type["Off-Policy<br/>Deterministic PG"]
        MADDPG_Action["Continuous Actions"]
        MADDPG_Env["MPE Only"]
        MADDPG_Arch["Centralized Critic<br/>Individual Actors"]
    end
    
    subgraph "QMIX/VDN"
        QMIX_Type["Off-Policy<br/>Value Decomposition"]
        QMIX_Action["Discrete Actions"]
        QMIX_Env["SMAC Only"]
        QMIX_Arch["Q-Value Mixing<br/>or Summation"]
    end
```

**Diagram 4: Algorithm Characteristics Comparison**

### Distinguishing Features

**Versatility**: MAPPO is the **only algorithm in the repository tested on both MPE and SMAC environments**, demonstrating its applicability across different problem domains. This is possible because both implementations use discrete action spaces, which MAPPO naturally supports through categorical distributions.

**Learning Paradigm**: As an on-policy method, MAPPO provides:
- **Advantages**: More stable learning, better final performance in cooperative tasks
- **Trade-offs**: Lower sample efficiency compared to off-policy methods (QMIX, VDN, MADDPG, MATD3)

**Action Space**: MAPPO handles discrete actions, positioning it between:
- **Continuous control methods** (MADDPG, MATD3) - Different action representation
- **Value-based methods** (QMIX, VDN) - Different learning approach but same action space

**Sources:** cluster-README.md, [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Dependencies and Requirements

Both MAPPO implementations share common dependencies reflecting the repository's unified technology stack.

### Core Dependencies

```
python==3.7.9
numpy==1.19.4
pytorch==1.12.0
tensorboard==0.6.0
```

### Environment-Specific Dependencies

**MAPPO-MPE**:
- `gym==0.10.5`
- Modified MPE (Multi-Agent Particle Environment) with `discrete` parameter support

**MAPPO-SMAC**:
- SMAC (StarCraft Multi-Agent Challenge) environment with StarCraft II backend

The PyTorch version (1.12.0) is more recent than some other implementations in the repository, suggesting these are among the more updated implementations. The older Gym version (0.10.5) is required for compatibility with the modified MPE environment.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Key Implementation Features

### Homogeneous Agent Assumption

The MAPPO-MPE implementation explicitly states it **only works in environments where all agents are homogeneous**. This means:
- All agents have identical observation space dimensions
- All agents have identical action space dimensions
- A single actor network architecture can be shared or replicated across agents
- A single critic network can process the global state uniformly

This assumption simplifies implementation but limits applicability to symmetric multi-agent problems like `simple_spread` in MPE.

### Optional RNN Support

Both implementations provide optional Recurrent Neural Network (RNN) support through the `use_rnn` hyperparameter. This feature allows agents to maintain memory of past observations, which can be beneficial for:
- Partially observable environments (like SMAC with fog of war)
- Environments requiring temporal reasoning
- Coordinated behaviors that depend on action history

However, the MPE implementation notes that **RNN usage does not improve performance** in the simpler MPE environment, and feed-forward networks achieve better results. This highlights the importance of matching network architecture to environment complexity.

### Training Stability Features

MAPPO incorporates several mechanisms to ensure stable training:
- **Observation normalization**: Standardizes input ranges
- **Value normalization**: Stabilizes critic training
- **Advantage normalization**: Reduces variance in policy gradients
- **PPO clipping**: Prevents destructively large policy updates

These features are implemented in dedicated normalization utilities referenced in both implementations.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## References and Related Work

The MAPPO implementations are based on the following research and codebases:

1. **Original Paper**: Yu C, Velu A, Vinitsky E, et al. "The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games." arXiv preprint arXiv:2103.01955, 2021.

2. **Official Implementation**: [marlbenchmark/on-policy](https://github.com/marlbenchmark/on-policy)

3. **Reference Implementation**: [EPyMARL](https://github.com/uoe-agents/epymarl)

The implementations in this repository provide simplified, educational versions of MAPPO that maintain the core algorithm while being more accessible for learning and experimentation.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Usage

To train MAPPO, run the respective main script directly:

**For MPE Environment**:
```bash
python 1.MAPPO_MPE/MAPPO_MPE_main.py
```

**For SMAC Environment**:
```bash
python 2.MAPPO_SMAC/MAPPO_SMAC_main.py
```

Both scripts can be executed directly in an IDE or from the command line. Hyperparameters can be modified within the main script files. Training progress is logged to TensorBoard for visualization.

For detailed information about the training loops, agent implementations, and network architectures, refer to the environment-specific implementation pages: [MAPPO-MPE Implementation](#4.1) and [MAPPO-SMAC Implementation](#4.2).

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

---

# Page: MAPPO-MPE Implementation

# MAPPO-MPE Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/MAPPO_MPE_main.py](1.MAPPO_MPE/MAPPO_MPE_main.py)
- [1.MAPPO_MPE/README.md](1.MAPPO_MPE/README.md)

</details>



## Purpose and Scope

This page documents the MAPPO (Multi-Agent Proximal Policy Optimization) implementation specifically designed for the MPE (Multi-Agent Particle Environment) with discrete action spaces. The implementation is located in the `1.MAPPO_MPE/` directory and provides a complete training system for homogeneous multi-agent environments where all agents share identical observation and action space dimensions.

For the general overview of the MAPPO algorithm, see [MAPPO: Multi-Agent Proximal Policy Optimization](#4). For the SMAC-specific implementation, see [MAPPO-SMAC Implementation](#4.2). For details about the MPE environment itself, see [MPE: Multi-Agent Particle Environment](#3.1).

**Sources:** [1.MAPPO_MPE/README.md:1-30](), [1.MAPPO_MPE/MAPPO_MPE_main.py:1-150]()

---

## Architecture Overview

The MAPPO-MPE implementation follows a modular architecture centered around the `Runner_MAPPO_MPE` class, which orchestrates the entire training process. The system integrates environment interaction, data collection, agent training, and evaluation into a unified workflow.

### Component Interaction Diagram

```mermaid
graph TB
    Main["MAPPO_MPE_main.py<br/>Entry Point"]
    
    Runner["Runner_MAPPO_MPE<br/>Training Orchestrator"]
    
    Env["make_env()<br/>discrete=True"]
    MPE["MPE Environment<br/>simple_spread"]
    
    Agent["MAPPO_MPE<br/>Agent Instance"]
    ActorCritic["Actor-Critic Networks<br/>mappo_mpe.py"]
    
    Buffer["ReplayBuffer<br/>Episode Storage"]
    
    Norm["Normalization/RewardScaling<br/>normalization.py"]
    
    TB["TensorBoard<br/>SummaryWriter"]
    
    Main -->|"creates"| Runner
    Runner -->|"initializes"| Env
    Env -->|"returns"| MPE
    Runner -->|"creates"| Agent
    Agent -->|"contains"| ActorCritic
    Runner -->|"creates"| Buffer
    Runner -->|"uses"| Norm
    Runner -->|"logs to"| TB
    
    Runner -->|"reset/step"| MPE
    MPE -->|"obs_n, r_n, done_n"| Runner
    Runner -->|"choose_action"| Agent
    Agent -->|"a_n, a_logprob_n"| Runner
    Runner -->|"store_transition"| Buffer
    Buffer -->|"batch data"| Agent
    Agent -->|"train"| ActorCritic
    
    style Runner fill:#e1f5ff
    style Agent fill:#ffe1e1
    style MPE fill:#fff4e1
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:11-115]()

---

## Runner_MAPPO_MPE Class

The `Runner_MAPPO_MPE` class serves as the main orchestrator for the MAPPO-MPE training system. It manages environment interaction, data collection, training invocation, and evaluation.

### Class Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `env` | MPE Environment | Discrete action MPE instance (e.g., simple_spread) |
| `agent_n` | MAPPO_MPE | Single agent instance managing all homogeneous agents |
| `replay_buffer` | ReplayBuffer | On-policy episode storage |
| `writer` | SummaryWriter | TensorBoard logging |
| `reward_norm` | Normalization | Optional reward normalization |
| `reward_scaling` | RewardScaling | Optional reward scaling |
| `total_steps` | int | Global training step counter |
| `evaluate_rewards` | list | Historical evaluation rewards |

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:11-49]()

### Initialization Process

The `__init__` method [1.MAPPO_MPE/MAPPO_MPE_main.py:12-49]() performs the following setup:

1. **Random Seed Configuration**: Sets NumPy and PyTorch seeds for reproducibility [1.MAPPO_MPE/MAPPO_MPE_main.py:17-19]()

2. **Environment Creation**: Instantiates MPE with `discrete=True` parameter [1.MAPPO_MPE/MAPPO_MPE_main.py:21]()

3. **Dimension Extraction**: Extracts observation and action dimensions for all agents [1.MAPPO_MPE/MAPPO_MPE_main.py:22-28]()
   - `args.N`: Number of agents
   - `args.obs_dim_n`: List of observation dimensions
   - `args.action_dim_n`: List of action dimensions
   - `args.obs_dim`: Single agent's observation dimension (homogeneous)
   - `args.action_dim`: Single agent's action dimension (homogeneous)
   - `args.state_dim`: Global state dimension (sum of all observations)

4. **Agent Instantiation**: Creates a single `MAPPO_MPE` agent instance that handles all agents [1.MAPPO_MPE/MAPPO_MPE_main.py:35]()

5. **Buffer Creation**: Initializes `ReplayBuffer` for storing episode trajectories [1.MAPPO_MPE/MAPPO_MPE_main.py:36]()

6. **Logging Setup**: Configures TensorBoard writer with unique run directory [1.MAPPO_MPE/MAPPO_MPE_main.py:39]()

7. **Reward Processing**: Optionally initializes reward normalization or scaling [1.MAPPO_MPE/MAPPO_MPE_main.py:43-48]()

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:12-49]()

---

## Training Workflow

The training process follows an on-policy paradigm where data is collected in episodes, stored in a buffer, and used for batch training once sufficient episodes are accumulated.

### Main Training Loop

```mermaid
graph TB
    Start["run() method starts"]
    
    CheckSteps{"total_steps < max_train_steps?"}
    
    CheckEval{"Time for evaluation?<br/>total_steps // evaluate_freq"}
    
    Eval["evaluate_policy()<br/>Run evaluate_times episodes<br/>without exploration"]
    
    RunEpisode["run_episode_mpe(evaluate=False)<br/>Collect single episode<br/>Store transitions in buffer"]
    
    IncrementSteps["total_steps += episode_steps"]
    
    CheckBatch{"replay_buffer.episode_num<br/>== batch_size?"}
    
    Train["agent_n.train(replay_buffer)<br/>Perform K_epochs updates<br/>on collected batch"]
    
    ResetBuffer["replay_buffer.reset_buffer()<br/>Clear for next batch"]
    
    FinalEval["Final evaluate_policy()"]
    
    Close["env.close()"]
    
    Start --> CheckSteps
    CheckSteps -->|Yes| CheckEval
    CheckEval -->|Yes| Eval
    CheckEval -->|No| RunEpisode
    Eval --> RunEpisode
    RunEpisode --> IncrementSteps
    IncrementSteps --> CheckBatch
    CheckBatch -->|Yes| Train
    Train --> ResetBuffer
    ResetBuffer --> CheckSteps
    CheckBatch -->|No| CheckSteps
    CheckSteps -->|No| FinalEval
    FinalEval --> Close
    
    style Train fill:#ffe1e1
    style Eval fill:#e1ffe1
```

The `run` method [1.MAPPO_MPE/MAPPO_MPE_main.py:50-65]() implements the complete training loop:

1. **Evaluation Trigger**: Checks if `total_steps // evaluate_freq > evaluate_num` to determine when to evaluate [1.MAPPO_MPE/MAPPO_MPE_main.py:53-55]()

2. **Episode Collection**: Calls `run_episode_mpe(evaluate=False)` to execute one episode and collect data [1.MAPPO_MPE/MAPPO_MPE_main.py:57]()

3. **Step Counter Update**: Increments `total_steps` by the number of steps in the episode [1.MAPPO_MPE/MAPPO_MPE_main.py:58]()

4. **Batch Training Trigger**: When `replay_buffer.episode_num` reaches `batch_size` (default 32 episodes), training is initiated [1.MAPPO_MPE/MAPPO_MPE_main.py:60-62]()

5. **Agent Training**: Calls `agent_n.train(replay_buffer, total_steps)` to perform PPO updates [1.MAPPO_MPE/MAPPO_MPE_main.py:61]()

6. **Buffer Reset**: Clears the replay buffer after training to collect fresh data [1.MAPPO_MPE/MAPPO_MPE_main.py:62]()

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:50-65]()

---

## Episode Execution

The `run_episode_mpe` method [1.MAPPO_MPE/MAPPO_MPE_main.py:81-115]() handles the execution of a single episode in the MPE environment, either for training data collection or policy evaluation.

### Episode Execution Flow

```mermaid
graph TB
    Start["run_episode_mpe(evaluate)"]
    
    Reset["obs_n = env.reset()"]
    
    ResetReward["reward_scaling.reset()<br/>if use_reward_scaling"]
    
    ResetRNN["actor.rnn_hidden = None<br/>critic.rnn_hidden = None<br/>if use_rnn"]
    
    Loop["For each step in episode<br/>episode_limit = 25"]
    
    ChooseAction["a_n, a_logprob_n =<br/>agent_n.choose_action(obs_n, evaluate)"]
    
    GetState["s = np.array(obs_n).flatten()<br/>Concatenate all observations"]
    
    GetValue["v_n = agent_n.get_value(s)<br/>Get state values"]
    
    EnvStep["obs_next_n, r_n, done_n =<br/>env.step(a_n)"]
    
    UpdateReward["episode_reward += r_n[0]"]
    
    CheckEval{"evaluate?"}
    
    ProcessReward["Apply reward_norm or<br/>reward_scaling to r_n"]
    
    StoreTransition["replay_buffer.store_transition(<br/>episode_step, obs_n, s, v_n,<br/>a_n, a_logprob_n, r_n, done_n)"]
    
    UpdateObs["obs_n = obs_next_n"]
    
    CheckDone{"all(done_n)?"}
    
    CheckEvalEnd{"evaluate?"}
    
    StoreLastValue["s = obs_n.flatten()<br/>v_n = agent_n.get_value(s)<br/>replay_buffer.store_last_value()"]
    
    Return["return episode_reward,<br/>episode_step + 1"]
    
    Start --> Reset
    Reset --> ResetReward
    ResetReward --> ResetRNN
    ResetRNN --> Loop
    Loop --> ChooseAction
    ChooseAction --> GetState
    GetState --> GetValue
    GetValue --> EnvStep
    EnvStep --> UpdateReward
    UpdateReward --> CheckEval
    CheckEval -->|No| ProcessReward
    ProcessReward --> StoreTransition
    StoreTransition --> UpdateObs
    CheckEval -->|Yes| UpdateObs
    UpdateObs --> CheckDone
    CheckDone -->|No| Loop
    CheckDone -->|Yes| CheckEvalEnd
    CheckEvalEnd -->|No| StoreLastValue
    StoreLastValue --> Return
    CheckEvalEnd -->|Yes| Return
    
    style ChooseAction fill:#e1f5ff
    style StoreTransition fill:#ffe1e1
```

### Key Operations

**Action Selection** [1.MAPPO_MPE/MAPPO_MPE_main.py:90]():
- Calls `agent_n.choose_action(obs_n, evaluate)`
- Returns actions `a_n` and log probabilities `a_logprob_n` for all agents
- When `evaluate=True`, uses deterministic policy without exploration noise

**State Construction** [1.MAPPO_MPE/MAPPO_MPE_main.py:91]():
- Global state `s` is constructed by flattening and concatenating all agents' observations
- This aligns with the centralized critic architecture used in MAPPO

**Value Function Estimation** [1.MAPPO_MPE/MAPPO_MPE_main.py:92]():
- Calls `agent_n.get_value(s)` to obtain state values for all agents
- These values are used for GAE (Generalized Advantage Estimation) calculation

**Reward Processing** [1.MAPPO_MPE/MAPPO_MPE_main.py:97-100]():
- Only applied during training (`evaluate=False`)
- Options: reward normalization (Trick 3) or reward scaling (Trick 4)

**Transition Storage** [1.MAPPO_MPE/MAPPO_MPE_main.py:103]():
- Stores complete transition: `(obs_n, s, v_n, a_n, a_logprob_n, r_n, done_n)`
- Only occurs during training episodes

**Last Value Storage** [1.MAPPO_MPE/MAPPO_MPE_main.py:109-113]():
- After episode completion, computes final state value for bootstrap calculation
- Necessary for GAE computation at episode boundaries

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:81-115]()

---

## Evaluation System

The evaluation system measures policy performance periodically during training without exploration noise.

### Evaluation Process

The `evaluate_policy` method [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79]() implements the evaluation logic:

1. **Multiple Evaluations**: Runs `evaluate_times` (default 3) episodes with deterministic policy [1.MAPPO_MPE/MAPPO_MPE_main.py:69-71]()

2. **Average Reward Calculation**: Computes mean reward across evaluation episodes [1.MAPPO_MPE/MAPPO_MPE_main.py:73]()

3. **Result Logging**:
   - Appends to `evaluate_rewards` list [1.MAPPO_MPE/MAPPO_MPE_main.py:74]()
   - Prints to console [1.MAPPO_MPE/MAPPO_MPE_main.py:75]()
   - Logs to TensorBoard [1.MAPPO_MPE/MAPPO_MPE_main.py:76]()

4. **Persistence**:
   - Saves rewards to NumPy file: `./data_train/MAPPO_env_{}_number_{}_seed_{}.npy` [1.MAPPO_MPE/MAPPO_MPE_main.py:78]()
   - Saves model checkpoints via `agent_n.save_model()` [1.MAPPO_MPE/MAPPO_MPE_main.py:79]()

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79]()

---

## Configuration and Hyperparameters

The implementation uses an extensive set of hyperparameters configured via command-line arguments. These parameters control training behavior, network architecture, and various PPO tricks.

### Hyperparameter Categories

#### Training Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_train_steps` | 3,000,000 | Total training steps before termination |
| `episode_limit` | 25 | Maximum steps per episode |
| `evaluate_freq` | 5,000 | Frequency of policy evaluation (in steps) |
| `evaluate_times` | 3 | Number of episodes per evaluation |
| `batch_size` | 32 | Number of episodes collected before training |
| `mini_batch_size` | 8 | Number of episodes per mini-batch during training |

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:120-126]()

#### Network Architecture

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `rnn_hidden_dim` | 64 | Hidden layer size for RNN (if used) |
| `mlp_hidden_dim` | 64 | Hidden layer size for MLP networks |
| `use_rnn` | False | Whether to use RNN in actor/critic |
| `use_relu` | False | Use ReLU activation (False uses tanh) |
| `add_agent_id` | False | Append agent ID to observations |

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:127-144]()

#### PPO Algorithm Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `lr` | 0.0005 | Learning rate for Adam optimizer |
| `gamma` | 0.99 | Discount factor for returns |
| `lamda` | 0.95 | GAE lambda parameter |
| `epsilon` | 0.2 | PPO clipping parameter |
| `K_epochs` | 15 | Number of training epochs per batch |
| `entropy_coef` | 0.01 | Entropy bonus coefficient |

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:129-138]()

#### PPO Tricks and Optimizations

The implementation incorporates multiple PPO tricks from the literature:

| Trick | Parameter | Default | Description |
|-------|-----------|---------|-------------|
| Trick 1 | `use_adv_norm` | True | Advantage normalization |
| Trick 3 | `use_reward_norm` | True | Reward normalization |
| Trick 4 | `use_reward_scaling` | False | Reward scaling (not used) |
| Trick 5 | `entropy_coef` | 0.01 | Policy entropy bonus |
| Trick 6 | `use_lr_decay` | True | Learning rate decay |
| Trick 7 | `use_grad_clip` | True | Gradient clipping |
| Trick 8 | `use_orthogonal_init` | True | Orthogonal weight initialization |
| Trick 9 | `set_adam_eps` | True | Adam epsilon = 1e-5 |
| Optional | `use_value_clip` | False | Value function clipping |

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:134-145]()

---

## Key Implementation Characteristics

### Homogeneous Agent Design

The implementation is specifically designed for **homogeneous agent environments** where all agents share identical observation and action space dimensions [1.MAPPO_MPE/README.md:3]().

**Design Implications:**
- Single `MAPPO_MPE` agent instance manages all agents [1.MAPPO_MPE/MAPPO_MPE_main.py:35]()
- Shared actor and critic networks across all agents
- Simplified dimension handling: `args.obs_dim` and `args.action_dim` represent all agents [1.MAPPO_MPE/MAPPO_MPE_main.py:26-27]()

### Discrete Action Space

The implementation uses discrete actions exclusively [1.MAPPO_MPE/MAPPO_MPE_main.py:21]():
- Environment created with `make_env(env_name, discrete=True)`
- Action dimensions obtained via `env.action_space[i].n` [1.MAPPO_MPE/MAPPO_MPE_main.py:24]()
- Compatible with categorical action distributions

### RNN Support

While RNN support is implemented, it is **not used by default** for the MPE environment [1.MAPPO_MPE/README.md:20-21]():

**Rationale:** The MPE environment is relatively simple and fully observable, so RNN does not improve performance according to experimental results.

**Implementation:** When `use_rnn=True` [1.MAPPO_MPE/MAPPO_MPE_main.py:86-88]():
- RNN hidden states are reset at the start of each episode
- Both actor and critic networks include GRU layers
- Hidden states carry temporal information across episode steps

### Global State Construction

The global state is constructed by concatenating all agents' local observations [1.MAPPO_MPE/MAPPO_MPE_main.py:91]():

```python
s = np.array(obs_n).flatten()
```

This simple concatenation is valid for MPE because:
- All agents observe relevant global information
- The environment is cooperative
- Centralized critic uses this global state for value estimation

**Sources:** [1.MAPPO_MPE/README.md:1-30](), [1.MAPPO_MPE/MAPPO_MPE_main.py:21-28,86-91]()

---

## Entry Point and Execution

The main execution entry point is at the bottom of `MAPPO_MPE_main.py` [1.MAPPO_MPE/MAPPO_MPE_main.py:118-149]():

### Execution Flow

```mermaid
graph LR
    Parse["argparse.ArgumentParser<br/>Parse hyperparameters"]
    
    Create["Runner_MAPPO_MPE(args,<br/>env_name='simple_spread',<br/>number=1, seed=0)"]
    
    Run["runner.run()<br/>Start training loop"]
    
    Parse --> Create
    Create --> Run
```

**Default Configuration:**
- Environment: `simple_spread`
- Run number: `1`
- Random seed: `0`

The runner automatically handles:
- Directory creation for saved models and data
- TensorBoard log directory creation
- Periodic evaluation and checkpointing
- Final model saving upon completion

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:118-149]()

---

## Integration with Other Components

The MAPPO-MPE implementation integrates with several supporting modules:

### Component Dependencies

| Module | Class/Function | Purpose |
|--------|----------------|---------|
| `make_env.py` | `make_env()` | Creates MPE environment with discrete actions |
| `mappo_mpe.py` | `MAPPO_MPE` | Agent class containing actor-critic networks |
| `replay_buffer.py` | `ReplayBuffer` | Stores episode trajectories for on-policy training |
| `normalization.py` | `Normalization`, `RewardScaling` | Reward processing tricks |

### Data Flow Between Components

```mermaid
graph TB
    Runner["Runner_MAPPO_MPE"]
    
    Env["make_env()<br/>Returns MPE instance"]
    
    Agent["MAPPO_MPE Agent<br/>actor/critic networks"]
    
    Buffer["ReplayBuffer<br/>Episode storage"]
    
    Norm["Normalization/RewardScaling<br/>Reward processing"]
    
    Runner -->|"creates with discrete=True"| Env
    Runner -->|"instantiates with args"| Agent
    Runner -->|"creates with args"| Buffer
    Runner -->|"optionally creates"| Norm
    
    Env -->|"obs_n, r_n, done_n"| Runner
    Runner -->|"obs_n"| Agent
    Agent -->|"a_n, a_logprob_n"| Runner
    Runner -->|"r_n"| Norm
    Norm -->|"processed r_n"| Runner
    Runner -->|"transitions"| Buffer
    Buffer -->|"batch episodes"| Agent
    Agent -->|"updated networks"| Agent
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:1-9,35-36]()

---

## Training Results and Performance

According to the repository, the implementation achieves successful training on the `simple_spread` scenario [1.MAPPO_MPE/README.md:23-24]().

### Performance Characteristics

- **Environment**: simple_spread scenario in MPE
- **Training Duration**: Up to 3 million steps
- **Evaluation Frequency**: Every 5,000 steps
- **Batch Collection**: 32 episodes per training batch
- **Training Epochs**: 15 PPO update epochs per batch

The training curve demonstrates convergence to high reward values, validating the implementation's correctness and effectiveness for cooperative multi-agent tasks in MPE.

**Sources:** [1.MAPPO_MPE/README.md:23-24](), [1.MAPPO_MPE/MAPPO_MPE_main.py:120-133]()

---

# Page: MAPPO-SMAC Implementation

# MAPPO-SMAC Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2.MAPPO_SMAC/MAPPO_SMAC_main.py](2.MAPPO_SMAC/MAPPO_SMAC_main.py)
- [2.MAPPO_SMAC/README.md](2.MAPPO_SMAC/README.md)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the MAPPO (Multi-Agent Proximal Policy Optimization) implementation for the SMAC (StarCraft Multi-Agent Challenge) environment, located in the `2.MAPPO_SMAC/` directory. This implementation demonstrates MAPPO's application to complex cooperative tasks with partial observability and heterogeneous unit types in StarCraft II scenarios.

For an overview of the MAPPO algorithm and its characteristics, see [MAPPO Overview](#4). For the MAPPO implementation in MPE environments with homogeneous agents, see [MAPPO-MPE Implementation](#4.1). For value decomposition methods also targeting SMAC environments, see [QMIX and VDN](#6).

**Sources**: [2.MAPPO_SMAC/README.md:1-3](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:1-10]()

---

## System Architecture

The MAPPO-SMAC implementation follows a centralized training with decentralized execution (CTDE) paradigm, adapted specifically for the partially observable, cooperative nature of SMAC scenarios. The implementation uses RNN-based policies to handle temporal dependencies and partial observability inherent in StarCraft II combat scenarios.

```mermaid
graph TB
    subgraph "MAPPO_SMAC_main.py"
        Main["main execution<br/>lines 135-169"]
        Runner["Runner_MAPPO_SMAC<br/>lines 11-132"]
        
        Main --> Runner
    end
    
    subgraph "Core Components"
        Agent["MAPPO_SMAC agent<br/>from mappo_smac.py"]
        ReplayBuf["ReplayBuffer<br/>from replay_buffer.py"]
        Norm["Normalization/RewardScaling<br/>from normalization.py"]
    end
    
    subgraph "Environment Interface"
        SMAC["StarCraft2Env<br/>from smac.env"]
        EnvInfo["env.get_env_info()"]
        
        SMAC --> EnvInfo
    end
    
    subgraph "Training Loop Methods"
        RunMethod["run()<br/>lines 50-65"]
        EvalMethod["evaluate_policy()<br/>lines 67-83"]
        EpisodeMethod["run_episode_smac()<br/>lines 85-132"]
        
        RunMethod --> EpisodeMethod
        RunMethod --> EvalMethod
        EvalMethod --> EpisodeMethod
    end
    
    Runner --> Agent
    Runner --> ReplayBuf
    Runner --> Norm
    Runner --> SMAC
    Runner --> RunMethod
    
    subgraph "Logging & Monitoring"
        Writer["SummaryWriter<br/>TensorBoard logging"]
        WinRates["win_rates list<br/>numpy arrays"]
    end
    
    Runner --> Writer
    Runner --> WinRates
```

**Sources**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py:11-169]()

---

## Runner_MAPPO_SMAC Class

The `Runner_MAPPO_SMAC` class [2.MAPPO_SMAC/MAPPO_SMAC_main.py:11-132]() orchestrates the entire training workflow, including environment initialization, data collection, agent training, and evaluation.

### Initialization Process

```mermaid
graph TB
    Init["__init__<br/>lines 12-48"]
    
    subgraph "Environment Setup"
        CreateEnv["StarCraft2Env(map_name, seed)<br/>line 21"]
        GetInfo["env.get_env_info()<br/>line 22"]
        ExtractDims["Extract dimensions:<br/>N, obs_dim, state_dim,<br/>action_dim, episode_limit<br/>lines 23-27"]
        
        CreateEnv --> GetInfo
        GetInfo --> ExtractDims
    end
    
    subgraph "Agent & Buffer Setup"
        CreateAgent["MAPPO_SMAC(args)<br/>line 35"]
        CreateBuffer["ReplayBuffer(args)<br/>line 36"]
    end
    
    subgraph "Logging Setup"
        CreateWriter["SummaryWriter<br/>TensorBoard logs<br/>line 39"]
        InitMetrics["win_rates = []<br/>total_steps = 0<br/>lines 41-42"]
    end
    
    subgraph "Reward Processing"
        CheckReward{"use_reward_norm or<br/>use_reward_scaling?"}
        SetupNorm["Normalization(shape=1)<br/>line 45"]
        SetupScaling["RewardScaling(shape=1, gamma)<br/>line 48"]
        
        CheckReward -->|norm| SetupNorm
        CheckReward -->|scaling| SetupScaling
    end
    
    Init --> CreateEnv
    Init --> CreateAgent
    Init --> CreateWriter
    Init --> CheckReward
```

### Environment Information Extraction

The initialization extracts critical environment parameters from SMAC:

| Parameter | Description | Extracted From | Usage |
|-----------|-------------|----------------|-------|
| `N` | Number of agents | `env_info["n_agents"]` | Determines multi-agent coordination requirements |
| `obs_dim` | Observation dimension per agent | `env_info["obs_shape"]` | Input dimension for actor/critic networks |
| `state_dim` | Global state dimension | `env_info["state_shape"]` | Input for centralized critic |
| `action_dim` | Action dimension per agent | `env_info["n_actions"]` | Output dimension for actor network |
| `episode_limit` | Maximum episode steps | `env_info["episode_limit"]` | Episode termination condition |

**Sources**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py:12-48]()

---

## Episode Execution: run_episode_smac

The `run_episode_smac` method [2.MAPPO_SMAC/MAPPO_SMAC_main.py:85-132]() executes a single episode in the SMAC environment, handling data collection during training and pure evaluation during testing.

```mermaid
graph TB
    Start["run_episode_smac(evaluate)<br/>line 85"]
    
    Init["Initialize:<br/>win_tag=False<br/>episode_reward=0<br/>env.reset()<br/>lines 86-88"]
    
    CheckScaling{"use_reward_scaling?<br/>line 89"}
    ResetScaling["reward_scaling.reset()<br/>line 90"]
    
    CheckRNN{"use_rnn?<br/>line 91"}
    ResetRNN["Reset rnn_hidden:<br/>actor.rnn_hidden=None<br/>critic.rnn_hidden=None<br/>lines 92-93"]
    
    LoopStart["for episode_step in<br/>range(episode_limit)<br/>line 94"]
    
    subgraph "Step Execution"
        GetObs["obs_n = env.get_obs()<br/>line 95"]
        GetState["s = env.get_state()<br/>line 96"]
        GetAvail["avail_a_n =<br/>env.get_avail_actions()<br/>line 97"]
        
        ChooseAction["a_n, a_logprob_n =<br/>agent.choose_action<br/>(obs_n, avail_a_n, evaluate)<br/>line 98"]
        
        GetValue["v_n = agent.get_value<br/>(s, obs_n)<br/>line 99"]
        
        TakeStep["r, done, info =<br/>env.step(a_n)<br/>line 100"]
        
        CheckWin["win_tag = True if<br/>done and battle_won<br/>line 101"]
        
        AccumReward["episode_reward += r<br/>line 102"]
    end
    
    EvalCheck{"evaluate?<br/>line 104"}
    
    subgraph "Training Data Storage"
        ProcessReward["Apply reward_norm<br/>or reward_scaling<br/>lines 105-108"]
        
        CheckDone{"done and<br/>episode_step+1 !=<br/>episode_limit?"}
        SetDW["dw = True<br/>line 115"]
        SetNotDW["dw = False<br/>line 117"]
        
        StoreTransition["replay_buffer.<br/>store_transition<br/>(episode_step, obs_n,<br/>s, v_n, avail_a_n,<br/>a_n, a_logprob_n, r, dw)<br/>line 120"]
        
        ProcessReward --> CheckDone
        CheckDone -->|Yes| SetDW
        CheckDone -->|No| SetNotDW
        SetDW --> StoreTransition
        SetNotDW --> StoreTransition
    end
    
    DoneCheck{"done?<br/>line 122"}
    Break["break<br/>line 123"]
    
    FinalCheck{"not evaluate?<br/>line 125"}
    StoreLast["Get final obs, state<br/>Store last value v_n<br/>lines 127-130"]
    
    Return["return win_tag,<br/>episode_reward,<br/>episode_step+1<br/>line 132"]
    
    Start --> Init
    Init --> CheckScaling
    CheckScaling -->|Yes| ResetScaling
    CheckScaling -->|No| CheckRNN
    ResetScaling --> CheckRNN
    CheckRNN -->|Yes| ResetRNN
    CheckRNN -->|No| LoopStart
    ResetRNN --> LoopStart
    
    LoopStart --> GetObs
    GetObs --> GetState
    GetState --> GetAvail
    GetAvail --> ChooseAction
    ChooseAction --> GetValue
    GetValue --> TakeStep
    TakeStep --> CheckWin
    CheckWin --> AccumReward
    AccumReward --> EvalCheck
    
    EvalCheck -->|No| ProcessReward
    EvalCheck -->|Yes| DoneCheck
    StoreTransition --> DoneCheck
    
    DoneCheck -->|Yes| Break
    DoneCheck -->|No| LoopStart
    Break --> FinalCheck
    FinalCheck -->|Yes| StoreLast
    FinalCheck -->|No| Return
    StoreLast --> Return
```

### SMAC-Specific Data Collection

The episode execution demonstrates several SMAC-specific features:

1. **Available Actions**: SMAC provides `avail_a_n` [2.MAPPO_SMAC/MAPPO_SMAC_main.py:97](), which masks unavailable actions (e.g., attacking non-existent enemies). This ensures agents only select valid actions.

2. **Battle Won Detection**: The win condition is extracted from `info['battle_won']` [2.MAPPO_SMAC/MAPPO_SMAC_main.py:101](), which SMAC sets when the team eliminates all enemies.

3. **Dead/Win Flag (dw)**: The `dw` flag [2.MAPPO_SMAC/MAPPO_SMAC_main.py:114-117]() distinguishes between episode termination due to death/victory (no next state) versus reaching the episode limit (next state exists). This is critical for correct bootstrapping in value estimation.

**Sources**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py:85-132]()

---

## Training Workflow

The main training loop in the `run` method [2.MAPPO_SMAC/MAPPO_SMAC_main.py:50-65]() follows an on-policy collection and training pattern:

```mermaid
graph TB
    Start["run()<br/>line 50"]
    
    Init["evaluate_num = -1<br/>total_steps = 0<br/>line 51"]
    
    WhileLoop{"total_steps <<br/>max_train_steps?<br/>line 52"}
    
    CheckEval{"total_steps //<br/>evaluate_freq ><br/>evaluate_num?<br/>line 53"}
    
    Evaluate["evaluate_policy()<br/>evaluate_num += 1<br/>lines 54-55"]
    
    RunEpisode["_, _, episode_steps =<br/>run_episode_smac<br/>(evaluate=False)<br/>line 57"]
    
    IncrementSteps["total_steps +=<br/>episode_steps<br/>line 58"]
    
    CheckBuffer{"replay_buffer.<br/>episode_num ==<br/>batch_size?<br/>line 60"}
    
    Train["agent_n.train<br/>(replay_buffer,<br/>total_steps)<br/>line 61"]
    
    ResetBuffer["replay_buffer.<br/>reset_buffer()<br/>line 62"]
    
    FinalEval["evaluate_policy()<br/>line 64"]
    Close["env.close()<br/>line 65"]
    
    Start --> Init
    Init --> WhileLoop
    WhileLoop -->|Yes| CheckEval
    CheckEval -->|Yes| Evaluate
    CheckEval -->|No| RunEpisode
    Evaluate --> RunEpisode
    RunEpisode --> IncrementSteps
    IncrementSteps --> CheckBuffer
    CheckBuffer -->|Yes| Train
    CheckBuffer -->|No| WhileLoop
    Train --> ResetBuffer
    ResetBuffer --> WhileLoop
    WhileLoop -->|No| FinalEval
    FinalEval --> Close
```

### On-Policy Collection Strategy

The training workflow implements a batch collection strategy where:

1. **Episode Collection**: Episodes are collected sequentially using `run_episode_smac(evaluate=False)` [2.MAPPO_SMAC/MAPPO_SMAC_main.py:57]()
2. **Batch Size**: Data is accumulated until `replay_buffer.episode_num == batch_size` [2.MAPPO_SMAC/MAPPO_SMAC_main.py:60](). The default `batch_size=32` [2.MAPPO_SMAC/MAPPO_SMAC_main.py:142]() means 32 complete episodes are collected before training.
3. **Training Update**: Once the batch is full, `agent_n.train()` is called [2.MAPPO_SMAC/MAPPO_SMAC_main.py:61](), which performs multiple epochs of PPO updates.
4. **Buffer Reset**: The buffer is cleared after training [2.MAPPO_SMAC/MAPPO_SMAC_main.py:62](), consistent with on-policy algorithms that don't reuse old data.

**Sources**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py:50-65]()

---

## Evaluation System

The `evaluate_policy` method [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83]() periodically assesses agent performance using deterministic policy execution.

```mermaid
graph TB
    Start["evaluate_policy()<br/>line 67"]
    
    Init["win_times = 0<br/>evaluate_reward = 0<br/>lines 68-69"]
    
    Loop["for _ in range<br/>(evaluate_times)<br/>line 70"]
    
    RunEval["win_tag, episode_reward, _ =<br/>run_episode_smac<br/>(evaluate=True)<br/>line 71"]
    
    CheckWin{"win_tag?<br/>line 72"}
    IncrWin["win_times += 1<br/>line 73"]
    
    AccumReward["evaluate_reward +=<br/>episode_reward<br/>line 74"]
    
    CalcRate["win_rate = win_times /<br/>evaluate_times<br/>line 76"]
    
    AvgReward["evaluate_reward =<br/>evaluate_reward /<br/>evaluate_times<br/>line 77"]
    
    Append["win_rates.append<br/>(win_rate)<br/>line 78"]
    
    Print["print total_steps,<br/>win_rate,<br/>evaluate_reward<br/>line 79"]
    
    Log["writer.add_scalar<br/>('win_rate_{}', win_rate,<br/>total_steps)<br/>line 80"]
    
    Save["np.save win_rates<br/>to .npy file<br/>line 82"]
    
    Start --> Init
    Init --> Loop
    Loop --> RunEval
    RunEval --> CheckWin
    CheckWin -->|Yes| IncrWin
    CheckWin -->|No| AccumReward
    IncrWin --> AccumReward
    AccumReward --> Loop
    Loop -->|Done| CalcRate
    CalcRate --> AvgReward
    AvgReward --> Append
    Append --> Print
    Print --> Log
    Log --> Save
```

### Evaluation Metrics

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `win_rate` | `win_times / evaluate_times` | Primary SMAC performance metric; percentage of episodes won |
| `evaluate_reward` | Average reward over evaluation episodes | Secondary metric for reward-based progress |
| Evaluation frequency | Every `evaluate_freq` steps (default: 5000) | Balances monitoring overhead with feedback frequency |
| Evaluation episodes | `evaluate_times` runs (default: 32) | Reduces variance in win rate estimation |

When `evaluate=True` is passed to `run_episode_smac`, the agent uses deterministic action selection without exploration noise, and no data is stored in the replay buffer [2.MAPPO_SMAC/MAPPO_SMAC_main.py:104-120]().

**Sources**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83]()

---

## SMAC Environment Integration

The implementation interfaces with the SMAC environment through specific API calls that handle StarCraft II's unique requirements.

### SMAC API Usage

```mermaid
graph LR
    subgraph "Runner_MAPPO_SMAC Methods"
        Init["__init__"]
        RunEp["run_episode_smac"]
    end
    
    subgraph "SMAC Environment API"
        Create["StarCraft2Env(map_name, seed)"]
        GetEnvInfo["get_env_info()"]
        Reset["reset()"]
        GetObs["get_obs()"]
        GetState["get_state()"]
        GetAvail["get_avail_actions()"]
        Step["step(actions)"]
        Close["close()"]
    end
    
    Init --> Create
    Init --> GetEnvInfo
    RunEp --> Reset
    RunEp --> GetObs
    RunEp --> GetState
    RunEp --> GetAvail
    RunEp --> Step
    Init --> Close
    
    Create --> GetEnvInfo
    Reset --> GetObs
    GetObs --> GetState
    GetState --> GetAvail
    GetAvail --> Step
    Step --> GetObs
```

### Supported SMAC Maps

The implementation is designed and tested on three SMAC scenarios [2.MAPPO_SMAC/README.md:9-12]():

| env_index | Map Name | Description | Difficulty |
|-----------|----------|-------------|------------|
| 0 | `3m` | 3 Marines vs 3 Marines | Easy |
| 1 | `8m` | 8 Marines vs 8 Marines | Medium |
| 2 | `2s3z` | 2 Stalkers + 3 Zealots vs 2 Stalkers + 3 Zealots | Hard (heterogeneous units) |

The map is selected via the `env_index` variable [2.MAPPO_SMAC/MAPPO_SMAC_main.py:167](), which indexes into the `env_names` list [2.MAPPO_SMAC/MAPPO_SMAC_main.py:166]().

**Sources**: [2.MAPPO_SMAC/README.md:8-12](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:21-27](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:95-100](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:166-167]()

---

## Configuration and Hyperparameters

The implementation uses an extensive set of hyperparameters defined via `argparse` [2.MAPPO_SMAC/MAPPO_SMAC_main.py:135-165]().

### Training Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `max_train_steps` | 1,000,000 | Total training steps before termination |
| `evaluate_freq` | 5,000 | Steps between policy evaluations |
| `evaluate_times` | 32 | Number of episodes per evaluation |
| `batch_size` | 32 | Number of episodes collected before training |
| `mini_batch_size` | 8 | Minibatch size for PPO updates |

### Network Architecture

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `rnn_hidden_dim` | 64 | Hidden dimension for RNN layers |
| `mlp_hidden_dim` | 64 | Hidden dimension for MLP layers |
| `use_rnn` | True | Enable RNN for partial observability |
| `use_relu` | True | Use ReLU activation (vs tanh) |
| `use_orthogonal_init` | True | Orthogonal weight initialization |

### PPO Algorithm Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `lr` | 5e-4 | Learning rate for actor and critic |
| `gamma` | 0.99 | Discount factor |
| `lamda` | 0.95 | GAE (Generalized Advantage Estimation) λ parameter |
| `epsilon` | 0.2 | PPO clipping parameter |
| `K_epochs` | 15 | Number of PPO update epochs per training batch |
| `entropy_coef` | 0.01 | Entropy regularization coefficient |

### Implementation Tricks

The implementation incorporates several PPO enhancement techniques:

| Trick | Parameter | Default | Description |
|-------|-----------|---------|-------------|
| Trick 1 | `use_adv_norm` | True | Advantage normalization |
| Trick 3 | `use_reward_norm` | True | Reward normalization |
| Trick 4 | `use_reward_scaling` | False | Reward scaling (disabled) |
| Trick 5 | `entropy_coef` | 0.01 | Policy entropy regularization |
| Trick 6 | `use_lr_decay` | True | Learning rate decay |
| Trick 7 | `use_grad_clip` | True | Gradient clipping |
| Trick 8 | `use_orthogonal_init` | True | Orthogonal initialization |
| Trick 9 | `set_adam_eps` | True | Adam epsilon = 1e-5 |

### SMAC-Specific Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `use_agent_specific` | True | Agent-specific global state representation |
| `add_agent_id` | False | Add agent ID to observations (disabled) |
| `use_value_clip` | False | Value function clipping (disabled) |

**Sources**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py:136-164]()

---

## Dependencies and Requirements

The MAPPO-SMAC implementation requires the following dependencies [2.MAPPO_SMAC/README.md:14-19]():

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Python | 3.7.9 | Runtime environment |
| NumPy | 1.19.4 | Numerical operations and array handling |
| PyTorch | 1.12.0 | Neural network implementation and training |
| TensorBoard | 0.6.0 | Training visualization and logging |
| SMAC | - | StarCraft II multi-agent challenge environment |

### Environment Setup

The SMAC environment requires:
1. StarCraft II game client installation
2. SMAC Python package from [https://github.com/oxwhirl/smac](https://github.com/oxwhirl/smac)
3. SC2 maps installation for the specific scenarios (3m, 8m, 2s3z)

**Sources**: [2.MAPPO_SMAC/README.md:14-19]()

---

## Execution and Usage

### Running the Implementation

The main entry point is `MAPPO_SMAC_main.py` [2.MAPPO_SMAC/MAPPO_SMAC_main.py:135-169]():

```python
# Set environment index to select map
env_names = ['3m', '8m', '2s3z']
env_index = 0  # Change this to select different maps

# Create runner with configuration
runner = Runner_MAPPO_SMAC(args, env_name=env_names[env_index], number=1, seed=0)

# Execute training
runner.run()
```

### Output Files

The implementation generates several outputs:

1. **TensorBoard Logs**: Located in `runs/MAPPO/MAPPO_env_{env_name}_number_{number}_seed_{seed}/`
   - Contains win rate curves and training metrics
   - Viewable via: `tensorboard --logdir=runs/MAPPO/`

2. **Win Rate Data**: Saved as NumPy arrays in `./data_train/MAPPO_env_{env_name}_number_{number}_seed_{seed}.npy`
   - Contains historical win rates at each evaluation point
   - Used for post-training analysis and plotting

**Sources**: [2.MAPPO_SMAC/MAPPO_SMAC_main.py:39](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:82](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:166-169](), [2.MAPPO_SMAC/README.md:5-6]()

---

## Implementation References

The MAPPO-SMAC implementation is based on several key sources [2.MAPPO_SMAC/README.md:25-28]():

1. **Original Paper**: Yu et al., "The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games", arXiv:2103.01955, 2021
2. **Official Implementation**: [marlbenchmark/on-policy](https://github.com/marlbenchmark/on-policy)
3. **EPyMARL Framework**: [uoe-agents/epymarl](https://github.com/uoe-agents/epymarl)

**Sources**: [2.MAPPO_SMAC/README.md:25-28]()

---

# Page: MADDPG and MATD3: Deterministic Policy Gradient Methods

# MADDPG and MATD3: Deterministic Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py](4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py)
- [4.MADDPG_MATD3_MPE/README.md](4.MADDPG_MATD3_MPE/README.md)

</details>



## Purpose and Scope

This page provides an overview of the deterministic policy gradient methods implemented in this repository: **MADDPG** (Multi-Agent Deep Deterministic Policy Gradient) and **MATD3** (Multi-Agent Twin Delayed Deep Deterministic Policy Gradient). These algorithms extend single-agent DDPG and TD3 to multi-agent settings and are designed for **continuous action spaces**.

This page covers:
- The theoretical foundations and key characteristics of both algorithms
- Their differences and similarities
- The Centralized Training with Decentralized Execution (CTDE) paradigm they employ
- The overall training workflow and system architecture
- Usage and configuration options

For implementation-specific details, see:
- [MADDPG Implementation](#5.1) - Details of the MADDPG agent class
- [MATD3 Implementation](#5.2) - Details of the MATD3 agent class with improvements
- [Network Architectures](#5.3) - Actor and critic network designs
- [Replay Buffer](#5.4) - Experience storage and sampling mechanism

**Sources:** [4.MADDPG_MATD3_MPE/README.md:1-28](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:1-144]()

---

## Algorithm Overview

### Theoretical Foundations

Both MADDPG and MATD3 are **off-policy**, **model-free** reinforcement learning algorithms that extend deterministic policy gradient methods to multi-agent environments. They operate on **continuous action spaces** and employ the **actor-critic** architecture.

| Characteristic | MADDPG | MATD3 |
|---|---|---|
| **Base Algorithm** | DDPG (single-agent) | TD3 (single-agent) |
| **Action Space** | Continuous | Continuous |
| **Learning Type** | Off-policy | Off-policy |
| **Critic Architecture** | Single centralized critic per agent | Double centralized critics per agent |
| **Policy Updates** | Every training step | Delayed (less frequent) |
| **Target Policy Smoothing** | No | Yes (adds noise to target actions) |
| **Primary Advantage** | Simpler, faster training | Reduces overestimation bias |

**Key Innovation:** Both algorithms adapt the single-agent deterministic policy gradient framework to multi-agent settings by using **centralized critics** during training that have access to observations and actions of all agents, while maintaining **decentralized actors** for execution.

**Sources:** [4.MADDPG_MATD3_MPE/README.md:25-27](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-41]()

---

## MADDPG vs MATD3: Key Differences

```mermaid
graph TB
    subgraph MADDPG["MADDPG Architecture"]
        M_Actor["Actor Network<br/>(per agent)<br/>π(o_i)"]
        M_Critic["Single Centralized Critic<br/>Q(o_1,...,o_N, a_1,...,a_N)"]
        M_Update["Policy Update<br/>Every Step"]
    end
    
    subgraph MATD3["MATD3 Architecture"]
        T_Actor["Actor Network<br/>(per agent)<br/>π(o_i)"]
        T_Critic1["Centralized Critic 1<br/>Q_1(o_1,...,o_N, a_1,...,a_N)"]
        T_Critic2["Centralized Critic 2<br/>Q_2(o_1,...,o_N, a_1,...,a_N)"]
        T_Update["Delayed Policy Update<br/>Every K Steps"]
        T_Smooth["Target Policy Smoothing<br/>Adds clipped noise"]
    end
    
    M_Actor --> M_Update
    M_Critic --> M_Update
    
    T_Actor --> T_Update
    T_Critic1 --> T_Update
    T_Critic2 --> T_Update
    T_Smooth --> T_Critic1
    T_Smooth --> T_Critic2
    
    subgraph Improvements["TD3 Improvements over DDPG"]
        Imp1["1. Double Q-Learning<br/>Reduces overestimation"]
        Imp2["2. Delayed Policy Updates<br/>Stabilizes learning"]
        Imp3["3. Target Policy Smoothing<br/>Reduces value variance"]
    end
    
    T_Critic1 -.->|implements| Imp1
    T_Critic2 -.->|implements| Imp1
    T_Update -.->|implements| Imp2
    T_Smooth -.->|implements| Imp3
```

### MATD3 Improvements

MATD3 extends MADDPG with three critical improvements from TD3:

1. **Double Centralized Critics**: Each agent maintains two critic networks and uses the minimum Q-value for updates, reducing overestimation bias
2. **Delayed Policy Updates**: Actor networks are updated less frequently than critics (controlled by `policy_update_freq` parameter)
3. **Target Policy Smoothing**: Noise is added to target actions and clipped to prevent exploitation of errors in the critic

**Configuration Parameters:**

| Parameter | Default | Purpose |
|---|---|---|
| `policy_noise` | 0.2 | Standard deviation of noise added to target policy |
| `noise_clip` | 0.5 | Range to clip target policy noise |
| `policy_update_freq` | 2 | Update policy every N critic updates |

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:133-135](), [4.MADDPG_MATD3_MPE/README.md:25-27]()

---

## Centralized Training with Decentralized Execution (CTDE)

### Architecture Diagram

```mermaid
graph TB
    subgraph Training["Training Phase (Centralized)"]
        direction TB
        AllObs["All Observations<br/>{o_1, o_2, ..., o_N}"]
        AllActions["All Actions<br/>{a_1, a_2, ..., a_N}"]
        
        subgraph Agent1["Agent 1"]
            A1_Actor["Actor_1<br/>π_1(o_1)"]
            A1_Critic["Critic_1<br/>Q_1(o_1...o_N, a_1...a_N)"]
        end
        
        subgraph Agent2["Agent 2"]
            A2_Actor["Actor_2<br/>π_2(o_2)"]
            A2_Critic["Critic_2<br/>Q_2(o_1...o_N, a_1...a_N)"]
        end
        
        subgraph AgentN["Agent N"]
            AN_Actor["Actor_N<br/>π_N(o_N)"]
            AN_Critic["Critic_N<br/>Q_N(o_1...o_N, a_1...a_N)"]
        end
        
        AllObs --> A1_Critic
        AllObs --> A2_Critic
        AllObs --> AN_Critic
        AllActions --> A1_Critic
        AllActions --> A2_Critic
        AllActions --> AN_Critic
    end
    
    subgraph Execution["Execution Phase (Decentralized)"]
        direction TB
        Obs1["Local Observation<br/>o_1"] --> Actor1["Actor_1<br/>π_1(o_1)"] --> Action1["Action a_1"]
        Obs2["Local Observation<br/>o_2"] --> Actor2["Actor_2<br/>π_2(o_2)"] --> Action2["Action a_2"]
        ObsN["Local Observation<br/>o_N"] --> ActorN["Actor_N<br/>π_N(o_N)"] --> ActionN["Action a_N"]
    end
    
    A1_Actor -.->|deployed as| Actor1
    A2_Actor -.->|deployed as| Actor2
    AN_Actor -.->|deployed as| ActorN
```

### CTDE Implementation Details

**During Training:**
- Each agent's critic receives **global information**: all observations and all actions from all agents
- Critics evaluate the joint action quality considering the full multi-agent context
- This centralized information enables agents to learn coordinated behaviors

**During Execution:**
- Only actor networks are deployed
- Each actor makes decisions based solely on its **local observation**
- No communication between agents is required
- This enables decentralized, scalable execution

**Code Mapping:**
- Centralized critic inputs are constructed in the agent's `train` method (see [MADDPG Implementation](#5.1) and [MATD3 Implementation](#5.2))
- Decentralized actors are used in `choose_action` method: [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:60](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:92]()

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-41]()

---

## Continuous Action Space Handling

### Environment Configuration

Both MADDPG and MATD3 require continuous action spaces. The MPE environment is configured with `discrete=False`:

```python
# From MADDPG_MATD3_main.py:19-20
self.env = make_env(env_name, discrete=False)  # Continuous action space
self.env_evaluate = make_env(env_name, discrete=False)
```

### Exploration via Gaussian Noise

Unlike discrete action algorithms that use ε-greedy or categorical sampling, continuous action methods add **Gaussian noise** to actions for exploration:

```mermaid
graph LR
    Obs["Observation<br/>o_i"] --> Actor["Actor Network<br/>π_θ(o_i)"]
    Actor --> DeterministicAction["Deterministic Action<br/>a_i = π_θ(o_i)"]
    
    NoiseStd["noise_std<br/>(decays over time)"] --> Noise["Gaussian Noise<br/>ε ~ N(0, noise_std²)"]
    
    DeterministicAction --> Add["a_i + ε"]
    Noise --> Add
    Add --> Clip["Clip to [-max_action, max_action]"]
    Clip --> FinalAction["Executed Action"]
    
    Eval["Evaluation Mode?"] -.->|Yes: noise_std=0| Add
```

**Noise Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `noise_std_init` | 0.2 | Initial exploration noise standard deviation |
| `noise_std_min` | 0.05 | Minimum noise after decay |
| `noise_decay_steps` | 3e5 | Steps to decay from init to min |
| `use_noise_decay` | True | Whether to gradually reduce exploration |

**Noise Decay Implementation:**
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:68-70]()

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:51-70](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:122-125]()

---

## Training Workflow

### Runner Class Architecture

```mermaid
graph TB
    Init["Runner.__init__()<br/>[MADDPG_MATD3_main.py:13-51]"] --> CreateEnv["Create Environment<br/>make_env(discrete=False)"]
    CreateEnv --> CreateAgents["Create N Agents<br/>MADDPG or MATD3 instances"]
    CreateAgents --> CreateBuffer["Create ReplayBuffer<br/>capacity=1e6"]
    CreateBuffer --> InitWriter["Initialize TensorBoard Writer"]
    
    InitWriter --> Run["Runner.run()<br/>[MADDPG_MATD3_main.py:53-84]"]
    
    Run --> ResetEnv["Reset Environment<br/>obs_n = env.reset()"]
    
    ResetEnv --> SelectActions["Select Actions with Noise<br/>agent.choose_action(obs, noise_std)"]
    SelectActions --> StepEnv["Execute Actions<br/>env.step(a_n)"]
    StepEnv --> StoreTransition["Store in ReplayBuffer<br/>replay_buffer.store_transition()"]
    
    StoreTransition --> DecayNoise["Decay noise_std<br/>(if use_noise_decay)"]
    DecayNoise --> CheckBuffer{"Buffer Size ><br/>batch_size?"}
    
    CheckBuffer -->|Yes| TrainAgents["Train Each Agent<br/>agent.train(replay_buffer, agent_n)"]
    CheckBuffer -->|No| CheckEval
    
    TrainAgents --> CheckEval{"Time to<br/>Evaluate?"}
    CheckEval -->|Yes| Evaluate["evaluate_policy()<br/>[MADDPG_MATD3_main.py:86-108]"]
    CheckEval -->|No| CheckDone
    
    Evaluate --> LogResults["Log to TensorBoard<br/>Save rewards & models"]
    LogResults --> CheckDone
    
    CheckDone{"Episode Done<br/>or Max Steps?"}
    CheckDone -->|No| SelectActions
    CheckDone -->|Yes| CheckTotal{"Total Steps <<br/>max_train_steps?"}
    
    CheckTotal -->|No| ResetEnv
    CheckTotal -->|Yes| End["Close Environments"]
```

### Training Loop Details

**Episode Execution:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:56-81]()

1. **Reset Environment:** Initialize observations for all agents
2. **Action Selection:** Each agent independently selects actions with exploration noise
3. **Environment Step:** Execute joint actions, receive next observations and rewards
4. **Store Transition:** Add experience to replay buffer
5. **Noise Decay:** Gradually reduce exploration noise
6. **Training:** Once buffer has enough samples, train each agent individually
7. **Evaluation:** Periodically evaluate policy without noise

**Key Implementation Note:**
```python
# IMPORTANT: deepcopy is required because MPE modifies action arrays in-place
obs_next_n, r_n, done_n, _ = self.env.step(copy.deepcopy(a_n))
```
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:61-62]()

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:53-108]()

---

## System Components and Code Mapping

### Core Classes and Their Roles

```mermaid
graph TB
    subgraph MainScript["MADDPG_MATD3_main.py"]
        Runner["Runner Class<br/>[lines 12-108]<br/>- Manages training loop<br/>- Coordinates agents<br/>- Handles evaluation"]
        MainFunc["main function<br/>[lines 110-143]<br/>- Parses arguments<br/>- Creates Runner<br/>- Starts training"]
    end
    
    subgraph AgentClasses["Agent Implementations"]
        MADDPG_Class["MADDPG Class<br/>[maddpg.py]<br/>- Single critic<br/>- choose_action()<br/>- train()"]
        MATD3_Class["MATD3 Class<br/>[matd3.py]<br/>- Double critics<br/>- Delayed updates<br/>- Target smoothing"]
    end
    
    subgraph Networks["Network Architectures"]
        Actor["Actor Network<br/>[networks.py]<br/>- Input: observation<br/>- Output: action"]
        Critic_MADDPG["Critic_MADDPG<br/>[networks.py]<br/>- Input: all obs + actions<br/>- Output: Q-value"]
        Critic_MATD3["Critic_MATD3<br/>[networks.py]<br/>- Two Q-networks<br/>- Minimum Q-value"]
    end
    
    subgraph Memory["Experience Storage"]
        ReplayBuffer["ReplayBuffer Class<br/>[replay_buffer.py]<br/>- store_transition()<br/>- sample()"]
    end
    
    subgraph Environment["MPE Environment"]
        MakeEnv["make_env()<br/>[make_env.py]<br/>- discrete=False<br/>- Continuous actions"]
    end
    
    MainFunc --> Runner
    Runner -->|creates N instances| MADDPG_Class
    Runner -->|creates N instances| MATD3_Class
    Runner -->|uses| ReplayBuffer
    Runner -->|interacts with| MakeEnv
    
    MADDPG_Class -->|contains| Actor
    MADDPG_Class -->|contains| Critic_MADDPG
    MATD3_Class -->|contains| Actor
    MATD3_Class -->|contains| Critic_MATD3
    
    MADDPG_Class -->|samples from| ReplayBuffer
    MATD3_Class -->|samples from| ReplayBuffer
```

### File Organization

| File | Purpose | Key Components |
|---|---|---|
| `MADDPG_MATD3_main.py` | Training orchestration | `Runner` class, hyperparameters, main loop |
| `maddpg.py` | MADDPG agent implementation | `MADDPG` class, training logic |
| `matd3.py` | MATD3 agent implementation | `MATD3` class, TD3 improvements |
| `networks.py` | Neural network architectures | `Actor`, `Critic_MADDPG`, `Critic_MATD3` |
| `replay_buffer.py` | Experience storage | `ReplayBuffer` class |
| `make_env.py` | Environment creation | `make_env()` function |

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:1-9](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:12-108]()

---

## Usage and Configuration

### Algorithm Selection

Select the algorithm via the `algorithm` parameter:

```python
parser.add_argument("--algorithm", type=str, default="MATD3", help="MADDPG or MATD3")
```
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:118]()

The `Runner` class instantiates the appropriate agent type:
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-41]()

### Supported Environments

Two MPE scenarios are supported:

| env_index | Environment | Description |
|---|---|---|
| 0 | `simple_speaker_listener` | Communication task |
| 1 | `simple_spread` | Cooperative navigation |

Configuration: [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:140-142]()

See [MPE Environment Modifications](#3.3) for details on the `discrete` parameter.

### Hyperparameter Configuration

**Training Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `max_train_steps` | 1e6 | Total training steps |
| `episode_limit` | 25 | Max steps per episode |
| `evaluate_freq` | 5000 | Evaluation interval |
| `evaluate_times` | 3 | Number of evaluation episodes |

**Network Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `hidden_dim` | 64 | Neurons in hidden layers |
| `lr_a` | 5e-4 | Actor learning rate |
| `lr_c` | 5e-4 | Critic learning rate |
| `gamma` | 0.95 | Discount factor |
| `tau` | 0.01 | Target network soft update rate |

**Buffer Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `buffer_size` | 1e6 | Replay buffer capacity |
| `batch_size` | 1024 | Training batch size |

All hyperparameters: [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-138]()

### Running the Implementation

```bash
python MADDPG_MATD3_main.py
```

Modify the algorithm and environment by changing:
- `args.algorithm` = "MADDPG" or "MATD3"
- `env_index` = 0 or 1

Training results are logged to TensorBoard in `runs/{algorithm}/{algorithm}_env_{env_name}_number_{number}_seed_{seed}/`

Models and rewards are saved to `./data_train/` and `./model/` directories.

**Sources:** [4.MADDPG_MATD3_MPE/README.md:1-28](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:110-144]()

---

## Related Pages

- [MADDPG Implementation](#5.1) - Detailed MADDPG agent class documentation
- [MATD3 Implementation](#5.2) - Detailed MATD3 agent class documentation
- [Network Architectures](#5.3) - Actor and critic network designs
- [Replay Buffer](#5.4) - Experience storage and sampling mechanism
- [MPE Environment Modifications](#3.3) - How the continuous action space is enabled

---

## References

[1] Lowe R, Wu Y I, Tamar A, et al. Multi-agent actor-critic for mixed cooperative-competitive environments. *Advances in neural information processing systems*, 2017, 30.

[2] Ackermann J, Gabler V, Osa T, et al. Reducing overestimation bias in multi-agent domains using double centralized critics. *arXiv preprint arXiv:1910.01465*, 2019.

**Sources:** [4.MADDPG_MATD3_MPE/README.md:25-27]()

---

# Page: MADDPG Implementation

# MADDPG Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py](4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py)
- [4.MADDPG_MATD3_MPE/maddpg.py](4.MADDPG_MATD3_MPE/maddpg.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the Multi-Agent Deep Deterministic Policy Gradient (MADDPG) algorithm implementation in the repository. MADDPG is an off-policy, actor-critic algorithm designed for continuous action spaces in multi-agent environments. This page covers the `MADDPG` class, its actor-critic architecture, training procedure, and integration with the training loop.

For information about the MATD3 variant that extends MADDPG with additional stabilization techniques, see [MATD3 Implementation](#5.2). For details on the neural network architectures used by MADDPG, see [Network Architectures](#5.3). For the experience storage mechanism, see [Replay Buffer](#5.4).

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:1-73](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:1-144]()

## MADDPG Class Structure

The `MADDPG` class implements a single agent's actor-critic learning process within the multi-agent framework. Each agent in the environment has its own instance of this class, maintaining individual actor networks for decentralized execution while using centralized critics during training.

### Class Architecture

```mermaid
graph TB
    subgraph "MADDPG Class"
        Init["__init__(args, agent_id)"]
        ChooseAction["choose_action(obs, noise_std)"]
        Train["train(replay_buffer, agent_n)"]
        SaveModel["save_model(...)"]
    end
    
    subgraph "Network Components"
        Actor["Actor<br/>Individual network<br/>Input: local obs<br/>Output: continuous action"]
        ActorTarget["actor_target<br/>Target network for stability"]
        Critic["Critic_MADDPG<br/>Centralized network<br/>Input: all obs + all actions<br/>Output: Q-value"]
        CriticTarget["critic_target<br/>Target network for stability"]
    end
    
    subgraph "Optimizers"
        ActorOpt["actor_optimizer<br/>torch.optim.Adam<br/>lr=lr_a"]
        CriticOpt["critic_optimizer<br/>torch.optim.Adam<br/>lr=lr_c"]
    end
    
    Init --> Actor
    Init --> ActorTarget
    Init --> Critic
    Init --> CriticTarget
    Init --> ActorOpt
    Init --> CriticOpt
    
    ChooseAction --> Actor
    Train --> Critic
    Train --> CriticTarget
    Train --> ActorTarget
    Train --> ActorOpt
    Train --> CriticOpt
```

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:8-26]()

### Initialization Parameters

The `MADDPG` class is initialized with the following key parameters:

| Parameter | Type | Purpose | Source |
|-----------|------|---------|--------|
| `args` | argparse.Namespace | Configuration containing hyperparameters | Main script |
| `agent_id` | int | Unique identifier for this agent | Assigned by Runner |
| `N` | int | Total number of agents in environment | From args |
| `action_dim` | int | Action space dimensionality for this agent | From args.action_dim_n[agent_id] |
| `lr_a` | float | Actor learning rate (default: 5e-4) | From args |
| `lr_c` | float | Critic learning rate (default: 5e-4) | From args |
| `gamma` | float | Discount factor (default: 0.95) | From args |
| `tau` | float | Soft update coefficient (default: 0.01) | From args |

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:9-18](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:126-129]()

## Centralized Training, Decentralized Execution (CTDE)

MADDPG implements the CTDE paradigm where each agent learns a decentralized policy that depends only on local observations during execution, but training uses centralized information from all agents.

### CTDE Architecture Diagram

```mermaid
graph TB
    subgraph "Training Phase - Centralized"
        AllObs["All Observations<br/>[obs_0, obs_1, ..., obs_N-1]"]
        AllActions["All Actions<br/>[a_0, a_1, ..., a_N-1]"]
        CentralCritic["Centralized Critic<br/>critic(batch_obs_n, batch_a_n)<br/>Evaluates joint action quality"]
        CriticLoss["Critic Loss<br/>MSE(target_Q, current_Q)"]
        ActorLoss["Actor Loss<br/>-critic(obs, actions).mean()"]
    end
    
    subgraph "Execution Phase - Decentralized"
        LocalObs["Local Observation<br/>obs_i for agent i"]
        LocalActor["Individual Actor<br/>actor(obs_i)<br/>Only sees local info"]
        LocalAction["Action a_i"]
    end
    
    AllObs --> CentralCritic
    AllActions --> CentralCritic
    CentralCritic --> CriticLoss
    CentralCritic --> ActorLoss
    
    LocalObs --> LocalActor
    LocalActor --> LocalAction
```

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:35-62]()

## Action Selection Process

The `choose_action` method implements action selection with Gaussian exploration noise for continuous action spaces.

### Action Selection Algorithm

```mermaid
flowchart TD
    Start["choose_action(obs, noise_std)"]
    ConvertObs["Convert obs to torch.tensor<br/>Add batch dimension"]
    ForwardPass["Forward pass through actor<br/>a = actor(obs)"]
    AddNoise["Add Gaussian noise<br/>a += N(0, noise_std)"]
    ClipAction["Clip to valid range<br/>a.clip(-max_action, max_action)"]
    ReturnAction["Return action"]
    
    Start --> ConvertObs
    ConvertObs --> ForwardPass
    ForwardPass --> AddNoise
    AddNoise --> ClipAction
    ClipAction --> ReturnAction
```

### Implementation Details

The action selection process consists of:

1. **Observation Preprocessing**: Convert numpy observation to torch tensor and add batch dimension [4.MADDPG_MATD3_MPE/maddpg.py:30]()
2. **Actor Forward Pass**: Generate deterministic action from current policy [4.MADDPG_MATD3_MPE/maddpg.py:31]()
3. **Exploration Noise**: Add Gaussian noise N(0, noise_std) for exploration [4.MADDPG_MATD3_MPE/maddpg.py:32]()
4. **Action Clipping**: Ensure actions remain within valid bounds [-max_action, max_action] [4.MADDPG_MATD3_MPE/maddpg.py:32]()

During evaluation, `noise_std=0` is used to disable exploration [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:92]().

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:29-33]()

## Training Algorithm

The `train` method implements the core MADDPG learning algorithm, updating both critic and actor networks using sampled experiences from the replay buffer.

### Training Flow

```mermaid
flowchart TD
    Start["train(replay_buffer, agent_n)"]
    Sample["Sample batch from replay buffer<br/>batch_obs_n, batch_a_n, batch_r_n,<br/>batch_obs_next_n, batch_done_n"]
    
    subgraph "Critic Update"
        ComputeTarget["Compute target Q-value<br/>1. Get next actions: a_next = actor_target(obs_next)<br/>2. Q_next = critic_target(obs_next, a_next)<br/>3. target_Q = r + gamma * (1-done) * Q_next"]
        ComputeCurrent["Compute current Q-value<br/>current_Q = critic(obs, actions)"]
        CriticLoss["critic_loss = MSE(target_Q, current_Q)"]
        UpdateCritic["Backprop and update critic<br/>+ gradient clipping"]
    end
    
    subgraph "Actor Update"
        ReselectAction["Reselect action for this agent<br/>batch_a_n[agent_id] = actor(obs)"]
        ActorLoss["actor_loss = -critic(obs, batch_a_n).mean()"]
        UpdateActor["Backprop and update actor<br/>+ gradient clipping"]
    end
    
    subgraph "Target Network Update"
        SoftUpdate["Soft update target networks<br/>θ_target = τ*θ + (1-τ)*θ_target"]
    end
    
    Start --> Sample
    Sample --> ComputeTarget
    ComputeTarget --> ComputeCurrent
    ComputeCurrent --> CriticLoss
    CriticLoss --> UpdateCritic
    UpdateCritic --> ReselectAction
    ReselectAction --> ActorLoss
    ActorLoss --> UpdateActor
    UpdateActor --> SoftUpdate
```

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:35-69]()

### Critic Update Process

The critic is trained to minimize the temporal difference (TD) error:

1. **Target Q-value Computation** [4.MADDPG_MATD3_MPE/maddpg.py:38-43]():
   - For each agent, compute next actions using `actor_target` networks
   - Evaluate joint next actions using `critic_target`
   - Compute target: `target_Q = r[agent_id] + gamma * (1 - done[agent_id]) * Q_next`

2. **Current Q-value Computation** [4.MADDPG_MATD3_MPE/maddpg.py:45]():
   - Evaluate current state-action pairs using current `critic` network
   - Uses actual observations and actions from all agents

3. **Loss Computation and Optimization** [4.MADDPG_MATD3_MPE/maddpg.py:46-52]():
   - Compute MSE loss between target and current Q-values
   - Backpropagate and update critic parameters
   - Apply gradient clipping (max norm 10.0) if enabled

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:38-52]()

### Actor Update Process

The actor is trained to maximize expected Q-value from the critic:

1. **Action Reselection** [4.MADDPG_MATD3_MPE/maddpg.py:54-55]():
   - Replace this agent's actions with actions from current actor
   - Keep other agents' actions unchanged from sampled batch
   - This creates counterfactual: "what if this agent acted differently?"

2. **Policy Gradient Computation** [4.MADDPG_MATD3_MPE/maddpg.py:56]():
   - Evaluate reselected actions using critic
   - Loss is negative mean Q-value: `actor_loss = -critic(obs, batch_a_n).mean()`
   - Gradient ascent on Q-value = gradient descent on negative Q-value

3. **Optimization** [4.MADDPG_MATD3_MPE/maddpg.py:58-62]():
   - Backpropagate actor loss
   - Apply gradient clipping (max norm 10.0) if enabled
   - Update actor parameters

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:54-62]()

## Target Network Updates

MADDPG uses target networks to stabilize training, updated via Polyak averaging (soft updates).

### Soft Update Mechanism

The target networks are updated using the formula:

```
θ_target = τ * θ + (1 - τ) * θ_target
```

Where:
- `θ` represents current network parameters
- `θ_target` represents target network parameters
- `τ` (tau) is the soft update coefficient (default: 0.01)

This gradual update prevents target values from changing too rapidly, which can destabilize training.

**Implementation:**

| Network Type | Update Location | Default τ |
|--------------|----------------|-----------|
| Critic Target | [4.MADDPG_MATD3_MPE/maddpg.py:65-66]() | 0.01 |
| Actor Target | [4.MADDPG_MATD3_MPE/maddpg.py:68-69]() | 0.01 |

The soft update is performed after every training step, ensuring smooth convergence of target networks.

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:64-69](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:129]()

## Integration with Training Loop

The `MADDPG` agent is instantiated and used within the `Runner` class's training loop.

### Multi-Agent Training Coordination

```mermaid
flowchart TD
    subgraph "Runner Initialization"
        CreateEnv["Create MPE environment<br/>make_env(discrete=False)"]
        CreateAgents["Create N MADDPG agents<br/>agent_n = [MADDPG(args, i) for i in range(N)]"]
        CreateBuffer["Create shared ReplayBuffer"]
    end
    
    subgraph "Training Loop (per step)"
        ResetEnv["obs_n = env.reset()"]
        SelectActions["For each agent:<br/>a_n[i] = agent_n[i].choose_action(obs_n[i], noise_std)"]
        EnvStep["obs_next_n, r_n, done_n = env.step(a_n)"]
        StoreTransition["replay_buffer.store_transition(...)"]
        CheckBuffer{"Buffer size ><br/>batch_size?"}
        TrainAgents["For each agent:<br/>agent_n[i].train(replay_buffer, agent_n)"]
        DecayNoise["Optionally decay noise_std"]
    end
    
    CreateEnv --> CreateAgents
    CreateAgents --> CreateBuffer
    CreateBuffer --> ResetEnv
    ResetEnv --> SelectActions
    SelectActions --> EnvStep
    EnvStep --> StoreTransition
    StoreTransition --> CheckBuffer
    CheckBuffer -->|Yes| TrainAgents
    CheckBuffer -->|No| DecayNoise
    TrainAgents --> DecayNoise
    DecayNoise --> SelectActions
```

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-81]()

### Key Integration Points

1. **Agent Creation** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-36]():
   - Runner creates one `MADDPG` instance per agent
   - Each agent receives unique `agent_id` for tracking

2. **Action Selection** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:60]():
   - Each agent selects actions independently using local observations
   - Exploration noise is added during training
   - Actions must be deep-copied before environment step (MPE-specific requirement)

3. **Experience Storage** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:64]():
   - Transitions stored in shared replay buffer
   - Buffer stores joint observations and actions from all agents

4. **Training Updates** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:72-75]():
   - Training begins once buffer size exceeds batch size
   - Each agent is trained individually
   - Each agent's `train` method receives full agent list for centralized critic

5. **Noise Decay** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:68-70]():
   - Exploration noise gradually decreases from `noise_std_init` to `noise_std_min`
   - Decay is linear over `noise_decay_steps`

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:53-81]()

## Hyperparameters

The following table summarizes key hyperparameters for MADDPG:

| Hyperparameter | Default Value | Description |
|----------------|---------------|-------------|
| `lr_a` | 5e-4 | Actor learning rate |
| `lr_c` | 5e-4 | Critic learning rate |
| `gamma` | 0.95 | Discount factor for future rewards |
| `tau` | 0.01 | Soft update coefficient for target networks |
| `batch_size` | 1024 | Number of transitions sampled per training step |
| `buffer_size` | 1e6 | Replay buffer capacity |
| `hidden_dim` | 64 | Number of neurons in hidden layers |
| `noise_std_init` | 0.2 | Initial standard deviation for exploration noise |
| `noise_std_min` | 0.05 | Minimum standard deviation for exploration noise |
| `noise_decay_steps` | 3e5 | Steps over which noise decays to minimum |
| `use_grad_clip` | True | Whether to apply gradient clipping |
| `use_orthogonal_init` | True | Whether to use orthogonal weight initialization |

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-131]()

## Model Persistence

The `save_model` method saves the trained actor network parameters to disk:

**Method Signature:**
```python
save_model(self, env_name, algorithm, number, total_steps, agent_id)
```

**Save Path Format:**
```
./model/{env_name}/{algorithm}_actor_number_{number}_step_{steps}k_agent_{agent_id}.pth
```

Only the actor network is saved since it's used for decentralized execution during deployment. The critic is only needed during training.

**Sources:** [4.MADDPG_MATD3_MPE/maddpg.py:71-72]()

---

# Page: MATD3 Implementation

# MATD3 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py](4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py)
- [4.MADDPG_MATD3_MPE/matd3.py](4.MADDPG_MATD3_MPE/matd3.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the Multi-Agent Twin Delayed Deep Deterministic Policy Gradient (MATD3) algorithm implementation. MATD3 extends the MADDPG algorithm with three key stabilization techniques from the single-agent TD3 algorithm: twin critics with clipped double Q-learning, target policy smoothing, and delayed policy updates.

The MATD3 implementation is located in the `4.MADDPG_MATD3_MPE` directory and is designed for continuous action spaces in the MPE environment. For the base MADDPG implementation details, see [5.1](#5.1). For the shared network architectures, see [5.3](#5.3). For the replay buffer mechanism, see [5.4](#5.4).

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:1-88](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:1-144]()

## Algorithm Overview

MATD3 is an off-policy actor-critic algorithm that addresses the overestimation bias problem in MADDPG by incorporating three stabilization mechanisms from TD3. Each agent maintains an individual actor network for decentralized execution and uses centralized critics that observe all agents' observations and actions during training.

### Key Improvements Over MADDPG

| Feature | MADDPG | MATD3 |
|---------|--------|-------|
| Critic Networks | Single Q-network | Twin Q-networks (Q1, Q2) |
| Target Q Computation | Direct target action | Target action + smoothing noise |
| Q-Value Selection | Single Q-value | Minimum of Q1 and Q2 (clipped) |
| Actor Update Frequency | Every training step | Every `policy_update_freq` steps |
| Target Network Updates | Every training step | Only when actor updates |

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:8-88]()

## MATD3 Class Architecture

```mermaid
graph TB
    subgraph "MATD3 Agent Instance"
        MATD3["MATD3<br/>(matd3.py)"]
        
        subgraph "Actor Networks"
            Actor["Actor<br/>self.actor"]
            ActorTarget["Actor Target<br/>self.actor_target"]
        end
        
        subgraph "Critic Networks"
            Critic["Critic_MATD3<br/>self.critic<br/>(contains Q1 and Q2)"]
            CriticTarget["Critic_MATD3 Target<br/>self.critic_target<br/>(contains Q1 and Q2)"]
        end
        
        subgraph "Optimizers"
            ActorOpt["Actor Optimizer<br/>self.actor_optimizer"]
            CriticOpt["Critic Optimizer<br/>self.critic_optimizer"]
        end
        
        subgraph "Hyperparameters"
            PolicyNoise["policy_noise<br/>Target smoothing noise std"]
            NoiseClip["noise_clip<br/>Max smoothing noise"]
            PolicyFreq["policy_update_freq<br/>Delayed update frequency"]
            ActorPtr["actor_pointer<br/>Update counter"]
        end
    end
    
    MATD3 --> Actor
    MATD3 --> ActorTarget
    MATD3 --> Critic
    MATD3 --> CriticTarget
    MATD3 --> ActorOpt
    MATD3 --> CriticOpt
    
    ActorOpt -.->|optimizes| Actor
    CriticOpt -.->|optimizes| Critic
    
    Actor -.->|soft update via tau| ActorTarget
    Critic -.->|soft update via tau| CriticTarget
```

The `MATD3` class is instantiated once per agent with a unique `agent_id`. Each instance maintains its own actor and critic networks along with their target network copies. The class is initialized with environment-specific dimensions and algorithm hyperparameters from the argument parser.

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:8-30]()

### Initialization Parameters

The `MATD3.__init__()` method accepts the following key parameters:

```
args: Argument object containing:
  - N: Number of agents in the environment
  - action_dim_n[agent_id]: Action dimension for this agent
  - max_action: Maximum action value (for clipping)
  - lr_a: Actor learning rate
  - lr_c: Critic learning rate
  - gamma: Discount factor
  - tau: Soft update coefficient
  - use_grad_clip: Whether to apply gradient clipping
  - policy_noise: Standard deviation for target policy smoothing
  - noise_clip: Maximum absolute value for smoothing noise
  - policy_update_freq: Actor update frequency (e.g., 2 means every 2 critic updates)

agent_id: Integer identifying this agent
```

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:9-30](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-136]()

## Three Stabilization Techniques

### Trick 1: Target Policy Smoothing

Target policy smoothing reduces the exploitation of Q-function errors by adding noise to the target actions. This smoothing prevents the actor from exploiting narrow peaks in the Q-function.

```mermaid
graph LR
    subgraph "Target Action Generation"
        ObsNext["batch_obs_next_n<br/>(next observations)"]
        ActorTarget["actor_target(obs_next)"]
        Action["batch_a_next"]
        Noise["Gaussian Noise<br/>N(0, policy_noise)"]
        Clipped["noise.clamp<br/>(-noise_clip, noise_clip)"]
        Final["(batch_a_next + noise).clamp<br/>(-max_action, max_action)"]
    end
    
    ObsNext --> ActorTarget
    ActorTarget --> Action
    Noise --> Clipped
    Action --> Final
    Clipped --> Final
```

The smoothing process occurs at [matd3.py:45-51]():
1. Each agent's target actor generates next actions: `batch_a_next = agent_n[i].actor_target(batch_obs_next_n[i])`
2. Gaussian noise is sampled: `noise = torch.randn_like(batch_a_next) * self.policy_noise`
3. Noise is clipped: `noise.clamp(-self.noise_clip, self.noise_clip)`
4. Noise is added and actions are clipped: `(batch_a_next + noise).clamp(-self.max_action, self.max_action)`

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:45-51]()

### Trick 2: Clipped Double Q-Learning

MATD3 uses two independent Q-networks and takes the minimum Q-value for the target computation. This reduces overestimation bias by preventing the algorithm from exploiting overestimated Q-values.

```mermaid
graph TB
    subgraph "Twin Critic Architecture"
        ObsNext["batch_obs_next_n"]
        ActNext["batch_a_next_n<br/>(with smoothing noise)"]
        
        CriticTarget["self.critic_target"]
        
        Q1Next["Q1_next"]
        Q2Next["Q2_next"]
        
        Min["torch.min(Q1_next, Q2_next)"]
        
        Reward["batch_r_n[agent_id]"]
        Done["batch_done_n[agent_id]"]
        Gamma["gamma"]
        
        TargetQ["target_Q = r + gamma * (1 - done) * min(Q1, Q2)"]
    end
    
    ObsNext --> CriticTarget
    ActNext --> CriticTarget
    CriticTarget --> Q1Next
    CriticTarget --> Q2Next
    Q1Next --> Min
    Q2Next --> Min
    Min --> TargetQ
    Reward --> TargetQ
    Done --> TargetQ
    Gamma --> TargetQ
```

The twin critics are utilized at [matd3.py:53-55]():
```
Q1_next, Q2_next = self.critic_target(batch_obs_next_n, batch_a_next_n)
target_Q = batch_r_n[self.agent_id] + self.gamma * (1 - batch_done_n[self.agent_id]) * torch.min(Q1_next, Q2_next)
```

Both current Q-networks are updated with the same target:
```
current_Q1, current_Q2 = self.critic(batch_obs_n, batch_a_n)
critic_loss = F.mse_loss(current_Q1, target_Q) + F.mse_loss(current_Q2, target_Q)
```

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:53-65]()

### Trick 3: Delayed Policy Updates

The actor network and target networks are updated less frequently than the critic networks. This allows the critic to converge more reliably before the actor changes its policy, reducing the correlation between the policy and Q-function updates.

```mermaid
graph TB
    Start["train() called"]
    IncPtr["actor_pointer += 1"]
    UpdateCritic["Update both critics<br/>with MSE loss"]
    CheckFreq{"actor_pointer %<br/>policy_update_freq == 0?"}
    UpdateActor["Update actor<br/>using Q1 gradient"]
    SoftUpdate["Soft update all<br/>target networks<br/>(tau)"]
    End["Return"]
    
    Start --> IncPtr
    IncPtr --> UpdateCritic
    UpdateCritic --> CheckFreq
    CheckFreq -->|Yes| UpdateActor
    CheckFreq -->|No| End
    UpdateActor --> SoftUpdate
    SoftUpdate --> End
```

The delayed update mechanism at [matd3.py:67-84]():
1. `self.actor_pointer` increments every training call
2. Critic is updated every call
3. Actor updates only when `self.actor_pointer % self.policy_update_freq == 0`
4. Target networks update only when actor updates

Default `policy_update_freq` is 2, meaning the actor updates every 2 critic updates.

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:22, 40, 67-84](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:135]()

## Training Workflow

```mermaid
graph TB
    Sample["replay_buffer.sample()<br/>Returns batch_obs_n, batch_a_n,<br/>batch_r_n, batch_obs_next_n, batch_done_n"]
    
    subgraph "Compute Target Q (no_grad)"
        GenTargetAct["Generate target actions<br/>for all N agents<br/>with policy smoothing"]
        ComputeQ["critic_target(obs_next, a_next)<br/>Returns Q1_next, Q2_next"]
        MinQ["target_Q = r + gamma * (1 - done) * min(Q1_next, Q2_next)"]
    end
    
    subgraph "Update Critics"
        ComputeCurrent["critic(obs, a)<br/>Returns current_Q1, current_Q2"]
        CriticLoss["critic_loss =<br/>MSE(Q1, target_Q) + MSE(Q2, target_Q)"]
        OptimizeCritic["critic_optimizer.step()"]
    end
    
    CheckDelay{"actor_pointer %<br/>policy_update_freq == 0?"}
    
    subgraph "Update Actor (Delayed)"
        ReselectAction["batch_a_n[agent_id] =<br/>actor(batch_obs_n[agent_id])"]
        ActorLoss["actor_loss = -critic.Q1(obs, a).mean()"]
        OptimizeActor["actor_optimizer.step()"]
        SoftUpdate["Soft update<br/>actor_target, critic_target"]
    end
    
    Sample --> GenTargetAct
    GenTargetAct --> ComputeQ
    ComputeQ --> MinQ
    MinQ --> ComputeCurrent
    ComputeCurrent --> CriticLoss
    CriticLoss --> OptimizeCritic
    OptimizeCritic --> CheckDelay
    CheckDelay -->|Yes| ReselectAction
    CheckDelay -->|No| End["Return"]
    ReselectAction --> ActorLoss
    ActorLoss --> OptimizeActor
    OptimizeActor --> SoftUpdate
    SoftUpdate --> End
```

The `MATD3.train()` method implements the complete training step:

1. **Sample batch** [matd3.py:41](): Extract transitions from replay buffer
2. **Compute target Q** [matd3.py:44-55](): Generate smoothed target actions, compute twin Q-values, take minimum
3. **Update critics** [matd3.py:57-65](): Compute current Q-values, calculate loss, optimize
4. **Conditionally update actor** [matd3.py:67-84](): If update counter matches frequency, update actor and targets

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:39-84]()

## Action Selection

The `choose_action()` method implements decentralized action selection for execution:

```mermaid
graph LR
    Obs["obs (numpy array)"]
    ToTensor["torch.tensor(obs)<br/>unsqueeze to (1, obs_dim)"]
    Actor["self.actor(obs_tensor)"]
    ToNumpy["a.data.numpy().flatten()"]
    AddNoise["a + N(0, noise_std)"]
    Clip["clip(-max_action, max_action)"]
    Return["Return action"]
    
    Obs --> ToTensor
    ToTensor --> Actor
    Actor --> ToNumpy
    ToNumpy --> AddNoise
    AddNoise --> Clip
    Clip --> Return
```

Implementation at [matd3.py:33-37]():
```
obs = torch.unsqueeze(torch.tensor(obs, dtype=torch.float), 0)
a = self.actor(obs).data.numpy().flatten()
a = (a + np.random.normal(0, noise_std, size=self.action_dim)).clip(-self.max_action, self.max_action)
return a
```

During training, `noise_std` is decayed from `noise_std_init` (0.2) to `noise_std_min` (0.05). During evaluation, `noise_std=0` is used for deterministic action selection.

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:33-37](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:60, 92, 122-125]()

## Integration with Training Loop

The `Runner` class in the main script manages MATD3 agent instantiation and training:

```mermaid
graph TB
    Init["Runner.__init__()<br/>Create environment, agents, replay buffer"]
    Reset["env.reset()"]
    
    subgraph "Episode Loop (episode_limit steps)"
        ChooseAction["Each agent.choose_action(obs, noise_std)<br/>with exploration noise"]
        Step["env.step(actions)"]
        Store["replay_buffer.store_transition()"]
        CheckBuffer{"buffer.current_size ><br/>batch_size?"}
        Train["Each agent.train(replay_buffer, agent_n)"]
        CheckEval{"total_steps %<br/>evaluate_freq == 0?"}
        Evaluate["evaluate_policy()<br/>with noise_std=0"]
        DecayNoise["Decay noise_std"]
        CheckDone{"all(done_n)?"}
    end
    
    Init --> Reset
    Reset --> ChooseAction
    ChooseAction --> Step
    Step --> Store
    Store --> DecayNoise
    DecayNoise --> CheckBuffer
    CheckBuffer -->|Yes| Train
    CheckBuffer -->|No| CheckEval
    Train --> CheckEval
    CheckEval -->|Yes| Evaluate
    CheckEval -->|No| CheckDone
    Evaluate --> CheckDone
    CheckDone -->|Yes| Reset
    CheckDone -->|No| ChooseAction
```

Key aspects of the integration:

1. **Agent Creation** [MADDPG_MATD3_main.py:37-39](): `self.agent_n = [MATD3(args, agent_id) for agent_id in range(args.N)]`
2. **Action Selection** [MADDPG_MATD3_main.py:60](): Each agent chooses actions independently with exploration noise
3. **Training Trigger** [MADDPG_MATD3_main.py:72-75](): Each agent trains individually when buffer exceeds batch size
4. **Agent Communication** [MADDPG_MATD3_main.py:75](): The entire `agent_n` list is passed to each agent's `train()` method for centralized critic access

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:12-108]()

## Hyperparameter Configuration

Default MATD3 hyperparameters from [MADDPG_MATD3_main.py:111-136]():

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `algorithm` | "MATD3" | Algorithm selection |
| `buffer_size` | 1e6 | Replay buffer capacity |
| `batch_size` | 1024 | Training batch size |
| `hidden_dim` | 64 | Neural network hidden layer size |
| `lr_a` | 5e-4 | Actor learning rate |
| `lr_c` | 5e-4 | Critic learning rate |
| `gamma` | 0.95 | Discount factor |
| `tau` | 0.01 | Soft update coefficient |
| `noise_std_init` | 0.2 | Initial exploration noise std |
| `noise_std_min` | 0.05 | Minimum exploration noise std |
| `noise_decay_steps` | 3e5 | Steps to decay noise to minimum |
| `use_noise_decay` | True | Enable noise decay |
| `use_orthogonal_init` | True | Use orthogonal weight initialization |
| `use_grad_clip` | True | Clip gradients to max norm 10.0 |
| `policy_noise` | 0.2 | Target policy smoothing noise std |
| `noise_clip` | 0.5 | Maximum absolute smoothing noise |
| `policy_update_freq` | 2 | Actor updates every N critic updates |

The last three parameters (`policy_noise`, `noise_clip`, `policy_update_freq`) are specific to MATD3 and implement the three stabilization tricks.

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-136]()

## Model Persistence

The `save_model()` method saves only the actor network parameters:

```
torch.save(self.actor.state_dict(), 
    "./model/{}/{}_actor_number_{}_step_{}k_agent_{}.pth".format(
        env_name, algorithm, number, int(total_steps / 1000), agent_id))
```

Models are saved during evaluation at regular intervals. The critic networks are not saved as they are only used during training and not needed for execution.

**Sources:** [4.MADDPG_MATD3_MPE/matd3.py:86-87](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:106-107]()

---

# Page: Network Architectures

# Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [4.MADDPG_MATD3_MPE/networks.py](4.MADDPG_MATD3_MPE/networks.py)

</details>



## Purpose and Scope

This document describes the neural network architectures implemented in the `4.MADDPG_MATD3_MPE/networks.py` module. These architectures define the actor and critic networks used by MADDPG and MATD3 algorithms for continuous control in multi-agent environments.

The networks follow the Centralized Training with Decentralized Execution (CTDE) paradigm:
- **Actor networks** are agent-specific and decentralized, producing continuous actions based on individual observations
- **Critic networks** are centralized, evaluating joint states and actions from all agents

For information about how these networks are used within the MADDPG and MATD3 training processes, see sections [5.1](#5.1) and [5.2](#5.2).

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:1-101]()

---

## Architecture Overview

The module implements three primary network classes that realize the CTDE paradigm for deterministic policy gradient methods:

```mermaid
graph TB
    subgraph "CTDE Network Architecture"
        subgraph "Decentralized Execution"
            Actor["Actor<br/>(class Actor)"]
            Agent1["Agent 1<br/>obs → Actor → action"]
            Agent2["Agent 2<br/>obs → Actor → action"]
            AgentN["Agent N<br/>obs → Actor → action"]
        end
        
        subgraph "Centralized Training - MADDPG"
            CriticMADDPG["Critic_MADDPG<br/>(class Critic_MADDPG)"]
            AllObs1["All Observations"]
            AllActions1["All Actions"]
            QValue1["Q-value"]
            
            AllObs1 --> CriticMADDPG
            AllActions1 --> CriticMADDPG
            CriticMADDPG --> QValue1
        end
        
        subgraph "Centralized Training - MATD3"
            CriticMATD3["Critic_MATD3<br/>(class Critic_MATD3)"]
            AllObs2["All Observations"]
            AllActions2["All Actions"]
            Q1["Q1-value"]
            Q2["Q2-value"]
            
            AllObs2 --> CriticMATD3
            AllActions2 --> CriticMATD3
            CriticMATD3 --> Q1
            CriticMATD3 --> Q2
        end
    end
    
    Actor -.->|"instantiated per agent"| Agent1
    Actor -.->|"instantiated per agent"| Agent2
    Actor -.->|"instantiated per agent"| AgentN
```

**Diagram: Network Class Organization in CTDE Framework**

The architecture consists of:
- **`Actor` class**: Individual policy networks, one instance per agent
- **`Critic_MADDPG` class**: Single centralized critic for MADDPG algorithm
- **`Critic_MATD3` class**: Double centralized critics for MATD3 algorithm

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:15-101]()

---

## Actor Network

The `Actor` class implements a decentralized policy network that maps an individual agent's observation to a continuous action.

### Architecture Specification

```mermaid
graph LR
    Input["obs<br/>(dim: obs_dim_n[agent_id])"]
    FC1["fc1<br/>Linear Layer<br/>(obs_dim → hidden_dim)"]
    ReLU1["ReLU"]
    FC2["fc2<br/>Linear Layer<br/>(hidden_dim → hidden_dim)"]
    ReLU2["ReLU"]
    FC3["fc3<br/>Linear Layer<br/>(hidden_dim → action_dim_n[agent_id])"]
    Tanh["Tanh"]
    Scale["Multiply by max_action"]
    Output["action<br/>(dim: action_dim_n[agent_id])"]
    
    Input --> FC1
    FC1 --> ReLU1
    ReLU1 --> FC2
    FC2 --> ReLU2
    ReLU2 --> FC3
    FC3 --> Tanh
    Tanh --> Scale
    Scale --> Output
```

**Diagram: Actor Network Layer-by-Layer Data Flow**

### Network Layers

| Layer | Type | Input Dimension | Output Dimension | Activation |
|-------|------|----------------|------------------|------------|
| `fc1` | Linear | `args.obs_dim_n[agent_id]` | `args.hidden_dim` | ReLU |
| `fc2` | Linear | `args.hidden_dim` | `args.hidden_dim` | ReLU |
| `fc3` | Linear | `args.hidden_dim` | `args.action_dim_n[agent_id]` | Tanh + Scale |

### Implementation Details

The `Actor.__init__` method initializes agent-specific networks using the `agent_id` parameter to determine input and output dimensions [4.MADDPG_MATD3_MPE/networks.py:16-26](). This design allows heterogeneous agents with different observation and action spaces.

The `Actor.forward` method applies the following transformation [4.MADDPG_MATD3_MPE/networks.py:28-33]():
```
x → fc1 → ReLU → fc2 → ReLU → fc3 → Tanh → multiply by max_action → a
```

The `max_action` scaling ensures output actions are bounded within `[-max_action, max_action]`, which is essential for continuous control environments [4.MADDPG_MATD3_MPE/networks.py:18,31]().

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:15-33]()

---

## Critic_MADDPG Network

The `Critic_MADDPG` class implements a centralized critic that evaluates the global Q-value by considering all agents' observations and actions.

### Architecture Specification

```mermaid
graph TB
    subgraph "Input Processing"
        ObsList["s (list)<br/>Each agent's observation"]
        ActionList["a (list)<br/>Each agent's action"]
        CatObs["torch.cat(s, dim=1)<br/>Concatenated observations"]
        CatAction["torch.cat(a, dim=1)<br/>Concatenated actions"]
        CatAll["torch.cat([s, a], dim=1)<br/>s_a tensor"]
    end
    
    subgraph "Network Layers"
        FC1["fc1<br/>Linear Layer<br/>(sum(obs_dim_n) + sum(action_dim_n) → hidden_dim)"]
        ReLU1["ReLU"]
        FC2["fc2<br/>Linear Layer<br/>(hidden_dim → hidden_dim)"]
        ReLU2["ReLU"]
        FC3["fc3<br/>Linear Layer<br/>(hidden_dim → 1)"]
    end
    
    QValue["q<br/>(scalar Q-value)"]
    
    ObsList --> CatObs
    ActionList --> CatAction
    CatObs --> CatAll
    CatAction --> CatAll
    CatAll --> FC1
    FC1 --> ReLU1
    ReLU1 --> FC2
    FC2 --> ReLU2
    ReLU2 --> FC3
    FC3 --> QValue
```

**Diagram: Critic_MADDPG Network Architecture and Input Concatenation**

### Network Layers

| Layer | Type | Input Dimension | Output Dimension | Activation |
|-------|------|----------------|------------------|------------|
| `fc1` | Linear | `sum(args.obs_dim_n) + sum(args.action_dim_n)` | `args.hidden_dim` | ReLU |
| `fc2` | Linear | `args.hidden_dim` | `args.hidden_dim` | ReLU |
| `fc3` | Linear | `args.hidden_dim` | 1 | None |

### Implementation Details

The `Critic_MADDPG` network processes centralized information by concatenating all observations and all actions [4.MADDPG_MATD3_MPE/networks.py:48-51]():

1. Concatenate all agent observations: `s = torch.cat(s, dim=1)`
2. Concatenate all agent actions: `a = torch.cat(a, dim=1)`
3. Concatenate states and actions: `s_a = torch.cat([s, a], dim=1)`

The concatenated tensor `s_a` has dimension `sum(obs_dim_n) + sum(action_dim_n)`, representing the global state-action information [4.MADDPG_MATD3_MPE/networks.py:39]().

The network outputs a single scalar Q-value representing the expected return for the joint state-action pair [4.MADDPG_MATD3_MPE/networks.py:53-56]().

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:36-56]()

---

## Critic_MATD3 Network

The `Critic_MATD3` class implements double centralized critics to address overestimation bias in value estimation, a key component of the TD3 algorithm extension to multi-agent settings.

### Architecture Specification

```mermaid
graph TB
    subgraph "Input Processing"
        ObsList["s (list)<br/>Each agent's observation"]
        ActionList["a (list)<br/>Each agent's action"]
        CatObs["torch.cat(s, dim=1)"]
        CatAction["torch.cat(a, dim=1)"]
        CatAll["torch.cat([s, a], dim=1)<br/>s_a tensor"]
    end
    
    subgraph "Critic Network 1"
        FC1_1["fc1<br/>Linear Layer"]
        ReLU1_1["ReLU"]
        FC2_1["fc2<br/>Linear Layer"]
        ReLU2_1["ReLU"]
        FC3_1["fc3<br/>Linear Layer"]
        Q1Out["q1<br/>(scalar)"]
    end
    
    subgraph "Critic Network 2"
        FC1_2["fc4<br/>Linear Layer"]
        ReLU1_2["ReLU"]
        FC2_2["fc5<br/>Linear Layer"]
        ReLU2_2["ReLU"]
        FC3_2["fc6<br/>Linear Layer"]
        Q2Out["q2<br/>(scalar)"]
    end
    
    ObsList --> CatObs
    ActionList --> CatAction
    CatObs --> CatAll
    CatAction --> CatAll
    
    CatAll --> FC1_1
    FC1_1 --> ReLU1_1
    ReLU1_1 --> FC2_1
    FC2_1 --> ReLU2_1
    ReLU2_1 --> FC3_1
    FC3_1 --> Q1Out
    
    CatAll --> FC1_2
    FC1_2 --> ReLU1_2
    ReLU1_2 --> FC2_2
    FC2_2 --> ReLU2_2
    ReLU2_2 --> FC3_2
    FC3_2 --> Q2Out
```

**Diagram: Critic_MATD3 Double Critic Architecture**

### Network Layers

The `Critic_MATD3` class maintains two independent critic networks with identical architecture:

**First Critic:**

| Layer | Type | Input Dimension | Output Dimension | Activation |
|-------|------|----------------|------------------|------------|
| `fc1` | Linear | `sum(args.obs_dim_n) + sum(args.action_dim_n)` | `args.hidden_dim` | ReLU |
| `fc2` | Linear | `args.hidden_dim` | `args.hidden_dim` | ReLU |
| `fc3` | Linear | `args.hidden_dim` | 1 | None |

**Second Critic:**

| Layer | Type | Input Dimension | Output Dimension | Activation |
|-------|------|----------------|------------------|------------|
| `fc4` | Linear | `sum(args.obs_dim_n) + sum(args.action_dim_n)` | `args.hidden_dim` | ReLU |
| `fc5` | Linear | `args.hidden_dim` | `args.hidden_dim` | ReLU |
| `fc6` | Linear | `args.hidden_dim` | 1 | None |

### Implementation Details

The `Critic_MATD3` class defines two sets of fully connected layers [4.MADDPG_MATD3_MPE/networks.py:62-68]():
- First critic: `fc1`, `fc2`, `fc3`
- Second critic: `fc4`, `fc5`, `fc6`

The `forward` method computes both Q-values simultaneously [4.MADDPG_MATD3_MPE/networks.py:78-90]():
```
Input concatenation (same as Critic_MADDPG)
q1 = fc3(ReLU(fc2(ReLU(fc1(s_a)))))
q2 = fc6(ReLU(fc5(ReLU(fc4(s_a)))))
return q1, q2
```

The `Q1` method provides access to only the first critic's output, used during policy updates to avoid computational overhead [4.MADDPG_MATD3_MPE/networks.py:92-100]():
```
q1 = fc3(ReLU(fc2(ReLU(fc1(s_a)))))
return q1
```

This separation allows the algorithm to:
- Use both critics during critic training to reduce overestimation
- Use only `Q1` during actor updates for efficiency

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:59-100]()

---

## Weight Initialization

The module implements an optional orthogonal initialization strategy for improved training stability.

### Initialization Function

```mermaid
graph LR
    Layer["Network Layer<br/>(nn.Module)"]
    OrthoInit["orthogonal_init(layer, gain=1.0)"]
    CheckParam["Iterate parameters"]
    IsBias{"Parameter<br/>name contains<br/>'bias'?"}
    IsWeight{"Parameter<br/>name contains<br/>'weight'?"}
    SetBiasZero["nn.init.constant_(param, 0)"]
    SetWeightOrtho["nn.init.orthogonal_(param, gain)"]
    
    Layer --> OrthoInit
    OrthoInit --> CheckParam
    CheckParam --> IsBias
    IsBias -->|Yes| SetBiasZero
    IsBias -->|No| IsWeight
    IsWeight -->|Yes| SetWeightOrtho
```

**Diagram: orthogonal_init Function Logic Flow**

### Implementation Details

The `orthogonal_init` function [4.MADDPG_MATD3_MPE/networks.py:6-11]() applies:
- **Bias initialization**: All bias parameters set to 0
- **Weight initialization**: All weight parameters initialized using orthogonal initialization with specified gain

This initialization is applied conditionally based on `args.use_orthogonal_init` flag:

| Network Class | Layers Initialized | Code Location |
|---------------|-------------------|---------------|
| `Actor` | `fc1`, `fc2`, `fc3` | [4.MADDPG_MATD3_MPE/networks.py:22-26]() |
| `Critic_MADDPG` | `fc1`, `fc2`, `fc3` | [4.MADDPG_MATD3_MPE/networks.py:42-46]() |
| `Critic_MATD3` | `fc1`, `fc2`, `fc3`, `fc4`, `fc5`, `fc6` | [4.MADDPG_MATD3_MPE/networks.py:69-76]() |

Orthogonal initialization helps maintain gradient flow and can improve training stability, particularly in deep networks or recurrent architectures.

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:6-11,22-26,42-46,69-76]()

---

## Agent-Specific Dimensionality

The network architectures accommodate heterogeneous agents through agent-specific dimension handling.

### Dimension Parameters

```mermaid
graph TB
    subgraph "Configuration (args)"
        ObsDimN["obs_dim_n<br/>(list of observation dimensions)"]
        ActionDimN["action_dim_n<br/>(list of action dimensions)"]
        HiddenDim["hidden_dim<br/>(scalar hidden layer size)"]
        NumAgents["N<br/>(number of agents)"]
    end
    
    subgraph "Actor Networks"
        Actor0["Actor(agent_id=0)<br/>Input: obs_dim_n[0]<br/>Output: action_dim_n[0]"]
        Actor1["Actor(agent_id=1)<br/>Input: obs_dim_n[1]<br/>Output: action_dim_n[1]"]
        ActorN["Actor(agent_id=N-1)<br/>Input: obs_dim_n[N-1]<br/>Output: action_dim_n[N-1]"]
    end
    
    subgraph "Critic Networks"
        CriticInput["Input Dimension:<br/>sum(obs_dim_n) + sum(action_dim_n)"]
        CriticOutput["Output: 1 (Q-value)"]
    end
    
    ObsDimN -.->|"indexes by agent_id"| Actor0
    ObsDimN -.->|"indexes by agent_id"| Actor1
    ObsDimN -.->|"indexes by agent_id"| ActorN
    ActionDimN -.->|"indexes by agent_id"| Actor0
    ActionDimN -.->|"indexes by agent_id"| Actor1
    ActionDimN -.->|"indexes by agent_id"| ActorN
    
    ObsDimN -.->|"sum of all"| CriticInput
    ActionDimN -.->|"sum of all"| CriticInput
    HiddenDim -.-> Actor0
    HiddenDim -.-> Actor1
    HiddenDim -.-> ActorN
    HiddenDim -.-> CriticInput
```

**Diagram: Dimension Handling for Heterogeneous Agents**

### Dimension Usage

| Component | Input Dimension | Output Dimension | Notes |
|-----------|----------------|------------------|-------|
| `Actor` (agent i) | `obs_dim_n[i]` | `action_dim_n[i]` | Agent-specific dimensions |
| `Critic_MADDPG` | `sum(obs_dim_n) + sum(action_dim_n)` | 1 | Centralized global input |
| `Critic_MATD3` | `sum(obs_dim_n) + sum(action_dim_n)` | 2 (q1, q2) | Centralized global input, double output |

The `agent_id` parameter in the `Actor.__init__` method enables indexing into dimension lists [4.MADDPG_MATD3_MPE/networks.py:16-21](). This design supports:
- **Homogeneous agents**: All elements in `obs_dim_n` and `action_dim_n` are identical
- **Heterogeneous agents**: Different agents can have different observation and action spaces

The centralized critics sum dimensions across all agents [4.MADDPG_MATD3_MPE/networks.py:39,62](), creating a global state-action representation that captures joint information necessary for centralized training.

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:16-21,39,62]()

---

## Network Summary

The following table summarizes the key characteristics of each network class:

| Network Class | Purpose | Input | Output | Key Features |
|---------------|---------|-------|--------|--------------|
| `Actor` | Decentralized policy | Agent observation | Continuous action | Agent-specific, Tanh bounded output |
| `Critic_MADDPG` | Centralized value estimation | All obs + all actions | Single Q-value | Single critic network |
| `Critic_MATD3` | Centralized value estimation | All obs + all actions | Two Q-values (q1, q2) | Double critics, separate `Q1()` method |

All networks:
- Use 3-layer fully connected architectures
- Support configurable `hidden_dim` parameter
- Include optional orthogonal initialization
- Process inputs through ReLU activations (except final layer)

**Sources:** [4.MADDPG_MATD3_MPE/networks.py:1-101]()

---

# Page: Replay Buffer

# Replay Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [4.MADDPG_MATD3_MPE/replay_buffer.py](4.MADDPG_MATD3_MPE/replay_buffer.py)

</details>



## Purpose and Scope

This document describes the `ReplayBuffer` class, which provides experience storage and sampling functionality for off-policy multi-agent reinforcement learning algorithms. The replay buffer is a critical component of MADDPG and MATD3 implementations, enabling experience replay—a technique where agents learn from past experiences stored in memory rather than only from the most recent transitions.

For information about how the replay buffer is used within MADDPG and MATD3 training workflows, see [MADDPG Implementation](#5.1) and [MATD3 Implementation](#5.2). For details on the network architectures that consume sampled batches, see [Network Architectures](#5.3).

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:1-41]()

---

## Replay Buffer Overview

The `ReplayBuffer` class implements a circular buffer that stores multi-agent transition tuples. Each transition consists of observations, actions, rewards, next observations, and done flags for all N agents in the environment. The buffer supports two primary operations: storing new transitions and randomly sampling batches for training.

### Key Characteristics

| Property | Description |
|----------|-------------|
| **Storage Type** | Circular buffer with fixed capacity |
| **Data Structure** | Per-agent numpy arrays for each transition component |
| **Sampling Strategy** | Uniform random sampling without replacement |
| **Output Format** | PyTorch tensors suitable for neural network training |
| **Multi-Agent Support** | Separate storage arrays for each agent |

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:5-19]()

---

## ReplayBuffer Class Structure

```mermaid
classDiagram
    class ReplayBuffer {
        +int N
        +int buffer_size
        +int batch_size
        +int count
        +int current_size
        +list buffer_obs_n
        +list buffer_a_n
        +list buffer_r_n
        +list buffer_s_next_n
        +list buffer_done_n
        +__init__(args)
        +store_transition(obs_n, a_n, r_n, obs_next_n, done_n)
        +sample() tuple
    }
    
    class Args {
        +int N
        +int buffer_size
        +int batch_size
        +list obs_dim_n
        +list action_dim_n
    }
    
    ReplayBuffer --> Args : "initialized with"
```

### Initialization Parameters

The `ReplayBuffer.__init__()` method accepts an `args` object with the following attributes:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `args.N` | int | Number of agents in the environment |
| `args.buffer_size` | int | Maximum number of transitions to store |
| `args.batch_size` | int | Number of transitions to sample per batch |
| `args.obs_dim_n` | list | Observation dimensions for each agent |
| `args.action_dim_n` | list | Action dimensions for each agent |

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:6-18]()

---

## Multi-Agent Data Storage Structure

The replay buffer maintains separate storage arrays for each agent, organized as lists of numpy arrays. This design accommodates heterogeneous agents with different observation and action dimensions.

```mermaid
graph TB
    subgraph "ReplayBuffer Internal Storage"
        direction TB
        
        BufferObsN["buffer_obs_n<br/>[Agent0Array, Agent1Array, ..., AgentN-1Array]"]
        BufferAN["buffer_a_n<br/>[Agent0Array, Agent1Array, ..., AgentN-1Array]"]
        BufferRN["buffer_r_n<br/>[Agent0Array, Agent1Array, ..., AgentN-1Array]"]
        BufferSNextN["buffer_s_next_n<br/>[Agent0Array, Agent1Array, ..., AgentN-1Array]"]
        BufferDoneN["buffer_done_n<br/>[Agent0Array, Agent1Array, ..., AgentN-1Array]"]
    end
    
    subgraph "Per-Agent Array Structure"
        Agent0Obs["Agent 0: np.array(buffer_size, obs_dim_n[0])"]
        Agent1Obs["Agent 1: np.array(buffer_size, obs_dim_n[1])"]
        AgentNObs["Agent N-1: np.array(buffer_size, obs_dim_n[N-1])"]
    end
    
    BufferObsN --> Agent0Obs
    BufferObsN --> Agent1Obs
    BufferObsN --> AgentNObs
```

### Storage Allocation

During initialization, the buffer allocates numpy arrays for each agent [4.MADDPG_MATD3_MPE/replay_buffer.py:13-18]():

- `buffer_obs_n[agent_id]`: Shape `(buffer_size, obs_dim_n[agent_id])`
- `buffer_a_n[agent_id]`: Shape `(buffer_size, action_dim_n[agent_id])`
- `buffer_r_n[agent_id]`: Shape `(buffer_size, 1)`
- `buffer_s_next_n[agent_id]`: Shape `(buffer_size, obs_dim_n[agent_id])`
- `buffer_done_n[agent_id]`: Shape `(buffer_size, 1)`

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:12-18]()

---

## Circular Buffer Mechanism

The replay buffer implements a circular (ring) buffer where new transitions overwrite the oldest entries once capacity is reached. This is managed by two counters:

| Counter | Purpose |
|---------|---------|
| `count` | Current write position (0 to buffer_size-1) |
| `current_size` | Number of valid transitions stored (0 to buffer_size) |

```mermaid
graph LR
    subgraph "Circular Buffer Operation"
        Count["count = (count + 1) % buffer_size"]
        CurrentSize["current_size = min(current_size + 1, buffer_size)"]
        
        WritePos["Write Position:<br/>buffer[count] = new_data"]
        Increment["After Write"]
        
        WritePos --> Increment
        Increment --> Count
        Increment --> CurrentSize
    end
    
    subgraph "Buffer States"
        NotFull["Not Full:<br/>current_size < buffer_size<br/>count advances linearly"]
        Full["Full:<br/>current_size = buffer_size<br/>count wraps around"]
    end
    
    CurrentSize -.-> NotFull
    CurrentSize -.-> Full
```

The modulo operation `(self.count + 1) % self.buffer_size` ensures the write position wraps to 0 after reaching the maximum size [4.MADDPG_MATD3_MPE/replay_buffer.py:27]().

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:27-28]()

---

## store_transition Method

The `store_transition()` method stores a complete multi-agent transition tuple in the buffer.

### Method Signature

```python
def store_transition(self, obs_n, a_n, r_n, obs_next_n, done_n)
```

### Parameters

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `obs_n` | list | [N agents] | Current observations for all agents |
| `a_n` | list | [N agents] | Actions taken by all agents |
| `r_n` | list | [N agents] | Rewards received by all agents |
| `obs_next_n` | list | [N agents] | Next observations for all agents |
| `done_n` | list | [N agents] | Episode termination flags for all agents |

### Storage Process

```mermaid
sequenceDiagram
    participant Caller
    participant ReplayBuffer
    participant buffer_obs_n
    participant buffer_a_n
    participant buffer_r_n
    participant buffer_s_next_n
    participant buffer_done_n
    
    Caller->>ReplayBuffer: store_transition(obs_n, a_n, r_n, obs_next_n, done_n)
    
    loop for agent_id in range(N)
        ReplayBuffer->>buffer_obs_n: buffer_obs_n[agent_id][count] = obs_n[agent_id]
        ReplayBuffer->>buffer_a_n: buffer_a_n[agent_id][count] = a_n[agent_id]
        ReplayBuffer->>buffer_r_n: buffer_r_n[agent_id][count] = r_n[agent_id]
        ReplayBuffer->>buffer_s_next_n: buffer_s_next_n[agent_id][count] = obs_next_n[agent_id]
        ReplayBuffer->>buffer_done_n: buffer_done_n[agent_id][count] = done_n[agent_id]
    end
    
    ReplayBuffer->>ReplayBuffer: count = (count + 1) % buffer_size
    ReplayBuffer->>ReplayBuffer: current_size = min(current_size + 1, buffer_size)
```

The method iterates through all agents, storing each component at the current `count` position [4.MADDPG_MATD3_MPE/replay_buffer.py:21-28]().

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:20-28]()

---

## sample Method

The `sample()` method randomly selects a batch of transitions from the buffer and converts them to PyTorch tensors for neural network training.

### Method Signature

```python
def sample(self) -> tuple
```

### Return Value

Returns a tuple of 5 lists, each containing N tensors (one per agent):

| Return Component | Type | Shape | Description |
|------------------|------|-------|-------------|
| `batch_obs_n` | list of tensors | [N x (batch_size, obs_dim)] | Observations |
| `batch_a_n` | list of tensors | [N x (batch_size, action_dim)] | Actions |
| `batch_r_n` | list of tensors | [N x (batch_size, 1)] | Rewards |
| `batch_obs_next_n` | list of tensors | [N x (batch_size, obs_dim)] | Next observations |
| `batch_done_n` | list of tensors | [N x (batch_size, 1)] | Done flags |

### Sampling Process

```mermaid
graph TB
    subgraph "sample() Method Flow"
        SelectIndices["np.random.choice(current_size, batch_size, replace=False)"]
        
        subgraph "For each agent"
            ExtractObs["Extract buffer_obs_n[agent_id][index]"]
            ExtractAction["Extract buffer_a_n[agent_id][index]"]
            ExtractReward["Extract buffer_r_n[agent_id][index]"]
            ExtractNext["Extract buffer_s_next_n[agent_id][index]"]
            ExtractDone["Extract buffer_done_n[agent_id][index]"]
            
            ConvertObs["torch.tensor(..., dtype=torch.float)"]
            ConvertAction["torch.tensor(..., dtype=torch.float)"]
            ConvertReward["torch.tensor(..., dtype=torch.float)"]
            ConvertNext["torch.tensor(..., dtype=torch.float)"]
            ConvertDone["torch.tensor(..., dtype=torch.float)"]
            
            ExtractObs --> ConvertObs
            ExtractAction --> ConvertAction
            ExtractReward --> ConvertReward
            ExtractNext --> ConvertNext
            ExtractDone --> ConvertDone
        end
        
        SelectIndices --> ExtractObs
        
        ConvertObs --> ReturnTuple["Return (batch_obs_n, batch_a_n, batch_r_n, batch_obs_next_n, batch_done_n)"]
        ConvertAction --> ReturnTuple
        ConvertReward --> ReturnTuple
        ConvertNext --> ReturnTuple
        ConvertDone --> ReturnTuple
    end
```

### Key Implementation Details

1. **Random Index Selection**: Uses `np.random.choice()` with `replace=False` to sample unique indices [4.MADDPG_MATD3_MPE/replay_buffer.py:31]()
2. **Index Range**: Samples from `[0, current_size)`, ensuring only valid transitions are selected
3. **Type Conversion**: Converts numpy arrays to PyTorch float tensors for gradient computation [4.MADDPG_MATD3_MPE/replay_buffer.py:34-38]()
4. **Batch Size**: Always returns exactly `batch_size` transitions (must have `current_size >= batch_size`)

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:30-40]()

---

## Integration with Training Workflow

The replay buffer serves as the central experience storage mechanism in the MADDPG/MATD3 training loop. The diagram below shows the data flow between environment interaction, buffer storage, and network training.

```mermaid
graph TB
    subgraph "Training Loop Integration"
        Env["MPE Environment"]
        MADDPG["MADDPG/MATD3 Agent"]
        Buffer["ReplayBuffer"]
        
        Env -->|"obs_n"| MADDPG
        MADDPG -->|"a_n"| Env
        Env -->|"obs_next_n, r_n, done_n"| Transition["Transition Tuple"]
        Transition -->|"store_transition()"| Buffer
        
        Buffer -->|"sample()"| Batch["Batch Data<br/>(PyTorch Tensors)"]
        Batch -->|"batch_obs_n, batch_a_n,<br/>batch_r_n, batch_obs_next_n,<br/>batch_done_n"| ActorCritic["Actor & Critic<br/>Networks"]
        
        ActorCritic -->|"Gradients"| Update["Network Updates"]
        Update -.->|"Improved Policy"| MADDPG
    end
```

### Typical Usage Pattern

1. **Environment Step**: Agent takes action, environment returns next state and reward
2. **Store Transition**: Call `replay_buffer.store_transition(obs_n, a_n, r_n, obs_next_n, done_n)`
3. **Check Buffer Size**: Wait until `replay_buffer.current_size >= batch_size`
4. **Sample Batch**: Call `batch_obs_n, batch_a_n, batch_r_n, batch_obs_next_n, batch_done_n = replay_buffer.sample()`
5. **Train Networks**: Pass sampled tensors to actor and critic update methods
6. **Repeat**: Continue collecting and training

### Buffer Size Considerations

The buffer size affects:
- **Memory Usage**: Larger buffers require more RAM (proportional to `buffer_size * sum(obs_dim_n + action_dim_n)`)
- **Sample Diversity**: Larger buffers provide more diverse training samples
- **Temporal Correlation**: Larger buffers reduce correlation between sampled transitions
- **Old Policy Data**: Very large buffers may contain outdated experiences from old policies

Typical buffer sizes in the codebase range from 10,000 to 1,000,000 transitions depending on environment complexity and available memory.

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:1-41]()

---

## Implementation Notes

### Memory Efficiency

The implementation pre-allocates numpy arrays for the entire buffer capacity [4.MADDPG_MATD3_MPE/replay_buffer.py:14-18](). This approach:
- Avoids dynamic memory allocation during training
- Provides constant-time insertion operations
- Enables efficient random indexing for sampling

### No Prioritization

This replay buffer implements uniform random sampling. Unlike prioritized experience replay (PER), all stored transitions have equal probability of being sampled. This design choice simplifies implementation and is sufficient for the MADDPG and MATD3 algorithms used in this repository.

### Thread Safety

The `ReplayBuffer` class is not thread-safe. If using parallel data collection, ensure proper synchronization or use separate buffer instances per worker with periodic merging.

**Sources**: [4.MADDPG_MATD3_MPE/replay_buffer.py:1-41]()

---

# Page: QMIX and VDN: Value Decomposition Methods

# QMIX and VDN: Value Decomposition Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3.QMIX_VDN_SMAC/README.md](3.QMIX_VDN_SMAC/README.md)

</details>



## Purpose and Scope

This document covers the implementation and architecture of QMIX (Monotonic Value Function Factorization) and VDN (Value Decomposition Networks), two value-based multi-agent reinforcement learning algorithms that decompose the global Q-function into agent-specific Q-values. Both algorithms are implemented in the `3.QMIX_VDN_SMAC` directory and are designed for discrete action spaces in the StarCraft Multi-Agent Challenge (SMAC) environment.

For information about the SMAC environment itself, see [SMAC: StarCraft Multi-Agent Challenge](#3.2). For other multi-agent algorithms in this repository, see [MAPPO](#4) and [MADDPG/MATD3](#5).

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Theoretical Foundation

### The Credit Assignment Problem

In cooperative multi-agent reinforcement learning, agents receive a shared team reward but must learn individual policies. The fundamental challenge is **credit assignment**: determining each agent's contribution to the team's success or failure. Value decomposition methods address this by learning individual value functions that can be combined to represent the global team value.

### Centralized Training with Decentralized Execution (CTDE)

Both QMIX and VDN follow the CTDE paradigm:
- **Centralized Training:** During training, a mixing component uses global state information to coordinate agent learning
- **Decentralized Execution:** During execution, each agent selects actions based only on its individual observations using its local Q-network

This approach enables coordination during learning while maintaining scalability during deployment.

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Value Decomposition Approaches

### Core Concept

Value decomposition methods represent the joint action-value function Q_tot as a function of individual agent Q-values:

```
Q_tot(τ, u) = f(Q_1(o_1, u_1), Q_2(o_2, u_2), ..., Q_n(o_n, u_n), s)
```

Where:
- `τ` is the joint action-observation history
- `u` is the joint action
- `Q_i` is the individual Q-function for agent i
- `o_i` is the observation for agent i
- `u_i` is the action for agent i
- `s` is the global state (used during training)
- `f` is the mixing function (different for QMIX and VDN)

### Diagram: Value Decomposition Architecture Pattern

```mermaid
graph TB
    subgraph "Individual Agents"
        O1["Agent 1 Observation<br/>(o_1)"]
        O2["Agent 2 Observation<br/>(o_2)"]
        On["Agent n Observation<br/>(o_n)"]
        
        Q1["Q-Network 1<br/>Q_1(o_1, u_1)"]
        Q2["Q-Network 2<br/>Q_2(o_2, u_2)"]
        Qn["Q-Network n<br/>Q_n(o_n, u_n)"]
        
        A1["Action u_1"]
        A2["Action u_2"]
        An["Action u_n"]
    end
    
    subgraph "Centralized Component"
        GlobalState["Global State (s)<br/>Used only during training"]
        MixingFunction["Mixing Function f<br/>QMIX: Monotonic mixing network<br/>VDN: Simple summation"]
        Qtot["Q_tot(τ, u)<br/>Global Q-value"]
    end
    
    subgraph "Learning"
        Loss["TD Loss<br/>L = (Q_tot - target)²"]
        Target["Target: r + γ max Q_tot(τ', u')"]
    end
    
    O1 --> Q1
    O2 --> Q2
    On --> Qn
    
    Q1 --> |"Q_1"| MixingFunction
    Q2 --> |"Q_2"| MixingFunction
    Qn --> |"Q_n"| MixingFunction
    GlobalState --> MixingFunction
    
    MixingFunction --> Qtot
    
    Q1 -.-> |"argmax"| A1
    Q2 -.-> |"argmax"| A2
    Qn -.-> |"argmax"| An
    
    Qtot --> Loss
    Target --> Loss
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## QMIX: Monotonic Value Function Factorization

### Key Innovation

QMIX imposes a **monotonicity constraint** on the mixing function, ensuring that:

```
∂Q_tot / ∂Q_i ≥ 0  for all i
```

This constraint guarantees that:
1. The global optimal action corresponds to each agent selecting its individual optimal action
2. Decentralized execution is consistent with centralized training
3. Individual gradient updates move toward better joint policies

### Mixing Network Architecture

QMIX uses a feed-forward neural network with hypernetworks to enforce monotonicity:

| Component | Role | Constraint |
|-----------|------|------------|
| **Agent Q-Networks** | Compute individual Q-values from local observations | Standard Q-network |
| **Hypernetworks** | Generate weights for mixing network from global state | Absolute value activation ensures non-negative weights |
| **Mixing Network** | Combines Q_i values into Q_tot | Non-negative weights guarantee monotonicity |

The mixing network parameters are generated dynamically from the global state, allowing the mixing function to adapt based on the current state of the environment.

**Sources:** [3.QMIX_VDN_SMAC/README.md:27]()

---

## VDN: Value Decomposition Networks

### Additive Decomposition

VDN takes a simpler approach by using **additive decomposition**:

```
Q_tot(τ, u) = Σ Q_i(o_i, u_i)
```

This is equivalent to QMIX with a linear mixing function where all weights are 1.

### Advantages and Limitations

| Aspect | VDN Characteristic |
|--------|-------------------|
| **Simplicity** | No mixing network needed, just sum individual Q-values |
| **Monotonicity** | Automatically satisfied (summation is monotonic) |
| **Expressiveness** | Limited - cannot represent non-linear value factorizations |
| **Computational Cost** | Lower than QMIX (no hypernetworks) |
| **Performance** | Generally lower than QMIX on complex tasks |

VDN serves as a strong baseline and is effective when the joint value function can be approximately represented as a sum of individual utilities.

**Sources:** [3.QMIX_VDN_SMAC/README.md:28]()

---

## Implementation Overview

### Directory Structure and Algorithm Selection

The implementation is located in `3.QMIX_VDN_SMAC/` with a unified codebase that supports both algorithms through a configuration parameter:

```python
# In QMIX_SMAC_main.py
algorithm = 'QMIX'  # or 'VDN'
```

Setting `algorithm='QMIX'` activates the monotonic mixing network, while `algorithm='VDN'` uses simple summation for value decomposition.

**Sources:** [3.QMIX_VDN_SMAC/README.md:5-7]()

### SMAC Environment Integration

The implementation is specifically designed for SMAC environments, supporting three maps:

| env_index | Map Name | Description |
|-----------|----------|-------------|
| 0 | `'3m'` | 3 Marines vs 3 Marines |
| 1 | `'8m'` | 8 Marines vs 8 Marines |
| 2 | `'2s_3z'` | 2 Stalkers + 3 Zealots vs enemy units |

These maps provide varying levels of complexity for evaluating value decomposition methods.

**Sources:** [3.QMIX_VDN_SMAC/README.md:9-13]()

---

## Architecture Components

### Diagram: QMIX/VDN Code Architecture

```mermaid
graph TB
    subgraph "Main Entry Point"
        Main["QMIX_SMAC_main.py<br/>- Environment setup<br/>- Training loop<br/>- Algorithm selection"]
    end
    
    subgraph "Agent Components"
        AgentNetwork["Agent Q-Networks<br/>- Input: local observations<br/>- Output: Q-values per action<br/>- One network per agent type"]
    end
    
    subgraph "QMIX-Specific"
        HyperNet["Hypernetworks<br/>- Input: global state<br/>- Output: mixing net weights<br/>- Absolute value activation"]
        MixNet["Mixing Network<br/>- Input: individual Q-values<br/>- Output: Q_tot<br/>- Non-negative weights"]
    end
    
    subgraph "VDN-Specific"
        Summation["Summation Layer<br/>Q_tot = Σ Q_i"]
    end
    
    subgraph "Training Infrastructure"
        ReplayBuf["Replay Buffer<br/>- Stores transitions<br/>- Samples batches<br/>- Episode-based storage"]
        TargetNet["Target Networks<br/>- Stabilize training<br/>- Periodic updates"]
    end
    
    subgraph "SMAC Interface"
        SMACEnv["SMAC Environment<br/>- State/observation provision<br/>- Reward calculation<br/>- Episode termination"]
    end
    
    Main --> |"algorithm='QMIX'"| HyperNet
    Main --> |"algorithm='VDN'"| Summation
    Main --> AgentNetwork
    Main --> ReplayBuf
    Main --> SMACEnv
    
    AgentNetwork --> |"Q_i values"| MixNet
    AgentNetwork --> |"Q_i values"| Summation
    
    HyperNet --> MixNet
    
    MixNet --> |"Q_tot"| TargetNet
    Summation --> |"Q_tot"| TargetNet
    
    SMACEnv --> |"observations, state"| AgentNetwork
    SMACEnv --> |"state"| HyperNet
    SMACEnv --> |"transitions"| ReplayBuf
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Individual Q-Networks

Each agent (or agent type in heterogeneous scenarios) has its own Q-network:

**Input Space:**
- Local observations from the agent's perspective
- SMAC provides partially observable observations for each unit
- Observation includes: own features, ally features (within range), enemy features (within range), terrain features

**Output Space:**
- Q-values for each available action
- Action space includes: move in 4 directions, attack enemy units, stop, no-op
- Network outputs Q(o_i, u_i) for all possible actions u_i

**Network Architecture Pattern:**
- Typically uses multi-layer perceptrons (MLPs)
- ReLU activations
- Processes high-dimensional observation vectors

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Mixing Network (QMIX)

The QMIX mixing network combines individual Q-values while maintaining monotonicity:

**Hypernetwork Component:**
1. Takes global state as input
2. Generates weights for the mixing network
3. Applies absolute value or exponential activation to ensure non-negative weights
4. Produces both weights and biases for mixing network layers

**Mixing Network Component:**
1. Single hidden layer or multi-layer architecture
2. Uses hypernetwork-generated weights (all non-negative)
3. Combines individual Q-values: `hidden = Σ(w_i * Q_i) + b`
4. Final layer produces scalar Q_tot
5. Monotonicity guaranteed by non-negative weight constraint

**Sources:** [3.QMIX_VDN_SMAC/README.md:27]()

---

## Training Process

### Off-Policy Learning with Experience Replay

Both QMIX and VDN use off-policy learning, allowing efficient sample reuse:

```mermaid
graph LR
    subgraph "Episode Collection"
        Init["Initialize episode"]
        Step["Execute actions<br/>with ε-greedy"]
        Store["Store transition<br/>in replay buffer"]
        Term["Episode terminates"]
    end
    
    subgraph "Training Step"
        Sample["Sample batch<br/>from buffer"]
        Forward["Forward pass:<br/>Q_tot from Q_i"]
        Target["Compute TD target:<br/>r + γ max Q_tot'"]
        Loss["Compute TD loss"]
        Backward["Backpropagate<br/>through mixing"]
        Update["Update networks"]
    end
    
    Init --> Step
    Step --> Store
    Store --> |"continue"| Step
    Store --> |"done"| Term
    
    Term -.-> Sample
    Sample --> Forward
    Forward --> Target
    Target --> Loss
    Loss --> Backward
    Backward --> Update
    Update -.-> |"next episode"| Init
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Training Algorithm Flow

The training process follows standard off-policy Q-learning with value decomposition:

1. **Episode Collection Phase:**
   - Each agent observes local observation `o_i`
   - Agent Q-networks compute Q-values: `Q_i(o_i, ·)`
   - Actions selected using ε-greedy exploration: `u_i = argmax Q_i` with probability 1-ε, random otherwise
   - Environment executes joint action `u = (u_1, ..., u_n)`
   - Transition `(o, u, r, o')` stored in replay buffer

2. **Training Phase:**
   - Sample batch of transitions from replay buffer
   - Compute current Q_tot using mixing network (QMIX) or summation (VDN)
   - Compute target Q_tot using target networks: `y = r + γ max_u' Q_tot'(o', u')`
   - Calculate TD loss: `L = (Q_tot - y)²`
   - Backpropagate through mixing network and individual Q-networks
   - Update all network parameters

3. **Target Network Updates:**
   - Maintain separate target networks for stability
   - Periodically copy parameters from online networks to target networks
   - Update frequency is a hyperparameter (e.g., every 200 episodes)

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Comparison: QMIX vs VDN Training

| Aspect | QMIX | VDN |
|--------|------|-----|
| **Forward Pass Complexity** | Higher (hypernetwork + mixing network) | Lower (simple summation) |
| **Gradient Flow** | Through mixing network to individual Q-networks | Direct from sum to individual Q-networks |
| **State Dependency** | Mixing function depends on global state | No state dependency in mixing |
| **Expressiveness** | Can represent complex value factorizations | Limited to additive factorizations |
| **Training Stability** | More parameters, potentially less stable | Fewer parameters, generally more stable |
| **Computational Cost** | ~2-3x higher than VDN | Baseline cost |

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Usage and Configuration

### Running the Implementation

The main entry point is `QMIX_SMAC_main.py`:

```python
# Execute directly in IDE or command line
python QMIX_SMAC_main.py
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:5]()

### Key Configuration Parameters

**Algorithm Selection:**
```python
algorithm = 'QMIX'  # Use QMIX with monotonic mixing
algorithm = 'VDN'   # Use VDN with additive decomposition
```

**Environment Selection:**
```python
env_index = 0  # '3m' - Simple scenario
env_index = 1  # '8m' - Medium complexity
env_index = 2  # '2s_3z' - Heterogeneous units
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:6-13]()

### Training Parameters

Common hyperparameters for both algorithms:

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| **Batch Size** | 32 episodes | Number of episodes sampled from replay buffer |
| **Learning Rate** | 0.0005 | Adam optimizer learning rate |
| **Gamma (γ)** | 0.99 | Discount factor for future rewards |
| **Epsilon Start** | 1.0 | Initial exploration probability |
| **Epsilon Decay** | Gradual | Decay schedule for ε-greedy |
| **Epsilon Min** | 0.05 | Minimum exploration probability |
| **Target Update Interval** | 200 episodes | Frequency of target network updates |
| **Buffer Size** | 5000 episodes | Replay buffer capacity |

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Requirements and Dependencies

### System Requirements

The implementation requires the following dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| **Python** | 3.7.9 | Runtime environment |
| **NumPy** | 1.19.4 | Numerical operations |
| **PyTorch** | 1.12.0 | Neural network implementation |
| **TensorBoard** | 0.6.0 | Training visualization |
| **SMAC** | Latest | StarCraft II environment interface |

**Sources:** [3.QMIX_VDN_SMAC/README.md:15-20]()

### SMAC Installation

SMAC requires StarCraft II to be installed. Follow the installation guide at: [https://github.com/oxwhirl/smac](https://github.com/oxwhirl/smac)

**Sources:** [3.QMIX_VDN_SMAC/README.md:20]()

---

## Performance and Results

### Training Results

The implementation includes training results demonstrating the performance of both algorithms across different SMAC maps. Training curves show:

- **Win Rate**: Percentage of episodes won against built-in AI
- **Episode Reward**: Cumulative reward per episode
- **Training Efficiency**: Episodes required to reach target performance

Results indicate that QMIX generally achieves higher win rates on complex maps (e.g., `'2s_3z'`) compared to VDN, while both algorithms perform similarly on simpler maps (e.g., `'3m'`).

**Sources:** [3.QMIX_VDN_SMAC/README.md:23-24]()

---

## References and Related Work

### Original Papers

1. **QMIX**: Rashid T, Samvelyan M, Schroeder C, et al. "Qmix: Monotonic value function factorisation for deep multi-agent reinforcement learning." International Conference on Machine Learning. PMLR, 2018: 4295-4304.

2. **VDN**: Sunehag P, Lever G, Gruslys A, et al. "Value-decomposition networks for cooperative multi-agent learning." arXiv preprint arXiv:1706.05296, 2017.

### Implementation References

The implementation draws inspiration from:
- [EPyMARL](https://github.com/uoe-agents/epymarl) - Extended Python MARL framework
- [StarCraft MARL implementations](https://github.com/starry-sky6688/StarCraft)

**Sources:** [3.QMIX_VDN_SMAC/README.md:26-30]()

---

## Comparison with Other MARL Approaches

### Value Decomposition vs Policy Gradient

| Aspect | QMIX/VDN | MAPPO (See [#4](#4)) |
|--------|----------|---------------------|
| **Learning Type** | Off-policy value-based | On-policy policy gradient |
| **Sample Efficiency** | Higher (experience replay) | Lower (on-policy data only) |
| **Action Space** | Discrete only | Discrete or continuous |
| **Credit Assignment** | Explicit value decomposition | Implicit through centralized critic |
| **Stability** | Q-learning with target networks | PPO clipping for stability |

### Value Decomposition vs Actor-Critic

| Aspect | QMIX/VDN | MADDPG/MATD3 (See [#5](#5)) |
|--------|----------|---------------------------|
| **Action Space** | Discrete | Continuous |
| **Environment** | SMAC | MPE |
| **Network Components** | Q-networks + mixing | Actor + centralized critics |
| **Execution** | Argmax over Q-values | Direct policy output |
| **Coordination** | Through mixing network | Through centralized critic |

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

# Page: Training and Evaluation Workflows

# Training and Evaluation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/MAPPO_MPE_main.py](1.MAPPO_MPE/MAPPO_MPE_main.py)
- [2.MAPPO_SMAC/MAPPO_SMAC_main.py](2.MAPPO_SMAC/MAPPO_SMAC_main.py)
- [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py](4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py)

</details>



This document describes the common training and evaluation patterns across all algorithm implementations in the MARL-code-pytorch repository. It covers the initialization procedures, main training loops, data collection strategies, evaluation protocols, and logging mechanisms used by the different algorithm-environment combinations.

For details about specific algorithm implementations, see [MAPPO](#4), [MADDPG and MATD3](#5), and [QMIX and VDN](#6). For environment-specific details, see [MPE](#3.1) and [SMAC](#3.2).

---

## Common Workflow Architecture

All implementations in the repository follow a unified high-level training workflow, implemented through `Runner` classes specific to each algorithm-environment combination. The workflow consists of four main phases: initialization, data collection, training, and evaluation.

```mermaid
graph TB
    Main["Main Entry Point<br/>(if __name__ == '__main__')"]
    ParseArgs["Parse Arguments<br/>(argparse.ArgumentParser)"]
    CreateRunner["Create Runner Instance<br/>(Runner_MAPPO_MPE/Runner_MAPPO_SMAC/Runner)"]
    RunMethod["Execute run() Method"]
    
    Init["Initialization Phase<br/>- Set seeds (np.random.seed, torch.manual_seed)<br/>- Create environment (make_env/StarCraft2Env)<br/>- Initialize agents (MAPPO/MADDPG/MATD3)<br/>- Setup ReplayBuffer<br/>- Create SummaryWriter"]
    
    Loop["Main Training Loop<br/>(while total_steps < max_train_steps)"]
    
    CheckEval{"Check Evaluation<br/>Frequency<br/>(total_steps // evaluate_freq)"}
    
    Evaluate["evaluate_policy()<br/>- Run episodes without exploration<br/>- Calculate metrics<br/>- Save models<br/>- Log to TensorBoard"]
    
    CollectData["Data Collection<br/>run_episode_mpe()<br/>run_episode_smac()<br/>or step-by-step collection"]
    
    CheckBuffer{"Training<br/>Condition<br/>Met?"}
    
    Train["Training Phase<br/>agent.train()<br/>or agent[i].train()"]
    
    Done{"Training<br/>Complete?"}
    
    FinalEval["Final Evaluation"]
    CloseEnv["Close Environment"]
    
    Main --> ParseArgs
    ParseArgs --> CreateRunner
    CreateRunner --> RunMethod
    RunMethod --> Init
    Init --> Loop
    Loop --> CheckEval
    CheckEval -->|Yes| Evaluate
    CheckEval -->|No| CollectData
    Evaluate --> CollectData
    CollectData --> CheckBuffer
    CheckBuffer -->|Yes| Train
    CheckBuffer -->|No| Loop
    Train --> Loop
    Loop --> Done
    Done -->|Yes| FinalEval
    Done -->|No| Loop
    FinalEval --> CloseEnv
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:11-149](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:11-169](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:12-143]()

---

## Runner Class Initialization

Each algorithm-environment combination implements a `Runner` class responsible for orchestrating the entire training and evaluation workflow. The initialization phase establishes the training environment, sets random seeds for reproducibility, creates agents, and configures logging infrastructure.

### Initialization Components

| Component | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3-MPE |
|-----------|-----------|------------|------------------|
| Runner Class | `Runner_MAPPO_MPE` | `Runner_MAPPO_SMAC` | `Runner` |
| Environment Creation | `make_env(env_name, discrete=True)` | `StarCraft2Env(map_name, seed)` | `make_env(env_name, discrete=False)` |
| Agent Initialization | Single `MAPPO_MPE(args)` instance | Single `MAPPO_SMAC(args)` instance | List of `MADDPG` or `MATD3` instances per agent |
| Replay Buffer | `ReplayBuffer(args)` | `ReplayBuffer(args)` | `ReplayBuffer(args)` |
| Logging | `SummaryWriter` with algorithm-specific log directory | `SummaryWriter` with algorithm-specific log directory | `SummaryWriter` with algorithm-specific log directory |

```mermaid
graph TB
    subgraph "Runner Initialization (__init__)"
        SetArgs["Store args, env_name,<br/>number, seed"]
        SetSeeds["Set Random Seeds<br/>np.random.seed(seed)<br/>torch.manual_seed(seed)"]
        CreateEnv["Create Environment"]
        ExtractDims["Extract Dimensions<br/>obs_dim, action_dim,<br/>state_dim, N (num agents)"]
        CreateAgent["Initialize Agent(s)"]
        CreateBuffer["Initialize ReplayBuffer"]
        CreateWriter["Create TensorBoard Writer<br/>SummaryWriter(log_dir)"]
        SetupNorm["Setup Normalization<br/>(if enabled)<br/>Normalization/RewardScaling"]
        InitMetrics["Initialize Metrics Storage<br/>evaluate_rewards/win_rates"]
        
        SetArgs --> SetSeeds
        SetSeeds --> CreateEnv
        CreateEnv --> ExtractDims
        ExtractDims --> CreateAgent
        CreateAgent --> CreateBuffer
        CreateBuffer --> CreateWriter
        CreateWriter --> SetupNorm
        SetupNorm --> InitMetrics
    end
    
    subgraph "Environment-Specific Setup"
        MAPPO_MPE["MAPPO-MPE:<br/>make_env(discrete=True)<br/>MPE scenarios"]
        MAPPO_SMAC["MAPPO-SMAC:<br/>StarCraft2Env(map_name)<br/>SMAC maps"]
        MADDPG_MPE["MADDPG/MATD3-MPE:<br/>make_env(discrete=False)<br/>Two env instances"]
    end
    
    CreateEnv -.->|implements| MAPPO_MPE
    CreateEnv -.->|implements| MAPPO_SMAC
    CreateEnv -.->|implements| MADDPG_MPE
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:12-48](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:12-48](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:13-51]()

### Dimension Extraction Patterns

The initialization phase extracts environment dimensions differently for MPE and SMAC environments:

**MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:22-28]()
```python
self.args.N = self.env.n
self.args.obs_dim_n = [self.env.observation_space[i].shape[0] for i in range(self.args.N)]
self.args.action_dim_n = [self.env.action_space[i].n for i in range(self.args.N)]
self.args.obs_dim = self.args.obs_dim_n[0]
self.args.action_dim = self.args.action_dim_n[0]
self.args.state_dim = np.sum(self.args.obs_dim_n)
```

**MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:21-26]()
```python
self.env_info = self.env.get_env_info()
self.args.N = self.env_info["n_agents"]
self.args.obs_dim = self.env_info["obs_shape"]
self.args.state_dim = self.env_info["state_shape"]
self.args.action_dim = self.env_info["n_actions"]
self.args.episode_limit = self.env_info["episode_limit"]
```

**MADDPG/MATD3-MPE:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:21-23]()
```python
self.args.N = self.env.n
self.args.obs_dim_n = [self.env.observation_space[i].shape[0] for i in range(self.args.N)]
self.args.action_dim_n = [self.env.action_space[i].shape[0] for i in range(self.args.N)]
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:22-32](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:21-32](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:21-27]()

---

## Main Training Loop

The main training loop is implemented in the `run()` method of each `Runner` class. The loop continues until `total_steps` reaches `max_train_steps`, with periodic evaluations triggered by the `evaluate_freq` parameter.

### On-Policy Training Loop (MAPPO)

MAPPO implementations follow an episode-based training pattern where complete episodes are collected before training occurs.

```mermaid
graph TB
    Start["run() Method Entry<br/>evaluate_num = -1<br/>total_steps = 0"]
    
    LoopCondition{"total_steps <<br/>max_train_steps?"}
    
    CheckEvalTime{"total_steps //<br/>evaluate_freq ><br/>evaluate_num?"}
    
    EvaluatePolicy["evaluate_policy()<br/>- Run evaluate_times episodes<br/>- Calculate average reward/win_rate<br/>- Log metrics<br/>- Save models"]
    
    IncrementEval["evaluate_num += 1"]
    
    RunEpisode["run_episode_mpe() or<br/>run_episode_smac()<br/>Returns: reward, steps"]
    
    UpdateSteps["total_steps += episode_steps"]
    
    CheckBuffer{"replay_buffer.episode_num<br/>==<br/>batch_size?"}
    
    TrainAgent["agent_n.train(<br/>replay_buffer,<br/>total_steps)"]
    
    ResetBuffer["replay_buffer.reset_buffer()"]
    
    FinalEval["Final evaluate_policy()"]
    CloseEnv["env.close()"]
    
    Start --> LoopCondition
    LoopCondition -->|Yes| CheckEvalTime
    LoopCondition -->|No| FinalEval
    CheckEvalTime -->|Yes| EvaluatePolicy
    CheckEvalTime -->|No| RunEpisode
    EvaluatePolicy --> IncrementEval
    IncrementEval --> RunEpisode
    RunEpisode --> UpdateSteps
    UpdateSteps --> CheckBuffer
    CheckBuffer -->|Yes| TrainAgent
    CheckBuffer -->|No| LoopCondition
    TrainAgent --> ResetBuffer
    ResetBuffer --> LoopCondition
    FinalEval --> CloseEnv
```

**MAPPO-MPE Implementation:** [1.MAPPO_MPE/MAPPO_MPE_main.py:50-65]()
```python
def run(self, ):
    evaluate_num = -1
    while self.total_steps < self.args.max_train_steps:
        if self.total_steps // self.args.evaluate_freq > evaluate_num:
            self.evaluate_policy()
            evaluate_num += 1
        
        _, episode_steps = self.run_episode_mpe(evaluate=False)
        self.total_steps += episode_steps
        
        if self.replay_buffer.episode_num == self.args.batch_size:
            self.agent_n.train(self.replay_buffer, self.total_steps)
            self.replay_buffer.reset_buffer()
    
    self.evaluate_policy()
    self.env.close()
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:50-65](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:50-65]()

### Off-Policy Training Loop (MADDPG/MATD3)

Off-policy algorithms use a step-by-step collection pattern with continuous training updates after sufficient data is collected in the replay buffer.

```mermaid
graph TB
    Start["run() Method Entry<br/>Initial evaluate_policy()"]
    
    LoopCondition{"total_steps <<br/>max_train_steps?"}
    
    ResetEnv["obs_n = env.reset()"]
    
    EpisodeLoop["Episode Loop<br/>(for _ in range(episode_limit))"]
    
    ChooseActions["Choose Actions with Exploration<br/>a_n = [agent.choose_action(<br/>obs, noise_std) for agent, obs]"]
    
    EnvStep["env.step(copy.deepcopy(a_n))<br/>Get obs_next_n, r_n, done_n"]
    
    StoreTransition["replay_buffer.store_transition(<br/>obs_n, a_n, r_n,<br/>obs_next_n, done_n)"]
    
    UpdateObs["obs_n = obs_next_n<br/>total_steps += 1"]
    
    DecayNoise["Decay noise_std<br/>(if use_noise_decay)"]
    
    CheckBufferSize{"replay_buffer.current_size<br/>> batch_size?"}
    
    TrainAgents["Train Each Agent<br/>for agent_id in range(N):<br/>agent[agent_id].train(<br/>replay_buffer, agent_n)"]
    
    CheckEvalFreq{"total_steps %<br/>evaluate_freq<br/>== 0?"}
    
    EvaluatePolicy["evaluate_policy()"]
    
    CheckDone{"all(done_n)?"}
    
    CloseEnvs["env.close()<br/>env_evaluate.close()"]
    
    Start --> LoopCondition
    LoopCondition -->|Yes| ResetEnv
    LoopCondition -->|No| CloseEnvs
    ResetEnv --> EpisodeLoop
    EpisodeLoop --> ChooseActions
    ChooseActions --> EnvStep
    EnvStep --> StoreTransition
    StoreTransition --> UpdateObs
    UpdateObs --> DecayNoise
    DecayNoise --> CheckBufferSize
    CheckBufferSize -->|Yes| TrainAgents
    CheckBufferSize -->|No| CheckEvalFreq
    TrainAgents --> CheckEvalFreq
    CheckEvalFreq -->|Yes| EvaluatePolicy
    CheckEvalFreq -->|No| CheckDone
    EvaluatePolicy --> CheckDone
    CheckDone -->|Yes| LoopCondition
    CheckDone -->|No| EpisodeLoop
```

**MADDPG/MATD3 Implementation:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:53-83]()
```python
def run(self, ):
    self.evaluate_policy()
    
    while self.total_steps < self.args.max_train_steps:
        obs_n = self.env.reset()
        for _ in range(self.args.episode_limit):
            a_n = [agent.choose_action(obs, noise_std=self.noise_std) 
                   for agent, obs in zip(self.agent_n, obs_n)]
            obs_next_n, r_n, done_n, _ = self.env.step(copy.deepcopy(a_n))
            self.replay_buffer.store_transition(obs_n, a_n, r_n, obs_next_n, done_n)
            obs_n = obs_next_n
            self.total_steps += 1
            
            if self.args.use_noise_decay:
                self.noise_std = self.noise_std - self.args.noise_std_decay 
                    if self.noise_std - self.args.noise_std_decay > self.args.noise_std_min 
                    else self.args.noise_std_min
            
            if self.replay_buffer.current_size > self.args.batch_size:
                for agent_id in range(self.args.N):
                    self.agent_n[agent_id].train(self.replay_buffer, self.agent_n)
            
            if self.total_steps % self.args.evaluate_freq == 0:
                self.evaluate_policy()
            
            if all(done_n):
                break
```

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:53-83]()

---

## Episode Execution

Episode execution methods handle the interaction between agents and environments, collecting observations, actions, rewards, and storing transitions for training.

### MAPPO-MPE Episode Execution

The `run_episode_mpe()` method executes a complete episode in the MPE environment, handling discrete actions and storing full trajectories.

```mermaid
graph TB
    Entry["run_episode_mpe(evaluate)"]
    Init["episode_reward = 0<br/>obs_n = env.reset()"]
    ResetScaling["Reset reward_scaling<br/>(if enabled)"]
    ResetRNN["Reset RNN hidden states<br/>(if use_rnn)"]
    
    EpisodeLoop["Episode Loop<br/>(for episode_step in range(episode_limit))"]
    
    ChooseAction["agent_n.choose_action(obs_n, evaluate)<br/>Returns: a_n, a_logprob_n"]
    
    GetState["s = np.array(obs_n).flatten()<br/>(global state)"]
    
    GetValue["v_n = agent_n.get_value(s)<br/>(state values)"]
    
    EnvStep["env.step(a_n)<br/>Returns: obs_next_n, r_n, done_n"]
    
    UpdateReward["episode_reward += r_n[0]"]
    
    CheckEvaluate{"evaluate?"}
    
    ApplyRewardNorm["Apply reward normalization<br/>or scaling (if enabled)"]
    
    StoreTransition["replay_buffer.store_transition(<br/>episode_step, obs_n, s,<br/>v_n, a_n, a_logprob_n,<br/>r_n, done_n)"]
    
    UpdateObs["obs_n = obs_next_n"]
    
    CheckDone{"all(done_n)?"}
    
    StoreLastValue["Get final state value<br/>replay_buffer.store_last_value(<br/>episode_step + 1, v_n)"]
    
    ReturnReward["Return episode_reward,<br/>episode_step + 1"]
    
    Entry --> Init
    Init --> ResetScaling
    ResetScaling --> ResetRNN
    ResetRNN --> EpisodeLoop
    EpisodeLoop --> ChooseAction
    ChooseAction --> GetState
    GetState --> GetValue
    GetValue --> EnvStep
    EnvStep --> UpdateReward
    UpdateReward --> CheckEvaluate
    CheckEvaluate -->|No| ApplyRewardNorm
    CheckEvaluate -->|Yes| UpdateObs
    ApplyRewardNorm --> StoreTransition
    StoreTransition --> UpdateObs
    UpdateObs --> CheckDone
    CheckDone -->|Yes| StoreLastValue
    CheckDone -->|No| EpisodeLoop
    StoreLastValue --> ReturnReward
```

**Implementation Details:** [1.MAPPO_MPE/MAPPO_MPE_main.py:81-115]()

Key operations per timestep:
1. **Action Selection:** `agent_n.choose_action(obs_n, evaluate)` at line 90
2. **State Construction:** Global state is concatenation of all observations at line 91
3. **Value Estimation:** `agent_n.get_value(s)` at line 92
4. **Environment Step:** `env.step(a_n)` at line 93
5. **Reward Processing:** Optional normalization/scaling at lines 97-100
6. **Transition Storage:** `replay_buffer.store_transition(...)` at line 103
7. **Final Value Storage:** After episode ends at lines 111-113

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:81-115]()

### MAPPO-SMAC Episode Execution

The `run_episode_smac()` method handles SMAC-specific features including available actions masking and win detection.

```mermaid
graph TB
    Entry["run_episode_smac(evaluate)"]
    Init["win_tag = False<br/>episode_reward = 0<br/>env.reset()"]
    ResetScaling["Reset reward_scaling<br/>(if enabled)"]
    ResetRNN["Reset RNN hidden states<br/>(if use_rnn)"]
    
    EpisodeLoop["Episode Loop<br/>(for episode_step in range(episode_limit))"]
    
    GetObs["obs_n = env.get_obs()<br/>(N, obs_dim)"]
    
    GetState["s = env.get_state()<br/>(state_dim,)"]
    
    GetAvail["avail_a_n = env.get_avail_actions()<br/>(N, action_dim)"]
    
    ChooseAction["agent_n.choose_action(<br/>obs_n, avail_a_n, evaluate)<br/>Returns: a_n, a_logprob_n"]
    
    GetValue["v_n = agent_n.get_value(s, obs_n)<br/>(state values)"]
    
    EnvStep["r, done, info = env.step(a_n)"]
    
    CheckWin["Check if battle_won<br/>in info dict"]
    
    UpdateReward["episode_reward += r"]
    
    CheckEvaluate{"evaluate?"}
    
    ApplyRewardNorm["Apply reward normalization<br/>or scaling (if enabled)"]
    
    CheckDW["Determine dw flag<br/>(dead/win vs episode_limit)"]
    
    StoreTransition["replay_buffer.store_transition(<br/>episode_step, obs_n, s, v_n,<br/>avail_a_n, a_n,<br/>a_logprob_n, r, dw)"]
    
    CheckDone{"done?"}
    
    StoreLastValue["Get final observations/state<br/>replay_buffer.store_last_value(<br/>episode_step + 1, v_n)"]
    
    ReturnResults["Return win_tag,<br/>episode_reward,<br/>episode_step + 1"]
    
    Entry --> Init
    Init --> ResetScaling
    ResetScaling --> ResetRNN
    ResetRNN --> EpisodeLoop
    EpisodeLoop --> GetObs
    GetObs --> GetState
    GetState --> GetAvail
    GetAvail --> ChooseAction
    ChooseAction --> GetValue
    GetValue --> EnvStep
    EnvStep --> CheckWin
    CheckWin --> UpdateReward
    UpdateReward --> CheckEvaluate
    CheckEvaluate -->|No| ApplyRewardNorm
    CheckEvaluate -->|Yes| CheckDone
    ApplyRewardNorm --> CheckDW
    CheckDW --> StoreTransition
    StoreTransition --> CheckDone
    CheckDone -->|Yes| StoreLastValue
    CheckDone -->|No| EpisodeLoop
    StoreLastValue --> ReturnResults
```

**SMAC-Specific Features:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:85-132]()

Key differences from MPE:
1. **Available Actions:** `env.get_avail_actions()` provides action masking at line 97
2. **Direct State Access:** `env.get_state()` returns global state at line 96 (not concatenated observations)
3. **Win Detection:** Checks `info['battle_won']` at line 101
4. **Done Flag Handling:** Distinguishes between dead/win (`dw=True`) and reaching episode limit (`dw=False`) at lines 114-117
5. **Return Values:** Includes `win_tag` for tracking battle outcomes at line 132

**Sources:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:85-132]()

### MADDPG/MATD3 Step-by-Step Execution

Unlike MAPPO, MADDPG/MATD3 do not have separate episode execution methods. Instead, they perform step-by-step interaction within the main training loop.

**Key Characteristics:**
- **Exploration Noise:** Actions are perturbed with Gaussian noise via `noise_std` parameter at line 60
- **Action Copying:** Uses `copy.deepcopy(a_n)` to prevent MPE environment from modifying the action array at line 62
- **Immediate Storage:** Transitions are stored immediately after each step at line 64
- **Noise Decay:** Exploration noise gradually decreases over training at lines 69-70
- **Per-Agent Training:** Each agent is trained independently at lines 74-75

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:56-81]()

---

## Evaluation Procedures

Evaluation is performed periodically during training to assess policy performance without exploration. All implementations use the `evaluate_policy()` method to run multiple evaluation episodes and compute average metrics.

### Evaluation Workflow Comparison

| Aspect | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3-MPE |
|--------|-----------|------------|------------------|
| Metric Tracked | Average episode reward | Win rate and episode reward | Average episode reward |
| Episodes per Evaluation | `evaluate_times` (default: 3) | `evaluate_times` (default: 32) | `evaluate_times` (default: 3) |
| Exploration Disabled | `evaluate=True` flag | `evaluate=True` flag | `noise_std=0` |
| Model Saving | Every evaluation | Every evaluation (commented out) | Every evaluation |
| TensorBoard Logging | `evaluate_step_rewards` | `win_rate` | `evaluate_step_rewards` |
| File Saving | `.npy` file with rewards | `.npy` file with win rates | `.npy` file with rewards |

```mermaid
graph TB
    subgraph "MAPPO-MPE Evaluation"
        MAPPO_Start["evaluate_policy()"]
        MAPPO_Init["evaluate_reward = 0"]
        MAPPO_Loop["for _ in range(evaluate_times)"]
        MAPPO_Episode["episode_reward, _ =<br/>run_episode_mpe(evaluate=True)"]
        MAPPO_Accum["evaluate_reward += episode_reward"]
        MAPPO_Avg["evaluate_reward /= evaluate_times"]
        MAPPO_Log["Log to TensorBoard<br/>Save .npy file<br/>Save model"]
        
        MAPPO_Start --> MAPPO_Init
        MAPPO_Init --> MAPPO_Loop
        MAPPO_Loop --> MAPPO_Episode
        MAPPO_Episode --> MAPPO_Accum
        MAPPO_Accum --> MAPPO_Loop
        MAPPO_Loop --> MAPPO_Avg
        MAPPO_Avg --> MAPPO_Log
    end
    
    subgraph "MAPPO-SMAC Evaluation"
        SMAC_Start["evaluate_policy()"]
        SMAC_Init["win_times = 0<br/>evaluate_reward = 0"]
        SMAC_Loop["for _ in range(evaluate_times)"]
        SMAC_Episode["win_tag, episode_reward, _ =<br/>run_episode_smac(evaluate=True)"]
        SMAC_CheckWin{"win_tag?"}
        SMAC_IncrWin["win_times += 1"]
        SMAC_Accum["evaluate_reward += episode_reward"]
        SMAC_Calc["win_rate = win_times / evaluate_times<br/>evaluate_reward /= evaluate_times"]
        SMAC_Log["Log to TensorBoard<br/>Save .npy file"]
        
        SMAC_Start --> SMAC_Init
        SMAC_Init --> SMAC_Loop
        SMAC_Loop --> SMAC_Episode
        SMAC_Episode --> SMAC_CheckWin
        SMAC_CheckWin -->|Yes| SMAC_IncrWin
        SMAC_CheckWin -->|No| SMAC_Accum
        SMAC_IncrWin --> SMAC_Accum
        SMAC_Accum --> SMAC_Loop
        SMAC_Loop --> SMAC_Calc
        SMAC_Calc --> SMAC_Log
    end
    
    subgraph "MADDPG/MATD3 Evaluation"
        MAD_Start["evaluate_policy()"]
        MAD_Init["evaluate_reward = 0"]
        MAD_Loop["for _ in range(evaluate_times)"]
        MAD_Reset["obs_n = env_evaluate.reset()<br/>episode_reward = 0"]
        MAD_EpisodeLoop["Episode Loop<br/>(for _ in range(episode_limit))"]
        MAD_Action["a_n = [agent.choose_action(obs,<br/>noise_std=0) for agent, obs]"]
        MAD_Step["env_evaluate.step(a_n)"]
        MAD_Accum1["episode_reward += r_n[0]"]
        MAD_Accum2["evaluate_reward += episode_reward"]
        MAD_Avg["evaluate_reward /= evaluate_times"]
        MAD_Log["Log to TensorBoard<br/>Save .npy file<br/>Save all agent models"]
        
        MAD_Start --> MAD_Init
        MAD_Init --> MAD_Loop
        MAD_Loop --> MAD_Reset
        MAD_Reset --> MAD_EpisodeLoop
        MAD_EpisodeLoop --> MAD_Action
        MAD_Action --> MAD_Step
        MAD_Step --> MAD_Accum1
        MAD_Accum1 --> MAD_EpisodeLoop
        MAD_EpisodeLoop --> MAD_Accum2
        MAD_Accum2 --> MAD_Loop
        MAD_Loop --> MAD_Avg
        MAD_Avg --> MAD_Log
    end
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:86-107]()

### Evaluation Implementation Details

**MAPPO-MPE Evaluation:** [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79]()
- Calls `run_episode_mpe(evaluate=True)` which disables action noise
- Logs metric as `evaluate_step_rewards_{env_name}`
- Saves model using `agent_n.save_model(env_name, number, seed, total_steps)`
- Stores rewards in `./data_train/MAPPO_env_{env_name}_number_{number}_seed_{seed}.npy`

**MAPPO-SMAC Evaluation:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83]()
- Tracks both win rate and average reward
- Uses `win_tag` from episode execution to count wins at lines 71-73
- Logs metric as `win_rate_{env_name}` at line 80
- Stores win rates in `.npy` file at line 82
- Model saving commented out at line 83

**MADDPG/MATD3 Evaluation:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:86-107]()
- Uses separate `env_evaluate` instance to avoid interfering with training
- Disables exploration by setting `noise_std=0` at line 92
- Logs current noise standard deviation along with reward at line 102
- Saves all agent models in loop at lines 106-107

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:86-107]()

---

## Logging and Monitoring

All implementations use PyTorch's `SummaryWriter` from `torch.utils.tensorboard` for real-time training monitoring and NumPy arrays for persistent storage of evaluation metrics.

### TensorBoard Integration

```mermaid
graph LR
    Runner["Runner Instance"]
    Writer["SummaryWriter<br/>(self.writer)"]
    LogDir["Log Directory<br/>runs/{algorithm}/{details}"]
    TensorBoard["TensorBoard<br/>Visualization"]
    
    Runner -->|creates| Writer
    Writer -->|writes to| LogDir
    LogDir -->|read by| TensorBoard
    
    subgraph "Logged Metrics"
        EvalRewards["evaluate_step_rewards<br/>(MAPPO-MPE, MADDPG/MATD3)"]
        WinRate["win_rate<br/>(MAPPO-SMAC)"]
    end
    
    Writer -->|add_scalar| EvalRewards
    Writer -->|add_scalar| WinRate
```

### Log Directory Patterns

| Implementation | Log Directory Format | Example |
|----------------|---------------------|---------|
| MAPPO-MPE | `runs/MAPPO/MAPPO_env_{env_name}_number_{number}_seed_{seed}` | `runs/MAPPO/MAPPO_env_simple_spread_number_1_seed_0` |
| MAPPO-SMAC | `runs/MAPPO/MAPPO_env_{env_name}_number_{number}_seed_{seed}` | `runs/MAPPO/MAPPO_env_3m_number_1_seed_0` |
| MADDPG/MATD3 | `runs/{algorithm}/{algorithm}_env_{env_name}_number_{number}_seed_{seed}` | `runs/MATD3/MATD3_env_simple_spread_number_1_seed_0` |

**Initialization:**
- **MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:38-39]()
- **MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:38-39]()
- **MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:45-46]()

### Metric Logging

**During Evaluation:**

MAPPO-MPE logs evaluation rewards at [1.MAPPO_MPE/MAPPO_MPE_main.py:76]():
```python
self.writer.add_scalar('evaluate_step_rewards_{}'.format(self.env_name), 
                       evaluate_reward, global_step=self.total_steps)
```

MAPPO-SMAC logs win rates at [2.MAPPO_SMAC/MAPPO_SMAC_main.py:80]():
```python
self.writer.add_scalar('win_rate_{}'.format(self.env_name), 
                       win_rate, global_step=self.total_steps)
```

MADDPG/MATD3 logs evaluation rewards at [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:103]():
```python
self.writer.add_scalar('evaluate_step_rewards_{}'.format(self.env_name), 
                       evaluate_reward, global_step=self.total_steps)
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:76](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:80](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:103]()

### Persistent Storage

All implementations save evaluation metrics to `.npy` files for post-training analysis and plotting.

**File Naming Patterns:**

| Implementation | File Path Format | Stored Data |
|----------------|-----------------|-------------|
| MAPPO-MPE | `./data_train/MAPPO_env_{env_name}_number_{number}_seed_{seed}.npy` | `evaluate_rewards` list |
| MAPPO-SMAC | `./data_train/MAPPO_env_{env_name}_number_{number}_seed_{seed}.npy` | `win_rates` list |
| MADDPG/MATD3 | `./data_train/{algorithm}_env_{env_name}_number_{number}_seed_{seed}.npy` | `evaluate_rewards` list |

**Save Operations:**
- **MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:78]()
- **MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:82]()
- **MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:105]()

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:78](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:82](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:105]()

---

## Model Checkpointing

Model checkpointing differs between implementations, with MAPPO calling agent-level `save_model()` methods and MADDPG/MATD3 saving individual agent models.

### Checkpoint Triggers

| Implementation | Checkpoint Frequency | Method Called |
|----------------|---------------------|---------------|
| MAPPO-MPE | Every evaluation | `agent_n.save_model(env_name, number, seed, total_steps)` |
| MAPPO-SMAC | Commented out | `agent_n.save_model(env_name, number, seed, total_steps)` |
| MADDPG/MATD3 | Every evaluation | `agent[agent_id].save_model(env_name, algorithm, number, total_steps, agent_id)` for each agent |

**MAPPO-MPE Model Saving:** [1.MAPPO_MPE/MAPPO_MPE_main.py:79]()
```python
self.agent_n.save_model(self.env_name, self.number, self.seed, self.total_steps)
```

**MAPPO-SMAC Model Saving:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:83]()
```python
# self.agent_n.save_model(self.env_name, self.number, self.seed, self.total_steps)
```
Note: Commented out in the implementation, likely to save disk space during extensive SMAC experiments.

**MADDPG/MATD3 Model Saving:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:106-107]()
```python
for agent_id in range(self.args.N):
    self.agent_n[agent_id].save_model(self.env_name, self.args.algorithm, 
                                       self.number, self.total_steps, agent_id)
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:79](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:83](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:106-107]()

---

## Hyperparameter Configuration

All main scripts use `argparse.ArgumentParser` to define and parse hyperparameters. The hyperparameters are algorithm-specific but follow common patterns for learning rates, batch sizes, and training tricks.

### Command-Line Argument Structure

```mermaid
graph TB
    Main["if __name__ == '__main__'"]
    Parser["argparse.ArgumentParser<br/>(description)"]
    
    subgraph "Common Parameters"
        MaxSteps["max_train_steps<br/>(training duration)"]
        EpisodeLimit["episode_limit<br/>(max steps per episode)"]
        EvalFreq["evaluate_freq<br/>(evaluation interval)"]
        EvalTimes["evaluate_times<br/>(episodes per evaluation)"]
    end
    
    subgraph "Algorithm-Specific"
        BatchSize["batch_size"]
        LearningRate["lr / lr_a / lr_c"]
        Gamma["gamma<br/>(discount factor)"]
        NetworkDims["hidden_dim / mlp_hidden_dim / rnn_hidden_dim"]
    end
    
    subgraph "Training Tricks"
        AdvNorm["use_adv_norm"]
        RewardNorm["use_reward_norm"]
        LRDecay["use_lr_decay"]
        GradClip["use_grad_clip"]
        OrthoInit["use_orthogonal_init"]
    end
    
    ParseArgs["args = parser.parse_args()"]
    CreateRunner["Runner(..., args=args)"]
    Run["runner.run()"]
    
    Main --> Parser
    Parser --> MaxSteps
    Parser --> BatchSize
    Parser --> AdvNorm
    MaxSteps --> ParseArgs
    BatchSize --> ParseArgs
    AdvNorm --> ParseArgs
    ParseArgs --> CreateRunner
    CreateRunner --> Run
```

### Hyperparameter Defaults by Algorithm

| Parameter | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3 |
|-----------|-----------|------------|--------------|
| `max_train_steps` | 3,000,000 | 1,000,000 | 1,000,000 |
| `episode_limit` | 25 | From environment | 25 |
| `evaluate_freq` | 5,000 | 5,000 | 5,000 |
| `evaluate_times` | 3 | 32 | 3 |
| `batch_size` | 32 episodes | 32 episodes | 1,024 transitions |
| `learning_rate` | 5e-4 | 5e-4 | 5e-4 (actor and critic) |
| `gamma` | 0.99 | 0.99 | 0.95 |
| `hidden_dim` | 64 (MLP and RNN) | 64 (MLP and RNN) | 64 |

**Argument Parsing Locations:**
- **MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:119-147]()
- **MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:136-164]()
- **MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-136]()

### Algorithm-Specific Parameters

**MAPPO Parameters:**
- `lamda`: GAE lambda parameter (0.95)
- `epsilon`: PPO clipping parameter (0.2)
- `K_epochs`: Number of PPO update epochs (15)
- `mini_batch_size`: Minibatch size for PPO updates (8 episodes)
- `entropy_coef`: Entropy coefficient for exploration (0.01)
- `use_rnn`: Whether to use RNN (False for MPE, True for SMAC)
- `use_agent_specific`: Agent-specific global state (SMAC only)

**MADDPG/MATD3 Parameters:**
- `buffer_size`: Replay buffer capacity (1,000,000)
- `noise_std_init`: Initial exploration noise (0.2)
- `noise_std_min`: Minimum exploration noise (0.05)
- `noise_decay_steps`: Noise decay duration (300,000 steps)
- `tau`: Target network soft update rate (0.01)

**MATD3-Specific:**
- `policy_noise`: Target policy smoothing noise (0.2)
- `noise_clip`: Maximum target noise (0.5)
- `policy_update_freq`: Delayed policy update frequency (2)

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:119-147](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:136-164](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-136]()

---

## On-Policy vs Off-Policy Training Patterns

The repository implements both on-policy (MAPPO) and off-policy (MADDPG/MATD3, QMIX/VDN) algorithms, which differ significantly in their data collection and training patterns.

### Training Pattern Comparison

```mermaid
graph TB
    subgraph "On-Policy Pattern: MAPPO"
        OP_Collect["Episode Collection<br/>- Run batch_size complete episodes<br/>- Store all transitions<br/>- Compute GAE advantages"]
        OP_Train["Training<br/>- Use all collected data<br/>- Multiple epochs (K_epochs)<br/>- Mini-batches"]
        OP_Discard["Discard Data<br/>- replay_buffer.reset_buffer()<br/>- Data used only once"]
        
        OP_Collect --> OP_Train
        OP_Train --> OP_Discard
        OP_Discard --> OP_Collect
    end
    
    subgraph "Off-Policy Pattern: MADDPG/MATD3"
        OFF_Step["Step-by-Step Collection<br/>- Execute single transitions<br/>- Add exploration noise<br/>- Store in replay buffer"]
        OFF_Check{"Buffer Size ><br/>batch_size?"}
        OFF_Train["Training<br/>- Sample random batch<br/>- Single gradient update<br/>- Repeat per agent"]
        OFF_Continue["Data Reused<br/>- Buffer persists<br/>- FIFO when full"]
        
        OFF_Step --> OFF_Check
        OFF_Check -->|Yes| OFF_Train
        OFF_Check -->|No| OFF_Step
        OFF_Train --> OFF_Continue
        OFF_Continue --> OFF_Step
    end
```

### Key Differences

| Aspect | On-Policy (MAPPO) | Off-Policy (MADDPG/MATD3) |
|--------|-------------------|---------------------------|
| **Data Collection** | Episode-based batches | Step-by-step continuous |
| **Buffer Usage** | Temporary storage, cleared after training | Persistent replay buffer with FIFO |
| **Training Trigger** | After collecting `batch_size` episodes | After every step (if buffer > `batch_size`) |
| **Data Reuse** | Single use, then discarded | Multiple uses via random sampling |
| **Exploration** | Stochastic policy from distribution | Deterministic policy + Gaussian noise |
| **Training Epochs** | Multiple epochs (`K_epochs`) over same data | Single gradient update per sample |
| **Advantage Calculation** | GAE (Generalized Advantage Estimation) | TD error from critic |

**On-Policy Training Trigger:** [1.MAPPO_MPE/MAPPO_MPE_main.py:60-62]()
```python
if self.replay_buffer.episode_num == self.args.batch_size:
    self.agent_n.train(self.replay_buffer, self.total_steps)
    self.replay_buffer.reset_buffer()
```

**Off-Policy Training Trigger:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:72-75]()
```python
if self.replay_buffer.current_size > self.args.batch_size:
    for agent_id in range(self.args.N):
        self.agent_n[agent_id].train(self.replay_buffer, self.agent_n)
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:60-62](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:72-75]()

---

## Reward Processing

Both MAPPO implementations support reward normalization and reward scaling to stabilize training. These techniques are applied during data collection but not during evaluation.

### Reward Processing Options

```mermaid
graph TB
    GetReward["Receive Reward r_n<br/>from env.step()"]
    
    CheckEval{"evaluate<br/>mode?"}
    
    CheckNorm{"use_reward_norm?"}
    
    ApplyNorm["r_n = reward_norm(r_n)<br/>Normalization(shape)"]
    
    CheckScale{"use_reward_scaling?"}
    
    ApplyScale["r_n = reward_scaling(r_n)<br/>RewardScaling(shape, gamma)"]
    
    StoreReward["Store processed r_n<br/>in replay buffer"]
    
    SkipProcessing["Use raw r_n"]
    
    GetReward --> CheckEval
    CheckEval -->|Yes| SkipProcessing
    CheckEval -->|No| CheckNorm
    CheckNorm -->|Yes| ApplyNorm
    CheckNorm -->|No| CheckScale
    ApplyNorm --> StoreReward
    CheckScale -->|Yes| ApplyScale
    CheckScale -->|No| StoreReward
    ApplyScale --> StoreReward
```

### Initialization and Application

**MAPPO-MPE Initialization:** [1.MAPPO_MPE/MAPPO_MPE_main.py:43-48]()
```python
if self.args.use_reward_norm:
    print("------use reward norm------")
    self.reward_norm = Normalization(shape=self.args.N)
elif self.args.use_reward_scaling:
    print("------use reward scaling------")
    self.reward_scaling = RewardScaling(shape=self.args.N, gamma=self.args.gamma)
```

**MAPPO-MPE Application:** [1.MAPPO_MPE/MAPPO_MPE_main.py:96-100]()
```python
if not evaluate:
    if self.args.use_reward_norm:
        r_n = self.reward_norm(r_n)
    elif args.use_reward_scaling:
        r_n = self.reward_scaling(r_n)
```

**MAPPO-SMAC Configuration:**
- Uses `shape=1` for reward normalization/scaling (team reward) at [2.MAPPO_SMAC/MAPPO_SMAC_main.py:45-48]()
- Resets reward scaling at episode start at [2.MAPPO_SMAC/MAPPO_SMAC_main.py:89-90]()

**Default Settings:**
- `use_reward_norm`: True (enabled by default)
- `use_reward_scaling`: False (disabled by default)
- The two techniques are mutually exclusive

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:43-48](), [1.MAPPO_MPE/MAPPO_MPE_main.py:96-100](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:43-48](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:104-108]()

---

## Execution Entry Points

Each main script provides a standard entry point pattern with environment selection and runner instantiation.

### Standard Execution Pattern

```mermaid
graph LR
    Entry["if __name__ == '__main__'"]
    ParseArgs["Parse Arguments<br/>parser.parse_args()"]
    SelectEnv["Select Environment<br/>from predefined list"]
    CreateRunner["Instantiate Runner<br/>(args, env_name, number, seed)"]
    Run["Execute runner.run()"]
    
    Entry --> ParseArgs
    ParseArgs --> SelectEnv
    SelectEnv --> CreateRunner
    CreateRunner --> Run
```

### Environment Selection by Implementation

**MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:148-149]()
```python
runner = Runner_MAPPO_MPE(args, env_name="simple_spread", number=1, seed=0)
runner.run()
```

**MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:166-169]()
```python
env_names = ['3m', '8m', '2s3z']
env_index = 0
runner = Runner_MAPPO_SMAC(args, env_name=env_names[env_index], number=1, seed=0)
runner.run()
```

**MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:138-143]()
```python
args.noise_std_decay = (args.noise_std_init - args.noise_std_min) / args.noise_decay_steps

env_names = ["simple_speaker_listener", "simple_spread"]
env_index = 0
runner = Runner(args, env_name=env_names[env_index], number=1, seed=0)
runner.run()
```

### Runtime Parameters

The `number` and `seed` parameters enable running multiple experiments:
- `number`: Experiment number for organizing multiple runs
- `seed`: Random seed for reproducibility

These parameters affect:
- Log directory naming
- Model checkpoint naming
- Data file naming
- Random number generator initialization

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:148-149](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:166-169](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:138-143]()

---

## Summary of Workflow Components

The following table summarizes the key components and their locations across implementations:

| Component | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3 |
|-----------|-----------|------------|--------------|
| **Runner Class** | `Runner_MAPPO_MPE` | `Runner_MAPPO_SMAC` | `Runner` |
| **Main Loop** | `run()` [line 50] | `run()` [line 50] | `run()` [line 53] |
| **Episode Execution** | `run_episode_mpe()` [line 81] | `run_episode_smac()` [line 85] | Inline in main loop |
| **Evaluation** | `evaluate_policy()` [line 67] | `evaluate_policy()` [line 67] | `evaluate_policy()` [line 86] |
| **Buffer Type** | Episode-based | Episode-based | Transition-based |
| **Training Trigger** | `episode_num == batch_size` | `episode_num == batch_size` | `current_size > batch_size` |
| **Metric Logged** | Episode reward | Win rate | Episode reward |
| **Model Saving** | Every evaluation | Commented out | Every evaluation (per agent) |

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py]()