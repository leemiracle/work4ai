# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [docs/imgs/architecture3.png](docs/imgs/architecture3.png)
- [docs/source/api/malib.rl.rst](docs/source/api/malib.rl.rst)
- [docs/source/api/malib.rollout.envs.pettingzoo.rst](docs/source/api/malib.rollout.envs.pettingzoo.rst)
- [docs/source/api/malib.rollout.envs.sc2.rst](docs/source/api/malib.rollout.envs.sc2.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

MALib (Multi-Agent Library) is a parallel framework for population-based multi-agent reinforcement learning (MARL). This framework enables researchers and practitioners to train populations of policies using distributed computing infrastructure, with built-in support for game-theoretic analysis and equilibrium computation.

This document provides a high-level overview of MALib's architecture, core components, and execution model. For detailed information about specific subsystems:
- Installation instructions: see [Installation and Setup](#1.1)
- Running experiments: see [Quick Start Examples](#1.2)
- Scenario configuration: see [Scenarios](#2.1)
- Training algorithms: see [Algorithm Library](#5)
- Environment integration: see [Environment Integration](#4)

**Sources:** [README.md:1-12](), [setup.py:31-36]()

## What is MALib?

MALib addresses the challenge of training multiple agents or populations of policies in multi-agent environments. Unlike traditional single-agent RL frameworks, MALib is designed around the concept of **population-based learning**, where multiple policies evolve and compete or cooperate over time. The framework provides:

- **Distributed execution** using Ray as the backend
- **Population-based training algorithms** including PSRO (Policy Space Response Oracle), self-play, and Neural Fictitious Self-Play
- **Game-theoretic analysis** with equilibrium computation via Nashpy
- **Modular architecture** supporting 11+ RL algorithms and 5+ environment types

The framework is particularly suited for scenarios requiring:
- Finding Nash equilibria in multi-agent games
- Training diverse policy populations
- Empirical game-theoretic analysis
- Large-scale parallel training

**Sources:** [README.md:5-14]()

## Key Features

| Feature | Description |
|---------|-------------|
| **Distributed Training** | Ray-based parallelization with configurable synchronization strategies (BSP, ASP, BAP) |
| **Population Management** | Policy lifecycle management, sampling, and evolution through `StrategySpec` |
| **Algorithm Library** | 11 algorithms including DQN, PPO, MAPPO, COMA, SAC, MADDPG, QMIX |
| **Environment Support** | Unified interface for Gym, PettingZoo, OpenSpiel, SMAC, Google Research Football |
| **PSRO Framework** | Built-in support for iterative best-response training and equilibrium computation |
| **Modular Design** | Clear separation between training, rollout, and game-theoretic analysis |

**Sources:** [README.md:12-49](), [setup.py:41-67]()

## High-Level Architecture

MALib follows a layered architecture organized into four primary layers:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        examples["Examples<br/>examples/run_psro.py<br/>examples/run_gym.py"]
        scenarios["Scenario Classes<br/>PSROScenario<br/>MARLScenario"]
    end
    
    subgraph "Layer 2: Orchestration"
        runner["malib.runner<br/>Ray initialization<br/>Server coordination"]
        exec_plans["Execution Plans<br/>psro_execution_plan()<br/>marl_execution_plan()"]
    end
    
    subgraph "Layer 3: Training Infrastructure"
        train_mgr["TrainingManager<br/>Policy lifecycle"]
        rollout_mgr["RolloutWorkerManager<br/>Environment simulation"]
        payoff_mgr["PayoffManager<br/>Game theory analysis"]
    end
    
    subgraph "Layer 4: Backend Services (Ray Actors)"
        param_server["ParameterServer<br/>Weight storage"]
        offline_ds["OfflineDataset<br/>Experience replay"]
        inference["InferenceWorkerSet<br/>Policy execution"]
    end
    
    examples --> scenarios
    scenarios --> runner
    runner --> exec_plans
    exec_plans --> train_mgr
    exec_plans --> rollout_mgr
    exec_plans --> payoff_mgr
    train_mgr --> param_server
    train_mgr --> offline_ds
    rollout_mgr --> inference
    rollout_mgr --> offline_ds
    inference --> param_server
    payoff_mgr --> rollout_mgr
```

**Layer 1: User Interface** - Entry points for defining and running experiments. Users write scenarios that specify algorithms, environments, and training configurations.

**Layer 2: Orchestration** - The `malib.runner` module initializes Ray clusters and coordinates execution plans that define the training workflow.

**Layer 3: Training Infrastructure** - Three manager components coordinate different aspects of training: policy updates (`TrainingManager`), environment simulation (`RolloutWorkerManager`), and game-theoretic analysis (`PayoffManager`).

**Layer 4: Backend Services** - Ray actors provide distributed services: `ParameterServer` for weight synchronization, `OfflineDataset` for experience replay, and `InferenceWorkerSet` for policy evaluation.

**Sources:** Diagram 1 from provided diagrams, [README.md:14]()

## Core Components

### Agent and Policy System

```mermaid
graph LR
    AgentInterface["AgentInterface<br/>(Abstract)"]
    IndependentAgent["IndependentAgent<br/>(Concrete)"]
    StrategySpec["StrategySpec<br/>Policy registry"]
    Policy["Policy classes<br/>DQNPolicy, PPOPolicy, etc."]
    Trainer["Trainer classes<br/>DQNTrainer, PPOTrainer, etc."]
    
    AgentInterface --> IndependentAgent
    IndependentAgent --> StrategySpec
    StrategySpec --> Policy
    Policy --> Trainer
```

- **`AgentInterface`**: Abstract base class defining the contract for agent implementations
- **`IndependentAgent`**: Concrete implementation for independent learning scenarios
- **`StrategySpec`**: Registry and factory for policy instances, manages metadata and sampling probabilities
- **`Policy`**: Contains neural networks, preprocessors, and action distributions
- **`Trainer`**: Algorithm-specific training logic (gradient computation, loss functions)

For detailed information, see [Agents and Policies](#2.2) and [Strategy Specifications](#2.3).

**Sources:** Diagram 3 from provided diagrams

### Environment Abstraction

```mermaid
graph TB
    EnvInterface["Environment<br/>(Base Interface)"]
    VectorEnv["VectorEnv<br/>Parallel execution"]
    
    GymEnv["GymEnv"]
    PettingZooEnv["PettingZooEnv"]
    OpenSpielEnv["OpenSpielEnv"]
    SC2Env["SC2Env (SMAC)"]
    GRFootballEnv["GRFootballEnv"]
    
    EnvInterface --> VectorEnv
    VectorEnv -.vectorizes.-> GymEnv
    VectorEnv -.vectorizes.-> PettingZooEnv
    VectorEnv -.vectorizes.-> OpenSpielEnv
    VectorEnv -.vectorizes.-> SC2Env
    VectorEnv -.vectorizes.-> GRFootballEnv
```

The environment layer provides a unified interface across different RL environments. `VectorEnv` enables parallel execution of multiple environment instances for efficient data collection. See [Environment Integration](#4) for details.

**Sources:** Diagram 5 from provided diagrams, [README.md:29-40]()

### Distributed Backend Services

MALib uses Ray to implement three core backend services as named actors:

| Service | Ray Actor | Concurrency | Purpose |
|---------|-----------|-------------|---------|
| **Parameter Storage** | `ParameterServer` | max_concurrency=100 | Centralized weight storage and synchronization |
| **Experience Replay** | `OfflineDataset` | max_concurrency=100 | Data pipeline and batch sampling |
| **Policy Inference** | `InferenceWorkerSet` | Distributed | Action computation during rollout |

These services enable efficient distributed training by:
- Decoupling policy updates from environment simulation
- Providing centralized parameter management with high-concurrency access
- Supporting asynchronous and synchronous training modes

For details on Ray deployment and synchronization strategies, see [Distributed Execution with Ray](#3.2).

**Sources:** Diagram 4 from provided diagrams

## Algorithm Ecosystem

MALib provides 11 reinforcement learning algorithms organized by category:

```mermaid
graph TB
    subgraph "Value-Based"
        DQN["DQN"]
        QMIX["QMIX"]
    end
    
    subgraph "Policy Gradient"
        PG["PG"]
        A2C["A2C"]
        PPO["PPO"]
    end
    
    subgraph "Actor-Critic"
        SAC["SAC"]
        DSAC["Discrete SAC"]
        MADDPG["MADDPG"]
    end
    
    subgraph "Multi-Agent Specific"
        COMA["COMA"]
        MAPPO["MAPPO"]
    end
    
    subgraph "Utility"
        Random["Random Policy"]
    end
```

All algorithms inherit from common base classes (`Policy`, `Trainer`) ensuring consistent interfaces. Algorithms are located in `malib.rl` package and can be selected via scenario configuration. See [Algorithm Library](#5) for implementation details.

**Sources:** Diagram 6 from provided diagrams, [docs/source/api/malib.rl.rst:1-27]()

## PSRO Training Workflow

Policy Space Response Oracle (PSRO) is MALib's signature algorithm for finding Nash equilibria through iterative best-response training:

```mermaid
sequenceDiagram
    participant User
    participant PSROScenario
    participant TrainingManager
    participant RolloutWorkerManager
    participant PayoffManager
    participant ParameterServer
    
    User->>PSROScenario: "run()"
    
    loop "Until Convergence"
        PSROScenario->>TrainingManager: "Train best response<br/>against equilibrium"
        TrainingManager->>ParameterServer: "Push updated weights"
        
        PSROScenario->>RolloutWorkerManager: "Evaluate matchups"
        RolloutWorkerManager->>ParameterServer: "Get policy weights"
        RolloutWorkerManager-->>PayoffManager: "Return payoffs"
        
        PayoffManager->>PayoffManager: "Update payoff matrix<br/>Compute equilibrium (Nashpy)"
        PayoffManager-->>PSROScenario: "New equilibrium"
        
        PSROScenario->>PSROScenario: "Check exploitability"
    end
    
    PSROScenario-->>User: "Final equilibrium"
```

The PSRO workflow:
1. **Best-Response Training**: Train policies to exploit current equilibrium
2. **Policy Evaluation**: Simulate matchups between policy combinations
3. **Equilibrium Computation**: Use game theory (Nashpy) to find new meta-strategy
4. **Convergence Check**: Measure exploitability via Nash convergence

For PSRO implementation details, see [PSRO Algorithm](#3.4).

**Sources:** Diagram 2 from provided diagrams, [README.md:46-48]()

## Typical Execution Flow

A typical MALib training run follows this sequence:

1. **Scenario Definition**: User defines a `PSROScenario` or `MARLScenario` specifying:
   - Environment configuration
   - Algorithm selection and hyperparameters
   - Training stopping conditions
   
2. **Cluster Initialization**: `malib.runner` initializes Ray cluster and starts backend actors (`ParameterServer`, `OfflineDataset`)

3. **Execution Plan**: Scenario's `execution_plan()` method orchestrates training by coordinating managers

4. **Training Loop**:
   - `RolloutWorkerManager` collects experience using `InferenceWorkerSet`
   - Experience stored in `OfflineDataset`
   - `TrainingManager` updates policies using sampled batches
   - Weights synchronized via `ParameterServer`
   - (PSRO only) `PayoffManager` computes equilibria

5. **Completion**: Training terminates when stopping conditions are met

**Sources:** [README.md:50-78]()

## Getting Started

To begin using MALib:

1. **Installation**: Follow instructions in [Installation and Setup](#1.1)
2. **Run Examples**: Try `examples/run_psro.py` or `examples/run_gym.py` as described in [Quick Start Examples](#1.2)
3. **Understand Scenarios**: Read [Scenarios](#2.1) to learn how to configure experiments
4. **Explore Algorithms**: Browse [Algorithm Library](#5) to see available implementations

The modular design allows you to:
- Swap algorithms by changing scenario configuration
- Add custom environments by implementing the environment interface
- Extend with new algorithms by inheriting from base classes
- Deploy on different cluster sizes by adjusting Ray configuration

**Sources:** [README.md:50-78]()

## System Requirements

| Requirement | Specification |
|-------------|---------------|
| **Python Version** | 3.7+ (tested on 3.8) |
| **Operating System** | Linux (Ubuntu 18.04+) |
| **Key Dependencies** | Ray 1.13.0, PyTorch, Gym 0.23.0, OpenSpiel 1.0.2+, Nashpy 0.0.21 |
| **Optional** | SMAC (StarCraft II), Google Research Football, PettingZoo environments |

**Sources:** [setup.py:40-67](), [README.md:18-27](), [.travis.yml:1-21]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [install.sh](install.sh)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing MALib and configuring your development environment. It covers system requirements, dependency installation, environment setup, and verification procedures.

For information about running your first experiments after installation, see [Quick Start Examples](#1.2). For environment-specific setup details, see [Supported Environments](#4.2).

## Purpose and Scope

This guide walks through the complete installation process for MALib, from system prerequisites through verification testing. It is designed for users on Linux systems (Ubuntu 18.04+) and covers both quick installation via automated scripts and manual installation for customized setups.

---

## System Requirements

MALib has specific platform and software requirements that must be met before installation.

### Platform Requirements

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **Operating System** | Linux (Ubuntu 18.04+) | Currently Linux-only; macOS and Windows not supported |
| **Python Version** | 3.8 or above | Tested on Python 3.8.14; minimum 3.7 per setup.py |
| **Package Manager** | Conda (recommended) | Miniconda or Anaconda for dependency isolation |
| **CUDA** | 11.3 (optional) | Required for GPU acceleration with PyTorch |

### Hardware Recommendations

- **CPU**: Multi-core processor (4+ cores recommended for parallel rollouts)
- **RAM**: 8GB minimum, 16GB+ recommended for large-scale experiments
- **GPU**: NVIDIA GPU with CUDA 11.3 support (optional but recommended for training)
- **Disk Space**: 5GB+ for installation and environment dependencies

**Sources:** [README.md:18-27](), [setup.py:40](), [install.sh:21]()

---

## Quick Installation

The fastest way to install MALib is using the provided installation script, which automates environment creation and dependency installation.

### Installation Flow

```mermaid
graph TB
    START["User Starts Installation"]
    CREATE_ENV["conda create -n malib python==3.8"]
    ACTIVATE["conda activate malib"]
    RUN_SCRIPT["Execute install.sh script"]
    
    subgraph "install.sh Process"
        CONFIG_CONDA["Configure conda channels<br/>(Tsinghua mirrors)"]
        INSTALL_PYTORCH["Install PyTorch 1.12.1<br/>with CUDA 11.3"]
        INSTALL_PIP["pip install -e .<br/>(editable mode)"]
        INSTALL_SMAC["pip install SMAC<br/>(from oxwhirl/smac.git)"]
    end
    
    VERIFY["Verification Tests"]
    COMPLETE["Installation Complete"]
    
    START --> CREATE_ENV
    CREATE_ENV --> ACTIVATE
    ACTIVATE --> RUN_SCRIPT
    RUN_SCRIPT --> CONFIG_CONDA
    CONFIG_CONDA --> INSTALL_PYTORCH
    INSTALL_PYTORCH --> INSTALL_PIP
    INSTALL_PIP --> INSTALL_SMAC
    INSTALL_SMAC --> VERIFY
    VERIFY --> COMPLETE
```

### Step-by-Step Quick Installation

Execute the following commands in your terminal:

```bash
# 1. Create conda environment with Python 3.8
conda create -n malib python==3.8 -y
conda activate malib

# 2. Clone the MALib repository
git clone https://github.com/sjtu-marl/malib.git
cd malib

# 3. Run automated installation script
./install.sh
```

The [install.sh:1-27]() script performs these operations:
- Configures conda channels (using Tsinghua mirrors for faster downloads in China)
- Installs PyTorch 1.12.1 with torchvision, torchaudio, and CUDA toolkit 11.3
- Configures pip to use SJTU mirror
- Installs MALib in editable mode via `pip install -e .`
- Installs SMAC (StarCraft Multi-Agent Challenge) from GitHub

**Sources:** [README.md:21-27](), [install.sh:1-27]()

---

## Manual Installation

For users who need more control over the installation process or are troubleshooting issues, manual installation provides step-by-step control.

### Core Package Installation

```bash
# 1. Create and activate environment
conda create -n malib python==3.8 -y
conda activate malib

# 2. Install PyTorch (adjust CUDA version as needed)
conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.3 -c pytorch -y

# 3. Install MALib from source
cd /path/to/malib
pip install -e .

# 4. Install SMAC (optional, for StarCraft II environments)
pip install git+https://github.com/oxwhirl/smac.git

# 5. Install Atari ROMs (optional, for Atari environments)
pip install autorom==0.4.2
AutoROM -y
```

### Development Installation

For contributors or users who need testing/documentation tools:

```bash
# Install with development dependencies
pip install -e .[dev]
```

This installs additional packages defined in [setup.py:68-82]():
- `black==22.3.0`: Code formatting
- `pytest`, `pytest-cov`, `pytest-mock`, `pytest-xdist`: Testing framework
- `sphinx`, `sphinx-rtd-theme`: Documentation generation

**Sources:** [setup.py:31-83](), [.github/workflows/test.yml:30-35]()

---

## Dependency Architecture

Understanding MALib's dependency structure helps troubleshoot installation issues and customize your setup.

### Dependency Layers

```mermaid
graph TB
    subgraph "Application Layer"
        MALIB["MALib Package<br/>(setup.py)"]
    end
    
    subgraph "Core Framework Dependencies"
        RAY["ray==1.13.0<br/>Distributed execution"]
        TORCH["torch (PyTorch 1.12.1)<br/>Deep learning"]
        NASHPY["nashpy==0.0.21<br/>Game theory"]
    end
    
    subgraph "Environment Dependencies"
        GYM["gym==0.23.0<br/>RL environments"]
        OPENSPIEL["open_spiel>=1.0.2<br/>Game theory envs"]
        PETTINGZOO["pettingzoo<br/>Multi-agent envs"]
        SUPERSUIT["supersuit==3.3.1<br/>Environment wrappers"]
        SMAC["SMAC (external)<br/>StarCraft II"]
        MUJOCO["mujoco_py<br/>Physics simulation"]
    end
    
    subgraph "Utility Dependencies"
        TENSORBOARD["tensorboard/tensorboardX<br/>Logging"]
        PSUTIL["psutil<br/>System monitoring"]
        HIREDIS["hiredis==2.0.0<br/>Redis client"]
        NUMBA["numba>=0.56.0<br/>JIT compilation"]
        MATPLOTLIB["matplotlib>=3.5.3<br/>Visualization"]
    end
    
    subgraph "Development Dependencies (Optional)"
        PYTEST["pytest<br/>Testing"]
        SPHINX["sphinx<br/>Documentation"]
        BLACK["black==22.3.0<br/>Code formatting"]
    end
    
    MALIB --> RAY
    MALIB --> TORCH
    MALIB --> NASHPY
    MALIB --> GYM
    MALIB --> OPENSPIEL
    MALIB --> PETTINGZOO
    MALIB --> SUPERSUIT
    MALIB --> SMAC
    MALIB --> MUJOCO
    MALIB --> TENSORBOARD
    MALIB --> PSUTIL
    MALIB --> HIREDIS
    MALIB --> NUMBA
    MALIB --> MATPLOTLIB
    
    MALIB -.dev.-> PYTEST
    MALIB -.dev.-> SPHINX
    MALIB -.dev.-> BLACK
```

### Critical Dependencies

| Package | Version | Purpose | Installation Notes |
|---------|---------|---------|-------------------|
| `ray` | 1.13.0 | Distributed computing framework | Core requirement for parallel execution |
| `torch` | 1.12.1 | PyTorch deep learning | Install with appropriate CUDA version |
| `nashpy` | 0.0.21 | Nash equilibrium computation | Used by `PayoffManager` for PSRO |
| `gym` | 0.23.0 | OpenAI Gym environments | Single-agent RL interface |
| `open_spiel` | >=1.0.2 | Game theory environments | Matrix games, poker, etc. |
| `pettingzoo` | latest | Multi-agent environments | Atari, MPE, Classic, etc. |
| `supersuit` | 3.3.1 | Environment transformations | Wrappers for PettingZoo |

**Sources:** [setup.py:41-67]()

---

## Environment Path Configuration

After installation, you must configure Python path settings to run MALib examples and import modules correctly.

### Path Setup

```bash
cd /path/to/malib

# Export PYTHONPATH (required if not using pip install -e .)
export PYTHONPATH=./

# Verify path is set
echo $PYTHONPATH
```

### When Path Configuration is Required

| Installation Method | Path Configuration | Reason |
|--------------------|-------------------|---------|
| `pip install -e .` | **Not required** | Editable install adds package to Python path |
| Manual source copy | **Required** | Package not registered with pip |
| Development setup | **Recommended** | Ensures consistent module resolution |

### Making Path Permanent

Add to your shell configuration file (`~/.bashrc` or `~/.zshrc`):

```bash
# Add to ~/.bashrc
export PYTHONPATH="/path/to/malib:$PYTHONPATH"
```

Then reload:
```bash
source ~/.bashrc
```

**Sources:** [README.md:52-59]()

---

## Installation Verification

Verify your installation is working correctly before running experiments.

### Verification Steps

```mermaid
graph LR
    IMPORT["Import Test<br/>python -c 'import malib'"]
    RAY["Ray Test<br/>import ray; ray.init()"]
    ENV["Environment Test<br/>import gym, pettingzoo"]
    EXAMPLE["Run Example<br/>python examples/run_gym.py"]
    
    IMPORT --> RAY
    RAY --> ENV
    ENV --> EXAMPLE
```

#### 1. Basic Import Test

```bash
# Test MALib imports
python -c "import malib; print('MALib version:', malib.__version__)"

# Test core dependencies
python -c "import ray; print('Ray version:', ray.__version__)"
python -c "import torch; print('PyTorch version:', torch.__version__)"
python -c "import nashpy; print('Nashpy installed')"
```

#### 2. Ray Cluster Test

Verify Ray distributed execution:

```bash
python -c "import ray; ray.init(); print('Ray initialized successfully'); ray.shutdown()"
```

Expected output:
```
...
Ray runtime started.
Ray initialized successfully
```

#### 3. Environment Test

```bash
# Test Gym environments
python -c "import gym; env = gym.make('CartPole-v1'); print('Gym working')"

# Test PettingZoo environments
python -c "from pettingzoo.classic import rps_v2; print('PettingZoo working')"

# Test OpenSpiel (optional)
python -c "import pyspiel; print('OpenSpiel working')"
```

#### 4. Full Example Test

Run a complete training example:

```bash
cd /path/to/malib
export PYTHONPATH=./

# Quick test with CartPole
python examples/run_gym.py
```

This executes [examples/run_gym.py]() which:
- Initializes a Ray cluster via [malib.runner]()
- Creates a `MARLScenario` for single-agent RL
- Trains a policy using the specified algorithm
- Logs results to TensorBoard

**Sources:** [README.md:52-62](), [.github/workflows/test.yml:36-37]()

---

## Code Entity Mapping

Understanding how installation components map to MALib's code structure.

### Installation to Code Entity Flow

```mermaid
graph TB
    subgraph "Installation Components"
        SETUP_PY["setup.py<br/>Package configuration"]
        INSTALL_SH["install.sh<br/>Automated setup"]
        REQUIREMENTS["install_requires list"]
    end
    
    subgraph "Core MALib Modules"
        RUNNER["malib/runner.py<br/>Ray cluster initialization"]
        SCENARIOS["malib/scenarios/<br/>PSROScenario, MARLScenario"]
        AGENTS["malib/agent/<br/>AgentInterface classes"]
    end
    
    subgraph "Backend Services (Ray Actors)"
        PARAM_SERVER["malib/backend/parameter_server.py<br/>ParameterServer actor"]
        DATASET["malib/backend/offline_dataset_server.py<br/>OfflineDataset actor"]
        INFERENCE["malib/rollout/inference/<br/>InferenceWorkerSet"]
    end
    
    subgraph "Algorithm Implementations"
        POLICIES["malib/rl/*/policy.py<br/>DQNPolicy, PPOPolicy, etc."]
        TRAINERS["malib/rl/*/trainer.py<br/>Algorithm trainers"]
    end
    
    subgraph "Environment Integration"
        ENV_BASE["malib/envs/env.py<br/>Environment base class"]
        VECTOR_ENV["malib/envs/vector_env.py<br/>VectorEnv wrapper"]
        ENV_IMPLS["malib/envs/<br/>gym, openspiel, smac, etc."]
    end
    
    SETUP_PY -->|"defines package"| RUNNER
    SETUP_PY -->|"installs dependencies for"| SCENARIOS
    REQUIREMENTS -->|"ray enables"| PARAM_SERVER
    REQUIREMENTS -->|"ray enables"| DATASET
    REQUIREMENTS -->|"torch powers"| POLICIES
    REQUIREMENTS -->|"torch powers"| TRAINERS
    REQUIREMENTS -->|"gym/pettingzoo provide"| ENV_IMPLS
    REQUIREMENTS -->|"nashpy used by"| SCENARIOS
    
    INSTALL_SH -->|"configures environment for"| RUNNER
    INSTALL_SH -->|"installs SMAC for"| ENV_IMPLS
```

### Key Installation-to-Runtime Mappings

| Installation Component | Runtime Code Entity | Purpose |
|----------------------|-------------------|---------|
| `ray==1.13.0` | [malib/runner.py]() `run()` function | Initializes Ray cluster with `ray.init()` |
| `torch` | [malib/rl/*/policy.py]() `Policy` classes | Neural network implementations |
| `nashpy==0.0.21` | [malib/backend/payoff_manager.py]() | Equilibrium computation in PSRO |
| `gym==0.23.0` | [malib/envs/gym/env.py]() `GymEnv` | Gym environment adapter |
| `open_spiel>=1.0.2` | [malib/envs/open_spiel/env.py]() `OpenSpielEnv` | Game theory environments |
| `pettingzoo` | [malib/envs/pettingzoo/env.py]() `PettingZooEnv` | Multi-agent environments |

**Sources:** [setup.py:41-67](), [malib/runner.py](), [malib/scenarios/]()

---

## Troubleshooting

Common installation issues and their solutions.

### Ray Installation Issues

**Problem:** `ray.init()` fails with connection errors

**Solution:**
```bash
# Check Ray version
pip show ray

# Reinstall Ray
pip uninstall ray -y
pip install ray==1.13.0

# Clear Ray temporary files
rm -rf /tmp/ray
```

### PyTorch/CUDA Issues

**Problem:** PyTorch not using GPU or CUDA version mismatch

**Solution:**
```bash
# Check CUDA availability
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"

# Verify CUDA version
nvcc --version

# Reinstall PyTorch with correct CUDA version
conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.3 -c pytorch -y
```

### Environment Import Errors

**Problem:** Cannot import gym, pettingzoo, or other environments

**Solution:**
```bash
# Check installed versions
pip list | grep -E "gym|pettingzoo|open-spiel"

# Reinstall specific environments
pip install gym==0.23.0 pettingzoo open_spiel>=1.0.2

# For Atari games
pip install autorom==0.4.2
AutoROM -y
```

### PYTHONPATH Issues

**Problem:** `ModuleNotFoundError: No module named 'malib'`

**Solution:**
```bash
# Option 1: Set PYTHONPATH
export PYTHONPATH=/path/to/malib:$PYTHONPATH

# Option 2: Reinstall in editable mode
cd /path/to/malib
pip install -e .

# Verify installation
python -c "import malib; print(malib.__file__)"
```

### Permission Errors

**Problem:** Permission denied during installation

**Solution:**
```bash
# Avoid sudo pip install - use user install or conda environment
pip install --user -e .

# Or ensure conda environment is activated
conda activate malib
pip install -e .
```

**Sources:** [install.sh:1-27](), [setup.py:41-67](), [.github/workflows/test.yml:30-37]()

---

## Platform-Specific Notes

### Ubuntu 18.04/20.04

MALib is primarily tested on Ubuntu. Standard installation should work without modifications:

```bash
# Install system dependencies (if needed)
sudo apt-get update
sudo apt-get install -y build-essential python3-dev

# Proceed with standard installation
./install.sh
```

### Ubuntu 22.04

May require additional compatibility steps:

```bash
# Install older glibc if needed for some dependencies
sudo apt-get install -y libc6

# Use Python 3.9 or 3.10 (3.8 may have compatibility issues)
conda create -n malib python==3.9 -y
```

### Other Linux Distributions

MALib should work on other Linux distributions, but may require manual dependency resolution:

```bash
# Example for CentOS/RHEL
sudo yum groupinstall "Development Tools"
sudo yum install python38-devel

# Proceed with conda/pip installation
```

**Sources:** [README.md:18]()

---

## Next Steps

After successful installation and verification:

1. **Run Quick Start Examples** - See [Quick Start Examples](#1.2) for running your first training experiments
2. **Understand Core Concepts** - Read [Scenarios](#2.1) to learn about execution plans
3. **Explore Environments** - Check [Supported Environments](#4.2) for available training domains
4. **Configure Algorithms** - Review [Algorithm Library](#5) for available RL algorithms

### Useful Commands Reference

```bash
# Activate environment
conda activate malib

# Update MALib to latest version
cd /path/to/malib
git pull
pip install -e . --upgrade

# Run tests
make test

# Build documentation
pip install -e .[dev]
make docs-compile
make docs-view  # Start web server at http://localhost:8000

# Check installed versions
pip list | grep -E "malib|ray|torch|gym"
```

**Sources:** [README.md:64-78](), [CONTRIBUTING.md]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/run_gym.py](examples/run_gym.py)
- [examples/run_psro.py](examples/run_psro.py)
- [malib/rl/common/policy.py](malib/rl/common/policy.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



This page demonstrates how to run your first experiments with MALib using the provided example scripts. Two examples are provided: `run_gym.py` for single-agent reinforcement learning on OpenAI Gym environments, and `run_psro.py` for multi-agent Policy Space Response Oracle (PSRO) training on game-theoretic environments.

For detailed information about installation and environment setup, see [Installation and Setup](#1.1). For deeper understanding of scenarios and their execution plans, see [Scenarios](#2.1) and [PSRO Algorithm](#3.4).

## Prerequisites

Before running the examples, ensure MALib is properly installed and the Python path is configured:

```bash
cd malib
export PYTHONPATH=./
```

If you installed MALib using `pip install -e .`, the path export is not required.

**Sources:** [README.md:50-59]()

## Example 1: Single-Agent RL with Gym (run_gym.py)

The `run_gym.py` script demonstrates basic reinforcement learning on OpenAI Gym environments using the `MARLScenario`. This is the simplest starting point for understanding MALib's training pipeline.

### Execution

```bash
python examples/run_gym.py --env-id CartPole-v1 --log-dir ./logs/
```

**Command-line Arguments:**
| Argument | Default | Description |
|----------|---------|-------------|
| `--env-id` | `CartPole-v1` | OpenAI Gym environment identifier |
| `--log-dir` | `./logs/` | Directory for logs and checkpoints |
| `--use-cuda` | False | Enable CUDA for GPU training |

### Component Configuration Flow

```mermaid
graph TB
    CLI["run_gym.py<br/>Command Line Args"]
    
    subgraph "Configuration Assembly"
        TRAIN_CFG["training_config<br/>{type: IndependentAgent,<br/>trainer_config, custom_config}"]
        ROLLOUT_CFG["rollout_config<br/>{fragment_length: 2000,<br/>num_threads: 2, ...}"]
        ALGO_CFG["algorithms<br/>{'default': (DQNPolicy,<br/>DQNTrainer, {}, {})}"]
        ENV_DESC["env_description<br/>env_desc_gen(env_id)"]
        STOP_CFG["stopping_conditions<br/>{training: {...},<br/>rollout: {...}}"]
    end
    
    SCENARIO["MARLScenario<br/>Encapsulates all configs"]
    RUNNER["run(scenario)<br/>malib.runner"]
    
    subgraph "Execution"
        RAY_INIT["Ray Cluster Init"]
        BACKEND["Backend Services<br/>ParameterServer<br/>OfflineDataset"]
        EXEC_PLAN["marl_execution_plan()<br/>Training Loop"]
    end
    
    CLI --> TRAIN_CFG
    CLI --> ROLLOUT_CFG
    CLI --> ALGO_CFG
    CLI --> ENV_DESC
    CLI --> STOP_CFG
    
    TRAIN_CFG --> SCENARIO
    ROLLOUT_CFG --> SCENARIO
    ALGO_CFG --> SCENARIO
    ENV_DESC --> SCENARIO
    STOP_CFG --> SCENARIO
    
    SCENARIO --> RUNNER
    RUNNER --> RAY_INIT
    RAY_INIT --> BACKEND
    BACKEND --> EXEC_PLAN
```

### Key Configuration Components

The example constructs a `MARLScenario` with the following components:

**Training Configuration** [examples/run_gym.py:48-52]():
- `type`: `IndependentAgent` - uses independent learning without agent communication
- `trainer_config`: DQN trainer settings with 1M total timesteps
- `custom_config`: Additional customization options

**Rollout Configuration** [examples/run_gym.py:53-66]():
- `fragment_length`: 2000 - size of data blocks sent to training
- `num_threads`: 2 - parallel rollout worker threads
- `num_env_per_thread`: 10 - vectorized environments per thread
- `batch_mode`: "time_step" - batching strategy
- `inference_server`: "ray" - distributed inference backend

**Algorithm Specification** [examples/run_gym.py:69-77]():
```python
algorithms = {
    "default": (
        DQNPolicy,      # Policy class
        DQNTrainer,     # Trainer class
        {},             # Model config (uses defaults)
        {"use_cuda": args.use_cuda}  # Custom config
    )
}
```

**Stopping Conditions** [examples/run_gym.py:93-96]():
- Training: `max_iteration: 1e10` - effectively unlimited
- Rollout: `max_iteration: 1000`, `minimum_reward_improvement: 1.0`

**Sources:** [examples/run_gym.py:1-100](), [malib/scenarios/marl_scenario.py:39-41]()

## Example 2: Multi-Agent PSRO (run_psro.py)

The `run_psro.py` script demonstrates the Policy Space Response Oracle algorithm on game-theoretic environments from OpenSpiel. This is MALib's signature algorithm for computing Nash equilibria through iterative best-response training.

### Execution

```bash
python examples/run_psro.py --env_id kuhn_poker --log_dir ./logs/
```

**Command-line Arguments:**
| Argument | Default | Description |
|----------|---------|-------------|
| `--env_id` | `kuhn_poker` | OpenSpiel environment identifier |
| `--log_dir` | `./logs/` | Directory for experiment outputs |

### PSRO Execution Flow

```mermaid
graph TB
    START["run_psro.py<br/>Script Entry"]
    
    subgraph "Scenario Configuration"
        PSRO_CFG["PSROScenario<br/>name, algorithms,<br/>env_description"]
        GLOBAL_STOP["global_stopping_conditions<br/>{max_iteration: 50}"]
        INNER_STOP["stopping_conditions<br/>{training: {max_iteration: 1e4},<br/>rollout: {max_iteration: 100}}"]
        META["meta_solver_type:<br/>fictitious_play"]
    end
    
    RUN["run(scenario)<br/>malib.runner"]
    EXEC["psro_execution_plan()<br/>Outer Loop Controller"]
    
    subgraph "PSRO Iteration"
        EQUIL["Current Equilibrium<br/>{agent: {policy-0: 1.0}}"]
        BR_TRAIN["marl_execution_plan()<br/>Train Best Responses"]
        EXPAND["payoff_manager.expand()<br/>Add new policies to table"]
        EVAL["simulate()<br/>Evaluate matchups"]
        UPDATE["payoff_manager.update_payoff()<br/>Update payoff matrix"]
        COMPUTE["payoff_manager.compute_equilibrium()<br/>Nashpy solver"]
        EXPLOIT["measure_exploitability()<br/>Nash conv metric"]
    end
    
    CHECK{"Converged?<br/>max_iteration<br/>reached"}
    DONE["Training Complete"]
    
    START --> PSRO_CFG
    START --> GLOBAL_STOP
    START --> INNER_STOP
    START --> META
    
    PSRO_CFG --> RUN
    GLOBAL_STOP --> RUN
    INNER_STOP --> RUN
    META --> RUN
    
    RUN --> EXEC
    EXEC --> EQUIL
    EQUIL --> BR_TRAIN
    BR_TRAIN --> EXPAND
    EXPAND --> EVAL
    EVAL --> UPDATE
    UPDATE --> COMPUTE
    COMPUTE --> EXPLOIT
    EXPLOIT --> CHECK
    
    CHECK -->|No| EQUIL
    CHECK -->|Yes| DONE
```

### Key Differences from MARLScenario

The `PSROScenario` extends `MARLScenario` with additional components:

**Global Stopping Conditions** [examples/run_psro.py:93]():
- Controls the outer PSRO loop
- `max_iteration: 50` - maximum PSRO iterations

**Nested Stopping Conditions** [examples/run_psro.py:96-99]():
- `training`: Controls best-response training duration
- `rollout`: Controls evaluation episode count per matchup

**Meta-Solver Configuration** [examples/run_psro.py:46]():
- Default: `fictitious_play` - uses Nashpy's fictitious play solver
- Alternative: `alpharank` - for more complex equilibrium computation

**Sources:** [examples/run_psro.py:1-103](), [malib/scenarios/psro_scenario.py:45-97]()

## Configuration Comparison

The following table highlights the key differences between the two example scenarios:

| Component | run_gym.py | run_psro.py |
|-----------|------------|-------------|
| **Scenario Type** | `MARLScenario` | `PSROScenario` |
| **Environment** | Gym (CartPole-v1) | OpenSpiel (kuhn_poker) |
| **Algorithm** | DQN | DQN (for best responses) |
| **Training Mode** | Continuous | Episodic (PSRO iterations) |
| **Stopping Logic** | Single-level | Two-level (global + inner) |
| **Payoff Management** | None | `PayoffManager` with equilibrium computation |
| **Population** | Single policy | Growing policy population |
| **Execution Plan** | `marl_execution_plan()` | `psro_execution_plan()` |

**Sources:** [examples/run_gym.py:85-99](), [examples/run_psro.py:85-102]()

## Understanding the Execution Workflow

Both examples follow a common execution pattern through the `run()` function:

```mermaid
sequenceDiagram
    participant Script as "Example Script"
    participant Runner as "malib.runner.run()"
    participant Ray as "Ray Cluster"
    participant PS as "ParameterServer Actor"
    participant DS as "OfflineDataset Actor"
    participant Plan as "execution_plan()"
    
    Script->>Runner: run(scenario)
    activate Runner
    
    Runner->>Ray: init_ray_cluster()
    Ray-->>Runner: Cluster ready
    
    Runner->>PS: Start ParameterServer
    Runner->>DS: Start OfflineDataset
    
    PS-->>Runner: Actor ready
    DS-->>Runner: Actor ready
    
    Runner->>Plan: Execute scenario plan
    activate Plan
    
    alt MARLScenario
        Plan->>Plan: marl_execution_plan()
    else PSROScenario
        Plan->>Plan: psro_execution_plan()
    end
    
    Plan-->>Runner: Training complete
    deactivate Plan
    
    Runner->>Ray: Shutdown cluster
    Runner-->>Script: Done
    deactivate Runner
```

### Common Workflow Steps

1. **Scenario Construction** [examples/run_gym.py:85-97](), [examples/run_psro.py:85-100]()
   - Assemble all configuration dictionaries
   - Instantiate `MARLScenario` or `PSROScenario`

2. **Runner Invocation** [examples/run_gym.py:99](), [examples/run_psro.py:102]()
   - Call `run(scenario)` from `malib.runner`
   - Initializes Ray cluster and backend services

3. **Execution Plan** [malib/scenarios/psro_scenario.py:118-214]()
   - Creates `TrainingManager` and `RolloutWorkerManager`
   - Executes algorithm-specific training loop
   - Manages distributed training and evaluation

**Sources:** [malib/runner.py](), [examples/run_gym.py:99](), [examples/run_psro.py:102]()

## Environment Description Generation

Both examples use environment-specific descriptor generators:

**Gym Environment** [examples/run_gym.py:79]():
```python
env_description = env_desc_gen(env_id=args.env_id, scenario_configs={})
```

**OpenSpiel Environment** [examples/run_psro.py:79]():
```python
env_description = env_desc_gen(env_id=args.env_id)
```

The environment description contains:
- `env_id`: Environment identifier
- `config`: Environment-specific configuration
- `possible_agents`: List of agent identifiers
- `observation_spaces`: Space specifications per agent
- `action_spaces`: Action space specifications per agent

**Sources:** [malib/rollout/envs/gym/__init__.py](), [malib/rollout/envs/open_spiel/__init__.py]()

## Agent Mapping Function

Both examples use the identity mapping function [examples/run_gym.py:67](), [examples/run_psro.py:67]():

```python
agent_mapping_func = lambda agent: agent
```

This function maps environment agent identifiers to runtime agent identifiers. The identity mapping means each environment agent trains independently without grouping.

For more complex multi-agent coordination, custom mapping functions can group multiple environment agents into shared training populations. See [Agents and Policies](#2.2) for details.

**Sources:** [examples/run_gym.py:67](), [examples/run_psro.py:67]()

## Log Directory Structure

After execution, logs are organized as follows:

```
logs/
├── gym/[timestamp]/          # run_gym.py output
│   ├── tensorboard/          # TensorBoard logs
│   ├── checkpoints/          # Model checkpoints
│   └── rollout/              # Rollout statistics
└── psro_kuhn_poker/[timestamp]/  # run_psro.py output
    ├── tensorboard/
    ├── checkpoints/
    ├── rollout/
    └── payoff/               # Payoff tables and equilibria
```

Logs include:
- **TensorBoard events**: Training metrics, losses, rewards
- **Checkpoints**: Periodic policy snapshots
- **Rollout data**: Episode returns, evaluation results
- **Payoff data** (PSRO only): Payoff matrices and equilibrium probabilities

**Sources:** [examples/run_gym.py:80-83](), [examples/run_psro.py:80-83]()

## Algorithm Configuration Pattern

Both examples follow the same algorithm specification pattern [examples/run_gym.py:69-77](), [examples/run_psro.py:69-77]():

```python
algorithms = {
    "algorithm_name": (
        PolicyClass,     # e.g., DQNPolicy, PPOPolicy
        TrainerClass,    # e.g., DQNTrainer, PPOTrainer
        model_config,    # {} for defaults, or custom dict
        custom_config    # Additional policy configuration
    )
}
```

The `"default"` key is required for both scenarios. Additional algorithm keys can be specified for heterogeneous agent populations. See [Algorithm Library](#5) for available algorithms.

**Sources:** [examples/run_gym.py:69-77](), [examples/run_psro.py:69-77](), [malib/scenarios/marl_scenario.py]()

## Next Steps

After successfully running these examples:

1. **Customize Environments**: Try different `--env-id` values (see [Supported Environments](#4.2))
2. **Modify Algorithms**: Replace DQN with PPO, A2C, or other algorithms (see [Algorithm Library](#5))
3. **Tune Hyperparameters**: Adjust `trainer_config` and `rollout_config` parameters
4. **Add Monitoring**: Use TensorBoard to visualize training progress (see [Monitoring and Logging](#7.2))
5. **Scale Distributed**: Increase `num_threads` and configure Ray cluster resources (see [Distributed Execution with Ray](#3.2))

For understanding the underlying execution mechanisms, proceed to [Core Concepts](#2) and [Training Infrastructure](#3).

**Sources:** [README.md:50-63](), [examples/run_gym.py:1-100](), [examples/run_psro.py:1-103]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/run_psro.py](examples/run_psro.py)
- [malib/scenarios/marl_scenario.py](malib/scenarios/marl_scenario.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



This document explains the fundamental abstractions and data structures that form the foundation of MALib's architecture. Understanding these core concepts is essential for configuring experiments, extending the framework, and understanding how the system operates.

For information about specific scenario implementations and their execution plans, see [Scenarios](#2.1). For details on the training pipeline and distributed coordination, see [Training Infrastructure](#3). For environment integration specifics, see [Environment Integration](#4).

---

## Fundamental Abstractions

MALib organizes multi-agent reinforcement learning experiments around four primary abstractions that work together to define, execute, and manage training:

### Scenario

A **Scenario** is the top-level abstraction that encapsulates all configuration and orchestration logic for a complete experiment. It defines what environment to use, which algorithms to apply, how to collect data, and when to stop training.

The base `Scenario` class and its concrete implementations serve as the entry point for MALib experiments:

```mermaid
graph TB
    Scenario["Scenario<br/>(Base Class)"]
    MARLScenario["MARLScenario<br/>(Standard MARL)"]
    PSROScenario["PSROScenario<br/>(Population-Based)"]
    
    Scenario --> MARLScenario
    Scenario --> PSROScenario
    
    MARLScenario --> |"inherits"| PSROScenario
    
    subgraph "Configuration Components"
        algorithms["algorithms: Dict<br/>(DQNPolicy, PPOPolicy, etc.)"]
        env_desc["env_description: Dict<br/>(environment metadata)"]
        training_cfg["training_config: Dict<br/>(AgentInterface params)"]
        rollout_cfg["rollout_config: Dict<br/>(data collection params)"]
        stopping["stopping_conditions: Dict<br/>(convergence criteria)"]
    end
    
    Scenario --> algorithms
    Scenario --> env_desc
    Scenario --> training_cfg
    Scenario --> rollout_cfg
    Scenario --> stopping
```

**Sources:** [malib/scenarios/marl_scenario.py:36-83](), [malib/scenarios/psro_scenario.py:45-97](), [examples/run_psro.py:69-100]()

The two main scenario types are:

| Scenario Type | Purpose | Execution Pattern | Use Cases |
|---------------|---------|-------------------|-----------|
| `MARLScenario` | Standard multi-agent RL | Single training loop with concurrent policy updates | Independent learning, cooperative tasks, simple competitive games |
| `PSROScenario` | Population-based training | Iterative best-response training with equilibrium computation | Game-theoretic analysis, finding Nash equilibria, exploitability measurement |

**Sources:** [malib/scenarios/marl_scenario.py:36-83](), [malib/scenarios/psro_scenario.py:45-97]()

### Agent

An **Agent** in MALib is not a single policy, but rather a training interface that manages the lifecycle of one or more policies for a particular runtime agent identity. The `AgentInterface` abstraction handles:

- Policy instantiation and registration
- Communication with `ParameterServer` for weight synchronization
- Data consumption from `OfflineDataset`
- Training coordination via `Trainer` instances

```mermaid
graph TB
    AgentInterface["AgentInterface<br/>(Abstract Base Class)"]
    IndependentAgent["IndependentAgent<br/>(Concrete Implementation)"]
    
    AgentInterface --> IndependentAgent
    
    subgraph "Agent Responsibilities"
        policy_mgmt["Policy Lifecycle<br/>add_policies()"]
        sync["Parameter Sync<br/>sync with ParameterServer"]
        training["Training Coordination<br/>optimize(), step()"]
        data_consume["Data Consumption<br/>consume from OfflineDataset"]
    end
    
    IndependentAgent --> policy_mgmt
    IndependentAgent --> sync
    IndependentAgent --> training
    IndependentAgent --> data_consume
    
    subgraph "Backend Services"
        PS["ParameterServer<br/>(Ray Actor)"]
        ODS["OfflineDataset<br/>(Ray Actor)"]
    end
    
    IndependentAgent -.-> |"get_weights()<br/>set_weights()"| PS
    IndependentAgent -.-> |"start_consumer_pipe()<br/>end_consumer_pipe()"| ODS
```

**Sources:** [examples/run_psro.py:49-52](), Diagram 3 from high-level architecture

The `training_config` dictionary passed to scenarios specifies the agent type and its configuration:

```python
training_config = {
    "type": IndependentAgent,  # Agent class to instantiate
    "trainer_config": {...},   # Algorithm-specific training parameters
    "custom_config": {},        # Additional agent configuration
}
```

**Sources:** [examples/run_psro.py:48-52]()

### Policy

A **Policy** represents a single parameterized strategy for an agent. It encapsulates:

- Neural network architectures (actor, critic, value networks)
- Observation preprocessing logic
- Action distribution sampling
- State dictionaries for serialization

Each policy is an instance of an algorithm-specific class (e.g., `DQNPolicy`, `PPOPolicy`) that inherits from a common `Policy` base class.

```mermaid
graph LR
    Policy["Policy<br/>(Abstract Base)"]
    
    subgraph "Value-Based Policies"
        DQNPolicy["DQNPolicy"]
        QMIXPolicy["QMIXPolicy"]
    end
    
    subgraph "Policy Gradient"
        PPOPolicy["PPOPolicy"]
        A2CPolicy["A2CPolicy"]
    end
    
    subgraph "Actor-Critic"
        SACPolicy["SACPolicy"]
        MAPPOPolicy["MAPPOPolicy"]
    end
    
    Policy --> DQNPolicy
    Policy --> QMIXPolicy
    Policy --> PPOPolicy
    Policy --> A2CPolicy
    Policy --> SACPolicy
    Policy --> MAPPOPolicy
    
    subgraph "Policy Components"
        networks["Neural Networks<br/>(actor, critic, Q-networks)"]
        preprocessor["Preprocessor<br/>(observation processing)"]
        distribution["Distribution<br/>(action sampling)"]
        state["State Dict<br/>(weights, optimizer state)"]
    end
    
    DQNPolicy -.-> networks
    PPOPolicy -.-> networks
    DQNPolicy -.-> preprocessor
    PPOPolicy -.-> preprocessor
    PPOPolicy -.-> distribution
    DQNPolicy -.-> state
```

**Sources:** [examples/run_psro.py:70-76](), Diagram 3 and Diagram 6 from high-level architecture

Policies are paired with algorithm-specific `Trainer` classes that implement the update logic:

| Algorithm | Policy Class | Trainer Class | Training Method |
|-----------|-------------|---------------|-----------------|
| DQN | `DQNPolicy` | `DQNTrainer` | Q-learning with experience replay |
| PPO | `PPOPolicy` | `PPOTrainer` | Clipped surrogate objective |
| MAPPO | `MAPPOPolicy` | `MAPPOTrainer` | Multi-agent PPO with centralized value |
| SAC | `SACPolicy` | `SACTrainer` | Maximum entropy RL |

**Sources:** [examples/run_psro.py:69-76](), Diagram 6 from high-level architecture

### StrategySpec

A **StrategySpec** (Strategy Specification) is a registry and factory for policies belonging to a specific agent. It manages:

- Policy metadata and identification
- Policy sampling probabilities (for population-based methods)
- Policy factory functions for instantiation
- Versioning and tracking of policy populations

```mermaid
graph TB
    StrategySpec["StrategySpec"]
    
    subgraph "StrategySpec Data"
        spec_id["id: str<br/>(unique identifier)"]
        policy_ids["policy_ids: List[str]<br/>(registered policies)"]
        prob_list["prob_list: Dict<br/>(sampling probabilities)"]
        meta_data["meta_data: Dict<br/>(policy metadata)"]
        gen_fn["gen_policy()<br/>(factory function)"]
    end
    
    StrategySpec --> spec_id
    StrategySpec --> policy_ids
    StrategySpec --> prob_list
    StrategySpec --> meta_data
    StrategySpec --> gen_fn
    
    subgraph "Usage Context"
        TrainingManager["TrainingManager<br/>add_policies()"]
        RolloutManager["RolloutWorkerManager<br/>rollout()"]
        PayoffManager["PayoffManager<br/>expand()"]
    end
    
    TrainingManager --> |"creates"| StrategySpec
    RolloutManager --> |"samples from"| StrategySpec
    PayoffManager --> |"tracks"| StrategySpec
```

**Sources:** [malib/scenarios/psro_scenario.py:177-189](), [malib/scenarios/marl_scenario.py:122-136](), Diagram 2 and Diagram 3 from high-level architecture

In PSRO scenarios, the `StrategySpec` maintains probability distributions over policies for equilibrium strategies:

```python
# Example equilibrium stored in StrategySpec
equilibrium = {
    "agent_0": {"policy-0": 0.3, "policy-1": 0.7},
    "agent_1": {"policy-0": 0.5, "policy-1": 0.5}
}
```

**Sources:** [malib/scenarios/psro_scenario.py:159-161](), [malib/scenarios/marl_scenario.py:131-136]()

---

## Configuration Model

MALib uses a hierarchical configuration model where scenarios aggregate multiple configuration dictionaries that control different aspects of the training pipeline:

### Algorithm Specification

The `algorithms` dictionary maps algorithm names to tuples of `(Policy, Trainer, model_config, trainer_config)`:

```mermaid
graph TB
    algorithms["algorithms: Dict[str, Tuple]"]
    
    subgraph "Algorithm Tuple Structure"
        policy_cls["Policy Class<br/>(e.g., DQNPolicy)"]
        trainer_cls["Trainer Class<br/>(e.g., DQNTrainer)"]
        model_cfg["model_config: Dict<br/>(network architecture)"]
        train_cfg["trainer_config: Dict<br/>(hyperparameters)"]
    end
    
    algorithms --> policy_cls
    algorithms --> trainer_cls
    algorithms --> model_cfg
    algorithms --> train_cfg
    
    subgraph "Instantiation Flow"
        AgentInterface["AgentInterface"]
        StrategySpec["StrategySpec"]
        Policy["Policy Instance"]
        Trainer["Trainer Instance"]
    end
    
    AgentInterface --> |"uses algorithms"| StrategySpec
    StrategySpec --> |"gen_policy()"| Policy
    AgentInterface --> |"creates"| Trainer
```

**Sources:** [examples/run_psro.py:69-76]()

Example algorithm specification from `run_psro.py`:

```python
algorithms = {
    "default": (
        DQNPolicy,           # Policy class
        DQNTrainer,          # Trainer class
        {},                  # model_config (empty uses defaults)
        {},                  # trainer_config (empty uses defaults)
    )
}
```

**Sources:** [examples/run_psro.py:69-76]()

### Training Configuration

The `training_config` dictionary specifies how `AgentInterface` instances are created and configured:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | Class | Agent class to instantiate (e.g., `IndependentAgent`) |
| `trainer_config` | Dict | Algorithm hyperparameters (learning rate, batch size, etc.) |
| `custom_config` | Dict | Additional agent-specific configuration |

**Sources:** [examples/run_psro.py:48-52](), [malib/scenarios/marl_scenario.py:60]()

### Rollout Configuration

The `rollout_config` dictionary controls data collection behavior:

| Field | Type | Purpose |
|-------|------|---------|
| `fragment_length` | int | Timesteps collected per rollout thread |
| `max_step` | int | Maximum steps per episode |
| `num_eval_episodes` | int | Episodes for evaluation |
| `num_threads` | int | Parallel rollout threads |
| `num_env_per_thread` | int | Environment instances per thread |
| `batch_mode` | str | Data batching strategy (`"time_step"` or `"episode"`) |
| `inference_server` | str | Inference backend (`"local"`, `"pipe"`, or `"ray"`) |

**Sources:** [examples/run_psro.py:53-66]()

### Stopping Conditions

Both scenarios and individual training/rollout phases use `stopping_conditions` dictionaries to define convergence criteria:

```mermaid
graph TB
    subgraph "Global Stopping"
        global["global_stopping_conditions<br/>(PSROScenario only)"]
        max_iter["max_iteration: int<br/>(PSRO iterations)"]
    end
    
    subgraph "Phase-Specific Stopping"
        phase["stopping_conditions: Dict"]
        training_stop["training: Dict<br/>(training loop)"]
        rollout_stop["rollout: Dict<br/>(data collection)"]
    end
    
    global --> max_iter
    phase --> training_stop
    phase --> rollout_stop
    
    training_stop --> |"max_iteration<br/>max_timesteps"| TrainingManager["TrainingManager"]
    rollout_stop --> |"max_iteration"| RolloutManager["RolloutWorkerManager"]
```

**Sources:** [examples/run_psro.py:93-99](), [malib/scenarios/psro_scenario.py:72]()

---

## Execution Flow

The following diagram shows how core concepts interact during a typical training execution:

```mermaid
sequenceDiagram
    participant User
    participant Scenario
    participant TrainingMgr as "TrainingManager"
    participant RolloutMgr as "RolloutWorkerManager"
    participant Agent as "AgentInterface"
    participant StrategySpec
    
    User->>Scenario: "Instantiate with configs"
    Note over Scenario: "algorithms, training_config,<br/>rollout_config, env_description"
    
    Scenario->>TrainingMgr: "Initialize with algorithms"
    Scenario->>RolloutMgr: "Initialize with env_desc"
    
    TrainingMgr->>Agent: "Create AgentInterface instances"
    Note over Agent: "One per runtime agent identity"
    
    TrainingMgr->>Agent: "add_policies(n)"
    Agent->>StrategySpec: "Create StrategySpec"
    Agent->>StrategySpec: "Register policy IDs"
    StrategySpec-->>Agent: "Return StrategySpec"
    Agent-->>TrainingMgr: "Return strategy_specs Dict"
    
    TrainingMgr->>Agent: "run(data_entrypoints)"
    Note over Agent: "Start training loop"
    
    RolloutMgr->>RolloutMgr: "rollout(strategy_specs)"
    Note over RolloutMgr: "Collect data using policies<br/>from StrategySpecs"
    
    loop "Training Loop"
        Agent->>Agent: "Consume data from OfflineDataset"
        Agent->>Agent: "Update policy via Trainer"
        Agent->>Agent: "Sync weights to ParameterServer"
    end
    
    RolloutMgr-->>Scenario: "Rollout complete"
    TrainingMgr-->>Scenario: "Training complete"
    Scenario-->>User: "Experiment finished"
```

**Sources:** [malib/scenarios/marl_scenario.py:85-160](), [malib/scenarios/psro_scenario.py:118-214]()

### Concept Mapping to Code Entities

This table maps abstract concepts to their concrete implementations in the codebase:

| Concept | Primary Interface | Concrete Classes | Key Methods | File Locations |
|---------|------------------|------------------|-------------|----------------|
| **Scenario** | `Scenario` | `MARLScenario`, `PSROScenario` | `execution_plan()` | [malib/scenarios/]()|
| **Agent** | `AgentInterface` | `IndependentAgent` | `add_policies()`, `run()`, `optimize()` | [malib/agent/]()|
| **Policy** | `Policy` | `DQNPolicy`, `PPOPolicy`, `MAPPOPolicy`, etc. | `compute_action()`, `load_state_dict()` | [malib/rl/]()|
| **Trainer** | `Trainer` | `DQNTrainer`, `PPOTrainer`, `MAPPOTrainer`, etc. | `train()`, `optimize()` | [malib/rl/]()|
| **StrategySpec** | `StrategySpec` | `StrategySpec` | `gen_policy()`, `update_prob_list()` | [malib/common/strategy_spec.py]()|

**Sources:** All subsections above

### Data Flow Through Core Concepts

```mermaid
graph TB
    subgraph "Configuration Phase"
        User["User Code<br/>(run_psro.py)"]
        Scenario["Scenario Instance"]
        configs["Configuration Dicts<br/>(algorithms, training_config,<br/>rollout_config)"]
    end
    
    subgraph "Instantiation Phase"
        TrainingMgr["TrainingManager"]
        RolloutMgr["RolloutWorkerManager"]
        Agents["AgentInterface Instances"]
        Specs["StrategySpec Instances"]
    end
    
    subgraph "Execution Phase"
        Policies["Policy Instances"]
        Trainers["Trainer Instances"]
        Data["Training Data<br/>(trajectories, batches)"]
    end
    
    User --> |"creates"| Scenario
    User --> |"defines"| configs
    Scenario --> |"aggregates"| configs
    
    Scenario --> |"initializes"| TrainingMgr
    Scenario --> |"initializes"| RolloutMgr
    
    TrainingMgr --> |"creates"| Agents
    Agents --> |"registers"| Specs
    
    Specs --> |"generates"| Policies
    Agents --> |"instantiates"| Trainers
    
    RolloutMgr --> |"collects"| Data
    Data --> |"consumed by"| Trainers
    Trainers --> |"updates"| Policies
```

**Sources:** [examples/run_psro.py:85-102](), [malib/scenarios/marl_scenario.py:85-160](), [malib/scenarios/psro_scenario.py:118-214]()

The core concepts work together to provide a clean separation of concerns:

- **Scenarios** define the overall experiment structure and orchestration logic
- **Agents** manage policy lifecycle and training processes
- **Policies** encapsulate learnable behaviors and neural networks
- **StrategySpecs** track policy populations and sampling distributions
- **Configuration dictionaries** parameterize all aspects of the system without requiring code changes

This design enables researchers to conduct complex multi-agent experiments by simply composing configuration dictionaries, while the framework handles distributed execution, synchronization, and coordination automatically.

**Sources:** [README.md:12](), Diagram 1 from high-level architecture

---

# Page: Scenarios

# Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/run_psro.py](examples/run_psro.py)
- [malib/scenarios/marl_scenario.py](malib/scenarios/marl_scenario.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



## Purpose and Scope

This document describes the **Scenario** abstraction in MALib, which serves as the top-level configuration and orchestration interface for multi-agent reinforcement learning experiments. Scenarios encapsulate all experimental settings including algorithms, environments, training configurations, and execution logic. They define the execution plan that coordinates training and rollout managers to implement specific learning paradigms.

This page covers the Scenario base class and its two main implementations: `MARLScenario` for standard MARL training and `PSROScenario` for population-based Policy Space Response Oracle methods. For information about the distributed execution infrastructure that scenarios orchestrate, see [Runner and Orchestration](#3.1). For details on the training and rollout managers that scenarios control, see [Training Infrastructure](#3).

---

## Scenario Class Hierarchy

MALib provides a hierarchical scenario system where specialized scenarios inherit from a common base. The following diagram illustrates this hierarchy:

**Scenario Class Inheritance Structure**

```mermaid
classDiagram
    class Scenario {
        +str name
        +str log_dir
        +Dict env_description
        +Dict algorithms
        +LambdaType agent_mapping_func
        +Dict training_config
        +Dict rollout_config
        +Dict stopping_conditions
        +Dict dataset_config
        +Dict parameter_server_config
        +ParameterServer parameter_server
        +OfflineDataset dataset_server
    }
    
    class MARLScenario {
        +int num_worker
        +int num_policy_each_interface
        +Dict resource_config
        +TrainingManager training_manager
        +RolloutWorkerManager rollout_manager
    }
    
    class PSROScenario {
        +str meta_solver_type
        +Dict global_stopping_conditions
        +Dict prob_list_each
    }
    
    Scenario <|-- MARLScenario
    MARLScenario <|-- PSROScenario
```

Sources: [malib/scenarios/marl_scenario.py:36-83](), [malib/scenarios/psro_scenario.py:45-97]()

---

## Core Scenario Attributes

All scenarios share a common set of attributes that define the experimental configuration. The following table summarizes these key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Scenario identifier used for experiment tagging and logging |
| `log_dir` | `str` | Directory path for storing logs and checkpoints |
| `algorithms` | `Dict[str, Any]` | Algorithm registry mapping names to (Policy, Trainer, model_config, optim_config) tuples; must include "default" |
| `env_description` | `Dict[str, Any]` | Environment specification including env_id, possible_agents, and configuration |
| `training_config` | `Dict[str, Any]` | Training configuration with type (e.g., IndependentAgent), trainer_config, and custom_config |
| `rollout_config` | `Dict[str, Any]` | Rollout settings including fragment_length, num_threads, num_env_per_thread, eval_interval |
| `agent_mapping_func` | `LambdaType` | Function mapping environment agent IDs to runtime IDs (default: identity function) |
| `stopping_conditions` | `Dict[str, Any]` | Nested dict with "training" and "rollout" stopping criteria (e.g., max_iteration) |
| `dataset_config` | `Dict[str, Any]` | Configuration for OfflineDataset backend service |
| `parameter_server_config` | `Dict[str, Any]` | Configuration for ParameterServer backend service |

Sources: [malib/scenarios/marl_scenario.py:37-66](), [examples/run_psro.py:45-66]()

---

## MARLScenario

`MARLScenario` provides the standard execution plan for multi-agent reinforcement learning experiments. It coordinates a single training phase where all agents learn concurrently with data collection.

### Key Features

- **Single Training Phase**: Executes one coordinated training and rollout cycle
- **Policy-per-Agent**: Creates one policy per agent interface by default (`num_policy_each_interface = 1`)
- **Parallel Workers**: Supports multiple rollout workers (`num_worker`) for distributed data collection
- **Resource Management**: Allows separate resource allocation for training and rollout processes

### Configuration Structure

```mermaid
graph TB
    subgraph "MARLScenario Configuration"
        MS[MARLScenario]
        
        TRAIN_CFG["training_config<br/>{type, trainer_config, custom_config}"]
        ROLLOUT_CFG["rollout_config<br/>{fragment_length, num_threads,<br/>num_env_per_thread, eval_interval}"]
        ALGO_CFG["algorithms<br/>{default: (Policy, Trainer,<br/>model_config, optim_config)}"]
        STOP_CFG["stopping_conditions<br/>{training: {...}, rollout: {...}}"]
        RES_CFG["resource_config<br/>{training: {...}, rollout: {...}}"]
    end
    
    MS --> TRAIN_CFG
    MS --> ROLLOUT_CFG
    MS --> ALGO_CFG
    MS --> STOP_CFG
    MS --> RES_CFG
```

Sources: [malib/scenarios/marl_scenario.py:36-83]()

### MARL Execution Plan

The `execution_plan` function in `marl_scenario.py` orchestrates the standard MARL training workflow:

**MARL Execution Sequence**

```mermaid
sequenceDiagram
    participant EP as execution_plan
    participant TM as TrainingManager
    participant RM as RolloutWorkerManager
    participant PS as ParameterServer
    participant DS as OfflineDataset
    
    EP->>TM: Initialize TrainingManager
    EP->>RM: Initialize RolloutWorkerManager
    
    EP->>TM: add_policies(n=1)
    TM-->>EP: strategy_specs
    
    EP->>TM: run(data_entrypoints)
    activate TM
    Note over TM: Start training tasks<br/>for all agents
    
    EP->>RM: rollout(task_list)
    activate RM
    Note over RM: Start data collection
    
    par Training Loop
        TM->>DS: Request batches
        DS-->>TM: Training data
        TM->>TM: Update policies
        TM->>PS: Push weights
    and Rollout Loop
        RM->>PS: Get policy weights
        RM->>RM: Simulate episodes
        RM->>DS: Store trajectories
    end
    
    RM->>RM: Wait for completion
    deactivate RM
    
    EP->>TM: cancel_pending_tasks()
    deactivate TM
    
    EP->>RM: terminate()
    EP->>TM: terminate()
```

Sources: [malib/scenarios/marl_scenario.py:85-161]()

The execution plan performs the following steps:

1. **Initialize Managers**: Creates `TrainingManager` and `RolloutWorkerManager` instances
2. **Add Policies**: Calls `training_manager.add_policies()` to create initial policy instances
3. **Start Training**: Launches training tasks with `training_manager.run()`
4. **Start Rollout**: Launches data collection with `rollout_manager.rollout()`
5. **Wait for Completion**: Uses `ThreadPoolExecutor` to wait for both managers
6. **Cleanup**: Terminates managers and releases resources

Sources: [malib/scenarios/marl_scenario.py:85-161]()

---

## PSROScenario

`PSROScenario` extends `MARLScenario` to implement Policy Space Response Oracle (PSRO) algorithms. PSRO iteratively trains best-response policies against Nash equilibrium strategies, expanding the policy population over time.

### Additional Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `meta_solver_type` | `str` | Meta-game solver ("fictitious_play" or "alpharank") |
| `global_stopping_conditions` | `Dict[str, Any]` | Outer loop stopping criteria (e.g., max_iteration) |
| `prob_list_each` | `Dict[str, Dict[str, float]]` | Current Nash equilibrium probabilities per agent |

Sources: [malib/scenarios/psro_scenario.py:45-97]()

### PSRO Execution Plan

The PSRO execution plan implements a double-loop structure: an outer loop for PSRO iterations and an inner loop for best-response training:

**PSRO Double-Loop Structure**

```mermaid
graph TB
    subgraph "PSRO Outer Loop (Global Iterations)"
        START[Initialize Equilibrium]
        BR[Train Best Responses<br/>marl_execution_plan]
        EXPAND[Expand Payoff Table<br/>payoff_manager.expand]
        EVAL[Evaluate New Matchups<br/>simulate]
        UPDATE[Update Payoff Matrix<br/>payoff_manager.update_payoff]
        SOLVE[Compute New Equilibrium<br/>payoff_manager.compute_equilibrium]
        MEASURE[Measure Exploitability<br/>nash_conv]
        CHECK{Converged?}
        END[Return Final Equilibrium]
    end
    
    START --> BR
    BR --> EXPAND
    EXPAND --> EVAL
    EVAL --> UPDATE
    UPDATE --> SOLVE
    SOLVE --> MEASURE
    MEASURE --> CHECK
    CHECK -->|No| BR
    CHECK -->|Yes| END
```

Sources: [malib/scenarios/psro_scenario.py:118-215]()

### Key Components in PSRO

**PSRO Component Interaction**

```mermaid
graph TB
    subgraph "PSRO Scenario Components"
        PSRO[PSROScenario]
        TM[TrainingManager]
        RM[RolloutWorkerManager]
        PM[PayoffManager]
        
        PSRO -->|creates| TM
        PSRO -->|creates| RM
        PSRO -->|creates| PM
    end
    
    subgraph "PSRO Execution Flow"
        EQUILIBRIUM[Current Equilibrium<br/>prob_list_each]
        TRAIN[Best Response Training]
        PAYOFF[Payoff Evaluation]
        SOLVE[Nash Equilibrium Solver]
        
        EQUILIBRIUM --> TRAIN
        TRAIN --> PAYOFF
        PAYOFF --> SOLVE
        SOLVE --> EQUILIBRIUM
    end
    
    PSRO --> EQUILIBRIUM
    TM --> TRAIN
    RM --> PAYOFF
    PM --> SOLVE
```

Sources: [malib/scenarios/psro_scenario.py:118-215]()

### PSRO Algorithm Details

The PSRO execution plan iterates through the following steps:

1. **Initialize Equilibrium** ([psro_scenario.py:159-161]()): Start with uniform probabilities over initial policies
2. **Train Best Responses** ([psro_scenario.py:172-174]()): Call `marl_execution_plan` to train new policies against equilibrium
3. **Expand Payoff Table** ([psro_scenario.py:177-178]()): Add new policies to `PayoffManager`
4. **Retrieve Evaluation Matchups** ([psro_scenario.py:181-183]()): Get policy combinations that need evaluation
5. **Simulate Games** ([psro_scenario.py:185]()): Run `simulate()` to evaluate policy matchups
6. **Update Payoffs** ([psro_scenario.py:186]()): Store evaluation results in payoff matrix
7. **Compute Equilibrium** ([psro_scenario.py:189]()): Solve meta-game using Nash solver (Nashpy)
8. **Measure Exploitability** ([psro_scenario.py:193-210]()): Calculate Nash convergence metric
9. **Check Convergence** ([psro_scenario.py:213-214]()): Evaluate global stopping conditions

Sources: [malib/scenarios/psro_scenario.py:118-215]()

### The simulate Function

The `simulate` function is a key helper that evaluates a list of strategy specification combinations:

```mermaid
sequenceDiagram
    participant PSRO as PSROScenario
    participant SIM as simulate
    participant RM as RolloutWorkerManager
    
    PSRO->>SIM: simulate(rollout_manager, strategy_specs_list)
    SIM->>RM: simulate(strategy_specs_list)
    activate RM
    Note over RM: Dispatch evaluation tasks<br/>to rollout workers
    RM->>RM: Run games for each matchup
    RM-->>SIM: ordered_results
    deactivate RM
    SIM->>SIM: zip(specs, results)
    SIM-->>PSRO: List[Tuple[specs, results]]
```

Sources: [malib/scenarios/psro_scenario.py:99-116]()

---

## Configuration Examples

### Basic MARLScenario Example

This example from `run_gym.py` demonstrates a standard MARL scenario configuration:

```python
# Algorithm configuration
algorithms = {
    "default": (
        PPOPolicy,
        PPOTrainer,
        {},  # model_config
        {}   # optim_config
    )
}

# Training configuration
training_config = {
    "type": IndependentAgent,
    "trainer_config": trainer_config,
    "custom_config": {}
}

# Rollout configuration
rollout_config = {
    "fragment_length": 2000,
    "max_step": 200,
    "num_eval_episodes": 10,
    "num_threads": 2,
    "num_env_per_thread": 10,
    "eval_interval": 1,
    "inference_server": "ray"
}

# Instantiate scenario
scenario = MARLScenario(
    name="gym_experiment",
    log_dir="./logs/",
    algorithms=algorithms,
    env_description=env_description,
    training_config=training_config,
    rollout_config=rollout_config,
    agent_mapping_func=lambda agent: agent,
    num_worker=1,
    stopping_conditions={
        "training": {"max_iteration": 1000},
        "rollout": {"max_iteration": 100}
    }
)
```

Sources: [examples/run_psro.py:44-100]()

### PSROScenario Example

This example from `run_psro.py` shows PSRO-specific configuration:

```python
# Same algorithm, training, and rollout configs as above

scenario = PSROScenario(
    name=f"psro_{env_id}",
    log_dir=runtime_logdir,
    algorithms=algorithms,
    env_description=env_description,
    training_config=training_config,
    rollout_config=rollout_config,
    global_stopping_conditions={"max_iteration": 50},  # PSRO outer loop
    agent_mapping_func=agent_mapping_func,
    stopping_conditions={
        "training": {"max_iteration": int(1e4)},  # Best response training
        "rollout": {"max_iteration": 100}         # Evaluation rollouts
    },
    meta_solver_type="fictitious_play"  # Nash equilibrium solver
)
```

Key differences for PSRO:
- **global_stopping_conditions**: Controls outer PSRO loop iterations
- **meta_solver_type**: Specifies equilibrium computation method
- **stopping_conditions**: Controls inner best-response training

Sources: [examples/run_psro.py:85-100]()

---

## Scenario Lifecycle

The following diagram illustrates how scenarios bridge user configuration to runtime execution:

**Scenario Lifecycle and Component Initialization**

```mermaid
graph TB
    subgraph "User Configuration"
        USER[User Code<br/>run_psro.py, run_gym.py]
        CONFIG["Configuration Dicts<br/>algorithms, training_config,<br/>rollout_config, env_description"]
    end
    
    subgraph "Scenario Layer"
        SCENARIO[Scenario Instance<br/>PSROScenario or MARLScenario]
        EXEC_PLAN[execution_plan Function]
    end
    
    subgraph "Manager Layer"
        TM[TrainingManager]
        RM[RolloutWorkerManager]
        PM[PayoffManager<br/>PSRO only]
    end
    
    subgraph "Backend Services (Ray Actors)"
        PS[ParameterServer]
        DS[OfflineDataset]
    end
    
    subgraph "Runtime Components"
        AGENTS[Agent Actors<br/>IndependentAgent instances]
        WORKERS[RolloutWorker Actors]
        INF[InferenceWorkerSet Actors]
    end
    
    USER --> CONFIG
    CONFIG --> SCENARIO
    USER --->|run(scenario)| RUNNER[malib.runner.run]
    
    RUNNER -->|initialize backend| PS
    RUNNER -->|initialize backend| DS
    RUNNER -->|call| EXEC_PLAN
    
    EXEC_PLAN --> TM
    EXEC_PLAN --> RM
    EXEC_PLAN --> PM
    
    TM -->|spawn| AGENTS
    RM -->|spawn| WORKERS
    RM -->|spawn| INF
    
    AGENTS <-->|weights| PS
    AGENTS <-->|data| DS
    INF <-->|weights| PS
    WORKERS -->|trajectories| DS
```

Sources: [malib/scenarios/psro_scenario.py:118-215](), [malib/scenarios/marl_scenario.py:85-161]()

---

## Algorithm Configuration Format

The `algorithms` dictionary maps algorithm names to 4-tuples specifying the complete algorithm configuration:

```python
algorithms = {
    "algorithm_name": (
        PolicyClass,      # e.g., DQNPolicy, PPOPolicy
        TrainerClass,     # e.g., DQNTrainer, PPOTrainer
        model_config,     # Dict or {} for defaults
        optimizer_config  # Dict or {} for defaults
    )
}
```

The "default" algorithm is mandatory and used when no specific algorithm is requested. Additional algorithms can be registered for heterogeneous agent experiments.

**Algorithm Selection Flow**

```mermaid
graph LR
    SCENARIO[Scenario.algorithms]
    TM[TrainingManager]
    AGENT[AgentInterface]
    SPEC[StrategySpec]
    POLICY[Policy Instance]
    
    SCENARIO -->|algorithms dict| TM
    TM -->|instantiate| AGENT
    AGENT -->|create| SPEC
    SPEC -->|factory method| POLICY
    
    POLICY -.PolicyClass from.-> SCENARIO
```

Sources: [examples/run_psro.py:69-77](), [malib/scenarios/marl_scenario.py:96-105]()

---

## Stopping Conditions

Scenarios use hierarchical stopping conditions to control execution at different levels:

### MARLScenario Stopping Conditions

```python
stopping_conditions = {
    "training": {
        "max_iteration": 1000,      # Training iterations
        "max_timesteps": 1e6,        # Total environment steps
        "time_budget": 3600          # Wall-clock seconds
    },
    "rollout": {
        "max_iteration": 100,        # Rollout epochs
        "max_episodes": 10000        # Total episodes collected
    }
}
```

### PSROScenario Stopping Conditions

PSROScenario adds `global_stopping_conditions` for the outer PSRO loop:

```python
global_stopping_conditions = {
    "max_iteration": 50,            # PSRO iterations
    "nash_conv_threshold": 0.01     # Exploitability convergence
}

stopping_conditions = {
    "training": {"max_iteration": int(1e4)},  # Per best-response training
    "rollout": {"max_iteration": 100}         # Per evaluation phase
}
```

The stopping system uses `get_stopper` from [malib/utils/stopping_conditions.py]() to create stopper objects that track progress and determine termination.

Sources: [malib/scenarios/psro_scenario.py:93-99](), [malib/scenarios/psro_scenario.py:157]()

---

## Summary Table

| Feature | MARLScenario | PSROScenario |
|---------|--------------|--------------|
| **Base Class** | `Scenario` | `MARLScenario` |
| **Training Mode** | Single phase | Iterative best-response |
| **Policy Population** | Fixed | Expanding |
| **Equilibrium Computation** | No | Yes (Nash solver) |
| **Payoff Management** | No | Yes (`PayoffManager`) |
| **Stopping Levels** | 1 (training/rollout) | 2 (global + training/rollout) |
| **Primary Use Case** | Standard MARL | Game-theoretic MARL |
| **Execution Plan** | `marl_execution_plan` | `execution_plan` (custom) |

Sources: [malib/scenarios/marl_scenario.py:36-83](), [malib/scenarios/psro_scenario.py:45-97]()

---

# Page: Agents and Policies

# Agents and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/run_gym.py](examples/run_gym.py)
- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/agent/indepdent_agent.py](malib/agent/indepdent_agent.py)
- [malib/rl/common/policy.py](malib/rl/common/policy.py)

</details>



## Purpose and Scope

This document describes the agent-policy architecture in MALib, covering how training components are organized, how policies are managed, and how agents coordinate with backend services during training. The agent abstraction encapsulates the training logic for a group of environment agents, while policies represent the neural network models and action selection logic.

For information about how policies are organized into collections and sampled during execution, see [Strategy Specifications](#2.3). For details on specific algorithm implementations (DQN, PPO, MAPPO, etc.), see [Algorithm Library](#5). For the distributed execution and backend services that agents interact with, see [Backend Services](#6).

---

## Agent-Policy Architecture Overview

The agent-policy architecture in MALib separates concerns between training coordination (`AgentInterface`), policy representation (`Policy`), and learning algorithms (`Trainer`). This modular design enables easy experimentation with different algorithms while maintaining consistent interfaces for distributed coordination.

```mermaid
graph TB
    subgraph "Agent Layer"
        AI["AgentInterface<br/>(Abstract Base)"]
        IA["IndependentAgent<br/>(Concrete)"]
    end
    
    subgraph "Policy Management"
        SS["StrategySpec<br/>Policy Registry"]
        POL["Policy Instances<br/>Networks + Distributions"]
    end
    
    subgraph "Training Components"
        TRAINER["Trainer<br/>Algorithm Logic"]
        NETWORKS["Neural Networks<br/>Actor/Critic/etc"]
    end
    
    subgraph "Backend Services"
        PS["ParameterServer<br/>Weight Storage"]
        ODS["OfflineDataset<br/>Experience Replay"]
    end
    
    AI -->|"manages"| SS
    AI -->|"instantiates"| POL
    AI -->|"uses"| TRAINER
    AI <-->|"sync weights"| PS
    AI <-->|"consume batches"| ODS
    
    IA -.->|"implements"| AI
    
    SS -->|"creates"| POL
    POL -->|"contains"| NETWORKS
    TRAINER -->|"updates"| POL
```

**Sources:** [malib/agent/agent_interface.py:54-397](), [malib/agent/indepdent_agent.py:32-77](), [malib/rl/common/policy.py:63-330]()

---

## AgentInterface

`AgentInterface` is the abstract base class that defines the contract for all training agents in MALib. It serves as a Ray actor that manages the training lifecycle for a group of environment agents.

### Core Responsibilities

| Responsibility | Description |
|----------------|-------------|
| Policy Management | Maintains a `StrategySpec` registry and creates/manages policy instances |
| Backend Coordination | Connects to `ParameterServer` and `OfflineDataset` actors |
| Training Execution | Coordinates the training loop, data consumption, and weight synchronization |
| State Tracking | Tracks training progress (steps, epochs) and active policy tuples |

### Initialization

The constructor [malib/agent/agent_interface.py:58-138]() takes the following key parameters:

- `experiment_tag`: Identifies the experiment
- `runtime_id`: Unique identifier for this agent instance (maps to a group of environment agents)
- `env_desc`: Environment description including observation/action spaces
- `algorithms`: Dictionary mapping algorithm names to tuples of `(policy_cls, trainer_cls, model_config, custom_config)`
- `governed_agents`: Tuple of environment agent IDs this training agent manages
- `trainer_config`: Configuration for the trainer

During initialization, the agent:
1. Creates a `StrategySpec` for policy management [malib/agent/agent_interface.py:102-117]()
2. Instantiates the trainer from the algorithm specification [malib/agent/agent_interface.py:132]()
3. Sets up TensorBoard logging [malib/agent/agent_interface.py:128]()
4. Determines device placement (CPU/GPU) [malib/agent/agent_interface.py:94]()

### Backend Connection

Agents connect to backend services via the `connect()` method [malib/agent/agent_interface.py:160-189]():

```mermaid
sequenceDiagram
    participant Agent as AgentInterface
    participant Ray as Ray Runtime
    participant PS as ParameterServer
    participant DS as OfflineDataset
    
    Agent->>Ray: get_actor("parameter_server")
    Ray-->>Agent: ParameterServer reference
    Agent->>Ray: get_actor("offline_dataset")
    Ray-->>Agent: OfflineDataset reference
    
    Note over Agent: Connection established
```

The method attempts to retrieve named actors with retry logic, using default names from `malib.settings` if not specified.

**Sources:** [malib/agent/agent_interface.py:160-189]()

### Policy Management

Agents manage policies through several key methods:

#### Adding Policies

The `add_policies(n)` method [malib/agent/agent_interface.py:190-220]() creates `n` new policies:

1. Generates policy IDs in the format `policy-{index}`
2. Registers IDs with the `StrategySpec`
3. Instantiates policies using `StrategySpec.gen_policy()`
4. Stores policies locally with full ID: `{runtime_id}/{spec_pid}`
5. Resets the trainer with the new policy
6. Creates a table in `ParameterServer` and uploads initial weights

#### Synchronization

Two methods handle weight synchronization:

- `push()` [malib/agent/agent_interface.py:246-260](): Pushes all local policy weights to `ParameterServer`
- `pull()` [malib/agent/agent_interface.py:261-278](): Pulls remote weights and updates local policies

**Sources:** [malib/agent/agent_interface.py:190-278]()

### Training Loop

The `train()` method [malib/agent/agent_interface.py:321-390]() implements the core training loop:

```mermaid
sequenceDiagram
    participant Agent as AgentInterface
    participant DS as OfflineDataset
    participant Trainer as Trainer
    participant PS as ParameterServer
    
    Agent->>DS: start_consumer_pipe(identifier, batch_size)
    DS-->>Agent: (name, Queue)
    
    loop Training Loop
        Agent->>DS: queue.get()
        DS-->>Agent: batch_info
        Agent->>Agent: multiagent_post_process(batch_info)
        Agent->>Trainer: __call__(batch)
        Trainer-->>Agent: step_info_list
        Agent->>Agent: Log metrics to TensorBoard
        Agent->>PS: set_weights(policy state_dict)
    end
    
    Agent->>DS: end_consumer_pipe(identifier)
```

Key steps:
1. Requests a data pipeline from `OfflineDataset` [malib/agent/agent_interface.py:348-353]()
2. Retrieves batches via the returned queue [malib/agent/agent_interface.py:359]()
3. Post-processes batches (implemented by subclasses) [malib/agent/agent_interface.py:362]()
4. Invokes trainer to update policy [malib/agent/agent_interface.py:363]()
5. Logs training metrics [malib/agent/agent_interface.py:366-371]()
6. Syncs updated weights to `ParameterServer` [malib/agent/agent_interface.py:372]()

**Sources:** [malib/agent/agent_interface.py:321-390]()

### Abstract Methods

Subclasses must implement:

- `multiagent_post_process(batch_info)` [malib/agent/agent_interface.py:279-293](): Processes and merges batch data, possibly combining data from multiple agents

**Sources:** [malib/agent/agent_interface.py:279-293]()

---

## IndependentAgent

`IndependentAgent` is a concrete implementation of `AgentInterface` designed for independent learning scenarios where agents learn without centralized coordination or parameter sharing across different agent groups.

### Implementation

The class [malib/agent/indepdent_agent.py:32-77]() is minimal, inheriting most functionality from `AgentInterface`:

```mermaid
classDiagram
    class AgentInterface {
        <<abstract>>
        +train()
        +add_policies()
        +push()
        +pull()
        +multiagent_post_process()*
    }
    
    class IndependentAgent {
        +multiagent_post_process()
    }
    
    AgentInterface <|-- IndependentAgent
```

### Multi-Agent Post-Processing

The `multiagent_post_process()` implementation [malib/agent/indepdent_agent.py:61-76]() expects batch data as a single tuple rather than a dictionary:

```python
def multiagent_post_process(
    self,
    batch_info: Union[Dict[AgentID, Tuple[Batch, List[int]]], Tuple[Batch, List[int]]],
) -> Dict[str, Any]:
    if not isinstance(batch_info, Tuple):
        raise TypeError("IndependentAgent support only a tuple of batch info as input.")
    
    batch = batch_info[0]
    batch.to_torch(device=self.device)
    
    return batch
```

This simplicity reflects the independent learning paradigm—no cross-agent data fusion is required.

### Usage Example

From [examples/run_gym.py:48-52]():

```python
training_config = {
    "type": IndependentAgent,
    "trainer_config": trainer_config,
    "custom_config": {},
}
```

**Sources:** [malib/agent/indepdent_agent.py:32-77](), [examples/run_gym.py:48-52]()

---

## Policy Abstraction

The `Policy` class [malib/rl/common/policy.py:63-330]() is an abstract base that defines the interface for all policy implementations in MALib.

### Core Components

A policy encapsulates several key components:

```mermaid
graph LR
    POL["Policy Instance"]
    
    subgraph "Components"
        NETS["Neural Networks<br/>actor, critic, etc"]
        PREPROC["Preprocessor<br/>Observation Processing"]
        DIST["Distribution<br/>Action Sampling"]
        STATE["State Handler Dict<br/>Serialization"]
    end
    
    POL --> NETS
    POL --> PREPROC
    POL --> DIST
    POL --> STATE
```

### Initialization

The constructor [malib/rl/common/policy.py:64-102]() sets up:

1. **Observation Preprocessing**: Creates a preprocessor based on observation space [malib/rl/common/policy.py:75-78]()
2. **Device Configuration**: Determines CPU/GPU placement [malib/rl/common/policy.py:80-82]()
3. **Action Type**: Classifies as "discrete" or "continuous" [malib/rl/common/policy.py:86-95]()
4. **Distribution Function**: Creates appropriate action distribution [malib/rl/common/policy.py:98-102]()

### State Management

Policies use a state handler system for serialization:

#### Registering States

The `register_state(obj, name)` method [malib/rl/common/policy.py:175-208]() registers objects for serialization:

```python
# Example from a concrete policy:
actor = MLP(...)
self.register_state(actor, "actor")
```

For `nn.Module` objects, they are stored directly. For primitive types, they are wrapped in a `SimpleObject` [malib/rl/common/policy.py:38-56]().

#### State Dict Operations

- `state_dict(device=None)` [malib/rl/common/policy.py:158-173](): Returns all registered states as a dictionary
- `load_state_dict(state_dict)` [malib/rl/common/policy.py:148-156](): Loads states from a dictionary

This enables transparent serialization for distributed weight sharing.

**Sources:** [malib/rl/common/policy.py:148-208]()

### Abstract Methods

Concrete policies must implement:

- `compute_action(observation, act_mask, evaluate, hidden_state, **kwargs)` [malib/rl/common/policy.py:224-233](): Computes actions given observations

### Key Properties and Methods

| Method/Property | Purpose |
|-----------------|---------|
| `registered_networks` [malib/rl/common/policy.py:255-257]() | Returns dict of all registered `nn.Module` objects |
| `parameters()` [malib/rl/common/policy.py:306-312]() | Returns trainable parameters for each network |
| `to(device, use_copy)` [malib/rl/common/policy.py:259-304]() | Moves policy to specified device |
| `save(path)` [malib/rl/common/policy.py:235-237]() | Saves policy state to disk |
| `load(path)` [malib/rl/common/policy.py:239-244]() | Loads policy state from disk |

**Sources:** [malib/rl/common/policy.py:235-312]()

---

## Policy Lifecycle Management

The following diagram illustrates the complete lifecycle of a policy from creation to deployment:

```mermaid
stateDiagram-v2
    [*] --> Creation: add_policies(n)
    
    Creation --> Registration: StrategySpec.register_policy_id()
    Registration --> Instantiation: StrategySpec.gen_policy()
    Instantiation --> LocalStorage: Store in _policies dict
    
    LocalStorage --> RemoteStorage: ParameterServer.create_table()
    RemoteStorage --> InitialSync: ParameterServer.set_weights()
    
    InitialSync --> Training: Enter train() loop
    
    state Training {
        [*] --> DataRequest: start_consumer_pipe()
        DataRequest --> BatchRetrieval: queue.get()
        BatchRetrieval --> PostProcess: multiagent_post_process()
        PostProcess --> Update: trainer(batch)
        Update --> WeightSync: sync_remote_parameters()
        WeightSync --> DataRequest
    }
    
    Training --> Evaluation: RolloutWorkerManager.run()
    Evaluation --> Training: Continue training
    Training --> [*]: Stopping condition met
```

### Step-by-Step Process

1. **Creation**: `AgentInterface.add_policies()` is called with the number of policies to create
2. **Registration**: Policy IDs are registered with the `StrategySpec`
3. **Instantiation**: `StrategySpec.gen_policy()` creates policy instances from metadata
4. **Local Storage**: Policies stored in `_policies` dict with keys like `"runtime_id/policy-0"`
5. **Remote Storage**: `ParameterServer.create_table()` allocates space for policy weights
6. **Initial Sync**: Initial weights uploaded via `ParameterServer.set_weights()`
7. **Training Loop**: Policy updated iteratively via the training loop
8. **Weight Synchronization**: Updated weights pushed to `ParameterServer` after each training step

**Sources:** [malib/agent/agent_interface.py:190-220](), [malib/agent/agent_interface.py:321-390]()

---

## Integration with Backend Services

Agents coordinate with two primary backend services during training:

### ParameterServer Integration

```mermaid
graph TB
    subgraph "Agent Operations"
        ADD["add_policies()"]
        PUSH["push()"]
        PULL["pull()"]
        SYNC["sync_remote_parameters()"]
    end
    
    subgraph "ParameterServer API"
        CREATE["create_table(StrategySpec)"]
        SET["set_weights(spec_id, policy_id, state_dict)"]
        GET["get_weights(spec_id, policy_id)"]
    end
    
    ADD --> CREATE
    ADD --> SET
    PUSH --> SET
    PULL --> GET
    SYNC --> SET
```

**Operations:**

- **Table Creation** [malib/agent/agent_interface.py:211](): Creates storage space for a policy group
- **Weight Upload** [malib/agent/agent_interface.py:213-218](), [malib/agent/agent_interface.py:252-257](): Uploads policy weights
- **Weight Download** [malib/agent/agent_interface.py:268-277](): Downloads and applies remote weights

**Sources:** [malib/agent/agent_interface.py:190-278]()

### OfflineDataset Integration

```mermaid
graph LR
    subgraph "Agent Training Loop"
        START["Start Training"]
        REQUEST["Request Data Pipeline"]
        CONSUME["Consume Batches"]
        PROCESS["Post-Process"]
        TRAIN["Update Policy"]
        END["End Pipeline"]
    end
    
    subgraph "OfflineDataset API"
        PIPE_START["start_consumer_pipe()"]
        QUEUE["Return Queue"]
        PIPE_END["end_consumer_pipe()"]
    end
    
    START --> REQUEST
    REQUEST --> PIPE_START
    PIPE_START --> QUEUE
    QUEUE --> CONSUME
    CONSUME --> PROCESS
    PROCESS --> TRAIN
    TRAIN --> CONSUME
    END --> PIPE_END
```

**Data Flow:**

1. Agent requests a data pipeline via `start_consumer_pipe()` [malib/agent/agent_interface.py:349-353]()
2. Receives a `(name, Queue)` tuple
3. Continuously retrieves batches from the queue [malib/agent/agent_interface.py:359]()
4. When training stops, calls `end_consumer_pipe()` [malib/agent/agent_interface.py:380-382]()

**Sources:** [malib/agent/agent_interface.py:346-382]()

---

## Training Workflow Summary

The complete training workflow integrates agents, policies, trainers, and backend services:

```mermaid
sequenceDiagram
    participant TM as TrainingManager
    participant Agent as AgentInterface
    participant SS as StrategySpec
    participant Policy as Policy Instance
    participant Trainer as Trainer
    participant PS as ParameterServer
    participant DS as OfflineDataset
    
    TM->>Agent: add_policies(1)
    Agent->>SS: register_policy_id("policy-0")
    Agent->>SS: gen_policy()
    SS-->>Agent: Policy instance
    Agent->>Policy: Store in _policies dict
    Agent->>PS: create_table(StrategySpec)
    Agent->>PS: set_weights(initial_weights)
    
    TM->>Agent: train(data_request_identifier)
    
    loop Training Iterations
        Agent->>DS: start_consumer_pipe(identifier, batch_size)
        DS-->>Agent: (name, Queue)
        Agent->>DS: queue.get()
        DS-->>Agent: batch_info
        Agent->>Agent: multiagent_post_process(batch_info)
        Agent->>Trainer: __call__(batch)
        Trainer->>Policy: Update networks
        Trainer-->>Agent: step_info
        Agent->>PS: set_weights(updated_weights)
    end
    
    Agent->>DS: end_consumer_pipe(identifier)
    Agent-->>TM: Final state
```

**Key Interactions:**

1. TrainingManager triggers policy creation and training
2. Agent creates policies through StrategySpec
3. Agent registers policies with ParameterServer
4. Training loop consumes data from OfflineDataset
5. Trainer updates policy networks
6. Agent syncs weights back to ParameterServer

**Sources:** [malib/agent/agent_interface.py:190-220](), [malib/agent/agent_interface.py:321-390]()

---

## Configuration and Usage

### Algorithm Configuration

Algorithms are specified as tuples in the format:

```python
algorithms = {
    "default": (
        PolicyClass,      # Policy implementation
        TrainerClass,     # Trainer implementation
        model_config,     # Dict: network architecture config
        custom_config,    # Dict: policy-specific config
    )
}
```

**Example from run_gym.py** [examples/run_gym.py:69-77]():

```python
algorithms = {
    "default": (
        DQNPolicy,
        DQNTrainer,
        {},  # Use default model config
        {"use_cuda": args.use_cuda},
    )
}
```

### Training Configuration

Training configuration specifies the agent type and trainer settings:

```python
training_config = {
    "type": IndependentAgent,          # Agent class
    "trainer_config": {
        "batch_size": 256,
        "total_timesteps": 1000000,
        # ... other trainer settings
    },
    "custom_config": {},               # Agent-specific config
}
```

**Sources:** [examples/run_gym.py:48-52](), [examples/run_gym.py:69-77]()

---

## Summary

The agent-policy architecture in MALib provides a clean separation of concerns:

- **AgentInterface**: Abstract base defining training coordination contract
- **IndependentAgent**: Concrete implementation for independent learning
- **Policy**: Abstract base for policy implementations with state management
- **StrategySpec**: Factory and registry for policy instances (see [Strategy Specifications](#2.3))
- **Trainer**: Algorithm-specific update logic (see [Algorithm Library](#5))

This architecture enables:
- Easy algorithm experimentation through configuration
- Distributed training via backend service integration
- Modular policy implementations
- Consistent interfaces across different learning paradigms

The next sections cover [Strategy Specifications](#2.3) for policy collection management and the [Training Infrastructure](#3) for distributed execution coordination.

---

# Page: Strategy Specifications

# Strategy Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/common/strategy_spec.py](malib/common/strategy_spec.py)
- [malib/rollout/inference/ray/server.py](malib/rollout/inference/ray/server.py)

</details>



## Purpose and Scope

The `StrategySpec` class serves as MALib's policy registry and factory system. It manages collections of policies for a single runtime agent, maintaining policy metadata, identifiers, and sampling probabilities. StrategySpec acts as an intermediary between the training infrastructure and policy instances, enabling population-based training approaches like PSRO where multiple policies are maintained and sampled according to equilibrium strategies.

For information about the Policy abstraction itself, see [Agents and Policies](#2.2). For details about how policies are trained, see [Training Infrastructure](#3). For algorithm-specific implementations, see [Algorithm Library](#5).

## Core Data Structure

StrategySpec encapsulates three fundamental components:

| Component | Type | Purpose |
|-----------|------|---------|
| `id` | `str` | Runtime identifier for the strategy spec, typically matches the agent's runtime_id |
| `policy_ids` | `Tuple[PolicyID]` | Ordered tuple of registered policy identifiers |
| `meta_data` | `Dict[str, Any]` | Configuration for policy construction and probability distribution |

### Metadata Structure

The metadata dictionary contains all information needed to instantiate and manage policies:

```
Required Keys:
- policy_cls: Type[Policy]           # Policy class to instantiate
- kwargs: Dict                       # Constructor parameters (observation_space, action_space, model_config, custom_config)
- experiment_tag: str                # Experiment identification string

Optional Keys:
- prob_list: List[float]            # Sampling probabilities for each policy (must sum to 1.0)
- optim_config: Dict                # Optimizer configuration
```

Sources: [malib/common/strategy_spec.py:34-49](), [malib/common/strategy_spec.py:112-124]()

### Data Structure Diagram

```mermaid
graph TB
    subgraph StrategySpec["StrategySpec Instance"]
        ID["id: str<br/>(runtime_id)"]
        PIDS["policy_ids: Tuple[PolicyID]<br/>(policy-0, policy-1, ..., policy-N)"]
        
        subgraph META["meta_data: Dict"]
            PCLS["policy_cls: Type[Policy]<br/>(e.g., PPOPolicy, DQNPolicy)"]
            KWARGS["kwargs: Dict"]
            TAG["experiment_tag: str"]
            PROBS["prob_list: List[float]<br/>(optional, sums to 1.0)"]
        end
        
        subgraph KWARGS_DETAIL["kwargs contents"]
            OBS["observation_space: gym.Space"]
            ACT["action_space: gym.Space"]
            MODEL["model_config: Dict"]
            CUSTOM["custom_config: Dict"]
            EXTRA["kwargs: Dict"]
        end
    end
    
    PIDS -.length must match.-> PROBS
    KWARGS --> KWARGS_DETAIL
```

Sources: [malib/common/strategy_spec.py:52-66](), [malib/agent/agent_interface.py:102-117]()

## Policy Registration and Management

### Registering New Policies

The `register_policy_id()` method adds a new policy identifier to the spec. When a policy is registered, its probability is initialized to 0.0 if a probability list exists:

```
Process:
1. Assert policy_id not already registered
2. Append policy_id to the policy_ids tuple
3. If prob_list exists, append 0.0 to it
```

Sources: [malib/common/strategy_spec.py:81-93]()

### Updating Probability Distributions

The `update_prob_list()` method allows partial or complete updates to policy sampling probabilities. This is crucial for PSRO where equilibrium computation produces new meta-strategies:

```
Process:
1. Create prob_list if it doesn't exist (all zeros)
2. For each policy_id in input dict:
   - Find index in policy_ids tuple
   - Update corresponding probability
3. Assert probabilities sum to 1.0
```

The validation ensures probabilities are normalized using `np.isclose()` to handle floating-point precision issues.

Sources: [malib/common/strategy_spec.py:94-110]()

## Policy Generation and Sampling

### Policy Generation

The `gen_policy()` method serves as a factory for creating policy instances based on metadata:

```mermaid
graph LR
    GEN["gen_policy(device)"]
    EXTRACT["Extract policy_cls<br/>and kwargs from<br/>meta_data"]
    DEVICE["Configure CUDA<br/>based on device"]
    INSTANTIATE["Instantiate Policy:<br/>policy_cls(obs_space,<br/>act_space, configs)"]
    
    GEN --> EXTRACT
    EXTRACT --> DEVICE
    DEVICE --> INSTANTIATE
```

The method:
1. Extracts the `policy_cls` type from metadata
2. Constructs a Namespace from kwargs
3. Configures CUDA usage based on the device parameter
4. Instantiates the policy with observation space, action space, and configurations

Sources: [malib/common/strategy_spec.py:126-150]()

### Policy Sampling

The `sample()` method selects a policy according to the probability distribution:

```
Algorithm:
1. Retrieve prob_list from meta_data
   - If not present, use uniform distribution: [1/N, 1/N, ..., 1/N]
2. Validate: sum(prob_list) ≈ 1.0 and len(prob_list) == num_policy
3. Sample index using np.random.choice() with probabilities
4. Return policy_ids[index]
```

This sampling mechanism enables:
- **Uniform Exploration**: When no prob_list exists, all policies are equally likely
- **Equilibrium Play**: When prob_list is set from Nash equilibrium, policies are sampled according to the meta-strategy
- **Deterministic Selection**: Setting prob_list to [0, 0, ..., 1, ..., 0] selects a specific policy

Sources: [malib/common/strategy_spec.py:152-167]()

## Integration with Training System

### AgentInterface Interaction

The `AgentInterface` class uses StrategySpec as the primary mechanism for policy management. Upon initialization, a StrategySpec is created with algorithm configuration:

```mermaid
sequenceDiagram
    participant AI as AgentInterface
    participant SS as StrategySpec
    participant PS as ParameterServer
    participant POL as Policy
    
    Note over AI: Initialization
    AI->>SS: Create StrategySpec<br/>(runtime_id, [], meta_data)
    
    Note over AI: Adding Policies
    AI->>AI: add_policies(n)
    loop For each new policy
        AI->>SS: register_policy_id(spec_pid)
        AI->>SS: gen_policy()
        SS-->>AI: policy instance
        AI->>POL: policy.state_dict()
        AI->>PS: create_table.remote(strategy_spec)
        AI->>PS: set_weights.remote(spec_id, spec_pid, state_dict)
    end
    
    Note over AI: Training
    AI->>AI: train()
    AI->>PS: get_weights.remote(spec_id, spec_pid)
    PS-->>AI: state_dict
    AI->>POL: load_state_dict(state_dict)
```

Sources: [malib/agent/agent_interface.py:102-117](), [malib/agent/agent_interface.py:190-220]()

### Policy Lifecycle

The relationship between StrategySpec and the training pipeline:

```mermaid
graph TB
    subgraph Creation["Policy Creation Phase"]
        SPEC_INIT["StrategySpec initialized<br/>with algorithm config"]
        ADD_POL["add_policies(n) called"]
        REGISTER["register_policy_id()<br/>for each new policy"]
        GEN["gen_policy() creates<br/>Policy instances"]
    end
    
    subgraph Storage["Parameter Storage Phase"]
        CREATE_TBL["ParameterServer.create_table<br/>with StrategySpec"]
        SET_WEIGHTS["ParameterServer.set_weights<br/>(spec_id, spec_pid, state_dict)"]
    end
    
    subgraph Training["Training Phase"]
        PULL["Pull weights from<br/>ParameterServer"]
        TRAIN["Trainer updates policy"]
        PUSH["Push weights to<br/>ParameterServer"]
    end
    
    subgraph Population["Population Management"]
        UPDATE_PROB["update_prob_list()<br/>from equilibrium"]
        SAMPLE["sample() for<br/>opponent selection"]
    end
    
    SPEC_INIT --> ADD_POL
    ADD_POL --> REGISTER
    REGISTER --> GEN
    GEN --> CREATE_TBL
    CREATE_TBL --> SET_WEIGHTS
    SET_WEIGHTS --> Training
    Training --> Population
```

Sources: [malib/agent/agent_interface.py:190-220](), [malib/agent/agent_interface.py:246-278]()

### Active Policy Tracking

The `AgentInterface` maintains an `_active_tups` deque containing `(spec_id, spec_policy_id)` tuples. This tracks which policies are actively being trained:

| Purpose | Implementation |
|---------|----------------|
| Data Request | Active tups identify which policy's data to consume from OfflineDataset |
| Weight Sync | Only active policies push updated weights to ParameterServer |
| Training Queue | Supports sequential training of multiple policies |

Sources: [malib/agent/agent_interface.py:137](), [malib/agent/agent_interface.py:208](), [malib/agent/agent_interface.py:341]()

## Integration with Inference System

### InferenceWorkerSet Usage

The `RayInferenceWorkerSet` uses StrategySpec to manage policies during rollout and evaluation:

```mermaid
graph TB
    subgraph RolloutPhase["Rollout Phase"]
        RECV["Receive runtime_config<br/>with strategy_specs"]
        CHECK["Check if policies exist<br/>for strategy_spec"]
        UPDATE["_update_policies()<br/>creates missing policies"]
    end
    
    subgraph ActionComputation["Action Computation"]
        SAMPLE["strategy_spec.sample()<br/>selects policy_id"]
        CONSTRUCT["Construct full policy_id:<br/>spec.id/spec_policy_id"]
        GET_WEIGHTS["ParameterServer.get_weights<br/>for selected policy"]
        COMPUTE["policy.compute_action<br/>with observation"]
    end
    
    subgraph PolicyManagement["Policy Management"]
        CACHE["Cache policies in<br/>self.policies Dict"]
        LAZY["Lazy loading:<br/>create on first use"]
        SYNC["Synchronize weights<br/>from ParameterServer"]
    end
    
    RECV --> CHECK
    CHECK --> UPDATE
    UPDATE --> SAMPLE
    SAMPLE --> CONSTRUCT
    CONSTRUCT --> GET_WEIGHTS
    GET_WEIGHTS --> COMPUTE
    PolicyManagement -.manages.-> CACHE
```

Sources: [malib/rollout/inference/ray/server.py:95-143](), [malib/rollout/inference/ray/server.py:178-183]()

### Policy Identifier Convention

MALib uses a hierarchical policy identifier scheme:

```
Format: {spec_id}/{spec_policy_id}

Example: agent_0/policy-2

Where:
- spec_id: StrategySpec.id (typically runtime agent ID)
- spec_policy_id: Element from StrategySpec.policy_ids
```

This convention enables:
- **Namespace Isolation**: Different agents maintain separate policy populations
- **Centralized Storage**: ParameterServer uses this format as keys
- **Cross-Component Communication**: Consistent naming across training and inference

Sources: [malib/agent/agent_interface.py:204](), [malib/rollout/inference/ray/server.py:116](), [malib/rollout/inference/ray/server.py:180]()

### Multi-Agent Policy Resolution

During multi-agent rollout, each environment agent is mapped to a runtime agent through `agent_mapping_func`. The runtime_config contains a dictionary of StrategySpecs keyed by runtime agent ID:

```
runtime_config["strategy_specs"]: Dict[AgentID, StrategySpec]

For each dataframe (representing an environment agent):
1. Look up the agent's StrategySpec from runtime_config
2. Call spec.sample() to select a policy
3. Retrieve policy weights from ParameterServer
4. Compute action using the selected policy
```

Sources: [malib/rollout/inference/ray/server.py:99](), [malib/rollout/inference/ray/server.py:113-116]()

## Usage Patterns

### Pattern 1: Independent Learning

In independent learning scenarios, each agent maintains a single active policy:

```
Initialization:
- Create StrategySpec with empty policy_ids
- Call add_policies(1) to create one policy
- No prob_list needed (single policy always selected)

Training:
- Policy trains independently
- Weights sync between trainer and ParameterServer
- No sampling required
```

Sources: [malib/agent/agent_interface.py:190-220]()

### Pattern 2: PSRO Population-Based Training

PSRO scenarios maintain growing policy populations with equilibrium-based sampling:

```
Iteration i:
1. Add new best-response policy: add_policies(1)
2. Train new policy against equilibrium distribution
3. Evaluate all policy matchups (payoff matrix expansion)
4. Compute Nash equilibrium → produces prob_list
5. Update all agents: strategy_spec.update_prob_list(equilibrium_probs)
6. Continue to iteration i+1

The prob_list evolves from:
Iteration 1: [1.0]           # Single policy
Iteration 2: [0.7, 0.3]      # Equilibrium mix
Iteration 3: [0.5, 0.3, 0.2] # Three-policy equilibrium
```

This pattern is central to how PSRO discovers Nash equilibria in multi-agent games. See [PSRO Algorithm](#3.4) for details.

Sources: [malib/common/strategy_spec.py:94-110]()

### Pattern 3: Evaluation with Fixed Policies

For evaluation, prob_list can be set to deterministic selections:

```
Evaluate Policy 2 (zero-indexed):
strategy_spec.update_prob_list({
    "policy-0": 0.0,
    "policy-1": 0.0,
    "policy-2": 1.0,
    "policy-3": 0.0
})

All calls to strategy_spec.sample() will return "policy-2"
```

Sources: [malib/common/strategy_spec.py:152-167]()

## Validation and Invariants

The StrategySpec implementation enforces several invariants:

| Invariant | Enforcement | Location |
|-----------|-------------|----------|
| Unique policy_ids | Assert in `register_policy_id()` | [malib/common/strategy_spec.py:88]() |
| Probability sum ≈ 1.0 | `np.isclose()` check in `update_prob_list()` and `sample()` | [malib/common/strategy_spec.py:107-110](), [malib/common/strategy_spec.py:163-164]() |
| Probability list length matches policy count | Assert in validation and sampling | [malib/common/strategy_spec.py:47](), [malib/common/strategy_spec.py:163-164]() |
| Required metadata keys | Validation in `validate_meta_data()` | [malib/common/strategy_spec.py:42-44]() |

These invariants ensure consistency across the distributed training infrastructure, preventing common errors like:
- Sampling from unregistered policies
- Unnormalized probability distributions
- Missing policy construction parameters

Sources: [malib/common/strategy_spec.py:34-49](), [malib/common/strategy_spec.py:81-110]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/run_psro.py](examples/run_psro.py)
- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/runner.py](malib/runner.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



## Purpose and Scope

This document describes MALib's training infrastructure, which orchestrates the lifecycle of multi-agent reinforcement learning experiments from initialization to completion. The training infrastructure encompasses the orchestration layer that coordinates training tasks, manages distributed resources, and integrates with backend services.

This page provides an overview of the training pipeline and its core components. For specific topics, see:
- Runner initialization and scenario execution: [Runner and Orchestration](#3.1)
- Ray cluster architecture and resource management: [Distributed Execution with Ray](#3.2)
- Parameter synchronization methods (BSP, ASP, BAP): [Synchronization Strategies](#3.3)
- Policy Space Response Oracle implementation: [PSRO Algorithm](#3.4)

For information about agent-policy abstractions, see [Agents and Policies](#2.2). For backend service details, see [Parameter Server](#6.1) and [Offline Dataset](#6.2).

---

## Training Pipeline Overview

MALib's training infrastructure follows a hierarchical architecture where the `Runner` serves as the entry point, scenarios define experiment configurations, and managers coordinate distributed training actors.

```mermaid
graph TB
    USER["User Script<br/>(run_psro.py)"]
    RUNNER["Runner<br/>malib.runner.run()"]
    SCENARIO["Scenario Instance<br/>(PSROScenario/MARLScenario)"]
    EXEC_PLAN["Execution Plan Function<br/>psro_scenario.execution_plan()"]
    
    subgraph "Backend Services (Ray Actors)"
        PARAM_SERVER["ParameterServer<br/>settings.PARAMETER_SERVER_ACTOR"]
        OFFLINE_DS["OfflineDataset<br/>settings.OFFLINE_DATASET_ACTOR"]
    end
    
    subgraph "Manager Layer"
        TRAIN_MGR["TrainingManager<br/>agent.manager.TrainingManager"]
        ROLLOUT_MGR["RolloutWorkerManager<br/>rollout.manager.RolloutWorkerManager"]
        PAYOFF_MGR["PayoffManager<br/>common.payoff_manager.PayoffManager"]
    end
    
    subgraph "Worker Layer (Ray Actors)"
        AGENT_ACTORS["Agent Actors<br/>AgentInterface instances"]
        ROLLOUT_WORKERS["Rollout Workers<br/>RolloutWorker instances"]
    end
    
    USER --> RUNNER
    RUNNER --> SCENARIO
    RUNNER --> PARAM_SERVER
    RUNNER --> OFFLINE_DS
    SCENARIO --> EXEC_PLAN
    EXEC_PLAN --> TRAIN_MGR
    EXEC_PLAN --> ROLLOUT_MGR
    EXEC_PLAN --> PAYOFF_MGR
    TRAIN_MGR --> AGENT_ACTORS
    ROLLOUT_MGR --> ROLLOUT_WORKERS
    AGENT_ACTORS -.sync.-> PARAM_SERVER
    AGENT_ACTORS -.consume.-> OFFLINE_DS
    ROLLOUT_WORKERS -.store.-> OFFLINE_DS
    ROLLOUT_WORKERS -.pull.-> PARAM_SERVER
```

**Sources:** [malib/runner.py:1-102](), [examples/run_psro.py:1-103](), [malib/scenarios/psro_scenario.py:118-215]()

---

## Core Components

### Runner

The `run()` function in [malib/runner.py:60-102]() serves as the main entry point for all training experiments. It performs three critical tasks:

1. **Ray Cluster Initialization**: Connects to an existing Ray cluster or creates a local instance
2. **Backend Server Setup**: Starts `ParameterServer` and `OfflineDataset` actors
3. **Scenario Execution**: Routes to the appropriate execution plan based on scenario type

| Component | Ray Configuration | Purpose |
|-----------|------------------|---------|
| `ParameterServer` | `num_cpus=1, max_concurrency=100` | Centralized weight storage |
| `OfflineDataset` | `num_cpus=0, max_concurrency=100` | Experience replay buffer |

The runner attempts to connect to an active Ray cluster at the dashboard port 8265 [malib/runner.py:74](), falling back to local initialization if no cluster is detected.

**Sources:** [malib/runner.py:60-102](), [malib/runner.py:34-57]()

---

### Scenario and Execution Plans

Scenarios encapsulate experiment configurations and define execution plans that orchestrate the training loop. The two primary scenario types are:

- **`MARLScenario`**: Standard multi-agent reinforcement learning
- **`PSROScenario`**: Policy Space Response Oracle algorithm with equilibrium computation

```mermaid
graph LR
    SCENARIO["Scenario Configuration"]
    EXEC_PLAN["execution_plan() function"]
    MANAGERS["Manager Instantiation"]
    LOOP["Training Loop"]
    
    subgraph "Scenario Contents"
        ALG["algorithms: Dict"]
        ENV["env_description: Dict"]
        TRAIN_CFG["training_config: Dict"]
        ROLLOUT_CFG["rollout_config: Dict"]
        STOP["stopping_conditions: Dict"]
    end
    
    SCENARIO --> EXEC_PLAN
    ALG --> MANAGERS
    ENV --> MANAGERS
    TRAIN_CFG --> MANAGERS
    ROLLOUT_CFG --> MANAGERS
    EXEC_PLAN --> MANAGERS
    MANAGERS --> LOOP
```

The execution plan function (e.g., `psro_scenario.execution_plan()`) instantiates manager objects and implements the training loop logic. In PSRO, this includes best-response training, payoff evaluation, and equilibrium computation [malib/scenarios/psro_scenario.py:118-215]().

**Sources:** [malib/scenarios/psro_scenario.py:45-97](), [malib/scenarios/psro_scenario.py:118-215](), [examples/run_psro.py:85-101]()

---

### TrainingManager

The `TrainingManager` is responsible for instantiating and coordinating agent training actors. It creates Ray actors from `AgentInterface` implementations based on the scenario configuration.

**Key Responsibilities:**
- Group environment agents into runtime IDs using `agent_mapping_func`
- Instantiate agent actors with appropriate resource allocations
- Coordinate training tasks across multiple agents
- Manage policy lifecycle (creation, training, evaluation)

**Sources:** [malib/scenarios/psro_scenario.py:126-137](), [examples/run_psro.py:49-52]()

---

### AgentInterface

`AgentInterface` [malib/agent/agent_interface.py:54-397]() is the abstract base class for agent training actors. Each agent actor:

1. Manages a `StrategySpec` that maintains policy metadata and sampling probabilities
2. Owns a `Trainer` instance for the selected algorithm (e.g., `DQNTrainer`, `PPOTrainer`)
3. Maintains local policy instances in `self._policies`
4. Connects to backend services for parameter synchronization and data consumption

```mermaid
graph TB
    AGENT["AgentInterface Actor"]
    STRATEGY_SPEC["StrategySpec<br/>self._strategy_spec"]
    TRAINER["Trainer<br/>self._trainer"]
    POLICIES["Policy Instances<br/>self._policies"]
    
    subgraph "Backend Integration"
        PS["ParameterServer<br/>self._parameter_server"]
        ODS["OfflineDataset<br/>self._offline_dataset"]
    end
    
    AGENT --> STRATEGY_SPEC
    AGENT --> TRAINER
    AGENT --> POLICIES
    AGENT --> PS
    AGENT --> ODS
    
    STRATEGY_SPEC -.generates.-> POLICIES
    TRAINER -.updates.-> POLICIES
    POLICIES -.push/pull.-> PS
    ODS -.batches.-> TRAINER
```

**Sources:** [malib/agent/agent_interface.py:54-139](), [malib/agent/agent_interface.py:160-189]()

---

## Training Execution Flow

The training process follows a producer-consumer pattern where rollout workers generate experience data and agent actors consume it for policy updates.

```mermaid
sequenceDiagram
    participant TM as TrainingManager
    participant Agent as AgentInterface Actor
    participant Trainer as Trainer Instance
    participant PS as ParameterServer
    participant ODS as OfflineDataset
    participant Queue as Ray Queue

    TM->>Agent: train(data_request_identifier)
    Agent->>Agent: reset() state
    Agent->>ODS: start_consumer_pipe(name, batch_size)
    ODS-->>Agent: (pipe_id, Queue)
    
    loop Training Loop
        Agent->>Queue: get() batch_info
        Queue-->>Agent: (Batch, indices)
        Agent->>Agent: multiagent_post_process()
        Agent->>Trainer: __call__(batch)
        Trainer-->>Agent: step_info_list
        Agent->>Agent: write_to_tensorboard()
        Agent->>Agent: sync_remote_parameters()
        Agent->>PS: set_weights(state_dict)
    end
    
    Agent->>ODS: end_consumer_pipe()
    Agent-->>TM: interface_state
```

**Key Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `connect()` | [malib/agent/agent_interface.py:160-189]() | Establish connection to backend services |
| `add_policies()` | [malib/agent/agent_interface.py:190-220]() | Create new policies and register with ParameterServer |
| `train()` | [malib/agent/agent_interface.py:321-390]() | Main training loop consuming data batches |
| `push()` | [malib/agent/agent_interface.py:246-260]() | Push local weights to ParameterServer |
| `pull()` | [malib/agent/agent_interface.py:261-278]() | Pull remote weights to local policies |

**Sources:** [malib/agent/agent_interface.py:321-390](), [malib/agent/agent_interface.py:246-278]()

---

## Backend Service Integration

Agent actors interact with two critical backend services that enable distributed training:

### ParameterServer Connection

The `ParameterServer` provides centralized weight storage and synchronization. Agents interact through:

- **`create_table()`**: Initialize weight tables for new policies [malib/agent/agent_interface.py:211]()
- **`set_weights()`**: Push updated policy weights [malib/agent/agent_interface.py:213-218]()
- **`get_weights()`**: Retrieve policy weights for evaluation or continuation [malib/agent/agent_interface.py:268-270]()

### OfflineDataset Connection

The `OfflineDataset` manages experience replay and data pipelines. Agents consume data through:

- **`start_consumer_pipe()`**: Create a data consumption pipe with specified batch size [malib/agent/agent_interface.py:349-353]()
- **`end_consumer_pipe()`**: Close the data pipe when training completes [malib/agent/agent_interface.py:381]()

The consumer pipe returns a tuple containing a pipe identifier and a Ray Queue object that delivers batches asynchronously [malib/agent/agent_interface.py:354-359]().

**Sources:** [malib/agent/agent_interface.py:160-189](), [malib/agent/agent_interface.py:321-390]()

---

## Resource Management and Device Allocation

The training infrastructure automatically manages computational resources across the Ray cluster:

### GPU Allocation

Agent actors detect available GPUs using Ray's resource management [malib/agent/agent_interface.py:91-94]():

```python
device = torch.device("cuda" if ray.get_gpu_ids() else "cpu")
```

When GPUs are available, policies and trainers automatically use CUDA for neural network operations.

### Actor Resource Configuration

The framework uses distinct resource profiles for different actor types:

| Actor Type | CPU | GPU | Concurrency | Named Actor |
|------------|-----|-----|-------------|-------------|
| ParameterServer | 1 | 0 | 100 | Yes (`settings.PARAMETER_SERVER_ACTOR`) |
| OfflineDataset | 0 | 0 | 100 | Yes (`settings.OFFLINE_DATASET_ACTOR`) |
| AgentInterface | Variable | Variable | - | No |
| RolloutWorker | Variable | 0 | - | No |

Backend services use named actors to enable discovery across the cluster [malib/runner.py:38-40](), [malib/runner.py:47-50]().

**Sources:** [malib/runner.py:34-57](), [malib/agent/agent_interface.py:90-94]()

---

## Training State Management

Each `AgentInterface` maintains internal state to track training progress:

```mermaid
graph LR
    STATE["Interface State"]
    
    subgraph "State Components"
        STEP["_total_step<br/>Gradient updates"]
        EPOCH["_total_epoch<br/>Training epochs"]
        POLICY_NUM["Policy count<br/>len(_strategy_spec)"]
        ACTIVE["_active_tups<br/>Training queue"]
    end
    
    STATE --> STEP
    STATE --> EPOCH
    STATE --> POLICY_NUM
    STATE --> ACTIVE
```

The `get_interface_state()` method [malib/agent/agent_interface.py:295-307]() returns this state for monitoring and checkpointing. The `reset()` method [malib/agent/agent_interface.py:392-396]() clears training counters between training runs.

**Active Training Queue:** The `self._active_tups` deque [malib/agent/agent_interface.py:137]() maintains a FIFO queue of `(spec_id, spec_policy_id)` tuples representing policies scheduled for training. This enables sequential training of multiple policies within a single agent actor.

**Sources:** [malib/agent/agent_interface.py:295-307](), [malib/agent/agent_interface.py:392-396](), [malib/agent/agent_interface.py:130-138]()

---

## Configuration System

The training infrastructure uses a hierarchical configuration system passed through scenario initialization:

### Training Configuration Structure

[examples/run_psro.py:48-52]()
```python
training_config = {
    "type": IndependentAgent,  # Agent implementation class
    "trainer_config": trainer_config,  # Algorithm-specific parameters
    "custom_config": {},  # Extension point for custom logic
}
```

### Trainer Configuration

[examples/run_psro.py:45-46]()
```python
trainer_config = DEFAULT_CONFIG["training_config"].copy()
trainer_config["total_timesteps"] = int(1e6)
```

Each algorithm defines default configurations that can be overridden. Key parameters include `batch_size`, `learning_rate`, `gamma`, and algorithm-specific hyperparameters.

**Sources:** [examples/run_psro.py:45-52](), [malib/agent/agent_interface.py:58-88]()

---

# Page: Runner and Orchestration

# Runner and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/run_psro.py](examples/run_psro.py)
- [malib/runner.py](malib/runner.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



This page documents the `malib.runner` module, which serves as the primary entry point for executing MALib training scenarios. The runner is responsible for initializing the Ray cluster, starting backend service actors, and dispatching execution plans based on the scenario type. For information about distributed execution architecture, see [Distributed Execution with Ray](#3.2). For details on specific execution plans like PSRO, see [PSRO Algorithm](#3.4).

---

## Overview

The runner module provides the orchestration layer that bridges user-defined scenarios to the distributed training infrastructure. It performs three core functions:

1. **Ray Cluster Initialization** - Connects to or creates a Ray cluster for distributed execution
2. **Backend Service Startup** - Initializes ParameterServer and OfflineDataset actors
3. **Execution Plan Dispatch** - Routes scenarios to their corresponding execution plans

The primary user-facing function is `run()`, which accepts a `Scenario` instance and optional cluster address.

**Sources:** [malib/runner.py:1-102](), [examples/run_psro.py:1-103]()

---

## Runner Entry Point

The `run()` function is the main interface for executing training scenarios. Users construct a scenario object (either `PSROScenario` or `MARLScenario`) and pass it to `run()`.

```mermaid
graph TB
    User["User Script<br/>(e.g., run_psro.py)"]
    Scenario["Scenario Object<br/>(PSROScenario/MARLScenario)"]
    RunFunc["run(scenario, cluster_address)"]
    RayInit["ray.init()"]
    StartServers["start_servers()"]
    DispatchPlan["Dispatch to execution_plan()"]
    
    User -->|"constructs"| Scenario
    User -->|"calls"| RunFunc
    RunFunc -->|"1. Initialize Ray"| RayInit
    RunFunc -->|"2. Start backend services"| StartServers
    RunFunc -->|"3. Route to execution plan"| DispatchPlan
    
    StartServers -->|"creates"| PS["ParameterServer Actor"]
    StartServers -->|"creates"| ODS["OfflineDataset Actor"]
    
    DispatchPlan -->|"PSROScenario"| PSROPlan["psro_scenario.execution_plan()"]
    DispatchPlan -->|"MARLScenario"| MARLPlan["marl_scenario.execution_plan()"]
```

**Function Signature:**

```python
def run(scenario: Scenario, cluster_address: str = "auto")
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `scenario` | `Scenario` | Required | Scenario instance (PSROScenario or MARLScenario) |
| `cluster_address` | `str` | `"auto"` | Ray cluster address; "auto" searches for active cluster |

**Sources:** [malib/runner.py:60-102]()

---

## Ray Cluster Initialization

The runner attempts to connect to an existing Ray cluster using `ray.init(address="auto")`. If no active cluster is detected, it creates a local Ray instance. The dashboard is exposed on port 8265 by default.

```mermaid
sequenceDiagram
    participant Runner as "run() function"
    participant Ray as "Ray Runtime"
    participant Cluster as "Ray Cluster"
    
    Runner->>Ray: ray.init(address="auto", dashboard_port=8265)
    
    alt Active cluster exists
        Ray->>Cluster: Connect to existing cluster
        Cluster-->>Runner: Connection info
    else No active cluster
        Ray->>Ray: Create local cluster
        Ray-->>Runner: Local cluster info
    end
    
    Runner->>Ray: ray.cluster_resources()
    Ray-->>Runner: {"CPU": N, "GPU": M, "memory": X, ...}
```

**Initialization Code Flow:**

[malib/runner.py:73-82]() shows the initialization logic:

```python
try:
    start_ray_info = ray.init(address="auto", dashboard_port=8265)
except ConnectionError:
    Logger.warning("No active cluster detected, will create a local ray instance.")
    start_ray_info = ray.init()

Logger.info("Ray launched: {}".format(start_ray_info))
Logger.info("Ray cluster resources info: {}".format(ray.cluster_resources()))
```

**Ray Dashboard Access:**

Once initialized, the Ray dashboard is available at `http://<head-node>:8265` for monitoring cluster resources, task execution, and actor status.

**Sources:** [malib/runner.py:73-82](), [docs/source/deployment.rst:1-97]()

---

## Backend Service Startup

The `start_servers()` function initializes two named Ray actors that provide centralized services across the cluster:

1. **ParameterServer** - Manages policy weights and synchronization
2. **OfflineDataset** - Handles experience replay and data pipeline

```mermaid
graph LR
    StartServers["start_servers()"]
    
    subgraph "Backend Actors"
        PS["ParameterServer<br/>name: PARAMETER_SERVER_ACTOR<br/>num_cpus: 1<br/>max_concurrency: 100"]
        ODS["OfflineDataset<br/>name: OFFLINE_DATASET_ACTOR<br/>num_cpus: 0<br/>max_concurrency: 100"]
    end
    
    StartServers -->|"Create or retrieve"| PS
    StartServers -->|"Create or retrieve"| ODS
    
    PS -->|"ray.get_actor()"| PSRetrieval["Retrieve if exists"]
    ODS -->|"ray.get_actor()"| ODSRetrieval["Retrieve if exists"]
```

**Server Configuration:**

| Actor | CPU Allocation | Max Concurrency | Purpose |
|-------|----------------|-----------------|---------|
| ParameterServer | 1 | 100 | Weight storage and synchronization |
| OfflineDataset | 0 | 100 | Experience buffer and data pipeline |

**Idempotent Startup:**

The function uses try-except blocks to handle cases where actors already exist. If a named actor is detected, it retrieves the existing reference instead of creating a new one.

[malib/runner.py:34-57]() shows the implementation:

```python
def start_servers(data_table_capacity: int = 100000):
    try:
        offline_dataset_server = (
            OfflineDataset.as_remote(num_cpus=0)
            .options(name=settings.OFFLINE_DATASET_ACTOR, max_concurrency=100)
            .remote(table_capacity=data_table_capacity)
        )
        ray.get(offline_dataset_server.start.remote())
    except ValueError:
        Logger.warning("detected existing offline dataset server")
        offline_dataset_server = ray.get_actor(settings.OFFLINE_DATASET_ACTOR)

    try:
        parameter_server = (
            ParameterServer.as_remote(num_cpus=1)
            .options(name=settings.PARAMETER_SERVER_ACTOR, max_concurrency=100)
            .remote()
        )
        ray.get(parameter_server.start.remote())
    except ValueError:
        Logger.warning("detected existing parameter server")
        parameter_server = ray.get_actor(settings.PARAMETER_SERVER_ACTOR)

    return parameter_server, offline_dataset_server
```

**Sources:** [malib/runner.py:34-57]()

---

## Execution Plan Dispatch

After initializing the cluster and backend services, the runner generates an experiment tag and dispatches to the appropriate execution plan based on scenario type. The experiment tag is used for logging and resource identification.

```mermaid
graph TB
    Runner["run() function"]
    ExperimentTag["Generate experiment_tag<br/>malib-{scenario.name}-{timestamp}"]
    ScenarioType{"Scenario Type?"}
    PSROPlan["psro_scenario.execution_plan()"]
    MARLPlan["marl_scenario.execution_plan()"]
    Error["Raise TypeError"]
    
    Runner -->|"Create tag"| ExperimentTag
    ExperimentTag --> ScenarioType
    
    ScenarioType -->|"PSROScenario"| PSROPlan
    ScenarioType -->|"MARLScenario"| MARLPlan
    ScenarioType -->|"Unknown"| Error
    
    PSROPlan -->|"Returns on"| Complete1["Global convergence<br/>or max_iteration"]
    MARLPlan -->|"Returns on"| Complete2["Stopping conditions"]
```

**Experiment Tag Format:**

The experiment tag follows the pattern: `malib-{scenario.name}-{timestamp}`, generated at [malib/runner.py:87]():

```python
experiment_tag = f"malib-{scenario.name}-{time.time()}"
```

This tag is passed to execution plans for consistent identification across training managers, rollout workers, and logging systems.

**Scenario Type Routing:**

[malib/runner.py:89-94]() shows the dispatch logic:

```python
if isinstance(scenario, psro_scenario.PSROScenario):
    psro_scenario.execution_plan(experiment_tag, scenario)
elif isinstance(scenario, marl_scenario.MARLScenario):
    marl_scenario.execution_plan(experiment_tag, scenario)
else:
    raise TypeError("Unexpected scenario type: {}".format(scenario))
```

**Sources:** [malib/runner.py:83-94]()

---

## Execution Plan Architecture

Execution plans are scenario-specific orchestration functions that coordinate managers and workers. Each execution plan implements the training loop for its algorithm class.

```mermaid
graph TB
    subgraph "Execution Plan Components"
        ExecPlan["execution_plan(experiment_tag, scenario)"]
        
        TM["TrainingManager<br/>Policy training coordination"]
        RM["RolloutWorkerManager<br/>Environment simulation"]
        PM["PayoffManager<br/>(PSRO only)<br/>Game-theoretic analysis"]
    end
    
    ExecPlan -->|"Instantiates"| TM
    ExecPlan -->|"Instantiates"| RM
    ExecPlan -->|"Instantiates"| PM
    
    TM <-->|"Weights"| PS["ParameterServer"]
    TM <-->|"Data"| ODS["OfflineDataset"]
    RM -->|"Trajectories"| ODS
    RM <-->|"Inference"| PS
    
    PM -->|"Equilibrium<br/>computation"| Nash["Nashpy library"]
```

**Common Execution Plan Components:**

| Component | Purpose | Configuration Source |
|-----------|---------|---------------------|
| TrainingManager | Manages agent training tasks | `scenario.training_config` |
| RolloutWorkerManager | Coordinates environment simulation | `scenario.rollout_config` |
| PayoffManager | Computes game-theoretic equilibria (PSRO) | `scenario.meta_solver_type` |

**PSRO Execution Plan Structure:**

[malib/scenarios/psro_scenario.py:118-215]() implements the PSRO execution plan with the following structure:

1. Instantiate managers (TrainingManager, RolloutWorkerManager, PayoffManager)
2. Initialize equilibrium with uniform distribution over initial policies
3. Loop until global stopping conditions:
   - Train best response policies against current equilibrium
   - Expand payoff table with new policies
   - Evaluate policy matchups through simulation
   - Update payoff matrix with evaluation results
   - Compute new equilibrium using meta-solver
   - Measure exploitability (nash_conv)
4. Return final equilibrium

**Sources:** [malib/scenarios/psro_scenario.py:118-215](), [malib/runner.py:89-92]()

---

## Cluster Deployment Options

MALib supports both local and distributed cluster deployments. For distributed deployment, Ray cluster nodes must be manually configured.

### Local Deployment

When no active cluster is detected, the runner creates a local Ray instance:

```python
# Automatically creates local cluster if none exists
from malib.runner import run
from malib.scenarios.psro_scenario import PSROScenario

scenario = PSROScenario(...)
run(scenario)  # Uses cluster_address="auto" by default
```

### Distributed Deployment

For clustered deployment, start the Ray head node and worker nodes manually:

**Head Node:**

```bash
ray start --head --port=6379 --dashboard-port=8265
```

**Worker Nodes:**

```bash
ray start --address=<head-node-address>:6379
```

**Connect to Cluster:**

```python
# Runner automatically connects to active cluster
run(scenario, cluster_address="auto")
```

**Resource Verification:**

The runner logs cluster resources at startup. Example output:

```
[INFO] Ray cluster resources info: {
    'CPU': 320.0, 
    'GPU': 3.0, 
    'memory': 361143336347.0, 
    'node:192.168.2.111': 1.0, 
    'node:192.168.2.54': 1.0
}
```

**Sources:** [docs/source/deployment.rst:1-97](), [malib/runner.py:73-82]()

---

## Complete Execution Flow

The following diagram shows the complete execution flow from user script to training completion:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Run as "run() function"
    participant Ray as "Ray Cluster"
    participant Servers as "Backend Servers"
    participant ExecPlan as "execution_plan()"
    participant Managers as "Managers"
    
    User->>Run: run(scenario)
    
    Run->>Ray: ray.init(address="auto")
    Ray-->>Run: cluster_info
    
    Run->>Servers: start_servers()
    Servers->>Ray: Create ParameterServer actor
    Servers->>Ray: Create OfflineDataset actor
    Ray-->>Servers: Actor references
    Servers-->>Run: parameter_server, offline_dataset_server
    
    Run->>Run: Generate experiment_tag
    Run->>Run: Attach servers to scenario
    
    alt PSROScenario
        Run->>ExecPlan: psro_scenario.execution_plan()
    else MARLScenario
        Run->>ExecPlan: marl_scenario.execution_plan()
    end
    
    ExecPlan->>Managers: Create TrainingManager
    ExecPlan->>Managers: Create RolloutWorkerManager
    ExecPlan->>Managers: Create PayoffManager (PSRO)
    
    loop Training Loop
        ExecPlan->>Managers: Execute training/rollout/evaluation
        Managers-->>ExecPlan: Results
        ExecPlan->>ExecPlan: Check stopping conditions
    end
    
    ExecPlan-->>Run: Training complete
    Run-->>User: Return
```

**Sources:** [malib/runner.py:60-102](), [malib/scenarios/psro_scenario.py:118-215]()

---

## Example Usage

The following example from the repository demonstrates typical usage of the runner:

**PSRO Training Example:**

[examples/run_psro.py:36-102]() shows a complete example:

```python
from malib.runner import run
from malib.scenarios.psro_scenario import PSROScenario
from malib.agent import IndependentAgent
from malib.rl.dqn import DQNPolicy, DQNTrainer, DEFAULT_CONFIG

# Configure training
training_config = {
    "type": IndependentAgent,
    "trainer_config": DEFAULT_CONFIG["training_config"].copy(),
    "custom_config": {},
}

# Configure rollout
rollout_config = {
    "fragment_length": 2000,
    "max_step": 200,
    "num_eval_episodes": 10,
    "num_threads": 2,
    "num_env_per_thread": 10,
    "inference_server": "ray",
}

# Define algorithms
algorithms = {
    "default": (DQNPolicy, DQNTrainer, {}, {})
}

# Create scenario
scenario = PSROScenario(
    name="psro_kuhn_poker",
    log_dir="./logs/",
    algorithms=algorithms,
    env_description=env_desc_gen(env_id="kuhn_poker"),
    training_config=training_config,
    rollout_config=rollout_config,
    global_stopping_conditions={"max_iteration": 50},
    agent_mapping_func=lambda agent: agent,
    stopping_conditions={
        "training": {"max_iteration": int(1e4)},
        "rollout": {"max_iteration": 100},
    },
)

# Execute
run(scenario)
```

**Key Configuration Points:**

- **Training Config**: Specifies agent type and trainer parameters
- **Rollout Config**: Defines simulation parameters and parallelism
- **Algorithms**: Maps algorithm names to policy/trainer classes
- **Stopping Conditions**: Controls both global iterations and sub-task iterations
- **Agent Mapping**: Maps environment agents to runtime agent IDs

**Sources:** [examples/run_psro.py:36-102]()

---

## Error Handling

The runner implements graceful error handling for cluster connection issues and scenario type validation:

| Error Type | Handling | Code Location |
|------------|----------|---------------|
| `ConnectionError` | Falls back to local Ray cluster | [malib/runner.py:75-77]() |
| `ValueError` | Retrieves existing backend actor | [malib/runner.py:42-44](), [malib/runner.py:53-55]() |
| `TypeError` | Raises exception for invalid scenario type | [malib/runner.py:94]() |
| `KeyboardInterrupt` | Shuts down Ray cluster gracefully | [malib/runner.py:95-96]() |

**Sources:** [malib/runner.py:73-102]()

---

# Page: Distributed Execution with Ray

# Distributed Execution with Ray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/ASP.png](docs/imgs/ASP.png)
- [docs/imgs/BSP.png](docs/imgs/BSP.png)
- [docs/imgs/bap.png](docs/imgs/bap.png)
- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/distributed-strategies.rst](docs/source/distributed-strategies.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [malib/runner.py](malib/runner.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes MALib's distributed execution architecture built on Ray. It covers how the framework initializes and manages Ray clusters, deploys backend actor services, distributes training and rollout workers, and manages computational resources across multiple machines. For information about synchronization strategies (BSP, ASP, BAP) used in distributed training, see [Synchronization Strategies](#3.3). For the high-level orchestration and execution flow, see [Runner and Orchestration](#3.1).

## Ray Cluster Architecture

MALib uses Ray (version 1.13.0) as its distributed execution engine to parallelize multi-agent training across multiple CPU and GPU resources. The cluster consists of a head node that coordinates execution and multiple worker nodes that perform computation.

### Cluster Initialization

The `run()` function in [malib/runner.py:60-102]() handles Ray cluster initialization:

```mermaid
graph TB
    subgraph "Cluster Initialization Flow"
        Start["run(scenario, cluster_address)"]
        TryAuto["ray.init(address='auto', dashboard_port=8265)"]
        CheckConnection{Connection<br/>Successful?}
        CreateLocal["ray.init()<br/>(local cluster)"]
        LogInfo["Log cluster resources"]
        StartServers["start_servers()"]
        SetScenario["Set scenario.parameter_server<br/>scenario.offline_dataset_server"]
        ExecutePlan["Execute scenario.execution_plan()"]
        
        Start --> TryAuto
        TryAuto --> CheckConnection
        CheckConnection -->|Yes| LogInfo
        CheckConnection -->|ConnectionError| CreateLocal
        CreateLocal --> LogInfo
        LogInfo --> StartServers
        StartServers --> SetScenario
        SetScenario --> ExecutePlan
    end
```

**Key Initialization Steps:**

1. **Auto-discovery Mode**: The framework first attempts to connect to an existing Ray cluster using `address="auto"` [malib/runner.py:74]()
2. **Local Fallback**: If no active cluster is detected, it creates a local Ray instance [malib/runner.py:76-77]()
3. **Dashboard Port**: The Ray dashboard is configured to run on port 8265 [malib/runner.py:74]()
4. **Resource Logging**: Cluster resources are logged via `ray.cluster_resources()` [malib/runner.py:81]()

Sources: [malib/runner.py:60-102](), [setup.py:43]()

### Cluster Topology

```mermaid
graph TB
    subgraph "Ray Cluster Topology"
        Head["Head Node<br/>Orchestration & Scheduling<br/>Dashboard: 8265"]
        
        subgraph "Worker Nodes"
            W1["Worker Node 1<br/>CPUs, GPUs"]
            W2["Worker Node 2<br/>CPUs, GPUs"]
            WN["Worker Node N<br/>CPUs, GPUs"]
        end
        
        subgraph "Named Backend Actors"
            PS["ParameterServer<br/>Name: settings.PARAMETER_SERVER_ACTOR<br/>num_cpus=1<br/>max_concurrency=100"]
            DS["OfflineDataset<br/>Name: settings.OFFLINE_DATASET_ACTOR<br/>num_cpus=0<br/>max_concurrency=100"]
        end
        
        subgraph "Distributed Training Actors"
            A1["Agent Actor 1"]
            A2["Agent Actor 2"]
            AN["Agent Actor N"]
        end
        
        subgraph "Distributed Rollout Actors"
            R1["RolloutWorker 1"]
            R2["RolloutWorker 2"]
            RN["RolloutWorker N"]
        end
        
        Head --> W1
        Head --> W2
        Head --> WN
        
        PS -.placed on.-> W1
        DS -.placed on.-> W1
        
        A1 -.runs on.-> W1
        A2 -.runs on.-> W2
        AN -.runs on.-> WN
        
        R1 -.runs on.-> W1
        R2 -.runs on.-> W2
        RN -.runs on.-> WN
    end
```

Sources: [malib/runner.py:34-57](), [docs/source/deployment.rst:1-86]()

## Backend Actor Services

MALib uses two centralized backend services implemented as named Ray actors to coordinate distributed training: `ParameterServer` and `OfflineDataset`.

### Actor Creation and Naming

The `start_servers()` function [malib/runner.py:34-57]() creates named backend actors with specific resource configurations:

```mermaid
graph LR
    subgraph "Backend Actor Creation"
        Start["start_servers(data_table_capacity)"]
        
        subgraph "OfflineDataset Actor"
            CreateDS["OfflineDataset.as_remote(num_cpus=0)"]
            NameDS[".options(name=settings.OFFLINE_DATASET_ACTOR,<br/>max_concurrency=100)"]
            InitDS[".remote(table_capacity=data_table_capacity)"]
            StartDS["ray.get(offline_dataset_server.start.remote())"]
        end
        
        subgraph "ParameterServer Actor"
            CreatePS["ParameterServer.as_remote(num_cpus=1)"]
            NamePS[".options(name=settings.PARAMETER_SERVER_ACTOR,<br/>max_concurrency=100)"]
            InitPS[".remote()"]
            StartPS["ray.get(parameter_server.start.remote())"]
        end
        
        Start --> CreateDS
        CreateDS --> NameDS
        NameDS --> InitDS
        InitDS --> StartDS
        StartDS --> CreatePS
        CreatePS --> NamePS
        NamePS --> InitPS
        InitPS --> StartPS
    end
```

**Actor Configuration:**

| Actor | Class | Named Actor ID | CPUs | Max Concurrency | Purpose |
|-------|-------|---------------|------|-----------------|---------|
| ParameterServer | `ParameterServer` | `settings.PARAMETER_SERVER_ACTOR` | 1 | 100 | Centralized weight storage and synchronization |
| OfflineDataset | `OfflineDataset` | `settings.OFFLINE_DATASET_ACTOR` | 0 | 100 | Experience replay and data pipeline |

Sources: [malib/runner.py:34-57]()

### Named Actor Access Pattern

Using named actors allows any part of the distributed system to access these services via `ray.get_actor()`:

- **First Access**: Creates the actor with `.options(name=...)` [malib/runner.py:38, 48]()
- **Duplicate Detection**: Catches `ValueError` if actor already exists [malib/runner.py:42-44, 53-55]()
- **Subsequent Access**: Retrieves existing actor via `ray.get_actor()` [malib/runner.py:44, 55]()

This pattern ensures singleton backend services across the distributed cluster.

Sources: [malib/runner.py:34-57]()

### Resource Allocation Rationale

**ParameterServer (1 CPU):**
- Handles synchronous parameter updates from multiple training workers
- CPU-bound operations for gradient aggregation and parameter updates
- High concurrency (100) allows handling many simultaneous requests

**OfflineDataset (0 CPUs):**
- Primarily I/O-bound operations for data storage and retrieval
- Uses Ray's object store for data management
- Does not require dedicated CPU allocation
- High concurrency (100) supports many parallel data consumers

Sources: [malib/runner.py:37-39, 47-50]()

## Distributed Actor Spawning

MALib distributes computation by spawning multiple Ray actors for training and rollout tasks. The system automatically places these actors across available worker nodes.

### Training Actor Distribution

Training actors (typically `IndependentAgent` instances) are created for each policy being trained. Ray's scheduler automatically distributes these actors across worker nodes based on resource availability.

**Key characteristics:**
- Each agent actor manages one or more policies
- Agents communicate with `ParameterServer` for weight synchronization
- Agents consume data from `OfflineDataset` for training
- Number of training actors determined by scenario configuration

### Rollout Actor Distribution

Rollout workers execute environment simulations to generate training data. These are distributed as Ray actors:

**Key characteristics:**
- Multiple `RolloutWorker` instances run environment simulations
- Workers pull policy weights from `ParameterServer` for action computation
- Generated trajectories are pushed to `OfflineDataset`
- Parallelization enables high-throughput data collection

```mermaid
graph TB
    subgraph "Distributed Actor Communication"
        subgraph "Training Actors (Distributed)"
            TA1["Agent Actor 1"]
            TA2["Agent Actor 2"]
            TAN["Agent Actor N"]
        end
        
        subgraph "Backend Services (Named Actors)"
            PS["ParameterServer<br/>(settings.PARAMETER_SERVER_ACTOR)"]
            DS["OfflineDataset<br/>(settings.OFFLINE_DATASET_ACTOR)"]
        end
        
        subgraph "Rollout Actors (Distributed)"
            RA1["RolloutWorker 1"]
            RA2["RolloutWorker 2"]
            RAN["RolloutWorker N"]
        end
        
        TA1 -->|"push gradients<br/>pull weights"| PS
        TA2 -->|"push gradients<br/>pull weights"| PS
        TAN -->|"push gradients<br/>pull weights"| PS
        
        TA1 <-->|"consume batches"| DS
        TA2 <-->|"consume batches"| DS
        TAN <-->|"consume batches"| DS
        
        RA1 -->|"push trajectories"| DS
        RA2 -->|"push trajectories"| DS
        RAN -->|"push trajectories"| DS
        
        RA1 <-->|"pull policy weights"| PS
        RA2 <-->|"pull policy weights"| PS
        RAN <-->|"pull policy weights"| PS
    end
```

Sources: [malib/runner.py:60-102]()

## Resource Management

Ray automatically manages resource allocation and actor placement across the cluster.

### Resource Detection

When the cluster initializes, Ray detects available resources on each node:
- CPU count
- GPU count and types
- Memory capacity
- Custom resources (if specified)

The `ray.cluster_resources()` call [malib/runner.py:81]() returns a dictionary showing total cluster resources, for example:

```
{'memory': 361143336347.0, 
 'accelerator_type:G': 1.0, 
 'object_store_memory': 159061429861.0, 
 'node:192.168.2.111': 1.0, 
 'GPU': 3.0, 
 'CPU': 320.0, 
 'accelerator_type:RTX': 1.0, 
 'node:192.168.2.54': 1.0}
```

This shows a cluster with 2 nodes, 320 total CPUs, and 3 GPUs.

Sources: [malib/runner.py:81](), [docs/source/deployment.rst:44-49]()

### Actor Placement Strategy

**Default Placement:**
- Ray automatically places actors on nodes with available resources
- Actors with GPU requirements are placed on GPU-equipped nodes
- CPU-only actors distributed across available CPUs

**Named Backend Actors:**
- `ParameterServer` and `OfflineDataset` typically placed on head node or first worker
- Once placed, they remain accessible cluster-wide via their names

**Training and Rollout Actors:**
- Dynamically spawned and placed by Ray scheduler
- Multiple actors can share the same physical node
- Ray handles load balancing automatically

Sources: [malib/runner.py:34-57]()

## Cluster Deployment

MALib supports both single-machine and multi-machine cluster deployments.

### Single-Machine Mode

For development and testing, MALib can run on a single machine:
- The `run()` function automatically creates a local Ray instance if no cluster is detected [malib/runner.py:76-77]()
- All actors run on the same machine but still use Ray's distributed architecture
- Useful for debugging and small-scale experiments

### Multi-Machine Cluster Setup

For large-scale training, MALib can connect to a multi-node Ray cluster:

**Step 1: Start Head Node**
```bash
ray start --head --port=6379 --dashboard-port=8265
```

**Step 2: Start Worker Nodes**
```bash
ray start --address=<head-node-address:6379>
```

**Step 3: Run MALib**
MALib automatically discovers the cluster via `ray.init(address="auto")` [malib/runner.py:74]()

Sources: [docs/source/deployment.rst:17-43]()

### Cluster Resource Configuration

Worker nodes can specify custom resource allocations:

```bash
ray start --address=<head-node-address:6379> \
    --num-cpus=10 \
    --num-gpus=1
```

This overrides Ray's automatic resource detection for scenarios requiring specific resource allocations.

Sources: [docs/source/deployment.rst:42]()

## Monitoring and Dashboard

Ray provides a web-based dashboard for monitoring the cluster.

### Dashboard Access

- **Port**: 8265 (configured in [malib/runner.py:74]())
- **URL**: `http://<head-node-ip>:8265`
- **Features**:
  - Real-time resource utilization
  - Actor status and placement
  - Task execution logs
  - Memory and object store statistics

### Logging

The runner logs cluster information at startup:

```python
Logger.info("Ray lauched: {}".format(start_ray_info))
Logger.info("Ray cluster resources info: {}".format(ray.cluster_resources()))
```

This provides immediate feedback on cluster configuration and available resources [malib/runner.py:80-81]().

### Worker Logs

Distributed actor logs are prefixed with actor information:

```
(PBRolloutWorker pid=1877064) [2022-11-19 19:47:17,211][INFO] Evaluation at epoch: 0
```

This format shows which actor (and PID) generated each log line, making distributed debugging easier.

Sources: [malib/runner.py:74, 80-81](), [docs/source/deployment.rst:51-85]()

## Error Handling and Fault Tolerance

### Connection Errors

If Ray cannot connect to an existing cluster, MALib falls back to local mode:

```python
try:
    start_ray_info = ray.init(address="auto", dashboard_port=8265)
except ConnectionError:
    Logger.warning("No active cluster deteced, will create a local ray instance.")
    start_ray_info = ray.init()
```

This ensures experiments can run even without a dedicated cluster [malib/runner.py:73-77]().

### Actor Failure Detection

Named actors include existence checking:

```python
try:
    parameter_server = (
        ParameterServer.as_remote(num_cpus=1)
        .options(name=settings.PARAMETER_SERVER_ACTOR, max_concurrency=100)
        .remote()
    )
    ray.get(parameter_server.start.remote())
except ValueError:
    Logger.warning("detected exisitng parameter server")
    parameter_server = ray.get_actor(settings.PARAMETER_SERVER_ACTOR)
```

This pattern allows actors to reconnect to existing services after failures [malib/runner.py:46-55]().

### Graceful Shutdown

The runner handles keyboard interrupts gracefully:

```python
except KeyboardInterrupt:
    ray.shutdown()
```

This ensures proper cleanup of Ray resources [malib/runner.py:95-96]().

Sources: [malib/runner.py:73-101]()

## Integration with Training Infrastructure

The distributed execution layer integrates with the broader MALib training infrastructure:

**Scenario Assignment:**
After backend actors are created, they are assigned to the scenario object:

```python
scenario.parameter_server = parameter_server
scenario.offline_dataset_server = offline_dataset_server
```

This allows scenario-level code to access distributed services [malib/runner.py:84-85]().

**Execution Plan Invocation:**
Once the cluster and services are ready, the scenario's execution plan is invoked:

```python
if isinstance(scenario, psro_scenario.PSROScenario):
    psro_scenario.execution_plan(experiment_tag, scenario)
elif isinstance(scenario, marl_scenario.MARLScenario):
    marl_scenario.execution_plan(experiment_tag, scenario)
```

The execution plan then spawns training and rollout actors using the initialized Ray cluster [malib/runner.py:89-92]().

Sources: [malib/runner.py:84-92]()

---

# Page: Synchronization Strategies

# Synchronization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/ASP.png](docs/imgs/ASP.png)
- [docs/imgs/BSP.png](docs/imgs/BSP.png)
- [docs/imgs/bap.png](docs/imgs/bap.png)
- [docs/source/distributed-strategies.rst](docs/source/distributed-strategies.rst)

</details>



## Purpose and Scope

This document describes the three distributed synchronization strategies available in MALib for coordinating parameter updates across distributed training workers: Bulk Synchronous Parallel (BSP), Asynchronous Parallel (ASP), and Bounded Asynchronous Parallel (BAP). These strategies control how training workers interact with the `ParameterServer` to submit gradients and retrieve updated model parameters, directly impacting training convergence guarantees and wall-clock efficiency.

For information about the overall distributed execution architecture, see [Distributed Execution with Ray](#3.2). For details on the ParameterServer implementation itself, see [Parameter Server](#6.1).

## Overview

MALib's distributed training architecture separates policy training from environment simulation, enabling multiple training workers (agent actors) to learn concurrently. The synchronization strategy determines how these workers coordinate parameter updates through the central `ParameterServer`. The choice of strategy presents a tradeoff between convergence guarantees (BSP provides strongest guarantees) and computational efficiency (ASP maximizes worker utilization).

The synchronization strategy is configured through the `AgentInterface` abstraction, which manages collections of sub-workers and their communication patterns with backend services.

Sources: [docs/source/distributed-strategies.rst:1-39]()

## Strategy Comparison

The following table summarizes the key characteristics of each synchronization strategy:

| Strategy | Synchronization | Parameter Staleness | Convergence Guarantees | Straggler Impact | Best For |
|----------|----------------|---------------------|----------------------|------------------|----------|
| **BSP** | Global barriers after each iteration | Zero - all workers use identical parameters | Strong theoretical guarantees | High - slowest worker blocks all | Small clusters, convergence-critical tasks |
| **ASP** | No barriers | Unbounded - each worker may use different versions | No theoretical guarantees | Low - fast workers proceed independently | Large clusters, fast iteration preferred |
| **BAP** | Bounded staleness with soft barriers | Bounded by threshold `S` | Weaker than BSP, stronger than ASP | Medium - configurable tolerance | Balance between BSP and ASP |

Sources: [docs/source/distributed-strategies.rst:6-36]()

## Bulk Synchronous Parallel (BSP)

### Concept

Under BSP mode, all sub-workers managed by an `AgentInterface` maintain strictly identical copies of model parameters throughout training. Each training iteration follows a synchronous three-phase pattern:

1. **Local Computation**: All workers compute gradients using their current parameters
2. **Global Aggregation**: Workers submit gradients to the `ParameterServer` and wait
3. **Synchronous Update**: After receiving all gradients, the `ParameterServer` updates parameters and broadcasts the new version

The `ParameterServer` acts as a synchronization barrier - it will not publish updated parameters until it has received and aggregated gradients from **all** sub-workers.

### BSP Execution Flow

```mermaid
sequenceDiagram
    participant W1 as "Worker 1<br/>(Agent Actor)"
    participant W2 as "Worker 2<br/>(Agent Actor)"
    participant W3 as "Worker 3<br/>(Agent Actor)"
    participant PS as "ParameterServer<br/>(Ray Actor)"
    
    Note over W1,W3: "Iteration i: All workers have parameters v_i"
    
    W1->>W1: "Compute gradients<br/>from local data"
    W2->>W2: "Compute gradients<br/>from local data"
    W3->>W3: "Compute gradients<br/>from local data"
    
    W1->>PS: "Submit gradients g_1"
    W2->>PS: "Submit gradients g_2"
    W3->>PS: "Submit gradients g_3"
    
    Note over PS: "Wait for ALL workers<br/>(synchronization barrier)"
    Note over PS: "Aggregate: g = g_1 + g_2 + g_3<br/>Update: v_{i+1} = v_i - lr*g"
    
    PS-->>W1: "Broadcast v_{i+1}"
    PS-->>W2: "Broadcast v_{i+1}"
    PS-->>W3: "Broadcast v_{i+1}"
    
    Note over W1,W3: "Iteration i+1: All workers have parameters v_{i+1}"
```

### Advantages and Limitations

**Advantages:**
- **Deterministic behavior**: Identical to single-machine training with larger batch size
- **Strong convergence**: Theoretical guarantees of standard gradient descent apply
- **Debugging simplicity**: Predictable execution order simplifies debugging

**Limitations:**
- **Straggler problem**: Slowest worker determines iteration time - one delayed worker blocks all others
- **Synchronization overhead**: Workers spend time idle waiting at barriers, especially with heterogeneous hardware
- **Poor scalability**: Efficiency degrades as cluster size increases due to increased likelihood of stragglers

Sources: [docs/source/distributed-strategies.rst:10-17](), [docs/imgs/BSP.png:1-11]()

## Asynchronous Parallel (ASP)

### Concept

ASP mode eliminates all synchronization barriers, allowing workers to operate completely independently. Each worker follows a continuous loop:

1. Compute gradients using current local parameters
2. Submit gradients to `ParameterServer` (non-blocking)
3. Immediately pull latest parameters from `ParameterServer`
4. Continue to next iteration without waiting

The `ParameterServer` applies gradient updates immediately upon receipt, maintaining a single globally-shared parameter copy that is continuously updated. Workers may be computing gradients with different parameter versions simultaneously.

### ASP Execution Flow

```mermaid
sequenceDiagram
    participant W1 as "Worker 1<br/>(Agent Actor)"
    participant W2 as "Worker 2<br/>(Agent Actor)"
    participant W3 as "Worker 3<br/>(Agent Actor)"
    participant PS as "ParameterServer<br/>(Ray Actor)"
    
    Note over PS: "Global parameters: v_0"
    
    W1->>W1: "Compute g_1 with v_0"
    W2->>W2: "Compute g_2 with v_0"
    W3->>W3: "Compute g_3 with v_0"
    
    W1->>PS: "Submit g_1"
    Note over PS: "Update: v_1 = v_0 - lr*g_1"
    
    W1->>PS: "Pull latest"
    PS-->>W1: "Return v_1"
    W1->>W1: "Compute g_1' with v_1"
    
    W2->>PS: "Submit g_2"
    Note over PS: "Update: v_2 = v_1 - lr*g_2"
    
    W1->>PS: "Submit g_1'"
    Note over PS: "Update: v_3 = v_2 - lr*g_1'"
    
    W2->>PS: "Pull latest"
    PS-->>W2: "Return v_3"
    
    W3->>PS: "Submit g_3"
    Note over PS: "Update: v_4 = v_3 - lr*g_3"
    
    Note over W1,W3: "Workers operate at different speeds<br/>with different parameter versions"
```

### Advantages and Limitations

**Advantages:**
- **High resource utilization**: Fast workers never idle, maximizing compute throughput
- **No straggler penalty**: Slow workers don't block fast workers
- **Better scalability**: Efficiency can improve with more workers

**Limitations:**
- **No convergence guarantees**: Asynchronous updates can cause divergence or instability
- **Stale gradients**: Workers may compute gradients with significantly outdated parameters
- **Difficult to tune**: Hyperparameters that work in synchronous settings may fail
- **Non-deterministic**: Training runs are not reproducible

Sources: [docs/source/distributed-strategies.rst:19-26](), [docs/imgs/ASP.png:1-11]()

## Bounded Asynchronous Parallel (BAP)

### Concept

BAP provides a middle ground by introducing bounded staleness constraints while avoiding strict synchronization barriers. The strategy enforces two key limits:

1. **Staleness threshold `S`**: Maximum allowed difference in iteration count between fastest and slowest worker
2. **Iteration timeout `T`**: Maximum wall-clock time allowed for any single iteration

Workers operate asynchronously, but with guardrails:
- After submitting gradients, a worker checks if fresher parameters are available
- If fresher parameters exist, the worker pulls and uses them
- If no fresher version exists AND staleness < `S`, the worker continues with cached parameters
- If staleness ≥ `S` OR timeout exceeded, the worker must wait for parameter update

### BAP Execution Flow

```mermaid
sequenceDiagram
    participant W1 as "Worker 1<br/>(Fast)"
    participant W2 as "Worker 2<br/>(Medium)"
    participant W3 as "Worker 3<br/>(Slow)"
    participant PS as "ParameterServer<br/>(Ray Actor)"
    
    Note over W1,W3: "Staleness threshold S=2"
    Note over PS: "Global parameters: v_0, iteration=0"
    
    W1->>W1: "Compute g_1 with v_0"
    W2->>W2: "Compute g_2 with v_0"
    W3->>W3: "Compute g_3 with v_0"
    
    W1->>PS: "Submit g_1 (iter=0)"
    Note over PS: "Update v_1, iteration=1"
    
    W1->>PS: "Check fresh params"
    PS-->>W1: "Return v_1 (iter=1)"
    W1->>W1: "Compute g_1' with v_1"
    
    W2->>PS: "Submit g_2 (iter=0)"
    Note over PS: "Update v_2, iteration=2"
    
    W1->>PS: "Submit g_1' (iter=1)"
    Note over PS: "Update v_3, iteration=3"
    
    W1->>PS: "Check fresh params"
    Note over W1: "Staleness = 3-0 = 3 > S"
    Note over W1: "MUST WAIT for W3"
    
    W3->>PS: "Submit g_3 (iter=0)"
    Note over PS: "Update v_4, iteration=4"
    
    W3->>PS: "Check fresh params"
    PS-->>W3: "Return v_4 (iter=4)"
    
    PS-->>W1: "Return v_4 (iter=4)"
    Note over W1: "Staleness reset, continue"
```

### Timeout Handling

When iteration timeout `T` is exceeded:
1. An interruption signal is sent to all workers
2. In-progress iterations are terminated
3. Gradients from interrupted iterations are **discarded** 
4. Workers synchronize to latest parameter version
5. Training resumes from synchronized state

### Advantages and Limitations

**Advantages:**
- **Bounded staleness**: Prevents extreme parameter divergence seen in pure ASP
- **Reduced straggler impact**: Faster workers can proceed within staleness limits
- **Tunable tradeoff**: Staleness threshold `S` allows fine-grained control between BSP and ASP behavior
- **Timeout safety**: Prevents indefinite hangs from failed workers

**Limitations:**
- **Configuration complexity**: Requires tuning two hyperparameters (`S` and `T`)
- **Workload dependent**: Optimal settings vary with hardware heterogeneity and computation cost
- **Weaker guarantees than BSP**: Some theoretical convergence properties are lost
- **Wasted computation**: Interrupted iterations discard partial work

Sources: [docs/source/distributed-strategies.rst:28-36]()

## Implementation Architecture

The following diagram shows how synchronization strategies integrate with MALib's distributed components:

```mermaid
graph TB
    subgraph "Training Layer"
        TM["TrainingManager<br/>(Orchestrator)"]
        AI1["AgentInterface<br/>(Agent 1)<br/>sync_mode config"]
        AI2["AgentInterface<br/>(Agent 2)<br/>sync_mode config"]
        AI3["AgentInterface<br/>(Agent N)<br/>sync_mode config"]
    end
    
    subgraph "Worker Layer"
        SW1["Sub-worker 1-1"]
        SW2["Sub-worker 1-2"]
        SW3["Sub-worker 1-M"]
        SW4["Sub-worker 2-1"]
        SW5["Sub-worker N-K"]
    end
    
    subgraph "Backend Services"
        PS["ParameterServer<br/>(Ray Actor)<br/>set_weights()<br/>get_weights()<br/>wait_for_version()"]
        DS["OfflineDataset<br/>(Ray Actor)"]
    end
    
    TM --> AI1
    TM --> AI2
    TM --> AI3
    
    AI1 --> SW1
    AI1 --> SW2
    AI1 --> SW3
    AI2 --> SW4
    AI3 --> SW5
    
    SW1 -.."submit gradients".-> PS
    SW2 -.."submit gradients".-> PS
    SW3 -.."submit gradients".-> PS
    SW4 -.."submit gradients".-> PS
    SW5 -.."submit gradients".-> PS
    
    PS -.."pull parameters".-> SW1
    PS -.."pull parameters".-> SW2
    PS -.."pull parameters".-> SW3
    PS -.."pull parameters".-> SW4
    PS -.."pull parameters".-> SW5
    
    SW1 --> DS
    SW2 --> DS
    SW3 --> DS
    SW4 --> DS
    SW5 --> DS
    
    note1["BSP: AgentInterface waits for<br/>all sub-workers before sync"]
    note2["ASP: Sub-workers operate<br/>independently, no barriers"]
    note3["BAP: AgentInterface checks<br/>staleness before allowing<br/>next iteration"]
    
    style PS fill:#e1f5ff
    style DS fill:#e1f5ff
    style AI1 fill:#fff4e1
    style AI2 fill:#fff4e1
    style AI3 fill:#fff4e1
```

### Key Components

**AgentInterface**: The primary abstraction that implements synchronization logic. Each `AgentInterface` manages a collection of sub-workers and coordinates their interaction with the `ParameterServer` according to the configured synchronization mode.

**ParameterServer**: Ray actor providing centralized parameter storage with methods:
- `set_weights(policy_id, weights, version)`: Apply parameter update
- `get_weights(policy_id, version=None)`: Retrieve parameters, optionally for specific version
- `wait_for_version(policy_id, version)`: Block until specified version is available (used in BSP/BAP)

**Sub-workers**: Individual training processes managed by an `AgentInterface`. Each sub-worker:
- Pulls data batches from `OfflineDataset`
- Computes gradients locally
- Submits gradients to `ParameterServer`
- Pulls updated parameters based on synchronization strategy

Sources: [docs/source/distributed-strategies.rst:8-9]()

## Configuration and Usage

### Synchronization Mode Selection

The synchronization strategy is configured through the `AgentInterface` instantiation, typically in scenario execution plans. The mode is specified via an `algorithms` dictionary parameter:

```python
# Example configuration structure (conceptual)
algorithms = {
    "default": {
        "sync_mode": "BSP",  # Options: "BSP", "ASP", "BAP"
        "staleness_threshold": 2,  # BAP only
        "iteration_timeout": 300,  # BAP only (seconds)
        # ... other training hyperparameters
    }
}
```

### Practical Guidelines

**Choose BSP when:**
- Training on small homogeneous clusters (< 10 workers)
- Debugging convergence issues
- Convergence guarantees are critical
- Deterministic reproducibility is required

**Choose ASP when:**
- Training on large heterogeneous clusters
- Fast iteration speed is more important than convergence guarantees
- The algorithm is known to be robust to asynchronous updates
- Exploring hyperparameters and fast prototyping

**Choose BAP when:**
- Cluster has moderate hardware heterogeneity
- Need better than ASP convergence without full BSP overhead
- Willing to tune staleness threshold for specific workload
- Some stragglers exist but not severe

### Hyperparameter Tuning for BAP

**Staleness threshold `S`:**
- Start with `S = num_workers / 4`
- Increase `S` to allow more asynchrony (faster iteration, weaker convergence)
- Decrease `S` to enforce tighter synchronization (slower iteration, stronger convergence)
- Monitor actual staleness distribution during training to calibrate

**Iteration timeout `T`:**
- Set based on expected iteration time: `T = 2-3 × average_iteration_time`
- Too low: Frequent unnecessary interruptions, wasted computation
- Too high: Long hangs when workers fail or slow down significantly
- Consider worker failure probability and hardware variance

Sources: [docs/source/distributed-strategies.rst:6-36]()

## Performance Characteristics

### Convergence vs Throughput Tradeoff

The following table illustrates typical performance characteristics (values are illustrative):

| Metric | BSP | ASP | BAP (S=2) |
|--------|-----|-----|-----------|
| Iterations to convergence | 1.0× (baseline) | 1.5-3.0× | 1.1-1.5× |
| Iteration throughput | 1.0× (baseline) | 2.0-4.0× | 1.3-2.5× |
| Time to convergence | 1.0× (baseline) | 0.75-1.5× | 0.8-1.2× |
| Straggler sensitivity | Very High | Very Low | Medium |
| GPU utilization | 60-80% | 90-95% | 75-90% |

### Scaling Behavior

**BSP**: Iteration time scales with slowest worker. Efficiency degrades as cluster size increases due to higher probability of stragglers. Near-linear speedup only possible on homogeneous clusters with perfect load balancing.

**ASP**: Can maintain high efficiency even with heterogeneous workers. Throughput improvements may plateau as parameter server becomes bottleneck. Convergence may degrade with too many workers due to excessive staleness.

**BAP**: Scaling behavior depends on staleness threshold. Low `S` behaves more like BSP, high `S` behaves more like ASP. Well-tuned BAP can achieve near-ASP throughput with near-BSP convergence.

Sources: [docs/source/distributed-strategies.rst:10-36]()

## Implementation References

While the synchronization strategies are conceptually defined in the documentation, their implementation is distributed across several components in the codebase:

**Core abstractions:**
- `AgentInterface`: Base class defining the synchronization contract
- `IndependentAgent`: Concrete implementation supporting different sync modes
- Strategy-specific logic integrated into agent training loops

**Backend services:**
- `ParameterServer`: Provides parameter storage and version tracking
- Methods like `set_weights()`, `get_weights()`, and `wait_for_version()` support synchronization primitives

**Configuration:**
- Synchronization mode typically specified in `PSROScenario` or `MARLScenario` configuration
- Passed through execution plans to `AgentInterface` instantiation

For detailed implementation of these components, refer to:
- [AgentInterface and Agent Implementations](#2.2)
- [Parameter Server](#6.1)
- [Runner and Orchestration](#3.1)

Sources: [docs/source/distributed-strategies.rst:1-39]()

---

# Page: PSRO Algorithm

# PSRO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/run_psro.py](examples/run_psro.py)
- [malib/common/strategy_spec.py](malib/common/strategy_spec.py)
- [malib/rollout/inference/ray/server.py](malib/rollout/inference/ray/server.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the **Policy Space Response Oracle (PSRO)** algorithm implementation in MALib. PSRO is a population-based multi-agent reinforcement learning method that iteratively trains best-response policies against equilibrium strategies to find approximate Nash equilibria in multi-agent games.

This page covers:
- The PSRO execution flow and core components
- Payoff matrix management and equilibrium computation
- Best response training coordination
- Policy evaluation and exploitability measurement

For general scenario concepts, see [Scenarios](#2.1). For training infrastructure details, see [Runner and Orchestration](#3.1). For synchronization strategies used during training, see [Synchronization Strategies](#3.3).

Sources: [malib/scenarios/psro_scenario.py:1-215](), [examples/run_psro.py:1-103]()

---

## PSRO Algorithm Overview

PSRO is an iterative algorithm that builds a population of policies by repeatedly:
1. Computing an equilibrium (meta-strategy) over the current policy population
2. Training best-response policies against this equilibrium
3. Evaluating new policy matchups to populate the payoff matrix
4. Measuring exploitability to assess convergence

The algorithm continues until a stopping condition is met (e.g., maximum iterations, exploitability threshold).

### Key Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Scenario | `PSROScenario` | Orchestrates PSRO execution with configuration |
| Training Manager | `TrainingManager` | Manages best-response policy training |
| Rollout Manager | `RolloutWorkerManager` | Evaluates policy matchups through simulation |
| Payoff Manager | `PayoffManager` | Maintains payoff matrix and computes equilibria |
| Strategy Spec | `StrategySpec` | Manages policy populations and sampling probabilities |

Sources: [malib/scenarios/psro_scenario.py:45-97](), [malib/scenarios/psro_scenario.py:118-215]()

---

## PSROScenario Class

The `PSROScenario` class extends `MARLScenario` and provides PSRO-specific configuration and execution control.

### Configuration Parameters

```python
PSROScenario(
    name: str,                                    # Experiment identifier
    log_dir: str,                                # Output directory
    algorithms: Dict[str, Any],                  # Algorithm configurations
    env_description: Dict[str, Any],             # Environment spec
    rollout_config: Dict[str, Any],              # Rollout parameters
    training_config: Dict[str, Any],             # Training parameters
    global_stopping_conditions: Dict[str, Any],  # Outer loop control
    meta_solver_type: str = "fictitious_play",   # Equilibrium solver
    agent_mapping_func: LambdaType = ...,        # Agent ID mapping
    num_worker: int = 1,                         # Number of rollout workers
    stopping_conditions: Dict[str, Any] = None,  # Inner loop control
    dataset_config: Dict[str, Any] = None,
    parameter_server_config: Dict[str, Any] = None,
    resource_config: Dict[str, Any] = None,
)
```

**Key Parameters:**
- `global_stopping_conditions`: Controls the PSRO outer loop (e.g., `{"max_iteration": 50}`)
- `stopping_conditions`: Contains `"training"` and `"rollout"` sub-dictionaries for inner loops
- `meta_solver_type`: Equilibrium computation method (`"fictitious_play"` or `"alpharank"`)

Sources: [malib/scenarios/psro_scenario.py:46-97](), [examples/run_psro.py:85-100]()

### Example Usage

```python
scenario = PSROScenario(
    name=f"psro_kuhn_poker",
    log_dir="./logs/psro/",
    algorithms=algorithms,
    env_description=env_desc_gen(env_id="kuhn_poker"),
    training_config=training_config,
    rollout_config=rollout_config,
    global_stopping_conditions={"max_iteration": 50},
    agent_mapping_func=lambda agent: agent,
    stopping_conditions={
        "training": {"max_iteration": int(1e4)},
        "rollout": {"max_iteration": 100},
    },
)
```

Sources: [examples/run_psro.py:85-100]()

---

## PSRO Execution Flow

The PSRO execution plan is implemented in the `execution_plan` function, which coordinates the iterative algorithm.

### Execution Plan Diagram

```mermaid
graph TB
    START["execution_plan()"]
    INIT["Initialize Managers:<br/>TrainingManager<br/>RolloutWorkerManager<br/>PayoffManager"]
    EQUIL_INIT["Initialize Equilibrium:<br/>uniform over policy-0"]
    LOOP_START{"Global<br/>Iteration i"}
    BR_TRAIN["Train Best Responses:<br/>marl_execution_plan()"]
    EXPAND["Expand Payoff Matrix:<br/>payoff_manager.expand()"]
    GET_MATCHUPS["Get Unevaluated Matchups:<br/>payoff_manager.get_matchups_eval_needed()"]
    SIMULATE["Simulate Policy Matchups:<br/>simulate()"]
    UPDATE_PAYOFF["Update Payoff Matrix:<br/>payoff_manager.update_payoff()"]
    COMPUTE_EQ["Compute Equilibrium:<br/>payoff_manager.compute_equilibrium()"]
    EXPLOIT["Measure Exploitability:<br/>measure_exploitability()"]
    CHECK_STOP{"Stopping<br/>Condition<br/>Met?"}
    END["Return"]

    START --> INIT
    INIT --> EQUIL_INIT
    EQUIL_INIT --> LOOP_START
    LOOP_START --> BR_TRAIN
    BR_TRAIN --> EXPAND
    EXPAND --> GET_MATCHUPS
    GET_MATCHUPS --> SIMULATE
    SIMULATE --> UPDATE_PAYOFF
    UPDATE_PAYOFF --> COMPUTE_EQ
    COMPUTE_EQ --> EXPLOIT
    EXPLOIT --> CHECK_STOP
    CHECK_STOP -->|No| LOOP_START
    CHECK_STOP -->|Yes| END
```

Sources: [malib/scenarios/psro_scenario.py:118-215]()

### Execution Flow Sequence

```mermaid
sequenceDiagram
    participant EP as execution_plan
    participant TM as TrainingManager
    participant RM as RolloutWorkerManager
    participant PM as PayoffManager
    participant PS as ParameterServer
    participant ME as measure_exploitability

    EP->>EP: Initialize equilibrium<br/>(uniform distribution)
    
    loop PSRO Outer Loop
        EP->>TM: marl_execution_plan()<br/>(train best responses)
        TM-->>EP: strategy_specs
        
        EP->>PM: expand(strategy_specs)
        Note over PM: Add new policies to<br/>payoff matrix
        
        EP->>PM: get_matchups_eval_needed()
        PM-->>EP: eval_matchups
        
        EP->>RM: simulate(eval_matchups)
        Note over RM: Rollout all<br/>policy combinations
        RM-->>EP: eval_data_tups
        
        EP->>PM: update_payoff(eval_data_tups)
        Note over PM: Fill payoff matrix<br/>with returns
        
        EP->>PM: compute_equilibrium(strategy_specs)
        PM-->>EP: equilibrium
        Note over EP: New meta-strategy<br/>distribution
        
        EP->>PS: get_weights (for all policies)
        PS-->>EP: policy weights
        EP->>ME: measure_exploitability()
        ME-->>EP: nash_conv
        
        alt Converged
            EP->>EP: Break loop
        end
    end
```

Sources: [malib/scenarios/psro_scenario.py:118-215]()

---

## Core Components

### TrainingManager Initialization

The `TrainingManager` is responsible for coordinating best-response training. It is initialized with algorithm specifications and manages agent training tasks.

```python
training_manager = TrainingManager(
    experiment_tag=experiment_tag,
    stopping_conditions=scenario.stopping_conditions,
    algorithms=scenario.algorithms,
    env_desc=scenario.env_desc,
    agent_mapping_func=scenario.agent_mapping_func,
    training_config=scenario.training_config,
    log_dir=scenario.log_dir,
    remote_mode=True,
    resource_config=scenario.resource_config["training"],
    verbose=False,
)
```

Sources: [malib/scenarios/psro_scenario.py:126-137]()

### RolloutWorkerManager Initialization

The `RolloutWorkerManager` handles policy evaluation through environment simulation.

```python
rollout_manager = RolloutWorkerManager(
    experiment_tag=experiment_tag,
    stopping_conditions=scenario.stopping_conditions,
    num_worker=scenario.num_worker,
    agent_mapping_func=scenario.agent_mapping_func,
    rollout_config=scenario.rollout_config,
    env_desc=scenario.env_desc,
    log_dir=scenario.log_dir,
    resource_config=scenario.resource_config["rollout"],
    verbose=False,
)
```

Sources: [malib/scenarios/psro_scenario.py:139-149]()

### PayoffManager Initialization

The `PayoffManager` maintains the payoff matrix and computes equilibria.

```python
payoff_manager = PayoffManager(
    agent_names=scenario.env_desc["possible_agents"].copy(),
    agent_mapping_func=scenario.agent_mapping_func,
    solve_method=scenario.meta_solver_type,
)
```

**Supported Solve Methods:**
- `"fictitious_play"`: Iterative best-response solver
- `"alpharank"`: Alpha-rank equilibrium solver for multi-player games

Sources: [malib/scenarios/psro_scenario.py:151-155]()

---

## Payoff Matrix Management

The payoff matrix stores the returns for each policy combination. It is dynamically expanded as new policies are added to the population.

### Payoff Matrix Structure

```mermaid
graph LR
    subgraph "PayoffManager"
        PM["PayoffManager"]
        MATRIX["Payoff Matrix:<br/>N-dimensional tensor"]
        SPECS["Strategy Specs:<br/>Policy metadata"]
    end
    
    subgraph "Operations"
        EXPAND["expand():<br/>Add new policies"]
        GET_MATCH["get_matchups_eval_needed():<br/>Find unevaluated cells"]
        UPDATE["update_payoff():<br/>Fill matrix cells"]
        COMPUTE["compute_equilibrium():<br/>Solve for Nash"]
    end
    
    PM --> MATRIX
    PM --> SPECS
    
    EXPAND --> MATRIX
    GET_MATCH --> MATRIX
    UPDATE --> MATRIX
    COMPUTE --> MATRIX
```

### Payoff Matrix Expansion

When new best-response policies are trained, the payoff matrix is expanded to include these policies:

```python
# Extend payoff tables with best responses
strategy_specs: Dict[str, StrategySpec] = info["strategy_specs"]
payoff_manager.expand(strategy_specs=strategy_specs)
```

The `expand` method:
- Registers new policy IDs in the `StrategySpec` for each agent
- Extends the payoff matrix dimensions to accommodate new policies
- Initializes new matrix cells with placeholder values

Sources: [malib/scenarios/psro_scenario.py:177-178]()

### Retrieving Unevaluated Matchups

The `get_matchups_eval_needed` method returns a list of strategy spec dictionaries representing policy combinations that have not been evaluated:

```python
eval_matchups = payoff_manager.get_matchups_eval_needed(
    specs_template=strategy_specs
)
```

Each matchup is a dictionary mapping agent IDs to `StrategySpec` objects with specific policies selected.

Sources: [malib/scenarios/psro_scenario.py:181-183]()

### Updating Payoff Values

After simulation, the payoff matrix is updated with empirical returns:

```python
eval_data_tups = simulate(rollout_manager, strategy_specs_list=eval_matchups)
payoff_manager.update_payoff(eval_data_tups)
```

Each `eval_data_tups` element is a tuple of `(strategy_spec_dict, evaluation_results)`, where `evaluation_results` contains returns for each agent.

Sources: [malib/scenarios/psro_scenario.py:185-186]()

---

## Policy Evaluation and Simulation

The `simulate` function orchestrates policy evaluation across multiple matchups.

### Simulation Function

```python
def simulate(
    rollout_manager: RolloutWorkerManager,
    strategy_specs_list: List[Dict[str, StrategySpec]],
) -> List[Tuple[Dict, Dict]]:
    """Run simulations for a list of strategy spec dict. One for each policy combination.
    
    Args:
        rollout_manager: Rollout manager instance.
        strategy_specs_list: A list of strategy spec dicts.
        
    Returns:
        List of tuples (strategy_spec_dict, evaluation_results).
    """
    rollout_manager.simulate(strategy_specs_list)
    ordered_results = rollout_manager.wait()
    return list(zip(strategy_specs_list, ordered_results))
```

Sources: [malib/scenarios/psro_scenario.py:99-115]()

### Policy Action Computation

During rollout, the `RayInferenceWorkerSet` computes actions for policies. The inference server:

1. **Updates policies** from the `ParameterServer`
2. **Samples policy IDs** from the `StrategySpec` probability distribution
3. **Computes actions** using the policy's `compute_action` method
4. **Returns dataframes** with actions, logits, and state values

```python
def compute_action(
    self, dataframes: List[DataFrame], runtime_config: Dict[str, Any]
) -> List[DataFrame]:
    strategy_specs: Dict[AgentID, StrategySpec] = runtime_config["strategy_specs"]
    
    # Update policies from parameter server
    self._update_policies(
        runtime_config["strategy_specs"][self.runtime_agent_id],
        self.runtime_agent_id,
    )
    
    for dataframe in dataframes:
        spec = strategy_specs[agent_id]
        spec_policy_id = spec.sample()  # Sample from probability distribution
        policy_id = f"{spec.id}/{spec_policy_id}"
        policy: Policy = self.policies[policy_id]
        
        # Pull latest weights from parameter server
        info = ray.get(
            self.parameter_server.get_weights.remote(
                spec_id=spec.id,
                spec_policy_id=spec_policy_id,
            )
        )
        if info["weights"] is not None:
            self.policies[policy_id].load_state_dict(info["weights"])
        
        # Compute action
        action, logits, dist, rnn_state = policy.compute_action(
            observation=observation, **kwargs
        )
```

Sources: [malib/rollout/inference/ray/server.py:95-177]()

---

## Equilibrium Computation

After updating the payoff matrix, the `PayoffManager` computes a new equilibrium (meta-strategy) over the policy population.

### Equilibrium Computation Call

```python
equilibrium = payoff_manager.compute_equilibrium(strategy_specs)
```

The returned `equilibrium` is a dictionary mapping agent IDs to probability distributions over their policies:

```python
equilibrium = {
    "player_0": {"policy-0": 0.3, "policy-1": 0.5, "policy-2": 0.2},
    "player_1": {"policy-0": 0.6, "policy-1": 0.4},
}
```

Sources: [malib/scenarios/psro_scenario.py:189-190]()

### Meta-Solver Types

The `solve_method` parameter determines the equilibrium computation algorithm:

| Solver | Description | Use Case |
|--------|-------------|----------|
| `fictitious_play` | Empirical distribution of best responses | Two-player zero-sum games |
| `alpharank` | Alpha-rank algorithm for general games | Multi-player, general-sum games |

The equilibrium is stored in the `StrategySpec` objects as a probability list:

```python
if "prob_list" in self.meta_data:
    assert len(policy_ids) == len(self.meta_data["prob_list"])
    assert np.isclose(sum(self.meta_data["prob_list"]), 1.0)
```

Sources: [malib/common/strategy_spec.py:46-48]()

---

## Best Response Training

Best-response policies are trained against the current equilibrium meta-strategy using the standard MARL training pipeline.

### Training Process

```python
# Set equilibrium as sampling distribution
scenario.prob_list_each = equilibrium

# Run best response training
info = marl_execution_plan(
    experiment_tag, scenario, recall_resource=False, verbose=False
)

# Retrieve trained strategy specs
strategy_specs: Dict[str, StrategySpec] = info["strategy_specs"]
```

The `marl_execution_plan` function:
1. Initializes training agents with the equilibrium distribution
2. Runs the training loop (rollout + optimization)
3. Returns updated `StrategySpec` objects with new policy IDs

Sources: [malib/scenarios/psro_scenario.py:169-177]()

### Strategy Spec Probability Updates

After computing a new equilibrium, the probability lists in `StrategySpec` objects are updated:

```python
def update_prob_list(self, policy_probs: Dict[PolicyID, float]):
    """Update prob list with given policy probs dict. Partial assignment is allowed."""
    if "prob_list" not in self.meta_data:
        self.meta_data["prob_list"] = [0.0] * len(self.policy_ids)
    
    for pid, prob in policy_probs.items():
        idx = self.policy_ids.index(pid)
        self.meta_data["prob_list"][idx] = prob
    assert np.isclose(sum(self.meta_data["prob_list"]), 1.0)
```

Sources: [malib/common/strategy_spec.py:94-110]()

---

## Exploitability Measurement

Exploitability measures how far the current equilibrium is from a true Nash equilibrium by computing the expected gain from best-response deviations.

### Exploitability Computation

```python
# Collect all policies from parameter server
populations = defaultdict(dict)
for agent, strategy_spec in strategy_specs.items():
    for spec_policy_id in strategy_spec.policy_ids:
        policy = strategy_spec.gen_policy()
        info = ray.get(
            scenario.parameter_server.get_weights.remote(
                spec_id=strategy_spec.id,
                spec_policy_id=spec_policy_id,
            )
        )
        policy.load_state_dict(info["weights"])
        populations[agent][spec_policy_id] = policy

populations = dict(populations)
nash_conv = measure_exploitability(
    scenario.env_desc["config"]["env_id"], populations, equilibrium
)
```

The `measure_exploitability` function:
- Loads all policy weights from the `ParameterServer`
- Computes the nash_conv metric (exploitability)
- Returns a result object with exploitability statistics

Sources: [malib/scenarios/psro_scenario.py:193-210]()

### Nash Convergence Metric

The `nash_conv` metric quantifies exploitability:

```python
Logger.info(f"\tnash_conv: {nash_conv.nash_conv}")
```

Lower values indicate the equilibrium is closer to a true Nash equilibrium. The PSRO algorithm terminates when exploitability falls below a threshold or the maximum iterations are reached.

Sources: [malib/scenarios/psro_scenario.py:210]()

---

## Stopping Conditions

PSRO uses a two-level stopping condition system:

### Global Stopping Conditions

Control the PSRO outer loop (equilibrium iteration):

```python
global_stopping_conditions = {"max_iteration": 50}
stopper = get_stopper(scenario.global_stopping_conditions)

while True:
    # PSRO iteration
    if stopper.should_stop(None):
        break
```

Sources: [malib/scenarios/psro_scenario.py:157-214]()

### Inner Stopping Conditions

Control the training and rollout phases within each PSRO iteration:

```python
stopping_conditions = {
    "training": {"max_iteration": int(1e4)},
    "rollout": {"max_iteration": 100},
}
```

- `"training"`: Maximum training iterations for best-response policies
- `"rollout"`: Maximum rollout iterations for policy evaluation

Sources: [examples/run_psro.py:96-99]()

---

## PSRO Initialization Flow

```mermaid
graph TB
    USER["User Code:<br/>run_psro.py"]
    SCENARIO["PSROScenario(...)"]
    RUNNER["run(scenario)"]
    EXEC["execution_plan()"]
    
    subgraph "Manager Initialization"
        TM["TrainingManager"]
        RM["RolloutWorkerManager"]
        PM["PayoffManager"]
    end
    
    subgraph "Initial State"
        EQUIL["equilibrium = {<br/>  agent: {policy-0: 1.0}<br/>}"]
        STOPPER["stopper = get_stopper()"]
    end
    
    USER --> SCENARIO
    SCENARIO --> RUNNER
    RUNNER --> EXEC
    EXEC --> TM
    EXEC --> RM
    EXEC --> PM
    EXEC --> EQUIL
    EXEC --> STOPPER
```

Sources: [examples/run_psro.py:36-102](), [malib/scenarios/psro_scenario.py:118-165]()

---

## Complete PSRO Iteration Breakdown

Each PSRO iteration consists of the following steps:

| Step | Component | Action | Output |
|------|-----------|--------|--------|
| 1 | `TrainingManager` | Train best responses against equilibrium | Updated `StrategySpec` with new policies |
| 2 | `PayoffManager` | Expand payoff matrix with new policies | Extended matrix dimensions |
| 3 | `PayoffManager` | Get unevaluated policy matchups | List of strategy spec dictionaries |
| 4 | `RolloutWorkerManager` | Simulate unevaluated matchups | Evaluation results (returns) |
| 5 | `PayoffManager` | Update payoff matrix with results | Filled matrix cells |
| 6 | `PayoffManager` | Compute equilibrium (meta-strategy) | Probability distribution over policies |
| 7 | `measure_exploitability` | Measure nash_conv | Exploitability metric |
| 8 | `stopper` | Check global stopping condition | Continue or terminate |

Sources: [malib/scenarios/psro_scenario.py:166-214]()

---

## Integration with ParameterServer

PSRO relies heavily on the `ParameterServer` for distributed policy weight management:

### Weight Storage and Retrieval

```python
# Store weights during training
parameter_server.set_weights(
    spec_id=strategy_spec.id,
    spec_policy_id=policy_id,
    weights=policy.state_dict()
)

# Retrieve weights for evaluation
info = ray.get(
    parameter_server.get_weights.remote(
        spec_id=spec.id,
        spec_policy_id=spec_policy_id,
    )
)
policy.load_state_dict(info["weights"])
```

The `ParameterServer` enables:
- **Centralized storage** of all policy populations
- **Concurrent access** from training and inference workers
- **Version control** through `(spec_id, spec_policy_id)` keys

Sources: [malib/scenarios/psro_scenario.py:197-203](), [malib/rollout/inference/ray/server.py:135-142]()

---

## Summary

The PSRO algorithm in MALib implements a sophisticated population-based MARL approach through:

- **`PSROScenario`**: Orchestrates the iterative PSRO process
- **`PayoffManager`**: Maintains payoff matrices and computes equilibria
- **`TrainingManager`**: Trains best-response policies against equilibrium
- **`RolloutWorkerManager`**: Evaluates policy matchups through simulation
- **`StrategySpec`**: Manages policy populations and sampling distributions
- **`ParameterServer`**: Provides centralized policy weight storage

The algorithm iterates between training, evaluation, and equilibrium computation until convergence, producing a population of policies that approximate a Nash equilibrium.

Sources: [malib/scenarios/psro_scenario.py:1-215](), [examples/run_psro.py:1-103]()

---

# Page: Environment Integration

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/imgs/multi_round_nmdp_render.png](docs/imgs/multi_round_nmdp_render.png)
- [docs/source/api/malib.rollout.envs.rst](docs/source/api/malib.rollout.envs.rst)
- [docs/source/environments.rst](docs/source/environments.rst)

</details>



## Purpose and Scope

This document describes MALib's environment abstraction layer and integration architecture. It covers the unified environment interface, parallel execution through vectorization, and integration with supported RL environments including OpenAI Gym, OpenSpiel, PettingZoo, SMAC, and Google Research Football. 

For information about the rollout system that uses these environments, see [Training Infrastructure](#3). For algorithm-specific details, see [Algorithm Library](#5).

## Overview

MALib provides a unified environment abstraction that enables seamless integration with multiple RL environment libraries. The system supports both turn-based and simultaneous-move environments, single-agent and multi-agent scenarios, and offers automatic vectorization for parallel data collection.

```mermaid
graph TB
    subgraph "Environment Layer"
        EnvInterface["Environment<br/>(Base Interface)"]
        VectorEnv["VectorEnv<br/>(Parallel Execution)"]
    end
    
    subgraph "Environment Implementations"
        MDPEnv["MDPEnvironment<br/>malib.rollout.envs.mdp"]
        GymEnv["GymEnv<br/>malib.rollout.envs.gym"]
        OpenSpielEnv["OpenSpielEnv<br/>malib.rollout.envs.open_spiel"]
        PettingZooEnv["PettingZooEnv<br/>malib.rollout.envs.pettingzoo"]
        SC2Env["SC2Env<br/>malib.rollout.envs.sc2"]
        GRFootballEnv["GRFootballEnv<br/>malib.rollout.envs.gr_football"]
    end
    
    subgraph "External Libraries"
        ExtGym["OpenAI Gym 0.23.0"]
        ExtOpenSpiel["OpenSpiel 1.0.2+"]
        ExtPZ["PettingZoo<br/>SuperSuit 3.3.1"]
        ExtSMAC["SMAC"]
        ExtGRF["Google Research Football"]
    end
    
    subgraph "Rollout System"
        RolloutWorkerMgr["RolloutWorkerManager"]
        RolloutWorker["RolloutWorker"]
        InferenceWorker["InferenceWorkerSet"]
    end
    
    EnvInterface --> MDPEnv
    EnvInterface --> GymEnv
    EnvInterface --> OpenSpielEnv
    EnvInterface --> PettingZooEnv
    EnvInterface --> SC2Env
    EnvInterface --> GRFootballEnv
    
    GymEnv --> ExtGym
    OpenSpielEnv --> ExtOpenSpiel
    PettingZooEnv --> ExtPZ
    SC2Env --> ExtSMAC
    GRFootballEnv --> ExtGRF
    
    VectorEnv --> EnvInterface
    RolloutWorkerMgr --> RolloutWorker
    RolloutWorker --> VectorEnv
    RolloutWorker --> InferenceWorker
```

**Sources:** [docs/source/environments.rst:1-226](), [docs/source/api/malib.rollout.envs.rst:1-40](), [README.md:29-40]()

## Environment Interface

### Base Environment Class

The `Environment` base class defines the unified API that all environment implementations must follow. It uses dictionary-based interfaces where keys are agent IDs, enabling multi-agent support.

```mermaid
graph LR
    subgraph "Environment Interface"
        Props["Properties"]
        Methods["Methods"]
    end
    
    subgraph "Properties"
        PossibleAgents["possible_agents<br/>List[AgentID]"]
        ObsSpaces["observation_spaces<br/>Dict[AgentID, Space]"]
        ActSpaces["action_spaces<br/>Dict[AgentID, Space]"]
    end
    
    subgraph "Core Methods"
        Reset["reset()<br/>→ (state, observations)"]
        Step["step(actions)<br/>→ (state, obs, rewards, dones, info)"]
        TimeStep["time_step(actions)<br/>→ implementation-specific"]
    end
    
    subgraph "Utility Methods"
        EnvDone["env_done_check(dones)<br/>→ bool"]
        RecordInfo["record_episode_info_step()"]
        Seed["seed(seed)"]
    end
    
    Props --> PossibleAgents
    Props --> ObsSpaces
    Props --> ActSpaces
    
    Methods --> Reset
    Methods --> Step
    Methods --> TimeStep
    Methods --> EnvDone
    Methods --> RecordInfo
    Methods --> Seed
    
    Step --> TimeStep
    Step --> EnvDone
    Step --> RecordInfo
```

**Sources:** [docs/source/environments.rst:154-199]()

### Key Interface Components

| Component | Type | Description |
|-----------|------|-------------|
| `possible_agents` | Property | Returns list of agent IDs in the environment |
| `observation_spaces` | Property | Dict mapping agent IDs to observation spaces |
| `action_spaces` | Property | Dict mapping agent IDs to action spaces |
| `step(actions)` | Method | Advances environment by one timestep |
| `reset()` | Method | Resets environment to initial state |
| `time_step(actions)` | Method | Core stepping logic (implementation-specific) |

The `step()` method in the base class wraps `time_step()` and performs automatic bookkeeping:

```mermaid
sequenceDiagram
    participant User
    participant Step as "Environment.step()"
    participant TimeStep as "time_step()"
    participant EnvDone as "env_done_check()"
    participant Record as "record_episode_info_step()"
    
    User->>Step: actions Dict[AgentID, Any]
    Step->>Step: Increment counter
    Step->>TimeStep: Forward actions
    TimeStep-->>Step: (state, obs, rewards, dones, info)
    Step->>EnvDone: Check dones dict
    EnvDone-->>Step: __all__ done flag
    Step->>Step: Update dones if episode ended
    Step->>Record: Record episode info
    Step-->>User: (state, obs, rewards, dones, info)
```

**Sources:** [docs/source/environments.rst:166-198]()

### Dictionary-Based Agent Interaction

All environment interactions use dictionaries with agent IDs as keys:

| Return Element | Type | Description |
|----------------|------|-------------|
| `state` | `Dict[AgentID, Any]` or `None` | Global state (if available) |
| `observations` | `Dict[AgentID, Any]` | Agent-specific observations |
| `rewards` | `Dict[AgentID, float]` | Per-agent rewards |
| `dones` | `Dict[AgentID, bool]` | Per-agent done flags (includes `__all__` key) |
| `info` | `Any` | Additional metadata |

**Sources:** [docs/source/environments.rst:169-188]()

## VectorEnv: Parallel Environment Execution

### Architecture

`VectorEnv` enables parallel execution of multiple environment instances, critical for efficient data collection in distributed training.

```mermaid
graph TB
    subgraph "VectorEnv Interface"
        VecEnv["VectorEnv"]
        Config["Configuration"]
    end
    
    subgraph "Configuration Parameters"
        NumEnv["num_env_per_thread<br/>Number of parallel envs"]
        UseSubproc["use_subproc_env<br/>Subprocess vs threading"]
        BatchMode["batch_mode<br/>time_step | episode"]
    end
    
    subgraph "Execution Modes"
        Threading["Threading Mode<br/>(use_subproc_env=False)"]
        Subprocess["Subprocess Mode<br/>(use_subproc_env=True)"]
    end
    
    subgraph "Environment Instances"
        Env1["Environment Instance 1"]
        Env2["Environment Instance 2"]
        EnvN["Environment Instance N"]
    end
    
    VecEnv --> Config
    Config --> NumEnv
    Config --> UseSubproc
    Config --> BatchMode
    
    VecEnv --> Threading
    VecEnv --> Subprocess
    
    Threading --> Env1
    Threading --> Env2
    Threading --> EnvN
    
    Subprocess --> Env1
    Subprocess --> Env2
    Subprocess --> EnvN
```

**Sources:** [docs/source/environments.rst:203-226](), [docs/source/api/malib.rollout.envs.rst:33-39]()

### Rollout Configuration

VectorEnv behavior is controlled through the `rollout_config` dictionary:

```python
rollout_config = {
    "fragment_length": 2000,          # Steps per thread
    "max_step": 200,                  # Max steps per episode
    "num_eval_episodes": 10,          # Episodes for evaluation
    "num_threads": 2,                 # Number of rollout threads
    "num_env_per_thread": 10,         # Parallel envs per thread
    "num_eval_threads": 1,            # Evaluation threads
    "use_subproc_env": False,         # Subprocess vs threading
    "batch_mode": "time_step",        # Batching strategy
    "postprocessor_types": ["defaults"],
    "eval_interval": 1,               # Evaluation frequency
    "inference_server": "ray",        # local | pipe | ray
}
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_env_per_thread` | `int` | Number of parallel environments per thread |
| `use_subproc_env` | `bool` | Use subprocesses (True) or threads (False) |
| `batch_mode` | `str` | Batching mode: `"time_step"` or `"episode"` |
| `num_threads` | `int` | Number of rollout worker threads |
| `inference_server` | `str` | Inference backend: `"ray"`, `"local"`, or `"pipe"` |

**Sources:** [docs/source/environments.rst:210-225]()

## Supported Environment Implementations

### Implementation Overview

| Environment | Module | External Library | Use Cases |
|------------|--------|------------------|-----------|
| MDPEnvironment | `malib.rollout.envs.mdp` | mdp | Simple testbeds, algorithm verification |
| GymEnv | `malib.rollout.envs.gym` | OpenAI Gym 0.23.0 | Single-agent RL, control tasks |
| OpenSpielEnv | `malib.rollout.envs.open_spiel` | OpenSpiel 1.0.2+ | Game theory, multi-agent games |
| PettingZooEnv | `malib.rollout.envs.pettingzoo` | PettingZoo, SuperSuit 3.3.1 | Multi-agent RL, Atari games |
| SC2Env | `malib.rollout.envs.sc2` | SMAC | StarCraft II multi-agent tasks |
| GRFootballEnv | `malib.rollout.envs.gr_football` | Google Research Football | Multi-agent football scenarios |

**Sources:** [README.md:29-40](), [docs/source/api/malib.rollout.envs.rst:9-20]()

### MDPEnvironment

Simple Markov Decision Process environments for rapid algorithm validation.

```mermaid
graph LR
    subgraph "MDPEnvironment"
        MDPEnv["MDPEnvironment"]
        EnvDescGen["env_desc_gen()"]
    end
    
    subgraph "Available Scenarios"
        OneRoundDMDP["one_round_dmdp<br/>One-round deterministic"]
        TwoRoundDMDP["two_round_dmdp<br/>Two-round deterministic"]
        OneRoundNMDP["one_round_nmdp<br/>One-round stochastic"]
        TwoRoundNMDP["two_round_nmdp<br/>Two-round stochastic"]
        MultiRoundNMDP["multi_round_nmdp<br/>Multi-round stochastic"]
    end
    
    MDPEnv --> OneRoundDMDP
    MDPEnv --> TwoRoundDMDP
    MDPEnv --> OneRoundNMDP
    MDPEnv --> TwoRoundNMDP
    MDPEnv --> MultiRoundNMDP
```

**Usage:**
```python
from malib.rollout.envs.mdp import MDPEnvironment, env_desc_gen

# Direct instantiation
env = MDPEnvironment(env_id="one_round_mdp")

# Get environment description
env_desc = env_desc_gen(env_id="one_round_mdp")
# Returns: {
#     "creator": MDPEnvironment,
#     "possible_agents": env.possible_agents,
#     "action_spaces": env.action_spaces,
#     "observation_spaces": env.observation_spaces,
#     "config": {'env_id': env_id},
# }
```

**Sources:** [docs/source/environments.rst:13-54]()

### GymEnv

Integration with OpenAI Gym for single-agent reinforcement learning.

```mermaid
graph LR
    subgraph "GymEnv Adapter"
        GymEnv["GymEnv"]
        EnvDescGen["env_desc_gen()"]
    end
    
    subgraph "OpenAI Gym"
        ClassicControl["Classic Control<br/>(CartPole, MountainCar)"]
        BoxTwoD["Box2D<br/>(LunarLander, BipedalWalker)"]
        MuJoCo["MuJoCo<br/>(Ant, HalfCheetah, Humanoid)"]
        Atari["Atari<br/>(Breakout, Pong, etc.)"]
    end
    
    GymEnv --> ClassicControl
    GymEnv --> BoxTwoD
    GymEnv --> MuJoCo
    GymEnv --> Atari
```

**Usage:**
```python
from malib.rollout.envs.gym import GymEnv, env_desc_gen

env = GymEnv(env_id="CartPole-v1", scenario_configs={})

env_desc = env_desc_gen(env_id="CartPole-v1", scenario_configs={})
# Returns environment description dictionary
```

**Sources:** [docs/source/environments.rst:57-79](), [README.md:34]()

### OpenSpielEnv

Integration with DeepMind OpenSpiel for game-theoretic research.

**Supported Game Types:**
- N-player games (single and multi-agent)
- Zero-sum, cooperative, and general-sum
- One-shot and sequential
- Turn-taking and simultaneous-move
- Perfect and imperfect information
- Grid worlds and social dilemmas

**Usage:**
```python
from malib.rollout.envs.open_spiel import OpenSpielEnv, env_desc_gen

env = OpenSpielEnv(env_id="goofspiel")

env_desc = env_desc_gen(env_id="goofspiel")
```

**Sources:** [docs/source/environments.rst:81-104](), [README.md:33]()

### PettingZooEnv

Integration with PettingZoo for multi-agent reinforcement learning.

```mermaid
graph TB
    subgraph "PettingZooEnv"
        PZEnv["PettingZooEnv"]
        SimMode["Simulation Modes"]
        ScenarioConfigs["scenario_configs_ref.py"]
    end
    
    subgraph "Simulation Modes"
        AECEnv["AECEnv<br/>parallel_simulate=False"]
        ParallelEnv["ParallelEnv<br/>parallel_simulate=True"]
    end
    
    subgraph "Environment Domains"
        Atari["Atari<br/>Multi-player Atari 2600"]
        Butterfly["Butterfly<br/>Cooperative graphical"]
        Classic["Classic<br/>Card & board games"]
        MPE["MPE<br/>Communication tasks"]
        SISL["SISL<br/>Cooperative tasks"]
    end
    
    PZEnv --> SimMode
    SimMode --> AECEnv
    SimMode --> ParallelEnv
    
    PZEnv --> ScenarioConfigs
    
    ScenarioConfigs --> Atari
    ScenarioConfigs --> Butterfly
    ScenarioConfigs --> Classic
    ScenarioConfigs --> MPE
    ScenarioConfigs --> SISL
```

**Environment ID Format:** `{domain_id}.{scenario_id}`

**Usage:**
```python
from malib.rollout.envs.pettingzoo import PettingZooEnv
from malib.rollout.envs.pettingzoo.scenario_configs_ref import SCENARIO_CONFIGS

for env_id, scenario_configs in SCENARIO_CONFIGS.items():
    env = PettingZooEnv(env_id=env_id, scenario_configs=scenario_configs)
    action_spaces = env.action_spaces
    
    _, observations = env.reset()
    done = False
    
    while not done:
        actions = {k: action_spaces[k].sample() for k in observations.keys()}
        _, observations, rewards, dones, infos = env.step(actions)
        done = dones["__all__"]
```

**Simulation Mode Configuration:**
- Set `parallel_simulate=True` in `scenario_configs` for `ParallelEnv` mode
- Set `parallel_simulate=False` in `scenario_configs` for `AECEnv` mode

**Sources:** [docs/source/environments.rst:105-141](), [README.md:37]()

### SC2Env and GRFootballEnv

**SC2Env** integrates with SMAC (StarCraft Multi-Agent Challenge) for cooperative multi-agent tasks in StarCraft II.

**GRFootballEnv** integrates with Google Research Football for multi-agent football scenarios.

**Sources:** [README.md:36](), [README.md:35](), [docs/source/api/malib.rollout.envs.rst:18](), [docs/source/api/malib.rollout.envs.rst:20]()

## Environment Description Generator

Each environment implementation provides an `env_desc_gen()` function that returns a standardized environment description dictionary.

```mermaid
graph LR
    subgraph "env_desc_gen Function"
        Input["env_id<br/>scenario_configs"]
        Function["env_desc_gen()"]
        Output["Environment Description Dict"]
    end
    
    subgraph "Description Dictionary Structure"
        Creator["creator: Environment class"]
        PossibleAgents["possible_agents: List[AgentID]"]
        ActionSpaces["action_spaces: Dict[AgentID, Space]"]
        ObsSpaces["observation_spaces: Dict[AgentID, Space]"]
        Config["config: Dict[str, Any]"]
    end
    
    Input --> Function
    Function --> Output
    Output --> Creator
    Output --> PossibleAgents
    Output --> ActionSpaces
    Output --> ObsSpaces
    Output --> Config
```

**Standard Structure:**
```python
{
    "creator": EnvironmentClass,
    "possible_agents": env.possible_agents,
    "action_spaces": env.action_spaces,
    "observation_spaces": env.observation_spaces,
    "config": configuration_dict,
}
```

**Sources:** [docs/source/environments.rst:24-33](), [docs/source/environments.rst:70-78](), [docs/source/environments.rst:95-103]()

## Integration with Rollout System

### Rollout Worker Integration

The rollout system uses environments through the `RolloutWorker` → `VectorEnv` → `Environment` hierarchy.

```mermaid
sequenceDiagram
    participant RolloutWorkerMgr as "RolloutWorkerManager"
    participant RolloutWorker as "RolloutWorker"
    participant VectorEnv as "VectorEnv"
    participant Env as "Environment Instances"
    participant InferenceWorker as "InferenceWorkerSet"
    participant Dataset as "OfflineDataset"
    
    RolloutWorkerMgr->>RolloutWorker: Initialize with env_desc
    RolloutWorker->>VectorEnv: Create vectorized envs
    VectorEnv->>Env: Instantiate N parallel envs
    
    loop Rollout Loop
        RolloutWorker->>Env: reset()
        Env-->>RolloutWorker: observations
        
        loop Until done
            RolloutWorker->>InferenceWorker: compute_actions(observations)
            InferenceWorker-->>RolloutWorker: actions
            RolloutWorker->>Env: step(actions)
            Env-->>RolloutWorker: (state, obs, rewards, dones, info)
            RolloutWorker->>RolloutWorker: Build trajectories
        end
        
        RolloutWorker->>Dataset: Store trajectories
    end
```

**Sources:** [docs/source/environments.rst:203-207]()

### Environment Wrappers

MALib supports wrapper functionality for environment augmentation.

**GroupWrapper:** Maps agent IDs to group IDs for hierarchical agent organization.

```mermaid
graph LR
    subgraph "Wrapper System"
        BaseEnv["Base Environment"]
        Wrapper["Wrapper"]
        GroupWrapper["GroupWrapper"]
    end
    
    subgraph "Wrapper Functions"
        IDMapping["Agent ID → Group ID mapping"]
        ObsTransform["Observation transformation"]
        ActionTransform["Action transformation"]
    end
    
    BaseEnv --> Wrapper
    Wrapper --> GroupWrapper
    
    GroupWrapper --> IDMapping
    GroupWrapper --> ObsTransform
    GroupWrapper --> ActionTransform
```

**Sources:** [docs/source/environments.rst:200-201]()

## Creating Custom Environments

### Required Implementations

To create a custom environment, implement the following interface:

| Component | Type | Required | Description |
|-----------|------|----------|-------------|
| `possible_agents` | Property | Yes | Return list of agent IDs |
| `observation_spaces` | Property | Yes | Return dict of observation spaces |
| `action_spaces` | Property | Yes | Return dict of action spaces |
| `time_step(actions)` | Method | Yes | Core stepping logic |
| `reset()` | Method | Inherited | Resets environment (can override) |
| `step(actions)` | Method | Inherited | Wraps `time_step()` (usually don't override) |

### Custom Environment Template

```mermaid
graph TB
    subgraph "Custom Environment Implementation"
        BaseClass["Environment<br/>(Base Class)"]
        CustomEnv["CustomEnvironment<br/>(Your Implementation)"]
    end
    
    subgraph "Required Properties"
        PropAgents["possible_agents<br/>@property"]
        PropObs["observation_spaces<br/>@property"]
        PropAct["action_spaces<br/>@property"]
    end
    
    subgraph "Required Methods"
        TimeStep["time_step(actions)<br/>Core logic implementation"]
    end
    
    subgraph "Optional Overrides"
        Reset["reset()<br/>Custom reset logic"]
        EnvDone["env_done_check(dones)<br/>Custom termination logic"]
    end
    
    BaseClass --> CustomEnv
    CustomEnv --> PropAgents
    CustomEnv --> PropObs
    CustomEnv --> PropAct
    CustomEnv --> TimeStep
    CustomEnv -.optional.-> Reset
    CustomEnv -.optional.-> EnvDone
```

**Key Implementation Points:**

1. **Agent Dictionary Interface:** All inputs/outputs use `Dict[AgentID, value]` format
2. **Done Checking:** Include `"__all__"` key in dones dictionary
3. **State vs Observation:** Return state only if global state is available
4. **Episode Recording:** The base `step()` method automatically handles episode info recording

**Sources:** [docs/source/environments.rst:154-199]()

### Environment Registration Flow

```mermaid
graph LR
    subgraph "Custom Environment"
        Impl["CustomEnvironment<br/>Implementation"]
        DescGen["env_desc_gen()<br/>Description Generator"]
    end
    
    subgraph "Registration"
        EnvDesc["Environment Description"]
        Creator["creator field"]
        Metadata["Spaces + Config"]
    end
    
    subgraph "Usage in Scenario"
        ScenarioConfig["Scenario Config<br/>env_description field"]
        Runner["Runner"]
        RolloutMgr["RolloutWorkerManager"]
    end
    
    Impl --> DescGen
    DescGen --> EnvDesc
    EnvDesc --> Creator
    EnvDesc --> Metadata
    
    EnvDesc --> ScenarioConfig
    ScenarioConfig --> Runner
    Runner --> RolloutMgr
    RolloutMgr --> Creator
```

**Sources:** [docs/source/environments.rst:154-158]()

## Summary

MALib's environment integration layer provides:

1. **Unified Interface:** Dictionary-based API supporting single and multi-agent scenarios
2. **Automatic Vectorization:** Parallel environment execution via `VectorEnv`
3. **Multiple Backends:** Support for 6+ environment libraries through adapters
4. **Flexible Configuration:** Runtime configuration through `rollout_config` and `scenario_configs`
5. **Extensibility:** Clear interface for custom environment implementations

The environment layer abstracts over diverse external libraries while maintaining a consistent internal API, enabling algorithm implementations to work uniformly across all supported environments.

**Sources:** [docs/source/environments.rst:1-226](), [README.md:29-40](), [docs/source/api/malib.rollout.envs.rst:1-40]()

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/multi_round_nmdp_render.png](docs/imgs/multi_round_nmdp_render.png)
- [docs/source/api/malib.rollout.envs.rst](docs/source/api/malib.rollout.envs.rst)
- [docs/source/environments.rst](docs/source/environments.rst)

</details>



## Purpose and Scope

This document describes MALib's unified environment abstraction layer, which provides a standardized interface for interacting with reinforcement learning environments. The Environment Interface enables MALib to work seamlessly with diverse environment types—from simple MDPs to complex multi-agent scenarios—while maintaining a consistent API across the framework.

For information about specific environment implementations (Gym, PettingZoo, OpenSpiel, SMAC, etc.), see [Supported Environments](#4.2). For details on how environments are used during training, see [Training Infrastructure](#3).

**Sources:** [docs/source/environments.rst:1-226]()

## Core Design Philosophy

MALib's environment interface is built on two fundamental design principles:

1. **Unified Multi-Agent API**: All environments, whether single-agent or multi-agent, expose a dictionary-based interface using `AgentID` as keys. This design unifies turn-based and simultaneous-move environments under a single abstraction.

2. **Modular Abstraction**: The base `Environment` class defines a minimal contract that all implementations must satisfy, allowing the framework to treat different environment types uniformly.

**Sources:** [docs/source/environments.rst:6-7](), [malib/rollout/envs/env.py]()

## Environment Class Hierarchy

```mermaid
graph TB
    subgraph "malib.rollout.envs"
        ENV_BASE["Environment<br/>(Base Class)<br/>malib.rollout.envs.env"]
        
        subgraph "Concrete Implementations"
            MDP["MDPEnvironment<br/>malib.rollout.envs.mdp"]
            GYM["GymEnv<br/>malib.rollout.envs.gym"]
            OSPIEL["OpenSpielEnv<br/>malib.rollout.envs.open_spiel"]
            PZ["PettingZooEnv<br/>malib.rollout.envs.pettingzoo"]
            SC2["SC2Env<br/>malib.rollout.envs.sc2"]
            GFOOT["GRFootballEnv<br/>malib.rollout.envs.gr_football"]
        end
        
        VECTOR["VectorEnv<br/>Parallel Execution<br/>malib.rollout.envs.vector_env"]
    end
    
    ENV_BASE --> MDP
    ENV_BASE --> GYM
    ENV_BASE --> OSPIEL
    ENV_BASE --> PZ
    ENV_BASE --> SC2
    ENV_BASE --> GFOOT
    
    ENV_BASE -.wraps.-> VECTOR
    VECTOR -.vectorizes.-> MDP
    VECTOR -.vectorizes.-> GYM
    VECTOR -.vectorizes.-> OSPIEL
    VECTOR -.vectorizes.-> PZ
    VECTOR -.vectorizes.-> SC2
    VECTOR -.vectorizes.-> GFOOT
```

**Diagram: Environment Class Structure and Relationships**

The `Environment` base class defines the core interface that all environment implementations inherit from. `VectorEnv` wraps any environment to provide parallel execution capabilities.

**Sources:** [docs/source/api/malib.rollout.envs.rst:1-40](), [docs/source/environments.rst:155-160]()

## Multi-Agent Dictionary-Based API

MALib's environment interface uses dictionaries with `AgentID` keys for all interactions, enabling seamless support for both single-agent and multi-agent scenarios.

### Dictionary Structure

| Method | Input Type | Output Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | N/A | `Tuple[Dict[AgentID, Any], Dict[AgentID, Any]]` | Returns (state, observations) |
| `step(actions)` | `Dict[AgentID, Any]` | `Tuple[Dict[AgentID, Any], ...]` | Returns (state, obs, rewards, dones, info) |
| `observation_spaces` | N/A | `Dict[AgentID, gym.Space]` | Maps agents to observation spaces |
| `action_spaces` | N/A | `Dict[AgentID, gym.Space]` | Maps agents to action spaces |

### Step Method Signature

The `step` method follows a standardized signature that returns five components:

```python
def step(
    self, actions: Dict[AgentID, Any]
) -> Tuple[
    Dict[AgentID, Any],      # state
    Dict[AgentID, Any],      # observation
    Dict[AgentID, float],    # reward
    Dict[AgentID, bool],     # done
    Any,                     # info
]:
```

The `done` dictionary includes a special `"__all__"` key indicating episode termination:

```python
rets[3]["__all__"] = self.env_done_check(rets[3])
if rets[3]["__all__"]:
    rets[3] = {k: True for k in rets[3].keys()}
```

**Sources:** [docs/source/environments.rst:160-199]()

## Interaction Flow

```mermaid
sequenceDiagram
    participant RW as RolloutWorker
    participant ENV as Environment
    participant IMPL as Environment<br/>Implementation
    
    RW->>ENV: reset()
    ENV->>IMPL: Internal reset logic
    IMPL-->>ENV: state, obs dict
    ENV-->>RW: Dict[AgentID, state], Dict[AgentID, obs]
    
    loop Episode Steps
        RW->>ENV: step(Dict[AgentID, action])
        ENV->>ENV: cnt += 1
        ENV->>IMPL: time_step(actions)
        IMPL-->>ENV: state, obs, reward, done, info
        ENV->>ENV: rets[3]["__all__"] = env_done_check(rets[3])
        ENV->>ENV: record_episode_info_step(*rets)
        ENV-->>RW: state, obs, reward, done, info
        
        alt done["__all__"] == True
            RW->>RW: Episode complete
        end
    end
```

**Diagram: Environment Interaction Sequence**

The interaction flow shows how the `step` method wraps the implementation-specific `time_step` method and adds episode tracking logic.

**Sources:** [docs/source/environments.rst:166-199]()

## Required Properties and Methods

### Core Properties

Environment implementations must provide three essential properties:

| Property | Type | Description |
|----------|------|-------------|
| `possible_agents` | `List[AgentID]` | List of all agent IDs in the environment |
| `observation_spaces` | `Dict[AgentID, gym.Space]` | Observation space for each agent |
| `action_spaces` | `Dict[AgentID, gym.Space]` | Action space for each agent |

**Sources:** [docs/source/environments.rst:162-164]()

### Core Methods

#### `time_step(actions: Dict[AgentID, Any])`

The `time_step` method contains the main stepping logic and must be implemented by subclasses. The base `Environment.step` method wraps this to add episode tracking:

```python
def step(self, actions: Dict[AgentID, Any]) -> Tuple[...]:
    self.cnt += 1
    rets = list(self.time_step(actions))
    rets[3]["__all__"] = self.env_done_check(rets[3])
    if rets[3]["__all__"]:
        rets[3] = {k: True for k in rets[3].keys()}
    rets = tuple(rets)
    self.record_episode_info_step(*rets)
    return rets
```

**Sources:** [docs/source/environments.rst:165-199]()

## Environment Description Generation

MALib uses a standardized pattern for generating environment descriptions through `env_desc_gen` functions. These descriptions encapsulate all metadata needed to recreate an environment.

### Environment Description Structure

```python
env_desc = {
    "creator": EnvironmentClass,           # Constructor class
    "possible_agents": env.possible_agents, # Agent IDs
    "action_spaces": env.action_spaces,    # Action spaces dict
    "observation_spaces": env.observation_spaces, # Obs spaces dict
    "config": {"env_id": env_id, ...},     # Configuration dict
}
```

### Usage Example

```python
from malib.rollout.envs.mdp import env_desc_gen

# Generate environment description
env_desc = env_desc_gen(env_id="one_round_mdp")

# Later: recreate environment from description
env_class = env_desc["creator"]
env = env_class(**env_desc["config"])
```

**Sources:** [docs/source/environments.rst:22-33](), [docs/source/environments.rst:70-78](), [docs/source/environments.rst:95-103]()

## VectorEnv: Parallel Environment Execution

`VectorEnv` provides automatic vectorization for parallel execution of multiple environment instances. This is crucial for efficient data collection during rollouts.

```mermaid
graph TB
    subgraph "VectorEnv Wrapper"
        VE["VectorEnv<br/>malib.rollout.envs.vector_env"]
        
        subgraph "Environment Instances"
            E1["Env Instance 1"]
            E2["Env Instance 2"]
            E3["Env Instance 3"]
            EN["Env Instance N"]
        end
    end
    
    RW["RolloutWorker"] -->|"step(actions_batch)"| VE
    VE -->|"distribute actions"| E1
    VE -->|"distribute actions"| E2
    VE -->|"distribute actions"| E3
    VE -->|"distribute actions"| EN
    
    E1 -->|"obs, reward, done"| VE
    E2 -->|"obs, reward, done"| VE
    E3 -->|"obs, reward, done"| VE
    EN -->|"obs, reward, done"| VE
    
    VE -->|"batched results"| RW
```

**Diagram: VectorEnv Parallel Execution Architecture**

### Configuration

Vectorization is configured through the `rollout_config` dictionary:

| Parameter | Description |
|-----------|-------------|
| `num_threads` | Number of parallel threads |
| `num_env_per_thread` | Number of environment instances per thread |
| `use_subproc_env` | Whether to use subprocess-based environments |

```python
rollout_config = {
    "fragment_length": 2000,
    "max_step": 200,
    "num_threads": 2,
    "num_env_per_thread": 10,  # 20 total environments
    "use_subproc_env": False,
    "batch_mode": "time_step",
    # ...
}
```

**Sources:** [docs/source/environments.rst:203-226](), [malib/rollout/envs/vector_env.py]()

## Custom Environment Implementation

To implement a custom environment, you must subclass `Environment` and implement the required interfaces.

### Minimal Implementation Template

```mermaid
graph LR
    subgraph "Required Implementations"
        PA["possible_agents<br/>(property)"]
        OS["observation_spaces<br/>(property)"]
        AS["action_spaces<br/>(property)"]
        TS["time_step(actions)<br/>(method)"]
    end
    
    subgraph "Inherited from Base"
        STEP["step(actions)<br/>(method)"]
        RESET["reset()<br/>(method)"]
        RECORD["record_episode_info_step<br/>(method)"]
        CHECK["env_done_check<br/>(method)"]
    end
    
    CUSTOM["CustomEnvironment"] --> PA
    CUSTOM --> OS
    CUSTOM --> AS
    CUSTOM --> TS
    
    CUSTOM -.inherits.-> STEP
    CUSTOM -.inherits.-> RESET
    CUSTOM -.inherits.-> RECORD
    CUSTOM -.inherits.-> CHECK
    
    STEP -.uses.-> TS
    STEP -.uses.-> CHECK
    STEP -.uses.-> RECORD
```

**Diagram: Custom Environment Implementation Requirements**

### Required Interface Implementation

```python
class CustomEnvironment(Environment):
    @property
    def possible_agents(self) -> List[AgentID]:
        """Return list of agent IDs."""
        # Implementation required
        
    @property
    def observation_spaces(self) -> Dict[AgentID, gym.Space]:
        """Return dict of observation spaces."""
        # Implementation required
        
    @property
    def action_spaces(self) -> Dict[AgentID, gym.Space]:
        """Return dict of action spaces."""
        # Implementation required
        
    def time_step(
        self, actions: Dict[AgentID, Any]
    ) -> Tuple[
        Dict[AgentID, Any],  # state
        Dict[AgentID, Any],  # observation
        Dict[AgentID, float],  # reward
        Dict[AgentID, bool],  # done
        Any,  # info
    ]:
        """Main stepping logic. Must be implemented."""
        # Implementation required
```

The base `Environment.step` method automatically handles:
- Episode step counting (`self.cnt += 1`)
- Global done flag checking (`rets[3]["__all__"]`)
- Episode information recording (`record_episode_info_step`)

**Sources:** [docs/source/environments.rst:157-199]()

## Wrapper Support

MALib supports environment wrappers for modifying environment behavior without changing the underlying implementation.

### GroupWrapper

The `GroupWrapper` enables mapping agent IDs to group IDs, which is useful for scenarios with agent grouping:

```python
from malib.rollout.envs.wrappers import GroupWrapper

# Wrap environment to group agents
wrapped_env = GroupWrapper(env, group_mapping={
    "agent_0": "group_1",
    "agent_1": "group_1",
    "agent_2": "group_2",
})
```

**Sources:** [docs/source/environments.rst:201-202]()

## Integration with Rollout System

The environment interface integrates with MALib's rollout system through the `RolloutWorkerManager` and `RolloutWorker` classes.

```mermaid
graph TB
    subgraph "Rollout System"
        RWM["RolloutWorkerManager"]
        RW["RolloutWorker"]
        IWS["InferenceWorkerSet"]
    end
    
    subgraph "Environment Layer"
        VE["VectorEnv"]
        ENV["Environment<br/>Implementation"]
    end
    
    subgraph "Backend"
        ODS["OfflineDataset<br/>(Ray Actor)"]
        PS["ParameterServer<br/>(Ray Actor)"]
    end
    
    RWM -->|"creates"| RW
    RW -->|"interacts with"| VE
    RW -->|"uses for inference"| IWS
    VE -->|"wraps"| ENV
    
    RW -->|"stores trajectories"| ODS
    IWS <-->|"fetches weights"| PS
    
    ENV -.provides.-> OBS["observations<br/>Dict[AgentID, obs]"]
    RW -->|"converts to"| ACTIONS["actions<br/>Dict[AgentID, action]"]
    ACTIONS -->|"step(actions)"| ENV
```

**Diagram: Environment Integration with Rollout System**

### Rollout Worker Usage Pattern

1. **Initialization**: `RolloutWorker` creates a `VectorEnv` instance wrapping the target environment
2. **Episode Reset**: Worker calls `env.reset()` to get initial observations
3. **Step Loop**: Worker queries `InferenceWorkerSet` for actions, then calls `env.step(actions)`
4. **Data Collection**: Trajectories are stored in `OfflineDataset` for training
5. **Episode Termination**: Loop continues until `done["__all__"] == True`

**Sources:** [docs/source/environments.rst:203-226](), Diagram 1 (Overall Framework), Diagram 5 (Environment Integration System)

## Environment Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: Environment instantiated
    Created --> Reset: reset() called
    Reset --> Ready: Returns (state, obs)
    Ready --> Stepping: step(actions) called
    Stepping --> Ready: done["__all__"] == False
    Stepping --> Done: done["__all__"] == True
    Done --> Reset: reset() called
    Done --> [*]: Environment destroyed
    
    note right of Stepping
        Increments step counter
        Checks global done flag
        Records episode info
    end note
```

**Diagram: Environment State Lifecycle**

Each environment instance follows this lifecycle, with episode information automatically tracked by the base `Environment.step` method.

**Sources:** [docs/source/environments.rst:166-199]()

## Key Implementation Files

| File Path | Purpose |
|-----------|---------|
| `malib/rollout/envs/env.py` | Base `Environment` class definition |
| `malib/rollout/envs/vector_env.py` | `VectorEnv` parallel wrapper |
| `malib/rollout/envs/mdp/` | Simple MDP environment implementation |
| `malib/rollout/envs/gym/` | OpenAI Gym integration |
| `malib/rollout/envs/open_spiel/` | OpenSpiel integration |
| `malib/rollout/envs/pettingzoo/` | PettingZoo integration |
| `malib/rollout/envs/sc2/` | StarCraft II integration |
| `malib/rollout/envs/gr_football/` | Google Research Football integration |

**Sources:** [docs/source/api/malib.rollout.envs.rst:1-40]()

---

# Page: Supported Environments

# Supported Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/imgs/multi_round_nmdp_render.png](docs/imgs/multi_round_nmdp_render.png)
- [docs/source/api/malib.rollout.envs.rst](docs/source/api/malib.rollout.envs.rst)
- [docs/source/environments.rst](docs/source/environments.rst)
- [setup.py](setup.py)

</details>



This page catalogs the concrete environment integrations available in MALib. Each integration provides a wrapper that adapts an external environment library to MALib's unified `Environment` interface. For details on the abstract environment interface and how to implement custom environments, see [Environment Interface](#4.1).

MALib supports six categories of environments spanning single-agent RL, multi-agent coordination, competitive games, and game-theoretic scenarios. The integrations are located in [malib/rollout/envs/]() with each environment type in its own subpackage.

---

## Environment Integration Overview

The following table summarizes the supported environment types:

| Environment | Package | External Library | Use Case | Status |
|------------|---------|------------------|----------|---------|
| MDP | `malib.rollout.envs.mdp` | blackhc.mdp | Simple test MDPs | ✅ Supported |
| Gym | `malib.rollout.envs.gym` | gym==0.23.0 | Single-agent RL | ✅ Supported |
| OpenSpiel | `malib.rollout.envs.open_spiel` | open_spiel>=1.0.2 | Game theory research | ✅ Supported |
| PettingZoo | `malib.rollout.envs.pettingzoo` | pettingzoo | Multi-agent RL | ✅ Supported |
| SMAC | `malib.rollout.envs.sc2` | pysc2, smac | StarCraft II MARL | ✅ Supported |
| Google Research Football | `malib.rollout.envs.gr_football` | gfootball | Football simulation | ✅ Supported |

**Sources:** [README.md:29-40](), [docs/source/api/malib.rollout.envs.rst:10-20]()

---

## Environment Implementation Architecture

```mermaid
graph TB
    subgraph "Environment Wrappers"
        MDP["MDPEnvironment"]
        GYM["GymEnv"]
        OSPIEL["OpenSpielEnv"]
        PZ["PettingZooEnv"]
        SC2["SC2Env"]
        GRF["GRFootballEnv"]
    end
    
    subgraph "External Libraries"
        EXT_MDP["blackhc.mdp"]
        EXT_GYM["gym==0.23.0<br/>mujoco_py"]
        EXT_OS["open_spiel>=1.0.2"]
        EXT_PZ["pettingzoo<br/>supersuit==3.3.1<br/>multi-agent-ale-py"]
        EXT_SMAC["pysc2<br/>smac"]
        EXT_GFOOT["gfootball"]
    end
    
    subgraph "MALib Environment API"
        ENV_IF["Environment<br/>Base Class"]
        VEC["VectorEnv<br/>Parallelization"]
    end
    
    ENV_IF --> MDP
    ENV_IF --> GYM
    ENV_IF --> OSPIEL
    ENV_IF --> PZ
    ENV_IF --> SC2
    ENV_IF --> GRF
    
    MDP --> EXT_MDP
    GYM --> EXT_GYM
    OSPIEL --> EXT_OS
    PZ --> EXT_PZ
    SC2 --> EXT_SMAC
    GRF --> EXT_GFOOT
    
    VEC -.parallelizes.-> MDP
    VEC -.parallelizes.-> GYM
    VEC -.parallelizes.-> OSPIEL
    VEC -.parallelizes.-> PZ
    VEC -.parallelizes.-> SC2
    VEC -.parallelizes.-> GRF
```

**Sources:** [docs/source/api/malib.rollout.envs.rst:1-40](), [setup.py:41-67]()

---

## MDP Environments

The MDP environment provides simple, configurable Markov Decision Processes for algorithm validation and testing. It is implemented using the `blackhc.mdp` library.

### Implementation

- **Module:** [malib/rollout/envs/mdp/]()
- **Class:** `MDPEnvironment`
- **Function:** `env_desc_gen(env_id)` - Returns environment description dictionary

### Available Scenarios

| Scenario ID | Description | Deterministic | Rounds |
|------------|-------------|---------------|--------|
| `one_round_dmdp` | Single-round deterministic MDP | Yes | 1 |
| `two_round_dmdp` | Two-round deterministic MDP | Yes | 2 |
| `one_round_nmdp` | Single-round stochastic MDP | No | 1 |
| `two_round_nmdp` | Two-round stochastic MDP | No | 2 |
| `multi_round_nmdp` | Multi-round stochastic MDP | No | Multiple |

### Usage Pattern

```python
from malib.rollout.envs.mdp import MDPEnvironment, env_desc_gen

# Direct instantiation
env = MDPEnvironment(env_id="one_round_mdp")

# Get environment description
env_desc = env_desc_gen(env_id="one_round_mdp")
# Returns: {
#     "creator": MDPEnvironment,
#     "possible_agents": [...],
#     "action_spaces": {...},
#     "observation_spaces": {...},
#     "config": {'env_id': env_id}
# }
```

**Sources:** [docs/source/environments.rst:13-54]()

---

## Gym Environments

Gym integration supports single-agent reinforcement learning environments from OpenAI Gym (version 0.23.0), including classic control, Atari, and MuJoCo physics environments.

### Implementation

- **Module:** [malib/rollout/envs/gym/]()
- **Class:** `GymEnv`
- **Function:** `env_desc_gen(env_id, scenario_configs)`

### Supported Environment Types

- **Classic Control:** CartPole, MountainCar, Acrobot, Pendulum
- **Box2D:** LunarLander, BipedalWalker, CarRacing
- **MuJoCo:** Requires `mujoco_py` installation (Ant, HalfCheetah, Hopper, etc.)
- **Atari:** Requires `gym[atari]` or AutoROM installation

### Configuration

The Gym wrapper adapts single-agent environments to MALib's multi-agent interface by wrapping the agent in a dictionary with key `"agent"`.

```python
from malib.rollout.envs.gym import GymEnv, env_desc_gen

env = GymEnv(env_id="CartPole-v1", scenario_configs={})

env_desc = env_desc_gen(env_id="CartPole-v1", scenario_configs={})
# Returns environment description with wrapped agent spaces
```

**Sources:** [docs/source/environments.rst:57-78](), [setup.py:62]()

---

## OpenSpiel Environments

OpenSpiel provides environments for game-theoretic research, supporting both turn-based and simultaneous-move games with perfect or imperfect information.

### Implementation

- **Module:** [malib/rollout/envs/open_spiel/]()
- **Class:** `OpenSpielEnv`
- **Minimum Version:** open_spiel>=1.0.2

### Game Categories

```mermaid
graph LR
    subgraph "OpenSpiel Game Types"
        PERFECT["Perfect Information<br/>Chess, Go, Tic-Tac-Toe"]
        IMPERFECT["Imperfect Information<br/>Poker, Bridge"]
        SIMULTANEOUS["Simultaneous Move<br/>Rock-Paper-Scissors"]
        TURN["Turn-Based<br/>Kuhn Poker, Leduc Poker"]
    end
    
    OSPIEL["OpenSpielEnv"] --> PERFECT
    OSPIEL --> IMPERFECT
    OSPIEL --> SIMULTANEOUS
    OSPIEL --> TURN
```

### Popular Games

| Game ID | Type | Players | Information | Use Case |
|---------|------|---------|-------------|----------|
| `kuhn_poker` | Sequential | 2 | Imperfect | PSRO, CFR |
| `leduc_poker` | Sequential | 2 | Imperfect | Nash equilibrium |
| `goofspiel` | Simultaneous | 2+ | Perfect | Coordination |
| `tic_tac_toe` | Sequential | 2 | Perfect | Simple games |
| `connect_four` | Sequential | 2 | Perfect | Search algorithms |

### Usage Pattern

```python
from malib.rollout.envs.open_spiel import OpenSpielEnv, env_desc_gen

env = OpenSpielEnv(env_id="kuhn_poker")

env_desc = env_desc_gen(env_id="goofspiel")
# Returns: {
#     "creator": OpenSpielEnv,
#     "possible_agents": [...],
#     "action_spaces": {...},
#     "observation_spaces": {...},
#     "config": {...}
# }
```

**Sources:** [docs/source/environments.rst:81-103](), [setup.py:52](), [README.md:33]()

---

## PettingZoo Environments

PettingZoo is a comprehensive multi-agent reinforcement learning library with environments spanning cooperative, competitive, and mixed-sum scenarios.

### Implementation

- **Module:** [malib/rollout/envs/pettingzoo/]()
- **Class:** `PettingZooEnv`
- **Configuration File:** [malib/rollout/envs/pettingzoo/scenario_configs_ref.py]()
- **Dependencies:** pettingzoo, supersuit==3.3.1, multi-agent-ale-py==0.1.11

### Environment Families

```mermaid
graph TB
    PZ["PettingZooEnv"]
    
    subgraph "Environment Families"
        ATARI["Atari<br/>Multi-player Atari 2600"]
        BUTTERFLY["Butterfly<br/>Cooperative graphics"]
        CLASSIC["Classic<br/>Card & board games"]
        MPE["MPE<br/>Particle environments"]
        SISL["SISL<br/>Cooperative tasks"]
    end
    
    PZ --> ATARI
    PZ --> BUTTERFLY
    PZ --> CLASSIC
    PZ --> MPE
    PZ --> SISL
    
    ATARI --> ATARI_EX["pong_v3, space_invaders_v2"]
    BUTTERFLY --> BUTTERFLY_EX["knights_archers_zombies_v10"]
    CLASSIC --> CLASSIC_EX["connect_four_v3, chess_v5"]
    MPE --> MPE_EX["simple_spread_v2, simple_tag_v2"]
    SISL --> SISL_EX["pursuit_v4, waterworld_v4"]
```

### Environment ID Format

PettingZoo environments use the format: `{domain}.{scenario}`, where:
- `domain` is one of: `atari`, `butterfly`, `classic`, `mpe`, `sisl`
- `scenario` is the specific game/task name

### Simulation Modes

PettingZoo supports two simulation APIs:

| Mode | Config Key | Description | Use Case |
|------|-----------|-------------|----------|
| **AECEnv** | `parallel_simulate=False` | Turn-based, agent-environment-cycle | Sequential games |
| **ParallelEnv** | `parallel_simulate=True` | Simultaneous actions from all agents | Parallel MARL |

### Usage Pattern

```python
from malib.rollout.envs.pettingzoo import PettingZooEnv
from malib.rollout.envs.pettingzoo.scenario_configs_ref import SCENARIO_CONFIGS

# Iterate through all supported scenarios
for env_id, scenario_configs in SCENARIO_CONFIGS.items():
    env = PettingZooEnv(env_id=env_id, scenario_configs=scenario_configs)
    action_spaces = env.action_spaces
    
    _, observations = env.reset()
    done = False
    
    while not done:
        actions = {k: action_spaces[k].sample() for k in observations.keys()}
        _, observations, rewards, dones, infos = env.step(actions)
        done = dones["__all__"]
```

### Additional Setup Requirements

- **Atari games:** Run `AutoROM` to install ROMs
- **Classic games:** Install `pettingzoo[classic]`
- **SISL environments:** Install `pettingzoo[sisl]`

**Sources:** [docs/source/environments.rst:105-141](), [setup.py:53-54](), [README.md:37]()

---

## SMAC: StarCraft II

SMAC (StarCraft Multi-Agent Challenge) provides cooperative multi-agent scenarios based on Blizzard's StarCraft II RTS game.

### Implementation

- **Module:** [malib/rollout/envs/sc2/]()
- **Class:** `SC2Env`
- **Dependencies:** pysc2, smac

### Scenario Types

SMAC scenarios are categorized by difficulty and unit composition:

| Category | Example Maps | Difficulty | Description |
|----------|-------------|------------|-------------|
| **Easy** | `2s3z`, `3m` | ★☆☆ | Small-scale micro |
| **Medium** | `5m_vs_6m`, `2s_vs_1sc` | ★★☆ | Asymmetric battles |
| **Hard** | `3s5z`, `MMM2` | ★★★ | Large-scale coordination |
| **Super Hard** | `corridor`, `6h_vs_8z` | ★★★★ | Extreme difficulty |

### Key Features

- **Decentralized Execution:** Agents control individual units
- **Centralized Training:** Access to global state during training
- **Partial Observability:** Each agent sees limited local observations
- **Episode Structure:** Fixed-length episodes with win/loss outcomes

**Sources:** [README.md:36](), [docs/source/environments.rst:143-146]()

---

## Google Research Football

Google Research Football (GRFootball) is an RL environment based on the open-source football game, supporting both single-agent and multi-agent scenarios.

### Implementation

- **Module:** [malib/rollout/envs/gr_football/]()
- **Class:** `GRFootballEnv`
- **External Library:** gfootball

### Environment Features

- **Scenarios:** Various football gameplay scenarios (11 vs 11, academy challenges)
- **Observations:** Pixel-based, SMM (Super Mini Map), or structured features
- **Actions:** Directional movement, passes, shots, tackles
- **Difficulty Levels:** From simple academy tasks to full 11v11 games

### Use Cases

- **Single-Agent:** Train individual football players
- **Multi-Agent:** Coordinate team strategies
- **Competitive:** Self-play and population-based training

**Sources:** [README.md:35](), [docs/source/environments.rst:148-151]()

---

## Environment Wrapper Structure

The following diagram shows how MALib's environment wrappers map to external libraries:

```mermaid
graph TB
    subgraph "malib.rollout.envs Package Structure"
        ENV_INIT["__init__.py<br/>env_desc_gen registry"]
        
        subgraph "mdp/"
            MDP_INIT["__init__.py"]
            MDP_ENV["env.py<br/>MDPEnvironment"]
        end
        
        subgraph "gym/"
            GYM_INIT["__init__.py"]
            GYM_ENV["env.py<br/>GymEnv"]
        end
        
        subgraph "open_spiel/"
            OS_INIT["__init__.py"]
            OS_ENV["env.py<br/>OpenSpielEnv"]
        end
        
        subgraph "pettingzoo/"
            PZ_INIT["__init__.py"]
            PZ_ENV["env.py<br/>PettingZooEnv"]
            PZ_CONFIG["scenario_configs_ref.py"]
        end
        
        subgraph "sc2/"
            SC2_INIT["__init__.py"]
            SC2_ENV["env.py<br/>SC2Env"]
        end
        
        subgraph "gr_football/"
            GRF_INIT["__init__.py"]
            GRF_ENV["env.py<br/>GRFootballEnv"]
        end
    end
    
    ENV_INIT --> MDP_INIT
    ENV_INIT --> GYM_INIT
    ENV_INIT --> OS_INIT
    ENV_INIT --> PZ_INIT
    ENV_INIT --> SC2_INIT
    ENV_INIT --> GRF_INIT
    
    MDP_INIT --> MDP_ENV
    GYM_INIT --> GYM_ENV
    OS_INIT --> OS_ENV
    PZ_INIT --> PZ_ENV
    PZ_INIT --> PZ_CONFIG
    SC2_INIT --> SC2_ENV
    GRF_INIT --> GRF_ENV
```

**Sources:** [docs/source/api/malib.rollout.envs.rst:1-40]()

---

## Environment Description Generation

All environment wrappers provide an `env_desc_gen` function that returns a standardized description dictionary:

```python
{
    "creator": EnvironmentClass,           # Constructor for the environment
    "possible_agents": List[AgentID],      # List of agent identifiers
    "action_spaces": Dict[AgentID, Space], # Action space per agent
    "observation_spaces": Dict[AgentID, Space], # Observation space per agent
    "config": Dict[str, Any]               # Environment-specific configuration
}
```

This description format is used throughout MALib for:
- Environment initialization in rollout workers
- Policy network architecture specification
- Agent configuration in scenarios

**Sources:** [docs/source/environments.rst:23-33](), [docs/source/environments.rst:70-78](), [docs/source/environments.rst:95-103]()

---

## Dependency Installation

### Core Dependencies

Installed via `install.sh` or `setup.py`:

```bash
pip install gym==0.23.0
pip install open_spiel>=1.0.2
pip install pettingzoo
pip install supersuit==3.3.1
```

### Optional Dependencies

- **MuJoCo Physics:** `mujoco_py` (requires MuJoCo license/binary)
- **Atari ROMs:** `AutoROM --accept-license` or `multi-agent-ale-py`
- **PettingZoo Extensions:** `pip install pettingzoo[classic]`, `pettingzoo[sisl]`
- **SMAC:** Follow SMAC installation guide (requires StarCraft II)
- **Google Research Football:** `pip install gfootball`

**Sources:** [setup.py:41-67](), [README.md:16-27]()

---

## Integration with Rollout System

```mermaid
graph LR
    subgraph "Rollout Pipeline"
        ROLLOUT_MGR["RolloutWorkerManager"]
        ROLLOUT_WORKER["RolloutWorker"]
        VEC_ENV["VectorEnv"]
    end
    
    subgraph "Environment Instances"
        ENV1["Environment Instance 1"]
        ENV2["Environment Instance 2"]
        ENVN["Environment Instance N"]
    end
    
    subgraph "Environment Types"
        MDP_E["MDPEnvironment"]
        GYM_E["GymEnv"]
        OS_E["OpenSpielEnv"]
        PZ_E["PettingZooEnv"]
        SC2_E["SC2Env"]
        GRF_E["GRFootballEnv"]
    end
    
    ROLLOUT_MGR --> ROLLOUT_WORKER
    ROLLOUT_WORKER --> VEC_ENV
    
    VEC_ENV --> ENV1
    VEC_ENV --> ENV2
    VEC_ENV --> ENVN
    
    ENV1 -.instance of.-> MDP_E
    ENV1 -.instance of.-> GYM_E
    ENV1 -.instance of.-> OS_E
    ENV1 -.instance of.-> PZ_E
    ENV1 -.instance of.-> SC2_E
    ENV1 -.instance of.-> GRF_E
```

The `VectorEnv` class ([malib/rollout/envs/vector_env.py]()) automatically parallelizes multiple instances of any supported environment type. Configuration is specified in `rollout_config`:

```python
rollout_config = {
    "num_threads": 2,              # Number of parallel rollout threads
    "num_env_per_thread": 10,      # Environments per thread
    "use_subproc_env": False,      # Use subprocess-based parallelization
}
```

**Sources:** [docs/source/environments.rst:203-225]()

---

## Summary

MALib's environment integration layer provides unified access to six major RL environment ecosystems:

1. **MDP** - Simple test environments for algorithm validation
2. **Gym** - Industry-standard single-agent RL benchmarks
3. **OpenSpiel** - Game-theoretic research environments
4. **PettingZoo** - Comprehensive multi-agent RL suite
5. **SMAC** - Cooperative StarCraft II micro-management
6. **Google Research Football** - Football simulation for RL research

All environments implement the same `Environment` interface (see [Environment Interface](#4.1)), enabling seamless switching between environments while using the same training algorithms and infrastructure. The modular design allows researchers to focus on algorithm development without environment-specific implementation details.

---

# Page: Algorithm Library

# Algorithm Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/imgs/architecture3.png](docs/imgs/architecture3.png)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.rl.rst](docs/source/api/malib.rl.rst)
- [docs/source/api/malib.rollout.envs.pettingzoo.rst](docs/source/api/malib.rollout.envs.pettingzoo.rst)
- [docs/source/api/malib.rollout.envs.sc2.rst](docs/source/api/malib.rollout.envs.sc2.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)
- [examples/run_gym.py](examples/run_gym.py)
- [malib/rl/common/policy.py](malib/rl/common/policy.py)

</details>



This page documents the algorithm library located in the `malib.rl` package, which provides a collection of reinforcement learning algorithms for both single-agent and multi-agent learning. The library includes value-based methods, policy gradient methods, actor-critic methods, and multi-agent specific algorithms.

For information about how these algorithms are integrated into training workflows, see [Training Infrastructure](#3). For details on how policies are managed and sampled during training, see [Strategy Specifications](#2.3). For algorithm-specific implementations, see [Value-Based Algorithms](#5.1), [Policy Gradient Algorithms](#5.2), and [Multi-Agent Algorithms](#5.3).

---

## Overview

The MALib algorithm library is organized around a modular architecture with two primary base classes: `Policy` and `Trainer`. All algorithms in the library inherit from these common abstractions, ensuring consistent interfaces across different learning methods. The library currently provides 11 different RL algorithms spanning multiple paradigms:

| Algorithm | Type | Full Name | Key Characteristics |
|-----------|------|-----------|---------------------|
| DQN | Value-Based | Deep Q-Network | Off-policy, discrete actions, experience replay |
| QMIX | Value-Based | Q-Mixing Network | Multi-agent value factorization |
| PG | Policy Gradient | Policy Gradient | On-policy, basic policy optimization |
| A2C | Policy Gradient | Advantage Actor-Critic | Synchronous advantage estimation |
| PPO | Policy Gradient | Proximal Policy Optimization | Clipped objective, stable updates |
| SAC | Actor-Critic | Soft Actor-Critic | Off-policy, maximum entropy, continuous actions |
| Discrete SAC | Actor-Critic | Discrete Soft Actor-Critic | SAC adapted for discrete action spaces |
| MADDPG | Actor-Critic | Multi-Agent DDPG | Centralized training, decentralized execution |
| COMA | Multi-Agent | Counterfactual Multi-Agent | Counterfactual baselines |
| MAPPO | Multi-Agent | Multi-Agent PPO | PPO with multi-agent coordination |
| Random | Utility | Random Policy | Baseline policy for testing |

Sources: [docs/source/api/malib.rl.rst:1-27](), [examples/run_gym.py:32-77]()

---

## Library Architecture

### Base Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes (malib.rl.common)"
        Policy["Policy<br/>(policy.py)"]
        Trainer["Trainer<br/>(trainer.py)"]
    end
    
    subgraph "Value-Based (malib.rl)"
        DQNPolicy["DQNPolicy<br/>(dqn/policy.py)"]
        DQNTrainer["DQNTrainer<br/>(dqn/trainer.py)"]
        QMIXPolicy["QMIXPolicy<br/>(qmix/policy.py)"]
        QMIXTrainer["QMIXTrainer<br/>(qmix/trainer.py)"]
    end
    
    subgraph "Policy Gradient (malib.rl)"
        PGPolicy["PGPolicy<br/>(pg/policy.py)"]
        PGTrainer["PGTrainer<br/>(pg/trainer.py)"]
        A2CPolicy["A2CPolicy<br/>(a2c/policy.py)"]
        A2CTrainer["A2CTrainer<br/>(a2c/trainer.py)"]
        PPOPolicy["PPOPolicy<br/>(ppo/policy.py)"]
        PPOTrainer["PPOTrainer<br/>(ppo/trainer.py)"]
    end
    
    subgraph "Actor-Critic (malib.rl)"
        SACPolicy["SACPolicy<br/>(sac/policy.py)"]
        SACTrainer["SACTrainer<br/>(sac/trainer.py)"]
        DSACPolicy["DiscreteSACPolicy<br/>(discrete_sac/policy.py)"]
        DSACTrainer["DiscreteSACTrainer<br/>(discrete_sac/trainer.py)"]
        MADDPGPolicy["MADDPGPolicy<br/>(maddpg/policy.py)"]
        MADDPGTrainer["MADDPGTrainer<br/>(maddpg/trainer.py)"]
    end
    
    subgraph "Multi-Agent (malib.rl)"
        COMAPolicy["COMAPolicy<br/>(coma/policy.py)"]
        COMATrainer["COMATrainer<br/>(coma/trainer.py)"]
        MAPPOPolicy["MAPPOPolicy<br/>(mappo/policy.py)"]
        MAPPOTrainer["MAPPOTrainer<br/>(mappo/trainer.py)"]
    end
    
    Policy --> DQNPolicy
    Trainer --> DQNTrainer
    Policy --> QMIXPolicy
    Trainer --> QMIXTrainer
    
    Policy --> PGPolicy
    Trainer --> PGTrainer
    Policy --> A2CPolicy
    Trainer --> A2CTrainer
    Policy --> PPOPolicy
    Trainer --> PPOTrainer
    
    Policy --> SACPolicy
    Trainer --> SACTrainer
    Policy --> DSACPolicy
    Trainer --> DSACTrainer
    Policy --> MADDPGPolicy
    Trainer --> MADDPGTrainer
    
    Policy --> COMAPolicy
    Trainer --> COMATrainer
    Policy --> MAPPOPolicy
    Trainer --> MAPPOTrainer
```

Sources: [docs/source/api/malib.rl.rst:1-27](), [malib/rl/common/policy.py:1-330]()

---

## Common Base Classes

### Policy Base Class

The `Policy` class defined in [malib/rl/common/policy.py:63-330]() serves as the abstract base for all policy implementations. It provides core functionality for observation preprocessing, action distribution handling, state management, and device management.

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `_observation_space` | `gym.spaces.Space` | Defines observation structure |
| `_action_space` | `gym.spaces.Space` | Defines action structure |
| `_preprocessor` | `Preprocessor` | Transforms observations |
| `_state_handler_dict` | `Dict[str, Any]` | Manages registered state components |
| `_registered_networks` | `Dict[str, nn.Module]` | Tracks neural network modules |
| `dist_fn` | `Distribution` | Action distribution function |

**Core Methods:**

```mermaid
graph LR
    subgraph "Policy Interface (malib.rl.common.policy.Policy)"
        compute_action["compute_action()<br/>Abstract method"]
        register_state["register_state()<br/>Register components"]
        state_dict["state_dict()<br/>Serialize state"]
        load_state_dict["load_state_dict()<br/>Deserialize state"]
        to_device["to()<br/>Move to device"]
        parameters["parameters()<br/>Get trainable params"]
    end
    
    subgraph "State Management"
        register_state --> state_dict
        state_dict --> load_state_dict
    end
    
    subgraph "Device Management"
        to_device --> parameters
    end
```

**State Registration Pattern:**

The `register_state()` method at [malib/rl/common/policy.py:175-208]() allows policies to register components for serialization:

- Neural networks (`torch.nn.Module`) are tracked in `_registered_networks`
- Non-module objects are wrapped in `SimpleObject` for state management
- Enables consistent `state_dict()` and `load_state_dict()` interfaces

**Action Space Handling:**

The policy automatically detects action space type at [malib/rl/common/policy.py:86-95]():
- `spaces.Discrete` → `self.action_type = "discrete"`
- `spaces.Box` → `self.action_type = "continuous"`
- Creates appropriate distribution function via `make_proba_distribution()`

Sources: [malib/rl/common/policy.py:63-330]()

---

### Trainer Base Class

While the `Policy` class handles inference and action selection, the `Trainer` class (referenced in algorithm modules) manages the training loop. Each algorithm implements a specific trainer that:

- Consumes batches from the `OfflineDataset` backend service
- Computes loss functions specific to the algorithm
- Updates policy parameters through gradient descent
- Tracks training metrics and statistics

**Training Flow:**

```mermaid
sequenceDiagram
    participant Agent as IndependentAgent
    participant Trainer as AlgorithmTrainer
    participant Policy as AlgorithmPolicy
    participant DS as OfflineDataset
    participant PS as ParameterServer
    
    Agent->>DS: start_consumer_pipe()
    loop Training Loop
        Trainer->>DS: Request batch
        DS-->>Trainer: Training data
        Trainer->>Policy: Compute loss
        Policy-->>Trainer: Loss values
        Trainer->>Trainer: Backward pass
        Trainer->>Policy: Update parameters
        Trainer->>PS: Push weights
    end
    Agent->>DS: end_consumer_pipe()
```

Sources: [malib/rl/common/policy.py:1-330]()

---

## Algorithm Configuration

Algorithms are configured through a standardized dictionary structure that specifies the policy class, trainer class, model configuration, and custom settings.

### Configuration Structure

```python
algorithms = {
    "algorithm_name": (
        PolicyClass,      # Policy implementation
        TrainerClass,     # Trainer implementation
        model_config,     # Neural network architecture config
        custom_config     # Algorithm-specific hyperparameters
    )
}
```

**Example: DQN Configuration**

From [examples/run_gym.py:69-77]():

```python
algorithms = {
    "default": (
        DQNPolicy,
        DQNTrainer,
        {},  # Use default model architecture
        {"use_cuda": args.use_cuda}
    )
}
```

### Configuration Parameters

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `PolicyClass` | Policy implementation class | `DQNPolicy`, `PPOPolicy`, `MAPPOPolicy` |
| `TrainerClass` | Trainer implementation class | `DQNTrainer`, `PPOTrainer`, `MAPPOTrainer` |
| `model_config` | Network architecture settings | `{"hidden_sizes": [256, 256]}` |
| `custom_config` | Algorithm-specific settings | `{"use_cuda": True, "use_sde": False}` |

**Trainer Configuration:**

From [examples/run_gym.py:44-52]():

```python
trainer_config = {
    "total_timesteps": int(1e6),
    "use_cuda": args.use_cuda,
    # Additional training parameters...
}

training_config = {
    "type": IndependentAgent,
    "trainer_config": trainer_config,
    "custom_config": {},
}
```

Sources: [examples/run_gym.py:36-99]()

---

## Integration with Framework

### Algorithm Instantiation Flow

```mermaid
graph TB
    Scenario["MARLScenario<br/>algorithms Dict"]
    AgentIF["AgentInterface<br/>_init_policy()"]
    StrategySpec["StrategySpec<br/>policy_cls()"]
    PolicyInst["Policy Instance<br/>compute_action()"]
    TrainerInst["Trainer Instance<br/>step()"]
    
    Scenario -->|"algorithms config"| AgentIF
    AgentIF -->|"create_spec()"| StrategySpec
    StrategySpec -->|"instantiate"| PolicyInst
    AgentIF -->|"instantiate"| TrainerInst
    
    TrainerInst -.->|"updates"| PolicyInst
```

**Instantiation Steps:**

1. **Scenario Definition**: User specifies `algorithms` dict in `MARLScenario`
2. **Agent Creation**: `IndependentAgent` receives algorithm configuration
3. **Strategy Spec**: `StrategySpec` is created to manage policy instances
4. **Policy Creation**: Policy class instantiated with observation/action spaces
5. **Trainer Creation**: Trainer class instantiated with policy reference

### Device Management

Policies support flexible device placement via the `to()` method at [malib/rl/common/policy.py:259-304]():

- Automatically detects CUDA availability from `custom_config["use_cuda"]`
- Moves all registered networks to specified device
- Supports both in-place updates and copy-based device transfer
- Handles CPU ↔ GPU transitions seamlessly

**Device Transfer:**

```python
# Move policy to GPU (in-place)
policy.to("cuda", use_copy=False)

# Create CPU copy of GPU policy
cpu_policy = policy.to("cpu", use_copy=True)
```

Sources: [malib/rl/common/policy.py:259-304](), [examples/run_gym.py:36-99]()

---

## Preprocessor Integration

All policies inherit observation preprocessing capabilities through the `_preprocessor` attribute initialized at [malib/rl/common/policy.py:75-78]().

### Preprocessor Creation

```mermaid
graph LR
    ObsSpace["observation_space<br/>(gym.Space)"]
    GetPreproc["get_preprocessor()<br/>(utils/preprocessor)"]
    PreprocCls["Preprocessor Class"]
    PreprocInst["Preprocessor Instance"]
    
    ObsSpace --> GetPreproc
    GetPreproc --> PreprocCls
    PreprocCls --> PreprocInst
    
    PreprocInst -->|"transform()"| FlatObs["Flattened<br/>Observation"]
```

**Preprocessing Modes:**

| Mode | Purpose | Output Shape |
|------|---------|--------------|
| `"flatten"` | Flatten structured observations | 1D tensor |
| `"dict"` | Preserve dictionary structure | Dict of tensors |
| `"image"` | CNN-compatible image preprocessing | (C, H, W) tensor |

The preprocessing mode is specified in `custom_config["preprocess_mode"]` during policy initialization.

Sources: [malib/rl/common/policy.py:75-78]()

---

## Action Distribution

Policies use the `dist_fn` attribute (initialized at [malib/rl/common/policy.py:98-102]()) to create action distributions appropriate for the action space.

### Distribution Types

```mermaid
graph TB
    ActionSpace["action_space"]
    DistFactory["make_proba_distribution()"]
    
    ActionSpace --> DistFactory
    
    DistFactory --> Discrete["DiagGaussianDistribution<br/>(spaces.Discrete)"]
    DistFactory --> Box["DiagGaussianDistribution<br/>(spaces.Box)"]
    DistFactory --> MultiDiscrete["MultiCategoricalDistribution<br/>(spaces.MultiDiscrete)"]
    DistFactory --> MultiBinary["BernoulliDistribution<br/>(spaces.MultiBinary)"]
    
    Discrete -->|"sample()"| DiscreteAction["Discrete Actions"]
    Box -->|"sample()"| ContinuousAction["Continuous Actions"]
    MultiDiscrete -->|"sample()"| MultiAction["Multi-Discrete Actions"]
    MultiBinary -->|"sample()"| BinaryAction["Binary Actions"]
```

**Distribution Configuration:**

- `use_sde`: Enable State-Dependent Exploration for continuous actions
- `dist_kwargs`: Additional distribution-specific parameters (e.g., log_std bounds)

Distributions are created via `make_proba_distribution()` from `malib.common.distributions`.

Sources: [malib/rl/common/policy.py:98-102]()

---

## State Serialization

The policy state management system supports saving and loading model checkpoints through a unified interface.

### State Handler Dictionary

```mermaid
graph TB
    Policy["Policy"]
    StateDict["_state_handler_dict"]
    
    Actor["actor<br/>(nn.Module)"]
    Critic["critic<br/>(nn.Module)"]
    TargetActor["target_actor<br/>(nn.Module)"]
    Counter["global_step<br/>(SimpleObject)"]
    
    Policy --> StateDict
    StateDict --> Actor
    StateDict --> Critic
    StateDict --> TargetActor
    StateDict --> Counter
    
    Actor -->|"state_dict()"| ActorWeights["Actor Weights"]
    Critic -->|"state_dict()"| CriticWeights["Critic Weights"]
    TargetActor -->|"state_dict()"| TargetWeights["Target Weights"]
    Counter -->|"state_dict()"| CounterValue["Step Count"]
```

**Serialization Methods:**

| Method | Purpose | Usage |
|--------|---------|-------|
| `register_state(obj, name)` | Register component for serialization | Called in `__init__` |
| `state_dict()` | Export all registered states | Called by `save()` |
| `load_state_dict(dict)` | Import states from dict | Called by `load()` |
| `save(path, global_step)` | Save checkpoint to disk | Training checkpoints |
| `load(path)` | Load checkpoint from disk | Restore training |

The `SimpleObject` wrapper at [malib/rl/common/policy.py:38-56]() allows non-module objects (e.g., integers, floats) to be included in state serialization using the same interface as `torch.nn.Module`.

Sources: [malib/rl/common/policy.py:38-56](), [malib/rl/common/policy.py:148-250]()

---

## Parameter Management

Policies expose trainable parameters through the `parameters()` method at [malib/rl/common/policy.py:306-312]() for optimizer integration.

### Parameter Access

```mermaid
graph LR
    Policy["Policy"]
    RegisteredNets["_registered_networks"]
    
    Policy --> RegisteredNets
    
    RegisteredNets --> ActorParams["actor.parameters()"]
    RegisteredNets --> CriticParams["critic.parameters()"]
    
    ActorParams --> Optimizer["Optimizer<br/>(Adam, SGD, etc.)"]
    CriticParams --> Optimizer
    
    Optimizer -->|"step()"| UpdatedParams["Updated Parameters"]
    UpdatedParams -->|"update_parameters()"| Policy
```

**Parameter Synchronization:**

The `update_parameters()` method at [malib/rl/common/policy.py:314-324]() enables distributed parameter synchronization:

1. Retrieve parameters from `ParameterServer`
2. Call `update_parameters(parameter_dict)`
3. Copy parameter data into local networks

This mechanism supports the distributed training architecture where multiple workers update a centralized parameter server.

Sources: [malib/rl/common/policy.py:306-324]()

---

## Algorithm Categories

The library organizes algorithms into four main categories based on their learning paradigm and use case:

### Category Overview

| Category | Algorithms | Common Characteristics |
|----------|-----------|------------------------|
| **Value-Based** | DQN, QMIX | Off-policy, value function approximation, discrete actions |
| **Policy Gradient** | PG, A2C, PPO | On-policy, direct policy optimization, continuous/discrete |
| **Actor-Critic** | SAC, Discrete SAC, MADDPG | Hybrid approach, separate actor/critic networks |
| **Multi-Agent** | COMA, MAPPO | Multi-agent coordination, centralized training |

For detailed documentation of each algorithm category:
- Value-based methods: See [Value-Based Algorithms](#5.1)
- Policy gradient methods: See [Policy Gradient Algorithms](#5.2)
- Multi-agent methods: See [Multi-Agent Algorithms](#5.3)

Sources: [docs/source/api/malib.rl.rst:1-27]()

---

## Usage Example

Below is a complete example showing how to configure and use an algorithm from the library:

```python
from malib.agent import IndependentAgent
from malib.scenarios.marl_scenario import MARLScenario
from malib.rl.dqn import DQNPolicy, DQNTrainer, DEFAULT_CONFIG

# Configure trainer
trainer_config = DEFAULT_CONFIG["training_config"].copy()
trainer_config["total_timesteps"] = int(1e6)
trainer_config["use_cuda"] = True

# Configure training agent
training_config = {
    "type": IndependentAgent,
    "trainer_config": trainer_config,
    "custom_config": {},
}

# Define algorithm mapping
algorithms = {
    "default": (
        DQNPolicy,          # Policy class
        DQNTrainer,         # Trainer class
        {},                 # Model config (default)
        {"use_cuda": True}  # Custom config
    )
}

# Create scenario
scenario = MARLScenario(
    name="my_experiment",
    algorithms=algorithms,
    training_config=training_config,
    # ... other configuration
)
```

This configuration pattern applies to all algorithms in the library. Simply replace `DQNPolicy` and `DQNTrainer` with the desired algorithm classes.

Sources: [examples/run_gym.py:36-99]()

---

## Dependencies

The algorithm library relies on the following dependencies:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `torch` | - | Neural network implementation |
| `gym` | 0.23.0 | Environment interface, action/observation spaces |
| `ray` | 1.13.0 | Distributed execution |
| `tensorboard` | - | Training metrics logging |

Additional algorithm-specific dependencies are documented in their respective sections ([#5.1](#5.1), [#5.2](#5.2), [#5.3](#5.3)).

Sources: [docs/requirements.txt:1-27]()

---

# Page: Value-Based Algorithms

# Value-Based Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/imgs/architecture3.png](docs/imgs/architecture3.png)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.rl.rst](docs/source/api/malib.rl.rst)
- [docs/source/api/malib.rollout.envs.pettingzoo.rst](docs/source/api/malib.rollout.envs.pettingzoo.rst)
- [docs/source/api/malib.rollout.envs.sc2.rst](docs/source/api/malib.rollout.envs.sc2.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)

</details>



## Purpose and Scope

This document describes the value-based reinforcement learning algorithms implemented in MALib's `malib.rl` package. Value-based algorithms learn Q-functions or value functions to determine optimal actions by estimating the expected return of state-action pairs. MALib provides two primary value-based algorithm implementations: **DQN** (Deep Q-Network) for single-agent and independent multi-agent learning, and **QMIX** for cooperative multi-agent learning with value factorization.

For policy gradient methods (PG, A2C, PPO), see [Policy Gradient Algorithms](#5.2). For multi-agent specific algorithms like COMA and MAPPO, see [Multi-Agent Algorithms](#5.3). For the common base classes and utilities shared across all algorithms, see [Algorithm Library](#5).

**Sources:** [docs/source/api/malib.rl.rst:1-27]()

---

## Overview

Value-based algorithms in MALib estimate the quality of actions through learned Q-functions. Unlike policy gradient methods that directly learn a policy distribution, value-based methods learn action-value functions Q(s,a) and derive policies by selecting actions with maximum Q-values (e.g., ε-greedy or greedy selection).

MALib's value-based algorithms are organized into separate packages within `malib.rl`:

| Algorithm | Package | Primary Use Case | Key Features |
|-----------|---------|------------------|--------------|
| DQN | `malib.rl.dqn` | Single-agent, Independent MARL | Experience replay, target networks, ε-greedy exploration |
| QMIX | `malib.rl.qmix` | Cooperative MARL | Value factorization, centralized training with decentralized execution (CTDE) |

Both algorithms follow MALib's standard architecture with `Policy` and `Trainer` classes that integrate with the distributed training infrastructure through `AgentInterface`, `ParameterServer`, and `OfflineDataset`.

**Sources:** [docs/source/api/malib.rl.rst:1-27]()

---

## Architecture and Integration

### Value-Based Algorithm Structure

```mermaid
graph TB
    subgraph "Value-Based Algorithm Package (malib.rl.dqn / malib.rl.qmix)"
        POLICY["Policy Class<br/>(DQNPolicy / QMIXPolicy)"]
        TRAINER["Trainer Class<br/>(DQNTrainer / QMIXTrainer)"]
        QNET["Q-Network<br/>(Neural Network)"]
        TARGET["Target Network<br/>(Delayed Copy)"]
    end
    
    subgraph "Common Base Classes (malib.rl.common)"
        BASE_POLICY["Policy<br/>(Abstract Base)"]
        BASE_TRAINER["Trainer<br/>(Abstract Base)"]
    end
    
    subgraph "Agent Interface Layer"
        AGENT["IndependentAgent"]
        SPEC["StrategySpec"]
    end
    
    subgraph "Backend Services"
        PARAM["ParameterServer"]
        DATASET["OfflineDataset"]
    end
    
    BASE_POLICY --> POLICY
    BASE_TRAINER --> TRAINER
    
    POLICY --> QNET
    POLICY --> TARGET
    
    AGENT -->|"instantiates"| POLICY
    AGENT -->|"uses"| TRAINER
    SPEC -->|"creates"| POLICY
    
    TRAINER -->|"updates"| QNET
    TRAINER -->|"periodic sync"| TARGET
    
    AGENT <-->|"weights sync"| PARAM
    AGENT <-->|"sample batches"| DATASET
    
    TRAINER -->|"trains"| POLICY
```

**Value-Based Algorithm Integration Flow**

Value-based algorithms integrate into MALib's training infrastructure through the following key components:

1. **Policy Class**: Encapsulates the Q-network(s), target network(s), and action selection logic
2. **Trainer Class**: Implements the learning algorithm (TD-learning, loss computation, optimization)
3. **Agent Interface**: Manages the training loop, data consumption, and parameter synchronization
4. **Backend Services**: Provide distributed parameter storage (ParameterServer) and experience replay (OfflineDataset)

**Sources:** [docs/source/api/malib.rl.rst:1-27]()

---

## DQN (Deep Q-Network)

### Overview

DQN is a foundational value-based algorithm that combines Q-learning with deep neural networks. MALib's DQN implementation supports both single-agent environments and independent learning in multi-agent settings (IQL - Independent Q-Learning).

### Core Components

**DQN Policy (`malib.rl.dqn` package)**

The DQN policy class manages:
- **Q-Network**: Neural network that approximates Q(s,a) for all actions
- **Target Network**: Delayed copy of Q-network for stable TD targets
- **Action Selection**: ε-greedy exploration strategy
- **Preprocessor**: Observation normalization and feature extraction
- **Distribution**: Action sampling from Q-values (greedy or ε-greedy)

**DQN Trainer (`malib.rl.dqn` package)**

The DQN trainer implements:
- **TD Loss Calculation**: Mean squared error between Q-values and TD targets
- **Experience Replay**: Sampling mini-batches from the replay buffer
- **Target Network Updates**: Periodic synchronization of target network weights
- **Gradient Descent**: Optimizer step to minimize TD error

### Training Algorithm Flow

```mermaid
sequenceDiagram
    participant Agent as IndependentAgent
    participant Trainer as DQNTrainer
    participant Policy as DQNPolicy
    participant Dataset as OfflineDataset
    participant ParamServer as ParameterServer
    
    Agent->>Dataset: start_consumer_pipe()
    loop Training Loop
        Agent->>Dataset: Request batch
        Dataset-->>Agent: Experience batch (s,a,r,s',done)
        
        Agent->>Trainer: train_step(batch)
        activate Trainer
        
        Trainer->>Policy: Get Q-values Q(s,a)
        Policy-->>Trainer: Q-values
        
        Trainer->>Policy: Get target Q-values Q'(s',a')
        Policy-->>Trainer: Target Q-values (from target network)
        
        Trainer->>Trainer: Compute TD target:<br/>y = r + γ * max_a' Q'(s',a')
        Trainer->>Trainer: Compute loss:<br/>L = MSE(Q(s,a), y)
        Trainer->>Trainer: Backward pass + optimizer step
        
        Trainer->>Policy: Update Q-network weights
        deactivate Trainer
        
        alt Every N steps
            Agent->>Policy: Sync target network
            Policy->>Policy: target_net = q_net
        end
        
        Agent->>ParamServer: Push updated weights
    end
```

### Key Configuration Parameters

DQN algorithms typically require configuration for:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `learning_rate` | Optimizer step size | 1e-4 to 1e-3 |
| `gamma` | Discount factor for future rewards | 0.95 to 0.99 |
| `epsilon_start` | Initial exploration rate | 1.0 |
| `epsilon_end` | Final exploration rate | 0.01 to 0.1 |
| `epsilon_decay` | Exploration decay schedule | Linear or exponential |
| `target_update_interval` | Steps between target network sync | 100 to 1000 |
| `batch_size` | Mini-batch size for training | 32 to 256 |
| `buffer_size` | Replay buffer capacity | 10,000 to 1,000,000 |

**Sources:** [docs/source/api/malib.rl.rst:19]()

---

## QMIX (Q-Mixing Network)

### Overview

QMIX is a multi-agent value-based algorithm that enables cooperative learning through value function factorization. It decomposes a joint action-value function Q_tot(s, a_1,...,a_n) into individual agent Q-functions Q_i(o_i, a_i) using a mixing network that enforces monotonicity constraints. This allows centralized training with decentralized execution (CTDE).

### Core Components

**QMIX Policy (`malib.rl.qmix` package)**

The QMIX policy extends DQN with multi-agent capabilities:
- **Agent Q-Networks**: Individual Q-networks for each agent (Q_i)
- **Mixing Network**: Combines individual Q-values into Q_tot
- **Hypernetworks**: Generate mixing network weights conditioned on global state
- **Target Networks**: Separate target networks for agents and mixer
- **Decentralized Execution**: Each agent selects actions based only on local observations

**QMIX Trainer (`malib.rl.qmix` package)**

The QMIX trainer implements:
- **Centralized Training**: Uses global state and joint actions for learning
- **Monotonicity Constraint**: Ensures ∂Q_tot/∂Q_i ≥ 0 via non-negative mixing weights
- **Joint TD Loss**: Minimizes error on mixed Q_tot values
- **Decentralized Action Selection**: Each agent acts independently during execution

### QMIX Architecture Diagram

```mermaid
graph TB
    subgraph "Agent Networks (Decentralized)"
        O1["Agent 1<br/>Observation o_1"]
        O2["Agent 2<br/>Observation o_2"]
        ON["Agent n<br/>Observation o_n"]
        
        Q1["Q-Network 1<br/>Q_1(o_1, a_1)"]
        Q2["Q-Network 2<br/>Q_2(o_2, a_2)"]
        QN["Q-Network n<br/>Q_n(o_n, a_n)"]
        
        O1 --> Q1
        O2 --> Q2
        ON --> QN
    end
    
    subgraph "Mixing Network (Centralized)"
        STATE["Global State s"]
        HYPER["Hypernetworks"]
        MIXER["Mixing Network"]
        QTOT["Q_tot(s, a_1...a_n)"]
        
        STATE --> HYPER
        HYPER -->|"w1, w2, ..., wn<br/>(non-negative)"| MIXER
        Q1 --> MIXER
        Q2 --> MIXER
        QN --> MIXER
        MIXER --> QTOT
    end
    
    subgraph "Training"
        TD["TD Target:<br/>y = r + γ * max_a' Q_tot(s',a')"]
        LOSS["Loss:<br/>MSE(Q_tot, y)"]
        QTOT --> LOSS
        TD --> LOSS
    end
    
    style Q1 fill:#f9f9f9
    style Q2 fill:#f9f9f9
    style QN fill:#f9f9f9
    style MIXER fill:#e6f3ff
```

### Value Factorization

QMIX factorizes the joint Q-function as:

```
Q_tot(s, a_1,...,a_n) = f(Q_1(o_1,a_1), ..., Q_n(o_n,a_n), s)
```

Where the mixing function `f` is implemented as a feed-forward network with:
1. **Non-negative weights** (enforced via absolute value or softmax)
2. **Hypernetwork-generated parameters** conditioned on global state
3. **Monotonicity guarantee**: ∂Q_tot/∂Q_i ≥ 0 for all i

This ensures that:
```
argmax_a Q_tot(s,a) = (argmax_a1 Q_1(o_1,a_1), ..., argmax_an Q_n(o_n,a_n))
```

Allowing decentralized execution where each agent greedily selects actions based on individual Q-functions.

### QMIX Training Flow

```mermaid
sequenceDiagram
    participant Agent as IndependentAgent
    participant Trainer as QMIXTrainer
    participant Policy as QMIXPolicy
    participant Dataset as OfflineDataset
    
    loop Training Episode
        Agent->>Dataset: Request batch (multi-agent)
        Dataset-->>Agent: Batch: (s, o_1..o_n, a_1..a_n, r, s', o'_1..o'_n, done)
        
        Agent->>Trainer: train_step(batch)
        activate Trainer
        
        Trainer->>Policy: Forward pass agents
        loop For each agent i
            Policy->>Policy: Q_i(o_i, a_i)
        end
        
        Trainer->>Policy: Mix Q-values with global state
        Policy->>Policy: Q_tot = mixer(Q_1...Q_n, s)
        Policy-->>Trainer: Q_tot
        
        Trainer->>Policy: Compute target Q_tot'
        Policy->>Policy: Q'_i(o'_i, a'_i) for each agent
        Policy->>Policy: Q_tot' = target_mixer(Q'_1...Q'_n, s')
        Policy-->>Trainer: Target Q_tot'
        
        Trainer->>Trainer: TD target: y = r + γ * Q_tot'
        Trainer->>Trainer: Loss: MSE(Q_tot, y)
        Trainer->>Trainer: Backward + optimize
        
        Trainer->>Policy: Update agent networks + mixer
        deactivate Trainer
        
        alt Every N steps
            Agent->>Policy: Sync target networks
        end
    end
```

### Key Configuration Parameters

QMIX extends DQN configuration with multi-agent specific parameters:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `num_agents` | Number of cooperative agents | 2 to 10+ |
| `mixing_embed_dim` | Mixer network hidden dimension | 32 to 128 |
| `hypernet_layers` | Layers in hypernetwork | 1 to 2 |
| `hypernet_embed_dim` | Hypernetwork hidden dimension | 64 to 128 |
| `use_double_q` | Double Q-learning for target | True/False |
| All DQN parameters | Learning rate, gamma, epsilon, etc. | Same as DQN |

**Sources:** [docs/source/api/malib.rl.rst:24]()

---

## Common Components and Utilities

### Shared Base Classes

Both DQN and QMIX inherit from common base classes in `malib.rl.common`:

```mermaid
graph TB
    subgraph "malib.rl.common"
        POLICY_BASE["Policy<br/>(Abstract Base Class)"]
        TRAINER_BASE["Trainer<br/>(Abstract Base Class)"]
        
        POLICY_BASE -->|"defines interface"| COMPUTE["compute_actions()"]
        POLICY_BASE -->|"defines interface"| VALUE["value()"]
        POLICY_BASE -->|"defines interface"| STATE["get_state() / set_state()"]
        
        TRAINER_BASE -->|"defines interface"| TRAIN["train()"]
        TRAINER_BASE -->|"defines interface"| SETUP["setup()"]
        TRAINER_BASE -->|"defines interface"| RESET["reset()"]
    end
    
    subgraph "Value-Based Implementations"
        DQN_POL["DQNPolicy"]
        DQN_TRAIN["DQNTrainer"]
        QMIX_POL["QMIXPolicy"]
        QMIX_TRAIN["QMIXTrainer"]
    end
    
    POLICY_BASE --> DQN_POL
    POLICY_BASE --> QMIX_POL
    TRAINER_BASE --> DQN_TRAIN
    TRAINER_BASE --> QMIX_TRAIN
```

### Q-Network Components

Value-based algorithms use neural networks to approximate Q-functions:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Encoder** | Process raw observations | CNN for images, MLP for vectors |
| **Q-Head** | Output Q-values per action | Linear layer to action_dim |
| **Target Network** | Stable TD targets | Delayed copy of Q-network |
| **Optimizer** | Gradient descent | Adam, RMSprop (configurable) |

### Experience Replay

Both DQN and QMIX rely on experience replay through MALib's `OfflineDataset`:

1. **Rollout workers** collect trajectories and store in `OfflineDataset`
2. **Training agents** sample random mini-batches via `start_consumer_pipe()`
3. **Batch format** for value-based methods:
   - Observations/states
   - Actions taken
   - Rewards received
   - Next observations/states
   - Done flags (episode termination)

### Exploration Strategies

Value-based algorithms use epsilon-greedy exploration:

```python
# Action selection pseudo-code
if random() < epsilon:
    action = random_action()  # Explore
else:
    action = argmax(Q_values)  # Exploit
```

Epsilon typically decays over training from `epsilon_start` to `epsilon_end` using linear or exponential schedules defined in `malib.utils.schedules`.

**Sources:** [docs/source/api/malib.rl.rst:1-27](), [docs/source/api/malib.utils.rst:84-90]()

---

## Integration with Training Infrastructure

### Agent Interface Integration

Value-based algorithms integrate with `IndependentAgent` from the agent interface layer:

```mermaid
graph LR
    subgraph "Training Manager"
        TM["TrainingManager"]
    end
    
    subgraph "Agent Interface"
        IA["IndependentAgent"]
        SPEC["StrategySpec"]
    end
    
    subgraph "Value-Based Algorithm"
        POL["DQNPolicy /<br/>QMIXPolicy"]
        TRAIN["DQNTrainer /<br/>QMIXTrainer"]
    end
    
    subgraph "Backend Services"
        PS["ParameterServer"]
        ODS["OfflineDataset"]
    end
    
    TM -->|"creates"| IA
    IA -->|"manages"| SPEC
    SPEC -->|"instantiates"| POL
    IA -->|"uses"| TRAIN
    
    TRAIN -->|"trains"| POL
    
    IA <-->|"set_weights()<br/>get_weights()"| PS
    IA <-->|"consume_batches()"| ODS
```

### Configuration and Instantiation

Value-based algorithms are configured in scenario definitions:

```python
# Example algorithm configuration (pseudo-code)
algorithms = {
    "default": {
        "name": "DQN",  # or "QMIX"
        "model_config": {
            "hidden_sizes": [64, 64],
            "activation": "relu"
        },
        "custom_config": {
            "learning_rate": 5e-4,
            "gamma": 0.99,
            "epsilon_start": 1.0,
            "epsilon_end": 0.05,
            "target_update_interval": 500
        }
    }
}
```

The `AgentInterface` receives this configuration and:
1. Instantiates the appropriate `Policy` class (DQNPolicy/QMIXPolicy)
2. Creates the corresponding `Trainer` (DQNTrainer/QMIXTrainer)
3. Registers policy parameters with `ParameterServer`
4. Sets up data consumption pipeline with `OfflineDataset`

### Training Loop Integration

The value-based algorithm training loop follows MALib's standard pattern:

1. **Initialization**: Agent registers with `ParameterServer`, opens data consumer pipe
2. **Data Collection**: Rollout workers execute current policy, store experiences
3. **Training Step**: 
   - Agent samples batch from `OfflineDataset`
   - Trainer computes TD loss and updates Q-network
   - Updated weights pushed to `ParameterServer`
4. **Target Update**: Periodically sync target network
5. **Evaluation**: Rollout workers use latest policy for evaluation

### Synchronization Strategies

Value-based algorithms support different synchronization modes (BSP, ASP, BAP) through the `ParameterServer`:

- **BSP (Bulk Synchronous Parallel)**: All agents sync after each training step
- **ASP (Asynchronous Parallel)**: Agents update independently without barriers
- **BAP (Bounded Asynchronous Parallel)**: Agents sync within staleness threshold

These strategies affect convergence speed and stability of value-based learning.

**Sources:** [docs/source/api/malib.rl.rst:1-27]()

---

## Usage Examples

### Creating a DQN Agent

```python
# Pseudo-code showing DQN setup pattern
from malib.rl.dqn import DQNPolicy, DQNTrainer

# Policy configuration
policy_config = {
    "observation_space": env.observation_space,
    "action_space": env.action_space,
    "model_config": {"hidden_sizes": [128, 128]},
    "custom_config": {
        "gamma": 0.99,
        "epsilon": 0.1
    }
}

# Create policy and trainer
policy = DQNPolicy(**policy_config)
trainer = DQNTrainer(policy, learning_rate=1e-3)

# Training loop (simplified)
for batch in dataset:
    loss = trainer.train(batch)
    if step % target_update_interval == 0:
        policy.sync_target_network()
```

### Creating a QMIX Agent

```python
# Pseudo-code showing QMIX setup pattern
from malib.rl.qmix import QMIXPolicy, QMIXTrainer

# Multi-agent configuration
policy_config = {
    "num_agents": 3,
    "observation_spaces": [agent_obs_space] * 3,
    "action_spaces": [agent_action_space] * 3,
    "state_space": global_state_space,
    "custom_config": {
        "mixing_embed_dim": 64,
        "hypernet_embed_dim": 128
    }
}

# Create policy and trainer
policy = QMIXPolicy(**policy_config)
trainer = QMIXTrainer(policy, learning_rate=5e-4)

# Training loop handles multi-agent batches
for batch in dataset:
    # Batch contains observations for all agents
    loss = trainer.train(batch)
    if step % target_update_interval == 0:
        policy.sync_target_networks()  # Sync all agent + mixer targets
```

**Sources:** [docs/source/api/malib.rl.rst:19-24]()

---

## Comparison with Other Algorithm Types

| Aspect | Value-Based (DQN/QMIX) | Policy Gradient (PPO/MAPPO) | Actor-Critic (SAC) |
|--------|------------------------|----------------------------|-------------------|
| **Output** | Q-values | Policy distribution | Both policy and value |
| **Action Space** | Discrete only | Continuous or discrete | Continuous |
| **Exploration** | ε-greedy | Stochastic policy | Entropy regularization |
| **Sample Efficiency** | High (replay buffer) | Moderate | High (replay buffer) |
| **Stability** | Target networks needed | Clipping/trust regions | Soft updates |
| **Multi-Agent** | QMIX (value factorization) | MAPPO (shared critic) | MADDPG (centralized critics) |
| **Primary Use** | Discrete control tasks | Robotics, continuous control | Complex continuous tasks |

**Sources:** [docs/source/api/malib.rl.rst:1-27]()

---

## Advanced Topics

### Double Q-Learning

Both DQN and QMIX can use double Q-learning to reduce overestimation bias:

```
# Standard Q-learning target
y = r + γ * max_a' Q_target(s', a')

# Double Q-learning target
y = r + γ * Q_target(s', argmax_a' Q(s', a'))
```

The action is selected using the online network but evaluated using the target network.

### Prioritized Experience Replay

Value-based algorithms can benefit from prioritized sampling where experiences with higher TD error are sampled more frequently. This would be configured through the `OfflineDataset` consumer pipeline.

### Dueling Network Architecture

DQN can use dueling architecture that separately estimates state value V(s) and advantage function A(s,a):

```
Q(s,a) = V(s) + (A(s,a) - mean_a A(s,a))
```

This architecture is particularly effective for environments where many actions have similar values.

### Multi-Agent Extensions

Beyond QMIX, value-based methods can be extended to:
- **VDN (Value Decomposition Networks)**: Simpler additive factorization
- **QTRAN**: Learns more general factorizations than QMIX
- **QPLEX**: Uses duplex dueling architecture for value decomposition

**Sources:** [docs/source/api/malib.rl.rst:1-27]()

---

# Page: Policy Gradient Algorithms

# Policy Gradient Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/imgs/architecture3.png](docs/imgs/architecture3.png)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.rl.rst](docs/source/api/malib.rl.rst)
- [docs/source/api/malib.rollout.envs.pettingzoo.rst](docs/source/api/malib.rollout.envs.pettingzoo.rst)
- [docs/source/api/malib.rollout.envs.sc2.rst](docs/source/api/malib.rollout.envs.sc2.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)
- [examples/run_gym.py](examples/run_gym.py)
- [malib/rl/common/policy.py](malib/rl/common/policy.py)

</details>



## Purpose and Scope

This page documents the policy gradient algorithms implemented in MALib, covering the Policy Gradient (PG), Advantage Actor-Critic (A2C), and Proximal Policy Optimization (PPO) methods. These algorithms optimize policies by directly estimating policy gradients and are located in the `malib.rl` package.

For value-based methods (DQN, QMIX), see [Value-Based Algorithms](#5.1). For multi-agent specific algorithms (COMA, MAPPO), see [Multi-Agent Algorithms](#5.3).

---

## Algorithm Overview

Policy gradient methods optimize the policy parameters θ by following the gradient of expected return. MALib implements three core policy gradient algorithms, each building on the previous:

| Algorithm | Type | Key Features | Use Case |
|-----------|------|--------------|----------|
| **PG** | Vanilla Policy Gradient | REINFORCE with baselines | Simple episodic tasks |
| **A2C** | Advantage Actor-Critic | Synchronous advantage estimation | Continuous control |
| **PPO** | Proximal Policy Optimization | Clipped surrogate objective, trust region | Robust training, default choice |

All three algorithms share the common policy gradient framework but differ in how they estimate advantages and constrain policy updates.

---

## Common Architecture

### Class Hierarchy

All policy gradient algorithms inherit from the base classes defined in [malib/rl/common/policy.py:63-330]() and a corresponding trainer base class.

```mermaid
graph TB
    subgraph "Base Classes"
        Policy["Policy<br/>malib.rl.common.policy.Policy"]
        Trainer["Trainer<br/>malib.rl.common.trainer.Trainer"]
    end
    
    subgraph "Policy Gradient Implementations"
        PGPolicy["PGPolicy<br/>malib.rl.pg.policy.PGPolicy"]
        PGTrainer["PGTrainer<br/>malib.rl.pg.trainer.PGTrainer"]
        
        A2CPolicy["A2CPolicy<br/>malib.rl.a2c.policy.A2CPolicy"]
        A2CTrainer["A2CTrainer<br/>malib.rl.a2c.trainer.A2CTrainer"]
        
        PPOPolicy["PPOPolicy<br/>malib.rl.ppo.policy.PPOPolicy"]
        PPOTrainer["PPOTrainer<br/>malib.rl.ppo.trainer.PPOTrainer"]
    end
    
    Policy --> PGPolicy
    Policy --> A2CPolicy
    Policy --> PPOPolicy
    
    Trainer --> PGTrainer
    Trainer --> A2CTrainer
    Trainer --> PPOTrainer
    
    PGPolicy -.trained by.-> PGTrainer
    A2CPolicy -.trained by.-> A2CTrainer
    PPOPolicy -.trained by.-> PPOTrainer
```

**Sources:** [malib/rl/common/policy.py:63-330](), Diagram 6 (Algorithm Ecosystem)

### Policy Base Class Structure

The `Policy` class provides the foundational interface for all algorithms:

```mermaid
graph TB
    subgraph "Policy State Components"
        actor["actor<br/>torch.nn.Module<br/>Policy network"]
        critic["critic<br/>torch.nn.Module<br/>Value network"]
        preprocessor["_preprocessor<br/>Observation processing"]
        dist_fn["dist_fn<br/>Distribution<br/>Action sampling"]
        device["_device<br/>torch.device<br/>CPU/CUDA"]
    end
    
    subgraph "Key Methods"
        compute_action["compute_action()<br/>Inference & action sampling"]
        state_dict_method["state_dict()<br/>Serialize parameters"]
        load_state["load_state_dict()<br/>Load parameters"]
        register_state["register_state()<br/>Register trainable components"]
    end
    
    subgraph "Registered Networks"
        state_handler["_state_handler_dict<br/>Dict of all state objects"]
        registered_nets["_registered_networks<br/>Dict of nn.Module objects"]
    end
    
    actor --> state_handler
    critic --> state_handler
    state_handler --> registered_nets
    
    register_state -.populates.-> state_handler
    state_dict_method -.serializes.-> state_handler
    load_state -.updates.-> state_handler
```

**Sources:** [malib/rl/common/policy.py:63-330]()

Key attributes from the `Policy` base class:
- `_observation_space` and `_action_space`: Gym space definitions
- `_model_config`: Network architecture configuration
- `_custom_config`: Algorithm-specific hyperparameters
- `_preprocessor`: Transforms observations (flatten, one-hot, etc.)
- `dist_fn`: Action distribution (Categorical for discrete, Gaussian for continuous)
- `_state_handler_dict`: Registry for all serializable state

---

## Policy Gradient (PG)

### Algorithm Description

The vanilla policy gradient algorithm (REINFORCE) optimizes policies by following the gradient:

∇J(θ) = E[∇log π(a|s) * (R - b)]

where R is the return and b is a baseline (typically a value function) to reduce variance.

### Implementation Structure

```mermaid
graph TB
    subgraph "PGPolicy Components"
        pg_actor["actor: torch.nn.Module<br/>Input: observations<br/>Output: action logits"]
        pg_critic["critic: torch.nn.Module<br/>Input: observations<br/>Output: state value"]
        pg_dist["dist_fn: Distribution<br/>Samples actions from logits"]
    end
    
    subgraph "PGTrainer Training Loop"
        collect["Collect trajectories<br/>via rollout workers"]
        compute_returns["Compute returns R_t<br/>G_t = Σ γ^k * r_{t+k}"]
        compute_baseline["Compute baseline b(s)<br/>from critic network"]
        compute_advantage["Compute advantages<br/>A_t = R_t - b(s_t)"]
        policy_loss["Policy loss<br/>-E[log π(a|s) * A]"]
        value_loss["Value loss<br/>MSE(V(s), R)"]
        optimize["Optimize actor & critic<br/>via gradient descent"]
    end
    
    collect --> compute_returns
    compute_returns --> compute_baseline
    compute_baseline --> compute_advantage
    compute_advantage --> policy_loss
    compute_returns --> value_loss
    policy_loss --> optimize
    value_loss --> optimize
    optimize --> collect
```

**Sources:** Diagram 6 (Algorithm Ecosystem), inferred from typical PG structure

### Key Configuration Parameters

PG configuration typically includes:
- `learning_rate`: Step size for gradient descent
- `gamma`: Discount factor for returns
- `use_gae`: Whether to use Generalized Advantage Estimation
- `gae_lambda`: GAE lambda parameter
- `entropy_coef`: Coefficient for entropy regularization
- `value_loss_coef`: Coefficient for value function loss

### Usage Example

```python
# Configuration structure (typically in scenario definition)
algorithms = {
    "default": (
        PGPolicy,           # Policy class
        PGTrainer,          # Trainer class
        {},                 # model_config (network architecture)
        {                   # custom_config
            "use_cuda": True,
            "learning_rate": 1e-3,
            "gamma": 0.99,
            "entropy_coef": 0.01
        }
    )
}
```

**Sources:** [examples/run_gym.py:69-77]()

---

## Advantage Actor-Critic (A2C)

### Algorithm Description

A2C is a synchronous variant of the actor-critic method that updates policies using advantage estimates:

∇J(θ) = E[∇log π(a|s) * A(s,a)]
A(s,a) = Q(s,a) - V(s) = r + γV(s') - V(s)

The advantage function reduces variance compared to vanilla policy gradients while maintaining unbiased gradient estimates.

### Implementation Structure

```mermaid
graph TB
    subgraph "A2CPolicy Architecture"
        a2c_actor["actor: torch.nn.Module<br/>Parameterizes π(a|s)"]
        a2c_critic["critic: torch.nn.Module<br/>Estimates V(s)"]
    end
    
    subgraph "A2C Training Process"
        rollout["Parallel rollout<br/>Collect N-step trajectories<br/>from multiple workers"]
        compute_gae["Compute GAE advantages<br/>A_t = Σ (γλ)^k δ_{t+k}<br/>δ_t = r_t + γV(s_{t+1}) - V(s_t)"]
        actor_loss["Actor loss<br/>-E[log π * A + β * H(π)]"]
        critic_loss["Critic loss<br/>0.5 * E[(V(s) - R)²]"]
        sync_update["Synchronous update<br/>All workers wait for<br/>parameter server sync"]
    end
    
    subgraph "Integration Points"
        param_server["ParameterServer<br/>Centralized weight storage"]
        dataset["OfflineDataset<br/>Experience storage"]
    end
    
    rollout --> compute_gae
    compute_gae --> actor_loss
    compute_gae --> critic_loss
    actor_loss --> sync_update
    critic_loss --> sync_update
    sync_update --> param_server
    rollout --> dataset
    dataset --> compute_gae
```

**Sources:** Diagram 1 (Overall Framework), Diagram 4 (Distributed Execution)

### Key Differences from PG

1. **Advantage Estimation**: Uses TD(λ) or GAE instead of Monte Carlo returns
2. **N-step Updates**: Updates after N steps rather than full episodes
3. **Synchronous Parallelism**: Multiple workers collect data synchronously before updates
4. **Entropy Regularization**: Explicit entropy bonus to encourage exploration

### Configuration Parameters

A2C-specific configurations include:
- `n_steps`: Number of steps before update (typical: 5-20)
- `use_gae`: Enable Generalized Advantage Estimation (recommended: True)
- `gae_lambda`: GAE smoothing parameter (typical: 0.95)
- `value_loss_coef`: Weight of value loss (typical: 0.5)
- `entropy_coef`: Entropy regularization coefficient (typical: 0.01)
- `max_grad_norm`: Gradient clipping threshold

---

## Proximal Policy Optimization (PPO)

### Algorithm Description

PPO is a policy gradient method that uses a clipped surrogate objective to prevent large policy updates:

L^CLIP(θ) = E[min(r_t(θ) * A_t, clip(r_t(θ), 1-ε, 1+ε) * A_t)]

where r_t(θ) = π_θ(a|s) / π_{θ_old}(a|s) is the probability ratio.

This constraint ensures training stability while maintaining sample efficiency.

### Implementation Structure

```mermaid
graph TB
    subgraph "PPOPolicy Components"
        ppo_actor["actor: torch.nn.Module<br/>Policy network π_θ(a|s)"]
        ppo_critic["critic: torch.nn.Module<br/>Value network V_φ(s)"]
        old_log_probs["Stored: old_log_probs<br/>π_{θ_old}(a|s) from rollout"]
    end
    
    subgraph "PPO Training Algorithm"
        collect_phase["1. Rollout Phase<br/>Collect trajectories with π_old<br/>Store: states, actions, log_probs,<br/>rewards, values"]
        
        compute_adv["2. Advantage Computation<br/>Compute GAE advantages<br/>A_t = Σ (γλ)^k δ_t+k<br/>Normalize advantages"]
        
        minibatch["3. Minibatch Updates<br/>For K epochs:<br/>  For each minibatch:"]
        
        ratio["Compute ratio r_t<br/>r = exp(log π_new - log π_old)"]
        
        clip["Clipped objective<br/>L1 = r * A<br/>L2 = clip(r, 1±ε) * A<br/>L_policy = -min(L1, L2)"]
        
        value_clip["Value clipping<br/>V_clipped = V_old + clip(V-V_old)<br/>L_value = max(MSE(V), MSE(V_clip))"]
        
        entropy_loss["Entropy bonus<br/>L_entropy = -H(π)"]
        
        total_loss["Total loss<br/>L = L_policy + c1*L_value + c2*L_entropy"]
        
        gradient_update["Gradient descent<br/>Clip gradients by norm<br/>Update actor & critic"]
    end
    
    collect_phase --> compute_adv
    compute_adv --> minibatch
    minibatch --> ratio
    ratio --> clip
    minibatch --> value_clip
    minibatch --> entropy_loss
    clip --> total_loss
    value_clip --> total_loss
    entropy_loss --> total_loss
    total_loss --> gradient_update
    gradient_update -.next rollout.-> collect_phase
```

**Sources:** Diagram 2 (PSRO Flow), inferred from standard PPO algorithm

### PPO vs A2C Comparison

| Feature | A2C | PPO |
|---------|-----|-----|
| Update Frequency | After N steps | After rollout batch |
| Multiple Epochs | No | Yes (K epochs per batch) |
| Policy Constraint | None | Clipped ratio |
| Value Function | Standard MSE | Optional clipping |
| Sample Efficiency | Lower | Higher |
| Stability | Less stable | More stable |
| Implementation | Simpler | More complex |

### Configuration Parameters

PPO-specific configurations:
- `clip_range`: Clipping parameter ε (typical: 0.1-0.3)
- `clip_range_vf`: Value function clipping (optional)
- `n_epochs`: Number of update epochs per batch (typical: 4-10)
- `batch_size`: Rollout batch size (typical: 2048)
- `minibatch_size`: Size of minibatches for updates (typical: 64-256)
- `target_kl`: Early stopping if KL divergence exceeds threshold
- `max_grad_norm`: Gradient clipping (typical: 0.5)
- `gae_lambda`: GAE parameter (typical: 0.95)
- `value_loss_coef`: Value loss weight (typical: 0.5-1.0)
- `entropy_coef`: Entropy coefficient (typical: 0.01)

---

## Integration with MALib Infrastructure

### Instantiation and Configuration

Policy gradient algorithms are instantiated through the MALib scenario system:

```mermaid
graph LR
    subgraph "User Configuration"
        scenario_config["MARLScenario or PSROScenario<br/>algorithms Dict"]
    end
    
    subgraph "Training Infrastructure"
        agent_interface["IndependentAgent<br/>AgentInterface subclass"]
        training_mgr["TrainingManager<br/>Coordinates training"]
        strategy_spec["StrategySpec<br/>Policy factory & registry"]
    end
    
    subgraph "Policy & Trainer"
        policy_cls["Policy Class<br/>PGPolicy/A2CPolicy/PPOPolicy"]
        trainer_cls["Trainer Class<br/>PGTrainer/A2CTrainer/PPOTrainer"]
        policy_instance["Policy Instance<br/>Networks & state"]
        trainer_instance["Trainer Instance<br/>Optimization logic"]
    end
    
    scenario_config -->|"algorithms Dict"| agent_interface
    agent_interface --> training_mgr
    agent_interface --> strategy_spec
    
    training_mgr -->|instantiates| trainer_cls
    strategy_spec -->|creates| policy_cls
    
    policy_cls -->|__init__| policy_instance
    trainer_cls -->|receives| policy_instance
    trainer_cls -->|__init__| trainer_instance
```

**Sources:** [examples/run_gym.py:69-97](), Diagram 3 (Agent and Policy Architecture)

### Training Loop Integration

```mermaid
sequenceDiagram
    participant TM as TrainingManager
    participant Agent as IndependentAgent
    participant Trainer as PPOTrainer/A2CTrainer
    participant Policy as PPOPolicy/A2CPolicy
    participant PS as ParameterServer
    participant DS as OfflineDataset
    
    TM->>Agent: initialize(algorithms)
    Agent->>Policy: create policy instance
    Agent->>Trainer: create trainer instance
    Agent->>PS: register policy table
    
    loop Training Iteration
        Trainer->>DS: start_consumer_pipe()
        DS-->>Trainer: batch of experiences
        
        Trainer->>Policy: compute_action (evaluate)
        Policy-->>Trainer: actions, log_probs, values
        
        Trainer->>Trainer: compute advantages (GAE)
        Trainer->>Trainer: compute losses
        
        alt PPO
            loop K epochs
                Trainer->>Trainer: minibatch update
                Trainer->>Policy: gradient step
            end
        else A2C
            Trainer->>Policy: single gradient step
        end
        
        Trainer->>PS: set_weights(policy.state_dict())
        Trainer->>DS: end_consumer_pipe()
        
        Trainer-->>TM: training metrics
    end
```

**Sources:** Diagram 2 (PSRO Flow), Diagram 4 (Distributed Execution)

### Rollout and Data Collection

Policy gradient algorithms collect on-policy data through the rollout system:

```mermaid
graph TB
    subgraph "Rollout Worker System"
        rollout_mgr["RolloutWorkerManager<br/>Coordinates data collection"]
        inference_workers["InferenceWorkerSet<br/>Distributed policy execution"]
        vector_env["VectorEnv<br/>Parallel environments"]
    end
    
    subgraph "Data Flow"
        trajectories["Trajectories<br/>states, actions,<br/>rewards, dones,<br/>log_probs, values"]
        offline_ds["OfflineDataset Actor<br/>Experience storage<br/>& batching"]
    end
    
    subgraph "Policy Gradient Training"
        pg_trainer["PG/A2C/PPO Trainer<br/>Consumes batches<br/>Computes advantages<br/>Updates policy"]
    end
    
    subgraph "Parameter Synchronization"
        param_server["ParameterServer Actor<br/>Centralized weights"]
    end
    
    rollout_mgr --> inference_workers
    inference_workers --> vector_env
    vector_env -->|"step()"| trajectories
    trajectories --> offline_ds
    
    inference_workers <-->|"get_weights()"| param_server
    pg_trainer <-->|"consume batches"| offline_ds
    pg_trainer -->|"set_weights()"| param_server
```

**Sources:** Diagram 4 (Distributed Execution), Diagram 5 (Environment Integration)

---

## Network Architecture Configuration

### Model Configuration Structure

The `model_config` dictionary passed to policy constructors defines network architectures:

```python
model_config = {
    "actor": {
        "network": "mlp",           # Network type: "mlp", "rnn", "cnn"
        "layers": [64, 64],         # Hidden layer sizes
        "activation": "ReLU",       # Activation function
        "initialization": "orthogonal"
    },
    "critic": {
        "network": "mlp",
        "layers": [64, 64],
        "activation": "ReLU",
        "initialization": "orthogonal"
    },
    "share_backbone": False         # Share feature extraction
}
```

Common network types:
- **MLP**: Fully connected layers for flat observations
- **CNN**: Convolutional layers for image observations
- **RNN/LSTM**: Recurrent layers for sequential/partial observability

**Sources:** [malib/rl/common/policy.py:64-78]()

### Custom Configuration Parameters

The `custom_config` dictionary contains algorithm hyperparameters:

```python
custom_config = {
    # Device settings
    "use_cuda": True,
    "use_sde": False,               # State-dependent exploration
    
    # Preprocessing
    "preprocess_mode": "flatten",   # or "one_hot"
    
    # Algorithm-specific (example for PPO)
    "learning_rate": 3e-4,
    "gamma": 0.99,
    "gae_lambda": 0.95,
    "clip_range": 0.2,
    "n_epochs": 10,
    "batch_size": 2048,
    "minibatch_size": 64,
    "value_loss_coef": 0.5,
    "entropy_coef": 0.01,
    "max_grad_norm": 0.5,
    "target_kl": None,              # Early stopping threshold
    
    # Distribution settings
    "dist_kwargs": {
        "log_std_init": -2.0        # For continuous actions
    }
}
```

**Sources:** [malib/rl/common/policy.py:73-102](), [examples/run_gym.py:44-52]()

---

## Action Distribution Handling

### Discrete Action Spaces

For discrete action spaces (e.g., `spaces.Discrete`), policy gradient algorithms use categorical distributions:

```mermaid
graph LR
    obs["Observations<br/>preprocessed states"]
    actor["Actor Network<br/>MLP/CNN/RNN"]
    logits["Action Logits<br/>unnormalized scores"]
    dist["Categorical Distribution<br/>make_proba_distribution()"]
    action["Sampled Action<br/>or argmax for eval"]
    log_prob["Log Probability<br/>log π(a|s)"]
    
    obs --> actor
    actor --> logits
    logits --> dist
    dist --> action
    dist --> log_prob
```

The `dist_fn` is created in [malib/rl/common/policy.py:98-102]() using `make_proba_distribution()`.

### Continuous Action Spaces

For continuous action spaces (e.g., `spaces.Box`), algorithms typically use Gaussian distributions:

```mermaid
graph LR
    obs["Observations"]
    actor["Actor Network"]
    mean["Action Mean μ"]
    log_std["Log Std log(σ)<br/>learned or fixed"]
    dist["Gaussian Distribution<br/>N(μ, σ²)"]
    action["Sampled Action<br/>a ~ N(μ, σ²)"]
    log_prob["Log Probability<br/>log p(a|s)"]
    
    obs --> actor
    actor --> mean
    actor --> log_std
    mean --> dist
    log_std --> dist
    dist --> action
    dist --> log_prob
```

The distribution parameters are specified in `custom_config["dist_kwargs"]`.

**Sources:** [malib/rl/common/policy.py:98-102]()

---

## State Management and Serialization

### Registering Policy State

Policy components are registered using `register_state()` to enable serialization and parameter synchronization:

```python
# Example from policy __init__
self.actor = ActorNetwork(...)
self.critic = CriticNetwork(...)

# Register for state management
self.register_state(self.actor, "actor")
self.register_state(self.critic, "critic")

# Scalar values are wrapped in SimpleObject
self.global_step = 0
self.register_state(self.global_step, "global_step")
```

The `register_state()` method is defined in [malib/rl/common/policy.py:175-208]().

### State Dictionary Operations

```mermaid
graph TB
    subgraph "Serialization Flow"
        policy["Policy Instance"]
        state_dict["state_dict() method<br/>line 158-173"]
        state_handler["_state_handler_dict<br/>Registry of components"]
        serialized["Serialized Dict<br/>{'actor': {...}, 'critic': {...}}"]
    end
    
    subgraph "Deserialization Flow"
        loaded_dict["Loaded State Dict<br/>from ParameterServer"]
        load_method["load_state_dict() method<br/>line 148-156"]
        restored_policy["Updated Policy"]
    end
    
    policy --> state_dict
    state_dict --> state_handler
    state_handler --> serialized
    
    loaded_dict --> load_method
    load_method --> state_handler
    state_handler --> restored_policy
```

**Sources:** [malib/rl/common/policy.py:148-173]()

Key methods:
- `state_dict(device=None)`: Returns serializable state (optionally moved to CPU)
- `load_state_dict(state_dict)`: Loads state from dictionary
- `save(path, global_step)`: Saves to file
- `load(path)`: Loads from file

---

## Synchronization Strategies

Policy gradient algorithms support different synchronization modes for distributed training:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| **BSP** (Bulk Synchronous Parallel) | All workers synchronize after each update | Maximum gradient quality, slower |
| **ASP** (Async Parallel) | Workers update asynchronously | Maximum throughput, stale gradients |
| **BAP** (Bounded Async Parallel) | Bounded staleness threshold | Balance between BSP and ASP |

For on-policy algorithms like A2C and PPO, BSP is typically preferred to maintain sample quality.

**Sources:** Diagram 4 (Distributed Execution), section 3.3 reference

---

## Usage Patterns

### Single-Agent Gym Environment

Example configuration for gym environments (e.g., CartPole):

```python
from malib.runner import run
from malib.agent import IndependentAgent
from malib.scenarios.marl_scenario import MARLScenario
from malib.rl.ppo import PPOPolicy, PPOTrainer
from malib.rollout.envs.gym import env_desc_gen

# Algorithm configuration
algorithms = {
    "default": (
        PPOPolicy,
        PPOTrainer,
        {},  # model_config
        {    # custom_config
            "use_cuda": True,
            "learning_rate": 3e-4,
            "gamma": 0.99,
            "gae_lambda": 0.95,
            "clip_range": 0.2,
            "n_epochs": 10
        }
    )
}

# Training configuration
training_config = {
    "type": IndependentAgent,
    "trainer_config": {
        "total_timesteps": int(1e6),
        "use_cuda": True
    }
}

# Rollout configuration
rollout_config = {
    "fragment_length": 2000,
    "max_step": 200,
    "num_eval_episodes": 10,
    "num_threads": 2,
    "num_env_per_thread": 10
}

# Create and run scenario
env_description = env_desc_gen(env_id="CartPole-v1")
scenario = MARLScenario(
    name="ppo_gym",
    log_dir="./logs/",
    algorithms=algorithms,
    env_description=env_description,
    training_config=training_config,
    rollout_config=rollout_config,
    agent_mapping_func=lambda agent: agent
)

run(scenario)
```

**Sources:** [examples/run_gym.py:36-99]()

### Multi-Agent Environment

For multi-agent environments, each agent can use independent policy gradient learners:

```python
# Agent mapping function
def agent_mapping_func(agent_id):
    return "default"  # All agents use same algorithm

# Algorithms can differ per agent group
algorithms = {
    "team_1": (PPOPolicy, PPOTrainer, model_cfg, custom_cfg),
    "team_2": (A2CPolicy, A2CTrainer, model_cfg, custom_cfg)
}
```

Each agent maintains its own policy and is trained independently through `IndependentAgent`.

**Sources:** [examples/run_gym.py:67](), Diagram 3 (Agent Architecture)

---

## Performance Considerations

### Hyperparameter Sensitivity

Policy gradient algorithms have several critical hyperparameters:

1. **Learning Rate**: Too high causes instability; too low causes slow learning
   - PPO: 3e-4 (typical)
   - A2C: 7e-4 (typical)
   
2. **Batch Size**: Larger batches provide more stable gradients but slower updates
   - PPO: 2048-4096 (typical)
   - A2C: 5-20 steps × num_workers
   
3. **GAE Lambda**: Controls bias-variance tradeoff
   - Higher (0.95-0.99): Lower variance, more bias
   - Lower (0.9-0.95): Higher variance, less bias
   
4. **Entropy Coefficient**: Encourages exploration
   - Start higher (0.01-0.1), decay over time
   
5. **PPO Clip Range**: Controls policy update magnitude
   - Too large: Unstable updates
   - Too small: Slow learning
   - Typical: 0.1-0.3

### Computational Efficiency

```mermaid
graph TB
    subgraph "Performance Optimizations"
        vectorized["Vectorized Environments<br/>Parallel rollout collection"]
        gpu["GPU Acceleration<br/>use_cuda=True"]
        batch_norm["Batch Processing<br/>Efficient tensor operations"]
        grad_accum["Gradient Accumulation<br/>Large effective batch size"]
    end
    
    subgraph "Bottlenecks"
        rollout_wait["Rollout waiting<br/>Synchronization overhead"]
        data_transfer["Data transfer<br/>CPU↔GPU, Actor↔Learner"]
        gradient_comp["Gradient computation<br/>Multiple epochs (PPO)"]
    end
    
    vectorized -.mitigates.-> rollout_wait
    gpu -.mitigates.-> gradient_comp
    batch_norm -.mitigates.-> data_transfer
```

**Sources:** Diagram 4 (Distributed Execution), [malib/rl/common/policy.py:80-82]()

---

## Debugging and Monitoring

### Key Metrics to Track

Policy gradient training should monitor:

1. **Policy Loss**: Should decrease over time
2. **Value Loss**: Should stabilize after initial decrease
3. **Entropy**: Should decrease gradually (increased exploitation)
4. **Explained Variance**: Should be high (0.7-1.0) indicating good value estimates
5. **KL Divergence**: Should remain small for PPO (< 0.01-0.02)
6. **Clip Fraction**: Proportion of updates that hit PPO clip boundary
7. **Episode Reward**: Primary performance metric

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Policy collapse | Entropy drops to 0 early | Increase entropy coefficient |
| Instability | Reward variance increases | Decrease learning rate, increase clip range |
| Slow learning | Reward plateaus | Increase learning rate, check advantage normalization |
| Poor value estimates | Low explained variance | Increase value_loss_coef, check network capacity |
| Gradient explosion | NaN losses | Enable gradient clipping (max_grad_norm) |

**Sources:** Inferred from standard RL debugging practices

---

## Summary

Policy gradient algorithms in MALib provide a flexible foundation for both single-agent and multi-agent reinforcement learning:

- **PG**: Simple baseline for episodic tasks
- **A2C**: Synchronous actor-critic for stable learning
- **PPO**: Robust default choice with trust region constraints

All algorithms:
- Inherit from common `Policy` and `Trainer` base classes
- Support both discrete and continuous action spaces
- Integrate seamlessly with MALib's distributed infrastructure
- Use the ParameterServer for weight synchronization
- Consume data from OfflineDataset
- Are configured through scenario definitions

For algorithm selection guidance:
- Start with **PPO** for most tasks (robust, sample efficient)
- Use **A2C** for faster iteration cycles (simpler, fewer hyperparameters)
- Use **PG** for educational purposes or very simple domains

**Sources:** Diagram 1 (Overall Framework), Diagram 6 (Algorithm Ecosystem), [examples/run_gym.py:1-100]()

---

# Page: Multi-Agent Algorithms

# Multi-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/imgs/architecture3.png](docs/imgs/architecture3.png)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.rl.rst](docs/source/api/malib.rl.rst)
- [docs/source/api/malib.rollout.envs.pettingzoo.rst](docs/source/api/malib.rollout.envs.pettingzoo.rst)
- [docs/source/api/malib.rollout.envs.sc2.rst](docs/source/api/malib.rollout.envs.sc2.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)

</details>



## Purpose and Scope

This document describes the multi-agent specific reinforcement learning algorithms implemented in MALib, including COMA (Counterfactual Multi-Agent Policy Gradients), MAPPO (Multi-Agent Proximal Policy Optimization), and MADDPG (Multi-Agent Deep Deterministic Policy Gradient). These algorithms are designed specifically for multi-agent scenarios and typically employ centralized training with decentralized execution (CTDE) paradigms.

For single-agent value-based algorithms (DQN, QMIX), see [Value-Based Algorithms](#5.1). For single-agent policy gradient methods (PG, A2C, PPO), see [Policy Gradient Algorithms](#5.2). For the overall algorithm library structure, see [Algorithm Library](#5).

---

## Multi-Agent Algorithm Characteristics

Multi-agent algorithms in MALib distinguish themselves from single-agent methods through several key architectural patterns:

**Centralized Training with Decentralized Execution (CTDE)**: During training, algorithms have access to global state information and actions of all agents. At execution time, each agent operates independently using only local observations.

**Credit Assignment**: Multi-agent algorithms must solve the credit assignment problem—determining each agent's contribution to the team's success or failure. This is typically addressed through counterfactual reasoning (COMA) or value factorization (QMIX).

**Coordination Mechanisms**: These algorithms include explicit mechanisms for learning coordinated behaviors, often through shared critics, centralized value functions, or communication channels.

### Algorithm Organization

```mermaid
graph TB
    subgraph "malib.rl Package Structure"
        COMMON["malib.rl.common<br/>Policy, Trainer<br/>Base Classes"]
        
        subgraph "Multi-Agent Algorithms"
            COMA["malib.rl.coma<br/>Counterfactual MA<br/>COMAPolicy, COMATrainer"]
            MAPPO["malib.rl.mappo<br/>Multi-Agent PPO<br/>MAPPOPolicy, MAPPOTrainer"]
            MADDPG["malib.rl.maddpg<br/>Multi-Agent DDPG<br/>MADDPGPolicy, MADDPGTrainer"]
        end
        
        subgraph "Supporting Components"
            CRITIC["Critics<br/>COMACritic<br/>Centralized Value Nets"]
            DIST["Distributions<br/>Action Sampling"]
            PREPROC["Preprocessors<br/>Observation Processing"]
        end
    end
    
    COMMON --> COMA
    COMMON --> MAPPO
    COMMON --> MADDPG
    
    COMA --> CRITIC
    MAPPO --> CRITIC
    MADDPG --> CRITIC
    
    COMA --> DIST
    MAPPO --> DIST
    MADDPG --> DIST
    
    COMA --> PREPROC
    MAPPO --> PREPROC
    MADDPG --> PREPROC
```

**Sources**: [malib/rl/:1-100](), [docs/source/api/malib.rl.rst:1-27](), [docs/source/api/malib.rl.coma.rst:1-27]()

---

## COMA (Counterfactual Multi-Agent Policy Gradients)

COMA addresses the credit assignment problem in cooperative multi-agent settings through counterfactual reasoning. It uses a centralized critic that computes counterfactual baselines to determine each agent's contribution to the team reward.

### Architecture

```mermaid
graph TB
    subgraph "COMA Components"
        POL["COMAPolicy<br/>malib.rl.coma.policy<br/>Decentralized Actor"]
        TRAINER["COMATrainer<br/>malib.rl.coma.trainer<br/>Training Logic"]
        CRITIC["COMACritic<br/>malib.rl.coma.critic<br/>Centralized Critic"]
    end
    
    subgraph "Training Data Flow"
        OBS["Local Observations<br/>Per-Agent"]
        GLOBAL["Global State<br/>All Agent Info"]
        ACTIONS["Agent Actions<br/>a1, a2, ..., an"]
        REWARDS["Team Rewards"]
    end
    
    subgraph "Counterfactual Computation"
        CF_BASELINE["Counterfactual Baseline<br/>Q(s, (a-i, u'i))"]
        ADVANTAGE["Advantage<br/>A(s, a) = Q(s,a) - baseline"]
    end
    
    OBS --> POL
    POL --> ACTIONS
    
    GLOBAL --> CRITIC
    ACTIONS --> CRITIC
    CRITIC --> CF_BASELINE
    
    REWARDS --> ADVANTAGE
    CF_BASELINE --> ADVANTAGE
    ADVANTAGE --> TRAINER
    
    TRAINER --> POL
```

**Sources**: [docs/source/api/malib.rl.coma.rst:1-27]()

### Key Components

| Component | File Location | Responsibility |
|-----------|---------------|----------------|
| `COMAPolicy` | `malib/rl/coma/policy.py` | Decentralized policy network for individual agents |
| `COMATrainer` | `malib/rl/coma/trainer.py` | Training loop with counterfactual advantage estimation |
| `COMACritic` | `malib/rl/coma/critic.py` | Centralized critic network computing Q-values |

### Counterfactual Reasoning

COMA's distinguishing feature is its counterfactual baseline computation:

1. **Standard Q-Value**: `Q(s, a)` evaluates the joint action of all agents
2. **Counterfactual Baseline**: `Q(s, (a_-i, u'_i))` evaluates what would happen if agent `i` took a different action `u'_i` while others kept their actions
3. **Advantage**: `A_i(s, a) = Q(s, a) - Σ_u' π_i(u'|o_i) Q(s, (a_-i, u'))`

This advantage function isolates agent `i`'s contribution by comparing the actual outcome with the expected outcome if agent `i` acted randomly.

**Sources**: [malib/rl/coma/:1-100](), [docs/source/api/malib.rl.coma.rst:12-27]()

---

## MAPPO (Multi-Agent Proximal Policy Optimization)

MAPPO extends PPO to multi-agent scenarios by using a centralized value function during training while maintaining decentralized policies for execution. It inherits PPO's stability through clipped policy updates and multiple epochs of mini-batch training.

### Architecture

```mermaid
graph TB
    subgraph "MAPPO Components"
        POL["MAPPOPolicy<br/>malib.rl.mappo.policy<br/>Actor Network"]
        TRAINER["MAPPOTrainer<br/>malib.rl.mappo.trainer<br/>PPO-style Updates"]
        CRITIC["Centralized Critic<br/>Value Function V(s)"]
    end
    
    subgraph "PPO Mechanism"
        RATIO["Probability Ratio<br/>π_new / π_old"]
        CLIP["Clipped Objective<br/>min(ratio*A, clip(ratio)*A)"]
        VALUE["Value Loss<br/>(V - R)²"]
    end
    
    subgraph "Training Features"
        GAE["Generalized Advantage<br/>Estimation (GAE)"]
        MINIBATCH["Mini-Batch Updates<br/>Multiple Epochs"]
        NORM["Advantage Normalization"]
    end
    
    POL --> RATIO
    RATIO --> CLIP
    CRITIC --> VALUE
    
    CLIP --> TRAINER
    VALUE --> TRAINER
    
    GAE --> TRAINER
    MINIBATCH --> TRAINER
    NORM --> TRAINER
    
    TRAINER --> POL
    TRAINER --> CRITIC
```

**Sources**: [malib/rl/mappo/:1-100]()

### Key Features

**Centralized Critic with Global State**: During training, the critic has access to the global state `s` (all agent observations concatenated), enabling better credit assignment:

```
V(s) = V([o_1, o_2, ..., o_n, additional_state_info])
```

**Decentralized Policy Execution**: Each agent's policy only uses its local observation:

```
π_i(a_i | o_i) - operates independently at execution time
```

**PPO Clipping for Stability**: Policy updates are constrained to prevent destructive updates:

```
L^CLIP = E[min(r_t(θ)Â_t, clip(r_t(θ), 1-ε, 1+ε)Â_t)]
```

### Component Mapping

| Component | Purpose | Training Access | Execution Access |
|-----------|---------|-----------------|------------------|
| Actor Network | Generate actions | Local observation | Local observation |
| Critic Network | Estimate value | Global state | Not used |
| GAE | Compute advantages | Full trajectory | Not used |

**Sources**: [malib/rl/mappo/:1-100]()

---

## MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent continuous action spaces using centralized critics with decentralized actors. Each agent has its own actor-critic pair, but critics observe all agents' actions during training.

### Architecture

```mermaid
graph TB
    subgraph "Agent 1"
        A1["Actor_1<br/>μ_1(o_1)"]
        C1["Critic_1<br/>Q_1(s, a_1, ..., a_n)"]
    end
    
    subgraph "Agent 2"
        A2["Actor_2<br/>μ_2(o_2)"]
        C2["Critic_2<br/>Q_2(s, a_1, ..., a_n)"]
    end
    
    subgraph "Agent N"
        AN["Actor_N<br/>μ_N(o_N)"]
        CN["Critic_N<br/>Q_N(s, a_1, ..., a_n)"]
    end
    
    subgraph "Training Information"
        OBS["Observations<br/>o_1, o_2, ..., o_n"]
        ACTIONS["All Actions<br/>a_1, a_2, ..., a_n"]
        STATE["Global State s"]
    end
    
    subgraph "Target Networks"
        TA1["Target Actor_1<br/>μ'_1"]
        TC1["Target Critic_1<br/>Q'_1"]
    end
    
    OBS --> A1
    OBS --> A2
    OBS --> AN
    
    A1 --> ACTIONS
    A2 --> ACTIONS
    AN --> ACTIONS
    
    STATE --> C1
    ACTIONS --> C1
    STATE --> C2
    ACTIONS --> C2
    STATE --> CN
    ACTIONS --> CN
    
    A1 -.soft_update.-> TA1
    C1 -.soft_update.-> TC1
```

**Sources**: [malib/rl/maddpg/:1-100]()

### Key Characteristics

**Per-Agent Critic with Global Information**: Each agent maintains its own critic that sees:
- Global state information
- Actions of all agents: `Q_i(s, a_1, a_2, ..., a_n)`
- This allows agents to reason about others' behaviors

**Decentralized Deterministic Policies**: Each actor only uses local observation:
```
a_i = μ_i(o_i) + noise
```

**Centralized Training**: Critics use full information during training:
```
L_i = E[(Q_i(s, a_1, ..., a_n) - y_i)²]
where y_i = r_i + γ Q'_i(s', μ'_1(o'_1), ..., μ'_n(o'_n))
```

### Training Process

1. **Sample Experience**: Collect trajectories with all agents' observations and actions
2. **Critic Update**: Update each critic using all agents' actions and global state
3. **Actor Update**: Update each actor using gradient from its own critic
4. **Target Network Update**: Soft update of target networks for stability

| Update Type | Input | Output |
|-------------|-------|--------|
| Critic | (s, a_1, ..., a_n, r, s') | Q-value prediction |
| Actor | o_i | Action a_i |
| Target Networks | Current networks | Slowly tracking networks |

**Sources**: [malib/rl/maddpg/:1-100]()

---

## Integration with MALib Framework

Multi-agent algorithms integrate into MALib through the standard `Policy` and `Trainer` abstractions, with additional support for centralized training mechanisms.

### Policy and Trainer Architecture

```mermaid
graph TB
    subgraph "Agent Management"
        AGENT_IF["AgentInterface<br/>malib.agent.agent_interface<br/>Manages Training"]
        INDEP["IndependentAgent<br/>malib.agent.indepdent_agent<br/>Implementation"]
        SPEC["StrategySpec<br/>Policy Registry"]
    end
    
    subgraph "Multi-Agent Policies"
        COMA_POL["COMAPolicy"]
        MAPPO_POL["MAPPOPolicy"]
        MADDPG_POL["MADDPGPolicy"]
        BASE_POL["Policy Base Class<br/>malib.rl.common.policy"]
    end
    
    subgraph "Multi-Agent Trainers"
        COMA_TR["COMATrainer"]
        MAPPO_TR["MAPPOTrainer"]
        MADDPG_TR["MADDPGTrainer"]
        BASE_TR["Trainer Base Class<br/>malib.rl.common.trainer"]
    end
    
    subgraph "Backend Services"
        PS["ParameterServer<br/>Weight Storage"]
        DS["OfflineDataset<br/>Experience Replay"]
    end
    
    AGENT_IF --> INDEP
    INDEP --> SPEC
    SPEC --> COMA_POL
    SPEC --> MAPPO_POL
    SPEC --> MADDPG_POL
    
    BASE_POL --> COMA_POL
    BASE_POL --> MAPPO_POL
    BASE_POL --> MADDPG_POL
    
    BASE_TR --> COMA_TR
    BASE_TR --> MAPPO_TR
    BASE_TR --> MADDPG_TR
    
    COMA_POL --> COMA_TR
    MAPPO_POL --> MAPPO_TR
    MADDPG_POL --> MADDPG_TR
    
    INDEP <--> PS
    INDEP <--> DS
```

**Sources**: [malib/agent/:1-100](), [malib/rl/common/:1-100]()

### Training Data Flow

Multi-agent algorithms require special handling for centralized training information:

```mermaid
sequenceDiagram
    participant ENV as Environment
    participant ROLLOUT as RolloutWorker
    participant DS as OfflineDataset
    participant AGENT as IndependentAgent
    participant TRAINER as Multi-Agent Trainer
    participant POLICY as Policy
    participant PS as ParameterServer
    
    ENV->>ROLLOUT: Multi-agent observations
    ROLLOUT->>ROLLOUT: Collect (o_i, a_i, r_i, s)
    ROLLOUT->>DS: Store trajectories<br/>with global state
    
    AGENT->>DS: Request training batch
    DS->>AGENT: Batch with centralized info
    
    AGENT->>TRAINER: train(batch)
    activate TRAINER
    
    TRAINER->>TRAINER: Process global state
    TRAINER->>TRAINER: Compute critic targets
    TRAINER->>TRAINER: Update networks
    
    TRAINER->>POLICY: Update weights
    deactivate TRAINER
    
    AGENT->>PS: Push updated weights
    PS->>ROLLOUT: Sync for inference
```

**Sources**: [malib/agent/:1-100](), [malib/rollout/:1-100]()

### Configuration and Instantiation

Algorithms are configured through the scenario's `algorithms` dictionary:

```python
# Example configuration structure
algorithms = {
    "MAPPO": {
        "model_config": {
            "hidden_sizes": [256, 256],
            "activation": "ReLU",
            "critic_uses_global_state": True  # CTDE
        },
        "optimizer_config": {
            "lr": 3e-4
        },
        "custom_config": {
            "use_gae": True,
            "gae_lambda": 0.95,
            "clip_param": 0.2,
            "entropy_coef": 0.01
        }
    }
}
```

The framework instantiates these components through:

1. **StrategySpec**: Creates policy instances from configuration
2. **AgentInterface**: Manages policy lifecycle and training coordination
3. **TrainingManager**: Orchestrates training across multiple agents

**Sources**: [malib/scenarios/:1-100](), [malib/agent/agent_interface.py:1-100]()

---

## Common Patterns and Components

### Centralized Critics

All three multi-agent algorithms use centralized critics with different architectures:

| Algorithm | Critic Input | Critic Output | Usage |
|-----------|--------------|---------------|-------|
| COMA | Global state + all actions | Q(s, a_1, ..., a_n) | Counterfactual baseline |
| MAPPO | Global state | V(s) | Value estimate for GAE |
| MADDPG | Global state + all actions | Q_i(s, a_1, ..., a_n) | Per-agent Q-value |

### Observation Preprocessing

Multi-agent algorithms typically use preprocessors to handle:
- Variable-length observation spaces
- Partial observability
- Communication channels
- Entity-based observations

Located in `malib/rl/common/` and shared across algorithms.

### Action Distributions

Different algorithms require different action sampling:

- **COMA**: Categorical distributions for discrete actions
- **MAPPO**: Categorical or Gaussian distributions depending on action space
- **MADDPG**: Deterministic actions with exploration noise

### Network Architectures

Common network patterns across multi-agent algorithms:

**Actor Networks**:
- Input: Local observation `o_i`
- Hidden layers: Typically 2-3 layers with 64-256 units
- Output: Action logits (discrete) or mean/std (continuous)

**Critic Networks**:
- Input: Global state `s` (concatenated observations)
- Hidden layers: Typically larger than actor (128-512 units)
- Output: Value estimate or Q-value

**Sources**: [malib/rl/common/:1-100](), [malib/utils/preprocessor.py:1-100]()

---

## Algorithm Selection Guide

| Scenario | Recommended Algorithm | Rationale |
|----------|----------------------|-----------|
| Cooperative, Discrete Actions | COMA or MAPPO | COMA excels at credit assignment; MAPPO more stable |
| Cooperative, Continuous Actions | MADDPG or MAPPO | MADDPG for deterministic control; MAPPO for exploration |
| Mixed Cooperative-Competitive | MADDPG | Per-agent critics handle competing objectives |
| Large-Scale (>10 agents) | MAPPO | Better scalability with parameter sharing |
| Sample Efficiency Priority | MADDPG | Off-policy learning reuses data |
| Training Stability Priority | MAPPO | PPO clipping prevents destructive updates |

### Hyperparameter Considerations

**COMA**:
- Requires careful critic learning rate tuning
- Counterfactual computation scales with action space size

**MAPPO**:
- Clip parameter (typically 0.1-0.3) controls update magnitude
- GAE lambda (typically 0.9-0.99) balances bias-variance

**MADDPG**:
- Target network update rate (typically 0.01-0.05)
- Exploration noise schedule crucial for convergence

**Sources**: [malib/rl/coma/:1-100](), [malib/rl/mappo/:1-100](), [malib/rl/maddpg/:1-100]()

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/common/strategy_spec.py](malib/common/strategy_spec.py)
- [malib/rollout/inference/ray/server.py](malib/rollout/inference/ray/server.py)
- [malib/runner.py](malib/runner.py)

</details>



## Purpose and Scope

This page provides an overview of MALib's Ray actor-based backend services that enable distributed coordination across the training infrastructure. These services form the backbone of MALib's parallel training capabilities by providing centralized parameter storage, experience replay management, and distributed policy evaluation.

The three core backend services are:
- **ParameterServer**: Centralized weight storage and synchronization ([detailed documentation](#6.1))
- **OfflineDataset**: Experience replay and data pipeline management ([detailed documentation](#6.2))  
- **InferenceWorkerSet**: Distributed policy evaluation and action computation ([detailed documentation](#6.3))

For information about how these services are used during training, see [Training Infrastructure](#3). For details on distributed execution architecture, see [Distributed Execution with Ray](#3.2).

---

## Backend Services Architecture

Backend services are implemented as Ray actors that provide cluster-wide coordination. They are initialized at the start of training and accessed by name across all worker nodes.

**Backend Services Integration**

```mermaid
graph TB
    subgraph "Ray Cluster"
        HEAD["Ray Head Node<br/>Orchestration"]
        
        subgraph "Named Backend Actors"
            PS["ParameterServer<br/>settings.PARAMETER_SERVER_ACTOR"]
            DS["OfflineDataset<br/>settings.OFFLINE_DATASET_ACTOR"]
        end
        
        subgraph "Training Actors"
            AGENT1["AgentInterface<br/>Training Worker"]
            AGENT2["AgentInterface<br/>Training Worker"]
        end
        
        subgraph "Rollout System"
            ROLLOUT_MGR["RolloutWorkerManager"]
            INF_SET["RayInferenceWorkerSet"]
        end
    end
    
    AGENT1 -->|"create_table()<br/>set_weights()<br/>get_weights()"| PS
    AGENT2 -->|"create_table()<br/>set_weights()<br/>get_weights()"| PS
    
    AGENT1 -->|"start_consumer_pipe()<br/>end_consumer_pipe()"| DS
    AGENT2 -->|"start_consumer_pipe()<br/>end_consumer_pipe()"| DS
    
    ROLLOUT_MGR -->|"add()<br/>lock/unlock"| DS
    INF_SET -->|"get_weights()"| PS
    
    HEAD -.manages.-> PS
    HEAD -.manages.-> DS
```

**Sources**: [malib/agent/agent_interface.py:43-44](), [malib/runner.py:34-57](), [malib/rollout/inference/ray/server.py:44]()

---

## Service Initialization

Backend services are initialized by the runner before any training or rollout workers are created. The `start_servers()` function creates both backend actors as named Ray actors.

**Service Initialization Flow**

```mermaid
sequenceDiagram
    participant Runner as malib.runner
    participant Ray as Ray Cluster
    participant PS as ParameterServer
    participant DS as OfflineDataset
    participant Scenario as Scenario
    
    Runner->>Ray: ray.init()
    Runner->>Runner: start_servers()
    
    Runner->>PS: OfflineDataset.as_remote(num_cpus=0)<br/>.options(name, max_concurrency=100)<br/>.remote(table_capacity)
    PS-->>Runner: offline_dataset_server
    Runner->>PS: offline_dataset_server.start()
    
    Runner->>DS: ParameterServer.as_remote(num_cpus=1)<br/>.options(name, max_concurrency=100)<br/>.remote()
    DS-->>Runner: parameter_server
    Runner->>DS: parameter_server.start()
    
    Runner->>Scenario: scenario.parameter_server = parameter_server
    Runner->>Scenario: scenario.offline_dataset_server = offline_dataset_server
    
    Note over Scenario: Scenario execution plan can now<br/>use backend services
```

**Sources**: [malib/runner.py:34-57](), [malib/runner.py:60-94]()

The initialization logic in [malib/runner.py:34-57]() shows:

```python
def start_servers(data_table_capacity: int = 100000):
    try:
        offline_dataset_server = (
            OfflineDataset.as_remote(num_cpus=0)
            .options(name=settings.OFFLINE_DATASET_ACTOR, max_concurrency=100)
            .remote(table_capacity=data_table_capacity)
        )
        ray.get(offline_dataset_server.start.remote())
    except ValueError:
        Logger.warning("detected existing offline dataset server")
        offline_dataset_server = ray.get_actor(settings.OFFLINE_DATASET_ACTOR)
```

Both services are created with:
- **Named actors** using `settings.PARAMETER_SERVER_ACTOR` and `settings.OFFLINE_DATASET_ACTOR` for cluster-wide discovery
- **High concurrency** (`max_concurrency=100`) to handle many simultaneous requests
- **Error handling** to detect and reuse existing servers

**Sources**: [malib/runner.py:34-57]()

---

## Resource Configuration

Backend services are configured with specific resource requirements to optimize their roles:

| Service | CPUs | GPUs | Max Concurrency | Purpose |
|---------|------|------|-----------------|---------|
| `OfflineDataset` | 0 | 0 | 100 | Pure I/O operations, memory-based storage |
| `ParameterServer` | 1 | 0 | 100 | CPU for parameter serialization/deserialization |
| `RayInferenceWorkerSet` | Variable | Optional | N/A | Depends on policy evaluation needs |

The `OfflineDataset` uses 0 CPUs because it primarily performs memory operations and queue management. The `ParameterServer` uses 1 CPU to handle parameter serialization and deserialization operations efficiently.

**Sources**: [malib/runner.py:37-38](), [malib/runner.py:48-49]()

---

## Client Connection Pattern

Training and rollout workers connect to backend services by name after they are initialized. The `AgentInterface` provides a `connect()` method that establishes connections with retry logic.

**Connection Pattern**

```mermaid
graph TB
    subgraph "Agent Initialization"
        AGENT_INIT["AgentInterface.__init__()"]
        CONNECT["connect(max_tries=10)"]
    end
    
    subgraph "Service Discovery"
        GET_PS["ray.get_actor(parameter_server_ref)"]
        GET_DS["ray.get_actor(dataset_server_ref)"]
    end
    
    subgraph "Usage"
        ADD_POL["add_policies()"]
        TRAIN["train()"]
        PUSH["push() / pull()"]
    end
    
    AGENT_INIT -->|"_parameter_server = None<br/>_offline_dataset = None"| CONNECT
    CONNECT -->|"retry up to max_tries"| GET_PS
    CONNECT -->|"retry up to max_tries"| GET_DS
    
    GET_PS -->|"sets _parameter_server"| ADD_POL
    GET_DS -->|"sets _offline_dataset"| ADD_POL
    
    ADD_POL --> TRAIN
    TRAIN --> PUSH
```

**Sources**: [malib/agent/agent_interface.py:160-188](), [malib/agent/agent_interface.py:135-136]()

The connection logic in [malib/agent/agent_interface.py:160-188]() implements retry logic:

```python
def connect(
    self,
    max_tries: int = 10,
    dataset_server_ref: str = None,
    parameter_server_ref: str = None,
):
    parameter_server_ref = parameter_server_ref or settings.PARAMETER_SERVER_ACTOR
    dataset_server_ref = dataset_server_ref or settings.OFFLINE_DATASET_ACTOR

    while max_tries > 0:
        try:
            if self._parameter_server is None:
                self._parameter_server = ray.get_actor(parameter_server_ref)
            if self._offline_dataset is None:
                self._offline_dataset = ray.get_actor(dataset_server_ref)
            break
        except Exception as e:
            Logger.debug(f"{e}")
            max_tries -= 1
            time.sleep(1)
            continue
```

**Sources**: [malib/agent/agent_interface.py:160-188]()

---

## Service Integration Patterns

Backend services integrate with different components of the training infrastructure through well-defined patterns:

### Training Agent Integration

`AgentInterface` instances interact with both backend services during training:

**Parameter Server Integration**:
- [malib/agent/agent_interface.py:211-218](): Creates tables and initializes weights when adding new policies
- [malib/agent/agent_interface.py:246-260](): Pushes updated weights after training steps (`push()`)
- [malib/agent/agent_interface.py:261-277](): Pulls latest weights before evaluation (`pull()`)
- [malib/agent/agent_interface.py:309-319](): Syncs parameters after each training epoch

**Offline Dataset Integration**:
- [malib/agent/agent_interface.py:347-356](): Requests data batches via `start_consumer_pipe()`
- [malib/agent/agent_interface.py:359](): Retrieves batches from the data queue
- [malib/agent/agent_interface.py:380-382](): Closes the data pipeline via `end_consumer_pipe()`

**Sources**: [malib/agent/agent_interface.py:190-397]()

### Inference Worker Integration

`RayInferenceWorkerSet` primarily interacts with the `ParameterServer`:

- [malib/rollout/inference/ray/server.py:72](): Stores reference to parameter server during initialization
- [malib/rollout/inference/ray/server.py:135-142](): Fetches latest policy weights before computing actions
- [malib/rollout/inference/ray/server.py:178-183](): Creates new policy instances using `StrategySpec`

**Sources**: [malib/rollout/inference/ray/server.py:50-200]()

---

## Data Flow Through Backend Services

The following diagram illustrates how data flows through backend services during a typical training iteration:

**Training Iteration Data Flow**

```mermaid
sequenceDiagram
    participant Rollout as RolloutWorkerManager
    participant Inf as RayInferenceWorkerSet
    participant PS as ParameterServer
    participant DS as OfflineDataset
    participant Agent as AgentInterface
    
    Note over Rollout: Episode Collection
    Rollout->>Inf: compute_action(dataframes)
    Inf->>PS: get_weights(spec_id, spec_policy_id)
    PS-->>Inf: weights
    Inf->>Inf: policy.compute_action()
    Inf-->>Rollout: action dataframes
    
    Rollout->>Rollout: simulate environment
    Rollout->>DS: add(data_request_identifier, batch)
    
    Note over Agent: Training Loop
    Agent->>DS: start_consumer_pipe(name, batch_size)
    DS-->>Agent: (pipe_id, queue)
    
    loop Training Steps
        Agent->>DS: queue.get()
        DS-->>Agent: batch_info
        Agent->>Agent: multiagent_post_process()
        Agent->>Agent: trainer(batch)
        Agent->>PS: set_weights(spec_id, spec_policy_id, state_dict)
    end
    
    Agent->>DS: end_consumer_pipe(identifier)
```

**Sources**: [malib/agent/agent_interface.py:321-390](), [malib/rollout/inference/ray/server.py:95-176]()

---

## Named Actor Discovery

Backend services use Ray's named actor feature for cluster-wide discovery. Actor names are defined in the `settings` module:

- `settings.PARAMETER_SERVER_ACTOR`: Name for the parameter server actor
- `settings.OFFLINE_DATASET_ACTOR`: Name for the offline dataset actor

Workers discover services using `ray.get_actor(name)`, which returns a reference to the named actor regardless of which node it runs on. This enables:

1. **Location transparency**: Workers don't need to know which node hosts the service
2. **Single instance**: Only one instance of each service exists per cluster
3. **Fault detection**: `ValueError` is raised if the named actor doesn't exist

**Sources**: [malib/runner.py:34-57](), [malib/agent/agent_interface.py:174-182]()

---

## Service Lifecycle Management

Backend services follow this lifecycle:

1. **Initialization**: Created by `start_servers()` in [malib/runner.py:34-57]()
2. **Registration**: Named using Ray's actor naming feature
3. **Connection**: Workers connect via `ray.get_actor()`
4. **Operation**: Services handle concurrent requests with `max_concurrency=100`
5. **Shutdown**: Terminated when Ray cluster shuts down

Error handling ensures idempotent initialization - if services already exist, the runner reuses them rather than failing:

```python
try:
    offline_dataset_server = (
        OfflineDataset.as_remote(num_cpus=0)
        .options(name=settings.OFFLINE_DATASET_ACTOR, max_concurrency=100)
        .remote(table_capacity=data_table_capacity)
    )
except ValueError:
    Logger.warning("detected existing offline dataset server")
    offline_dataset_server = ray.get_actor(settings.OFFLINE_DATASET_ACTOR)
```

**Sources**: [malib/runner.py:34-57]()

---

## Detailed Documentation

For detailed information about each backend service:

- **[Parameter Server](#6.1)**: Weight storage, synchronization strategies, table management
- **[Offline Dataset](#6.2)**: Experience replay, data pipeline architecture, producer-consumer patterns
- **[Inference Workers](#6.3)**: Policy evaluation, action computation, distributed inference

For information about how these services are used in training workflows, see [Training Infrastructure](#3) and [Runner and Orchestration](#3.1).

---

# Page: Parameter Server

# Parameter Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/runner.py](malib/runner.py)

</details>



This document describes the **Parameter Server** subsystem in MALib, focusing on its role as a centralized, distributed service for policy weight storage and synchronization. It covers the system's purpose, architecture, main code entities, and its interactions with other components in the MALib framework.

For information about the other backend services, see [Offline Dataset](#6.2) and [Inference Workers](#6.3). For a broader overview of backend services, see [Backend Services](#6).

---

## Purpose and Scope

The Parameter Server in MALib is a Ray actor-based backend service that provides centralized storage and synchronization of neural network weights (parameters) for policies used by agents and inference workers. It enables distributed training and evaluation by allowing multiple agents and workers to push and pull policy weights efficiently and consistently across a Ray cluster.

This document covers:

- The architectural role of the Parameter Server in distributed training.
- The main code entities and their responsibilities.
- How agents and workers interact with the Parameter Server.
- Deployment and concurrency considerations.

---

## Architectural Role

The Parameter Server is a singleton Ray actor (`ParameterServer`) that acts as the authoritative source of truth for all policy weights in a MALib experiment. It is responsible for:

- Storing the latest state dictionaries for all registered policies.
- Handling concurrent requests from multiple agents and inference workers to set or get weights.
- Supporting synchronization strategies (e.g., BSP, ASP, BAP) by providing consistent parameter access.

The Parameter Server is started automatically by the orchestration layer (`malib.runner`) and is accessible cluster-wide by name.

### Diagram: Parameter Server in Distributed Training

```mermaid
graph TB
    subgraph "Ray Cluster"
        PARAM_SERVER["ParameterServer (malib.backend.parameter_server.ParameterServer)"]
        AGENT1["AgentInterface (malib.agent.agent_interface.AgentInterface)"]
        AGENT2["AgentInterface (malib.agent.agent_interface.AgentInterface)"]
        INFER1["InferenceWorkerSet"]
        INFER2["InferenceWorkerSet"]
    end

    AGENT1 -- "set_weights()/get_weights()" --> PARAM_SERVER
    AGENT2 -- "set_weights()/get_weights()" --> PARAM_SERVER
    INFER1 -- "get_weights()" --> PARAM_SERVER
    INFER2 -- "get_weights()" --> PARAM_SERVER
```
**Sources:**  
- [malib/agent/agent_interface.py:43-319]()
- [malib/runner.py:31-55]()

---

## Main Code Entities

The Parameter Server is implemented as a Ray actor class in `malib.backend.parameter_server.ParameterServer`. It exposes a set of remote methods for table management and parameter synchronization.

### Key Methods

| Method Name         | Description                                                      | Referenced In                |
|---------------------|------------------------------------------------------------------|------------------------------|
| `create_table`      | Registers a new policy table for a given strategy spec.          | AgentInterface, Runner       |
| `set_weights`       | Stores the state dict for a specific policy.                     | AgentInterface               |
| `get_weights`       | Retrieves the state dict for a specific policy.                  | AgentInterface, Inference    |
| `start`             | Initializes the server (called at startup).                      | Runner                       |

These methods are invoked by agent actors and inference workers to synchronize policy parameters.

### Diagram: Code Entity Relationships

```mermaid
graph TD
    PARAM_SERVER["ParameterServer (malib.backend.parameter_server.ParameterServer)"]
    AGENT_INTERFACE["AgentInterface (malib.agent.agent_interface.AgentInterface)"]
    RUNNER["start_servers() (malib.runner.py)"]
    POLICY["Policy (various malib.rl.*)"]

    RUNNER -- "creates" --> PARAM_SERVER
    AGENT_INTERFACE -- "calls create_table/set_weights/get_weights" --> PARAM_SERVER
    AGENT_INTERFACE -- "manages" --> POLICY
    PARAM_SERVER -- "stores weights for" --> POLICY
```
**Sources:**  
- [malib/agent/agent_interface.py:43-319]()
- [malib/runner.py:31-55]()

---

## Interaction Patterns

### Agent-Parameter Server Synchronization

Agents interact with the Parameter Server to keep policy weights up-to-date across the distributed system. The main interaction patterns are:

- **Push (set_weights):** After local training, an agent pushes updated weights to the Parameter Server.
- **Pull (get_weights):** Before evaluation or further training, an agent pulls the latest weights from the Parameter Server.

#### Example: AgentInterface Synchronization

- `AgentInterface.push()` iterates over all managed policies and calls `set_weights` on the Parameter Server for each one.  
  [malib/agent/agent_interface.py:246-261]()
- `AgentInterface.pull()` retrieves the latest weights for all managed policies using `get_weights`.  
  [malib/agent/agent_interface.py:262-278]()
- `AgentInterface.sync_remote_parameters()` pushes the latest parameters of the active policy to the Parameter Server.  
  [malib/agent/agent_interface.py:309-320]()

### Inference Worker Synchronization

Inference workers (see [Inference Workers](#6.3)) pull policy weights from the Parameter Server to ensure they are using the most recent parameters for action computation during rollouts.

---

## Deployment and Concurrency

The Parameter Server is started as a named Ray actor with high concurrency (typically `max_concurrency=100`) and is assigned 1 CPU. This allows it to handle many simultaneous requests from agents and inference workers across the cluster.

#### Startup Sequence

- The orchestration layer (`malib.runner.start_servers()`) creates the Parameter Server actor if it does not already exist.  
  [malib/runner.py:46-55]()
- The actor is registered under a well-known name (`settings.PARAMETER_SERVER_ACTOR`) for easy lookup by all components.

#### Diagram: Startup and Registration

```mermaid
sequenceDiagram
    participant Runner as "malib.runner"
    participant ParameterServer as "ParameterServer"
    participant Agent as "AgentInterface"
    Runner->>ParameterServer: create (as named Ray actor)
    Agent->>ParameterServer: ray.get_actor(settings.PARAMETER_SERVER_ACTOR)
    Agent->>ParameterServer: set_weights()/get_weights()
```
**Sources:**  
- [malib/runner.py:46-55]()
- [malib/agent/agent_interface.py:160-189]()

---

## Table: Parameter Server API (as used by AgentInterface)

| API Method         | AgentInterface Usage Example                | Description                                 |
|--------------------|---------------------------------------------|---------------------------------------------|
| `create_table`     | `self._parameter_server.create_table.remote(self._strategy_spec)` | Register a new policy table for a strategy. |
| `set_weights`      | `self._parameter_server.set_weights.remote(...)`                 | Store weights for a policy.                 |
| `get_weights`      | `self._parameter_server.get_weights.remote(...)`                 | Retrieve weights for a policy.              |

**Sources:**  
- [malib/agent/agent_interface.py:211-218, 252-256, 268-270, 314-318]()

---

## Summary

The Parameter Server is a core backend service in MALib, enabling scalable, distributed training and evaluation by providing centralized, concurrent access to policy weights. It is tightly integrated with agent and inference worker components, and is managed automatically by the orchestration layer.

For further details on how agents use the Parameter Server, see [Agents and Policies](#2.2). For information on the other backend service, see [Offline Dataset](#6.2).

---

**Sources:**  
- [malib/agent/agent_interface.py:43-320]()
- [malib/runner.py:31-55]()

---

# Page: Offline Dataset

# Offline Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/runner.py](malib/runner.py)

</details>



The Offline Dataset is a Ray actor-based backend service that manages experience replay and data pipeline operations in MALib's distributed training infrastructure. It acts as a centralized buffer between rollout workers (data producers) and training agents (data consumers), enabling asynchronous data collection and training.

For information about the Parameter Server, which handles weight synchronization, see [Parameter Server](#6.1). For details on how training agents consume data, see [Agents and Policies](#2.2).

---

## Purpose and Architecture

The `OfflineDataset` serves as a distributed replay buffer that decouples data collection from training. It stores experience trajectories generated by rollout workers and provides batched samples to training agents through a producer-consumer pipeline model. This architecture enables:

- **Asynchronous operation**: Rollout workers can generate data independently of training speed
- **Centralized storage**: All trajectory data is accessible from a single named Ray actor
- **Efficient batching**: Automatic batching and sampling for training consumption
- **Multi-consumer support**: Multiple training agents can consume data concurrently

### Actor Specification

The OfflineDataset is deployed as a named Ray actor with the following resource configuration:

| Property | Value | Purpose |
|----------|-------|---------|
| `num_cpus` | 0 | Pure I/O operations, no CPU reservation |
| `max_concurrency` | 100 | Supports many simultaneous requests |
| Actor name | `settings.OFFLINE_DATASET_ACTOR` | Named actor for global access |
| Table capacity | Configurable (default: 100000) | Maximum stored trajectories |

**Sources:** [malib/runner.py:34-57]()

```mermaid
graph TB
    subgraph "Ray Cluster"
        subgraph "Backend Services"
            ODS["OfflineDataset Actor<br/>Named: OFFLINE_DATASET_ACTOR<br/>CPUs: 0<br/>Max Concurrency: 100"]
        end
        
        subgraph "Data Producers"
            RW1["RolloutWorker 1"]
            RW2["RolloutWorker 2"]
            RWN["RolloutWorker N"]
        end
        
        subgraph "Data Consumers"
            AGT1["AgentInterface 1"]
            AGT2["AgentInterface 2"]
            AGTN["AgentInterface N"]
        end
    end
    
    RW1 -->|"write(trajectories)"| ODS
    RW2 -->|"write(trajectories)"| ODS
    RWN -->|"write(trajectories)"| ODS
    
    ODS -->|"Queue.get()<br/>(batch_info)"| AGT1
    ODS -->|"Queue.get()<br/>(batch_info)"| AGT2
    ODS -->|"Queue.get()<br/>(batch_info)"| AGTN
    
    AGT1 -.->|"start_consumer_pipe.remote()"| ODS
    AGT2 -.->|"start_consumer_pipe.remote()"| ODS
    AGTN -.->|"start_consumer_pipe.remote()"| ODS
    
    AGT1 -.->|"end_consumer_pipe.remote()"| ODS
    AGT2 -.->|"end_consumer_pipe.remote()"| ODS
    AGTN -.->|"end_consumer_pipe.remote()"| ODS
```

**Diagram: Offline Dataset Actor Architecture**

**Sources:** [malib/runner.py:34-57](), [malib/agent/agent_interface.py:160-188]()

---

## Initialization and Lifecycle

### Server Startup

The OfflineDataset is created during MALib's initialization as part of the backend services startup sequence:

```mermaid
sequenceDiagram
    participant Runner as malib.runner
    participant Ray as Ray Runtime
    participant ODS as OfflineDataset Actor
    
    Runner->>Runner: start_servers(table_capacity)
    Runner->>Ray: OfflineDataset.as_remote(num_cpus=0)
    Ray-->>Runner: RemoteClass
    Runner->>Ray: .options(name, max_concurrency=100)
    Runner->>Ray: .remote(table_capacity)
    Ray-->>ODS: Create Actor Instance
    Runner->>ODS: start.remote()
    ODS-->>ODS: Initialize data tables
    ODS-->>Runner: Ready
    
    Note over Runner,ODS: Actor is now globally accessible<br/>via settings.OFFLINE_DATASET_ACTOR
```

**Diagram: OfflineDataset Initialization Sequence**

**Sources:** [malib/runner.py:34-44]()

The initialization process:

1. **Actor Creation**: The `start_servers()` function creates the actor with zero CPU reservation
2. **Naming**: The actor is registered with a globally accessible name for discovery
3. **Configuration**: Table capacity is passed to control memory usage
4. **Startup**: The `start.remote()` call initializes internal data structures

### Agent Connection

Training agents connect to the OfflineDataset during their initialization phase:

**Sources:** [malib/agent/agent_interface.py:160-188]()

The `AgentInterface.connect()` method establishes the connection:

- **Discovery**: Uses `ray.get_actor(settings.OFFLINE_DATASET_ACTOR)` to find the named actor
- **Retry logic**: Attempts connection up to `max_tries` times with 1-second intervals
- **Storage**: Maintains a reference at `self._offline_dataset`

---

## Producer-Consumer Pipeline Model

The OfflineDataset implements a producer-consumer pattern using Ray queues for asynchronous data flow.

### Data Pipeline API

```mermaid
graph LR
    subgraph "Producer Side (Rollout)"
        TRAJ["Trajectory Data<br/>Batch objects"]
    end
    
    subgraph "OfflineDataset Internal"
        TABLE["Data Tables<br/>capacity limit"]
        PIPES["Consumer Pipes<br/>Dict[name, Queue]"]
    end
    
    subgraph "Consumer Side (Training)"
        REQ["start_consumer_pipe<br/>(name, batch_size)"]
        QUEUE["Ray Queue<br/>batch_info"]
        GET["Queue.get()<br/>blocking"]
        END["end_consumer_pipe<br/>(name)"]
    end
    
    TRAJ -->|"write() calls"| TABLE
    TABLE -->|"batched samples"| PIPES
    REQ -->|"creates"| QUEUE
    PIPES -->|"puts data"| QUEUE
    QUEUE --> GET
    END -->|"cleanup"| PIPES
```

**Diagram: Producer-Consumer Pipeline Flow**

**Sources:** [malib/agent/agent_interface.py:346-383]()

### Key Methods

| Method | Side | Purpose | Return Value |
|--------|------|---------|--------------|
| `start_consumer_pipe.remote()` | Consumer | Initiates data consumption | `Tuple[str, Queue]` (identifier, queue) |
| `end_consumer_pipe.remote()` | Consumer | Terminates data pipeline | None |
| `write()` (implied) | Producer | Stores trajectory data | None |

---

## Training Integration

### Consumption Pattern

Training agents use the OfflineDataset within their training loops:

**Sources:** [malib/agent/agent_interface.py:321-390]()

```mermaid
sequenceDiagram
    participant Train as AgentInterface.train()
    participant ODS as OfflineDataset
    participant Queue as Ray Queue
    participant Trainer as self._trainer
    
    Train->>Train: reset() state
    Train->>ODS: start_consumer_pipe.remote(identifier, batch_size)
    ODS-->>Train: (pipe_id, queue)
    
    loop Training Loop (while is_running())
        Train->>Queue: queue.get()
        Queue-->>Train: batch_info
        
        alt len(batch_info[-1]) == 0
            Train->>Train: continue (skip empty)
        else Has data
            Train->>Train: multiagent_post_process(batch_info)
            Train-->>Train: batch (processed)
            Train->>Trainer: __call__(batch)
            Trainer-->>Train: step_info_list
            Train->>Train: Log metrics
            Train->>Train: sync_remote_parameters()
        end
    end
    
    Train->>ODS: end_consumer_pipe.remote(identifier)
    ODS-->>Train: Pipeline closed
```

**Diagram: Training Agent Data Consumption Flow**

**Sources:** [malib/agent/agent_interface.py:321-390]()

### Implementation Details

The `AgentInterface.train()` method manages data consumption:

**Line 340-356**: Pipeline initialization
- Maintains a `reader_info_dict` to track active consumer pipes
- Creates consumer pipe on first request with specified `batch_size`
- Stores the returned queue for subsequent reads

**Line 359**: Blocking data retrieval
- Calls `queue.get()` to retrieve `batch_info` 
- This is a blocking operation that waits for data availability
- Returns `batch_info` containing trajectories and metadata

**Line 360-361**: Empty batch handling
- Checks if `batch_info[-1]` has length 0
- Continues loop iteration if batch is empty

**Line 362**: Multi-agent post-processing
- Abstract method `multiagent_post_process()` handles agent-specific batching
- Converts raw batch info into training-ready format

**Line 380-382**: Pipeline cleanup
- Calls `end_consumer_pipe.remote()` on exception or termination
- Ensures proper resource cleanup

---

## Data Request Identifiers

Consumer pipes are identified by unique string identifiers, enabling multiple consumers with different configurations.

### Identifier Pattern

The `data_request_identifier` parameter to `start_consumer_pipe()` serves as:
- **Unique key**: Differentiates consumer pipes within the dataset
- **Configuration binding**: Associates batch size and sampling strategy with the pipe
- **Session management**: Enables cleanup of specific consumer sessions

**Sources:** [malib/agent/agent_interface.py:323-356]()

### Consumer Pipe Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Unregistered: Initial state
    Unregistered --> Active: start_consumer_pipe(identifier)
    Active --> Active: Multiple queue.get() calls
    Active --> Closed: end_consumer_pipe(identifier)
    Closed --> [*]
    
    note right of Active: Queue receives batched<br/>data from tables
    note right of Closed: Resources cleaned up,<br/>queue destroyed
```

**Diagram: Consumer Pipe State Lifecycle**

**Sources:** [malib/agent/agent_interface.py:346-382]()

---

## Batch Information Format

The data retrieved via `queue.get()` follows the `batch_info` structure:

**Format**: `Tuple[Batch, List[int]]` or `Dict[AgentID, Tuple[Batch, List[int]]]`

- **Batch**: Tianshou-style batch object containing trajectory data
- **List[int]**: Metadata about the batch (indices, episode IDs, etc.)

The exact format depends on the training mode (independent vs. centralized).

**Sources:** [malib/agent/agent_interface.py:280-293]()

---

## Interaction with Other Components

### ParameterServer Integration

The OfflineDataset and ParameterServer are co-deployed backend services:

```mermaid
graph TB
    subgraph "Training Workflow"
        Agent["AgentInterface"]
    end
    
    subgraph "Backend Services (Named Actors)"
        PS["ParameterServer<br/>PARAMETER_SERVER_ACTOR<br/>Weight sync"]
        ODS["OfflineDataset<br/>OFFLINE_DATASET_ACTOR<br/>Data pipeline"]
    end
    
    Agent -->|"Pull weights"| PS
    Agent -->|"Push weights"| PS
    Agent -->|"Consume batches"| ODS
    
    Agent -.->|"connect() discovers both"| PS
    Agent -.->|"connect() discovers both"| ODS
```

**Diagram: Backend Services Integration**

**Sources:** [malib/agent/agent_interface.py:160-188](), [malib/runner.py:34-57]()

Both services are:
- Created in `start_servers()` before training begins
- Discovered by agents via named actor lookup
- Accessed concurrently with high max_concurrency limits

### RolloutWorkerManager Integration

Rollout workers produce data that flows into the OfflineDataset:

**Data Flow**:
1. RolloutWorkers execute environment steps
2. Generate trajectory data as `Batch` objects  
3. Write trajectories to OfflineDataset tables
4. Dataset batches and queues data for consumers

**Sources:** Diagram 2 in high-level architecture, [malib/agent/agent_interface.py:346-390]()

---

## Configuration Parameters

### Table Capacity

The `table_capacity` parameter controls memory usage:

**Default**: 100000 trajectories
**Configured at**: Server creation time
**Effect**: Maximum number of stored trajectory samples before eviction

**Sources:** [malib/runner.py:34-40]()

### Batch Size

The `batch_size` parameter controls training batch sizes:

**Configured at**: Consumer pipe creation
**Accessed via**: `self._trainer_config["batch_size"]`
**Effect**: Number of samples per training batch

**Sources:** [malib/agent/agent_interface.py:351]()

---

## Error Handling

### Connection Failures

The `AgentInterface.connect()` method implements retry logic:

**Retry mechanism**:
- Maximum 10 attempts by default
- 1-second sleep between attempts
- Logs debug messages on failure
- Continues until successful or max_tries exhausted

**Sources:** [malib/agent/agent_interface.py:177-188]()

### Training Pipeline Errors

The training loop includes exception handling:

**Line 375-382**: Exception handling in `train()` method
- Catches all exceptions during training
- Logs warning with full traceback
- Calls `end_consumer_pipe.remote()` for cleanup
- Ensures pipeline resources are released

**Sources:** [malib/agent/agent_interface.py:375-382]()

---

## Usage Example Pattern

Typical usage pattern in training agents:

1. **Initialization**: Agent stores `None` reference to dataset
2. **Connection**: `connect()` method discovers and stores actor reference
3. **Training**: `train()` method creates consumer pipe and loops:
   - Start consumer pipe with identifier and batch size
   - Read batches from queue
   - Process and train on batches
   - Sync parameters after each batch
4. **Cleanup**: End consumer pipe on termination

This pattern is implemented in the `AgentInterface` base class and inherited by concrete implementations like `IndependentAgent`.

**Sources:** [malib/agent/agent_interface.py:135-390]()

---

## Performance Characteristics

### Resource Usage

- **CPU**: 0 reserved (I/O-bound operations)
- **Memory**: Determined by `table_capacity` × trajectory size
- **Concurrency**: Up to 100 simultaneous remote calls
- **Latency**: Blocking `queue.get()` calls wait for data availability

### Scalability Considerations

The OfflineDataset scales through:
- **High concurrency**: 100 max_concurrency supports many consumers
- **Zero CPU reservation**: Doesn't compete for CPU resources
- **Centralized architecture**: Single actor simplifies coordination
- **Queue-based communication**: Asynchronous, non-blocking for producers

**Sources:** [malib/runner.py:37-40]()

---

## Summary

The OfflineDataset is a critical backend service in MALib's distributed training infrastructure. It implements a producer-consumer pattern that enables:

- Decoupled data collection and training
- Centralized experience replay management  
- Efficient batching and sampling
- Multi-consumer support for parallel training

The service is accessed as a named Ray actor, discovered during agent initialization, and used throughout the training lifecycle to provide continuous data flow from rollout workers to training agents.

---

# Page: Inference Workers

# Inference Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [malib/common/strategy_spec.py](malib/common/strategy_spec.py)
- [malib/rollout/inference/ray/server.py](malib/rollout/inference/ray/server.py)

</details>



## Purpose and Scope

This document describes the inference worker system in MALib, specifically the `RayInferenceWorkerSet` class which provides distributed policy evaluation and action computation during environment rollout. Inference workers are Ray actors that execute policies to produce actions for agents in the environment without performing training updates.

For information about the Parameter Server that provides weights to inference workers, see [Parameter Server](#6.1). For details on the Offline Dataset that receives trajectory data, see [Offline Dataset](#6.2). For the broader rollout system that uses inference workers, see [Runner and Orchestration](#3.1).

## Architecture Overview

The `RayInferenceWorkerSet` is a Ray actor that serves as a distributed inference server for a specific runtime agent. Each inference worker manages a collection of policies and responds to action computation requests from rollout workers.

```mermaid
graph TB
    subgraph "Inference Worker Lifecycle"
        INIT["RayInferenceWorkerSet.__init__<br/>agent_id, spaces, parameter_server"]
        POLICIES["self.policies: Dict[str, Policy]<br/>Policy instances keyed by policy_id"]
        SPECS["self.strategy_spec_dict<br/>StrategySpec metadata"]
        PARAM["self.parameter_server<br/>Weight sync reference"]
        THREAD["self.thread_pool<br/>ThreadPoolExecutor"]
    end
    
    subgraph "Main Operations"
        COMPUTE["compute_action()<br/>Primary inference method"]
        UPDATE["_update_policies()<br/>Ensure policies exist"]
        SAVE["save()<br/>Persist to disk"]
        SHUTDOWN["shutdown()<br/>Cleanup resources"]
    end
    
    subgraph "External Dependencies"
        PS["ParameterServer<br/>get_weights.remote()"]
        SPEC_OBJ["StrategySpec<br/>sample(), gen_policy()"]
        ROLLOUT["RolloutWorker<br/>Sends dataframes"]
    end
    
    INIT --> POLICIES
    INIT --> SPECS
    INIT --> PARAM
    INIT --> THREAD
    
    COMPUTE --> UPDATE
    COMPUTE --> PS
    UPDATE --> SPEC_OBJ
    
    ROLLOUT --> COMPUTE
    COMPUTE --> ROLLOUT
    
    style COMPUTE fill:#ffe1e1
    style PS fill:#e1f5ff
```

**Sources:** [malib/rollout/inference/ray/server.py:50-84]()

### Class Structure

| Component | Type | Description |
|-----------|------|-------------|
| `runtime_agent_id` | `AgentID` | Runtime identifier for this agent (not environment agent ID) |
| `observation_space` | `gym.Space` | Observation space for governed environment agents |
| `action_space` | `gym.Space` | Action space for governed environment agents |
| `parameter_server` | `ParameterServer` | Reference to parameter server actor for weight synchronization |
| `governed_agents` | `List[AgentID]` | List of environment agents this worker controls |
| `policies` | `Dict[str, Policy]` | Cache of policy instances keyed by `"{spec.id}/{policy_id}"` |
| `thread_pool` | `ThreadPoolExecutor` | Thread pool for concurrent operations |

**Sources:** [malib/rollout/inference/ray/server.py:50-78]()

## Action Computation Pipeline

The `compute_action` method is the primary entry point for inference requests. It processes batches of observations and returns actions along with auxiliary information.

```mermaid
sequenceDiagram
    participant RW as RolloutWorker
    participant IWS as RayInferenceWorkerSet
    participant PS as ParameterServer
    participant Policy as Policy
    
    RW->>IWS: compute_action(dataframes, runtime_config)
    
    activate IWS
    Note over IWS: Extract strategy_specs from runtime_config
    
    IWS->>IWS: _update_policies(strategy_spec)
    Note over IWS: Ensure policies exist in cache
    
    loop For each DataFrame
        Note over IWS: Extract agent_id, batch_size
        
        IWS->>IWS: spec.sample()
        Note over IWS: Sample policy_id from distribution
        
        IWS->>PS: get_weights.remote(spec_id, policy_id)
        PS-->>IWS: weights dict
        
        IWS->>Policy: load_state_dict(weights)
        Note over IWS: Update policy parameters
        
        IWS->>Policy: compute_action(observation, kwargs)
        Policy-->>IWS: action, logits, dist, rnn_state
        
        IWS->>Policy: value_function(observation, action_dist)
        Policy-->>IWS: state_value
        
        Note over IWS: Package results into DataFrame
    end
    
    IWS-->>RW: List[DataFrame] with actions
    deactivate IWS
```

**Sources:** [malib/rollout/inference/ray/server.py:95-176]()

### Input/Output Format

#### Input: `DataFrame` Structure

```
DataFrame(
    identifier: AgentID,           # Environment agent identifier
    data: {
        Episode.CUR_OBS: np.ndarray,      # Current observations
        Episode.DONE: np.ndarray,          # Episode termination flags
        Episode.ACTION_MASK: np.ndarray    # Valid action mask
    },
    meta_data: {
        "env_num": int,                   # Number of parallel environments
        "evaluate": bool,                  # Evaluation vs training mode
        "strategy_specs": Dict             # Strategy specifications
    }
)
```

#### Output: `DataFrame` Structure

```
DataFrame(
    identifier: AgentID,
    data: {
        Episode.ACTION: np.ndarray,       # Selected actions
        Episode.ACTION_LOGITS: np.ndarray, # Action logits
        Episode.ACTION_DIST: np.ndarray,  # Action distribution params
        Episode.RNN_STATE: Any,            # Hidden states for RNNs
        Episode.STATE_VALUE: np.ndarray    # Value function estimates
    },
    meta_data: {...}                      # Passed through from input
)
```

**Sources:** [malib/rollout/inference/ray/server.py:95-176](), [malib/utils/episode.py]()

## Policy Management

The inference worker maintains a cache of policy instances to avoid repeated instantiation. Policies are identified by a composite key combining the strategy spec ID and policy ID.

### Policy Identification

```
Policy Key Format: "{strategy_spec.id}/{policy_id}"

Example: "agent_0/policy_v3"
```

### Policy Update Flow

```mermaid
graph TB
    subgraph "Policy Cache Management"
        CHECK["Check if policy_id exists<br/>in self.policies"]
        GEN["strategy_spec.gen_policy(device='cpu')<br/>Create new policy instance"]
        CACHE["self.policies[policy_id] = policy<br/>Add to cache"]
        WEIGHTS["parameter_server.get_weights.remote()<br/>Fetch latest weights"]
        LOAD["policy.load_state_dict(weights)<br/>Update parameters"]
    end
    
    CHECK -->|Not Found| GEN
    GEN --> CACHE
    CHECK -->|Found| WEIGHTS
    CACHE --> WEIGHTS
    WEIGHTS --> LOAD
    
    style CHECK fill:#ffe1e1
    style WEIGHTS fill:#e1f5ff
```

The `_update_policies` method ensures all policies referenced by a `StrategySpec` exist in the cache:

```python
# From malib/rollout/inference/ray/server.py:178-183
def _update_policies(self, strategy_spec: StrategySpec, agent_id: AgentID):
    for strategy_spec_pid in strategy_spec.policy_ids:
        policy_id = f"{strategy_spec.id}/{strategy_spec_pid}"
        if policy_id not in self.policies:
            policy = strategy_spec.gen_policy(device="cpu")
            self.policies[policy_id] = policy
```

**Sources:** [malib/rollout/inference/ray/server.py:178-183](), [malib/common/strategy_spec.py:126-150]()

## Strategy Specification Integration

Inference workers rely on `StrategySpec` objects to determine which policy to use for each action computation request. The strategy spec provides both policy metadata and sampling probabilities.

### Strategy Spec Usage

| Operation | Method | Purpose |
|-----------|--------|---------|
| Policy Sampling | `spec.sample()` | Select a policy ID based on probability distribution |
| Policy Creation | `spec.gen_policy(device)` | Instantiate a new policy from metadata |
| Policy IDs | `spec.policy_ids` | Access the tuple of available policy IDs |
| Metadata | `spec.get_meta_data()` | Retrieve construction parameters |

The sampling mechanism supports both uniform and weighted distributions:

```python
# From malib/common/strategy_spec.py:152-167
def sample(self) -> PolicyID:
    prob_list = self.meta_data.get(
        "prob_list", [1 / self.num_policy] * self.num_policy
    )
    idx = np.random.choice(self.num_policy, p=prob_list)
    return self.policy_ids[idx]
```

**Sources:** [malib/common/strategy_spec.py:152-167](), [malib/rollout/inference/ray/server.py:99-116]()

## RNN State Management

For policies with recurrent components, the inference worker manages hidden states across timesteps. The `_get_initial_states` helper function provides initial states for new episodes or when no previous state exists.

```mermaid
graph TB
    subgraph "RNN State Retrieval"
        CHECK_CLIENT["Check if client_id exists<br/>and has cached states"]
        USE_CACHED["Return cached state<br/>from previous timestep"]
        COMPUTE_BATCH["Compute batch_size from<br/>observation shape"]
        GET_INITIAL["policy.get_initial_state(batch_size)<br/>Zero-initialized states"]
    end
    
    CHECK_CLIENT -->|Has Cache| USE_CACHED
    CHECK_CLIENT -->|No Cache| COMPUTE_BATCH
    COMPUTE_BATCH --> GET_INITIAL
    
    style CHECK_CLIENT fill:#ffe1e1
```

The batch size calculation accounts for the preprocessor's expected shape:

```python
# From malib/rollout/inference/ray/server.py:186-199
def _get_initial_states(self, client_id, observation, policy: Policy, identifier):
    if (
        client_id is not None
        and len(self.clients[client_id].rnn_states[identifier]) > 0
    ):
        return self.clients[client_id].rnn_states[identifier][-1]
    else:
        # use inner shape to judge it
        offset = len(policy.preprocessor.shape)
        if offset < len(observation.shape):
            batch_size = reduce(mul, observation.shape[:-offset])
        else:
            batch_size = 1
        return policy.get_initial_state(batch_size=batch_size)
```

**Sources:** [malib/rollout/inference/ray/server.py:186-199](), [malib/rollout/inference/ray/server.py:124-130]()

## Integration with Parameter Server

Inference workers synchronize policy weights with the `ParameterServer` before each action computation to ensure they use the latest trained parameters. This synchronization is performed via Ray remote calls.

```mermaid
graph LR
    subgraph "Weight Synchronization Protocol"
        IWS["InferenceWorkerSet<br/>compute_action()"]
        PS["ParameterServer<br/>get_weights.remote()"]
        POLICY["Policy<br/>load_state_dict()"]
    end
    
    IWS -->|"ray.get(get_weights.remote(spec_id, policy_id))"| PS
    PS -->|"{'weights': state_dict, ...}"| IWS
    IWS -->|"load_state_dict(weights)"| POLICY
    
    style PS fill:#e1f5ff
```

The weight retrieval happens once per dataframe, per sampled policy:

```python
# From malib/rollout/inference/ray/server.py:134-142
with timer.time_avg("policy_update"):
    info = ray.get(
        self.parameter_server.get_weights.remote(
            spec_id=spec.id,
            spec_policy_id=spec_policy_id,
        )
    )
    if info["weights"] is not None:
        self.policies[policy_id].load_state_dict(info["weights"])
```

**Sources:** [malib/rollout/inference/ray/server.py:134-142](), [malib/backend/parameter_server.py]()

## Performance Considerations

### Timing Instrumentation

The `compute_action` method includes detailed timing measurements to identify performance bottlenecks:

| Timer Label | Operation |
|-------------|-----------|
| `"others"` | Data extraction and preparation |
| `"policy_update"` | Weight synchronization with parameter server |
| `"compute_action"` | Policy forward pass for action computation |
| `"compute_value"` | Value function computation |
| `"tail_handler"` | Result reshaping and packaging |

**Sources:** [malib/rollout/inference/ray/server.py:98-176](), [malib/utils/timing.py]()

### Resource Configuration

Inference workers are typically configured as Ray actors with specific resource requirements:

- **CPU Allocation**: Typically minimal (inference is lightweight compared to training)
- **Device**: Policies are instantiated on CPU (`device="cpu"`) to avoid GPU memory contention
- **Concurrency**: Multiple inference workers can run in parallel across the cluster
- **Thread Pool**: `ThreadPoolExecutor` enables concurrent operations within a worker

**Sources:** [malib/rollout/inference/ray/server.py:74]()

### Batch Processing

The system processes multiple dataframes in a single `compute_action` call, with each dataframe representing observations from `env_num` parallel environments. This batching amortizes the overhead of Ray remote calls and weight synchronization.

```
Single compute_action call:
    - Input: List[DataFrame] (one per environment agent)
    - Each DataFrame contains: batch_size = env_num observations
    - Output: List[DataFrame] with actions for all environments
```

**Sources:** [malib/rollout/inference/ray/server.py:95-176]()

## Persistence and Checkpointing

The `save` method enables persisting the current policy cache to disk for later restoration or analysis:

```python
# From malib/rollout/inference/ray/server.py:86-93
def save(self, model_dir: str) -> None:
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
    
    for pid, policy in self.policies.items():
        fp = os.path.join(model_dir, pid + ".pkl")
        with open(fp, "wb") as f:
            pkl.dump(policy, f, protocol=settings.PICKLE_PROTOCOL_VER)
```

Each policy is saved as a separate pickle file named by its policy ID. The protocol version is controlled by `settings.PICKLE_PROTOCOL_VER`.

**Sources:** [malib/rollout/inference/ray/server.py:86-93]()

## Shutdown and Cleanup

The `shutdown` method ensures proper resource cleanup:

1. Waits for thread pool tasks to complete (`thread_pool.shutdown(wait=True)`)
2. Shuts down client handlers (sender and receiver threads)
3. Clears the client dictionary

**Sources:** [malib/rollout/inference/ray/server.py:79-84]()

## Key Design Decisions

### Separation of Inference and Training

Inference workers do not perform parameter updates—they only evaluate policies. This separation enables:
- **Scalability**: Many inference workers can operate in parallel without coordination
- **Performance**: Training computation is isolated from environment simulation
- **Flexibility**: Different synchronization frequencies for inference vs training

### CPU-Based Inference

Policies are explicitly created on CPU (`device="cpu"`) to:
- Avoid GPU memory fragmentation from many small policy instances
- Enable higher parallelism (more CPU cores than GPUs in typical clusters)
- Reduce contention with training processes that require GPUs

**Sources:** [malib/rollout/inference/ray/server.py:182]()

### Policy Caching

The policy cache (`self.policies`) avoids repeated instantiation overhead:
- Policies are created once and reused across multiple action computations
- Weights are updated in-place via `load_state_dict`
- Cache persists for the lifetime of the inference worker actor

**Sources:** [malib/rollout/inference/ray/server.py:76](), [malib/rollout/inference/ray/server.py:178-183]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)
- [malib/agent/indepdent_agent.py](malib/agent/indepdent_agent.py)

</details>



## Purpose and Scope

This document describes MALib's utility infrastructure located primarily in the `malib.utils` package. These modules provide supporting functionality that is used throughout the framework, including data structures, type definitions, logging, monitoring, preprocessing, and various helper functions.

The utilities covered here are distinct from the core training infrastructure (see [Training Infrastructure](#3)) and backend services (see [Backend Services](#6)). For detailed information on specific utility categories, refer to:
- [Data Processing](#7.1) - Batch objects, episode management, and preprocessing utilities
- [Monitoring and Logging](#7.2) - TensorBoard integration and experiment tracking

## Utility Module Organization

MALib's utility infrastructure is organized into 16 specialized modules within the `malib.utils` package, each serving a specific purpose in the framework's operation.

```mermaid
graph TB
    subgraph "malib.utils Package"
        subgraph "Data Handling"
            DATA["data<br/>Data structures"]
            BATCH["tianshou_batch<br/>Batch objects"]
            EPISODE["episode<br/>Episode tracking"]
            REPLAY["replay_buffer<br/>Experience replay"]
        end
        
        subgraph "Type System"
            TYPING["typing<br/>Type definitions"]
            NOTATIONS["notations<br/>Symbolic constants"]
        end
        
        subgraph "Processing"
            PREPROC["preprocessor<br/>Observation processing"]
            GENERAL["general<br/>General utilities"]
        end
        
        subgraph "Monitoring & Analysis"
            LOGGING["logging<br/>Log management"]
            MONITOR["monitor<br/>Experiment tracking"]
            STATS["statistic<br/>Statistics computation"]
            TIMING["timing<br/>Performance profiling"]
            EXPLOIT["exploitability<br/>Game-theoretic metrics"]
        end
        
        subgraph "Configuration"
            TASKS["tasks_register<br/>Task registration"]
            SCHEDULES["schedules<br/>Parameter scheduling"]
            STOPPING["stopping_conditions<br/>Termination criteria"]
        end
    end
    
    subgraph "Core MALib Components"
        AGENTS["AgentInterface"]
        POLICIES["Policy Classes"]
        TRAINERS["Trainer Classes"]
        ROLLOUT["RolloutWorker"]
        PAYOFF["PayoffManager"]
    end
    
    AGENTS --> BATCH
    AGENTS --> TYPING
    AGENTS --> LOGGING
    POLICIES --> PREPROC
    POLICIES --> BATCH
    TRAINERS --> REPLAY
    TRAINERS --> SCHEDULES
    TRAINERS --> LOGGING
    ROLLOUT --> EPISODE
    ROLLOUT --> MONITOR
    PAYOFF --> EXPLOIT
    PAYOFF --> STATS
```

**Diagram: Utility Module Organization and Usage**

The utility modules are logically grouped into five categories: data handling, type system, processing, monitoring & analysis, and configuration. These modules are consumed by core MALib components throughout the training pipeline.

Sources: [docs/source/api/malib.utils.rst:1-139]()

## Core Utility Categories

### Data Structures and Processing

| Module | Primary Purpose | Key Components |
|--------|----------------|----------------|
| `tianshou_batch` | Batch data structure for trajectory handling | `Batch` class |
| `data` | General data manipulation utilities | Data transformation functions |
| `episode` | Episode lifecycle management | Episode tracking, aggregation |
| `replay_buffer` | Experience replay buffer implementations | Buffer storage, sampling |

The `Batch` class from `malib.utils.tianshou_batch` is the primary data structure for handling trajectories and training data. It is used extensively throughout the training pipeline for data transfer between rollout workers, the offline dataset, and training agents.

```mermaid
graph LR
    subgraph "Data Flow Pipeline"
        ENV["Environment<br/>Simulation"]
        ROLLOUT["RolloutWorker"]
        EPISODE_MOD["episode module"]
        BATCH_CREATE["Batch creation"]
        OFFLINE_DS["OfflineDataset"]
        AGENT["Agent training"]
        BATCH_PROC["Batch processing"]
    end
    
    ENV -->|"raw transitions"| ROLLOUT
    ROLLOUT -->|"track episodes"| EPISODE_MOD
    EPISODE_MOD -->|"complete episodes"| BATCH_CREATE
    BATCH_CREATE -->|"Batch objects"| OFFLINE_DS
    OFFLINE_DS -->|"sampled batches"| AGENT
    AGENT -->|"multiagent_post_process"| BATCH_PROC
    BATCH_PROC -->|"processed Batch"| AGENT
```

**Diagram: Data Structure Usage in Training Pipeline**

Sources: [docs/source/api/malib.utils.rst:12-26](), [docs/source/api/malib.utils.rst:76-82](), [docs/source/api/malib.utils.rst:116-122](), [malib/agent/indepdent_agent.py:28-29](), [malib/agent/indepdent_agent.py:61-76]()

### Type Definitions and Common Notations

| Module | Primary Purpose | Key Components |
|--------|----------------|----------------|
| `typing` | Type aliases and custom types | `AgentID`, `PolicyID`, type annotations |
| `notations` | Symbolic constants and enumerations | Configuration keys, status codes |

The `typing` module provides consistent type definitions used throughout MALib, ensuring type safety and code clarity. The `AgentID` type is particularly important for multi-agent coordination.

```mermaid
graph TB
    subgraph "malib.utils.typing"
        AGENT_ID["AgentID<br/>Agent identifier type"]
        POLICY_ID["PolicyID<br/>Policy identifier type"]
        OTHER_TYPES["Other type aliases"]
    end
    
    subgraph "malib.utils.notations"
        CONFIG_KEYS["Configuration keys"]
        STATUS_CODES["Status codes"]
        CONSTANTS["String constants"]
    end
    
    subgraph "Usage Sites"
        AGENT_IF["AgentInterface<br/>agent_mapping_func"]
        STRATEGY["StrategySpec<br/>policy management"]
        ROLLOUT_MGR["RolloutWorkerManager<br/>agent identification"]
        PARAM_SERVER["ParameterServer<br/>table names"]
    end
    
    AGENT_ID --> AGENT_IF
    AGENT_ID --> STRATEGY
    AGENT_ID --> ROLLOUT_MGR
    POLICY_ID --> STRATEGY
    POLICY_ID --> PARAM_SERVER
    CONFIG_KEYS --> AGENT_IF
    CONFIG_KEYS --> PARAM_SERVER
```

**Diagram: Type System Usage Across Core Components**

Sources: [docs/source/api/malib.utils.rst:132-138](), [docs/source/api/malib.utils.rst:60-66](), [malib/agent/indepdent_agent.py:27]()

### Observation and Data Preprocessing

| Module | Primary Purpose | Key Components |
|--------|----------------|----------------|
| `preprocessor` | Observation normalization and transformation | Preprocessor classes |
| `general` | General-purpose helper functions | Utility functions |

The `preprocessor` module provides observation processing capabilities that are integrated into policy objects. Preprocessors handle tasks such as normalization, frame stacking, and feature extraction.

```mermaid
graph TB
    subgraph "Preprocessing Pipeline"
        RAW_OBS["Raw Observations<br/>from environment"]
        PREPROC_CLASS["Preprocessor<br/>malib.utils.preprocessor"]
        NORMALIZE["Normalization"]
        TRANSFORM["Transformations"]
        PROCESSED["Processed<br/>Observations"]
    end
    
    subgraph "Integration Points"
        POLICY["Policy<br/>contains preprocessor"]
        INFERENCE["InferenceWorkerSet<br/>policy execution"]
        TRAINING["Trainer<br/>batch processing"]
    end
    
    RAW_OBS --> PREPROC_CLASS
    PREPROC_CLASS --> NORMALIZE
    PREPROC_CLASS --> TRANSFORM
    NORMALIZE --> PROCESSED
    TRANSFORM --> PROCESSED
    
    POLICY --> PREPROC_CLASS
    INFERENCE --> POLICY
    TRAINING --> POLICY
```

**Diagram: Observation Preprocessing in Policy Execution**

Sources: [docs/source/api/malib.utils.rst:68-74](), [docs/source/api/malib.utils.rst:36-42]()

### Monitoring and Performance Analysis

| Module | Primary Purpose | Key Components |
|--------|----------------|----------------|
| `logging` | Centralized logging infrastructure | Logger configuration |
| `monitor` | Experiment tracking and metrics | Monitoring utilities |
| `statistic` | Statistical computations | Aggregation functions |
| `timing` | Performance profiling | Timing decorators, timers |
| `exploitability` | Game-theoretic metrics | Nash convergence, exploitability |

These modules provide comprehensive monitoring capabilities for tracking training progress, computing statistics, and measuring convergence in multi-agent learning scenarios.

```mermaid
graph TB
    subgraph "Monitoring Infrastructure"
        LOGGING_MOD["logging module<br/>Logger setup"]
        MONITOR_MOD["monitor module<br/>Metrics tracking"]
        STATS_MOD["statistic module<br/>Aggregation"]
        TIMING_MOD["timing module<br/>Performance profiling"]
        EXPLOIT_MOD["exploitability module<br/>Nash metrics"]
    end
    
    subgraph "Data Collection Points"
        AGENT_TRAIN["Agent training"]
        ROLLOUT["Environment rollout"]
        PSRO["PSRO iteration"]
        PAYOFF["Payoff computation"]
    end
    
    subgraph "Output Destinations"
        TENSORBOARD["TensorBoard"]
        LOG_FILES["Log files"]
        CONSOLE["Console output"]
        METRICS_DB["Metrics database"]
    end
    
    AGENT_TRAIN -->|"training metrics"| MONITOR_MOD
    ROLLOUT -->|"episode stats"| STATS_MOD
    PSRO -->|"convergence"| EXPLOIT_MOD
    PAYOFF -->|"timing info"| TIMING_MOD
    
    LOGGING_MOD --> LOG_FILES
    LOGGING_MOD --> CONSOLE
    MONITOR_MOD --> TENSORBOARD
    STATS_MOD --> METRICS_DB
    EXPLOIT_MOD --> TENSORBOARD
```

**Diagram: Monitoring and Analysis Pipeline**

Sources: [docs/source/api/malib.utils.rst:44-58](), [docs/source/api/malib.utils.rst:92-98](), [docs/source/api/malib.utils.rst:124-130](), [docs/source/api/malib.utils.rst:28-34]()

### Configuration and Scheduling

| Module | Primary Purpose | Key Components |
|--------|----------------|----------------|
| `tasks_register` | Task registration and discovery | Task registry |
| `schedules` | Learning rate and parameter scheduling | Schedule functions |
| `stopping_conditions` | Training termination criteria | Condition evaluators |

These modules support configuration-driven experimentation and adaptive training behavior.

```mermaid
graph TB
    subgraph "Configuration Modules"
        TASKS_REG["tasks_register<br/>Task registry"]
        SCHEDULES["schedules<br/>Parameter scheduling"]
        STOPPING["stopping_conditions<br/>Termination criteria"]
    end
    
    subgraph "Usage Context"
        SCENARIO["Scenario<br/>defines tasks"]
        TRAINER["Trainer<br/>applies schedules"]
        TRAIN_MGR["TrainingManager<br/>checks stopping"]
        EXEC_PLAN["Execution plan<br/>orchestration"]
    end
    
    SCENARIO -->|"register tasks"| TASKS_REG
    TASKS_REG -->|"task definitions"| EXEC_PLAN
    
    TRAINER -->|"learning rate"| SCHEDULES
    TRAINER -->|"exploration rate"| SCHEDULES
    
    TRAIN_MGR -->|"check convergence"| STOPPING
    EXEC_PLAN -->|"check termination"| STOPPING
```

**Diagram: Configuration and Scheduling System**

Sources: [docs/source/api/malib.utils.rst:100-114](), [docs/source/api/malib.utils.rst:84-90]()

## Integration with Core Systems

The utility modules are deeply integrated with MALib's core training infrastructure, providing essential functionality at every stage of the training pipeline.

### Agent Training Integration

Agents use utilities for data handling, logging, and type safety. The `IndependentAgent` class demonstrates typical utility usage patterns.

```mermaid
graph TB
    subgraph "IndependentAgent"
        INIT["__init__<br/>malib/agent/indepdent_agent.py:33-59"]
        POST_PROC["multiagent_post_process<br/>malib/agent/indepdent_agent.py:61-76"]
    end
    
    subgraph "Utility Dependencies"
        AGENT_ID["AgentID<br/>malib.utils.typing"]
        BATCH["Batch<br/>malib.utils.tianshou_batch"]
        DEVICE["device attribute<br/>tensor placement"]
    end
    
    subgraph "Data Flow"
        INPUT["batch_info<br/>Tuple[Batch, List[int]]"]
        TO_TORCH["batch.to_torch(device)"]
        OUTPUT["processed Batch"]
    end
    
    INIT -->|"type annotation"| AGENT_ID
    POST_PROC -->|"receives"| INPUT
    INPUT -->|"extract"| BATCH
    BATCH -->|"convert"| TO_TORCH
    TO_TORCH --> OUTPUT
    DEVICE --> TO_TORCH
```

**Diagram: Utility Integration in IndependentAgent**

The `multiagent_post_process` method [malib/agent/indepdent_agent.py:61-76]() shows how the `Batch` object from `malib.utils.tianshou_batch` is used to process training data. The method validates input types, extracts the batch, converts tensors to PyTorch format on the appropriate device, and returns the processed data.

Sources: [malib/agent/indepdent_agent.py:25-76]()

### Distributed System Utilities

Utilities support distributed execution by providing consistent data formats and type definitions across Ray actors.

| Utility Category | Role in Distributed Systems |
|-----------------|----------------------------|
| `tianshou_batch` | Serializable data structure for inter-actor communication |
| `typing` | Consistent identifiers for agents and policies across actors |
| `logging` | Centralized logging across distributed workers |
| `timing` | Performance profiling of distributed operations |

### Game-Theoretic Analysis Utilities

The `exploitability` module provides specialized utilities for computing game-theoretic metrics, which are essential for PSRO algorithms.

```mermaid
graph TB
    subgraph "exploitability module"
        NASH_CONV["nash_conv<br/>Nash convergence metric"]
        EXPLOIT["exploitability<br/>Strategy exploitability"]
        METRICS["Other metrics"]
    end
    
    subgraph "PSRO Pipeline"
        PAYOFF_MGR["PayoffManager"]
        EQUILIBRIUM["Equilibrium<br/>computation"]
        CONVERGENCE["Convergence<br/>check"]
        STOPPING_COND["Stopping condition<br/>evaluation"]
    end
    
    PAYOFF_MGR -->|"payoff matrix"| EQUILIBRIUM
    EQUILIBRIUM -->|"strategy"| NASH_CONV
    NASH_CONV -->|"metric value"| CONVERGENCE
    CONVERGENCE -->|"threshold check"| STOPPING_COND
    
    EXPLOIT --> CONVERGENCE
    METRICS --> CONVERGENCE
```

**Diagram: Game-Theoretic Utilities in PSRO**

Sources: [docs/source/api/malib.utils.rst:28-34]()

## Common Utility Patterns

### Batch Processing Pattern

The `Batch` object is used consistently throughout MALib for handling trajectory data. Key operations include:

1. **Creation**: Batches are created from environment trajectories
2. **Serialization**: Batches are serialized for storage in `OfflineDataset`
3. **Deserialization**: Batches are deserialized when sampled for training
4. **Device Transfer**: `batch.to_torch(device=device)` converts to PyTorch tensors
5. **Post-processing**: Agent-specific transformations before training

### Logging and Monitoring Pattern

MALib employs a consistent logging pattern:

1. **Logger Initialization**: Loggers are configured via the `logging` module
2. **Structured Logging**: Events include experiment tags, runtime IDs, and timestamps
3. **Multi-level Logging**: Console output, file logging, and TensorBoard integration
4. **Distributed Logging**: Ray actors log to centralized storage

### Type Safety Pattern

Type annotations using `malib.utils.typing` ensure consistency:

- `AgentID`: Identifies individual agents in multi-agent environments
- `PolicyID`: Identifies specific policy instances
- Function signatures use type hints for clarity and validation

Sources: [malib/agent/indepdent_agent.py:25-76](), [docs/source/api/malib.utils.rst:1-139]()

## Dependency Management

The utility modules have minimal external dependencies, making them stable foundation components. Key dependencies include:

| External Library | Used By | Purpose |
|-----------------|---------|---------|
| PyTorch | `tianshou_batch`, `preprocessor` | Tensor operations |
| NumPy | `statistic`, `data` | Numerical computations |
| Ray | `typing`, `logging` | Distributed execution context |
| TensorBoard | `monitor` | Experiment visualization |

Sources: [docs/requirements.txt:1-27]()

## Summary

MALib's utility infrastructure provides a comprehensive set of tools that support all aspects of the framework:

- **Data Structures**: `Batch` objects and episode tracking for efficient data handling
- **Type System**: Consistent type definitions for agents, policies, and other entities
- **Preprocessing**: Observation normalization and transformation pipelines
- **Monitoring**: Logging, statistics, timing, and game-theoretic metrics
- **Configuration**: Task registration, parameter scheduling, and stopping conditions

These utilities are designed to be modular, reusable, and tightly integrated with MALib's core components, enabling efficient multi-agent reinforcement learning at scale.

For detailed information on specific categories, see the child pages:
- [Data Processing](#7.1) - Batch objects, episode management, and preprocessing
- [Monitoring and Logging](#7.2) - TensorBoard integration and experiment tracking

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)
- [malib/agent/indepdent_agent.py](malib/agent/indepdent_agent.py)

</details>



## Purpose and Scope

This document describes MALib's data processing infrastructure, including batch data structures, episode management, observation preprocessing, and replay buffer utilities. These components form the foundation for efficient data collection, storage, and consumption throughout the training pipeline.

For information about distributed data storage and access, see [Offline Dataset](#6.2). For monitoring and logging of training metrics, see [Monitoring and Logging](#7.2).

---

## Overview

MALib's data processing system handles the transformation and management of experience data as it flows from environment simulation through storage to policy training. The system is built around several key components:

| Component | Purpose | Key Module |
|-----------|---------|------------|
| **Batch** | Unified data structure for observations, actions, rewards | `malib.utils.tianshou_batch` |
| **Episode** | Trajectory segmentation and management | `malib.utils.episode` |
| **Preprocessor** | Observation normalization and transformation | `malib.utils.preprocessor` |
| **Replay Buffer** | Experience storage with sampling strategies | `malib.utils.replay_buffer` |

Sources: [docs/source/api/malib.utils.rst:1-139]()

---

## Batch Objects

### Tianshou Batch Integration

MALib uses the `Batch` class from the Tianshou library as its primary data container. The `Batch` object provides a flexible, dictionary-like structure with automatic device management and batch operations.

**Key Features:**
- **Nested Structure**: Supports hierarchical data organization
- **Device Management**: Automatic tensor movement between CPU/GPU
- **Vectorization**: Efficient operations across multiple samples
- **Slice Operations**: Supports indexing and slicing like numpy arrays

### Batch Structure

```mermaid
graph TB
    subgraph "Batch Data Structure"
        BATCH["Batch Object<br/>(malib.utils.tianshou_batch)"]
        
        OBS["obs<br/>Observations"]
        ACT["act<br/>Actions"]
        REW["rew<br/>Rewards"]
        DONE["done<br/>Terminal Flags"]
        INFO["info<br/>Additional Data"]
        
        NEXT_OBS["obs_next<br/>Next Observations"]
        POLICY_OUT["policy<br/>Policy Outputs"]
        
        BATCH --> OBS
        BATCH --> ACT
        BATCH --> REW
        BATCH --> DONE
        BATCH --> INFO
        BATCH --> NEXT_OBS
        BATCH --> POLICY_OUT
    end
    
    subgraph "Operations"
        TO_TORCH["to_torch(device)<br/>Move to GPU/CPU"]
        SPLIT["split(size)<br/>Batch Splitting"]
        CAT["cat(batches)<br/>Concatenation"]
        STACK["stack(batches)<br/>Stacking"]
    end
    
    BATCH -.-> TO_TORCH
    BATCH -.-> SPLIT
    BATCH -.-> CAT
    BATCH -.-> STACK
    
    subgraph "Usage Sites"
        AGENT["IndependentAgent<br/>multiagent_post_process()"]
        DATASET["OfflineDataset<br/>Experience Storage"]
        TRAINER["Trainer Classes<br/>Gradient Computation"]
    end
    
    BATCH --> AGENT
    BATCH --> DATASET
    BATCH --> TRAINER
```

### Agent Integration

The `IndependentAgent` class demonstrates typical batch processing patterns:

```
malib.agent.indepdent_agent.py:61-76
multiagent_post_process() method:
- Receives batch_info as Tuple[Batch, List[int]]
- Extracts Batch object
- Calls batch.to_torch(device=self.device)
- Returns processed batch for training
```

**Code Reference:**
- Batch import: [malib/agent/indepdent_agent.py:28]()
- Post-processing: [malib/agent/indepdent_agent.py:61-76]()
- Type annotations: [malib/agent/indepdent_agent.py:63-65]()

Sources: [malib/agent/indepdent_agent.py:1-77](), [docs/source/api/malib.utils.rst:116-122]()

---

## Episode Management

### Episode Representation

The `malib.utils.episode` module provides utilities for managing trajectories and episode boundaries. Episodes represent complete or partial sequences of environment interactions.

**Episode Components:**

| Field | Type | Description |
|-------|------|-------------|
| **observations** | Array/Tensor | Sequence of observations |
| **actions** | Array/Tensor | Sequence of actions taken |
| **rewards** | Array/Tensor | Sequence of rewards received |
| **dones** | Boolean Array | Episode termination indicators |
| **infos** | List[Dict] | Additional metadata per step |
| **length** | int | Number of steps in episode |

### Episode Processing Pipeline

```mermaid
graph LR
    subgraph "Data Collection"
        ENV["Environment<br/>Simulation"]
        ROLLOUT["RolloutWorker<br/>Step Collection"]
    end
    
    subgraph "Episode Processing"
        SEGMENT["Episode Segmentation<br/>(malib.utils.episode)"]
        BATCH_CREATE["Batch Creation<br/>from Episodes"]
    end
    
    subgraph "Storage"
        LOCAL_BUFFER["Local Buffer<br/>(optional)"]
        OFFLINE_DS["OfflineDataset<br/>Ray Actor"]
    end
    
    subgraph "Consumption"
        SAMPLE["Batch Sampling<br/>for Training"]
        PREPROC["Preprocessing<br/>Pipeline"]
        TRAIN["Trainer<br/>Gradient Update"]
    end
    
    ENV --> ROLLOUT
    ROLLOUT --> SEGMENT
    SEGMENT --> BATCH_CREATE
    BATCH_CREATE --> LOCAL_BUFFER
    BATCH_CREATE --> OFFLINE_DS
    LOCAL_BUFFER --> OFFLINE_DS
    OFFLINE_DS --> SAMPLE
    SAMPLE --> PREPROC
    PREPROC --> TRAIN
```

### Episode Types

**Full Episodes:**
- Complete trajectories from initial state to terminal state
- Used for Monte Carlo returns and episodic metrics
- Stored with episode-level statistics

**Partial Episodes:**
- Incomplete trajectories (e.g., from parallel environments)
- Require value bootstrapping for return estimation
- Common in continuous/long-horizon tasks

**Multi-Agent Episodes:**
- Contains data for multiple agents
- Indexed by agent ID
- May have agent-specific termination conditions

Sources: [docs/source/api/malib.utils.rst:20-26]()

---

## Preprocessing

### Preprocessor Architecture

The `malib.utils.preprocessor` module provides observation transformation and normalization capabilities. Preprocessors are used to standardize inputs before feeding them to neural networks.

```mermaid
graph TB
    subgraph "Preprocessor Types"
        IDENTITY["Identity<br/>No transformation"]
        NORMALIZE["Normalize<br/>Mean/Std scaling"]
        CLIP["Clip<br/>Value bounds"]
        FLATTEN["Flatten<br/>Reshape operations"]
    end
    
    subgraph "Integration Points"
        POLICY["Policy Classes<br/>self.preprocessor"]
        AGENT["AgentInterface<br/>Preprocessor Config"]
        ENV_WRAP["Environment Wrappers<br/>Observation Space"]
    end
    
    subgraph "Processing Flow"
        RAW_OBS["Raw Observation<br/>from Environment"]
        PREPROC_FUNC["Preprocessor.transform()"]
        PROCESSED["Processed Observation<br/>to Neural Network"]
    end
    
    POLICY --> PREPROC_FUNC
    AGENT --> POLICY
    ENV_WRAP --> RAW_OBS
    
    RAW_OBS --> PREPROC_FUNC
    PREPROC_FUNC --> PROCESSED
    
    IDENTITY -.implements.-> PREPROC_FUNC
    NORMALIZE -.implements.-> PREPROC_FUNC
    CLIP -.implements.-> PREPROC_FUNC
    FLATTEN -.implements.-> PREPROC_FUNC
```

### Common Preprocessing Operations

**Normalization:**
- Running mean and standard deviation estimation
- Z-score normalization: `(x - mean) / std`
- Optional clipping to prevent outliers

**Flattening:**
- Reshape multi-dimensional observations
- Convert image observations to vectors
- Necessary for fully-connected networks

**Clipping:**
- Bound observation values to valid ranges
- Prevent numerical instability
- Environment-specific constraints

**Identity:**
- Pass-through operation
- Used when observations are pre-normalized
- Default for discrete/categorical observations

### Preprocessor Configuration

Preprocessors are typically configured in the algorithm specification:

| Parameter | Type | Description |
|-----------|------|-------------|
| `preprocess_obs` | bool | Enable observation preprocessing |
| `normalize_obs` | bool | Apply running normalization |
| `clip_obs` | float | Clipping threshold (if enabled) |
| `flatten_obs` | bool | Flatten multi-dimensional inputs |

Sources: [docs/source/api/malib.utils.rst:68-74]()

---

## Replay Buffers

### Buffer Architecture

The `malib.utils.replay_buffer` module implements experience replay buffers for off-policy algorithms. Buffers store transitions and provide sampling mechanisms for training.

```mermaid
graph TB
    subgraph "Buffer Implementations"
        BASE["ReplayBuffer<br/>Base Class"]
        UNIFORM["UniformBuffer<br/>Random Sampling"]
        PRIORITY["PrioritizedBuffer<br/>TD-Error Priority"]
    end
    
    subgraph "Buffer Operations"
        ADD["add(transition)<br/>Store Experience"]
        SAMPLE["sample(batch_size)<br/>Get Training Batch"]
        CLEAR["clear()<br/>Empty Buffer"]
        SIZE["__len__()<br/>Current Size"]
    end
    
    subgraph "Data Flow"
        ROLLOUT["RolloutWorker<br/>Generate Transitions"]
        BUFFER_STORE["Buffer Storage<br/>Local or Remote"]
        TRAINER_SAMPLE["Trainer<br/>Sample Batches"]
    end
    
    BASE --> UNIFORM
    BASE --> PRIORITY
    
    UNIFORM --> ADD
    UNIFORM --> SAMPLE
    UNIFORM --> CLEAR
    UNIFORM --> SIZE
    
    ROLLOUT --> BUFFER_STORE
    BUFFER_STORE --> ADD
    SAMPLE --> TRAINER_SAMPLE
```

### Replay Buffer Types

**Uniform Replay Buffer:**
- Random sampling from stored experiences
- Simple and efficient
- Used by DQN, SAC, DDPG variants
- Fixed capacity with FIFO replacement

**Prioritized Experience Replay:**
- Sample based on TD-error magnitude
- Improves sample efficiency
- Requires priority updates after training
- Importance sampling weights for bias correction

**Episode-Based Buffer:**
- Stores complete episodes
- Useful for on-policy methods
- Enables trajectory-level operations
- Common in policy gradient algorithms

### Buffer Configuration

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `capacity` | Maximum number of transitions | 10^5 - 10^6 |
| `batch_size` | Training batch size | 32 - 512 |
| `alpha` | Priority exponent (if prioritized) | 0.6 |
| `beta` | Importance sampling (if prioritized) | 0.4 - 1.0 |
| `min_size` | Minimum size before sampling | 1000 - 10000 |

### Local vs. Remote Buffers

**Local Buffers:**
- Managed by individual agent actors
- Fast access, no network overhead
- Limited to single-agent data
- Configured via `local_buffer_config` in AgentInterface

**Remote Buffers (OfflineDataset):**
- Centralized storage via Ray actor
- Shared across multiple agents/workers
- Enables experience sharing
- See [Offline Dataset](#6.2) for details

Sources: [docs/source/api/malib.utils.rst:76-82](), [malib/agent/indepdent_agent.py:44]()

---

## Data Flow in MALib

### End-to-End Data Pipeline

This diagram shows how data flows through MALib's processing infrastructure, connecting environment simulation to policy training.

```mermaid
graph TB
    subgraph "1. Generation"
        ENV["VectorEnv<br/>Parallel Environments"]
        INFERENCE["InferenceWorkerSet<br/>Policy Execution"]
        STEP["env.step(actions)<br/>Returns (obs, rew, done, info)"]
    end
    
    subgraph "2. Collection"
        WORKER["RolloutWorker<br/>Trajectory Assembly"]
        EPISODE_MGR["Episode Management<br/>(malib.utils.episode)"]
        BATCH_BUILD["Batch Construction<br/>(malib.utils.tianshou_batch)"]
    end
    
    subgraph "3. Storage"
        LOCAL["Local Buffer<br/>(optional)"]
        REMOTE["OfflineDataset<br/>Ray Actor"]
        REPLAY["Replay Buffer<br/>(malib.utils.replay_buffer)"]
    end
    
    subgraph "4. Processing"
        SAMPLE_OP["sample_batch()<br/>Retrieve Training Data"]
        PREPROC_OP["Preprocessor.transform()<br/>(malib.utils.preprocessor)"]
        DEVICE_MOVE["batch.to_torch(device)<br/>Move to GPU"]
    end
    
    subgraph "5. Training"
        POST_PROCESS["Agent.multiagent_post_process()<br/>Agent-Specific Processing"]
        TRAINER["Trainer.train_step()<br/>Gradient Computation"]
        UPDATE["Policy Update<br/>Network Weights"]
    end
    
    ENV --> INFERENCE
    INFERENCE --> STEP
    STEP --> WORKER
    WORKER --> EPISODE_MGR
    EPISODE_MGR --> BATCH_BUILD
    
    BATCH_BUILD --> LOCAL
    BATCH_BUILD --> REMOTE
    LOCAL --> REMOTE
    REMOTE --> REPLAY
    
    REPLAY --> SAMPLE_OP
    SAMPLE_OP --> PREPROC_OP
    PREPROC_OP --> DEVICE_MOVE
    
    DEVICE_MOVE --> POST_PROCESS
    POST_PROCESS --> TRAINER
    TRAINER --> UPDATE
```

### Key Data Transformations

**Environment Output → Batch:**
1. Raw environment tuples: `(obs, reward, done, info)`
2. Accumulate into episode buffers
3. Convert to Batch object with proper structure
4. Add metadata (agent IDs, policy IDs, timesteps)

**Batch → Training Input:**
1. Sample batch from replay buffer
2. Apply preprocessing (normalization, clipping)
3. Move to training device (GPU)
4. Agent-specific post-processing
5. Feed to trainer's neural networks

**Batch Composition for Multi-Agent:**
- Per-agent observations and actions
- Joint reward signals (if applicable)
- Individual done flags
- Agent identification metadata

### Performance Considerations

**Memory Management:**
- Batch objects use lazy copying
- Device transfers minimized
- Episode segmentation reduces peak memory

**Computational Efficiency:**
- Vectorized operations on batches
- Preprocessing applied in batch mode
- Device pinning for faster GPU transfers

**Distributed Coordination:**
- Asynchronous data generation
- Non-blocking batch sampling
- Pipeline parallelism between collection and training

Sources: [malib/agent/indepdent_agent.py:61-76](), [docs/source/api/malib.utils.rst:12-18](), [docs/source/api/malib.utils.rst:20-26](), [docs/source/api/malib.utils.rst:68-74](), [docs/source/api/malib.utils.rst:76-82](), [docs/source/api/malib.utils.rst:116-122]()

---

## Integration with Backend Services

### OfflineDataset Integration

The `OfflineDataset` Ray actor (see [Offline Dataset](#6.2)) serves as the primary storage backend for experience data:

**Producer Interface:**
- Rollout workers write episodes/transitions
- Batch objects serialized for remote storage
- Asynchronous writes to prevent blocking

**Consumer Interface:**
- Training agents request batches
- Sampling strategies implemented server-side
- Stream-based consumption for large datasets

**Consumer Pipe Example:**
```
Agent calls:
  dataset.start_consumer_pipe(policy_id)
  
Returns iterator that yields:
  Batch objects for training
  
Agent calls after training:
  dataset.end_consumer_pipe(policy_id)
```

### ParameterServer Coordination

While data flows through OfflineDataset, the ParameterServer (see [Parameter Server](#6.1)) manages policy weights:

**Coordination Pattern:**
1. Agent samples batch from OfflineDataset
2. Agent retrieves current policy weights from ParameterServer
3. Agent processes batch with current policy
4. Agent computes gradients and updates
5. Agent pushes updated weights to ParameterServer

This separation ensures:
- Data and model storage are independent
- Different synchronization strategies can be used
- Scalability for large-scale distributed training

Sources: [malib/agent/indepdent_agent.py:1-77]()

---

## Usage Examples

### Processing Batch Data in Agent

The `IndependentAgent` demonstrates standard batch processing:

```
Input: batch_info (Tuple[Batch, List[int]])
  - Batch: Contains obs, act, rew, done, etc.
  - List[int]: Metadata (e.g., episode lengths)

Processing Steps:
1. Extract Batch from tuple (line 73)
2. Move to training device (line 74)
   batch.to_torch(device=self.device)
3. Return processed batch (line 76)

Output: Processed Batch ready for trainer
```

**Key Points:**
- Type checking ensures correct input format
- Device management handled automatically by Batch
- Minimal processing for independent learning
- More complex agents may add additional transformations

### Batch Fields in Training

Common Batch fields used during training:

| Field | Used By | Purpose |
|-------|---------|---------|
| `obs` | All algorithms | Current state for policy input |
| `act` | All algorithms | Actions for gradient computation |
| `rew` | All algorithms | Reward signals for value estimation |
| `done` | All algorithms | Terminal flags for bootstrapping |
| `obs_next` | Off-policy | Next state for Q-value targets |
| `logp` | Policy gradient | Log probabilities for importance sampling |
| `value` | Actor-critic | Value predictions for advantage estimation |
| `adv` | PPO, A2C | Advantage estimates for policy gradients |

### Data Configuration

Data processing is configured through multiple levels:

**Algorithm Configuration:**
- Preprocessing settings
- Batch size requirements
- Normalization parameters

**Agent Configuration:**
- Local buffer settings
- Device placement
- Post-processing logic

**Scenario Configuration:**
- Global batch size
- Episode length limits
- Data collection frequency

Sources: [malib/agent/indepdent_agent.py:61-76]()

---

# Page: Monitoring and Logging

# Monitoring and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes MALib's monitoring and logging infrastructure, which provides visibility into distributed training experiments. The system integrates TensorBoard for metric visualization, structured logging for debugging, and monitoring utilities for tracking system performance across Ray actors.

For information about data processing utilities and batch management, see [Data Processing](#7.1). For details on distributed execution architecture, see [Distributed Execution with Ray](#3.2).

---

## Overview

MALib's monitoring and logging system operates across three layers:

1. **Logging Layer**: Structured logging for debugging and event tracking via `malib.utils.logging`
2. **Monitoring Layer**: Performance metrics and system statistics via `malib.utils.monitor`
3. **Visualization Layer**: TensorBoard integration for experiment tracking and metric visualization

The system is designed to work seamlessly with Ray's distributed architecture, allowing metrics from multiple actors (training agents, rollout workers, parameter servers) to be aggregated and visualized in a centralized manner.

**Sources**: [setup.py:41-67](), [docs/source/api/malib.utils.rst:44-58]()

---

## Logging Infrastructure

### Logger Configuration

MALib uses Python's standard logging infrastructure enhanced with the `colorlog` library for colored terminal output. The logging system is configured in the `malib.utils.logging` module.

**Key Components**:

| Component | Purpose |
|-----------|---------|
| `colorlog` | Terminal output with color-coded log levels |
| Standard Python logging | File-based logging and formatting |
| Ray logging integration | Distributed logging across actors |

The logging system supports standard log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL) and automatically includes contextual information such as timestamps, module names, and actor identities in distributed settings.

**Sources**: [setup.py:56](), [docs/source/api/malib.utils.rst:44-50]()

### Distributed Logging Architecture

```mermaid
graph TB
    subgraph "Ray Head Node"
        DRIVER["Driver Process<br/>(Main Script)"]
        RAY_DASH["Ray Dashboard<br/>Port 8265"]
        LOG_AGG["Log Aggregator"]
    end
    
    subgraph "Training Actors"
        AGENT1["Agent Actor 1<br/>malib.utils.logging"]
        AGENT2["Agent Actor 2<br/>malib.utils.logging"]
    end
    
    subgraph "Rollout Actors"
        ROLLOUT1["RolloutWorker 1<br/>malib.utils.logging"]
        ROLLOUT2["RolloutWorker 2<br/>malib.utils.logging"]
    end
    
    subgraph "Backend Actors"
        PS["ParameterServer<br/>malib.utils.logging"]
        DS["OfflineDataset<br/>malib.utils.logging"]
    end
    
    subgraph "Logging Outputs"
        CONSOLE["Console Output"]
        LOG_FILES["Log Files<br/>/tmp/ray/session_*/logs/"]
        TB["TensorBoard Logs<br/>runs/ or log_dir/"]
    end
    
    AGENT1 -->|"log messages"| LOG_AGG
    AGENT2 -->|"log messages"| LOG_AGG
    ROLLOUT1 -->|"log messages"| LOG_AGG
    ROLLOUT2 -->|"log messages"| LOG_AGG
    PS -->|"log messages"| LOG_AGG
    DS -->|"log messages"| LOG_AGG
    DRIVER -->|"log messages"| LOG_AGG
    
    LOG_AGG --> CONSOLE
    LOG_AGG --> LOG_FILES
    
    RAY_DASH -.provides access to.-> LOG_FILES
    
    AGENT1 -->|"metrics"| TB
    AGENT2 -->|"metrics"| TB
    ROLLOUT1 -->|"metrics"| TB
    ROLLOUT2 -->|"metrics"| TB
```

**Diagram: Distributed Logging Flow in MALib**

In MALib's distributed architecture, each Ray actor maintains its own logging context. Log messages from all actors are aggregated by Ray's logging infrastructure and made accessible through:
- Console output (for the driver process)
- Individual log files per actor in Ray's session directory
- Ray Dashboard at port 8265 for centralized log viewing

**Sources**: [docs/source/api/malib.utils.rst:44-50]()

---

## TensorBoard Integration

### TensorBoard Configuration

MALib integrates both `tensorboard` and `tensorboardX` packages to provide comprehensive experiment tracking. TensorBoard writers are typically initialized in the training components and scenario execution plans.

**Dependencies**:
- `tensorboard`: Official TensorBoard package
- `tensorboardX`: Extended TensorBoard interface with additional features

**Sources**: [setup.py:46-47](), [docs/requirements.txt:8-9]()

### Metrics Logged

MALib tracks various metrics during training and evaluation:

#### Training Metrics

| Metric Category | Examples | Logged By |
|----------------|----------|-----------|
| **Loss Functions** | Policy loss, value loss, entropy | Trainer classes (DQNTrainer, PPOTrainer, etc.) |
| **Gradient Statistics** | Gradient norm, gradient variance | Agent training loops |
| **Learning Progress** | Episode rewards, success rates | TrainingManager |
| **Algorithm-Specific** | TD error (DQN), advantage estimates (PPO) | Individual algorithm trainers |

#### Evaluation Metrics

| Metric Category | Examples | Logged By |
|----------------|----------|-----------|
| **Performance** | Average episode reward, win rate | RolloutWorkerManager |
| **Game Theory** | Nash convergence, exploitability | PayoffManager, PSRO execution plan |
| **Population Metrics** | Payoff matrices, policy diversity | PSROScenario |

#### System Metrics

| Metric Category | Examples | Logged By |
|----------------|----------|-----------|
| **Resource Usage** | CPU utilization, memory consumption | malib.utils.monitor |
| **Throughput** | Samples per second, FPS | RolloutWorker |
| **Timing** | Training time, rollout time | malib.utils.timing |

**Sources**: [docs/source/api/malib.utils.rst:52-58](), [docs/source/api/malib.utils.rst:124-130]()

### TensorBoard Workflow

```mermaid
graph LR
    subgraph "Training Process"
        TRAINER["Trainer<br/>(PPOTrainer, DQNTrainer)"]
        AGENT["AgentInterface"]
    end
    
    subgraph "Evaluation Process"
        ROLLOUT["RolloutWorkerManager"]
        PAYOFF["PayoffManager"]
    end
    
    subgraph "TensorBoard Backend"
        WRITER["SummaryWriter<br/>(tensorboardX)"]
        EVENT_FILES["Event Files<br/>*.tfevents.*"]
    end
    
    subgraph "Visualization"
        TB_SERVER["TensorBoard Server<br/>tensorboard --logdir=runs"]
        WEB_UI["Web Interface<br/>localhost:6006"]
    end
    
    TRAINER -->|"loss, gradients"| WRITER
    AGENT -->|"episode_reward"| WRITER
    ROLLOUT -->|"evaluation_metrics"| WRITER
    PAYOFF -->|"exploitability"| WRITER
    
    WRITER -->|"writes"| EVENT_FILES
    EVENT_FILES -->|"reads"| TB_SERVER
    TB_SERVER --> WEB_UI
```

**Diagram: TensorBoard Integration Flow**

The TensorBoard workflow in MALib follows this pattern:
1. Training and evaluation components create `SummaryWriter` instances
2. Metrics are logged at regular intervals (e.g., every training step or evaluation episode)
3. Event files are written to disk (typically in `runs/` or a configured log directory)
4. TensorBoard server reads event files and serves a web interface

**Sources**: [setup.py:46-47]()

---

## Monitoring System

### Performance Monitoring

The `malib.utils.monitor` module provides utilities for tracking system-level performance metrics during distributed execution.

**Typical Monitoring Points**:

```mermaid
graph TB
    subgraph "Monitored Components"
        PS["ParameterServer<br/>Weight sync frequency<br/>Queue depth"]
        DS["OfflineDataset<br/>Data pipeline throughput<br/>Buffer utilization"]
        TRAIN["Training Actors<br/>Training throughput<br/>GPU utilization"]
        ROLLOUT["Rollout Workers<br/>Simulation FPS<br/>Inference latency"]
    end
    
    subgraph "Monitoring Module"
        MON["malib.utils.monitor"]
    end
    
    subgraph "Metrics Collection"
        PSUTIL["psutil<br/>System metrics"]
        RAY_STATS["Ray metrics<br/>Actor statistics"]
        CUSTOM["Custom counters<br/>Algorithm-specific"]
    end
    
    PS -->|"reports to"| MON
    DS -->|"reports to"| MON
    TRAIN -->|"reports to"| MON
    ROLLOUT -->|"reports to"| MON
    
    MON --> PSUTIL
    MON --> RAY_STATS
    MON --> CUSTOM
    
    PSUTIL -.provides.-> SYS_METRICS["CPU, Memory, Disk I/O"]
    RAY_STATS -.provides.-> DIST_METRICS["Actor states, Task queue"]
    CUSTOM -.provides.-> ALG_METRICS["Samples collected, Policies trained"]
```

**Diagram: System Monitoring Architecture**

The monitoring system collects metrics from multiple sources:
- **System metrics** via `psutil`: CPU usage, memory consumption, disk I/O
- **Distributed metrics** via Ray: Actor states, task queue lengths, object store usage
- **Custom metrics**: Algorithm-specific counters and timers

**Sources**: [docs/source/api/malib.utils.rst:52-58](), [setup.py:50]()

### Timing Utilities

The `malib.utils.timing` module provides timing and profiling utilities to measure execution time of various components.

**Common Usage Patterns**:
- Timing training iterations
- Measuring rollout performance (frames per second)
- Profiling parameter synchronization overhead
- Tracking end-to-end episode time

**Sources**: [docs/source/api/malib.utils.rst:124-130]()

---

## Logging in Key Components

### Agent Training Loop Logging

Training agents log metrics at multiple stages:

1. **Pre-training**: Configuration parameters, model architecture
2. **During training**: Loss values, gradient statistics, learning rate
3. **Post-training**: Final metrics, model checkpoints

**Key Classes with Logging**:
- `malib.agent.agent_interface.AgentInterface`: High-level training coordination logs
- `malib.rl.*/trainer.py`: Algorithm-specific training metrics
- Individual policy classes: Policy-specific diagnostics

**Sources**: [docs/source/api/malib.rl.coma.rst:20-26]()

### Rollout Worker Logging

Rollout workers log environment interaction metrics:

1. **Episode-level**: Rewards, episode length, termination conditions
2. **Step-level**: Actions taken, observations received
3. **Performance**: Frames per second, inference latency

**Key Classes with Logging**:
- `malib.rollout.rollout_worker.RolloutWorker`: Simulation execution logs
- `malib.rollout.inference_worker.InferenceWorkerSet`: Action computation metrics

### PSRO Execution Logging

PSRO scenarios have specialized logging for game-theoretic analysis:

1. **Population evolution**: New policies added, policy sampling probabilities
2. **Payoff matrices**: Updated game outcomes between policy pairs
3. **Equilibrium computation**: Nash equilibrium solutions, exploitability measures
4. **Convergence metrics**: Nash convergence values over iterations

**Key Classes with Logging**:
- PSRO execution plan functions
- `malib.scenarios.psro_scenario.PSROScenario`
- `PayoffManager`: Game matrix updates

---

## Practical Usage

### Configuring Log Directory

Log directories are typically configured through scenario parameters or command-line arguments when running experiments:

```python
# Example configuration pattern
log_dir = "/path/to/experiment/logs"
tensorboard_dir = os.path.join(log_dir, "tensorboard")
```

Common directory structure:
```
experiment_name/
├── logs/              # Text logs
├── tensorboard/       # TensorBoard event files
├── checkpoints/       # Model checkpoints
└── results/           # Evaluation results
```

### Viewing Logs During Training

**Ray Dashboard**: Access at `http://localhost:8265` (or configured port)
- View actor logs in real-time
- Monitor resource usage across cluster
- Inspect task execution timeline

**TensorBoard**: Launch with `tensorboard --logdir=<tensorboard_dir>`
- View training curves
- Compare multiple runs
- Analyze hyperparameter effects

**Console Output**: Real-time logs from the driver process with color-coded severity levels

### Log Verbosity Control

Log verbosity is typically controlled through:
1. Python logging level configuration (DEBUG, INFO, WARNING, ERROR)
2. Environment variables (e.g., `RAY_LOG_LEVEL`)
3. Scenario configuration parameters

---

## Best Practices

### Logging Frequency

| Component | Recommended Frequency |
|-----------|----------------------|
| Training metrics | Every N training steps (e.g., every 100 steps) |
| Evaluation metrics | After each evaluation episode |
| System metrics | Every M seconds (e.g., every 30 seconds) |
| Checkpoints | Based on performance improvements or time intervals |

### Metric Naming Conventions

Use hierarchical naming for TensorBoard organization:
- `train/policy_loss`
- `train/value_loss`
- `eval/episode_reward`
- `eval/win_rate`
- `system/cpu_usage`
- `system/memory_mb`

### Distributed Logging Considerations

In distributed settings:
- Include actor ID or rank in log messages for traceability
- Use centralized metric aggregation to avoid duplicate logging
- Be mindful of logging overhead in high-throughput components
- Use sampling for verbose debug logs in production

---

## Integration with Experiment Tracking

### Checkpointing and Model Saving

While not strictly logging, checkpoint management is closely related to experiment tracking. MALib typically saves:
- Policy network weights
- Optimizer states
- Training metadata (step count, episode count)
- Best model based on evaluation metrics

### Reproducibility Information

Logged information for reproducibility includes:
- Random seeds used
- Hyperparameter configurations
- Environment versions
- Software dependencies (Ray version, Python version)
- Hardware specifications

---

## Summary

MALib's monitoring and logging system provides comprehensive visibility into distributed multi-agent training:

- **Structured logging** via `malib.utils.logging` with color-coded console output
- **TensorBoard integration** for training and evaluation metric visualization
- **System monitoring** via `malib.utils.monitor` for performance tracking
- **Distributed architecture support** with Ray-aware logging across actors
- **PSRO-specific metrics** for game-theoretic analysis and convergence tracking

The system is designed to handle the complexity of distributed, population-based training while maintaining clear visibility into both algorithm performance and system health.

**Sources**: [setup.py:41-67](), [docs/source/api/malib.utils.rst:44-58](), [docs/requirements.txt:1-27]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This guide provides essential information for developers who want to contribute to MALib, including setting up a development environment, understanding code standards, and working with the development workflow. This page covers the overall development process and project structure.

For detailed instructions on submitting contributions, see [Contributing](#8.1). For comprehensive information about the test infrastructure and CI/CD pipeline, see [Testing and CI](#8.2).

---

## Development Environment Setup

### Prerequisites

MALib requires the following prerequisites for development:

- **Operating System**: Linux (Ubuntu 18.04 or later)
- **Python Version**: 3.8 or above (3.8.14 recommended)
- **Package Manager**: [Conda](https://docs.conda.io/en/latest/miniconda.html) (strongly recommended)
- **Version Control**: Git

### Creating a Development Environment

The development setup differs from a standard user installation by including additional tools for testing, documentation building, and code quality checks.

**Step 1: Create and activate conda environment**

```bash
conda create -n malib-dev python==3.8 -y
conda activate malib-dev
```

**Step 2: Clone the repository**

```bash
git clone https://github.com/sjtu-marl/malib.git
cd malib
```

**Step 3: Install MALib in development mode**

```bash
# Install core dependencies
pip install -e .

# Install development dependencies (testing, linting, docs)
pip install -e .[dev]

# Install SMAC environment (optional but recommended)
pip install git+https://github.com/oxwhirl/smac.git

# Install Atari ROMs (if using Gym Atari environments)
AutoROM -y
```

The `-e` flag installs MALib in "editable" mode, meaning changes to the source code immediately affect the installed package without reinstallation.

**Step 4: Verify installation**

```bash
# Export Python path (if not using pip install -e)
export PYTHONPATH=./

# Run a quick example
python examples/run_gym.py
```

Sources: [README.md:18-27](), [README.md:52-62](), [.github/workflows/test.yml:29-35]()

---

## Code Standards and Formatting

### Code Formatter: Black

MALib uses [Black](https://black.readthedocs.io/) version 22.3.0 as the automatic code formatter. Black enforces a consistent code style across the entire codebase, eliminating debates about formatting.

**Installing Black:**

```bash
pip install black==22.3.0
```

**Checking code formatting:**

```bash
# Check if code matches Black's style (without modifying files)
black --check .

# Format all files in place
black .
```

The CI pipeline automatically checks all commits for Black compliance. Any pull request with formatting violations will fail the formatting check.

### Python Version Compatibility

- **Target Version**: Python 3.8+
- **CI Testing Version**: Python 3.8.14

Code should be written to maintain compatibility with Python 3.8 while taking advantage of modern Python features when appropriate.

### Import Organization

- Standard library imports first
- Third-party library imports second  
- Local application imports last
- Each group separated by a blank line
- Imports sorted alphabetically within each group

### Documentation Standards

- Public functions and classes should have docstrings
- Use [Google-style docstrings](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- Document parameters, return values, and exceptions
- Include usage examples for complex APIs

Sources: [.github/workflows/test.yml:6-20]()

---

## Project Structure Overview

Understanding the organization of the MALib codebase is essential for effective development. The following diagram maps the logical components to their physical locations in the repository.

### Repository Structure Map

```mermaid
graph TB
    subgraph "malib/"
        RUNNER["malib/runner<br/>Run orchestration"]
        SCENARIOS["malib/scenarios/<br/>PSROScenario<br/>MARLScenario"]
        
        subgraph "malib/agent/"
            AGENT_MGR["agent_manager.py<br/>TrainingManager"]
            AGENT_IF["agent_interface.py<br/>AgentInterface"]
            INDEP["indepdent_agent.py<br/>IndependentAgent"]
        end
        
        subgraph "malib/rl/"
            RL_COMMON["common/<br/>Policy, Trainer"]
            DQN["dqn/"]
            PPO["ppo/"]
            MAPPO["mappo/"]
            OTHER_ALGOS["a2c/, coma/, maddpg/<br/>pg/, qmix/, sac/"]
        end
        
        subgraph "malib/rollout/"
            ROLLOUT_MGR["rollout_worker_manager.py"]
            ROLLOUT_WORKER["rollout_worker.py"]
            INF_WORKER["inference/"]
        end
        
        subgraph "malib/backend/"
            PARAM_SERVER["parameter_server.py<br/>ParameterServer"]
            DATASET["offline_dataset_server.py<br/>OfflineDataset"]
        end
        
        subgraph "malib/envs/"
            ENV_BASE["env.py<br/>Environment"]
            VECTOR["vector_env.py<br/>VectorEnv"]
            GYM_ENV["gym.py"]
            PZ_ENV["pettingzoo.py"]
            OS_ENV["open_spiel.py"]
            SMAC_ENV["sc2.py"]
        end
        
        subgraph "malib/utils/"
            DATA["data.py<br/>Batch, Episode"]
            LOGGING["logging.py"]
            TIMING["timing.py"]
            CONFIGS["configs/"]
        end
    end
    
    subgraph "examples/"
        PSRO_EX["run_psro.py"]
        GYM_EX["run_gym.py"]
        OTHER_EX["run_*.py"]
    end
    
    subgraph "tests/"
        TEST_AGENT["test_agent/"]
        TEST_ENV["test_env/"]
        TEST_RL["test_rl/"]
        TEST_ROLLOUT["test_rollout/"]
        TEST_BACKEND["test_backend/"]
    end
    
    subgraph "Root Files"
        README["README.md"]
        SETUP["setup.py"]
        INSTALL["install.sh"]
        MAKEFILE["Makefile"]
        CONTRIBUTING["CONTRIBUTING.md"]
    end
```

### Key Directory Descriptions

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `malib/runner/` | Orchestration and execution planning | `run.py` |
| `malib/scenarios/` | Scenario definitions (PSRO, MARL) | `psro_scenario.py`, `marl_scenario.py` |
| `malib/agent/` | Agent interfaces and training management | `agent_interface.py`, `agent_manager.py` |
| `malib/rl/` | Algorithm implementations | `dqn/`, `ppo/`, `mappo/`, etc. |
| `malib/rollout/` | Environment simulation and data collection | `rollout_worker_manager.py` |
| `malib/backend/` | Distributed backend services (Ray actors) | `parameter_server.py`, `offline_dataset_server.py` |
| `malib/envs/` | Environment integrations | `gym.py`, `pettingzoo.py`, `open_spiel.py` |
| `malib/utils/` | Utility functions and data structures | `data.py`, `logging.py` |
| `examples/` | Example scripts demonstrating usage | `run_psro.py`, `run_gym.py` |
| `tests/` | Test suite | `test_*` directories |

Sources: [README.md:40-48]()

---

## Local Development Workflow

The typical development workflow follows these stages: modify code, check formatting, run tests locally, build documentation, and commit changes.

### Development Workflow Diagram

```mermaid
graph LR
    START["Clone<br/>Repository"] --> BRANCH["Create<br/>Feature Branch"]
    BRANCH --> DEVELOP["Modify<br/>Code"]
    DEVELOP --> FORMAT["Check<br/>Black Formatting"]
    FORMAT --> |"Fails"| FIX_FORMAT["Run black ."]
    FIX_FORMAT --> FORMAT
    FORMAT --> |"Passes"| TEST["Run Tests<br/>Locally"]
    TEST --> |"Fails"| DEBUG["Debug and<br/>Fix Issues"]
    DEBUG --> TEST
    TEST --> |"Passes"| DOCS["Build Docs<br/>(if applicable)"]
    DOCS --> COMMIT["Commit<br/>Changes"]
    COMMIT --> PUSH["Push to<br/>Fork"]
    PUSH --> PR["Create<br/>Pull Request"]
    PR --> CI_CHECK["CI Pipeline<br/>Runs"]
    CI_CHECK --> |"Passes"| REVIEW["Code<br/>Review"]
    CI_CHECK --> |"Fails"| DEVELOP
    REVIEW --> |"Approved"| MERGE["Merge"]
    REVIEW --> |"Changes Requested"| DEVELOP
```

### Step-by-Step Workflow

**1. Create a feature branch**

```bash
git checkout -b feature/my-new-feature
```

**2. Make your code changes**

Edit files in the `malib/` directory or add new test cases in `tests/`.

**3. Check code formatting**

```bash
# Check if code is properly formatted
black --check .

# If check fails, auto-format the code
black .
```

**4. Run tests locally**

```bash
# Run all tests
make test

# Run tests with verbose output
make test-verbose

# Run specific test file
pytest tests/test_agent/test_agent_interface.py -v
```

**5. Build documentation (if you changed docs)**

```bash
# Compile documentation
make docs-compile

# Start local docs server at http://localhost:8000
make docs-view
```

**6. Commit and push**

```bash
git add .
git commit -m "Add feature: description of changes"
git push origin feature/my-new-feature
```

Sources: [README.md:66-78](), [.github/workflows/test.yml:15-20](), [.github/workflows/test.yml:36-37]()

---

## Continuous Integration Pipeline

MALib uses GitHub Actions for continuous integration. Every push and pull request triggers the CI pipeline, which validates code quality and functionality.

### CI Pipeline Stages

```mermaid
graph TB
    TRIGGER["Push/PR<br/>Trigger"] --> PARALLEL_START{" "}
    
    PARALLEL_START --> FORMAT_JOB["Formatting Job"]
    PARALLEL_START --> BUILD_JOB["Build & Test Job"]
    
    subgraph "Formatting Check"
        FORMAT_JOB --> SETUP_PY1["Setup Python 3.8"]
        SETUP_PY1 --> INSTALL_BLACK["Install<br/>black==22.3.0"]
        INSTALL_BLACK --> RUN_BLACK["Run<br/>black --check ."]
        RUN_BLACK --> FORMAT_RESULT{" "}
    end
    
    subgraph "Build and Test"
        BUILD_JOB --> SETUP_PY2["Setup Python 3.8"]
        SETUP_PY2 --> INSTALL_DEPS["Install<br/>Dependencies"]
        INSTALL_DEPS --> INSTALL_MALIB["pip install -e .<br/>pip install -e .[dev]"]
        INSTALL_MALIB --> INSTALL_SMAC["Install SMAC<br/>from GitHub"]
        INSTALL_SMAC --> AUTOROM["AutoROM -y"]
        AUTOROM --> RUN_TESTS["Run Tests<br/>make test-verbose"]
        RUN_TESTS --> UPLOAD_COV["Upload Coverage<br/>to Codecov"]
        UPLOAD_COV --> BUILD_RESULT{" "}
    end
    
    FORMAT_RESULT --> FINAL_CHECK{" "}
    BUILD_RESULT --> FINAL_CHECK
    
    FINAL_CHECK --> |"All Pass"| SUCCESS["CI Success<br/>✓"]
    FINAL_CHECK --> |"Any Fail"| FAILURE["CI Failure<br/>✗"]
```

### CI Configuration Details

The CI pipeline is defined in [.github/workflows/test.yml:1-44](). It consists of two parallel jobs:

**Formatting Job:**
- Checks code formatting with Black 22.3.0
- Fails if any file doesn't match Black's style
- Fast feedback on formatting issues

**Build Job:**
- Sets up Python 3.8.14 environment
- Installs MALib with development dependencies
- Installs SMAC from GitHub repository
- Runs AutoROM for Atari environment setup
- Executes full test suite with `make test-verbose`
- Uploads coverage reports to Codecov

### Ensuring CI Success

Before pushing code, verify locally that:

1. **Formatting passes**: `black --check .` returns no errors
2. **Tests pass**: `make test-verbose` completes successfully
3. **No new warnings**: Check test output for deprecation warnings
4. **Coverage maintained**: New code includes appropriate tests

If CI fails on your pull request, check the GitHub Actions logs for specific error messages and fix the issues locally before pushing again.

Sources: [.github/workflows/test.yml:1-44](), [README.md:10]()

---

## Building and Viewing Documentation

MALib uses Sphinx for documentation generation. The documentation source files are in the `docs/` directory, and compiled HTML output goes to `docs/_build/`.

### Building Documentation Locally

**Prerequisites:**

```bash
pip install -e .[dev]
```

This installs Sphinx and related documentation tools.

**Compile documentation:**

```bash
make docs-compile
```

This command runs Sphinx to generate HTML documentation from the source files.

**View documentation:**

```bash
make docs-view
```

This starts a local web server at `http://localhost:8000` where you can browse the compiled documentation.

### Documentation Workflow

1. **Edit documentation**: Modify files in `docs/` or add docstrings to code
2. **Compile**: Run `make docs-compile` to build HTML
3. **Check for errors**: Look for warnings in the build output
4. **View locally**: Run `make docs-view` and check rendered pages
5. **Iterate**: Fix any issues and rebuild

The online documentation at [https://malib.readthedocs.io](https://malib.readthedocs.io) is automatically built from the `main` branch.

Sources: [README.md:64-78]()

---

## Development Tools and Recommendations

### Recommended IDE Setup

**Visual Studio Code:**
- Install Python extension
- Configure Black as the formatter
- Set format on save in settings
- Install PyTest extension for test running

**PyCharm:**
- Configure Black as external tool
- Enable PyTest as test runner
- Set up remote interpreter for Ray cluster debugging

### Useful Development Commands

| Command | Purpose |
|---------|---------|
| `black .` | Format all code with Black |
| `black --check .` | Check formatting without changes |
| `make test` | Run test suite |
| `make test-verbose` | Run tests with detailed output |
| `pytest tests/test_agent/ -v` | Run specific test directory |
| `pytest -k "test_name" -v` | Run tests matching pattern |
| `make docs-compile` | Build documentation |
| `make docs-view` | Start documentation server |
| `ray start --head` | Start local Ray cluster |
| `ray stop` | Stop Ray cluster |

### Environment Variables

When running examples or tests, you may need to set:

```bash
export PYTHONPATH=./
```

This ensures Python can find the `malib` package when running from the repository root. This is not needed if you installed with `pip install -e .`.

Sources: [README.md:52-62]()

---

## Next Steps

For detailed information on specific development topics:

- **Submitting Contributions**: See [Contributing](#8.1) for pull request guidelines, code review process, and community standards
- **Testing Infrastructure**: See [Testing and CI](#8.2) for comprehensive information on writing tests, test coverage requirements, and CI/CD details

### Quick Reference Links

- **Repository**: https://github.com/sjtu-marl/malib
- **Documentation**: https://malib.readthedocs.io
- **Contributing Guide**: See [CONTRIBUTING.md](https://github.com/sjtu-marl/malib/blob/main/CONTRIBUTING.md)
- **CI Status**: See build badges in [README.md:7-10]()
- **License**: MIT License [LICENSE:1-21]()

Sources: [README.md:80-100]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



This document provides instructions for contributing to MALib, including setting up a development environment, running tests, maintaining code quality standards, and submitting pull requests. 

For information about the overall testing infrastructure and CI/CD configuration details, see [Testing and CI](#8.2).

---

## Purpose and Scope

This guide covers:
- Setting up a development environment for MALib
- Code formatting and quality standards
- Running the test suite locally
- Pull request submission workflow
- Understanding the CI/CD pipeline

Developers should follow these guidelines to ensure their contributions integrate smoothly with the existing codebase.

---

## Development Environment Setup

### Prerequisites

MALib requires the following baseline environment:

| Requirement | Version/Details |
|------------|----------------|
| Operating System | Linux (Ubuntu 18.04+) |
| Python | 3.8+ (3.8.14 tested in CI) |
| Package Manager | conda (recommended) |
| GPU Support | Optional (CUDA 11.3 compatible) |

### Installation for Development

#### Creating the Conda Environment

```bash
# Create and activate conda environment
conda create -n malib python==3.8 -y
conda activate malib

# Navigate to repository root
cd malib
```

#### Installing Dependencies

The repository provides an installation script that configures the environment:

```bash
# Run the installation script
./install.sh
```

The [install.sh:1-27]() script performs the following operations:

1. **Configures conda mirrors** [install.sh:2-20]() for faster downloads (Tsinghua mirrors)
2. **Installs PyTorch** [install.sh:21]() with CUDA 11.3 support:
   - `pytorch==1.12.1`
   - `torchvision==0.13.1`
   - `torchaudio==0.12.1`
3. **Configures pip mirrors** [install.sh:22]() (SJTU mirror)
4. **Installs MALib in editable mode** [install.sh:24]() using `pip install -e .`
5. **Installs SMAC** [install.sh:25]() from source

#### Editable Installation

For active development, install MALib in editable mode to immediately reflect code changes:

```bash
pip install -e .
```

For development tools (testing, documentation, linting):

```bash
pip install -e .[dev]
```

The editable installation allows modifications to the MALib source code to take effect without reinstalling the package.

#### Environment Validation

After installation, verify the setup by running quick start examples:

```bash
# Set Python path (if not installed with pip -e)
export PYTHONPATH=./

# Test PSRO example
python examples/run_psro.py

# Test RL example
python examples/run_gym.py
```

**Sources:** [README.md:16-27](), [README.md:50-62](), [install.sh:1-27]()

---

## Code Quality Standards

### Code Formatting with Black

MALib enforces consistent code formatting using **Black** version 22.3.0.

#### Installation

```bash
pip install black==22.3.0
```

#### Running Black Locally

Before committing changes, format your code:

```bash
# Format all Python files in the repository
black .

# Check formatting without making changes
black --check .

# Format specific files or directories
black malib/scenarios/
black examples/run_psro.py
```

#### Black Configuration

Black uses default settings with no custom configuration. All Python files should conform to Black's opinionated style.

### Pre-Commit Checks

Before submitting code, ensure:

1. **Formatting compliance**: Run `black --check .`
2. **Tests pass**: Run `make test-verbose`
3. **No import errors**: Verify `PYTHONPATH` is set correctly
4. **Documentation builds**: If modifying docs, run `make docs-compile`

**Sources:** [.github/workflows/test.yml:15-20](), [README.md:69-78]()

---

## Testing

### Test Execution

MALib uses `pytest` for testing with coverage reporting.

#### Running the Full Test Suite

```bash
# Run all tests with verbose output
make test-verbose

# Run tests with standard output
make test
```

#### Test Dependencies

Install development dependencies to run tests:

```bash
pip install -e .[dev]
pip install git+https://github.com/oxwhirl/smac.git
AutoROM -y
```

The [.github/workflows/test.yml:30-35]() CI workflow shows required dependencies:
- Base package installation with `pip install -e .`
- Development tools with `pip install -e .[dev]`
- SMAC environment from GitHub
- AutoROM for Atari environments

### Test Organization

Tests are located throughout the codebase following standard Python conventions:
- Unit tests typically in `tests/` directory
- Integration tests for specific components
- Example scripts serve as end-to-end tests

### Coverage Reporting

The test suite generates coverage reports:

```bash
# Tests automatically generate coverage data
make test-verbose

# Coverage reports are uploaded to Codecov in CI
```

The [.github/workflows/test.yml:36-44]() workflow uploads coverage to Codecov using the `CODECOV_TOKEN` secret.

**Sources:** [.github/workflows/test.yml:30-44](), [README.md:10]()

---

## Submitting Pull Requests

### Pull Request Workflow

```mermaid
flowchart TD
    Fork["Fork sjtu-marl/malib"]
    Clone["Clone your fork locally"]
    Branch["Create feature branch"]
    Code["Make code changes"]
    Format["Run black ."]
    Test["Run make test-verbose"]
    Commit["Commit changes"]
    Push["Push to your fork"]
    PR["Open Pull Request"]
    CI["CI checks run automatically"]
    Review["Code review"]
    Merge["Merge to main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> Format
    Format --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
    PR --> CI
    CI --> Review
    Review --> Merge
    
    Test -.fails.-> Code
    CI -.fails.-> Code
    Review -.changes requested.-> Code
```

### Step-by-Step Process

1. **Fork the Repository**
   - Navigate to https://github.com/sjtu-marl/malib
   - Click "Fork" to create your copy

2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/my-new-feature
   ```

3. **Make Changes**
   - Implement your feature or fix
   - Follow existing code structure and patterns
   - Add tests for new functionality
   - Update documentation if needed

4. **Format and Test**
   ```bash
   # Format code
   black .
   
   # Run tests
   make test-verbose
   ```

5. **Commit Changes**
   ```bash
   git add .
   git commit -m "Add feature: description"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin feature/my-new-feature
   ```

7. **Open Pull Request**
   - Navigate to your fork on GitHub
   - Click "New Pull Request"
   - Provide clear description of changes
   - Reference any related issues

### Pull Request Guidelines

| Guideline | Description |
|-----------|-------------|
| **Formatting** | All code must pass `black --check .` |
| **Tests** | New features require tests; all tests must pass |
| **Documentation** | Update relevant documentation |
| **Commits** | Use clear, descriptive commit messages |
| **Scope** | Keep PRs focused on single feature/fix |
| **CI** | Ensure all CI checks pass before review |

**Sources:** [README.md:82](), [.github/workflows/test.yml:1-44]()

---

## Continuous Integration Pipeline

### GitHub Actions Workflow

The CI pipeline is defined in [.github/workflows/test.yml:1-44]() and runs on all pushes and pull requests.

```mermaid
flowchart LR
    subgraph "GitHub Actions: MALib CI"
        Trigger["Trigger: push or pull_request"]
        
        subgraph "Job: formatting"
            F1["Checkout code"]
            F2["Setup Python 3.8"]
            F3["Install black==22.3.0"]
            F4["Run: black --check ."]
        end
        
        subgraph "Job: build"
            B1["Checkout code"]
            B2["Setup Python 3.8.14"]
            B3["Install: pip install -e ."]
            B4["Install: pip install -e .[dev]"]
            B5["Install SMAC from git"]
            B6["Run: AutoROM -y"]
            B7["Run: make test-verbose"]
            B8["Upload to Codecov"]
        end
    end
    
    Trigger --> F1
    Trigger --> B1
    
    F1 --> F2 --> F3 --> F4
    B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7 --> B8
```

### CI Jobs

#### 1. Formatting Check Job

The [.github/workflows/test.yml:6-20]() job validates code formatting:

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `uses: actions/checkout@v1` | Retrieve code |
| Setup Python | `python-version: 3.8.14` | Configure Python environment |
| Install Black | `pip3 install black==22.3.0` | Install formatter |
| Check Format | `black --check .` | Validate formatting (fails if not formatted) |

**Failure Condition**: If any file fails Black's formatting checks, the job fails.

#### 2. Build and Test Job

The [.github/workflows/test.yml:22-44]() job runs the full test suite:

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `uses: actions/checkout@v1` | Retrieve code |
| Setup Python | `python-version: 3.8.14` | Configure Python environment |
| Install Base | `pip install -e .` | Install MALib |
| Install Dev Tools | `pip install -e .[dev]` | Install test dependencies |
| Install SMAC | `pip install git+https://github.com/oxwhirl/smac.git` | Install SMAC from source |
| Install AutoROM | `AutoROM -y` | Download Atari ROMs |
| Run Tests | `make test-verbose` | Execute pytest with coverage |
| Upload Coverage | `./codecov -t ${CODECOV_TOKEN}` | Send results to Codecov |

**Failure Condition**: If any test fails or coverage upload fails, the job fails.

### CI Badges

The [README.md:7-10]() displays CI status badges:

- **Build Status**: [![Build Status](https://app.travis-ci.com/sjtu-marl/malib.svg?branch=main)]()
- **Coverage**: [![codecov](https://codecov.io/gh/sjtu-marl/malib/branch/main/graph/badge.svg)]()

These badges indicate the current health of the `main` branch.

### Debugging CI Failures

When CI checks fail:

1. **Formatting Failures**
   ```bash
   # Fix locally
   black .
   git add -u
   git commit -m "Fix formatting"
   git push
   ```

2. **Test Failures**
   - Review test logs in GitHub Actions
   - Reproduce locally with `make test-verbose`
   - Fix failing tests
   - Verify with local test run before pushing

3. **Coverage Issues**
   - Check Codecov report for uncovered lines
   - Add tests for uncovered code paths
   - Verify coverage locally

**Sources:** [.github/workflows/test.yml:1-44](), [README.md:7-10]()

---

## Additional Resources

### Documentation

For information about building and viewing documentation locally:

```bash
# Install documentation dependencies
pip install -e .[dev]

# Build documentation
make docs-compile

# View documentation locally
make docs-view  # Starts server at http://localhost:8000
```

See [README.md:64-78]() for documentation compilation details.

### External Resources

| Resource | URL |
|----------|-----|
| **Repository** | https://github.com/sjtu-marl/malib |
| **Documentation** | https://malib.readthedocs.io/ |
| **Paper** | http://jmlr.org/papers/v24/22-0169.html |
| **License** | MIT License |

### Getting Help

- **Issues**: Report bugs or request features via GitHub Issues
- **Discussions**: Ask questions in GitHub Discussions
- **Documentation**: Consult online documentation for usage guidance

**Sources:** [README.md:1-101]()

---

## Contribution Checklist

Before submitting a pull request, verify:

- [ ] Code is formatted with `black .`
- [ ] All tests pass locally with `make test-verbose`
- [ ] New features include test coverage
- [ ] Documentation is updated if needed
- [ ] Commit messages are clear and descriptive
- [ ] Pull request description explains changes
- [ ] CI checks pass on GitHub
- [ ] Code follows existing project structure

Following these guidelines ensures smooth integration of contributions and maintains MALib's code quality standards.

**Sources:** [README.md:80-83](), [.github/workflows/test.yml:1-44]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This document describes MALib's testing infrastructure and continuous integration (CI/CD) pipeline. It covers the automated testing framework, code quality checks, and the GitHub Actions workflows that ensure code reliability and maintainability. For information about contributing code to MALib, see [Contributing](#8.1).

---

## Overview

MALib uses a combination of automated testing, code formatting checks, and coverage reporting to maintain code quality. The CI/CD pipeline is implemented using GitHub Actions and executes on every push and pull request to the repository.

### Key Components

| Component | Tool | Purpose |
|-----------|------|---------|
| Test Framework | pytest (via `make test-verbose`) | Execute unit and integration tests |
| Code Formatter | black 22.3.0 | Enforce consistent code style |
| Coverage Reporting | Codecov | Track test coverage metrics |
| CI Platform | GitHub Actions | Automate testing and quality checks |
| Environment Setup | pip, conda | Manage dependencies and installations |

**Sources:** [.github/workflows/test.yml:1-44](), [install.sh:1-27]()

---

## CI/CD Pipeline Architecture

MALib's CI/CD pipeline consists of two parallel jobs that validate code quality and functionality on every commit.

### GitHub Actions Workflow

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push Event"]
        PR["Pull Request Event"]
    end
    
    subgraph "CI Jobs"
        FORMATTING["formatting job<br/>ubuntu-latest"]
        BUILD["build job<br/>ubuntu-latest"]
    end
    
    subgraph "Formatting Job Steps"
        F1["actions/checkout@v1"]
        F2["Setup Python 3.8.14"]
        F3["Install black==22.3.0"]
        F4["black --check ."]
    end
    
    subgraph "Build Job Steps"
        B1["actions/checkout@v1"]
        B2["Setup Python 3.8.14"]
        B3["Install requirements"]
        B4["Install SMAC + AutoROM"]
        B5["make test-verbose"]
        B6["Upload to Codecov"]
    end
    
    PUSH --> FORMATTING
    PUSH --> BUILD
    PR --> FORMATTING
    PR --> BUILD
    
    FORMATTING --> F1
    F1 --> F2
    F2 --> F3
    F3 --> F4
    
    BUILD --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
```

**Diagram: GitHub Actions CI Pipeline Structure**

The workflow is defined in `.github/workflows/test.yml` and runs on `ubuntu-latest` runners. Both jobs execute in parallel, with the formatting job providing quick feedback on code style while the build job performs comprehensive testing.

**Sources:** [.github/workflows/test.yml:1-44]()

---

## Job Definitions

### Formatting Job

The formatting job ensures all Python code adheres to the black code style standard.

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `actions/checkout@v1` | Clone the repository |
| Setup Python | `actions/setup-python@v2` with version 3.8.14 | Install Python runtime |
| Install black | `pip3 install black==22.3.0` | Install code formatter |
| Check formatting | `black --check .` | Verify code formatting (fails if changes needed) |

The `black --check` command runs in check mode, meaning it will fail if any files need reformatting but won't modify them. This ensures contributors format their code before submitting.

**Sources:** [.github/workflows/test.yml:6-20]()

### Build Job

The build job executes the full test suite and reports coverage metrics.

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Runner as Ubuntu Runner
    participant Pip as Package Manager
    participant Tests as Test Suite
    participant Codecov as Codecov Service
    
    GHA->>Runner: Trigger build job
    Runner->>Runner: Checkout code
    Runner->>Runner: Setup Python 3.8.14
    
    Runner->>Pip: pip install -e .
    Note over Pip: Install MALib package
    
    Runner->>Pip: pip install -e .[dev]
    Note over Pip: Install dev dependencies
    
    Runner->>Pip: Install SMAC from git
    Note over Pip: Multi-agent environment
    
    Runner->>Pip: AutoROM -y
    Note over Pip: Atari ROMs for Gym
    
    Runner->>Tests: make test-verbose
    Tests-->>Runner: Test results + coverage
    
    Runner->>Codecov: Upload coverage data
    Note over Codecov: Token: CODECOV_TOKEN
    Codecov-->>GHA: Coverage report
```

**Diagram: Build Job Execution Flow**

**Installation Steps:**

1. **Core Package Installation**: `pip install -e .` installs MALib in editable mode from the current directory
2. **Development Dependencies**: `pip install -e .[dev]` installs testing and development tools (pytest, coverage utilities, etc.)
3. **SMAC Environment**: Installed directly from the oxwhirl GitHub repository for StarCraft II multi-agent scenarios
4. **AutoROM**: Automatically downloads Atari game ROMs required by Gym environments

**Sources:** [.github/workflows/test.yml:22-44]()

---

## Running Tests Locally

### Prerequisites

Before running tests locally, ensure your environment matches the CI configuration:

```bash
# Python version (required)
python --version  # Should be 3.8.14 or compatible

# Install MALib with dev dependencies
pip install -e .
pip install -e .[dev]

# Install additional test dependencies
pip install git+https://github.com/oxwhirl/smac.git
AutoROM -y
```

**Sources:** [.github/workflows/test.yml:30-35]()

### Test Execution

MALib uses a Makefile to standardize test commands. The CI pipeline invokes:

```bash
make test-verbose
```

This command likely executes pytest with verbose output and coverage collection enabled. The exact implementation is defined in the repository's Makefile (not shown in provided files).

### Local Formatting Check

To verify your code meets formatting standards before pushing:

```bash
# Install black with the exact version used in CI
pip install black==22.3.0

# Check formatting (exit code 1 if changes needed)
black --check .

# Auto-format code (modifies files in place)
black .
```

**Sources:** [.github/workflows/test.yml:15-20]()

---

## Code Quality Standards

### Black Code Formatting

MALib enforces the [Black code style](https://github.com/psf/black) with zero tolerance for deviations. Black is an opinionated formatter that eliminates debates about code style by providing a single, deterministic formatting.

**Configuration:**
- **Version**: `black==22.3.0` (pinned for consistency)
- **Scope**: All Python files in the repository (`.`)
- **Mode**: Check mode in CI (non-modifying)

The formatting job will fail if any file deviates from Black's standard, preventing unformatted code from being merged.

**Sources:** [.github/workflows/test.yml:19-20]()

### Testing Requirements

While specific coverage thresholds are not explicitly defined in the CI configuration, the pipeline uploads coverage data to Codecov, indicating that coverage metrics are tracked and monitored.

```mermaid
graph LR
    subgraph "Quality Gates"
        FORMAT["Black Formatting<br/>black==22.3.0<br/>--check mode"]
        TESTS["Test Suite<br/>make test-verbose<br/>pytest execution"]
        COVERAGE["Coverage Collection<br/>Implicit in test-verbose<br/>Uploaded to Codecov"]
    end
    
    subgraph "Pass Criteria"
        P1["All files formatted"]
        P2["All tests passing"]
        P3["Coverage data collected"]
    end
    
    FORMAT --> P1
    TESTS --> P2
    TESTS --> COVERAGE
    COVERAGE --> P3
    
    P1 --> MERGE["Ready to Merge"]
    P2 --> MERGE
    P3 --> MERGE
```

**Diagram: Code Quality Gates**

**Sources:** [.github/workflows/test.yml:36-44]()

---

## Coverage Reporting

### Codecov Integration

MALib uses [Codecov](https://codecov.io/) to track test coverage over time. After tests complete, the CI pipeline uploads coverage data using the Codecov uploader.

**Upload Process:**

1. Download the Codecov uploader for Linux
2. Make the uploader executable
3. Execute with the `CODECOV_TOKEN` secret

```bash
curl -Os https://uploader.codecov.io/latest/linux/codecov
chmod +x codecov
./codecov -t ${CODECOV_TOKEN}
```

The token is stored as a GitHub Actions secret and provides authenticated access to the MALib project on Codecov.

**Sources:** [.github/workflows/test.yml:38-44]()

### Coverage Data Flow

```mermaid
graph TB
    subgraph "Test Execution"
        PYTEST["make test-verbose"]
        COV_FILE["Coverage data file<br/>.coverage or coverage.xml"]
    end
    
    subgraph "Upload Process"
        UPLOADER["codecov uploader<br/>Linux binary"]
        TOKEN["CODECOV_TOKEN<br/>GitHub Secret"]
    end
    
    subgraph "Codecov Service"
        CODECOV_API["Codecov API"]
        DASHBOARD["Coverage Dashboard"]
        PR_COMMENT["PR Comment Bot"]
    end
    
    PYTEST --> COV_FILE
    COV_FILE --> UPLOADER
    TOKEN --> UPLOADER
    UPLOADER --> CODECOV_API
    CODECOV_API --> DASHBOARD
    CODECOV_API --> PR_COMMENT
```

**Diagram: Coverage Reporting Pipeline**

Codecov provides:
- **Historical tracking** of coverage trends
- **Pull request comments** showing coverage changes
- **Branch coverage** analysis
- **Coverage reports** per file and function

**Sources:** [.github/workflows/test.yml:38-44]()

---

## Environment Setup

### Conda Configuration

The installation script (`install.sh`) configures conda to use Tsinghua University mirrors for faster package downloads in China. This is particularly useful for CI/CD systems or developers in Asia.

**Mirror Configuration:**
- Main packages: `https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/`
- Conda-forge, PyTorch, and other channels also mirrored

**Sources:** [install.sh:1-20]()

### Python Dependencies

The installation follows a specific sequence:

1. **PyTorch Setup** (via conda):
   ```bash
   conda install pytorch==1.12.1 torchvision==0.13.1 \
                 torchaudio==0.12.1 cudatoolkit=11.3 -c pytorch -y
   ```

2. **Pip Mirror** (SJTU mirror for China):
   ```bash
   pip config set global.index-url https://mirror.sjtu.edu.cn/pypi/web/simple
   ```

3. **MALib Installation**:
   ```bash
   pip install -e .
   ```

4. **SMAC Environment**:
   ```bash
   pip install git+https://github.com/oxwhirl/smac.git
   ```

**Sources:** [install.sh:21-25]()

---

## Test Architecture

### Test Execution Model

While the specific test files are not visible in the provided sources, we can infer the test architecture from the CI configuration:

```mermaid
graph TB
    subgraph "Makefile Interface"
        MAKE["make test-verbose"]
    end
    
    subgraph "Test Framework"
        PYTEST["pytest<br/>Python test runner"]
        COV["Coverage.py<br/>Code coverage tool"]
    end
    
    subgraph "Test Categories (Inferred)"
        UNIT["Unit Tests<br/>Individual components"]
        INTEGRATION["Integration Tests<br/>Component interactions"]
        E2E["End-to-End Tests<br/>Full workflows"]
    end
    
    subgraph "Test Subjects"
        ALGORITHMS["Algorithm Tests<br/>DQN, PPO, MAPPO, etc."]
        ENVS["Environment Tests<br/>Gym, PettingZoo, etc."]
        INFRA["Infrastructure Tests<br/>ParameterServer, Dataset, etc."]
        RUNNERS["Runner Tests<br/>PSRO, MARL scenarios"]
    end
    
    MAKE --> PYTEST
    PYTEST --> COV
    
    PYTEST --> UNIT
    PYTEST --> INTEGRATION
    PYTEST --> E2E
    
    UNIT --> ALGORITHMS
    UNIT --> ENVS
    INTEGRATION --> INFRA
    E2E --> RUNNERS
```

**Diagram: Test Architecture (Inferred)**

The `make test-verbose` command likely invokes pytest with options for:
- Verbose output (`-v` or `-vv`)
- Coverage collection (`--cov=malib`)
- Coverage reporting (`--cov-report`)

**Sources:** [.github/workflows/test.yml:37]()

---

## Contributing Tests

When contributing to MALib, ensure your changes include appropriate tests:

### Test Guidelines

1. **Code Formatting**: Run `black .` before committing to avoid CI failures
2. **Test Coverage**: Add tests for new functionality
3. **Test Execution**: Verify tests pass locally with `make test-verbose`
4. **Dependencies**: Update `setup.py` if adding new dependencies

### CI Feedback Loop

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant Rev as Code Reviewer
    
    Dev->>Dev: Write code + tests
    Dev->>Dev: Run black .
    Dev->>Dev: make test-verbose
    
    Dev->>Git: git push
    Git->>GHA: Trigger CI
    
    par Formatting Check
        GHA->>GHA: black --check .
    and Build + Test
        GHA->>GHA: Install dependencies
        GHA->>GHA: make test-verbose
        GHA->>GHA: Upload coverage
    end
    
    alt All Checks Pass
        GHA-->>Dev: ✅ CI Success
        Dev->>Rev: Request review
    else Any Check Fails
        GHA-->>Dev: ❌ CI Failure
        Dev->>Dev: Fix issues
        Dev->>Git: git push (retry)
    end
```

**Diagram: Contributor CI Feedback Loop**

The parallel execution of formatting and build jobs provides fast feedback, with the lightweight formatting check typically completing in under a minute.

**Sources:** [.github/workflows/test.yml:3-44]()

---

## Troubleshooting

### Common CI Failures

| Issue | Cause | Solution |
|-------|-------|----------|
| Black formatting fails | Code not formatted with black 22.3.0 | Run `black .` locally and commit changes |
| SMAC installation fails | Git access issues or dependency conflicts | Check network access to GitHub, verify Python version |
| AutoROM fails | Missing ROM files or permissions | Ensure AutoROM runs with `-y` flag for automatic acceptance |
| Codecov upload fails | Missing `CODECOV_TOKEN` secret | Contact maintainers to configure token (for forks) |
| Test failures | Code changes broke existing tests | Review test output, fix bugs or update tests |

### Local Debugging

To replicate CI failures locally:

1. **Use Python 3.8.14**: Match the CI Python version
2. **Clean environment**: Use a fresh virtual environment or conda environment
3. **Follow CI steps**: Execute commands in the same order as `.github/workflows/test.yml`
4. **Check dependencies**: Ensure all packages in `setup.py` and `[dev]` extras are installed

**Sources:** [.github/workflows/test.yml:1-44](), [install.sh:1-27]()

---

## Summary

MALib's testing and CI infrastructure ensures code quality through:

- **Automated testing** on every push and pull request
- **Code formatting enforcement** via Black
- **Coverage tracking** through Codecov integration
- **Parallel job execution** for fast feedback
- **Comprehensive dependency management** including complex environments (SMAC, AutoROM)

The CI pipeline runs on GitHub Actions with ubuntu-latest runners, using Python 3.8.14 and carefully versioned dependencies to ensure reproducible builds. Contributors should run formatting and tests locally before pushing to minimize CI failures and iteration time.

For information on contributing code and best practices, see [Contributing](#8.1). For details on specific algorithm implementations and their test requirements, see the [Algorithm Library](#5) section.