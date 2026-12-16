<!-- source: DeepWiki mcp.deepwiki.com · repo Lizhi-sjtu/MARL-code-pytorch · page 2 Getting Started · fetched 2026-12-07 -->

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

