# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to DI-smartcross, an open-source Decision Intelligence platform for traffic signal control using Reinforcement Learning. It covers the platform's purpose, core architecture, key components, and capabilities.

For detailed installation instructions, see [Installation](#1.1). For hands-on tutorials, see [Quick Start](#1.2). For architectural deep-dives, see [Architecture Overview](#1.3).

---

## What is DI-smartcross?

**DI-smartcross** is a comprehensive platform for training and evaluating Reinforcement Learning (RL) agents to control traffic signals at road intersections. It addresses the challenge of optimizing traffic flow by learning intelligent signal control policies that minimize congestion, waiting times, and travel delays.

The platform integrates three main technologies:

- **DI-engine**: A general-purpose RL framework providing policy implementations, training loops, and parallel execution
- **Traffic Simulators**: SUMO and CityFlow for realistic traffic flow simulation
- **RL Environment Wrappers**: Standardized interfaces (`SumoEnv`, `CityflowEnv`) that connect simulators to RL agents

Sources: [README.md:19-33](), [docs/source/index.rst:28-35]()

---

## Problem Domain: Traffic Signal Control

Urban traffic congestion is a critical problem affecting travel time, fuel consumption, and air quality. Traditional traffic signal control relies on fixed-time schedules or simple adaptive rules. DI-smartcross enables data-driven optimization through RL, where agents learn policies by:

1. **Observing** traffic states (vehicle counts, queue lengths, waiting times)
2. **Taking actions** (switching signal phases)
3. **Receiving rewards** (based on traffic flow metrics)
4. **Learning** optimal control strategies through repeated interaction

The platform supports both **single-agent** control (one centralized controller) and **multi-agent** control (distributed agents for each intersection).

Sources: [README.md:19-33](), [docs/source/rl_environments.rst:1-7]()

---

## Platform Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        SumoTrain["sumo_train<br/>(entry/sumo_train)"]
        SumoEval["sumo_eval<br/>(entry/sumo_eval)"]
        CFTrain["cityflow_train<br/>(entry/cityflow_train)"]
        CFEval["cityflow_eval<br/>(entry/cityflow_eval)"]
    end
    
    subgraph "Environment Layer"
        SumoEnv["SumoEnv<br/>(smartcross/envs/sumo_env.py)"]
        CityFlowEnv["CityflowEnv<br/>(smartcross/envs/cityflow_env.py)"]
        Crossing["Crossing<br/>(smartcross/envs/crossing.py)"]
    end
    
    subgraph "Environment Components"
        ObsSystem["Observation System<br/>(smartcross/envs/obs/)"]
        ActionSystem["Action System<br/>(smartcross/envs/action/)"]
        RewardSystem["Reward System<br/>(smartcross/envs/reward/)"]
    end
    
    subgraph "External Simulators"
        SUMO["SUMO<br/>(traci interface)"]
        CityFlow["CityFlow<br/>(cityflow.Engine)"]
    end
    
    subgraph "RL Framework"
        DIEngine["DI-engine<br/>(di-engine package)"]
        Policies["Policies<br/>(DQN, PPO, Rainbow)"]
        BaselinePolicies["Baseline Policies<br/>(smartcross/policy/)"]
    end
    
    SumoTrain --> DIEngine
    SumoEval --> DIEngine
    CFTrain --> DIEngine
    CFEval --> DIEngine
    
    DIEngine --> Policies
    DIEngine --> BaselinePolicies
    
    Policies --> SumoEnv
    Policies --> CityFlowEnv
    BaselinePolicies --> SumoEnv
    BaselinePolicies --> CityFlowEnv
    
    SumoEnv --> ObsSystem
    SumoEnv --> ActionSystem
    SumoEnv --> RewardSystem
    SumoEnv --> Crossing
    SumoEnv --> SUMO
    
    CityFlowEnv --> ObsSystem
    CityFlowEnv --> ActionSystem
    CityFlowEnv --> RewardSystem
    CityFlowEnv --> CityFlow
```

**Figure 1: DI-smartcross Platform Architecture with Code Entities**

The platform follows a layered architecture:

1. **Entry Points**: CLI scripts (`sumo_train`, `sumo_eval`, `cityflow_train`, `cityflow_eval`) that orchestrate training and evaluation
2. **Environment Layer**: Gym-compatible wrappers (`SumoEnv`, `CityflowEnv`) providing standardized RL interfaces
3. **Environment Components**: Modular subsystems for observations, actions, and rewards
4. **External Simulators**: SUMO and CityFlow traffic simulation engines
5. **RL Framework**: DI-engine with policy implementations and training infrastructure

Sources: [README.md:101-153](), [setup.py:40-44](), [smartcross/__init__.py]()

---

## Key Components

### Environment Wrappers

The platform provides two main environment classes:

| Environment | File Path | Simulator | Key Features |
|------------|-----------|-----------|--------------|
| `SumoEnv` | `smartcross/envs/sumo_env.py` | SUMO | Real-world road networks, detailed vehicle dynamics, TraCI interface |
| `CityflowEnv` | `smartcross/envs/cityflow_env.py` | CityFlow | High-performance simulation, JSON configuration, grid networks |

Both environments implement the OpenAI Gym interface with `reset()`, `step()`, and space definitions.

Sources: [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py]()

### Traffic Light Management

The `Crossing` class (`smartcross/envs/crossing.py`) represents individual traffic light intersections and tracks:
- Current signal phase
- Vehicle counts and queues per lane
- Waiting times and delays
- Traffic pressure metrics

Sources: [smartcross/envs/crossing.py]()

### Modular Component System

Observations, actions, and rewards are implemented as pluggable components:

- **Observations** (`smartcross/envs/obs/`): Phase vectors, lane occupancy, queue lengths, traffic volume
- **Actions** (`smartcross/envs/action/`): Phase changes with yellow transition handling
- **Rewards** (`smartcross/envs/reward/`): Queue length, wait time, delay time, pressure

Sources: [smartcross/envs/obs/](), [smartcross/envs/action/](), [smartcross/envs/reward/]()

### Policy Implementations

```mermaid
graph LR
    subgraph "RL Policies"
        DQN["DQN<br/>(DI-engine)"]
        PPO["PPO<br/>(DI-engine)"]
        Rainbow["Rainbow<br/>(DI-engine)"]
        MDPPO["Multi-Discrete PPO<br/>(dizoo.common.policy.md_ppo)"]
    end
    
    subgraph "Baseline Policies"
        Random["RandomPolicy<br/>(smartcross/policy/default_policy.py)"]
        Fixed["FixedPolicy<br/>(smartcross/policy/default_policy.py)"]
    end
    
    subgraph "Environment Interface"
        Env["SumoEnv / CityflowEnv"]
    end
    
    DQN --> Env
    PPO --> Env
    Rainbow --> Env
    MDPPO --> Env
    Random --> Env
    Fixed --> Env
```

**Figure 2: Policy Architecture and Entry Points**

The platform supports:
- **RL Policies**: DQN, PPO, Rainbow (via DI-engine)
- **Multi-Discrete Action Spaces**: Separate action selection per intersection
- **Baseline Policies**: Random and fixed-time control for benchmarking

Sources: [smartcross/policy/default_policy.py](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:88-90]()

---

## Supported Environments

DI-smartcross provides pre-configured road networks:

### SUMO Environments

| Environment | Config File | Description | Crossings |
|------------|-------------|-------------|-----------|
| **WJ3** | `sumo_wj3_default_config.yaml` | Real Beijing Wangjing 3-intersection network | 3 |
| **Arterial7** | `sumo_arterial7_default_config.yaml` | Synthetic 7-crossing arterial with dynamic flows | 7 |

Configuration files located in `smartcross/envs/`.

Sources: [smartcross/envs/sumo_wj3_default_config.yaml](), [smartcross/envs/sumo_arterial7_default_config.yaml]()

### CityFlow Environments

| Environment | Config File | Description | Crossings |
|------------|-------------|-------------|-----------|
| **Grid 2x3** | `cityflow_grid_config.json` | Synthetic 2x3 grid network | 6 |

Configuration files located in `smartcross/envs/cityflow_grid/`.

Sources: [smartcross/envs/cityflow_grid/]()

For detailed environment specifications, see:
- WJ3: [WJ3 Environment](#2.1.2)
- Arterial7: [Arterial 7 Environment](#2.1.3)  
- Grid: [Grid Environment](#2.2.2)

---

## Core Features

### 1. Single-Agent and Multi-Agent Support

DI-smartcross enables **one-step configuration** to switch between modes:
- **Single-Agent**: Centralized controller managing all intersections
- **Multi-Agent**: Distributed agents (one per intersection) with independent policies

Multi-agent mode is activated by setting `multi_agent=True` in policy config and `use_centralized_obs=False` in environment config.

Sources: [docs/source/rl_environments.rst:68-74]()

### 2. Customizable Components

All three core components are fully customizable:

- **Observations**: Configure `obs_type` to select features (phase, queue length, lane occupancy, traffic volume)
- **Actions**: Multi-discrete action space (one action per intersection)
- **Rewards**: Select reward metric (`queue_len`, `wait_time`, `delay_time`, `pressure`)

See [Configuration](#5) for detailed parameter descriptions.

Sources: [docs/source/rl_environments.rst:44-66]()

### 3. Parallel Training

DI-smartcross leverages DI-engine's parallel execution:
- **Multi-Environment Parallel**: Multiple simulator instances for data collection (e.g., 15 collector environments)
- **Actor-Learner Asynchronous**: Separate data collection and policy update processes
- **Subprocess Management**: Robust environment lifecycle with retry mechanisms

Sources: [entry/cityflow_config/cityflow_grid_ppo_default_config.py:5-22]()

### 4. Real and Synthetic Networks

The platform supports:
- **Real Road Networks**: Beijing Wangjing (WJ3) with actual intersection geometry
- **Synthetic Networks**: Arterial and grid topologies for controlled experiments
- **Arterial Topologies**: Linear sequences of intersections
- **Grid Topologies**: 2D grids with complex routing

Sources: [README.md:30](), [docs/source/rl_environments.rst:120-129]()

---

## Training and Evaluation Workflow

```mermaid
graph LR
    Config["Configuration<br/>YAML/JSON + Python"]
    Train["Training Entry Point<br/>sumo_train / cityflow_train"]
    Collector["Collector<br/>(15 parallel envs)"]
    ReplayBuffer["Replay Buffer<br/>(off-policy)"]
    Learner["Learner<br/>(policy updates)"]
    Evaluator["Evaluator<br/>(1 env)"]
    Checkpoint["Checkpoint<br/>(saved model)"]
    Eval["Evaluation Entry Point<br/>sumo_eval / cityflow_eval"]
    
    Config --> Train
    Train --> Collector
    Collector --> ReplayBuffer
    ReplayBuffer --> Learner
    Learner --> Evaluator
    Learner --> Checkpoint
    Config --> Eval
    Checkpoint --> Eval
```

**Figure 3: Training and Evaluation Pipeline**

The typical workflow:
1. **Configure**: Define environment settings (YAML/JSON) and policy parameters (Python)
2. **Train**: Run `sumo_train` or `cityflow_train` with configuration files
3. **Collect**: Parallel environments gather experience
4. **Learn**: Policy updates from replay buffer or on-policy batches
5. **Evaluate**: Periodic performance assessment
6. **Save**: Checkpoints for later evaluation
7. **Evaluate**: Run `sumo_eval` or `cityflow_eval` with trained policies

Sources: [README.md:69-99]()

---

## Installation Requirements

DI-smartcross requires:
- **Python**: 3.6, 3.7, or 3.8
- **SUMO**: >= 1.6.0 (optional, for SUMO environments)
- **CityFlow**: Latest from source (optional, for CityFlow environments)
- **DI-engine**: >= 0.3 (automatically installed)
- **PyTorch**: >= 1.4, <= 1.8

Installation via pip:
```bash
pip install -e . --user
```

For complete installation instructions, see [Installation](#1.1).

Sources: [README.md:45-58](), [setup.py:46-53]()

---

## Use Cases

DI-smartcross is designed for:

1. **Traffic Signal Control Research**: Experiment with novel RL algorithms for signal optimization
2. **Smart City Applications**: Deploy learned policies for real-world traffic management
3. **Comparative Studies**: Benchmark different RL approaches against baseline methods
4. **Multi-Agent Systems Research**: Study coordination and communication in distributed control
5. **Sim-to-Real Transfer**: Train in simulation before deploying to physical infrastructure

---

## Quick Start Example

Training a DQN agent on SUMO WJ3 environment:

```bash
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/config/sumo_wj3_dqn_default_config.py
```

Evaluating a random policy on CityFlow grid:

```bash
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p random
```

For more examples and detailed tutorials, see [Quick Start](#1.2).

Sources: [README.md:69-96]()

---

## Project Structure

```
DI-smartcross/
├── smartcross/              # Core package
│   ├── envs/               # Environment implementations
│   │   ├── sumo_env.py     # SUMO wrapper
│   │   ├── cityflow_env.py # CityFlow wrapper
│   │   ├── crossing.py     # Traffic light class
│   │   ├── obs/           # Observation modules
│   │   ├── action/        # Action modules
│   │   └── reward/        # Reward modules
│   ├── policy/            # Baseline policies
│   └── utils/             # Utilities
├── entry/                 # Entry point scripts
│   ├── sumo_train
│   ├── sumo_eval
│   ├── cityflow_train
│   └── cityflow_eval
└── docs/                  # Documentation
```

For detailed project structure, see [Project Structure](#6.1).

Sources: [README.md:101-153]()

---

## License and Citation

DI-smartcross is released under the **Apache 2.0 License**.

To cite DI-smartcross in publications:

```latex
@misc{smartcross,
    title={{DI-smartcross: OpenDILab} Decision Intelligence platform 
           for Traffic Crossing Signal Control},
    author={DI-smartcross Contributors},
    publisher = {GitHub},
    howpublished = {\url{https://github.com/opendilab/DI-smartcross}},
    year={2021},
}
```

Sources: [README.md:163-177]()

---

## Next Steps

- **Installation**: Set up SUMO, CityFlow, and DI-smartcross → [Installation](#1.1)
- **Quick Start**: Run your first training experiment → [Quick Start](#1.2)
- **Architecture**: Understand system design → [Architecture Overview](#1.3)
- **Environments**: Explore available road networks → [Environments](#2)
- **Configuration**: Customize observations, actions, rewards → [Configuration](#5)

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/quick_start.rst](docs/source/quick_start.rst)
- [setup.py](setup.py)

</details>



This guide provides comprehensive instructions for installing DI-smartcross and its required dependencies: SUMO traffic simulator, CityFlow traffic simulator, and the DI-engine reinforcement learning framework. For information about using the platform after installation, see [Quick Start](#1.2). For architectural details about how these components interact, see [Architecture Overview](#1.3).

## Scope and Prerequisites

DI-smartcross requires Python 3.6-3.8 and supports both Linux and macOS operating systems. You can choose to install only the simulators needed for your experiments (SUMO or CityFlow), though installing both provides access to all available environments.

## System Requirements

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| Python | 3.6, 3.7, or 3.8 | Core runtime environment |
| SUMO | >= 1.6.0 | Traffic simulation for WJ3 and Arterial7 environments |
| CityFlow | Latest from source | Traffic simulation for Grid environment |
| DI-engine | >= 0.3 | Reinforcement learning framework |
| PyTorch | >= 1.4, <= 1.8 | Neural network training |
| gym | <= 0.25.1 | RL environment interface |

Sources: [setup.py:46-53](), [docs/source/installation.rst:17-18]()

## Installation Workflow

```mermaid
graph TB
    Start["Installation Start"]
    
    subgraph "Simulator Installation"
        CheckSimulator{"Which simulator<br/>do you need?"}
        InstallSUMO["Install SUMO"]
        InstallCityFlow["Install CityFlow"]
        BothSim["Install both"]
    end
    
    subgraph "SUMO Installation Methods"
        SUMOMethod{"Installation<br/>method?"}
        AptGet["apt-get/homebrew<br/>package manager"]
        SourceBuild["Build from source"]
        SetSUMOHome["Set SUMO_HOME<br/>environment variable"]
    end
    
    subgraph "CityFlow Installation"
        CloneCF["git clone CityFlow"]
        BuildCF["pip install .<br/>from source"]
    end
    
    subgraph "DI-smartcross Installation"
        CloneDI["Clone DI-smartcross<br/>repository"]
        PipInstall["pip install -e . --user<br/>Installs di-engine>=0.3<br/>torch, gym, sumolib, traci"]
        VerifyInstall["Verify installation<br/>import ding, smartcross"]
    end
    
    Start --> CheckSimulator
    CheckSimulator -->|"SUMO only"| InstallSUMO
    CheckSimulator -->|"CityFlow only"| InstallCityFlow
    CheckSimulator -->|"Both"| BothSim
    
    InstallSUMO --> SUMOMethod
    SUMOMethod --> AptGet
    SUMOMethod --> SourceBuild
    AptGet --> SetSUMOHome
    SourceBuild --> SetSUMOHome
    
    BothSim --> InstallSUMO
    InstallCityFlow --> CloneCF
    CloneCF --> BuildCF
    
    SetSUMOHome --> CloneDI
    BuildCF --> CloneDI
    CloneDI --> PipInstall
    PipInstall --> VerifyInstall
```

Sources: [docs/source/installation.rst:1-135](), [README.md:45-58]()

## Dependency Structure

```mermaid
graph TB
    subgraph "Core Dependencies"
        DISmart["DI-smartcross<br/>smartcross/__init__.py"]
        DIEngine["di-engine>=0.3<br/>RL framework"]
        PyTorch["torch>=1.4,<=1.8<br/>Neural networks"]
        Gym["gym<=0.25.1<br/>RL interface"]
    end
    
    subgraph "SUMO Dependencies"
        SUMO["SUMO>=1.6.0<br/>Traffic simulator"]
        Sumolib["sumolib<br/>SUMO utilities"]
        Traci["traci<br/>TraCI API"]
        SUMOHome["SUMO_HOME<br/>env variable"]
    end
    
    subgraph "CityFlow Dependencies"
        CityFlow["CityFlow<br/>Traffic simulator"]
        CMake["CMake<br/>Build system"]
    end
    
    subgraph "Entry Points"
        SUMOTrain["entry/sumo_train"]
        SUMOEval["entry/sumo_eval"]
        CFTrain["entry/cityflow_train"]
        CFEval["entry/cityflow_eval"]
    end
    
    subgraph "Optional Dependencies"
        DocDeps["sphinx>=2.2.1<br/>sphinx_rtd_theme"]
        TestDeps["pytest==5.1.1<br/>pytest-cov, etc."]
        StyleDeps["yapf==0.29.0<br/>flake8==4"]
    end
    
    DISmart --> DIEngine
    DISmart --> PyTorch
    DISmart --> Gym
    DISmart --> Sumolib
    DISmart --> Traci
    
    SUMOTrain --> DISmart
    SUMOTrain --> SUMO
    SUMOEval --> DISmart
    SUMOEval --> SUMO
    
    CFTrain --> DISmart
    CFTrain --> CityFlow
    CFEval --> DISmart
    CFEval --> CityFlow
    
    SUMO --> Sumolib
    SUMO --> Traci
    SUMO --> SUMOHome
    
    CityFlow --> CMake
    
    DISmart -.optional.-> DocDeps
    DISmart -.optional.-> TestDeps
    DISmart -.optional.-> StyleDeps
```

Sources: [setup.py:29-76](), [smartcross/__init__.py]()

## SUMO Installation

DI-smartcross requires SUMO version 1.6.0 or higher. The platform uses the `sumolib` and `traci` Python packages to interact with SUMO's traffic simulation engine.

### Method 1: Package Manager (Recommended for Quick Setup)

#### Ubuntu/Debian

```bash
sudo add-apt-repository ppa:sumo/stable
sudo apt-get update
sudo apt-get install sumo sumo-tools sumo-doc
```

#### macOS

```bash
brew update
brew tap dlr-ts/sumo
brew install sumo
brew install --cask sumo-gui
```

After installation via package manager, set the `SUMO_HOME` environment variable:

```bash
export SUMO_HOME=/your/path/to/sumo
```

Add this line to your `~/.bashrc` or `~/.zshrc` to make it persistent:

```bash
echo 'export SUMO_HOME=/your/path/to/sumo' >> ~/.bashrc
source ~/.bashrc
```

Sources: [docs/source/installation.rst:20-48]()

### Method 2: Build from Source (Recommended for Production)

Building SUMO from source provides better control over the installation and may resolve compatibility issues. The following instructions are for SUMO 1.8.0 on Linux:

#### Step 1: Install Required Build Dependencies

```bash
sudo apt-get install cmake python g++ libxerces-c-dev libfox-1.6-dev \
                     libgdal-dev libproj-dev libgl2ps-dev swig
```

#### Step 2: Download and Extract SUMO

```bash
wget https://sumo.dlr.de/releases/1.8.0/sumo-src-1.8.0.tar.gz
tar xzf sumo-src-1.8.0.tar.gz
cd sumo-1.8.0
```

#### Step 3: Build SUMO

```bash
mkdir build/cmake-build
cd build/cmake-build
cmake ../..
make -j $(nproc)
```

#### Step 4: Configure Environment Variables

```bash
echo 'export PATH=$HOME/sumo-1.8.0/bin:$PATH
export SUMO_HOME=$HOME/sumo-1.8.0' | tee -a $HOME/.bashrc
source ~/.bashrc
```

#### Step 5: Verify SUMO Installation

```bash
sumo
```

Expected output:

```
Eclipse SUMO sumo Version 1.8.0
Build features: Linux-3.10.0-957.el7.x86_64 x86_64 GNU 5.3.1 Release Proj GUI SWIG GDAL GL2PS
Copyright (C) 2001-2020 German Aerospace Center (DLR) and others; https://sumo.dlr.de
License EPL-2.0: Eclipse Public License Version 2 <https://eclipse.org/legal/epl-v20.html>
Use --help to get the list of options.
```

Sources: [docs/source/installation.rst:50-101]()

## CityFlow Installation

CityFlow is installed from source code using CMake. It is required for running the Grid 2x3 environment.

### Step 1: Install CMake

Ensure CMake is installed on your system:

```bash
# Ubuntu/Debian
sudo apt-get install cmake

# macOS
brew install cmake
```

### Step 2: Clone and Install CityFlow

```bash
git clone https://github.com/cityflow-project/CityFlow.git
cd CityFlow
pip install .
```

### Step 3: Verify CityFlow Installation

```bash
python -c "import cityflow"
```

If no error is raised, CityFlow is successfully installed.

Sources: [docs/source/installation.rst:103-117](), [README.md:50]()

## DI-smartcross Installation

After installing the required simulators, install DI-smartcross from source. This automatically installs DI-engine and other Python dependencies.

### Step 1: Clone the Repository

```bash
git clone https://github.com/opendilab/DI-smartcross.git
cd DI-smartcross
```

### Step 2: Install DI-smartcross

```bash
pip install -e . --user
```

This command:
- Installs DI-smartcross in editable mode (`-e` flag)
- Installs to user directory (`--user` flag)
- Automatically installs DI-engine >= 0.3
- Installs PyTorch (1.4 to 1.8), gym (≤ 0.25.1), sumolib, traci, and other dependencies
- Registers command-line entry points: `sumo_train`, `sumo_eval`, `cityflow_train`, `cityflow_eval`

### Step 3: Verify Installation

```bash
python -c 'import ding; import smartcross'
```

If no errors occur, the installation is successful.

Sources: [setup.py:29-53](), [docs/source/installation.rst:119-135](), [README.md:52-58]()

## Entry Point Registration

The installation process registers four command-line scripts that serve as the main entry points for training and evaluation:

| Script | Purpose | Location | Related Config |
|--------|---------|----------|----------------|
| `sumo_train` | Train RL policies on SUMO environments | [entry/sumo_train]() | [entry/sumo_config/]() |
| `sumo_eval` | Evaluate policies on SUMO environments | [entry/sumo_eval]() | [entry/sumo_config/]() |
| `cityflow_train` | Train RL policies on CityFlow environments | [entry/cityflow_train]() | [entry/cityflow_config/]() |
| `cityflow_eval` | Evaluate policies on CityFlow environments | [entry/cityflow_eval]() | [entry/cityflow_config/]() |

These scripts are automatically added to your PATH during installation.

Sources: [setup.py:40-45]()

## Installation Verification Checklist

```mermaid
graph LR
    subgraph "Verification Steps"
        V1["Check Python version<br/>python --version"]
        V2["Verify SUMO<br/>sumo --version"]
        V3["Verify SUMO_HOME<br/>echo $SUMO_HOME"]
        V4["Verify CityFlow<br/>python -c 'import cityflow'"]
        V5["Verify DI-smartcross<br/>python -c 'import smartcross'"]
        V6["Verify DI-engine<br/>python -c 'import ding'"]
        V7["Check entry points<br/>sumo_train --help"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
    V5 --> V6
    V6 --> V7
```

Run these commands to verify your installation:

```bash
# Check Python version (should be 3.6, 3.7, or 3.8)
python --version

# Verify SUMO (if installed)
sumo --version
echo $SUMO_HOME

# Verify CityFlow (if installed)
python -c "import cityflow"

# Verify DI-smartcross core
python -c "import smartcross"

# Verify DI-engine
python -c "import ding"

# Test entry points
sumo_train --help
sumo_eval --help
cityflow_train --help
cityflow_eval --help
```

Sources: [docs/source/installation.rst:130-135]()

## Optional Development Dependencies

For developers who want to contribute to DI-smartcross, additional dependencies can be installed:

### Documentation Building

```bash
pip install -e .[doc]
```

Installs: `sphinx>=2.2.1`, `sphinx_rtd_theme~=0.4.3`, `enum_tools`, `sphinx-toolbox`

### Testing

```bash
pip install -e .[test]
```

Installs: `pytest==5.1.1`, `pytest-cov==2.8.1`, `pytest-xdist==1.31.0`, and related testing utilities

### Code Style

```bash
pip install -e .[style]
```

Installs: `yapf==0.29.0`, `flake8==4`

Sources: [setup.py:54-76]()

## Troubleshooting Common Issues

### SUMO_HOME Not Set

**Symptom**: Error messages about `SUMO_HOME` environment variable

**Solution**: Ensure `SUMO_HOME` is exported in your shell configuration file:

```bash
export SUMO_HOME=/path/to/sumo
```

### TraCI Connection Timeout

**Symptom**: TraCI connection errors when running SUMO environments

**Solution**: The repository includes a script to modify TraCI timeout settings:

```bash
./modify_traci_connect_timeout.sh
```

Sources: [modify_traci_connect_timeout.sh]()

### CityFlow Compilation Errors

**Symptom**: Build errors during CityFlow installation

**Solution**: 
- Ensure CMake is properly installed and up-to-date
- Check that you have a C++ compiler (g++ on Linux, clang on macOS)
- Verify all build dependencies are installed

### PyTorch Version Conflicts

**Symptom**: PyTorch compatibility errors

**Solution**: DI-smartcross requires PyTorch >= 1.4 and <= 1.8. If you have a different version:

```bash
pip install 'torch>=1.4,<=1.8'
```

### Import Errors After Installation

**Symptom**: `ModuleNotFoundError` for `smartcross` or `ding`

**Solution**:
- Verify installation with `pip list | grep di-smartcross`
- Reinstall in editable mode: `pip install -e . --user`
- Check that you're using the correct Python environment

Sources: [setup.py:46-53]()

## Next Steps

After successful installation:
- Follow [Quick Start](#1.2) to run your first training experiment
- Review [Architecture Overview](#1.3) to understand the system components
- Explore [SUMO Environments](#2.1) or [CityFlow Environments](#2.2) for environment details
- Configure your experiments using [Configuration System](#5.1)

Sources: [README.md:60-99](), [docs/source/quick_start.rst:1-148]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/quick_start.rst](docs/source/quick_start.rst)
- [setup.py](setup.py)

</details>



This guide demonstrates how to run your first training and evaluation experiments with DI-smartcross. It covers basic command-line usage for both SUMO and CityFlow simulators, showing you how to train RL policies and evaluate baseline policies.

For installation instructions, see [Installation](#1.1). For a deeper understanding of the system architecture, see [Architecture Overview](#1.3). For detailed configuration options, see [Configuration](#5).

## Prerequisites

Before proceeding, ensure you have:
- Completed the installation steps in [Installation](#1.1)
- SUMO >= 1.6.0 installed with `SUMO_HOME` environment variable set
- Or CityFlow installed from source
- DI-smartcross installed via `pip install -e . --user`

Sources: [README.md:45-58](), [docs/source/installation.rst:1-135]()

## Training and Evaluation Workflow

The basic workflow for DI-smartcross involves selecting an environment configuration, choosing a policy configuration, and running training or evaluation scripts.

```mermaid
graph TB
    subgraph "Configuration Files"
        EnvCfg["Environment Config<br/>(YAML/JSON)<br/>smartcross/envs/*.yaml<br/>smartcross/envs/cityflow_grid/*.json"]
        PolicCfg["Policy Config<br/>(Python)<br/>entry/sumo_config/*.py<br/>entry/cityflow_config/*.py"]
    end
    
    subgraph "Entry Scripts"
        SumoTrain["sumo_train<br/>entry/sumo_train"]
        SumoEval["sumo_eval<br/>entry/sumo_eval"]
        CFTrain["cityflow_train<br/>entry/cityflow_train"]
        CFEval["cityflow_eval<br/>entry/cityflow_eval"]
    end
    
    subgraph "Execution"
        Training["Training Loop<br/>Collect data → Learn → Evaluate"]
        Evaluation["Evaluation<br/>Run policy → Collect metrics"]
    end
    
    subgraph "Outputs"
        Checkpoints["Model Checkpoints<br/>*.pth.tar"]
        Logs["TensorBoard Logs<br/>training metrics"]
        Results["Evaluation Results<br/>performance statistics"]
    end
    
    EnvCfg --> SumoTrain
    EnvCfg --> SumoEval
    EnvCfg --> CFTrain
    EnvCfg --> CFEval
    
    PolicCfg --> SumoTrain
    PolicCfg --> SumoEval
    PolicCfg --> CFTrain
    PolicCfg --> CFEval
    
    SumoTrain --> Training
    CFTrain --> Training
    SumoEval --> Evaluation
    CFEval --> Evaluation
    
    Training --> Checkpoints
    Training --> Logs
    Evaluation --> Results
```

Sources: [README.md:60-99](), [docs/source/quick_start.rst:1-148]()

## SUMO Training

DI-smartcross provides the `sumo_train` entry point for training RL policies on SUMO-based environments. The command requires two configuration files: an environment configuration (YAML) and a DI-engine policy configuration (Python).

### Command-Line Arguments

| Argument | Flag | Required | Description |
|----------|------|----------|-------------|
| DI-engine config | `-d`, `--ding-cfg` | Yes | Path to DI-engine policy configuration file |
| Environment config | `-e`, `--env-cfg` | Yes | Path to SUMO environment YAML configuration |
| Random seed | `-s`, `--seed` | No | Random seed for reproducibility |
| Dynamic flow | `--dynamic-flow` | No | Enable dynamic traffic flow (arterial7 only) |
| Collector envs | `-cn`, `--collect-env-num` | No | Number of parallel collector environments |
| Evaluator envs | `-en`, `--evaluate-env-num` | No | Number of parallel evaluator environments |
| Experiment name | `--exp-name` | No | Custom name for logs and checkpoints |

### Example: Training DQN on WJ3 Environment

The WJ3 environment simulates a real-world 3-crossing intersection in Beijing.

```bash
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/sumo_config/sumo_wj3_dqn_default_config.py
```

This command:
1. Loads the WJ3 environment configuration from [smartcross/envs/sumo_wj3_default_config.yaml]()
2. Loads the DQN policy configuration from [entry/sumo_config/sumo_wj3_dqn_default_config.py]()
3. Creates 15 parallel collector environments and 1 evaluator environment (default)
4. Trains the DQN policy using DI-engine's training loop
5. Saves checkpoints and TensorBoard logs to the experiment directory

### Example: Training with Custom Parameters

```bash
sumo_train -e smartcross/envs/sumo_arterial7_default_config.yaml \
           -d entry/sumo_config/sumo_arterial7_ppo_default_config.py \
           -cn 20 \
           -en 2 \
           --dynamic-flow \
           --exp-name arterial7_ppo_dynamic \
           -s 42
```

This trains PPO on the arterial7 environment with 20 collector environments, 2 evaluator environments, dynamic traffic flow enabled, and a custom experiment name.

Sources: [README.md:69-75](), [docs/source/quick_start.rst:15-51](), [setup.py:40-45]()

### Available SUMO Environments

| Environment | Config File | Description | Crossings |
|-------------|-------------|-------------|-----------|
| WJ3 | `sumo_wj3_default_config.yaml` | Real Beijing roadmap | 3 |
| WJ3 Multi-Agent | `sumo_wj3_multi_agent_config.yaml` | WJ3 with distributed agents | 3 |
| Arterial7 | `sumo_arterial7_default_config.yaml` | Synthetic arterial network | 7 |
| Arterial7 Multi-Agent | `sumo_arterial7_multi_agent_config.yaml` | Arterial7 with distributed agents | 7 |

Sources: [smartcross/envs/sumo_wj3_default_config.yaml](), [smartcross/envs/sumo_arterial7_default_config.yaml]()

## SUMO Evaluation

The `sumo_eval` entry point evaluates trained RL policies or baseline policies on SUMO environments.

### Command-Line Arguments

| Argument | Flag | Required | Description |
|----------|------|----------|-------------|
| DI-engine config | `-d`, `--ding-cfg` | No* | Path to DI-engine configuration (for RL policies) |
| Environment config | `-e`, `--env-cfg` | Yes | Path to SUMO environment YAML configuration |
| Random seed | `-s`, `--seed` | No | Random seed for reproducibility |
| Policy type | `-p`, `--policy-type` | No | Policy type: `random`, `fix`, `dqn`, `rainbow`, `ppo` |
| Dynamic flow | `--dynamic-flow` | No | Enable dynamic traffic flow (arterial7 only) |
| Environment num | `-n`, `--env-num` | No | Number of parallel evaluation environments |
| GUI | `--gui` | No | Open SUMO GUI for visualization |
| Checkpoint path | `-c`, `--ckpt-path` | No* | Path to trained model checkpoint (for RL policies) |

*Required for RL policies (`dqn`, `rainbow`, `ppo`)

### Example: Evaluating Random Policy

The random policy selects traffic light phases randomly, serving as a baseline for comparison.

```bash
sumo_eval -p random -e smartcross/envs/sumo_wj3_default_config.yaml
```

### Example: Evaluating Fixed-Time Policy

The fixed-time policy uses pre-configured phase durations without adaptation.

```bash
sumo_eval -p fix -e smartcross/envs/sumo_wj3_default_config.yaml --gui
```

The `--gui` flag opens the SUMO graphical interface for visual inspection.

### Example: Evaluating Trained DQN Policy

```bash
sumo_eval -p dqn \
          -e smartcross/envs/sumo_wj3_default_config.yaml \
          -d entry/sumo_config/sumo_wj3_eval_default_config.py \
          -c path/to/checkpoint.pth.tar \
          -n 5
```

This evaluates a trained DQN model across 5 parallel environments and reports aggregate statistics.

Sources: [README.md:83-90](), [docs/source/quick_start.rst:53-89]()

## CityFlow Training

The `cityflow_train` entry point trains RL policies on CityFlow-based environments. CityFlow uses JSON configuration files instead of YAML.

### Command-Line Arguments

| Argument | Flag | Required | Description |
|----------|------|----------|-------------|
| DI-engine config | `-d`, `--ding-cfg` | Yes | Path to DI-engine policy configuration file |
| Environment config | `-e`, `--env-cfg` | Yes | Path to CityFlow JSON configuration |
| Random seed | `-s`, `--seed` | No | Random seed for reproducibility |
| Collector envs | `-cn`, `--collect-env-num` | No | Number of parallel collector environments |
| Evaluator envs | `-en`, `--evaluate-env-num` | No | Number of parallel evaluator environments |
| Experiment name | `--exp-name` | No | Custom name for logs and checkpoints |

### Example: Training PPO on Grid Environment

The grid environment is a synthetic 2x3 grid network with 6 crossings.

```bash
cityflow_train -e smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_ppo_default_config.py
```

### Example: Training DQN on Grid Environment

```bash
cityflow_train -e smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_dqn_default_config.py \
               --exp-name grid_dqn_experiment
```

Sources: [README.md:77-81](), [docs/source/quick_start.rst:92-121]()

## CityFlow Evaluation

The `cityflow_eval` entry point evaluates policies on CityFlow environments.

### Command-Line Arguments

| Argument | Flag | Required | Description |
|----------|------|----------|-------------|
| DI-engine config | `-d`, `--ding-cfg` | No* | Path to DI-engine configuration (for RL policies) |
| Environment config | `-e`, `--env-cfg` | Yes | Path to CityFlow JSON configuration |
| Random seed | `-s`, `--seed` | No | Random seed for reproducibility |
| Policy type | `-p`, `--policy-type` | No | Policy type: `fix`, `dqn`, `ppo` |
| Environment num | `-n`, `--env-num` | No | Number of parallel evaluation environments |
| Checkpoint path | `-c`, `--ckpt-path` | No* | Path to trained model checkpoint (for RL policies) |

*Required for RL policies (`dqn`, `ppo`)

### Example: Evaluating Fixed-Time Policy

CityFlow runs in fixed-time mode by default when not in RL mode. Use the auto-generated configuration:

```bash
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p fix
```

### Example: Evaluating Trained PPO Policy

```bash
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p ppo \
              -c path/to/ppo_checkpoint.pth.tar
```

Sources: [README.md:92-96](), [docs/source/quick_start.rst:122-148]()

## Entry Point Implementation Map

The following diagram maps the command-line entry points to their implementation files and key dependencies:

```mermaid
graph LR
    subgraph "CLI Entry Points"
        ST["`sumo_train`<br/>entry/sumo_train"]
        SE["`sumo_eval`<br/>entry/sumo_eval"]
        CT["`cityflow_train`<br/>entry/cityflow_train"]
        CE["`cityflow_eval`<br/>entry/cityflow_eval"]
    end
    
    subgraph "Environment Creation"
        SumoEnvFn["`create_env_fn`<br/>creates SumoEnv"]
        CityFlowEnvFn["`create_env_fn`<br/>creates CityflowEnv"]
    end
    
    subgraph "Core Environment Classes"
        SumoEnv["`SumoEnv`<br/>smartcross/envs/sumo_env.py"]
        CityFlowEnv["`CityflowEnv`<br/>smartcross/envs/cityflow_env.py"]
    end
    
    subgraph "Policy Implementations"
        RLPolicy["`DQNPolicy`<br/>`PPOPolicy`<br/>`RainbowDQNPolicy`<br/>from DI-engine"]
        BaselinePolicy["`RandomPolicy`<br/>`FixedPolicy`<br/>smartcross/policy/default_policy.py"]
    end
    
    subgraph "DI-engine Components"
        Collector["`Collector`<br/>data collection"]
        Learner["`BaseLearner`<br/>policy updates"]
        Evaluator["`Evaluator`<br/>performance assessment"]
    end
    
    ST --> SumoEnvFn
    SE --> SumoEnvFn
    CT --> CityFlowEnvFn
    CE --> CityFlowEnvFn
    
    SumoEnvFn --> SumoEnv
    CityFlowEnvFn --> CityFlowEnv
    
    ST --> RLPolicy
    CT --> RLPolicy
    SE --> RLPolicy
    SE --> BaselinePolicy
    CE --> RLPolicy
    CE --> BaselinePolicy
    
    ST --> Collector
    ST --> Learner
    ST --> Evaluator
    CT --> Collector
    CT --> Learner
    CT --> Evaluator
    
    SE --> Evaluator
    CE --> Evaluator
```

Sources: [setup.py:40-45](), [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py](), [smartcross/policy/default_policy.py]()

## Understanding Training Outputs

When you run training, DI-smartcross creates an experiment directory with the following structure:

```
<exp_name>/
├── ckpt/                      # Model checkpoints
│   ├── iteration_0.pth.tar
│   ├── iteration_1000.pth.tar
│   └── ...
├── log/                       # Text logs
│   └── log.txt
└── tb_logger/                 # TensorBoard logs
    └── events.out.tfevents.*
```

### Viewing Training Progress

Use TensorBoard to monitor training metrics in real-time:

```bash
tensorboard --logdir <exp_name>/tb_logger
```

Key metrics to monitor:
- `train/reward_mean`: Average episode reward during training
- `train/loss`: Policy loss value
- `eval/reward_mean`: Average episode reward during evaluation
- `eval/episode_length`: Average episode duration

### Loading Trained Models

Checkpoints can be loaded for evaluation using the `-c` flag:

```bash
sumo_eval -p dqn \
          -e smartcross/envs/sumo_wj3_default_config.yaml \
          -d entry/sumo_config/sumo_wj3_eval_default_config.py \
          -c <exp_name>/ckpt/iteration_10000.pth.tar
```

Sources: [README.md:60-99](), [docs/source/quick_start.rst:1-148]()

## Supported Policy Types

The following table summarizes the available policy types for each simulator:

| Policy Type | SUMO | CityFlow | Training | Description |
|-------------|------|----------|----------|-------------|
| `random` | ✓ | ✗ | No | Randomly selects traffic light phases |
| `fix` | ✓ | ✓ | No | Uses fixed-time control with pre-configured durations |
| `dqn` | ✓ | ✓ | Yes | Deep Q-Network for discrete action spaces |
| `rainbow` | ✓ | ✗ | Yes | Rainbow DQN with distributional RL extensions |
| `ppo` | ✓ | ✓ | Yes | Proximal Policy Optimization (off-policy variant) |

Sources: [README.md:62-65](), [smartcross/policy/default_policy.py]()

## Configuration File Locations

### SUMO Configuration Files

**Environment Configs (YAML):**
- Single-agent WJ3: [smartcross/envs/sumo_wj3_default_config.yaml]()
- Multi-agent WJ3: [smartcross/envs/sumo_wj3_multi_agent_config.yaml]()
- Single-agent Arterial7: [smartcross/envs/sumo_arterial7_default_config.yaml]()
- Multi-agent Arterial7: [smartcross/envs/sumo_arterial7_multi_agent_config.yaml]()

**Policy Configs (Python):**
- Located in [entry/sumo_config/]()
- Examples: `sumo_wj3_dqn_default_config.py`, `sumo_arterial7_ppo_default_config.py`

### CityFlow Configuration Files

**Environment Configs (JSON):**
- Grid 2x3: [smartcross/envs/cityflow_grid/cityflow_grid_config.json]()
- Auto-generated fixed-time: [smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json]()

**Policy Configs (Python):**
- Located in [entry/cityflow_config/]()
- Examples: `cityflow_grid_dqn_default_config.py`, `cityflow_grid_ppo_default_config.py`

Sources: [README.md:101-153](), [smartcross/envs/]()

## Next Steps

After completing your first experiments:

1. **Customize Environments**: Learn how to modify observation spaces, action spaces, and reward functions in [Environment Configuration](#5.2)
2. **Tune Hyperparameters**: Adjust learning rates, batch sizes, and network architectures in [Policy Configuration](#5.3)
3. **Multi-Agent Setup**: Configure distributed agent control in [Multi-Agent Configuration](#5.4)
4. **Advanced Training**: Explore parallel training strategies in [Training Pipeline](#4.1)
5. **Custom Environments**: Create your own traffic scenarios in [Custom Environments](#7.1)

For detailed documentation on all available configuration options and advanced features, refer to the [DI-smartcross documentation](https://opendilab.github.io/DI-smartcross/index.html).

Sources: [README.md:98-99](), [docs/source/quick_start.rst:1-148]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the high-level system architecture of DI-smartcross, explaining how the reinforcement learning framework (DI-engine), traffic simulators (SUMO and CityFlow), environment wrappers, and policy implementations integrate to form a complete traffic signal control platform.

For installation and setup instructions, see [Installation](#1.1). For a quick start guide to running experiments, see [Quick Start](#1.2). For detailed information about specific environments, see [Environments](#2). For policy implementations, see [Policies](#3).

---

## Platform Layers

DI-smartcross is organized into four architectural layers that separate concerns and enable modularity:

```mermaid
graph TB
    subgraph "Entry Layer"
        sumo_train["sumo_train<br/>(entry/sumo_train)"]
        sumo_eval["sumo_eval<br/>(entry/sumo_eval)"]
        cityflow_train["cityflow_train<br/>(entry/cityflow_train)"]
        cityflow_eval["cityflow_eval<br/>(entry/cityflow_eval)"]
    end
    
    subgraph "RL Framework Layer"
        DIEngine["DI-engine"]
        BaseLearner["BaseLearner"]
        Collector["Collector"]
        Evaluator["Evaluator"]
        ReplayBuffer["ReplayBuffer"]
    end
    
    subgraph "Environment Wrapper Layer"
        SumoEnv["SumoEnv<br/>(smartcross/envs/sumo_env.py)"]
        CityflowEnv["CityflowEnv<br/>(smartcross/envs/cityflow_env.py)"]
        Crossing["Crossing<br/>(smartcross/envs/crossing.py)"]
        
        subgraph "Component Runners"
            SumoObsRunner["SumoObsRunner"]
            SumoActionRunner["SumoActionRunner"]
            SumoRewardRunner["SumoRewardRunner"]
        end
    end
    
    subgraph "Simulator Layer"
        SUMO["SUMO<br/>(traci API)"]
        CityFlow["CityFlow<br/>(cityflow.Engine)"]
    end
    
    sumo_train --> DIEngine
    sumo_eval --> DIEngine
    cityflow_train --> DIEngine
    cityflow_eval --> DIEngine
    
    DIEngine --> BaseLearner
    DIEngine --> Collector
    DIEngine --> Evaluator
    DIEngine --> ReplayBuffer
    
    Collector --> SumoEnv
    Collector --> CityflowEnv
    Evaluator --> SumoEnv
    Evaluator --> CityflowEnv
    
    SumoEnv --> SumoObsRunner
    SumoEnv --> SumoActionRunner
    SumoEnv --> SumoRewardRunner
    SumoEnv --> Crossing
    SumoEnv --> SUMO
    
    CityflowEnv --> CityFlow
```

**Sources:** [README.md:23-33](), [setup.py:40-45](), [docs/source/index.rst:28-35]()

### Layer Responsibilities

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Entry Layer** | Command-line interfaces for training and evaluation | `sumo_train`, `sumo_eval`, `cityflow_train`, `cityflow_eval` |
| **RL Framework Layer** | Manages training loop, data collection, policy updates | DI-engine (`BaseLearner`, `Collector`, `Evaluator`, `ReplayBuffer`) |
| **Environment Wrapper Layer** | Provides standardized RL interface to simulators | `SumoEnv`, `CityflowEnv`, `Crossing`, component runners |
| **Simulator Layer** | Executes traffic simulation | SUMO (via `traci`), CityFlow (via `cityflow.Engine`) |

**Sources:** [README.md:23-33](), [setup.py:1-89]()

---

## Core Components

### Environment Classes

The environment classes wrap traffic simulators to provide a standardized OpenAI Gym-compatible interface:

```mermaid
graph LR
    subgraph "SumoEnv Class"
        SumoEnvInit["__init__()<br/>Load config, create runners"]
        SumoEnvReset["reset()<br/>Launch sim, initialize state"]
        SumoEnvStep["step(action)<br/>Execute action, advance sim"]
        SumoEnvClose["close()<br/>Terminate sim"]
    end
    
    subgraph "Component Runners"
        ObsRunner["SumoObsRunner<br/>(smartcross/envs/obs/)"]
        ActionRunner["SumoActionRunner<br/>(smartcross/envs/action/)"]
        RewardRunner["SumoRewardRunner<br/>(smartcross/envs/reward/)"]
    end
    
    subgraph "Core Logic"
        ObsCore["SumoObs<br/>get(), reset()"]
        ActionCore["SumoAction<br/>get()"]
        RewardCore["SumoReward<br/>get()"]
    end
    
    SumoEnvInit --> ObsRunner
    SumoEnvInit --> ActionRunner
    SumoEnvInit --> RewardRunner
    
    SumoEnvReset --> ObsRunner
    SumoEnvStep --> ActionRunner
    SumoEnvStep --> ObsRunner
    SumoEnvStep --> RewardRunner
    
    ObsRunner --> ObsCore
    ActionRunner --> ActionCore
    RewardRunner --> RewardCore
```

**Key Methods:**

- `SumoEnv.__init__(config)`: Initializes environment from YAML configuration, creates component runners
- `SumoEnv.reset()`: Launches SUMO process via `traci.start()`, creates `Crossing` instances, returns initial observation
- `SumoEnv.step(action)`: Processes action through yellow/green phases, advances simulation, returns `(obs, reward, done, info)`
- `SumoEnv.close()`: Terminates SUMO process via `traci.close()`

**Sources:** [smartcross/envs/sumo_env.py](), [docs/source/rl_environments.rst:8-67]()

### Crossing Management

The `Crossing` class represents an individual traffic light intersection and maintains its state:

```mermaid
graph TB
    Crossing["Crossing Class<br/>(smartcross/envs/crossing.py)"]
    
    CrossingAttrs["Attributes:<br/>- tl_id: str<br/>- action: int<br/>- green_phases: List<br/>- lane_id: List<br/>- incoming_lanes: List<br/>- outgoing_lanes: List"]
    
    CrossingMethods["Methods:<br/>- update_timestep()<br/>- get_lane_vehicle_count()<br/>- get_lane_waiting_vehicle_count()<br/>- get_lane_delay()<br/>- get_pressure()"]
    
    TraCI["traci API calls:<br/>- lane.getLastStepVehicleNumber()<br/>- lane.getLastStepHaltingNumber()<br/>- lane.getWaitingTime()"]
    
    Crossing --> CrossingAttrs
    Crossing --> CrossingMethods
    CrossingMethods --> TraCI
```

Each `Crossing` instance:
- Manages state for one traffic light intersection
- Queries SUMO for vehicle counts, waiting times, and other metrics via `traci` API
- Provides data to observation, action, and reward components
- Tracks current phase and phase timing

**Sources:** [smartcross/envs/crossing.py]()

---

## Component Architecture

DI-smartcross uses a modular component system for observations, actions, and rewards:

```mermaid
graph TB
    subgraph "Observation Components"
        ObsRunner["SumoObsRunner<br/>observation_space property<br/>get() method"]
        ObsCore["SumoObs implementations:<br/>- SumoObsPhase<br/>- SumoObsLanePositionVec<br/>- SumoObsTrafficVolume<br/>- SumoObsQueueLen"]
    end
    
    subgraph "Action Components"
        ActionRunner["SumoActionRunner<br/>action_space property<br/>get(action) method"]
        ActionCore["SumoAction implementations:<br/>- SumoActionPhase"]
    end
    
    subgraph "Reward Components"
        RewardRunner["SumoRewardRunner<br/>reward_space property<br/>get() method"]
        RewardCore["SumoReward implementations:<br/>- SumoRewardQueueLen<br/>- SumoRewardWaitTime<br/>- SumoRewardDelayTime<br/>- SumoRewardPressure"]
    end
    
    ObsRunner --> ObsCore
    ActionRunner --> ActionCore
    RewardRunner --> RewardCore
```

### Component Pattern

Each component system follows a consistent pattern:

1. **Runner Class**: Manages lifecycle and state
   - Instantiated by environment during `__init__()`
   - Provides `get()` method called during `step()` or `reset()`
   - Exposes gym space properties (`observation_space`, `action_space`, `reward_space`)

2. **Core Class**: Implements computation logic
   - Stateless computation from `Crossing` data
   - Multiple implementations for different observation/reward types
   - Selected via configuration

**Configuration Example:**

```yaml
obs:
  use_centralized_obs: true
  obs_type:
    - phase
    - lane_pos_vec
    - traffic_volume
action:
  action_type: phase
reward:
  reward_type: queue_len
```

**Sources:** [smartcross/envs/obs/](), [smartcross/envs/action/](), [smartcross/envs/reward/](), [docs/source/rl_environments.rst:43-67]()

---

## Training Pipeline

The complete training pipeline integrates DI-engine components with DI-smartcross environments:

```mermaid
sequenceDiagram
    participant Entry as sumo_train
    participant Config as compile_config()
    participant EnvMgr as BaseEnvManager
    participant Policy as create_policy()
    participant Collector as Collector
    participant Learner as BaseLearner
    participant Buffer as ReplayBuffer
    participant Eval as Evaluator
    
    Entry->>Config: Load env + policy configs
    Config->>EnvMgr: Create 15 collector envs
    Config->>EnvMgr: Create 1 evaluator env
    Config->>Policy: Create policy instance
    
    Policy->>Collector: Initialize with policy
    Policy->>Learner: Initialize with policy
    Policy->>Eval: Initialize with policy
    
    loop Training Loop
        Collector->>EnvMgr: reset() on all envs
        EnvMgr->>Collector: initial observations
        
        loop Until n_sample collected
            Collector->>Policy: forward(obs)
            Policy->>Collector: action
            Collector->>EnvMgr: step(action)
            EnvMgr->>Collector: obs, reward, done
        end
        
        Collector->>Buffer: Store trajectories
        Buffer->>Learner: Sample batches
        Learner->>Policy: Update parameters
        
        opt Every eval_freq iterations
            Eval->>EnvMgr: Evaluate policy
            EnvMgr->>Eval: Episode metrics
        end
    end
```

### Training Flow Details

1. **Configuration Loading** ([entry/sumo_config/](), [smartcross/envs/*.yaml]()):
   - Environment config from YAML (simulator paths, episode length, obs/action/reward types)
   - Policy config from Python (model architecture, learning rates, batch sizes)
   - Merged via `compile_config()` from DI-engine

2. **Environment Creation** ([smartcross/utils/env_utils.py]()):
   - `BaseEnvManager` spawns multiple environment processes
   - 15 collector environments for parallel data gathering
   - 1 evaluator environment for periodic assessment

3. **Data Collection**:
   - `Collector` interacts with parallel environments
   - Gathers trajectories until `n_sample` steps collected
   - Stores data in `ReplayBuffer` (off-policy) or passes directly to learner (on-policy)

4. **Policy Learning**:
   - `BaseLearner` samples batches from buffer
   - Updates policy via gradient descent
   - Saves checkpoints periodically

5. **Evaluation**:
   - `Evaluator` runs episodes with current policy
   - Computes metrics (mean reward, queue length, etc.)
   - No exploration noise during evaluation

**Sources:** [entry/sumo_train](), [entry/cityflow_train](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:1-96]()

---

## Configuration System

DI-smartcross uses a two-level configuration system:

```mermaid
graph TB
    subgraph "Environment Configuration"
        EnvYAML["YAML Files<br/>(smartcross/envs/*.yaml)"]
        EnvFields["Fields:<br/>- sumocfg_path<br/>- max_episode_steps<br/>- green_duration<br/>- yellow_duration<br/>- obs (type, grid_num)<br/>- action (type)<br/>- reward (type)"]
    end
    
    subgraph "Policy Configuration"
        PolicyPy["Python Dicts<br/>(entry/*/config/*.py)"]
        PolicyFields["Fields:<br/>- model (obs_shape, action_shape)<br/>- learn (batch_size, lr)<br/>- collect (n_sample, discount)<br/>- eval (eval_freq)"]
    end
    
    subgraph "Compilation"
        CompileConfig["compile_config()<br/>(DI-engine)"]
        MergedConfig["EasyDict merged config"]
    end
    
    EnvYAML --> EnvFields
    PolicyPy --> PolicyFields
    
    EnvFields --> CompileConfig
    PolicyFields --> CompileConfig
    CompileConfig --> MergedConfig
```

### Configuration Files

**Environment Config Example** ([smartcross/envs/sumo_wj3_default_config.yaml]()):
```yaml
env:
  sumocfg_path: 'wj3/rl_wj.sumocfg'
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  obs:
    use_centralized_obs: false
    obs_type: ['phase', 'lane_pos_vec']
    lane_grid_num: 5
  action:
    action_type: 'phase'
  reward:
    reward_type: 'queue_len'
```

**Policy Config Example** ([entry/cityflow_config/cityflow_grid_ppo_default_config.py:1-96]()):
```python
cityflow_mdppo_default_config = dict(
    exp_name='cityflow_grid23_md_ppo',
    env=dict(
        collector_env_num=15,
        evaluator_env_num=1,
    ),
    policy=dict(
        model=dict(
            obs_shape=264,
            action_shape=[4] * 6,  # 6 crossings, 4 phases each
        ),
        learn=dict(
            batch_size=64,
            learning_rate=1e-4,
        ),
        collect=dict(
            n_sample=600,
        ),
    ),
)
```

**Sources:** [smartcross/envs/sumo_wj3_default_config.yaml](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:1-96](), [docs/source/rl_environments.rst:11-42]()

---

## Multi-Simulator Support

DI-smartcross supports multiple traffic simulators through a consistent environment interface:

| Feature | SUMO Implementation | CityFlow Implementation |
|---------|---------------------|------------------------|
| **Environment Class** | `SumoEnv` | `CityflowEnv` |
| **Config Format** | YAML | JSON (CityFlow native) + Python dict |
| **Simulator Interface** | `traci` library | `cityflow.Engine` object |
| **Process Model** | External process via `traci.start()` | In-process Python object |
| **Observation Types** | `phase`, `lane_pos_vec`, `traffic_volume`, `queue_len` | `phase`, `lane_vehicle_num`, `lane_waiting_vehicle_num` |
| **Action Type** | Multi-discrete phase selection | Multi-discrete phase selection |
| **Reward Types** | `queue_len`, `wait_time`, `delay_time`, `pressure` | `pressure` (default) |

### Simulator Registry

The platform uses a dynamic registry to support optional dependencies:

```python
# smartcross/__init__.py
SIMULATORS = []
try:
    import traci
    SIMULATORS.append('sumo')
except ImportError:
    pass

try:
    import cityflow
    SIMULATORS.append('cityflow')
except ImportError:
    pass
```

Environments are registered in `ENV_REGISTRY` and created based on available simulators.

**Sources:** [smartcross/__init__.py](), [smartcross/envs/__init__.py](), [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py]()

---

## Execution Flow Detail

### Episode Lifecycle

The following shows the method call sequence during a single episode:

```mermaid
sequenceDiagram
    participant Agent as Policy
    participant Env as SumoEnv
    participant Action as SumoActionRunner
    participant Sim as SUMO (traci)
    participant Cross as Crossing instances
    participant Obs as SumoObsRunner
    participant Rew as SumoRewardRunner
    
    Note over Agent,Rew: Episode Start
    
    Agent->>Env: reset()
    Env->>Sim: traci.start(sumocfg)
    Env->>Cross: Create Crossing objects
    Env->>Obs: reset()
    Obs->>Cross: Query initial state
    Cross->>Sim: traci.lane.getLastStepVehicleNumber()
    Sim-->>Cross: Vehicle counts
    Cross-->>Obs: Lane metrics
    Obs-->>Env: Initial observation
    Env-->>Agent: obs
    
    Note over Agent,Rew: Training Loop
    
    loop Until max_episode_steps
        Agent->>Env: step(action)
        Env->>Action: get(action)
        Action-->>Env: Processed action (yellow/green)
        
        Note over Env,Sim: Yellow Phase
        Env->>Sim: traci.trafficlight.setPhase(yellow)
        loop yellow_duration times
            Env->>Sim: traci.simulationStep()
        end
        
        Note over Env,Sim: Green Phase
        Env->>Sim: traci.trafficlight.setPhase(green)
        loop green_duration times
            Env->>Sim: traci.simulationStep()
        end
        
        Env->>Cross: update_timestep()
        Cross->>Sim: Query vehicle data
        
        Env->>Obs: get()
        Obs->>Cross: Get lane metrics
        Cross-->>Obs: Metrics
        Obs-->>Env: observation
        
        Env->>Rew: get()
        Rew->>Cross: Get reward metrics
        Cross-->>Rew: Queue/wait/pressure
        Rew-->>Env: reward
        
        Env-->>Agent: obs, reward, done, info
    end
    
    Note over Agent,Rew: Episode End
    Agent->>Env: close()
    Env->>Sim: traci.close()
```

### Key Implementation Details

1. **Two-Phase Action Execution**:
   - Yellow phase: Transition phase to avoid collisions
   - Green phase: Target signal phase
   - Each phase runs for configured duration (`yellow_duration`, `green_duration`)
   - Total time per action: `yellow_duration + green_duration` simulation steps

2. **State Updates**:
   - `Crossing.update_timestep()` called after simulation advancement
   - Queries SUMO via `traci` for current vehicle positions, counts, delays
   - State stored in `Crossing` instances for component access

3. **Modular Components**:
   - Each component (obs/action/reward) is independent
   - Components query `Crossing` objects for data
   - Easy to add new observation/reward types by implementing new classes

**Sources:** [smartcross/envs/sumo_env.py](), [smartcross/envs/crossing.py]()

---

## Entry Point Commands

The platform provides four command-line entry points:

```mermaid
graph LR
    subgraph "SUMO Entry Points"
        sumo_train_cmd["$ sumo_train<br/>-e env_config.yaml<br/>-d policy_config.py"]
        sumo_eval_cmd["$ sumo_eval<br/>-e env_config.yaml<br/>-p policy_type<br/>[-c checkpoint]"]
    end
    
    subgraph "CityFlow Entry Points"
        cf_train_cmd["$ cityflow_train<br/>-e cityflow_config.json<br/>-d policy_config.py"]
        cf_eval_cmd["$ cityflow_eval<br/>-e cityflow_config.json<br/>-d eval_config.py<br/>-p policy_type"]
    end
    
    sumo_train_cmd --> SumoTrainFn["sumo_train()<br/>(entry/sumo_train)"]
    sumo_eval_cmd --> SumoEvalFn["sumo_eval()<br/>(entry/sumo_eval)"]
    cf_train_cmd --> CFTrainFn["cityflow_train()<br/>(entry/cityflow_train)"]
    cf_eval_cmd --> CFEvalFn["cityflow_eval()<br/>(entry/cityflow_eval)"]
```

### Command Arguments

**Training Commands:**
- `-e, --env-config`: Path to environment configuration (YAML for SUMO, JSON for CityFlow)
- `-d, --ding-config`: Path to DI-engine policy configuration (Python file)
- `-s, --seed`: Random seed for reproducibility

**Evaluation Commands:**
- `-e, --env-config`: Path to environment configuration
- `-p, --policy`: Policy type (`random`, `fix`, or path to checkpoint)
- `-c, --checkpoint`: Path to trained model checkpoint (for RL policies)
- `-d, --ding-config`: Path to evaluation configuration (for CityFlow)

### Usage Examples

Training DQN on SUMO WJ3 environment:
```bash
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/sumo_config/sumo_wj3_dqn_default_config.py
```

Evaluating random policy on CityFlow grid:
```bash
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p random
```

**Sources:** [entry/sumo_train](), [entry/sumo_eval](), [entry/cityflow_train](), [entry/cityflow_eval](), [README.md:67-96](), [setup.py:40-45]()

---

## Summary

The DI-smartcross architecture achieves modularity and extensibility through:

1. **Clear layer separation**: Entry points → RL framework → Environment wrappers → Simulators
2. **Modular components**: Pluggable observation, action, and reward implementations
3. **Dual simulator support**: Unified interface for SUMO and CityFlow
4. **Configuration-driven**: Environment and policy behavior controlled via YAML/JSON and Python configs
5. **DI-engine integration**: Leverages mature RL training infrastructure

This design enables easy customization of traffic signal control experiments while maintaining clean abstractions between simulation, environment interface, and learning algorithms.

**Sources:** [README.md:1-178](), [setup.py:1-89](), [docs/source/index.rst:1-62]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [setup.py](setup.py)

</details>



This document provides an overview of the environment system in DI-smartcross, which wraps traffic simulators (SUMO and CityFlow) to provide standardized Reinforcement Learning interfaces. Environments handle the complete lifecycle of traffic simulation episodes, including observation collection, action execution, reward calculation, and simulator state management.

For detailed information about specific environment types, see [SUMO Environments](#2.1) and [CityFlow Environments](#2.2). For information about training and evaluation workflows that use these environments, see [Training and Evaluation](#4).

## Purpose and Design

DI-smartcross environments serve as the bridge between traffic simulators and RL algorithms. They transform raw simulator state into structured observations, convert agent actions into simulator commands, and compute rewards based on traffic performance metrics. The environment system follows a modular architecture where observation, action, and reward logic are separated into independent, configurable components.

Both SUMO and CityFlow environments implement the standard OpenAI Gym interface (`reset()`, `step()`, `close()`) and are compatible with DI-engine's environment management system. They support both single-agent (centralized control) and multi-agent (distributed control) configurations through a unified interface.

**Sources:** [README.md:23-33](), [docs/source/rl_environments.rst:1-11]()

## Environment Hierarchy

```mermaid
graph TB
    subgraph "Base Interface"
        GymEnv["gym.Env<br/>(OpenAI Gym)"]
    end
    
    subgraph "DI-smartcross Environments"
        SumoEnv["SumoEnv<br/>smartcross.envs.sumo_env"]
        CityflowEnv["CityflowEnv<br/>smartcross.envs.cityflow_env"]
    end
    
    subgraph "Environment Components"
        Crossing["Crossing<br/>smartcross.envs.crossing"]
        ObsSystem["Observation System<br/>smartcross.envs.obs"]
        ActionSystem["Action System<br/>smartcross.envs.action"]
        RewardSystem["Reward System<br/>smartcross.envs.reward"]
    end
    
    subgraph "Traffic Simulators"
        SUMO["SUMO<br/>(traci API)"]
        CityFlow["CityFlow<br/>(CityFlow API)"]
    end
    
    GymEnv --> SumoEnv
    GymEnv --> CityflowEnv
    
    SumoEnv --> Crossing
    SumoEnv --> ObsSystem
    SumoEnv --> ActionSystem
    SumoEnv --> RewardSystem
    SumoEnv --> SUMO
    
    CityflowEnv --> Crossing
    CityflowEnv --> ObsSystem
    CityflowEnv --> ActionSystem
    CityflowEnv --> RewardSystem
    CityflowEnv --> CityFlow
    
    Crossing -.queries.-> SUMO
    Crossing -.queries.-> CityFlow
```

**Sources:** [smartcross/envs/__init__.py](), [README.md:101-152](), [setup.py:37-39]()

## Simulator Integration

DI-smartcross integrates two widely-used traffic simulators with different characteristics:

| Simulator | Interface | Granularity | Configuration Format | Use Cases |
|-----------|-----------|-------------|----------------------|-----------|
| **SUMO** | TraCI (Python API) | Microscopic (vehicle-level) | `.sumocfg`, `.net.xml`, `.rou.xml` | Detailed vehicle dynamics, real-world road networks |
| **CityFlow** | CityFlow Engine | Mesoscopic (lane-level) | `.json` config with roadnet and flow files | Large-scale networks, faster simulation |

Both simulators are accessed through environment wrappers that abstract simulator-specific details behind a common interface.

```mermaid
graph LR
    subgraph "RL Agent"
        Policy["Policy<br/>(DQN/PPO/etc)"]
    end
    
    subgraph "Environment Layer"
        EnvWrapper["SumoEnv or<br/>CityflowEnv"]
        ObsRunner["ObsRunner"]
        ActionRunner["ActionRunner"]
        RewardRunner["RewardRunner"]
    end
    
    subgraph "Simulator Layer"
        SimAPI["Simulator API<br/>(traci or CityFlow)"]
        SimEngine["Simulation Engine<br/>(SUMO or CityFlow)"]
    end
    
    Policy -->|"action"| EnvWrapper
    EnvWrapper -->|"obs, reward, done"| Policy
    
    EnvWrapper --> ObsRunner
    EnvWrapper --> ActionRunner
    EnvWrapper --> RewardRunner
    
    EnvWrapper --> SimAPI
    SimAPI --> SimEngine
    
    ObsRunner -.query state.-> SimAPI
    ActionRunner -.send commands.-> SimAPI
    RewardRunner -.query metrics.-> SimAPI
```

**Sources:** [README.md:25-26](), [docs/source/rl_environments.rst:8-28]()

## Environment Components

Each environment is composed of three modular subsystems that can be independently configured:

### Observation System

The observation system collects and processes simulator state into feature vectors for the RL agent. Components include:
- **Runners** (`SumoObsRunner`, `CityflowObsRunner`): Manage observation lifecycle and define `observation_space`
- **Core Logic** (`SumoObs`, `CityflowObs`): Extract specific observation types (phase, lane occupancy, vehicle counts, etc.)

Supported observation types vary by simulator but commonly include traffic light phase, lane vehicle counts, waiting vehicle counts, and queue lengths. See [Observation System](#2.4) for details.

### Action System

The action system converts agent decisions into simulator commands. Components include:
- **Runners** (`SumoActionRunner`, `CityflowActionRunner`): Manage action lifecycle and define `action_space`
- **Core Logic** (`SumoAction`, `CityflowAction`): Process actions and handle yellow phase transitions

Actions typically represent target traffic light phases. The system automatically inserts yellow (transition) phases between incompatible green phases. See [Action System](#2.5) for details.

### Reward System

The reward system computes scalar rewards based on traffic performance metrics. Components include:
- **Runners** (`SumoRewardRunner`, `CityflowRewardRunner`): Manage reward lifecycle and define `reward_space`
- **Core Logic** (`SumoReward`, `CityflowReward`): Calculate rewards using configurable metrics

Common reward metrics include queue length, wait time, delay time, and pressure. Rewards can be calculated per-crossing or aggregated across all crossings. See [Reward System](#2.6) for details.

**Sources:** [docs/source/rl_environments.rst:43-67](), [README.md:127-142]()

## Environment Lifecycle

The following diagram shows the complete lifecycle of an environment episode, including the interaction between components:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "SumoEnv/CityflowEnv"
    participant Sim as "Simulator"
    participant Obs as "ObsRunner"
    participant Act as "ActionRunner"
    participant Rew as "RewardRunner"
    participant Cross as "Crossings"
    
    Note over Agent,Cross: Episode Initialization
    Agent->>Env: reset()
    Env->>Sim: launch/reset simulator
    Env->>Cross: create/reset crossing objects
    Env->>Obs: reset()
    Obs->>Cross: query initial state
    Cross->>Sim: get phase, lane data
    Sim-->>Cross: state data
    Cross-->>Obs: processed state
    Obs-->>Env: initial observation
    Env-->>Agent: obs
    
    Note over Agent,Cross: Episode Loop
    loop Until done
        Agent->>Env: step(action)
        Env->>Act: get(action)
        Act->>Act: process with last_action
        Act-->>Env: processed_action
        
        Env->>Sim: set yellow phases
        Env->>Sim: simulationStep() × yellow_duration
        Env->>Sim: set green phases
        Env->>Sim: simulationStep() × green_duration
        
        Env->>Cross: update_timestep()
        Cross->>Sim: query vehicle data
        Sim-->>Cross: vehicle info
        
        Env->>Obs: get()
        Obs->>Cross: get metrics
        Cross-->>Obs: lane data
        Obs-->>Env: observation
        
        Env->>Rew: get()
        Rew->>Cross: get reward metrics
        Cross-->>Rew: performance data
        Rew-->>Env: reward
        
        Env-->>Agent: obs, reward, done, info
    end
    
    Note over Agent,Cross: Episode Termination
    Agent->>Env: close()
    Env->>Sim: close connection
```

**Sources:** [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py]()

## Configuration Structure

Environments are configured through YAML files (SUMO) or JSON files (CityFlow) that specify:

### SUMO Environment Configuration

```yaml
env:
  sumocfg_path: 'path/to/scenario.sumocfg'
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  obs:
    use_centrolized_obs: false
    obs_type: ['phase', 'lane_pos_vec', 'traffic_volume']
    lane_grid_num: 10
  action:
    action_type: 'phase'
  reward:
    reward_type: 'queue_len'
```

### CityFlow Environment Configuration

```python
env=dict(
    obs_type=['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num'],
    max_episode_duration=1000,
    green_duration=30,
    yellow_duration=5,
    red_duration=0,
)
```

See [Configuration](#5) for comprehensive configuration documentation.

**Sources:** [docs/source/rl_environments.rst:14-42](), [docs/source/rl_environments.rst:80-99]()

## Environment Registry

Environments are registered with DI-engine's environment management system through the `ENV_REGISTRY`:

```mermaid
graph TB
    subgraph "Environment Registration"
        Registry["ENV_REGISTRY<br/>(DI-engine)"]
    end
    
    subgraph "Registered Environments"
        SumoEnvReg["'sumo_env'<br/>→ SumoEnv"]
        CityflowEnvReg["'cityflow_env'<br/>→ CityflowEnv"]
    end
    
    subgraph "Simulator Availability Check"
        SimCheck["smartcross.SIMULATORS<br/>['sumo', 'cityflow']"]
    end
    
    subgraph "Environment Instances"
        WJ3["WJ3 Environment<br/>(3 crossings, real roadmap)"]
        Arterial7["Arterial7 Environment<br/>(7 crossings, synthetic)"]
        Grid["Grid Environment<br/>(6 crossings, CityFlow)"]
    end
    
    Registry --> SumoEnvReg
    Registry --> CityflowEnvReg
    
    SimCheck -.checks availability.-> SumoEnvReg
    SimCheck -.checks availability.-> CityflowEnvReg
    
    SumoEnvReg --> WJ3
    SumoEnvReg --> Arterial7
    CityflowEnvReg --> Grid
```

The `SIMULATORS` list contains only the simulators that are successfully imported. If SUMO or CityFlow is not installed, the corresponding environment will not be registered.

**Sources:** [smartcross/envs/__init__.py](), [smartcross/__init__.py]()

## Single-Agent vs Multi-Agent

Both environment types support single-agent and multi-agent modes through configuration:

| Mode | Configuration | Observation Space | Action Space | Reward |
|------|---------------|-------------------|--------------|--------|
| **Single-Agent** | `use_centrolized_obs: false` | Separate obs per crossing | MultiDiscrete per crossing | Sum of all crossing rewards |
| **Multi-Agent** | `use_centrolized_obs: true` (SUMO) or `multi_agent: true` (DI-engine config) | Concatenated obs vector | Combined action space | Aggregated reward |

In single-agent mode, one centralized policy controls all traffic lights. In multi-agent mode, each crossing has an independent agent with its own policy. The transition between modes requires minimal configuration changes.

**Sources:** [docs/source/rl_environments.rst:68-75](), [README.md:29]()

## Crossing Management

The `Crossing` class represents an individual traffic light intersection and manages:
- Current and historical traffic light phases
- Vehicle counts per lane (waiting, approaching, total)
- Lane-level metrics (queue length, wait time, delay)
- Traffic pressure calculations

Each environment maintains a list of `Crossing` objects corresponding to the traffic lights in the road network. These objects serve as the interface between environment components and simulator state. See [Crossing Management](#2.3) for implementation details.

**Sources:** [smartcross/envs/crossing.py]()

## Environment Usage

### Training Script Integration

Environments are instantiated by DI-engine's environment manager during training:

```python
# From sumo_train entry point
from smartcross.envs import SumoEnv
from ding.envs import BaseEnvManager

# Environment config merged with policy config
compiled_config = compile_config(env_config, ding_config)

# Create environment manager with multiple parallel environments
env_manager = BaseEnvManager(
    env_fn=lambda: SumoEnv(compiled_config.env),
    cfg=compiled_config.env.manager
)
```

### Evaluation Script Integration

Evaluation uses a single environment instance:

```python
# From sumo_eval entry point
env = SumoEnv(config=env_config)
obs = env.reset()

for step in range(max_steps):
    action = policy.forward(obs)
    obs, reward, done, info = env.step(action)
    if done:
        break
        
env.close()
```

**Sources:** [entry/sumo_train](), [entry/sumo_eval](), [entry/cityflow_train](), [entry/cityflow_eval]()

## Available Environments

DI-smartcross provides three pre-configured road network environments:

| Environment | Simulator | Crossings | Type | Config File |
|-------------|-----------|-----------|------|-------------|
| **WJ3** | SUMO | 3 | Real (Beijing Wangjing) | `smartcross/envs/sumo_wj3_default_config.yaml` |
| **Arterial7** | SUMO | 7 | Synthetic arterial | `smartcross/envs/sumo_arterial7_default_config.yaml` |
| **Grid 2×3** | CityFlow | 6 | Synthetic grid | `smartcross/envs/cityflow_grid/cityflow_grid_config.json` |

Each environment includes:
- Road network definition files
- Traffic flow/route specifications
- Default observation/action/reward configurations
- Multi-agent configuration variants (SUMO only)

See [WJ3 Environment](#2.1.2), [Arterial 7 Environment](#2.1.3), and [Grid Environment](#2.2.2) for detailed specifications.

**Sources:** [README.md:101-142](), [docs/source/rl_environments.rst:120-138]()

## Environment Spaces

Both environment types define three Gym spaces:

### Observation Space
- **Type**: `gym.spaces.Box` (continuous vector)
- **Shape**: Depends on `obs_type` configuration and number of crossings
- **Example**: `(264,)` for Grid environment with phase + vehicle counts

### Action Space
- **Type**: `gym.spaces.MultiDiscrete` 
- **Shape**: `[num_phases] * num_crossings`
- **Example**: `[4, 4, 4, 4, 4, 4]` for 6 crossings with 4 phases each

### Reward Space
- **Type**: `gym.spaces.Box` (scalar)
- **Range**: Depends on `reward_type` (typically negative for minimization)

**Sources:** [docs/source/rl_environments.rst:43-67](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:31-34]()

## Component Interaction

The following diagram shows how environment components interact during a single `step()` call:

```mermaid
graph TB
    subgraph "Environment Core"
        StepMethod["step(action)"]
    end
    
    subgraph "Action Processing"
        ActionRunner["ActionRunner.get(action)"]
        ProcessAction["Process with last_action<br/>Insert yellow phases"]
    end
    
    subgraph "Simulation Execution"
        SetYellow["Set yellow phases<br/>via simulator API"]
        StepYellow["simulationStep()<br/>× yellow_duration"]
        SetGreen["Set green phases<br/>via simulator API"]
        StepGreen["simulationStep()<br/>× green_duration"]
    end
    
    subgraph "State Update"
        UpdateCrossings["Crossings.update_timestep()"]
        QuerySim["Query vehicle data<br/>from simulator"]
    end
    
    subgraph "Observation Collection"
        ObsRunner["ObsRunner.get()"]
        QueryCrossings["Query crossing metrics"]
        FormatObs["Format observation vector"]
    end
    
    subgraph "Reward Calculation"
        RewardRunner["RewardRunner.get()"]
        GetMetrics["Get performance metrics<br/>from crossings"]
        ComputeReward["Compute reward value"]
    end
    
    subgraph "Return"
        ReturnStep["Return obs, reward, done, info"]
    end
    
    StepMethod --> ActionRunner
    ActionRunner --> ProcessAction
    ProcessAction --> SetYellow
    SetYellow --> StepYellow
    StepYellow --> SetGreen
    SetGreen --> StepGreen
    StepGreen --> UpdateCrossings
    UpdateCrossings --> QuerySim
    QuerySim --> ObsRunner
    ObsRunner --> QueryCrossings
    QueryCrossings --> FormatObs
    FormatObs --> RewardRunner
    RewardRunner --> GetMetrics
    GetMetrics --> ComputeReward
    ComputeReward --> ReturnStep
```

**Sources:** [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py]()

## Summary

DI-smartcross environments provide a modular, configurable interface between traffic simulators and RL algorithms. Key characteristics:

- **Dual Simulator Support**: SUMO for microscopic simulation, CityFlow for large-scale scenarios
- **Modular Architecture**: Separate, configurable observation/action/reward systems
- **Flexible Control Modes**: Single-agent or multi-agent with minimal configuration changes
- **Standard Interface**: OpenAI Gym-compatible API for seamless DI-engine integration
- **Rich Configuration**: Extensive options for customizing environment behavior

For implementation details of specific environment types, see [SUMO Environments](#2.1) and [CityFlow Environments](#2.2). For details on individual components, see [Crossing Management](#2.3), [Observation System](#2.4), [Action System](#2.5), and [Reward System](#2.6).

**Sources:** [README.md:19-33](), [docs/source/rl_environments.rst:1-138]()

---

# Page: SUMO Environments

# SUMO Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [smartcross/envs/crossing.py](smartcross/envs/crossing.py)
- [smartcross/envs/sumo_env.py](smartcross/envs/sumo_env.py)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide to SUMO-based environments in DI-smartcross. SUMO (Simulation of Urban MObility) is a traffic simulation platform that DI-smartcross uses to create reinforcement learning environments for traffic signal control.

For detailed implementation of the `SumoEnv` class, see [SumoEnv Implementation](#2.1.1). For information about CityFlow-based environments, see [CityFlow Environments](#2.2). For configuration details, see [Environment Configuration](#5.2).

**Sources:** [smartcross/envs/sumo_env.py:1-191](), [docs/source/rl_environments.rst:8-76]()

## Overview

SUMO Environments wrap the SUMO traffic simulator in a standard RL interface compatible with DI-engine. They provide:

- **Standardized RL Interface**: Implementation of `BaseEnv` with `reset()`, `step()`, and space definitions
- **Traffic Light Control**: Each environment manages one or more traffic signal crossings
- **Modular Components**: Customizable observation, action, and reward systems
- **Real and Synthetic Networks**: Support for real-world road networks (WJ3) and synthetic networks (Arterial7)
- **Dynamic Traffic Flows**: Optional randomized traffic patterns for robust training
- **Multi-Agent Support**: One-step configuration to enable distributed control

**Sources:** [smartcross/envs/sumo_env.py:22-53](), [docs/source/rl_environments.rst:8-76]()

## SUMO Simulator Integration

```mermaid
graph TB
    subgraph "DI-smartcross"
        SumoEnv["SumoEnv<br/>(BaseEnv)"]
        Registry["ENV_REGISTRY<br/>register('sumo_env')"]
    end
    
    subgraph "SUMO System"
        SUMOHOME["SUMO_HOME<br/>environment variable"]
        SumoBinary["sumo / sumo-gui<br/>binary executable"]
        TraCI["TraCI API<br/>Python interface"]
    end
    
    subgraph "Configuration Files"
        SumoCfg[".sumocfg file<br/>simulation config"]
        NetFile[".net.xml<br/>road network"]
        RouteFile[".rou.xml<br/>traffic flows"]
    end
    
    Registry --> SumoEnv
    SumoEnv --> TraCI
    TraCI --> SumoBinary
    SumoBinary --> SumoCfg
    SumoCfg --> NetFile
    SumoCfg --> RouteFile
    SUMOHOME -.provides path.-> SumoBinary
    
    SumoEnv -.parses.-> SumoCfg
```

**SUMO Integration Details**

The environment integrates with SUMO through several mechanisms:

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| `traci` module | Python API for SUMO control | [smartcross/envs/sumo_env.py:9]() |
| `checkBinary()` | Locates SUMO executable | [smartcross/envs/sumo_env.py:10]() |
| `traci.start()` | Launches SUMO subprocess | [smartcross/envs/sumo_env.py:78]() |
| `get_sumocfg_inputs()` | Parses `.sumocfg` files | [smartcross/utils/config_utils.py:41-58]() |

**Sources:** [smartcross/envs/sumo_env.py:54-79](), [smartcross/utils/config_utils.py:41-58]()

## Architecture

```mermaid
graph TB
    subgraph "SumoEnv Class"
        Core["Core Lifecycle<br/>_launch_env()<br/>reset()<br/>step()<br/>close()"]
        Config["Configuration<br/>_cfg<br/>_sumocfg_path<br/>_sumo_inputs"]
        Spaces["RL Spaces<br/>observation_space<br/>action_space<br/>reward_space"]
    end
    
    subgraph "Component Runners"
        ObsRunner["SumoObsRunner<br/>observation collection"]
        ActionRunner["SumoActionRunner<br/>action processing"]
        RewardRunner["SumoRewardRunner<br/>reward calculation"]
    end
    
    subgraph "Traffic Light Management"
        Crosses["Dict[str, Crossing]<br/>_crosses"]
        Crossing1["Crossing('tl_1')"]
        Crossing2["Crossing('tl_2')"]
        CrossingN["Crossing('tl_n')"]
    end
    
    subgraph "Simulator Interface"
        TraCI["traci module<br/>simulation control"]
        VehicleInfo["_vehicle_info_dict<br/>tracks vehicles"]
    end
    
    Core --> Config
    Core --> Spaces
    Core --> ObsRunner
    Core --> ActionRunner
    Core --> RewardRunner
    Core --> Crosses
    
    Crosses --> Crossing1
    Crosses --> Crossing2
    Crosses --> CrossingN
    
    ObsRunner --> Crosses
    ActionRunner --> Crosses
    RewardRunner --> Crosses
    
    Crossing1 --> TraCI
    Crossing2 --> TraCI
    CrossingN --> TraCI
    
    Core --> TraCI
    Core --> VehicleInfo
```

**Key Components**

| Component | Type | Purpose | Initialized |
|-----------|------|---------|-------------|
| `_crosses` | `Dict[str, Crossing]` | Maps traffic light IDs to Crossing objects | [sumo_env.py:44-45]() |
| `_obs_runner` | `SumoObsRunner` | Manages observation collection and formatting | [sumo_env.py:46]() |
| `_action_runner` | `SumoActionRunner` | Processes actions into phase changes | [sumo_env.py:47]() |
| `_reward_runner` | `SumoRewardRunner` | Calculates rewards from traffic metrics | [sumo_env.py:48]() |
| `_vehicle_info_dict` | `Dict[str, Dict]` | Tracks per-vehicle data for metrics | [sumo_env.py:40]() |
| `_label` | `str` | Unique label for TraCI connection | [sumo_env.py:41]() |

**Sources:** [smartcross/envs/sumo_env.py:25-53](), [smartcross/envs/sumo_env.py:168-191]()

## Key Features

### Feature Matrix

| Feature | Support | Configuration | Notes |
|---------|---------|---------------|-------|
| GUI Visualization | ✓ | `gui: true/false` | Uses `sumo-gui` when enabled |
| Dynamic Traffic Flows | ✓ | `dynamic_flow: true` | Randomly selects from flow range |
| Multi-Agent Control | ✓ | `use_centralized_obs: false` | Per-crossing independent agents |
| Centralized Control | ✓ | `use_centralized_obs: true` | Single agent controls all lights |
| Custom Observations | ✓ | `obs.obs_type: [...]` | Phase, queue, volume, occupancy |
| Custom Actions | ✓ | `action.action_type` | Change or set phases |
| Custom Rewards | ✓ | `reward.reward_type` | Queue, wait, delay, pressure |
| Episode Length Control | ✓ | `max_episode_steps` | Max simulation steps per episode |
| Phase Timing Control | ✓ | `green_duration`, `yellow_duration` | Fixed durations in seconds |

**Sources:** [smartcross/envs/sumo_env.py:29-36](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

### Dynamic Traffic Flows

The environment supports dynamic traffic flow generation, where each episode randomly selects a traffic flow pattern:

```yaml
env:
  dynamic_flow: true
  flow_range: [200, 400, 600, 800]  # Flow levels (vehicles/hour)
```

During `reset()`, the environment randomly selects a flow level and switches the route file accordingly:

**Sources:** [smartcross/envs/sumo_env.py:30-32](), [smartcross/envs/sumo_env.py:95-104](), [smartcross/envs/sumo_env.py:110-112]()

### Multi-Agent Configuration

SUMO environments support seamless switching between single-agent and multi-agent modes:

```yaml
# Single-agent (centralized control)
obs:
  use_centralized_obs: true
reward:
  use_centralized_reward: true
```

```yaml
# Multi-agent (distributed control)
obs:
  use_centralized_obs: false
reward:
  use_centralized_reward: false
```

When centralized, observations are concatenated and rewards are summed. When distributed, each crossing becomes an independent agent.

**Sources:** [docs/source/rl_environments.rst:68-74](), [smartcross/envs/sumo_wj3_default_config.yaml:13-19]()

## Environment Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "SumoEnv"
    participant Launch as "_launch_env()"
    participant SUMO as "SUMO Process<br/>(via traci)"
    participant Crosses as "Crossing Objects"
    participant Runners as "Obs/Action/Reward<br/>Runners"
    
    Note over Agent,Runners: Initialization Phase
    Agent->>Env: __init__(cfg)
    Env->>Launch: _launch_env(gui=False)
    Launch->>SUMO: traci.start(sumo_cmd, label)
    Env->>Crosses: Create Crossing for each tls
    Env->>Runners: Initialize runners
    Env->>Env: close() - cleanup
    
    Note over Agent,Runners: Episode Start
    Agent->>Env: reset()
    Env->>Env: _current_steps = 0
    Env->>Env: _set_route_flow() if dynamic
    Env->>Env: close() previous session
    Env->>Launch: _launch_env(_gui)
    Env->>Crosses: Create new Crossing objects
    Crosses->>SUMO: Query initial state via traci
    Env->>Runners: reset() all runners
    Env->>Runners: get() observation
    Runners->>Crosses: Query crossing states
    Crosses-->>Runners: phase, lane metrics
    Runners-->>Env: initial_obs
    Env-->>Agent: initial_obs
    
    Note over Agent,Runners: Step Execution
    loop Until done
        Agent->>Env: step(action)
        Env->>Runners: ActionRunner.get(action)
        Runners-->>Env: action_per_tl (yellow+green)
        
        Env->>Env: _simulate(action_per_tl)
        Env->>Crosses: set_phase(yellow_phase)
        Env->>SUMO: simulationStep(yellow_duration)
        Env->>Crosses: set_phase(green_phase)
        Env->>SUMO: simulationStep(green_duration)
        
        Env->>Crosses: update_timestep()
        Crosses->>SUMO: Query vehicle data via traci
        
        Env->>Runners: ObsRunner.get()
        Runners->>Crosses: Get lane metrics
        Crosses-->>Runners: phase, queue, volume
        Runners-->>Env: observation
        
        Env->>Runners: RewardRunner.get()
        Runners->>Crosses: Get reward metrics
        Crosses-->>Runners: queue_len, wait_time, etc
        Runners-->>Env: reward
        
        Env->>Env: Check done (steps > max_episode_steps)
        Env-->>Agent: obs, reward, done, info
    end
    
    Note over Agent,Runners: Episode End
    Agent->>Env: close()
    Env->>SUMO: traci.close()
```

**Sources:** [smartcross/envs/sumo_env.py:106-141](), [smartcross/envs/sumo_env.py:81-93]()

### Environment Methods

| Method | Purpose | Key Actions |
|--------|---------|-------------|
| `__init__(cfg)` | Initialize environment | Parse config, create runners, set spaces |
| `reset()` | Start new episode | Launch SUMO, create crossings, return initial obs |
| `step(action)` | Execute one control cycle | Process action, simulate, collect obs/reward |
| `_simulate(action)` | Run SUMO simulation | Set yellow phase, step, set green phase, step |
| `_launch_env(gui)` | Start SUMO process | Build command, call `traci.start()` |
| `close()` | Cleanup | Call `traci.close()`, reset flag |
| `seed(seed)` | Set random seed | Set numpy random seed |

**Sources:** [smartcross/envs/sumo_env.py:25-154]()

## Configuration Structure

### Complete Configuration Example

```yaml
env:
  # SUMO simulation file (relative path from envs/)
  sumocfg_path: 'sumo_wj3/rl_wj.sumocfg'
  
  # Visualization mode
  gui: false
  
  # Dynamic traffic flow
  dynamic_flow: false
  # flow_range: [200, 400, 600, 800]  # If dynamic_flow: true
  
  # Episode parameters
  max_episode_steps: 1500  # Maximum simulation steps
  green_duration: 10       # Green phase duration (seconds)
  yellow_duration: 3       # Yellow phase duration (seconds)
  
  # Traffic light IDs to control
  tls: ['ftddj_wjj', 'ftddj_frj', 'htddj_gsndj']
  
  # Observation configuration
  obs:
    obs_type: [phase, lane_pos_vec]  # Observation components
    lane_grid_num: 10                # Grid discretization for lane_pos_vec
    queue_len_ratio: 7.5             # Normalization ratio for queue length
    use_centralized_obs: true        # Concatenate all crossing obs
    padding: false                   # Pad to fixed size
  
  # Action configuration
  action:
    action_type: change              # 'change' or 'set'
    use_multi_discrete: true         # One action per crossing
  
  # Reward configuration
  reward:
    use_centralized_reward: true     # Sum rewards across crossings
    reward_type:
      queue_len: 1.0                 # Weight for queue length penalty
      # wait_time: 1.0               # Weight for wait time penalty
      # delay_time: 1.0              # Weight for delay time penalty
      # pressure: 1.0                # Weight for pressure penalty
```

**Sources:** [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

### Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `sumocfg_path` | `str` | Path to `.sumocfg` file | Required |
| `gui` | `bool` | Enable SUMO GUI visualization | `false` |
| `dynamic_flow` | `bool` | Enable random flow selection | `false` |
| `flow_range` | `List[int]` | Flow levels for dynamic flow | N/A |
| `tls` | `List[str]` | Traffic light IDs to control | Required |
| `max_episode_steps` | `int` | Max steps per episode | Required |
| `green_duration` | `int` | Green phase duration (sec) | Required |
| `yellow_duration` | `int` | Yellow phase duration (sec) | Required |

**Sources:** [smartcross/envs/sumo_env.py:25-36]()

## Available SUMO Environments

DI-smartcross provides two primary SUMO-based environments:

| Environment | Description | Crossings | Network Type | Dynamic Flow | Documentation |
|-------------|-------------|-----------|--------------|--------------|---------------|
| **WJ3** | Beijing Wangjing real road network | 3 | Real-world | No | [WJ3 Environment](#2.1.2) |
| **Arterial7** | Synthetic arterial road network | 7 | Synthetic | Yes | [Arterial 7 Environment](#2.1.3) |

### WJ3 Environment

- **Location**: Beijing Wangjing area, real road network
- **Traffic Lights**: 3 crossings (`ftddj_wjj`, `ftddj_frj`, `htddj_gsndj`)
- **Complexity**: Real-world road topology with varied lane configurations
- **Traffic**: Fixed flow patterns based on actual data
- **Config**: [smartcross/envs/sumo_wj3/rl_wj.sumocfg]()

### Arterial7 Environment

- **Network**: Synthetic 7-crossing arterial road
- **Traffic Lights**: 7 evenly-spaced crossings along arterial
- **Complexity**: Simpler topology, ideal for initial experiments
- **Traffic**: Dynamic flows with randomized patterns (200-800 vehicles/hour)
- **Config**: [smartcross/envs/sumo_arterial7/]()

**Sources:** [docs/source/rl_environments.rst:120-137]()

## Component System

### Crossing Management

Each traffic light intersection is managed by a `Crossing` object that encapsulates:

```mermaid
graph LR
    Crossing["Crossing Object"]
    
    subgraph "State Management"
        Phase["Current Phase<br/>_current_phase"]
        Duration["Phase Duration<br/>_current_phase_duration"]
        Lanes["Lane Lists<br/>_incoming_lanes<br/>_outgoing_lanes"]
    end
    
    subgraph "Metric Collection"
        Queue["get_lane_queue_len()"]
        Wait["get_lane_wait_time()"]
        Delay["get_lane_delay_time()"]
        Pressure["get_pressure()"]
        Volume["get_lane_traffic_volumn()"]
        Occupancy["get_lane_occupancy()"]
    end
    
    subgraph "Phase Control"
        SetPhase["set_phase(phase_id, duration)"]
        GetGreen["get_green_phase_index()"]
        GetYellow["get_yellow_phase_index()"]
    end
    
    Crossing --> Phase
    Crossing --> Duration
    Crossing --> Lanes
    
    Crossing --> Queue
    Crossing --> Wait
    Crossing --> Delay
    Crossing --> Pressure
    Crossing --> Volume
    Crossing --> Occupancy
    
    Crossing --> SetPhase
    Crossing --> GetGreen
    Crossing --> GetYellow
```

**Crossing Responsibilities**

| Method | Purpose | Returns |
|--------|---------|---------|
| `update_timestep()` | Refresh all measurements | `None` |
| `set_phase(id, duration)` | Change traffic light phase | `None` |
| `get_onehot_phase()` | Current phase as one-hot | `List[int]` |
| `get_lane_queue_len()` | Queue length per lane | `Dict[str, float]` |
| `get_lane_wait_time()` | Wait time increment per lane | `Dict[str, float]` |
| `get_lane_delay_time()` | Delay time per lane | `Dict[str, float]` |
| `get_pressure()` | Incoming - outgoing queue | `float` |

**Sources:** [smartcross/envs/crossing.py:8-159]()

### Runner Components

```mermaid
graph TB
    subgraph "SumoEnv"
        EnvCore["Environment Core"]
    end
    
    subgraph "Runner Layer"
        ObsRunner["SumoObsRunner<br/>_obs_runner"]
        ActionRunner["SumoActionRunner<br/>_action_runner"]
        RewardRunner["SumoRewardRunner<br/>_reward_runner"]
    end
    
    subgraph "Runner Responsibilities"
        ObsSpace["Defines observation_space"]
        ObsGet["get() → observation"]
        ObsReset["reset() → clear state"]
        
        ActionSpace["Defines action_space"]
        ActionGet["get(action) → action_per_tl"]
        ActionReset["reset() → clear last_action"]
        
        RewardGet["get() → reward value"]
        RewardReset["reset() → clear state"]
    end
    
    EnvCore --> ObsRunner
    EnvCore --> ActionRunner
    EnvCore --> RewardRunner
    
    ObsRunner --> ObsSpace
    ObsRunner --> ObsGet
    ObsRunner --> ObsReset
    
    ActionRunner --> ActionSpace
    ActionRunner --> ActionGet
    ActionRunner --> ActionReset
    
    RewardRunner --> RewardGet
    RewardRunner --> RewardReset
```

**Runner Initialization and Usage**

| Runner | Initialization | Primary Method | Returns |
|--------|----------------|----------------|---------|
| `SumoObsRunner` | [sumo_env.py:46]() | `get()` | Observation (array or dict) |
| `SumoActionRunner` | [sumo_env.py:47]() | `get(action)` | `Dict[str, Dict[str, int]]` |
| `SumoRewardRunner` | [sumo_env.py:48]() | `get()` | Reward value (float) |

The runner pattern separates concerns:
- **Runners** manage lifecycle and state
- **Core implementations** (SumoObs, SumoAction, SumoReward) handle computation logic
- **Crossing objects** provide raw measurements

For detailed information about each system, see:
- [Observation System](#2.4)
- [Action System](#2.5)
- [Reward System](#2.6)

**Sources:** [smartcross/envs/sumo_env.py:46-48](), [smartcross/envs/sumo_env.py:115-117](), [smartcross/envs/sumo_env.py:127-132]()

## Environment Registration

SUMO environments are registered with DI-engine's environment registry:

```python
@ENV_REGISTRY.register('sumo_env')
class SumoEnv(BaseEnv):
    ...
```

This allows environments to be instantiated dynamically based on configuration:

```python
create_config = dict(
    env=dict(
        import_names=['smartcross.envs.sumo_env'],
        type='sumo_env',
    ),
)
```

**Sources:** [smartcross/envs/sumo_env.py:22-23]()

## Usage Example

```python
import yaml
from easydict import EasyDict
from smartcross.envs import SumoEnv

# Load configuration
with open('smartcross/envs/sumo_wj3_default_config.yaml') as f:
    cfg = yaml.safe_load(f)
cfg = EasyDict(cfg)

# Create environment
env = SumoEnv(cfg.env)

# Training loop
obs = env.reset()
for step in range(1000):
    action = policy(obs)  # Your policy
    timestep = env.step(action)
    obs = timestep.obs
    reward = timestep.reward
    done = timestep.done
    if done:
        obs = env.reset()

env.close()
```

**Sources:** [smartcross/envs/tests/test_sumo_env.py:27-37](), [docs/source/rl_environments.rst:16-26]()

---

# Page: SumoEnv Implementation

# SumoEnv Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/crossing.py](smartcross/envs/crossing.py)
- [smartcross/envs/sumo_env.py](smartcross/envs/sumo_env.py)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



## Purpose and Scope

This document provides a detailed technical reference for the `SumoEnv` class, which is the primary environment wrapper for SUMO (Simulation of Urban MObility) simulations in DI-smartcross. The `SumoEnv` class bridges SUMO's traffic simulation capabilities with the reinforcement learning interface required by DI-engine.

**Scope:**
- Class structure and initialization
- Lifecycle management (reset, step, close)
- SUMO simulator interaction via TraCI
- Integration with modular components (observation, action, reward runners)
- Episode execution flow and simulation stepping

**Related pages:**
- For specific SUMO environments (WJ3, Arterial7), see [2.1.2](#2.1.2) and [2.1.3](#2.1.3)
- For observation collection details, see [2.4](#2.4)
- For action processing details, see [2.5](#2.5)
- For reward calculation details, see [2.6](#2.6)
- For Crossing management, see [2.3](#2.3)

## Class Overview

The `SumoEnv` class [smartcross/envs/sumo_env.py:22-191]() is registered in the DI-engine environment registry as `'sumo_env'` and inherits from `BaseEnv`. It orchestrates all aspects of a SUMO-based traffic simulation environment.

### Class Diagram

```mermaid
classDiagram
    class BaseEnv {
        <<interface>>
        +reset() Any
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed, dynamic_seed) None
    }
    
    class SumoEnv {
        -_cfg: Dict
        -_sumocfg_path: str
        -_launch_env_flag: bool
        -_crosses: Dict
        -_vehicle_info_dict: Dict
        -_obs_runner: SumoObsRunner
        -_action_runner: SumoActionRunner
        -_reward_runner: SumoRewardRunner
        -_observation_space: gym.Space
        -_action_space: gym.Space
        -_reward_space: gym.Space
        +__init__(cfg)
        +reset() Any
        +step(action) BaseEnvTimestep
        +close() None
        -_launch_env(gui) None
        -_simulate(action) None
        -_set_route_flow(route_flow) None
        +observation_space
        +action_space
        +reward_space
        +vehicle_info
        +crosses
        +duration
    }
    
    class SumoObsRunner {
        +reset() None
        +get() Any
        +space: gym.Space
    }
    
    class SumoActionRunner {
        +reset() None
        +get(action) Dict
        +space: gym.Space
    }
    
    class SumoRewardRunner {
        +reset() None
        +get() float
    }
    
    class Crossing {
        -_id: str
        -_env: BaseEnv
        +update_timestep() None
        +set_phase(phase_id, duration) None
        +get_onehot_phase() List
        +get_lane_queue_len() Dict
        +phase_num
        +lane_num
    }
    
    BaseEnv <|-- SumoEnv
    SumoEnv *-- SumoObsRunner
    SumoEnv *-- SumoActionRunner
    SumoEnv *-- SumoRewardRunner
    SumoEnv *-- Crossing
```

Sources: [smartcross/envs/sumo_env.py:22-191]()

## Initialization

### Configuration Loading

The `__init__` method [smartcross/envs/sumo_env.py:25-53]() accepts a configuration dictionary and initializes all environment components.

**Key initialization steps:**

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | SUMO configuration | Parse `.sumocfg` file and extract input paths |
| 2 | Environment parameters | Set GUI mode, dynamic flow, TLS list, episode length, phase durations |
| 3 | Initial SUMO launch | Launch simulator briefly to initialize spaces |
| 4 | Crossing objects | Create `Crossing` instance for each traffic light |
| 5 | Component runners | Initialize observation, action, and reward runners |
| 6 | Gym spaces | Define observation, action, and reward spaces |

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant SumoEnv
    participant ConfigUtils as "get_sumocfg_inputs"
    participant SUMO as "traci/SUMO"
    participant Crossing
    participant Runners as "Obs/Action/Reward Runners"
    
    User->>SumoEnv: __init__(cfg)
    SumoEnv->>SumoEnv: Store configuration
    SumoEnv->>ConfigUtils: get_sumocfg_inputs(sumocfg_path)
    ConfigUtils-->>SumoEnv: SUMO input files
    
    SumoEnv->>SumoEnv: _launch_env(gui=False)
    SumoEnv->>SUMO: traci.start(sumo_cmd)
    SUMO-->>SumoEnv: Simulator ready
    
    loop For each traffic light
        SumoEnv->>Crossing: Crossing(tl_id, env)
        Crossing->>SUMO: Query lanes, phases via traci
        SUMO-->>Crossing: Traffic light metadata
    end
    
    SumoEnv->>Runners: Create Obs/Action/Reward runners
    Runners-->>SumoEnv: Component spaces
    
    SumoEnv->>SumoEnv: close()
    SumoEnv->>SUMO: traci.close()
    
    SumoEnv-->>User: Environment ready
```

Sources: [smartcross/envs/sumo_env.py:25-53](), [smartcross/utils/config_utils.py:41-58]()

### Configuration Parameters

The environment accepts the following configuration parameters [smartcross/envs/sumo_wj3_default_config.yaml:1-24]():

```yaml
env:
  sumocfg_path: 'sumo_wj3/rl_wj.sumocfg'  # Path to .sumocfg file
  gui: False                               # Enable SUMO-GUI visualization
  max_episode_steps: 1500                  # Maximum timesteps per episode
  green_duration: 10                       # Green phase duration (seconds)
  yellow_duration: 3                       # Yellow phase duration (seconds)
  tls: ['ftddj_wjj', 'ftddj_frj', ...]   # Traffic light IDs to control
  dynamic_flow: False                      # Enable dynamic traffic flow
  flow_range: [300, 500]                  # Range for dynamic flow (if enabled)
  obs: {...}                              # Observation configuration
  action: {...}                           # Action configuration
  reward: {...}                           # Reward configuration
```

Sources: [smartcross/envs/sumo_env.py:25-53](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

## SUMO Simulator Management

### Launching SUMO

The `_launch_env` method [smartcross/envs/sumo_env.py:54-79]() handles starting the SUMO simulator process.

**Process:**

```mermaid
flowchart TD
    Start["_launch_env(gui)"]
    CheckSUMO{"SUMO_HOME<br/>environment<br/>variable set?"}
    Exit["sys.exit('declare SUMO_HOME')"]
    SelectBinary{"gui parameter"}
    CmdBinary["sumoBinary = checkBinary('sumo')"]
    GuiBinary["sumoBinary = checkBinary('sumo-gui')"]
    BuildCmd["Build sumo_cmd array:<br/>- Binary path<br/>- Input files from sumocfg<br/>- --no-warnings<br/>- --no-step-log"]
    StartTraCI["traci.start(sumo_cmd, label)"]
    SetFlag["_launch_env_flag = True"]
    End["Return"]
    
    Start --> CheckSUMO
    CheckSUMO -->|No| Exit
    CheckSUMO -->|Yes| SelectBinary
    SelectBinary -->|False| CmdBinary
    SelectBinary -->|True| GuiBinary
    CmdBinary --> BuildCmd
    GuiBinary --> BuildCmd
    BuildCmd --> StartTraCI
    StartTraCI --> SetFlag
    SetFlag --> End
```

**Command line construction** [smartcross/envs/sumo_env.py:72-78]():
- Uses `checkBinary` to find SUMO executable
- Adds all input files from `.sumocfg` (network, routes, additional files)
- Suppresses warnings and step logs for cleaner output
- Uses labeled TraCI connection for multi-instance support

Sources: [smartcross/envs/sumo_env.py:54-79]()

### TraCI Communication

The environment communicates with SUMO exclusively through TraCI (Traffic Control Interface), which is imported at the module level [smartcross/envs/sumo_env.py:9](). Key TraCI operations:

| Operation | Location | Purpose |
|-----------|----------|---------|
| `traci.start()` | [smartcross/envs/sumo_env.py:78]() | Launch SUMO process |
| `traci.simulationStep()` | [smartcross/envs/sumo_env.py:87,93]() | Advance simulation by timesteps |
| `traci.close()` | [smartcross/envs/sumo_env.py:153]() | Terminate SUMO process |
| `traci.trafficlight.*` | [smartcross/envs/crossing.py:14-54]() | Query/control traffic lights |
| `traci.lane.*` | [smartcross/envs/crossing.py:42,96,103]() | Query lane-level metrics |
| `traci.vehicle.*` | [smartcross/envs/crossing.py:72,114,127]() | Query vehicle information |

Sources: [smartcross/envs/sumo_env.py:9,78,87,93,153](), [smartcross/envs/crossing.py:14-54]()

## Episode Lifecycle

### Reset Method

The `reset` method [smartcross/envs/sumo_env.py:106-124]() initializes a new episode:

```mermaid
flowchart TD
    Start["reset()"]
    ResetState["Reset state variables:<br/>- _current_steps = 0<br/>- _total_reward = 0<br/>- _last_action = None"]
    CheckDynamic{"dynamic_flow<br/>enabled?"}
    SelectFlow["Select random flow<br/>from flow_range"]
    SetFlow["_set_route_flow(route_flow)"]
    ClearState["Clear dictionaries:<br/>- _crosses<br/>- _vehicle_info_dict"]
    ResetRunners["Reset runners:<br/>- _action_runner.reset()<br/>- _obs_runner.reset()<br/>- _reward_runner.reset()"]
    CheckLaunched{"_launch_env_flag<br/>True?"}
    CloseSUMO["close()"]
    LaunchNew["_launch_env(_gui)"]
    CreateCrossings["For each tl in cfg.tls:<br/>- Create Crossing(tl, env)<br/>- crossing.update_timestep()"]
    GetObs["obs = _obs_runner.get()"]
    Return["return obs"]
    
    Start --> ResetState
    ResetState --> CheckDynamic
    CheckDynamic -->|Yes| SelectFlow
    CheckDynamic -->|No| ClearState
    SelectFlow --> SetFlow
    SetFlow --> ClearState
    ClearState --> ResetRunners
    ResetRunners --> CheckLaunched
    CheckLaunched -->|Yes| CloseSUMO
    CheckLaunched -->|No| LaunchNew
    CloseSUMO --> LaunchNew
    LaunchNew --> CreateCrossings
    CreateCrossings --> GetObs
    GetObs --> Return
```

**Dynamic flow support** [smartcross/envs/sumo_env.py:110-112](): When enabled, each reset randomly selects a traffic flow level from the configured range, allowing the agent to train on varying traffic conditions.

Sources: [smartcross/envs/sumo_env.py:106-124]()

### Step Method

The `step` method [smartcross/envs/sumo_env.py:126-140]() executes one environment timestep:

**Method signature:**
```python
def step(self, action: Any) -> BaseEnvTimestep
```

**Execution sequence:**

```mermaid
sequenceDiagram
    participant Agent
    participant SumoEnv
    participant ActionRunner
    participant Simulate as "_simulate"
    participant SUMO as "traci"
    participant Crossings
    participant ObsRunner
    participant RewardRunner
    
    Agent->>SumoEnv: step(action)
    
    SumoEnv->>ActionRunner: get(action)
    ActionRunner-->>SumoEnv: action_per_tl<br/>(dict with yellow/green phases)
    
    SumoEnv->>Simulate: _simulate(action_per_tl)
    
    Note over Simulate,SUMO: Yellow Phase
    loop For each traffic light
        Simulate->>Crossings: set_phase(yellow_phase, yellow_duration)
        Crossings->>SUMO: traci.trafficlight.setPhase()
        Crossings->>SUMO: traci.trafficlight.setPhaseDuration()
    end
    Simulate->>SUMO: traci.simulationStep(current_steps + yellow_duration)
    
    Note over Simulate,SUMO: Green Phase
    loop For each traffic light
        Simulate->>Crossings: set_phase(green_phase, yellow_duration + green_duration + 1)
        Crossings->>SUMO: traci.trafficlight.setPhase()
        Crossings->>SUMO: traci.trafficlight.setPhaseDuration()
    end
    Simulate->>SUMO: traci.simulationStep(current_steps + green_duration)
    
    Simulate-->>SumoEnv: Simulation complete
    
    loop For each crossing
        SumoEnv->>Crossings: update_timestep()
        Crossings->>SUMO: Query vehicle data
    end
    
    SumoEnv->>ObsRunner: get()
    ObsRunner-->>SumoEnv: obs
    
    SumoEnv->>RewardRunner: get()
    RewardRunner-->>SumoEnv: reward
    
    SumoEnv->>SumoEnv: Check done condition<br/>(current_steps > max_episode_steps)
    
    alt Episode done
        SumoEnv->>SumoEnv: info['final_eval_reward'] = total_reward
        SumoEnv->>SumoEnv: close()
    end
    
    SumoEnv-->>Agent: BaseEnvTimestep(obs, reward, done, info)
```

Sources: [smartcross/envs/sumo_env.py:126-140]()

### Simulation Method

The `_simulate` method [smartcross/envs/sumo_env.py:81-93]() handles the two-phase traffic light control:

**Phase 1 - Yellow transition** [smartcross/envs/sumo_env.py:82-87]():
1. Set yellow phase for all traffic lights
2. Advance simulation by `yellow_duration` timesteps
3. Call `traci.simulationStep()` once

**Phase 2 - Green operation** [smartcross/envs/sumo_env.py:89-93]():
1. Set green phase for all traffic lights
2. Advance simulation by `green_duration` timesteps
3. Call `traci.simulationStep()` once

This ensures proper transition phases between different green phases, preventing unsafe traffic light changes.

Sources: [smartcross/envs/sumo_env.py:81-93]()

### Close Method

The `close` method [smartcross/envs/sumo_env.py:147-153]() safely terminates the SUMO process:

```python
def close(self) -> None:
    if self._launch_env_flag:
        self._launch_env_flag = False
        traci.close()
```

The method checks the `_launch_env_flag` before closing to avoid errors if SUMO is not running.

Sources: [smartcross/envs/sumo_env.py:147-153]()

## Component Integration

### Runner Architecture

`SumoEnv` delegates observation collection, action processing, and reward calculation to specialized runner components:

```mermaid
graph TB
    SumoEnv["SumoEnv"]
    ObsRunner["SumoObsRunner<br/>(_obs_runner)"]
    ActionRunner["SumoActionRunner<br/>(_action_runner)"]
    RewardRunner["SumoRewardRunner<br/>(_reward_runner)"]
    Crossings["Dict of Crossing objects<br/>(_crosses)"]
    VehicleInfo["Vehicle info dict<br/>(_vehicle_info_dict)"]
    
    subgraph "Initialization"
        Init1["Create runners in __init__"]
        Init2["Runners query Crossings<br/>for space definitions"]
        Init3["Store spaces as properties"]
    end
    
    subgraph "Reset Flow"
        Reset1["call reset() on all runners"]
        Reset2["Runners clear internal state"]
    end
    
    subgraph "Step Flow"
        Step1["ActionRunner.get(action)<br/>→ action_per_tl"]
        Step2["Execute _simulate(action_per_tl)"]
        Step3["Update all crossings"]
        Step4["ObsRunner.get() → obs"]
        Step5["RewardRunner.get() → reward"]
    end
    
    SumoEnv --> ObsRunner
    SumoEnv --> ActionRunner
    SumoEnv --> RewardRunner
    
    ObsRunner --> Crossings
    ActionRunner --> Crossings
    RewardRunner --> Crossings
    
    Crossings --> VehicleInfo
    
    Init1 -.-> Init2 -.-> Init3
    Reset1 -.-> Reset2
    Step1 -.-> Step2 -.-> Step3 -.-> Step4 -.-> Step5
```

Sources: [smartcross/envs/sumo_env.py:46-48]()

### Component Creation

Runners are instantiated during `__init__` [smartcross/envs/sumo_env.py:46-48]():

```python
self._obs_runner = SumoObsRunner(self, cfg.obs)
self._action_runner = SumoActionRunner(self, cfg.action)
self._reward_runner = SumoRewardRunner(self, cfg.reward)
```

Each runner:
- Receives reference to the `SumoEnv` instance
- Receives its own configuration sub-dictionary
- Accesses `Crossing` objects through `env.crosses` property
- Defines its own gym space

### Space Properties

The environment exposes three gym spaces as properties [smartcross/envs/sumo_env.py:169-178]():

```python
@property
def observation_space(self) -> gym.spaces.Space:
    return self._observation_space

@property
def action_space(self) -> gym.spaces.Space:
    return self._action_space

@property
def reward_space(self) -> gym.spaces.Space:
    return self._reward_space
```

These spaces are determined by the runners during initialization [smartcross/envs/sumo_env.py:50-52]():
- `_observation_space` from `_obs_runner.space`
- `_action_space` from `_action_runner.space`
- `_reward_space` is always `Box(low=-inf, high=0, shape=(1,))`

Sources: [smartcross/envs/sumo_env.py:50-52,169-178]()

## Crossing Management

### Crossing Dictionary

The environment maintains a dictionary mapping traffic light IDs to `Crossing` objects [smartcross/envs/sumo_env.py:39,45,122]():

```python
self._crosses = {}  # Initialized in __init__

# Created during reset for each traffic light
for tl in self._cfg.tls:
    self._crosses[tl] = Crossing(tl, self)
    self._crosses[tl].update_timestep()
```

### Vehicle Information Tracking

The environment maintains a shared vehicle information dictionary [smartcross/envs/sumo_env.py:40,114]():

```python
self._vehicle_info_dict = {}
```

This dictionary is accessed by `Crossing` objects to track vehicle-specific metrics across timesteps (wait time, delay time, etc.). See [2.3](#2.3) for details on how `Crossing` uses this information.

### Environment Properties

The environment exposes several read-only properties for component access:

```python
@property
def vehicle_info(self) -> Dict[str, Dict]:
    return self._vehicle_info_dict

@property
def crosses(self) -> Dict[int, Crossing]:
    return self._crosses

@property
def duration(self) -> Tuple[float]:
    return self._green_duration, self._yellow_duration
```

Sources: [smartcross/envs/sumo_env.py:181-191]()

## Dynamic Traffic Flow

### Flow Randomization

When `dynamic_flow` is enabled [smartcross/envs/sumo_env.py:30-32](), the environment can vary traffic volume between episodes:

```python
self._dynamic_flow = cfg.get('dynamic_flow', False)
if self._dynamic_flow:
    self._flow_range = cfg.flow_range  # e.g., [300, 500]
```

### Route File Selection

The `_set_route_flow` method [smartcross/envs/sumo_env.py:95-104]() changes the route file based on flow level:

1. Extract parent directory of current route file
2. Navigate to flow-specific subdirectory (e.g., `300/`, `400/`, `500/`)
3. Randomly select one `.xml` route file from that directory
4. Update `self._sumo_inputs['route-files']` path

This allows training on multiple traffic patterns without creating separate environment configurations.

Sources: [smartcross/envs/sumo_env.py:30-32,95-104,110-112]()

## Complete Episode Flow

### Full Execution Diagram

```mermaid
stateDiagram-v2
    [*] --> Initialization: SumoEnv(cfg)
    
    Initialization --> Configured: Parse cfg, create runners,<br/>define spaces
    
    Configured --> Ready: reset()
    
    state Ready {
        [*] --> LaunchSUMO: _launch_env(gui)
        LaunchSUMO --> CreateCrossings: For each tl in cfg.tls
        CreateCrossings --> GetInitialObs: _obs_runner.get()
        GetInitialObs --> [*]
    }
    
    Ready --> Stepping: Return initial obs
    
    state Stepping {
        [*] --> ProcessAction: _action_runner.get(action)
        ProcessAction --> YellowPhase: Set yellow phases
        YellowPhase --> SimulateYellow: simulationStep(yellow_duration)
        SimulateYellow --> GreenPhase: Set green phases
        GreenPhase --> SimulateGreen: simulationStep(green_duration)
        SimulateGreen --> UpdateCrossings: For each cross.update_timestep()
        UpdateCrossings --> CollectObs: _obs_runner.get()
        CollectObs --> CalculateReward: _reward_runner.get()
        CalculateReward --> CheckDone: current_steps > max_episode_steps?
        CheckDone --> [*]: Return timestep
    }
    
    Stepping --> Stepping: done=False
    Stepping --> Terminated: done=True
    
    Terminated --> Ready: reset()
    Terminated --> [*]: close()
```

Sources: [smartcross/envs/sumo_env.py:22-191]()

## Testing

### Test Implementation

The test suite [smartcross/envs/tests/test_sumo_env.py:19-37]() validates basic environment functionality:

```python
@pytest.mark.envtest
class TestSumoEnv:
    def test_naive(self, setup_config):
        env = SumoEnv(setup_config)
        obs = env.reset()
        assert len(obs) == env.observation_space.shape[0]
        
        for i in range(10):
            action = self.get_random_action(env.action_space)
            timestep = env.step(action)
            print('step {} with action {}'.format(i, action))
        
        env.close()
```

The test verifies:
- Environment initialization from configuration
- Observation shape matches observation space
- Multiple step executions with random actions
- Proper cleanup via `close()`

Sources: [smartcross/envs/tests/test_sumo_env.py:19-37]()

## Summary

The `SumoEnv` class provides a complete RL environment wrapper for SUMO simulations with the following key features:

| Feature | Implementation |
|---------|---------------|
| **Lifecycle Management** | Automatic SUMO launch, reset, and cleanup |
| **Modular Components** | Separate runners for observation, action, and reward |
| **Traffic Light Control** | Two-phase (yellow/green) execution via Crossing objects |
| **Dynamic Traffic** | Optional flow randomization across episodes |
| **Multi-agent Support** | Multiple traffic lights controlled simultaneously |
| **TraCI Integration** | All simulator communication through labeled TraCI connection |
| **Gym Compatibility** | Standard `reset()`/`step()` interface with defined spaces |

Sources: [smartcross/envs/sumo_env.py:22-191]()

---

# Page: WJ3 Environment

# WJ3 Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/envs/rl_arterial7_env.rst](docs/source/envs/rl_arterial7_env.rst)
- [docs/source/envs/wj3_env.rst](docs/source/envs/wj3_env.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the **WJ3 environment**, a SUMO-based traffic simulation environment that models a real-world road network extracted from the Wangjing (望京) area of Beijing, China. The WJ3 environment features 3 signalized intersections and serves as a realistic testbed for evaluating reinforcement learning policies on actual urban traffic patterns.

For general information about SUMO environments, see [SUMO Environments](#2.1). For the SUMO environment implementation details, see [SumoEnv Implementation](#2.1.1). For the synthetic arterial environment with 7 crossings, see [Arterial 7 Environment](#2.1.3).

## Overview

The WJ3 environment is a small-scale real-world road network designed for rapid experimentation with RL traffic signal control policies. It provides:

- **Real roadmap topology**: Extracted from actual Beijing urban infrastructure
- **3 signalized intersections**: Arranged in a linear arterial configuration
- **Variable lane configurations**: 3-5 lanes per direction with flared geometry
- **Single-agent and multi-agent modes**: One-step configuration switch between centralized and distributed control
- **SUMO integration**: Full access to SUMO's microscopic traffic simulation features

The environment is particularly useful for testing policy performance on realistic road geometries before scaling to larger networks.

```mermaid
graph TB
    subgraph "WJ3 Environment System"
        Config["sumo_wj3_default_config.yaml<br/>sumo_wj3_multi_agent_config.yaml"]
        RoadNet["sumo_wj3/<br/>Network Files"]
        
        Config --> SumoEnv["SumoEnv<br/>smartcross.envs.sumo_env"]
        RoadNet --> SumoEnv
        
        SumoEnv --> Crossings["3 × Crossing<br/>smartcross.envs.crossing"]
        SumoEnv --> SUMO["SUMO Simulator<br/>traci connection"]
        
        Crossings --> ObsRunner["SumoObsRunner"]
        Crossings --> ActionRunner["SumoActionRunner"]
        Crossings --> RewardRunner["SumoRewardRunner"]
        
        ObsRunner --> Agent["RL Agent<br/>DQN/PPO/Rainbow"]
        ActionRunner --> Agent
        RewardRunner --> Agent
    end
    
    style Config fill:#f9f9f9
    style RoadNet fill:#f9f9f9
    style SumoEnv fill:#e8f4f8
    style SUMO fill:#e8f8e8
```

**Diagram: WJ3 Environment Architecture**

Sources: [README.md:134](), [docs/source/envs/wj3_env.rst:1-27](), [smartcross/envs/sumo_env.py]()

## Road Network Structure

### Physical Layout

The WJ3 road network consists of three signalized intersections aligned along a main arterial corridor. The network topology was extracted from OpenStreetMap data of the Wangjing area in Beijing's Chaoyang District.

| Property | Value |
|----------|-------|
| Number of Crossings | 3 |
| Network Type | Real-world arterial |
| Geographic Origin | Wangjing (望京), Beijing |
| Crossing Arrangement | Linear (single arterial) |
| Directions per Crossing | 4 (North, South, East, West) |
| Lanes per Direction | 3-5 (varies by approach) |
| Lane Geometry | Flared (widened near intersection) |

### Intersection Characteristics

Each of the three signalized intersections in WJ3 has the following features:

- **Four-way intersections**: All crossings have four approaches (N/S/E/W)
- **Variable lane counts**: Different approaches have 3, 4, or 5 lanes depending on traffic demand patterns
- **Lane flaring**: Lanes widen near the intersection to provide additional capacity for turning movements
- **Realistic signal phases**: Signal timing follows standard Chinese traffic control patterns

```mermaid
graph LR
    subgraph "WJ3 Road Network"
        West["West<br/>Boundary"]
        C1["Crossing 1<br/>wj3_1"]
        C2["Crossing 2<br/>wj3_2"]
        C3["Crossing 3<br/>wj3_3"]
        East["East<br/>Boundary"]
        
        West -->|"Main Arterial"| C1
        C1 -->|"~300m"| C2
        C2 -->|"~300m"| C3
        C3 --> East
        
        C1N["North/South<br/>Side Roads"] -.->|"T-junction or<br/>4-way"| C1
        C2N["North/South<br/>Side Roads"] -.->|"T-junction or<br/>4-way"| C2
        C3N["North/South<br/>Side Roads"] -.->|"T-junction or<br/>4-way"| C3
    end
    
    style C1 fill:#e8f4f8
    style C2 fill:#e8f4f8
    style C3 fill:#e8f4f8
```

**Diagram: WJ3 Linear Arterial Configuration**

Sources: [docs/source/envs/wj3_env.rst:4-14]()

### Network Files

The SUMO network files are located in [smartcross/envs/sumo_wj3/](). This directory contains:

| File | Purpose |
|------|---------|
| `*.net.xml` | SUMO road network definition (nodes, edges, connections) |
| `*.rou.xml` | Traffic flow routes and vehicle definitions |
| `*.add.xml` | Additional elements (detectors, traffic lights) |
| `*.sumocfg` | SUMO configuration file linking all components |
| `*.det.xml` | Detector definitions for traffic measurements |

Sources: [docs/source/envs/wj3_env.rst:24-25]()

## Configuration

### Configuration Files

WJ3 provides two primary configuration files:

1. **`sumo_wj3_default_config.yaml`** - Single-agent centralized control
2. **`sumo_wj3_multi_agent_config.yaml`** - Multi-agent distributed control

Both files are located at [smartcross/envs/]() and follow the same structure with different agent configuration parameters.

```mermaid
graph TB
    subgraph "Configuration System"
        UserChoice["User Selection"]
        
        SingleAgent["sumo_wj3_default_config.yaml"]
        MultiAgent["sumo_wj3_multi_agent_config.yaml"]
        
        UserChoice -->|"Single-agent mode"| SingleAgent
        UserChoice -->|"Multi-agent mode"| MultiAgent
        
        SingleAgent --> EnvConfig["Environment Parameters"]
        MultiAgent --> EnvConfig
        
        EnvConfig --> NetPath["net_path: sumo_wj3/*.sumocfg"]
        EnvConfig --> ObsConfig["obs_type: lane_vehicle_num"]
        EnvConfig --> ActionConfig["action_type: 0 (discrete)"]
        EnvConfig --> RewardConfig["reward_type: queue_len"]
        EnvConfig --> EpisodeConfig["episode_steps: 3600"]
        
        EnvConfig --> Compile["compile_config()<br/>smartcross.utils.config_utils"]
        Compile --> SumoEnvInit["SumoEnv.__init__()"]
    end
    
    style SingleAgent fill:#f9f9f9
    style MultiAgent fill:#f9f9f9
    style Compile fill:#e8f4f8
```

**Diagram: WJ3 Configuration Loading**

Sources: [README.md:134-135](), [docs/source/envs/wj3_env.rst:24-27]()

### Key Configuration Parameters

The WJ3 configuration files specify parameters across several categories:

**Environment Parameters:**
```yaml
# Core settings
env_name: 'sumo_wj3'
net_path: 'smartcross/envs/sumo_wj3/wj3.sumocfg'
max_episode_steps: 3600

# Simulation timing
yellow_duration: 4
green_duration: 40

# GUI display (optional)
gui: false
```

**Observation Configuration:**
```yaml
# Observation type selection
obs:
  obs_type: 'lane_vehicle_num'  # or 'lane_vehicle', 'phase_lane_vehicle_num', etc.
```

**Action Configuration:**
```yaml
# Action space type
action:
  action_type: 0  # Discrete action space
```

**Reward Configuration:**
```yaml
# Reward function selection
reward:
  reward_type: 'queue_len'  # or 'wait_time', 'delay_time', 'pressure'
```

For detailed information on observation, action, and reward types, see [Observation System](#2.4), [Action System](#2.5), and [Reward System](#2.6).

Sources: [docs/source/envs/wj3_env.rst:26-27]()

## Usage

### Training

To train an RL policy on the WJ3 environment, use the `sumo_train` entry point. This requires both an environment configuration file and a DI-engine policy configuration file.

**Example: Training DQN on WJ3 (Single-Agent)**
```bash
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/config/sumo_wj3_dqn_default_config.py
```

**Example: Training PPO on WJ3 (Multi-Agent)**
```bash
sumo_train -e smartcross/envs/sumo_wj3_multi_agent_config.yaml \
           -d entry/config/sumo_wj3_ppo_default_config.py
```

The training process follows this flow:

```mermaid
sequenceDiagram
    participant CLI as sumo_train<br/>entry/sumo_train
    participant Config as compile_config()<br/>smartcross.utils.config_utils
    participant EnvManager as Environment Manager
    participant WJ3 as SumoEnv<br/>WJ3 Instance
    participant Learner as BaseLearner<br/>DI-engine
    
    CLI->>Config: Load configs<br/>(env yaml + policy py)
    Config->>Config: Merge and validate
    Config-->>CLI: Compiled config
    
    CLI->>EnvManager: Create environment manager
    EnvManager->>WJ3: Create 15 collector envs
    EnvManager->>WJ3: Create 1 evaluator env
    
    CLI->>Learner: Initialize policy and learner
    
    loop Training Loop
        EnvManager->>WJ3: reset()
        WJ3-->>EnvManager: Initial observation
        EnvManager->>Learner: Collect experience
        Learner->>Learner: Update policy
        Learner->>EnvManager: Evaluate periodically
    end
    
    Learner->>CLI: Save checkpoint
```

**Diagram: WJ3 Training Flow**

Sources: [README.md:69-75]()

### Evaluation

To evaluate a trained policy or baseline policy on WJ3, use the `sumo_eval` entry point.

**Example: Evaluating Random Policy**
```bash
sumo_eval -p random -e smartcross/envs/sumo_wj3_default_config.yaml
```

**Example: Evaluating Fixed-Time Policy**
```bash
sumo_eval -p fix -e smartcross/envs/sumo_wj3_default_config.yaml
```

**Example: Evaluating Trained RL Policy**
```bash
sumo_eval -e smartcross/envs/sumo_wj3_default_config.yaml \
          -d entry/config/sumo_wj3_dqn_default_config.py \
          -c /path/to/checkpoint.pth
```

The evaluation collects metrics including:
- Average queue length
- Average waiting time
- Average delay time
- Episode reward
- Throughput (vehicles served)

Sources: [README.md:84-90]()

## Environment Lifecycle

### Initialization

When the WJ3 environment is instantiated, the following initialization sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant SumoEnv as SumoEnv<br/>smartcross.envs.sumo_env
    participant SUMO as SUMO<br/>traci.start()
    participant Crossings as Crossing Objects
    participant Runners as Obs/Action/Reward Runners
    
    User->>SumoEnv: __init__(config)
    SumoEnv->>SumoEnv: Parse config parameters
    SumoEnv->>SumoEnv: Set net_path, episode_steps
    SumoEnv->>Runners: Create runner instances
    
    User->>SumoEnv: reset()
    SumoEnv->>SUMO: traci.start(sumo_cmd)
    SUMO-->>SumoEnv: Connection established
    
    SumoEnv->>SumoEnv: Get traffic light IDs
    loop For each traffic light
        SumoEnv->>Crossings: Create Crossing(tls_id)
        Crossings->>SUMO: Query initial state
    end
    
    SumoEnv->>Runners: reset()
    Runners->>Crossings: Get initial metrics
    Crossings-->>Runners: Phase, lane counts, etc.
    Runners-->>SumoEnv: Initial observation
    
    SumoEnv-->>User: obs, info
```

**Diagram: WJ3 Environment Initialization**

Sources: [smartcross/envs/sumo_env.py]()

### Step Execution

Each environment step in WJ3 executes the following sequence:

1. **Action Processing**: Convert agent action to signal phase changes
2. **Yellow Phase**: Execute yellow signal for `yellow_duration` steps
3. **Green Phase**: Execute green signal for `green_duration` steps
4. **State Update**: Query SUMO for latest vehicle data
5. **Observation Collection**: Gather metrics from all crossings
6. **Reward Calculation**: Compute reward based on traffic metrics

```mermaid
graph TD
    Start["step(action)"] --> ActionRunner["ActionRunner.get(action)"]
    ActionRunner --> ProcessAction["Process with last_action<br/>Add yellow phase"]
    ProcessAction --> YellowPhase["Set yellow phases<br/>simulationStep() × yellow_duration"]
    YellowPhase --> GreenPhase["Set green phases<br/>simulationStep() × green_duration"]
    
    GreenPhase --> UpdateCrossings["For each Crossing:<br/>update_timestep()"]
    UpdateCrossings --> QuerySUMO["Query vehicle data via traci"]
    
    QuerySUMO --> GetObs["ObsRunner.get()"]
    GetObs --> CollectMetrics["Collect from Crossings:<br/>phase, lane_count, etc."]
    
    CollectMetrics --> GetReward["RewardRunner.get()"]
    GetReward --> CalcReward["Calculate from Crossings:<br/>queue_len, wait_time, etc."]
    
    CalcReward --> CheckDone["Check if episode done<br/>timestep >= max_episode_steps"]
    CheckDone --> Return["Return obs, reward, done, info"]
    
    style Start fill:#e8f4f8
    style Return fill:#e8f4f8
```

**Diagram: WJ3 Step Execution Flow**

Sources: [smartcross/envs/sumo_env.py]()

## Agent Configuration Modes

### Single-Agent Mode

In single-agent mode ([smartcross/envs/sumo_wj3_default_config.yaml]()), one centralized agent controls all three traffic signals simultaneously.

**Characteristics:**
- **Observation space**: Concatenated observations from all 3 crossings
- **Action space**: Joint action space (3 discrete actions, one per crossing)
- **State representation**: Global view of entire network
- **Policy**: One shared policy for all crossings

**Observation Structure:**
```python
# For obs_type='lane_vehicle_num', each crossing contributes:
# - Current phase (one-hot encoded)
# - Vehicle count per lane
# Total observation dimension: sum across all 3 crossings
```

**Action Structure:**
```python
# Multi-discrete action space
# action = [phase_for_crossing1, phase_for_crossing2, phase_for_crossing3]
# Each crossing typically has 4-8 possible phases
```

### Multi-Agent Mode

In multi-agent mode ([smartcross/envs/sumo_wj3_multi_agent_config.yaml]()), each traffic signal is controlled by an independent agent.

**Characteristics:**
- **Observation space**: Per-crossing local observations
- **Action space**: Per-crossing discrete actions
- **State representation**: Local view (own crossing + neighbors)
- **Policy**: Separate policy per agent (or shared with local obs)

**Agent Communication:**
Agents can optionally observe neighboring crossing states depending on the observation configuration. This enables implicit coordination through state-based communication.

```mermaid
graph LR
    subgraph "Single-Agent Mode"
        SA_Obs["Global Observation<br/>All 3 crossings"]
        SA_Policy["Single Policy"]
        SA_Action["Joint Action<br/>[a1, a2, a3]"]
        
        SA_Obs --> SA_Policy
        SA_Policy --> SA_Action
    end
    
    subgraph "Multi-Agent Mode"
        MA_Obs1["Local Obs 1<br/>Crossing 1"]
        MA_Obs2["Local Obs 2<br/>Crossing 2"]
        MA_Obs3["Local Obs 3<br/>Crossing 3"]
        
        MA_Policy1["Policy 1"]
        MA_Policy2["Policy 2"]
        MA_Policy3["Policy 3"]
        
        MA_Action1["Action 1"]
        MA_Action2["Action 2"]
        MA_Action3["Action 3"]
        
        MA_Obs1 --> MA_Policy1
        MA_Obs2 --> MA_Policy2
        MA_Obs3 --> MA_Policy3
        
        MA_Policy1 --> MA_Action1
        MA_Policy2 --> MA_Action2
        MA_Policy3 --> MA_Action3
        
        MA_Obs1 -.neighbor info.-> MA_Policy2
        MA_Obs2 -.neighbor info.-> MA_Policy1
        MA_Obs2 -.neighbor info.-> MA_Policy3
        MA_Obs3 -.neighbor info.-> MA_Policy2
    end
    
    style SA_Policy fill:#e8f4f8
    style MA_Policy1 fill:#e8f8e8
    style MA_Policy2 fill:#e8f8e8
    style MA_Policy3 fill:#e8f8e8
```

**Diagram: Single-Agent vs Multi-Agent Control Modes**

Sources: [README.md:134-135](), [docs/source/envs/wj3_env.rst:26-27]()

## Integration with DI-smartcross Components

The WJ3 environment integrates with the broader DI-smartcross system through standardized interfaces:

```mermaid
graph TB
    subgraph "Entry Point Layer"
        Train["sumo_train<br/>entry/sumo_train"]
        Eval["sumo_eval<br/>entry/sumo_eval"]
    end
    
    subgraph "Configuration Layer"
        EnvConfig["sumo_wj3_default_config.yaml"]
        PolicyConfig["sumo_wj3_dqn_default_config.py"]
        Compile["compile_config()<br/>smartcross.utils.config_utils"]
    end
    
    subgraph "Environment Layer - WJ3"
        SumoEnv["SumoEnv<br/>smartcross.envs.sumo_env"]
        Crossing["Crossing × 3<br/>smartcross.envs.crossing"]
        ObsRunner["SumoObsRunner<br/>smartcross.envs.obs"]
        ActionRunner["SumoActionRunner<br/>smartcross.envs.action"]
        RewardRunner["SumoRewardRunner<br/>smartcross.envs.reward"]
    end
    
    subgraph "Simulator Layer"
        SUMO["SUMO Simulator<br/>traci connection"]
        NetFiles["sumo_wj3/<br/>*.net.xml, *.rou.xml"]
    end
    
    subgraph "Policy Layer"
        DIEngine["DI-engine Framework"]
        Policy["DQN/PPO/Rainbow"]
        Learner["BaseLearner"]
        Collector["Collector"]
    end
    
    Train --> Compile
    Eval --> Compile
    EnvConfig --> Compile
    PolicyConfig --> Compile
    
    Compile --> SumoEnv
    Compile --> DIEngine
    
    SumoEnv --> Crossing
    SumoEnv --> ObsRunner
    SumoEnv --> ActionRunner
    SumoEnv --> RewardRunner
    
    ObsRunner --> Crossing
    ActionRunner --> Crossing
    RewardRunner --> Crossing
    
    SumoEnv --> SUMO
    SUMO --> NetFiles
    
    DIEngine --> Policy
    Policy --> Learner
    Policy --> Collector
    
    Collector --> SumoEnv
    Learner --> Policy
    
    style SumoEnv fill:#e8f4f8
    style Crossing fill:#e8f4f8
    style SUMO fill:#e8f8e8
```

**Diagram: WJ3 Integration with DI-smartcross System**

Sources: [README.md:69-90](), [smartcross/envs/sumo_env.py]()

## Customization

### Modifying Traffic Flows

To adjust traffic demand patterns in WJ3, modify the route files in [smartcross/envs/sumo_wj3/](). SUMO route files (`.rou.xml`) define:

- Vehicle insertion rates (vehicles per hour)
- Route distributions (origin-destination pairs)
- Vehicle types (car, bus, truck)
- Departure times

**Example route modification:**
```xml
<!-- Increase traffic flow on main arterial -->
<flow id="flow_east_west" from="edge_west" to="edge_east" 
      begin="0" end="3600" vehsPerHour="1500"/>
```

### Changing Signal Timing

The default yellow and green durations can be modified in the configuration file:

```yaml
# In sumo_wj3_default_config.yaml
yellow_duration: 4   # seconds
green_duration: 40   # seconds
```

These parameters affect the granularity of agent control and the responsiveness of the signal system.

### Custom Observation Types

WJ3 supports multiple observation types through the configuration. To use a custom observation, modify the config:

```yaml
obs:
  obs_type: 'phase_lane_vehicle_num'  # Includes phase information
  # or 'lane_vehicle'                  # Full vehicle state
  # or 'lane_vehicle_num'              # Just vehicle counts
```

For implementing entirely new observation types, see [Custom Observations](#7.2).

### Custom Reward Functions

WJ3 supports multiple built-in reward functions. To change the reward function, modify the config:

```yaml
reward:
  reward_type: 'queue_len'    # Minimize queue length (default)
  # or 'wait_time'            # Minimize waiting time
  # or 'delay_time'           # Minimize delay time
  # or 'pressure'             # Minimize pressure (lane imbalance)
```

For implementing custom reward functions, see [Custom Rewards](#7.4).

Sources: [docs/source/envs/wj3_env.rst:26-27]()

## Performance Considerations

### Episode Duration

The default episode length is 3600 simulation seconds (1 hour), which is controlled by:

```yaml
max_episode_steps: 3600
```

This corresponds to approximately 90 agent steps with default timing (40s green + 4s yellow per step).

### Computational Requirements

The WJ3 environment is computationally lightweight:

- **SUMO simulation**: ~10-20 steps/second on standard CPU
- **Observation processing**: Minimal overhead (simple vehicle counting)
- **Multi-environment parallelization**: Supports 15+ parallel environments for training

### Training Time

Typical training times on WJ3 (single-agent DQN):
- **Environment steps**: 1-2M steps to convergence
- **Wall-clock time**: 2-4 hours on 4-core CPU with 15 parallel environments
- **Evaluation frequency**: Every 10,000 steps (approximately)

The small network size makes WJ3 ideal for rapid prototyping and algorithm development before scaling to larger environments like [Arterial 7](#2.1.3).

Sources: [README.md:62-66]()

## File Structure Summary

The complete file structure for WJ3:

```
smartcross/envs/
├── sumo_wj3_default_config.yaml        # Single-agent configuration
├── sumo_wj3_multi_agent_config.yaml    # Multi-agent configuration
├── sumo_wj3/                           # Network files directory
│   ├── wj3.net.xml                     # Road network definition
│   ├── wj3.rou.xml                     # Traffic flow routes
│   ├── wj3.sumocfg                     # SUMO configuration
│   ├── wj3.add.xml                     # Additional elements
│   └── wj3.det.xml                     # Detector definitions
└── sumo_env.py                         # Environment implementation

entry/
├── sumo_train                          # Training entry point
├── sumo_eval                           # Evaluation entry point
└── config/
    └── sumo_wj3_dqn_default_config.py  # Example DQN policy config
```

Sources: [README.md:101-154](), [docs/source/envs/wj3_env.rst:24-27]()

---

# Page: Arterial 7 Environment

# Arterial 7 Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/envs/rl_arterial7_env.rst](docs/source/envs/rl_arterial7_env.rst)
- [docs/source/envs/wj3_env.rst](docs/source/envs/wj3_env.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Arterial 7 Environment is a synthetic 7-crossing arterial road network implemented in SUMO. This environment is specifically designed for training and evaluating RL policies under **dynamic traffic flow conditions**, distinguishing it from static environments like WJ3 (see [WJ3 Environment](#2.1.2)). It provides a controllable testbed with varying traffic densities and randomly generated flow patterns to assess policy robustness.

For information about the underlying SUMO environment implementation, see [SumoEnv Implementation](#2.1.1). For configuration details, see [Environment Configuration](#5.2).

---

## Network Topology

The Arterial 7 environment consists of a straight arterial road with 7 signalized intersections arranged linearly. Each intersection (crossing) is a 4-way junction with dedicated signal control.

### Physical Characteristics

```mermaid
graph LR
    subgraph "Arterial 7 Network Topology"
        C1["Crossing 1<br/>(4 directions)"]
        C2["Crossing 2<br/>(4 directions)"]
        C3["Crossing 3<br/>(4 directions)"]
        C4["Crossing 4<br/>(4 directions)"]
        C5["Crossing 5<br/>(4 directions)"]
        C6["Crossing 6<br/>(4 directions)"]
        C7["Crossing 7<br/>(4 directions)"]
        
        C1 ---|"arterial road"| C2
        C2 ---|"arterial road"| C3
        C3 ---|"arterial road"| C4
        C4 ---|"arterial road"| C5
        C5 ---|"arterial road"| C6
        C6 ---|"arterial road"| C7
    end
```

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

### Lane Configuration

Each crossing features:
- **4 directional approaches** (North, South, East, West)
- **3-5 lanes per approach** depending on the direction and traffic demand
- **Flared lanes** that widen near the intersection to increase throughput
- **Turn pockets** for dedicated left/right turn movements

The flaring design is typical of arterial roads where lane width increases near intersections to accommodate higher vehicle accumulation and turning movements.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:4-9]()

---

## Dynamic Traffic Flow System

The key distinguishing feature of the Arterial 7 environment is its **dynamic traffic flow** capability, which enables training under varying and unpredictable traffic conditions.

### Flow Density Levels

The environment supports multiple traffic density configurations:

| Density Level | Vehicles/Hour | Traffic Condition |
|--------------|---------------|-------------------|
| 900          | 900           | Light traffic     |
| 1100         | 1100          | Moderate traffic (default) |
| 1300         | 1300          | Heavy traffic     |
| 1500         | 1500          | Congested traffic |
| 1700         | 1700          | Very congested    |
| 2000         | 2000          | Near-capacity     |

**Sources:** [docs/source/envs/rl_arterial7_env.rst:7-8](), [docs/source/envs/rl_arterial7_env.rst:23]()

### Dynamic Flow Configuration

```mermaid
graph TB
    subgraph "Dynamic Flow System"
        Config["sumo_arterial7_default_config.yaml"]
        DynamicFlag["dynamic_flow: true"]
        RouteDir["smartcross/envs/sumo_arterial_7roads/route/"]
        FlowFiles["200+ flow files per density"]
        
        Config --> DynamicFlag
        DynamicFlag --> RouteDir
        RouteDir --> FlowFiles
        
        FlowFiles --> RandomSelection["Random Flow Selection<br/>[900-2000] veh/hr"]
        RandomSelection --> Episode["Episode Execution"]
    end
    
    subgraph "Static Flow Mode (Default)"
        ConfigStatic["sumo_arterial7_default_config.yaml"]
        StaticFlag["dynamic_flow: false"]
        DefaultFlow["Fixed 1100 veh/hr"]
        
        ConfigStatic --> StaticFlag
        StaticFlag --> DefaultFlow
        DefaultFlow --> EpisodeStatic["Episode Execution"]
    end
```

**Sources:** [docs/source/envs/rl_arterial7_env.rst:20-26]()

### Enabling Dynamic Flow

To enable dynamic traffic flows:

1. **Obtain flow files**: Place additional traffic flow route files in `smartcross/envs/sumo_arterial_7roads/route/`
2. **Set configuration**: In the environment config file, set `dynamic_flow: true`
3. **Flow range**: The system randomly selects flow densities between 900 and 2000 vehicles/hour per episode

**Default behavior** (without dynamic flow enabled):
- Fixed density: **1100 vehicles/hour**
- Single flow file used for all episodes
- Deterministic traffic patterns

**Sources:** [docs/source/envs/rl_arterial7_env.rst:20-26]()

---

## Configuration Files

The Arterial 7 environment provides two main configuration files:

### Configuration File Locations

```mermaid
graph TB
    subgraph "Configuration Files"
        DefaultCfg["sumo_arterial7_default_config.yaml<br/>(Single-Agent Mode)"]
        MultiCfg["sumo_arterial7_multi_agent_config.yaml<br/>(Multi-Agent Mode)"]
    end
    
    subgraph "SUMO Resources"
        NetFile["sumo_arterial_7roads/*.net.xml"]
        RouteFiles["sumo_arterial_7roads/route/*.rou.xml"]
        AddFiles["sumo_arterial_7roads/*.add.xml"]
    end
    
    DefaultCfg --> NetFile
    DefaultCfg --> RouteFiles
    DefaultCfg --> AddFiles
    
    MultiCfg --> NetFile
    MultiCfg --> RouteFiles
    MultiCfg --> AddFiles
```

**Sources:** [README.md:131-135](), [docs/source/envs/rl_arterial7_env.rst:19-26]()

### sumo_arterial7_default_config.yaml

Primary configuration file located at `smartcross/envs/sumo_arterial7_default_config.yaml`. This file defines:
- **Network file**: Path to SUMO `.net.xml` defining road topology
- **Route file**: Traffic flow generation parameters
- **Observation space**: Lane-based state representations
- **Action space**: Signal phase control options
- **Reward function**: Performance metrics (queue length, waiting time, etc.)
- **Episode parameters**: Duration, yellow phase timing, step size
- **Dynamic flow settings**: Enable/disable dynamic traffic

**Sources:** [README.md:74](), [docs/source/envs/rl_arterial7_env.rst:25-26]()

### sumo_arterial7_multi_agent_config.yaml

Configuration for multi-agent mode located at `smartcross/envs/sumo_arterial7_multi_agent_config.yaml`. Each of the 7 crossings is controlled by an independent agent with:
- **Agent-specific observations**: Local state information per crossing
- **Decentralized control**: Each agent selects actions independently
- **Agent IDs**: Crossings identified as agents 0-6

See [Multi-Agent Configuration](#5.4) for details on converting between single-agent and multi-agent modes.

**Sources:** [README.md:132](), [README.md:29]()

---

## Directory Structure

The Arterial 7 environment files are organized as follows:

```
smartcross/envs/sumo_arterial_7roads/
├── *.net.xml           # SUMO network definition (road topology)
├── *.rou.xml           # Default route/flow file (1100 veh/hr)
├── *.add.xml           # Additional SUMO elements (detectors, etc.)
├── *.sumocfg           # SUMO simulator configuration
└── route/              # Directory for additional flow files
    ├── flow_900_01.rou.xml
    ├── flow_900_02.rou.xml
    ├── ...
    ├── flow_2000_199.rou.xml
    └── flow_2000_200.rou.xml
```

The `route/` subdirectory contains approximately 200 flow files per density level, enabling diverse traffic scenarios when dynamic flow is enabled.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:19-23](), [README.md:140]()

---

## Environment Lifecycle

The Arterial 7 environment follows the standard SUMO environment lifecycle with dynamic flow extensions:

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant SumoEnv as "SumoEnv"
    participant Config as "arterial7_config.yaml"
    participant FlowSelector as "Dynamic Flow Selector"
    participant SUMO as "SUMO Simulator"
    participant Crossings as "7 Crossing Objects"
    
    Script->>SumoEnv: Create environment
    SumoEnv->>Config: Load configuration
    
    alt Dynamic Flow Enabled
        Config->>FlowSelector: dynamic_flow=true
        FlowSelector->>FlowSelector: Random select flow [900-2000]
        FlowSelector->>SUMO: Set selected flow file
    else Static Flow (Default)
        Config->>SUMO: Use default 1100 flow
    end
    
    Script->>SumoEnv: reset()
    SumoEnv->>SUMO: Start simulation
    SumoEnv->>Crossings: Initialize 7 crossings
    Crossings-->>SumoEnv: Initial observations
    SumoEnv-->>Script: obs (7 crossing states)
    
    loop Training Episode
        Script->>SumoEnv: step(actions)
        SumoEnv->>SUMO: Execute signal changes
        SumoEnv->>SUMO: Simulate N steps
        SumoEnv->>Crossings: Update metrics
        Crossings-->>SumoEnv: New observations + rewards
        SumoEnv-->>Script: obs, reward, done, info
    end
    
    Script->>SumoEnv: close()
    SumoEnv->>SUMO: Terminate simulation
```

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

---

## Training with Arterial 7

### Single-Agent Training

Example command to train a DQN policy on the Arterial 7 environment:

```bash
sumo_train -e smartcross/envs/sumo_arterial7_default_config.yaml \
           -d entry/config/sumo_arterial7_dqn_default_config.py
```

The single-agent approach treats all 7 crossings as controlled by a centralized policy that receives global observations and outputs actions for all intersections.

**Sources:** [README.md:73-75]()

### Multi-Agent Training

Example command for multi-agent training where each crossing has an independent agent:

```bash
sumo_train -e smartcross/envs/sumo_arterial7_multi_agent_config.yaml \
           -d entry/config/sumo_arterial7_dqn_multi_agent_config.py
```

In multi-agent mode, the system spawns 7 independent agents, each controlling one crossing with local observations and decentralized decision-making.

**Sources:** [README.md:132](), [README.md:29]()

### Evaluation

Evaluate trained policies or baselines:

```bash
# Evaluate random policy
sumo_eval -p random -e smartcross/envs/sumo_arterial7_default_config.yaml

# Evaluate fixed-time policy
sumo_eval -p fix -e smartcross/envs/sumo_arterial7_default_config.yaml

# Evaluate trained RL policy
sumo_eval -e smartcross/envs/sumo_arterial7_default_config.yaml \
          -d entry/config/sumo_arterial7_eval_config.py \
          --checkpoint path/to/checkpoint.pth
```

**Sources:** [README.md:88-90](), [README.md:83-96]()

---

## Observation, Action, and Reward Spaces

The Arterial 7 environment inherits the modular observation/action/reward system from `SumoEnv`. Each crossing provides:

### Observation Space

Typical observations per crossing include:
- **Current phase**: Active signal phase (encoded)
- **Lane vehicle counts**: Number of vehicles per incoming lane
- **Lane queue lengths**: Queued vehicles per lane
- **Lane waiting times**: Average waiting time per lane
- **Lane speeds**: Average speed per lane

See [Observation System](#2.4) for customization options.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

### Action Space

Each crossing supports multi-discrete action space:
- **Phase selection**: Choose next signal phase
- **Automatic yellow phases**: System inserts yellow transition phases
- **Phase duration**: Configurable green/yellow durations

See [Action System](#2.5) for details on action processing and yellow phase transitions.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

### Reward Function

Configurable reward metrics include:
- **Queue length**: Minimize total queued vehicles
- **Waiting time**: Minimize average waiting time
- **Delay time**: Minimize cumulative delay
- **Pressure**: Minimize lane pressure differences
- **Throughput**: Maximize vehicles processed

See [Reward System](#2.6) for available reward functions and their implementations.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

---

## Comparison: Arterial 7 vs WJ3

| Feature | Arterial 7 | WJ3 |
|---------|-----------|-----|
| **Network Type** | Synthetic arterial | Real-world (Beijing) |
| **Number of Crossings** | 7 | 3 |
| **Topology** | Linear arterial | Extracted road segment |
| **Traffic Flows** | Dynamic (900-2000) or Static (1100) | Static only |
| **Flow Files** | 200+ per density level | Single flow file |
| **Primary Purpose** | Dynamic flow robustness testing | Real-world validation |
| **Complexity** | Higher (more crossings) | Lower (fewer crossings) |
| **Lane Configuration** | Standardized 3-5 lanes | Variable real-world layout |

The Arterial 7 environment is better suited for:
- Testing policy robustness to traffic variability
- Scaling to more intersections
- Controlled experimental conditions

The WJ3 environment (see [WJ3 Environment](#2.1.2)) is better suited for:
- Real-world applicability validation
- Smaller-scale quick experiments
- Realistic road geometry testing

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26](), [docs/source/envs/wj3_env.rst:1-27]()

---

## Key Implementation Details

### Crossing Management

Each of the 7 crossings is represented by a `Crossing` object (see [Crossing Management](#2.3)) that maintains:
- **Signal state**: Current phase and timing
- **Vehicle metrics**: Counts, queues, waiting times per lane
- **Phase transitions**: Legal phase change sequences

**Sources:** [docs/source/envs/rl_arterial7_env.rst:4-9]()

### Environment Integration

```mermaid
graph TB
    subgraph "Arterial 7 Environment Stack"
        Config["sumo_arterial7_default_config.yaml"]
        SumoEnv["SumoEnv Class<br/>(smartcross/envs/sumo_env.py)"]
        
        subgraph "Component Runners"
            ObsRunner["SumoObsRunner"]
            ActionRunner["SumoActionRunner"]
            RewardRunner["SumoRewardRunner"]
        end
        
        subgraph "SUMO Interface"
            TraCI["TraCI Connection"]
            SUMO["SUMO Process"]
            NetFile[".net.xml"]
            RouteFile[".rou.xml"]
        end
        
        subgraph "Crossing Layer"
            C1["Crossing 1"]
            C2["Crossing 2"]
            C3["Crossing 3"]
            C4["Crossing 4"]
            C5["Crossing 5"]
            C6["Crossing 6"]
            C7["Crossing 7"]
        end
    end
    
    Config --> SumoEnv
    SumoEnv --> ObsRunner
    SumoEnv --> ActionRunner
    SumoEnv --> RewardRunner
    
    SumoEnv --> TraCI
    TraCI --> SUMO
    SUMO --> NetFile
    SUMO --> RouteFile
    
    ObsRunner --> C1
    ObsRunner --> C2
    ObsRunner --> C3
    ObsRunner --> C4
    ObsRunner --> C5
    ObsRunner --> C6
    ObsRunner --> C7
    
    ActionRunner --> C1
    ActionRunner --> C2
    ActionRunner --> C3
    ActionRunner --> C4
    ActionRunner --> C5
    ActionRunner --> C6
    ActionRunner --> C7
    
    RewardRunner --> C1
    RewardRunner --> C2
    RewardRunner --> C3
    RewardRunner --> C4
    RewardRunner --> C5
    RewardRunner --> C6
    RewardRunner --> C7
```

**Sources:** [README.md:125-142]()

### Dynamic Flow Implementation

The dynamic flow feature likely operates through:
1. **Configuration parsing**: Reading `dynamic_flow` flag from YAML config
2. **Flow file enumeration**: Scanning `route/` directory for available flow files
3. **Random selection**: Choosing a flow file based on episode seed
4. **SUMO configuration**: Updating SUMO's route file parameter before simulation start

The exact implementation resides in the `SumoEnv` class initialization and reset logic (see [SumoEnv Implementation](#2.1.1)).

**Sources:** [docs/source/envs/rl_arterial7_env.rst:20-26]()

---

## Use Cases

The Arterial 7 environment is particularly suited for:

1. **Robustness Testing**: Evaluate how policies perform under varying traffic conditions without retraining
2. **Generalization Studies**: Train on diverse flows to improve policy generalization
3. **Scalability Analysis**: Test coordination strategies across more intersections than WJ3
4. **Arterial Network Research**: Study corridor-specific signal control problems
5. **Benchmarking**: Standardized testbed with controlled variability for comparing algorithms

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-9](), [README.md:27-32]()

---

## Summary

The Arterial 7 Environment provides a controllable, synthetic 7-crossing arterial network with unique **dynamic traffic flow** capabilities. It is designed specifically for training robust RL policies that can handle traffic variability, making it an essential testbed for real-world deployment readiness. The environment supports both single-agent centralized control and multi-agent decentralized control paradigms.

**Configuration Files:**
- `smartcross/envs/sumo_arterial7_default_config.yaml` (single-agent)
- `smartcross/envs/sumo_arterial7_multi_agent_config.yaml` (multi-agent)

**Network Files:**
- `smartcross/envs/sumo_arterial_7roads/` (SUMO network and route files)

For implementation details, see [SumoEnv Implementation](#2.1.1). For configuration guidance, see [Environment Configuration](#5.2).

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26](), [README.md:131-135]()

---

# Page: CityFlow Environments

# CityFlow Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)
- [smartcross/envs/tests/test_cityflow_env.py](smartcross/envs/tests/test_cityflow_env.py)
- [smartcross/policy/tests/test_policy.py](smartcross/policy/tests/test_policy.py)

</details>



This page documents the CityFlow-based traffic signal control environments in DI-smartcross. CityFlow is a multi-agent traffic simulation engine that provides microscopic traffic simulation with efficient computation.

For SUMO-based environments, see [SUMO Environments](#2.1). For implementation details of the `CityflowEnv` class, see [CityflowEnv Implementation](#2.2.1). For the Grid 2×3 scenario configuration, see [Grid Environment](#2.2.2).

---

## Overview

The CityFlow environment integration provides a standardized RL interface to the CityFlow traffic simulator. Unlike SUMO environments which use modular Runner components for observations, actions, and rewards, CityFlow environments implement all functionality directly within the `CityflowEnv` class with a pressure-based reward calculation.

**Key Characteristics:**
- **Simulator**: CityFlow engine accessed via `cityflow.Engine`
- **Configuration**: JSON-based configuration files (roadnet + flow)
- **Action Space**: `gym.spaces.MultiDiscrete` - one action per traffic light
- **Observation Space**: `gym.spaces.Box` - concatenated features from all crossings
- **Reward**: Pressure calculation (incoming waiting vehicles - outgoing waiting vehicles)

Sources: [smartcross/envs/cityflow_env.py:1-255](), [docs/source/rl_environments.rst:77-118]()

---

## CityflowEnv Architecture

The following diagram shows how `CityflowEnv` integrates with CityFlow simulator and DI-engine:

```mermaid
graph TB
    subgraph "DI-engine Framework"
        BaseEnv["BaseEnv<br/>(DI-engine interface)"]
        EnvManager["Environment Manager<br/>(subprocess/base)"]
    end
    
    subgraph "CityflowEnv Class"
        CityflowEnv["CityflowEnv<br/>smartcross/envs/cityflow_env.py"]
        ParseConfig["_parse_config_file()<br/>lines 49-99"]
        InitInfo["_init_info()<br/>lines 100-118"]
        GetObs["_get_obs()<br/>lines 120-144"]
        GetReward["_get_reward()<br/>lines 146-160"]
        Simulate["_simulate(action)<br/>lines 162-201"]
    end
    
    subgraph "CityFlow Simulator"
        Engine["cityflow.Engine"]
        RoadnetFile["roadnet.json<br/>(topology)"]
        FlowFile["flow.json<br/>(traffic)"]
        ConfigFile["config.json<br/>(parameters)"]
    end
    
    subgraph "Internal State"
        CrossingInRoads["_crossing_in_roads<br/>(incoming roads)"]
        CrossingOutRoads["_crossing_out_roads<br/>(outgoing roads)"]
        CrossingPhases["_crossing_phases<br/>(G/Y/R phases)"]
        CurrentPhases["_current_phases<br/>(active phases)"]
        RoadLanes["_road_lanes<br/>(lane mapping)"]
    end
    
    BaseEnv --> CityflowEnv
    EnvManager --> CityflowEnv
    
    CityflowEnv --> ParseConfig
    CityflowEnv --> InitInfo
    CityflowEnv --> GetObs
    CityflowEnv --> GetReward
    CityflowEnv --> Simulate
    
    ParseConfig --> ConfigFile
    ConfigFile --> RoadnetFile
    ConfigFile --> FlowFile
    ParseConfig --> Engine
    
    ParseConfig --> CrossingInRoads
    ParseConfig --> CrossingOutRoads
    ParseConfig --> CrossingPhases
    ParseConfig --> RoadLanes
    
    InitInfo --> CrossingPhases
    InitInfo --> CrossingInRoads
    InitInfo --> RoadLanes
    
    GetObs --> CurrentPhases
    GetObs --> RoadLanes
    GetObs --> Engine
    
    GetReward --> CrossingInRoads
    GetReward --> CrossingOutRoads
    GetReward --> Engine
    
    Simulate --> CurrentPhases
    Simulate --> CrossingPhases
    Simulate --> Engine
```

**Key Components:**
- **`CityflowEnv`**: Registered as `'cityflow_env'` in `ENV_REGISTRY` [smartcross/envs/cityflow_env.py:33]()
- **Configuration Parsing**: Extracts crossing topology and phase definitions from JSON files
- **Internal State**: Maintains mappings for roads, lanes, phases, and current signal states
- **Simulator Interface**: Uses `cityflow.Engine` for vehicle-level simulation

Sources: [smartcross/envs/cityflow_env.py:33-48](), [smartcross/envs/cityflow_env.py:49-99]()

---

## Configuration System

CityFlow environments use a two-level configuration structure:

```mermaid
graph LR
    subgraph "DI-engine Config"
        DIConfig["main_config dict<br/>Python file"]
        EnvConfig["env section"]
        PolicyConfig["policy section"]
    end
    
    subgraph "CityFlow Config"
        CFConfig["config.json<br/>CityFlow parameters"]
        RoadnetJSON["roadnet.json<br/>intersection topology"]
        FlowJSON["flow.json<br/>traffic demand"]
    end
    
    subgraph "Parsed Data"
        CrossingData["_crossing_in_roads<br/>_crossing_out_roads<br/>_crossing_phases"]
        LaneData["_road_lanes<br/>(road → lanes)"]
        PhaseData["G phases: availableRoadLinks > 4<br/>Y phases: availableRoadLinks == 4<br/>R phases: availableRoadLinks == 0"]
    end
    
    DIConfig --> EnvConfig
    DIConfig --> PolicyConfig
    
    EnvConfig -->|"config_path"| CFConfig
    EnvConfig -->|"obs_type<br/>max_episode_duration<br/>green_duration<br/>yellow_duration"| CityflowEnv
    
    CFConfig -->|"dir + roadnetFile"| RoadnetJSON
    CFConfig -->|"dir + flowFile"| FlowJSON
    CFConfig -->|"rlTrafficLight"| CityflowEnv
    
    RoadnetJSON -->|"_parse_config_file()"| CrossingData
    RoadnetJSON -->|"_parse_config_file()"| LaneData
    RoadnetJSON -->|"_parse_config_file()"| PhaseData
```

### DI-engine Configuration

The main configuration dict contains environment-specific settings:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `config_path` | `str` | Path to CityFlow JSON config | Required |
| `obs_type` | `List[str]` | Observation components | `['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']` |
| `max_episode_duration` | `int` | Maximum simulation steps | `1000` |
| `green_duration` | `int` | Green phase duration (steps) | `30` |
| `yellow_duration` | `int` | Yellow phase duration (steps) | `5` |
| `red_duration` | `int` | Red phase duration (steps) | `0` |
| `from_discrete` | `bool` | Convert from discrete to multi-discrete | `False` |

Sources: [smartcross/envs/cityflow_env.py:36-46](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:5-23]()

### CityFlow Configuration Files

**config.json** structure:
```json
{
  "dir": "path/to/scenario/",
  "roadnetFile": "roadnet.json",
  "flowFile": "flow.json",
  "rlTrafficLight": true,
  "interval": 1.0
}
```

**roadnet.json** defines intersection topology:
- `intersections`: Array of crossing definitions with roads and traffic light phases
- `roads`: Road network structure with lane information
- Phase definitions via `trafficLight.lightphases`

Sources: [smartcross/envs/cityflow_env.py:49-99]()

### Configuration Parsing Logic

The `_parse_config_file()` method [smartcross/envs/cityflow_env.py:49-99]() performs the following:

1. **Load CityFlow Config**: Read `config_path` JSON file
2. **Check RL Mode**: Set `_no_actions` flag based on `rlTrafficLight`
3. **Parse Roadnet**: Load roadnet file from `dir + roadnetFile`
4. **Extract Crossing Data**:
   - Identify incoming roads (road source ≠ crossing coordinates)
   - Identify outgoing roads (road source = crossing coordinates)
   - Classify phases based on `availableRoadLinks` count:
     - Green (G): `> 4` links
     - Yellow (Y): `== 4` links  
     - Red (R): `== 0` links
5. **Build Lane Mappings**: Map roads to their constituent lanes

Sources: [smartcross/envs/cityflow_env.py:49-99]()

---

## Observation System

The observation system aggregates state information from all traffic lights into a single flattened vector.

```mermaid
graph TB
    subgraph "Observation Components"
        Phase["phase<br/>One-hot current phase"]
        LaneVehicle["lane_vehicle_num<br/>Vehicle count per lane"]
        LaneWaiting["lane_waiting_vehicle_num<br/>Waiting vehicle count"]
    end
    
    subgraph "Data Sources"
        CurrentPhase["_current_phases dict<br/>crossing → phase_id"]
        Engine1["engine.get_lane_vehicle_count()<br/>lane → count"]
        Engine2["engine.get_lane_waiting_vehicle_count()<br/>lane → count"]
    end
    
    subgraph "Processing"
        GetObs["_get_obs()<br/>lines 120-144"]
        PerCrossing["obs dict<br/>crossing → feature_list"]
        Squeeze["squeeze_obs()<br/>flatten to vector"]
    end
    
    subgraph "Output"
        ObsVector["np.array<br/>shape: (obs_len,)"]
        ObsSpace["observation_space<br/>Box(0, 100, shape=(obs_len,))"]
    end
    
    Phase --> GetObs
    LaneVehicle --> GetObs
    LaneWaiting --> GetObs
    
    CurrentPhase --> Phase
    Engine1 --> LaneVehicle
    Engine2 --> LaneWaiting
    
    GetObs --> PerCrossing
    PerCrossing --> Squeeze
    Squeeze --> ObsVector
    
    ObsSpace -.defines.-> ObsVector
```

### Observation Types

The `obs_type` list parameter controls which features are included:

**1. Phase (`'phase'`)** [smartcross/envs/cityflow_env.py:122-127]():
- One-hot encoding of current green phase for each crossing
- Length = number of green phases for that crossing
- Example: `[0, 1, 0, 0]` for phase 1 active

**2. Lane Vehicle Number (`'lane_vehicle_num'`)** [smartcross/envs/cityflow_env.py:128-135]():
- Total vehicle count in each incoming lane
- Retrieved via `engine.get_lane_vehicle_count()`
- Includes all vehicles regardless of speed

**3. Lane Waiting Vehicle Number (`'lane_waiting_vehicle_num'`)** [smartcross/envs/cityflow_env.py:136-143]():
- Waiting vehicle count in each incoming lane
- Retrieved via `engine.get_lane_waiting_vehicle_count()`
- Only includes stopped or slow-moving vehicles

### Observation Space Calculation

The `_init_info()` method [smartcross/envs/cityflow_env.py:100-118]() calculates observation space dimensions:

```python
obs_len = 0
if 'phase' in obs_type:
    obs_len += sum(len(phases['G']) for phases in _crossing_phases.values())
if 'lane_vehicle_num' in obs_type:
    obs_len += sum(len(_road_lanes[r]) for roads in _crossing_in_roads.values() for r in roads)
if 'lane_waiting_vehicle_num' in obs_type:
    obs_len += sum(len(_road_lanes[r]) for roads in _crossing_in_roads.values() for r in roads)
```

The final observation space is `gym.spaces.Box(low=0, high=100, shape=(obs_len,), dtype=np.float32)`.

Sources: [smartcross/envs/cityflow_env.py:100-118](), [smartcross/envs/cityflow_env.py:120-144]()

---

## Action System

CityFlow environments use a multi-discrete action space where each traffic light independently selects its target green phase.

```mermaid
graph LR
    subgraph "Action Input"
        AgentAction["Agent output<br/>MultiDiscrete"]
        DiscreteConv["d2md() conversion<br/>lines 23-30"]
    end
    
    subgraph "Action Processing"
        Simulate["_simulate(action)<br/>lines 162-201"]
        CheckChange["Compare to<br/>_current_phases"]
        PhaseTransition["Phase transition logic"]
    end
    
    subgraph "Phase Application"
        UnchangedPath["No change:<br/>Set green phase<br/>simulate green_duration"]
        ChangedPath["Phase change:<br/>1. Set red (red_duration)<br/>2. Set yellow (yellow_duration)<br/>3. Set green (green_duration)"]
    end
    
    subgraph "Simulator Execution"
        SetPhase["engine.set_tl_phase()"]
        NextStep["engine.next_step() × duration"]
        UpdateDuration["_total_duration += steps"]
    end
    
    AgentAction -->|"from_discrete=True"| DiscreteConv
    DiscreteConv --> Simulate
    AgentAction -->|"from_discrete=False"| Simulate
    
    Simulate --> CheckChange
    CheckChange -->|"same phase"| UnchangedPath
    CheckChange -->|"different phase"| ChangedPath
    
    UnchangedPath --> SetPhase
    ChangedPath --> SetPhase
    
    SetPhase --> NextStep
    NextStep --> UpdateDuration
```

### Action Space Definition

The action space is `gym.spaces.MultiDiscrete(act_shape)` where `act_shape[i]` equals the number of green phases for crossing `i` [smartcross/envs/cityflow_env.py:114-117]().

Example for 6 crossings with 4 green phases each: `MultiDiscrete([4, 4, 4, 4, 4, 4])`

### Discrete to Multi-Discrete Conversion

For compatibility with discrete action algorithms, the `from_discrete` flag enables conversion:

**`d2md(d_action)` function** [smartcross/envs/cityflow_env.py:23-30]():
- Converts single discrete action to multi-discrete array
- Uses base-4 decomposition (assumes 4 phases per crossing)
- Example: `170 → [2, 2, 2, 2]` for 4 crossings

**`md2d(md_action)` function** [smartcross/envs/cityflow_env.py:15-20]():
- Inverse operation: multi-discrete to discrete
- Formula: `result = sum(md_action[i] * 4^(n-i-1))`

Sources: [smartcross/envs/cityflow_env.py:15-30](), [smartcross/envs/cityflow_env.py:216-219]()

### Phase Transition Logic

The `_simulate(action)` method [smartcross/envs/cityflow_env.py:162-201]() handles phase transitions:

**No Action Mode** (`_no_actions=True`):
- Skip all phase changes
- Simulate for `red_duration + yellow_duration + green_duration` steps

**Phase Unchanged**:
- Directly set green phase
- Simulate for full duration (red + yellow + green)

**Phase Changed**:
1. **Red Phase** (if `red_duration > 0`): Set red phase, simulate `red_duration` steps
2. **Yellow Phase** (if `yellow_duration > 0`): Set yellow phase for previous phase, simulate `yellow_duration` steps
3. **Green Phase**: Set new green phase, simulate `green_duration` steps

The yellow phase uses the **previous phase index** (`cur_act`) to provide proper transition: `yellow_phase = _crossing_phases[cross]['Y'][cur_act]` [smartcross/envs/cityflow_env.py:190]().

Sources: [smartcross/envs/cityflow_env.py:162-201]()

---

## Reward System

CityFlow environments use a **pressure-based reward** that measures the difference between incoming and outgoing traffic congestion.

```mermaid
graph TB
    subgraph "Reward Calculation"
        GetReward["_get_reward()<br/>lines 146-160"]
        CrossReward["Per-crossing calculation"]
    end
    
    subgraph "Data Collection"
        WaitingVehicles["engine.get_lane_waiting_vehicle_count()<br/>lane → waiting_count"]
        InRoads["_crossing_in_roads<br/>incoming lanes"]
        OutRoads["_crossing_out_roads<br/>outgoing lanes"]
    end
    
    subgraph "Pressure Formula"
        InSum["Σ waiting vehicles<br/>in incoming lanes"]
        OutSum["Σ waiting vehicles<br/>in outgoing lanes"]
        Pressure["pressure = in_sum - out_sum"]
        NegReward["reward = -pressure"]
    end
    
    subgraph "Output"
        PerCrossing["reward dict<br/>crossing → reward"]
        TotalReward["sum(rewards)<br/>aggregated"]
    end
    
    GetReward --> CrossReward
    CrossReward --> WaitingVehicles
    
    WaitingVehicles --> InSum
    WaitingVehicles --> OutSum
    InRoads --> InSum
    OutRoads --> OutSum
    
    InSum --> Pressure
    OutSum --> Pressure
    Pressure --> NegReward
    
    NegReward --> PerCrossing
    PerCrossing --> TotalReward
```

### Pressure Reward Calculation

For each crossing, the pressure reward is calculated as [smartcross/envs/cityflow_env.py:146-160]():

```
pressure = Σ(waiting vehicles in incoming lanes) - Σ(waiting vehicles in outgoing lanes)
reward = -pressure
```

**Rationale:**
- High pressure (more incoming than outgoing waiting vehicles) → negative reward
- Encourages policies to clear congestion by balancing traffic flow
- Penalizes accumulation of waiting vehicles at the intersection

**Per-Crossing Reward**:
```python
cross_reward = 0
for roads in _crossing_in_roads[cross]:
    cross_reward += sum(waiting_count for lane in roads)
for roads in _crossing_out_roads[cross]:
    cross_reward -= sum(waiting_count for lane in roads)
reward[cross] = -cross_reward
```

**Total Reward**:
The final reward returned by `step()` is the sum across all crossings [smartcross/envs/cityflow_env.py:223-224]():
```python
reward = sum(reward.values())
```

### Reward Space

The reward space is defined as `gym.spaces.Box(low=-float('inf'), high=0, shape=(1,), dtype=np.float32)` [smartcross/envs/cityflow_env.py:118]().

The upper bound of 0 reflects that rewards are always non-positive (penalties), with 0 representing perfect traffic flow.

Sources: [smartcross/envs/cityflow_env.py:146-160](), [smartcross/envs/cityflow_env.py:223-224]()

---

## Episode Lifecycle

The following sequence diagram shows the complete lifecycle of a CityFlow episode:

```mermaid
sequenceDiagram
    participant Agent as RL Agent
    participant Env as CityflowEnv
    participant Engine as cityflow.Engine
    participant Config as Config Files
    
    Note over Agent,Config: Initialization
    Agent->>Env: __init__(cfg)
    Env->>Config: Load config.json
    Env->>Engine: cityflow.Engine(config_path)
    Env->>Config: Parse roadnet.json
    Env->>Env: _parse_config_file()
    Env->>Env: _init_info()
    Env-->>Agent: CityflowEnv instance
    
    Note over Agent,Config: Episode Start
    Agent->>Env: reset()
    Env->>Engine: reset()
    Env->>Env: _total_duration = 0
    Env->>Env: _current_phases = {cross: 0}
    loop For each crossing
        Env->>Engine: set_tl_phase(cross, green_phase_0)
    end
    Env->>Env: _get_obs()
    Env->>Engine: get_lane_vehicle_count()
    Env->>Engine: get_lane_waiting_vehicle_count()
    Env-->>Agent: observation (np.array)
    
    Note over Agent,Config: Training Loop
    loop Until done
        Agent->>Env: step(action)
        
        alt from_discrete == True
            Env->>Env: d2md(action)
        end
        
        Env->>Env: _simulate(action)
        
        loop For each crossing with phase change
            alt red_duration > 0
                Env->>Engine: set_tl_phase(cross, red_phase)
                loop red_duration times
                    Env->>Engine: next_step()
                end
            end
            
            alt yellow_duration > 0
                Env->>Engine: set_tl_phase(cross, yellow_phase)
                loop yellow_duration times
                    Env->>Engine: next_step()
                end
            end
            
            Env->>Engine: set_tl_phase(cross, new_green_phase)
            loop green_duration times
                Env->>Engine: next_step()
            end
        end
        
        Env->>Env: _get_obs()
        Env->>Engine: Query vehicle counts
        
        Env->>Env: _get_reward()
        Env->>Engine: get_lane_waiting_vehicle_count()
        
        Env->>Env: done = (_total_duration > max_episode_duration)
        
        alt done == True
            Env->>Env: info['final_eval_reward'] = _total_reward
            Env->>Env: close()
        end
        
        Env-->>Agent: obs, reward, done, info
    end
```

### Reset Method

The `reset()` method [smartcross/envs/cityflow_env.py:203-214]() initializes the environment:

1. **Reset Simulator**: `_eng.reset()` resets vehicle positions and traffic state
2. **Reset Counters**: `_total_duration = 0`, `_total_reward = 0`
3. **Initialize Phases**: Set all crossings to phase 0 (first green phase)
4. **Apply Initial Phases**: Call `engine.set_tl_phase()` for each crossing
5. **Get Initial Observation**: Call `_get_obs()` and return flattened array

### Step Method

The `step(action)` method [smartcross/envs/cityflow_env.py:216-231]() executes one decision step:

1. **Process Action**: Squeeze array, optionally convert discrete→multi-discrete
2. **Simulate**: Call `_simulate(action)` to execute phase transitions and simulation steps
3. **Collect Observation**: Call `_get_obs()`, flatten to array
4. **Calculate Reward**: Call `_get_reward()`, sum across crossings
5. **Check Termination**: `done = (_total_duration > max_episode_duration)`
6. **Return Timestep**: `BaseEnvTimestep(obs, reward, done, info)`

If episode terminates, `info['final_eval_reward']` contains cumulative reward [smartcross/envs/cityflow_env.py:229]().

Sources: [smartcross/envs/cityflow_env.py:203-231]()

---

## Key Differences from SUMO Environments

| Aspect | CityFlow Environments | SUMO Environments |
|--------|----------------------|-------------------|
| **Architecture** | Monolithic class with internal methods | Modular with Runner components (ObsRunner, ActionRunner, RewardRunner) |
| **Configuration** | JSON files (CityFlow native) | YAML files + SUMO .sumocfg |
| **Reward** | Pressure (fixed implementation) | Configurable (queue_len, wait_time, delay_time, pressure) |
| **Phase Transitions** | Direct G/Y/R phase setting | Action encoding with yellow phase insertion |
| **State Management** | Direct dictionaries (`_current_phases`) | Crossing objects with OOP design |
| **Observation Processing** | Inline in `_get_obs()` | Delegated to `SumoObs` and `SumoObsRunner` |
| **Multi-Agent** | Single-agent only (centralized obs) | Configurable single/multi-agent |

Sources: [smartcross/envs/cityflow_env.py:1-255]()

---

## Usage Example

```python
from easydict import EasyDict
from smartcross.envs import CityflowEnv

# Configuration
cfg = EasyDict({
    'config_path': 'path/to/cityflow_config.json',
    'obs_type': ['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num'],
    'max_episode_duration': 1000,
    'green_duration': 30,
    'yellow_duration': 5,
    'red_duration': 0,
    'from_discrete': False,
})

# Create environment
env = CityflowEnv(cfg)

# Episode execution
obs = env.reset()
done = False
total_reward = 0

while not done:
    action = env.action_space.sample()  # Random policy
    timestep = env.step(action)
    obs = timestep.obs
    reward = timestep.reward
    done = timestep.done
    total_reward += reward

env.close()
print(f"Episode reward: {total_reward}")
```

For training with DI-engine, see [CityFlow Training](#4.3). For PPO configuration example, see [entry/cityflow_config/cityflow_grid_ppo_default_config.py:1-96]().

Sources: [smartcross/envs/tests/test_cityflow_env.py:1-44](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:1-96]()

---

## Summary

The CityFlow environment integration provides:

- **Efficient Simulation**: CityFlow's optimized engine for large-scale scenarios
- **Simple Integration**: Monolithic class design with clear responsibilities
- **Standard RL Interface**: Compatible with DI-engine and gym APIs
- **Pressure-Based Rewards**: Encourages balanced traffic flow
- **Multi-Discrete Actions**: Independent phase selection per traffic light
- **Configurable Observations**: Flexible feature selection (phase, vehicle counts, waiting counts)

For Grid 2×3 scenario details, see [Grid Environment](#2.2.2). For general environment concepts, see [Environments](#2).

Sources: [smartcross/envs/cityflow_env.py:1-255](), [docs/source/rl_environments.rst:77-118]()

---

# Page: CityflowEnv Implementation

# CityflowEnv Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)
- [smartcross/envs/tests/test_cityflow_env.py](smartcross/envs/tests/test_cityflow_env.py)
- [smartcross/policy/tests/test_policy.py](smartcross/policy/tests/test_policy.py)

</details>



This document provides a detailed technical explanation of the `CityflowEnv` class, which wraps the CityFlow traffic simulator to provide a standard reinforcement learning environment interface compatible with DI-engine. This implementation handles configuration parsing, traffic signal phase management, observation collection, reward calculation, and action execution for CityFlow-based traffic control scenarios.

For information about the SUMO-based environment implementation, see [SumoEnv Implementation](#2.1.1). For the specific Grid 2x3 environment configuration, see [Grid Environment](#2.2.2). For general environment concepts, see [Environments](#2).

**Sources:** [smartcross/envs/cityflow_env.py:1-255]()

## Class Overview

The `CityflowEnv` class is registered with DI-engine's `ENV_REGISTRY` as `'cityflow_env'` and implements the `BaseEnv` interface. It manages the complete lifecycle of a CityFlow-based traffic simulation for reinforcement learning, including configuration parsing, state observation, action execution, and reward calculation.

**Class Diagram: CityflowEnv Structure**

```mermaid
classDiagram
    class BaseEnv {
        <<interface>>
        +reset() Any
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed) None
    }
    
    class CityflowEnv {
        -_cfg: Dict
        -_config_path: str
        -_obs_type: List
        -_eng: cityflow.Engine
        -_crossings: List
        -_crossing_in_roads: Dict
        -_crossing_out_roads: Dict
        -_crossing_phases: Dict
        -_current_phases: Dict
        -_road_lanes: Dict
        -_observation_space: gym.spaces.Box
        -_action_space: gym.spaces.MultiDiscrete
        -_reward_space: gym.spaces.Box
        +__init__(cfg)
        +reset() ndarray
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed) None
        -_parse_config_file() None
        -_init_info() None
        -_get_obs() Dict
        -_get_reward() Dict
        -_simulate(action) None
        +observation_space gym.spaces.Space
        +action_space gym.spaces.Space
        +reward_space gym.spaces.Space
    }
    
    class cityflow_Engine {
        +reset() None
        +next_step() None
        +set_tl_phase(id, phase) None
        +get_lane_vehicle_count() Dict
        +get_lane_waiting_vehicle_count() Dict
        +set_random_seed(seed) None
    }
    
    BaseEnv <|-- CityflowEnv
    CityflowEnv --> cityflow_Engine : uses
```

**Sources:** [smartcross/envs/cityflow_env.py:33-255]()

## Initialization and Configuration

The `CityflowEnv` constructor accepts a configuration dictionary containing essential parameters for the simulation environment. Key configuration parameters include:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config_path` | str | Path to CityFlow JSON configuration file |
| `obs_type` | List[str] | Observation components to include |
| `max_episode_duration` | int | Maximum simulation timesteps per episode |
| `green_duration` | int | Duration of green phase in simulation steps |
| `yellow_duration` | int | Duration of yellow transition phase |
| `red_duration` | int | Duration of red clearance phase |
| `from_discrete` | bool | Whether to convert discrete actions to multi-discrete |

During initialization, the environment performs two critical setup operations:

1. **Configuration File Parsing** via `_parse_config_file()`: Extracts network topology and traffic signal phase information
2. **Space Initialization** via `_init_info()`: Configures observation, action, and reward spaces based on the parsed configuration

**Sources:** [smartcross/envs/cityflow_env.py:36-48]()

## Configuration File Parsing

The `_parse_config_file()` method performs a two-level parsing operation to extract the complete traffic network structure:

**Configuration Parsing Flow**

```mermaid
graph TB
    ConfigPath["config_path<br/>(CityFlow config JSON)"]
    MainConfig["Main Config File<br/>file_config"]
    RoadnetFile["roadnetFile<br/>(network topology)"]
    RoadnetConfig["Roadnet Config<br/>roadnet_config"]
    
    InRoads["_crossing_in_roads<br/>(incoming roads per crossing)"]
    OutRoads["_crossing_out_roads<br/>(outgoing roads per crossing)"]
    Phases["_crossing_phases<br/>(G/Y/R phase mappings)"]
    RoadLanes["_road_lanes<br/>(lane IDs per road)"]
    Crossings["_crossings<br/>(list of crossing IDs)"]
    
    ConfigPath --> MainConfig
    MainConfig --> RoadnetFile
    RoadnetFile --> RoadnetConfig
    
    RoadnetConfig --> InRoads
    RoadnetConfig --> OutRoads
    RoadnetConfig --> Phases
    RoadnetConfig --> RoadLanes
    RoadnetConfig --> Crossings
    
    InRoads -.used by.-> GetObs["_get_obs()"]
    OutRoads -.used by.-> GetReward["_get_reward()"]
    Phases -.used by.-> Simulate["_simulate()"]
    RoadLanes -.used by.-> InitInfo["_init_info()"]
    Crossings -.used by.-> All["All methods"]
```

### Key Parsing Operations

1. **Main Configuration**: Reads the CityFlow config file to locate the roadnet file and determine if RL traffic light control is enabled via `rlTrafficLight` flag
2. **Roadnet Parsing**: Extracts intersection (crossing) definitions from the roadnet configuration
3. **Road Classification**: For each non-virtual crossing, classifies roads as incoming or outgoing based on ID numbering patterns
4. **Phase Extraction**: Categorizes traffic light phases into Green (G), Yellow (Y), and Red (R) based on the number of available road links:
   - Green phases: > 4 available road links
   - Yellow phases: exactly 4 available road links  
   - Red phases: 0 available road links
5. **Lane Mapping**: Constructs a mapping from road IDs to their constituent lane IDs

**Sources:** [smartcross/envs/cityflow_env.py:49-99]()

## Space Initialization

The `_init_info()` method constructs the observation, action, and reward spaces based on the parsed configuration and the specified observation types:

**Observation Space Construction**

The observation dimension is calculated by summing the contributions from each observation type:

| Observation Type | Dimension Contribution | Description |
|------------------|------------------------|-------------|
| `'phase'` | Sum of green phases per crossing | One-hot encoding of current phase |
| `'lane_vehicle_num'` | Total incoming lanes across all crossings | Vehicle count per lane |
| `'lane_waiting_vehicle_num'` | Total incoming lanes across all crossings | Waiting vehicle count per lane |

The resulting `_observation_space` is a `gym.spaces.Box` with shape `(obs_len,)` and dtype `float32`, bounded by `[0, 100]`.

**Action Space Construction**

The action space is defined as a `gym.spaces.MultiDiscrete` where each element corresponds to the number of green phases available at each crossing. This enables independent phase selection for each traffic signal.

**Reward Space Construction**

The reward space is a single-dimensional `gym.spaces.Box` bounded by `[-inf, 0]`, reflecting the negative reward formulation based on waiting vehicles.

**Sources:** [smartcross/envs/cityflow_env.py:100-119]()

## Episode Lifecycle

The environment implements the standard RL episode lifecycle through the `reset()` and `step()` methods, with proper initialization and termination handling.

**Episode Execution Sequence**

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CityflowEnv"
    participant Engine as "cityflow.Engine"
    participant Parse as "_parse_config_file()"
    participant Init as "_init_info()"
    
    Note over Agent,Init: Initialization Phase
    Agent->>Env: __init__(cfg)
    Env->>Engine: cityflow.Engine(config_path)
    Env->>Parse: _parse_config_file()
    Parse-->>Env: Network topology extracted
    Env->>Init: _init_info()
    Init-->>Env: Spaces configured
    
    Note over Agent,Engine: Episode Start
    Agent->>Env: reset()
    Env->>Engine: reset()
    Env->>Engine: set_tl_phase(cross, phase_0) for each crossing
    Env->>Env: _get_obs()
    Env-->>Agent: initial observation (ndarray)
    
    Note over Agent,Engine: Episode Execution Loop
    loop Until done
        Agent->>Env: step(action)
        Env->>Env: _simulate(action)
        Env->>Engine: set_tl_phase() + next_step() sequences
        Env->>Env: _get_obs()
        Env->>Env: _get_reward()
        Env-->>Agent: BaseEnvTimestep(obs, reward, done, info)
    end
    
    Note over Agent,Engine: Episode Termination
    Env->>Env: close()
```

### Reset Operation

The `reset()` method initializes a new episode by:

1. Calling `self._eng.reset()` to reset the CityFlow engine
2. Resetting internal counters: `_total_duration` and `_total_reward`
3. Initializing all traffic signals to their first green phase (index 0)
4. Collecting the initial observation via `_get_obs()`
5. Converting the observation to a numpy array via `squeeze_obs()` utility

**Sources:** [smartcross/envs/cityflow_env.py:203-214]()

### Step Operation

The `step()` method executes one RL timestep:

1. Converts discrete actions to multi-discrete if `from_discrete=True` using the `d2md()` helper function
2. Executes the simulation via `_simulate(action)`
3. Collects the new observation via `_get_obs()`
4. Calculates the reward via `_get_reward()`
5. Determines episode termination when `_total_duration > _max_episode_duration`
6. Returns a `BaseEnvTimestep` containing observation, reward, done flag, and info dictionary
7. If the episode is done, stores `final_eval_reward` in info and calls `close()`

**Sources:** [smartcross/envs/cityflow_env.py:216-231]()

## Observation Collection

The `_get_obs()` method constructs observation dictionaries for each crossing based on the configured observation types. The observation is structured as a dictionary with crossing IDs as keys and feature lists as values.

**Observation Collection Flow**

```mermaid
graph LR
    GetObs["_get_obs()"]
    
    subgraph "Observation Components"
        Phase["Phase Component<br/>if 'phase' in obs_type"]
        VehicleNum["Vehicle Count<br/>if 'lane_vehicle_num'"]
        WaitingNum["Waiting Vehicles<br/>if 'lane_waiting_vehicle_num'"]
    end
    
    subgraph "Data Sources"
        CurrentPhases["_current_phases<br/>(phase state)"]
        EngineVehicle["_eng.get_lane_vehicle_count()<br/>(CityFlow API)"]
        EngineWaiting["_eng.get_lane_waiting_vehicle_count()<br/>(CityFlow API)"]
    end
    
    subgraph "Network Structure"
        CrossingPhases["_crossing_phases<br/>(phase definitions)"]
        CrossingInRoads["_crossing_in_roads<br/>(incoming roads)"]
        RoadLanes["_road_lanes<br/>(lane mappings)"]
    end
    
    GetObs --> Phase
    GetObs --> VehicleNum
    GetObs --> WaitingNum
    
    Phase --> CurrentPhases
    Phase --> CrossingPhases
    
    VehicleNum --> EngineVehicle
    VehicleNum --> CrossingInRoads
    VehicleNum --> RoadLanes
    
    WaitingNum --> EngineWaiting
    WaitingNum --> CrossingInRoads
    WaitingNum --> RoadLanes
    
    GetObs -.returns.-> ObsDict["obs: Dict[crossing_id, List[float]]"]
```

### Observation Components

**Phase Component** (`'phase'` in `obs_type`):
- One-hot encoding of the current green phase for each crossing
- Dimension: Number of available green phases at the crossing
- Implementation: [smartcross/envs/cityflow_env.py:122-127]()

**Lane Vehicle Count** (`'lane_vehicle_num'` in `obs_type`):
- Total number of vehicles in each incoming lane
- Retrieved via `_eng.get_lane_vehicle_count()` API call
- Filtered to include only lanes belonging to incoming roads
- Implementation: [smartcross/envs/cityflow_env.py:128-135]()

**Lane Waiting Vehicle Count** (`'lane_waiting_vehicle_num'` in `obs_type`):
- Number of waiting (stopped) vehicles in each incoming lane
- Retrieved via `_eng.get_lane_waiting_vehicle_count()` API call
- Filtered to include only lanes belonging to incoming roads
- Implementation: [smartcross/envs/cityflow_env.py:136-143]()

**Sources:** [smartcross/envs/cityflow_env.py:120-144]()

## Reward Calculation

The `_get_reward()` method implements a pressure-based reward function that encourages balancing traffic flow through each crossing. The reward is calculated per crossing and based on waiting vehicle counts.

**Reward Calculation Logic**

```mermaid
graph TB
    GetReward["_get_reward()"]
    
    WaitingData["_eng.get_lane_waiting_vehicle_count()"]
    
    subgraph "Per Crossing Calculation"
        IncomingSum["Sum waiting vehicles<br/>in incoming roads<br/>(positive contribution)"]
        OutgoingSum["Sum waiting vehicles<br/>in outgoing roads<br/>(negative contribution)"]
        CrossReward["cross_reward = incoming - outgoing"]
    end
    
    FinalReward["reward[cross] = -cross_reward"]
    ReturnDict["Return: Dict[crossing_id, float]"]
    
    GetReward --> WaitingData
    WaitingData --> IncomingSum
    WaitingData --> OutgoingSum
    
    IncomingSum --> CrossReward
    OutgoingSum --> CrossReward
    CrossReward --> FinalReward
    FinalReward --> ReturnDict
```

### Reward Formulation

For each crossing, the reward is computed as:

```
cross_reward = Σ(waiting_vehicles in incoming_lanes) - Σ(waiting_vehicles in outgoing_lanes)
final_reward = -cross_reward
```

This formulation:
- **Penalizes** accumulation of waiting vehicles on incoming roads (congestion entering the crossing)
- **Rewards** accumulation of waiting vehicles on outgoing roads (vehicles successfully passed through)
- **Negates** the difference to produce negative rewards (standard RL convention where higher is better)

The method returns a dictionary mapping crossing IDs to their individual rewards. During the `step()` method, these individual rewards are summed to produce the total environment reward.

**Sources:** [smartcross/envs/cityflow_env.py:146-160]()

## Action Execution and Simulation

The `_simulate()` method is responsible for executing agent actions by managing traffic signal phase transitions and advancing the CityFlow simulation. It handles the complex logic of phase changes including yellow and red clearance periods.

**Action Execution State Machine**

```mermaid
stateDiagram-v2
    [*] --> CheckNoActions: _simulate(action)
    
    CheckNoActions --> NoActionsPath: _no_actions == True
    CheckNoActions --> ComparePhases: _no_actions == False
    
    NoActionsPath --> SimulateTotal: No control
    SimulateTotal --> [*]: R+Y+G duration
    
    ComparePhases --> SamePhase: action == current_phase
    ComparePhases --> ChangedPhase: action != current_phase
    
    SamePhase --> SetGreen: Set green phase
    SetGreen --> SimulateNormal: Simulate R+Y+G
    SimulateNormal --> UpdatePhase: Update _current_phases
    UpdatePhase --> [*]
    
    ChangedPhase --> SetRed: Set red phase (if duration > 0)
    SetRed --> SimulateRed: Simulate R steps
    SimulateRed --> SetYellow: Set yellow phase (if duration > 0)
    SetYellow --> SimulateYellow: Simulate Y steps
    SimulateYellow --> SetNewGreen: Set new green phase
    SetNewGreen --> SimulateGreen: Simulate G steps
    SimulateGreen --> UpdateChanged: Update _current_phases
    UpdateChanged --> [*]
```

### Simulation Phases

**No-Action Mode** (`_no_actions=True`):
- Simulation runs without RL control
- Executes for the full duration: `red_duration + yellow_duration + green_duration`
- Implementation: [smartcross/envs/cityflow_env.py:163-167]()

**Same Phase Continuation**:
- If the selected action matches the current phase, no transition is needed
- Directly sets the green phase and simulates for the full duration
- Implementation: [smartcross/envs/cityflow_env.py:171-176]()

**Phase Change Sequence**:
When changing phases, a safe transition sequence is executed:

1. **Red Clearance Phase** (optional, if `red_duration > 0`):
   - Sets all changing crossings to red phase
   - Simulates for `red_duration` steps
   - Clears intersection before phase change

2. **Yellow Transition Phase** (optional, if `yellow_duration > 0`):
   - Sets changing crossings to yellow phase corresponding to the current (outgoing) phase
   - Simulates for `yellow_duration` steps
   - Provides warning to drivers

3. **Green Execution Phase**:
   - Sets changing crossings to the new green phase
   - Simulates for `green_duration` steps
   - Updates `_current_phases` to reflect the new state

Throughout all phases, `_total_duration` is incremented to track episode progress.

**Sources:** [smartcross/envs/cityflow_env.py:162-202]()

### Engine Interaction

The simulation interacts with the CityFlow engine through two primary APIs:

- `self._eng.set_tl_phase(crossing_id, phase_id)`: Sets the traffic light phase for a specific crossing
- `self._eng.next_step()`: Advances the simulation by one timestep

The phase IDs are obtained from `_crossing_phases[crossing_id]['G'/'Y'/'R']` which map logical phase types to CityFlow phase indices.

## Action Space Conversion

The environment supports both multi-discrete and discrete action representations through helper functions `md2d()` and `d2md()` that convert between the two formats.

**Action Conversion Flow**

```mermaid
graph LR
    DiscreteAction["Discrete Action<br/>(single integer)"]
    MultiDiscreteAction["Multi-Discrete Action<br/>(array of integers)"]
    
    D2MD["d2md(d_action)<br/>Discrete to Multi-Discrete<br/>Base-4 decomposition"]
    MD2D["md2d(md_action)<br/>Multi-Discrete to Discrete<br/>Base-4 composition"]
    
    StepMethod["step(action)"]
    FromDiscreteFlag["from_discrete flag"]
    Simulate["_simulate(action)"]
    
    DiscreteAction --> D2MD
    D2MD --> MultiDiscreteAction
    
    MultiDiscreteAction --> MD2D
    MD2D --> DiscreteAction
    
    StepMethod --> FromDiscreteFlag
    FromDiscreteFlag -->|True| D2MD
    FromDiscreteFlag -->|False| MultiDiscreteAction
    MultiDiscreteAction --> Simulate
```

### Conversion Functions

**Multi-Discrete to Discrete (`md2d`):**
- Converts an array of integers (one per crossing) to a single discrete integer
- Uses base-4 encoding: treats each action as a digit in base-4 representation
- Formula: `result = md_action[0]*4³ + md_action[1]*4² + md_action[2]*4¹ + md_action[3]*4⁰`
- Implementation: [smartcross/envs/cityflow_env.py:15-20]()

**Discrete to Multi-Discrete (`d2md`):**
- Converts a single discrete integer back to an array of 4 integers
- Uses base-4 decomposition with modulo and integer division
- Returns array in proper order (reverses during construction)
- Implementation: [smartcross/envs/cityflow_env.py:23-30]()

These conversions enable compatibility with RL algorithms that require discrete action spaces (e.g., DQN) while maintaining the underlying multi-crossing structure. The conversion is controlled by the `from_discrete` configuration parameter.

**Sources:** [smartcross/envs/cityflow_env.py:15-30](), [smartcross/envs/cityflow_env.py:218-219]()

## Interface Properties

The `CityflowEnv` exposes standard gym environment properties that define the spaces for observations, actions, and rewards. These properties are computed during initialization and remain constant throughout the environment's lifetime.

| Property | Return Type | Description |
|----------|-------------|-------------|
| `observation_space` | `gym.spaces.Box` | Continuous space with shape `(obs_len,)`, bounded by `[0, 100]` |
| `action_space` | `gym.spaces.MultiDiscrete` | Multi-discrete space with one element per crossing, each bounded by the number of green phases |
| `reward_space` | `gym.spaces.Box` | Single-dimensional continuous space, bounded by `[-inf, 0]` |

**Additional Methods:**

- `seed(seed, dynamic_seed=True)`: Sets the random seed for the CityFlow engine via `_eng.set_random_seed(seed)`
- `close()`: Placeholder method for cleanup (currently empty)
- `__repr__()`: Returns the string `"CityFlowEnv"`

**Sources:** [smartcross/envs/cityflow_env.py:233-254]()

## Testing

The environment is tested through `test_cityflow_env.py` which validates basic functionality including initialization, observation collection, action execution, and episode completion.

The test creates a `CityflowEnv` instance with the Grid 2x3 configuration and executes 10 random actions, verifying that:
- Observations match the defined observation space shape
- Actions are sampled correctly from the action space
- The environment executes without errors
- Timesteps contain valid reward values

**Sources:** [smartcross/envs/tests/test_cityflow_env.py:1-44]()

---

# Page: Grid Environment

# Grid Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/envs/cf_grid_env.rst](docs/source/envs/cf_grid_env.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the Grid Environment, a synthetic 2x3 grid roadmap implementation for the CityFlow traffic simulator. This environment provides a more challenging and realistic testing scenario than standard academic grid networks, featuring varied lane configurations and complex vehicle routing patterns. For information about the CityflowEnv implementation that wraps this environment, see [CityflowEnv Implementation](#2.2.1). For other environment types, see [WJ3 Environment](#2.1.2) and [Arterial 7 Environment](#2.1.3).

Sources: [docs/source/envs/cf_grid_env.rst:1-32]()

## Overview

The Grid Environment is a synthetic traffic network configured as a 2×3 grid with 6 traffic-controlled intersections. Unlike standard grid roadmaps commonly used in academic research, this environment features:

- **Varied lane counts**: Different numbers of lanes in rows versus columns, creating asymmetric traffic capacity
- **Complex vehicle routes**: More sophisticated routing patterns that better simulate real-world driving behavior
- **Realistic challenge level**: Designed to be more difficult than simplified academic grids

The environment is fully compatible with both single-agent and multi-agent reinforcement learning configurations.

Sources: [docs/source/envs/cf_grid_env.rst:4-9](), [README.md:30-31]()

## Network Structure

The Grid Environment consists of 6 intersections arranged in a 2×3 pattern. Each intersection is managed by a traffic signal controller that can be independently controlled in multi-agent mode or collectively controlled in single-agent mode.

```mermaid
graph TB
    subgraph "Grid 2x3 Network Structure"
        I1["Intersection 1<br/>(Row 0, Col 0)"]
        I2["Intersection 2<br/>(Row 0, Col 1)"]
        I3["Intersection 3<br/>(Row 0, Col 2)"]
        I4["Intersection 4<br/>(Row 1, Col 0)"]
        I5["Intersection 5<br/>(Row 1, Col 1)"]
        I6["Intersection 6<br/>(Row 1, Col 2)"]
        
        I1 <--> I2
        I2 <--> I3
        I4 <--> I5
        I5 <--> I6
        
        I1 <--> I4
        I2 <--> I5
        I3 <--> I6
    end
    
    style I1 fill:#f9f9f9
    style I2 fill:#f9f9f9
    style I3 fill:#f9f9f9
    style I4 fill:#f9f9f9
    style I5 fill:#f9f9f9
    style I6 fill:#f9f9f9
```

**Network Characteristics:**
- **Intersections**: 6 controlled traffic signals
- **Layout**: 2 rows × 3 columns
- **Lane Configuration**: Asymmetric - different lane counts for horizontal and vertical roads
- **Traffic Flow**: Bidirectional on all roads with complex turning movements

Sources: [docs/source/envs/cf_grid_env.rst:4-9]()

## Configuration Files

The Grid Environment configuration files are located in the `smartcross/envs/cityflow_grid` directory. This directory contains both the roadmap definition files and the environment configuration files required by the CityFlow simulator and the RL training system.

### Configuration File Locations

| File Type | Path | Purpose |
|-----------|------|---------|
| RL Environment Config | `smartcross/envs/cityflow_grid/cityflow_grid_config.json` | Configuration for RL training and evaluation |
| Fixed-Time Config | `smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json` | Configuration for baseline fixed-time control comparison |
| Roadmap Files | `smartcross/envs/cityflow_grid/` | CityFlow roadmap and flow definition files |

### Configuration Parameters

The `cityflow_grid_config.json` file specifies environment parameters including:

- **Observation type**: Which state information agents receive (lane counts, phase state, etc.)
- **Action type**: How agents control traffic signals (phase selection, phase duration, etc.)
- **Reward type**: Metrics used to compute rewards (queue length, wait time, pressure, etc.)
- **Episode settings**: Maximum episode steps, warmup period, and other temporal parameters
- **Simulator settings**: CityFlow-specific configuration such as thread count and logging options

For detailed information about these parameters, see [Environment Configuration](#5.2).

Sources: [docs/source/envs/cf_grid_env.rst:15-24](), [README.md:80]()

## Environment Integration

The Grid Environment integrates with the DI-smartcross platform through the CityflowEnv wrapper class, which provides a standard RL interface to the CityFlow simulator.

```mermaid
graph TB
    subgraph "Training Pipeline"
        CLI["cityflow_train or<br/>cityflow_eval"]
        Config["cityflow_grid_config.json"]
    end
    
    subgraph "Environment Layer"
        CityflowEnv["CityflowEnv<br/>(smartcross/envs/cityflow_env.py)"]
        ObsRunner["ObsRunner"]
        ActionRunner["ActionRunner"]
        RewardRunner["RewardRunner"]
    end
    
    subgraph "Simulator Layer"
        CityFlow["CityFlow Engine"]
        RoadNet["Grid Roadmap<br/>(roadnet.json)"]
        FlowFile["Traffic Flow<br/>(flow.json)"]
    end
    
    subgraph "Agent Layer"
        Policy["RL Policy<br/>(DQN, PPO, Rainbow)"]
    end
    
    CLI --> Config
    Config --> CityflowEnv
    Policy --> CityflowEnv
    
    CityflowEnv --> ObsRunner
    CityflowEnv --> ActionRunner
    CityflowEnv --> RewardRunner
    
    CityflowEnv --> CityFlow
    CityFlow --> RoadNet
    CityFlow --> FlowFile
    
    ObsRunner --> CityFlow
    ActionRunner --> CityFlow
    RewardRunner --> CityFlow
```

Sources: [README.md:118-120](), [README.md:128-129]()

## Training and Evaluation

### Training with RL Policies

To train an RL policy on the Grid Environment, use the `cityflow_train` entry point with the grid configuration file:

```bash
cityflow_train -e ./smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_ppo_default_config.py
```

**Command Arguments:**
- `-e`: Path to the environment configuration file
- `-d`: Path to the DI-engine policy configuration file

The training system supports multiple RL algorithms:
- **DQN**: Deep Q-Network for discrete action spaces
- **PPO**: Proximal Policy Optimization (off-policy variant)
- **Rainbow**: Advanced DQN with multiple extensions

For details on policy configurations, see [RL Policies](#3.2).

### Evaluation with Baseline Policies

To evaluate baseline policies or trained models:

```bash
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p fix
```

**Supported Baseline Policies:**
- `random`: Randomly selects actions at each step
- `fix`: Fixed-time control with predetermined phase durations

For trained model evaluation, specify the checkpoint path instead of a baseline policy name. See [Evaluation](#4.4) for more details.

Sources: [README.md:77-81](), [README.md:92-96]()

## Key Features

### Varied Lane Configurations

Unlike standard academic grid networks that use uniform lane counts, the Grid Environment features asymmetric lane configurations:

- **Horizontal roads**: Different lane counts than vertical roads
- **Realistic capacity**: Reflects real-world scenarios where major and minor roads intersect
- **Challenging coordination**: Agents must handle asymmetric traffic flows

This design creates more complex optimization challenges where simple symmetric policies may not perform well.

### Complex Vehicle Routes

The environment includes sophisticated vehicle routing patterns:

- **Multiple turning movements**: Left turns, right turns, and through movements at each intersection
- **Route diversity**: Vehicles have varied origin-destination pairs across the network
- **Realistic flow patterns**: Traffic flows simulate real-world driving behavior rather than simplified academic scenarios

These complex routes increase the difficulty of learning effective control policies, as agents must coordinate signal timing across multiple intersections to optimize network-wide performance.

### Single-Agent vs Multi-Agent

The Grid Environment supports both control paradigms with the same configuration:

| Mode | Description | Configuration |
|------|-------------|---------------|
| Single-Agent | One centralized agent controls all 6 intersections | Default configuration with centralized observation and action spaces |
| Multi-Agent | 6 independent agents, one per intersection | Set multi-agent flag in configuration (see [Multi-Agent Configuration](#5.4)) |

Sources: [docs/source/envs/cf_grid_env.rst:4-9](), [README.md:29-30]()

## Replay and Visualization

CityFlow provides a replay functionality that can be used to visualize trained policies or debug environment behavior.

### Generated Files

During environment execution, CityFlow may generate replay files in the `smartcross/envs/cityflow_grid` directory:

- `replay_auto.txt`: Replay data containing vehicle positions and signal states over time
- `replay_auto_roadnet.json`: Roadmap definition for the replay viewer

### Important Considerations

⚠️ **Storage Management**: Replay files are **not automatically cleared** between episodes and can grow very large over multiple training runs. It is recommended to manually delete these files regularly:

```bash
cd smartcross/envs/cityflow_grid
rm -f replay_auto.txt replay_auto_roadnet.json
```

These files are primarily useful for:
- Visualizing trained policy behavior in a web-based viewer
- Debugging environment issues
- Creating demonstrations for presentations

They are **not required** for training or evaluation and can be safely deleted to save disk space.

Sources: [docs/source/envs/cf_grid_env.rst:27-32]()

## Code Structure

The Grid Environment implementation relies on several key files:

```mermaid
graph TB
    subgraph "Configuration Files"
        GridConfig["cityflow_grid_config.json"]
        AutoConfig["cityflow_auto_grid_config.json"]
        RoadFiles["Roadmap and Flow Files<br/>(*.json)"]
    end
    
    subgraph "Core Implementation"
        CityflowEnv["smartcross/envs/cityflow_env.py<br/>CityflowEnv class"]
        ObsModule["smartcross/envs/obs/<br/>Observation implementations"]
        ActionModule["smartcross/envs/action/<br/>Action implementations"]
        RewardModule["smartcross/envs/reward/<br/>Reward implementations"]
    end
    
    subgraph "Entry Points"
        Train["entry/cityflow_train"]
        Eval["entry/cityflow_eval"]
        PolicyConfig["entry/cityflow_config/<br/>Policy configs"]
    end
    
    subgraph "Testing"
        Tests["smartcross/envs/tests/<br/>test_cityflow_env.py"]
    end
    
    GridConfig --> CityflowEnv
    AutoConfig --> CityflowEnv
    RoadFiles --> CityflowEnv
    
    CityflowEnv --> ObsModule
    CityflowEnv --> ActionModule
    CityflowEnv --> RewardModule
    
    Train --> PolicyConfig
    Train --> CityflowEnv
    Eval --> PolicyConfig
    Eval --> CityflowEnv
    
    Tests --> CityflowEnv
```

### Key File Paths

| Component | Path | Description |
|-----------|------|-------------|
| Environment Implementation | `smartcross/envs/cityflow_env.py` | CityflowEnv class that wraps CityFlow simulator |
| Grid Configuration | `smartcross/envs/cityflow_grid/cityflow_grid_config.json` | Environment parameters for RL training |
| Baseline Configuration | `smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json` | Configuration for fixed-time control |
| Training Entry Point | `entry/cityflow_train` | Command-line script for training |
| Evaluation Entry Point | `entry/cityflow_eval` | Command-line script for evaluation |
| Policy Configurations | `entry/cityflow_config/` | DI-engine policy configuration files |
| Tests | `smartcross/envs/tests/test_cityflow_env.py` | Unit tests for CityFlow environments |

Sources: [README.md:101-153](), [setup.py:40-44]()

## Usage Examples

### Example 1: Training a PPO Policy

```bash
# Train PPO on the Grid Environment
cityflow_train -e ./smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_ppo_default_config.py
```

This command:
1. Loads the grid environment configuration
2. Initializes a PPO policy with default hyperparameters
3. Creates 15 parallel collector environments for data gathering
4. Trains the policy using the DI-engine framework
5. Saves checkpoints periodically in the output directory

### Example 2: Evaluating a Fixed-Time Policy

```bash
# Evaluate baseline fixed-time control
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p fix
```

This command:
1. Loads the auto grid configuration (with fixed-time control parameters)
2. Runs the fixed-time policy for multiple episodes
3. Reports performance metrics (queue length, wait time, throughput, etc.)

### Example 3: Single-Agent vs Multi-Agent

To switch between single-agent and multi-agent modes, modify the configuration file or use separate configuration files. The key difference is in how observations and actions are structured:

- **Single-Agent**: One large observation vector concatenating all intersection states; one action vector for all intersections
- **Multi-Agent**: Dictionary of observations/actions, one per intersection; each agent makes independent decisions

See [Multi-Agent Configuration](#5.4) for detailed setup instructions.

Sources: [README.md:77-96]()

---

# Page: Crossing Management

# Crossing Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/crossing.py](smartcross/envs/crossing.py)
- [smartcross/envs/sumo_env.py](smartcross/envs/sumo_env.py)

</details>



The `Crossing` class represents an individual traffic light intersection and manages its state, phase control, and performance measurements. Each Crossing instance maintains real-time vehicle tracking across its lanes and provides metrics used by the observation system (see [Observation System](#2.4)), reward calculation (see [Reward System](#2.6)), and action execution (see [Action System](#2.5)).

This page documents the implementation details of the `Crossing` class. For environment-level management of multiple crossings, see [SumoEnv Implementation](#2.1.1).

---

## Overview

The `Crossing` class serves as a stateful wrapper around a single SUMO traffic light, providing:

- **Phase state management**: Tracking current green/yellow phases and durations
- **Lane topology**: Maintaining lists of controlled incoming and outgoing lanes
- **Vehicle tracking**: Recording vehicles present in each lane at each timestep
- **Metric calculation**: Computing queue lengths, wait times, delays, occupancy, traffic volume, and pressure

Each SUMO environment maintains a dictionary of `Crossing` instances, one per traffic light ID specified in the configuration.

Sources: [smartcross/envs/crossing.py:8-159](), [smartcross/envs/sumo_env.py:39-45]()

---

## Class Structure

```mermaid
classDiagram
    class Crossing {
        -str _id
        -BaseEnv _env
        -float _green_duration
        -float _yellow_duration
        -List _incoming_lanes
        -List _outgoing_lanes
        -Dict _lane_length
        -Dict _lane_vehicle_dict
        -Dict _previous_lane_vehicle_dict
        -List _green_phases
        -List _yellow_phases
        -int _current_phase
        -float _current_phase_duration
        
        +__init__(tls_id, env)
        +update_timestep()
        +set_phase(phase_id, duration)
        +get_onehot_phase()
        +get_green_phase_index(idx)
        +get_yellow_phase_index(idx)
        +get_lane_vehicle_pos_vector(grid_num)
        +get_lane_traffic_volumn()
        +get_lane_occupancy()
        +get_lane_queue_len(len_ratio)
        +get_lane_wait_time()
        +get_lane_delay_time()
        +get_pressure()
        +current_phase
        +phase_num
        +lane_num
    }
    
    class SumoEnv {
        -Dict~str,Crossing~ _crosses
        +reset()
        +step(action)
    }
    
    class traci {
        <<external>>
        +trafficlight.getControlledLanes()
        +trafficlight.getControlledLinks()
        +trafficlight.getPhase()
        +trafficlight.setPhase()
        +lane.getLastStepVehicleIDs()
        +vehicle.getAccumulatedWaitingTime()
    }
    
    SumoEnv "1" --> "*" Crossing : manages
    Crossing --> traci : queries via
```

Sources: [smartcross/envs/crossing.py:8-159](), [smartcross/envs/sumo_env.py:39-50]()

---

## Initialization

The `Crossing` class is initialized with a traffic light ID and environment reference. During initialization, it queries SUMO to determine the traffic light's lane topology and phase definitions.

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tls_id` | `str` | SUMO traffic light identifier (e.g., "tl_001") |
| `env` | `BaseEnv` | Reference to parent environment for accessing shared state |

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Env as "SumoEnv"
    participant Cross as "Crossing"
    participant TRACI as "traci (SUMO)"
    
    Env->>Cross: __init__(tls_id, env)
    Cross->>TRACI: trafficlight.getControlledLanes(tls_id)
    TRACI-->>Cross: list of incoming lane IDs
    Cross->>TRACI: trafficlight.getControlledLinks(tls_id)
    TRACI-->>Cross: list of link tuples (from, to)
    Cross->>Cross: Extract outgoing lanes from links
    Cross->>TRACI: lane.getLength() for each lane
    TRACI-->>Cross: lane lengths dict
    Cross->>TRACI: trafficlight.getAllProgramLogics(tls_id)
    TRACI-->>Cross: signal program definition
    Cross->>Cross: Parse green phases (state contains 'G')
    Cross->>Cross: Parse yellow phases (state contains 'y')
    Cross-->>Env: Crossing instance ready
```

### Lane Discovery

The constructor determines controlled lanes through two SUMO queries:

1. **Incoming lanes**: Retrieved via `traci.trafficlight.getControlledLanes()` and deduplicated with `set()`
2. **Outgoing lanes**: Extracted from link tuples returned by `traci.trafficlight.getControlledLinks()`, accessing the second element `[0][1]` of each link

Lane lengths are stored for position-based calculations and normalization.

Sources: [smartcross/envs/crossing.py:10-17]()

### Phase Discovery

The constructor parses the traffic light's signal program to identify valid green and yellow phases:

- **Green phases**: Program phases where `state.count('G') > 1` (multiple directions have green)
- **Yellow phases**: Program phases where `state.count('y') > 1` (multiple directions have yellow)

The indices are stored in `_green_phases` and `_yellow_phases` lists, which map abstract phase indices (0, 1, 2, ...) to SUMO's internal phase indices.

Sources: [smartcross/envs/crossing.py:20-28]()

---

## Timestep Update Lifecycle

The `update_timestep()` method is called by the environment after each simulation step to refresh the crossing's internal state.

```mermaid
flowchart TD
    A["update_timestep() called"] --> B["Copy _lane_vehicle_dict to<br/>_previous_lane_vehicle_dict"]
    B --> C["_update_measurement()"]
    C --> D["Query current phase from SUMO"]
    D --> E["Map raw phase index to<br/>green/yellow index"]
    E --> F["Query phase duration from SUMO"]
    F --> G["_update_lane_vehicle_info()"]
    G --> H["Query vehicle IDs in each lane"]
    H --> I["Initialize vehicle entries<br/>in env.vehicle_info dict"]
    I --> J["State update complete"]
    
    style C fill:#f9f9f9
    style G fill:#f9f9f9
```

### Measurement Update

The `_update_measurement()` method queries SUMO for the current phase state:

1. Retrieves raw phase index via `traci.trafficlight.getPhase()`
2. Maps the raw index to an abstract index by finding its position in either `_green_phases` or `_yellow_phases`
3. Sets `_current_phase` to the abstract index, or `-1` if in an unexpected phase
4. Retrieves phase duration via `traci.trafficlight.getPhaseDuration()`

Sources: [smartcross/envs/crossing.py:30-38]()

### Vehicle Information Update

The `_update_lane_vehicle_info()` method maintains a complete inventory of vehicles:

1. Queries `traci.lane.getLastStepVehicleIDs()` for both incoming and outgoing lanes
2. Stores vehicle ID lists in `_lane_vehicle_dict`
3. Initializes empty dictionaries in `env.vehicle_info` for any new vehicles

The `vehicle_info` dictionary is shared across the environment and used to track per-vehicle metrics like accumulated wait time and distance traveled across timesteps.

Sources: [smartcross/envs/crossing.py:40-50]()

---

## Phase Control

The `set_phase()` method applies a new traffic light phase with a specified duration.

### Method Signature

```python
def set_phase(self, phase_id: int, duration: float) -> None
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `phase_id` | `int` | SUMO internal phase index (not abstract index) |
| `duration` | `float` | Phase duration in simulation seconds |

### Usage Pattern

The action runner converts abstract phase indices to SUMO indices using helper methods:

- `get_green_phase_index(idx)`: Maps abstract green phase index to SUMO phase index
- `get_yellow_phase_index(idx)`: Maps abstract yellow phase index to SUMO phase index

Example from action execution:

```
action_runner calls:
  yellow_idx = crossing.get_yellow_phase_index(abstract_idx)
  crossing.set_phase(yellow_idx, yellow_duration)
```

Sources: [smartcross/envs/crossing.py:52-65]()

---

## Metric Collection Methods

The `Crossing` class provides a comprehensive suite of metric calculation methods that aggregate lane-level data into per-crossing measurements.

### Metric Categories

| Method | Return Type | Description | Use Case |
|--------|-------------|-------------|----------|
| `get_onehot_phase()` | `List[int]` | One-hot encoded current phase | Observation |
| `get_lane_vehicle_pos_vector()` | `Dict[str, List]` | Discretized vehicle positions | Observation |
| `get_lane_traffic_volumn()` | `Dict[str, float]` | Vehicles departed per second | Observation |
| `get_lane_occupancy()` | `Dict[str, float]` | Lane occupancy percentage | Observation |
| `get_lane_queue_len()` | `Dict[str, float]` | Number of halting vehicles | Reward |
| `get_lane_wait_time()` | `Dict[str, float]` | Accumulated waiting time | Reward |
| `get_lane_delay_time()` | `Dict[str, float]` | Delay vs. free-flow travel | Reward |
| `get_pressure()` | `float` | Absolute pressure metric | Reward |

---

### Phase Encoding

The `get_onehot_phase()` method returns a one-hot vector representing the current green phase:

```python
onehot = [0] * phase_num
onehot[current_phase] = 1
return onehot
```

For a crossing with 4 green phases currently in phase 2, this returns `[0, 0, 1, 0]`.

Sources: [smartcross/envs/crossing.py:56-59]()

---

### Vehicle Position Vector

The `get_lane_vehicle_pos_vector(grid_num)` method discretizes vehicle positions along each incoming lane into a grid:

```mermaid
flowchart LR
    A["For each incoming lane"] --> B["Initialize grid: [0, 0, ..., 0]"]
    B --> C["For each vehicle in lane"]
    C --> D["Query vehicle.getLanePosition()"]
    D --> E["Calculate distance to traffic light:<br/>tl_dist = lane_len - lane_pos"]
    E --> F["Map to grid index:<br/>pos_idx = int((tl_dist / lane_len) * grid_num)"]
    F --> G["Clip to valid range: [0, grid_num-1]"]
    G --> H["Set grid[pos_idx] = 1"]
    H --> I{More vehicles?}
    I -->|Yes| C
    I -->|No| J["Store lane_vec in result dict"]
    J --> K{More lanes?}
    K -->|Yes| A
    K -->|No| L["Return vehicle_pos_vector dict"]
```

This creates a binary occupancy grid where each cell indicates whether any vehicle is present in that section of the lane. Vehicles closer to the traffic light occupy higher indices.

Sources: [smartcross/envs/crossing.py:67-79]()

---

### Traffic Volume

The `get_lane_traffic_volumn()` method calculates throughput by counting vehicles that departed since the last timestep:

1. Compare current `_lane_vehicle_dict[lane]` with `_previous_lane_vehicle_dict[lane]`
2. Count vehicles present previously but absent now (departed vehicles)
3. Normalize by step duration: `traffic_volumn = departed / (green_duration + yellow_duration)`

Returns a dictionary mapping each incoming lane to its vehicles-per-second throughput.

Sources: [smartcross/envs/crossing.py:81-91]()

---

### Lane Occupancy

The `get_lane_occupancy()` method queries SUMO directly for occupancy percentages:

```python
occupancy = traci.lane.getLastStepOccupancy(lane)
```

Returns a dictionary mapping each incoming lane to its occupancy ratio (0.0 to 1.0), representing the fraction of lane length occupied by vehicles.

Sources: [smartcross/envs/crossing.py:93-98]()

---

### Queue Length

The `get_lane_queue_len(len_ratio=None)` method counts halting vehicles per lane:

```python
queue_len = traci.lane.getLastStepHaltingNumber(lane)
if len_ratio is not None:
    queue_len /= (lane_length / len_ratio)
```

- **Without normalization**: Returns raw count of stationary vehicles
- **With `len_ratio`**: Normalizes by lane capacity (length / len_ratio), producing a density metric

Returns a dictionary mapping each incoming lane to its queue length or normalized queue density.

Sources: [smartcross/envs/crossing.py:100-107]()

---

### Wait Time

The `get_lane_wait_time()` method calculates incremental waiting time accumulated since the last timestep:

```mermaid
sequenceDiagram
    participant Method as "get_lane_wait_time()"
    participant VehInfo as "env.vehicle_info"
    participant TRACI as "traci.vehicle"
    
    loop For each lane
        loop For each vehicle in lane
            Method->>TRACI: getAccumulatedWaitingTime(veh)
            TRACI-->>Method: cur_wait_time
            Method->>VehInfo: Check if 'wait_time' exists
            alt First time seeing vehicle
                VehInfo-->>Method: Key not found
                Method->>Method: Initialize: vehicle_info[veh]['wait_time'] = 0
            end
            Method->>Method: incremental_wait = cur_wait_time - prev_wait_time
            Method->>Method: wait_time += incremental_wait
            Method->>VehInfo: Update: vehicle_info[veh]['wait_time'] = cur_wait_time
        end
    end
    Method->>Method: Return wait_time_dict
```

By storing each vehicle's previous accumulated wait time in `env.vehicle_info`, the method calculates only the wait time accrued during the current step, avoiding double-counting when vehicles persist across multiple timesteps.

Sources: [smartcross/envs/crossing.py:109-120]()

---

### Delay Time

The `get_lane_delay_time()` method compares actual vehicle travel to ideal free-flow travel:

**Calculation logic per vehicle:**
1. Query current distance traveled: `cur_distance = traci.vehicle.getDistance(veh)`
2. Query current simulation time: `cur_time = traci.vehicle.getLastActionTime(veh)`
3. Retrieve previous values from `env.vehicle_info[veh]`
4. Calculate actual distance: `real_distance = cur_distance - prev_distance`
5. Calculate ideal distance: `target_distance = (cur_time - prev_time) * max_speed`
6. Compute delay: `delay = (target_distance - real_distance) / (max_speed + 1e-8)`

The delay is summed across all vehicles in both incoming and outgoing lanes, capturing delays experienced while approaching and departing the intersection.

Sources: [smartcross/envs/crossing.py:122-138]()

---

### Pressure

The `get_pressure()` method implements the pressure metric used in some reward functions:

```
pressure = abs(incoming_halting - outgoing_halting)
```

Where:
- `incoming_halting`: Sum of halting vehicles across all incoming lanes
- `outgoing_halting`: Sum of halting vehicles across all outgoing lanes

High pressure indicates an imbalance between incoming and outgoing traffic, suggesting congestion at the intersection.

Sources: [smartcross/envs/crossing.py:140-146]()

---

## Properties

The `Crossing` class exposes three read-only properties:

| Property | Return Type | Description |
|----------|-------------|-------------|
| `current_phase` | `Tuple[int, float]` | Current phase index and remaining duration |
| `phase_num` | `int` | Total number of green phases |
| `lane_num` | `int` | Number of incoming lanes |

**Example usage:**

```python
phase_idx, phase_duration = crossing.current_phase
total_phases = crossing.phase_num
incoming_lane_count = crossing.lane_num
```

Sources: [smartcross/envs/crossing.py:148-158]()

---

## Integration with Environment

The `SumoEnv` class manages multiple `Crossing` instances through its lifecycle:

```mermaid
graph TB
    subgraph "SumoEnv Lifecycle"
        Init["__init__()"] --> LaunchTemp["Launch SUMO temporarily"]
        LaunchTemp --> CreateCross["Create Crossing instances"]
        CreateCross --> CloseTemp["Close SUMO"]
        CloseTemp --> Reset["reset()"]
        Reset --> RelaunchSUMO["Launch SUMO"]
        RelaunchSUMO --> RecreateCross["Recreate Crossing instances"]
        RecreateCross --> UpdateCross1["Call crossing.update_timestep()"]
        UpdateCross1 --> Step["step(action)"]
        Step --> Simulate["_simulate(action)"]
        Simulate --> UpdateCross2["Call crossing.update_timestep()<br/>for all crossings"]
        UpdateCross2 --> GetObs["ObsRunner queries crossings"]
        GetObs --> GetReward["RewardRunner queries crossings"]
    end
    
    subgraph "Crossing Methods Called"
        UpdateCross2 --> UpdateTS["update_timestep()"]
        GetObs --> ObsMethods["get_onehot_phase()<br/>get_lane_vehicle_pos_vector()<br/>get_lane_occupancy()<br/>etc."]
        GetReward --> RewardMethods["get_lane_queue_len()<br/>get_lane_wait_time()<br/>get_lane_delay_time()<br/>get_pressure()"]
        Simulate --> SetPhase["set_phase()"]
    end
```

### Environment References

The environment stores crossings in a dictionary accessible via property:

```python
@property
def crosses(self) -> Dict[int, Crossing]:
    return self._crosses
```

This allows observation, action, and reward runners to iterate over crossings:

```python
for tl_id, crossing in env.crosses.items():
    phase_data = crossing.get_onehot_phase()
    queue_data = crossing.get_lane_queue_len()
    # Process data...
```

Sources: [smartcross/envs/sumo_env.py:185-186]()

### Shared Vehicle Information

The `Crossing` class maintains per-vehicle state in `env.vehicle_info`, a dictionary shared across all crossings. This enables:

- **Wait time tracking**: Storing previous accumulated wait time per vehicle
- **Delay time tracking**: Storing previous distance and time per vehicle
- **Cross-intersection tracking**: Vehicles moving between crossings maintain their history

Structure of `env.vehicle_info`:

```python
{
    "vehicle_001": {
        "wait_time": 15.3,
        "distance": 452.7,
        "time": 180.0
    },
    "vehicle_002": {
        "wait_time": 8.1,
        "distance": 203.4,
        "time": 180.0
    },
    # ...
}
```

Sources: [smartcross/envs/crossing.py:44-46, 115-118, 129-131](), [smartcross/envs/sumo_env.py:40, 114, 181-182]()

---

## Summary

The `Crossing` class provides a comprehensive interface for managing individual traffic light intersections in SUMO-based environments:

- **Initialization**: Automatically discovers lane topology and phase definitions from SUMO
- **State tracking**: Maintains current phase, vehicle positions, and historical data
- **Metric calculation**: Provides 8+ different measurement methods for observations and rewards
- **Phase control**: Enables action execution through phase setting commands
- **Environment integration**: Shares vehicle information and coordinates with observation/reward systems

All metrics are computed on-demand when queried by the environment's runner components, ensuring efficient data flow and modularity in the observation and reward calculation pipelines.

Sources: [smartcross/envs/crossing.py:1-159](), [smartcross/envs/sumo_env.py:39-50, 121-140, 181-191]()

---

# Page: Observation System

# Observation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/__init__.py](smartcross/__init__.py)
- [smartcross/envs/__init__.py](smartcross/envs/__init__.py)
- [smartcross/envs/obs/__init__.py](smartcross/envs/obs/__init__.py)
- [smartcross/envs/obs/sumo_obs.py](smartcross/envs/obs/sumo_obs.py)
- [smartcross/envs/obs/sumo_obs_runner.py](smartcross/envs/obs/sumo_obs_runner.py)
- [smartcross/utils/env_utils.py](smartcross/utils/env_utils.py)

</details>



## Purpose and Scope

The Observation System is responsible for collecting, processing, and formatting traffic state information from simulators into structured observations that RL agents can use for decision-making. This system extracts features from traffic light intersections (Crossing objects) and transforms them into normalized numerical vectors or dictionaries suitable for neural network input.

This page documents the SUMO observation implementation. For action processing, see [Action System](#2.5). For reward calculation, see [Reward System](#2.6). For Crossing state management, see [Crossing Management](#2.3).

---

## Architecture Overview

The observation system consists of two primary components following a separation-of-concerns design pattern:

```mermaid
graph TB
    subgraph "Environment Layer"
        SumoEnv["SumoEnv<br/>(environment wrapper)"]
        Crossings["Crossing Objects<br/>(traffic light state)"]
    end
    
    subgraph "Observation System"
        ObsRunner["SumoObsRunner<br/>(lifecycle management)"]
        ObsCore["SumoObs<br/>(feature extraction logic)"]
    end
    
    subgraph "RL Agent Interface"
        ObsSpace["observation_space<br/>(gym.spaces)"]
        ObsData["observation data<br/>(np.ndarray or dict)"]
    end
    
    SumoEnv --> ObsRunner
    ObsRunner --> ObsCore
    ObsCore --> Crossings
    ObsCore --> ObsSpace
    ObsRunner --> ObsData
    
    ObsData -.consumed by.-> Agent["RL Agent<br/>(Policy)"]
    ObsSpace -.defines.-> Agent
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:1-149](), [smartcross/envs/obs/sumo_obs_runner.py:1-52]()

---

## Component Roles

### SumoObs

The core observation element that implements feature extraction logic. It inherits from `EnvElement` and is responsible for:

- Defining observation space based on selected observation types
- Extracting features from each traffic light (Crossing)
- Formatting observations for centralized or decentralized control
- Computing observation shapes and padding when necessary

**Key attributes:**
- `_obs_type`: List of observation features to include (e.g., `['phase', 'lane_pos_vec']`)
- `_use_centralized_obs`: Boolean flag determining observation format
- `_padding`: Whether to pad agent observations to uniform shape
- `_space`: Gym space defining observation structure

**Sources:** [smartcross/envs/obs/sumo_obs.py:14-131]()

### SumoObsRunner

A runner class that manages the observation lifecycle within the environment. It wraps `SumoObs` and provides:

- State management for current observation
- `get()` method to retrieve formatted observations
- `reset()` method to return initial observations
- Type conversion to numpy arrays

The runner pattern allows the environment to interact with observations through a consistent interface without directly manipulating core logic.

**Sources:** [smartcross/envs/obs/sumo_obs_runner.py:10-52]()

---

## Observation Types

The system supports four configurable observation types, defined in `ALL_OBS_TPYE`:

| Observation Type | Description | Dimensionality | Source Method |
|-----------------|-------------|----------------|---------------|
| `phase` | One-hot encoding of current traffic light phase | `phase_num` per crossing | `cross.get_onehot_phase()` |
| `lane_pos_vec` | Vehicle positions discretized into grid cells along lanes | `lane_num × lane_grid_num` | `cross.get_lane_vehicle_pos_vector()` |
| `traffic_volumn` | Number of vehicles on each incoming lane | `lane_num` per crossing | `cross.get_lane_traffic_volumn()` |
| `queue_len` | Queue length (stopped vehicles) on each lane, normalized | `lane_num` per crossing | `cross.get_lane_queue_len()` |

**Configuration example:**
```yaml
obs_type: ['phase', 'lane_pos_vec', 'queue_len']
lane_grid_num: 10  # for lane_pos_vec discretization
queue_len_ratio: 0.01  # normalization factor for queue_len
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:11-11](), [smartcross/envs/obs/sumo_obs.py:36-48]()

---

## Observation Modes

### Centralized Observation Mode

When `use_centralized_obs=True`, the system produces a single flattened vector concatenating all traffic light observations:

```mermaid
graph LR
    TL1["Traffic Light 1<br/>features"] --> Flatten["squeeze_obs()<br/>flattening"]
    TL2["Traffic Light 2<br/>features"] --> Flatten
    TL3["Traffic Light 3<br/>features"] --> Flatten
    Flatten --> GlobalObs["Global Observation<br/>(1D array)"]
    GlobalObs --> CentralAgent["Centralized Agent"]
```

**Observation space:** `gym.spaces.Box(low=0, high=1, shape=(total_features,), dtype=np.float32)`

**Return format:** Single numpy array of shape `(sum of all feature dimensions,)`

**Sources:** [smartcross/envs/obs/sumo_obs.py:55-57](), [smartcross/envs/obs/sumo_obs.py:104-106]()

### Decentralized Observation Mode

When `use_centralized_obs=False`, the system produces a dictionary with separate observations for each agent, plus global state:

```mermaid
graph TB
    TL1["Traffic Light 1<br/>local features"] --> AgentState["agent_state<br/>(per-agent array)"]
    TL2["Traffic Light 2<br/>local features"] --> AgentState
    TL3["Traffic Light 3<br/>local features"] --> AgentState
    
    TL1 --> GlobalState["global_state<br/>(concatenated features)"]
    TL2 --> GlobalState
    TL3 --> GlobalState
    
    ActionSpace["action_space.nvec"] --> ActionMask["action_mask<br/>(valid actions per agent)"]
    
    AgentState --> ObsDict["Observation Dictionary"]
    GlobalState --> ObsDict
    ActionMask --> ObsDict
    
    ObsDict --> MultiAgent["Multi-Agent<br/>Policies"]
```

**Observation space:** 
```python
gym.spaces.Dict({
    'agent_state': Box(low=0, high=1, shape=(agent_state_shape,)),
    'global_state': Box(low=0, high=1, shape=(global_state_shape,)),
    'action_mask': Box(low=0, high=1, shape=(num_agents,))
})
```

**Return format:** Dictionary with three keys:
- `agent_state`: Array of shape `(num_agents, agent_feature_dim)` - per-agent local observations
- `global_state`: Array of shape `(num_agents, global_feature_dim)` - replicated global state for all agents
- `action_mask`: Array of shape `(num_agents, max_action_num)` - action availability masks

**Sources:** [smartcross/envs/obs/sumo_obs.py:59-76](), [smartcross/envs/obs/sumo_obs.py:107-120]()

---

## Feature Extraction Process

### Per-Traffic-Light Feature Collection

The `_get_tls_feature()` method collects features for a single traffic light:

```mermaid
graph TB
    Cross["Crossing Object<br/>(traffic light)"]
    
    Phase["get_onehot_phase()"] --> PhaseVec["One-hot phase vector"]
    LanePos["get_lane_vehicle_pos_vector()"] --> LanePosVec["Vehicle position grid"]
    Volume["get_lane_traffic_volumn()"] --> VolumeVec["Vehicle counts"]
    Queue["get_lane_queue_len()"] --> QueueVec["Normalized queue lengths"]
    
    Cross --> Phase
    Cross --> LanePos
    Cross --> Volume
    Cross --> Queue
    
    PhaseVec --> TLObs["tl_obs dictionary"]
    LanePosVec --> TLObs
    VolumeVec --> TLObs
    QueueVec --> TLObs
```

Each feature is extracted only if its type is in `self._obs_type`:

**Implementation:**
- Line 83-96 in [smartcross/envs/obs/sumo_obs.py:83-96]()
- Returns a dictionary mapping feature names to lists of values

**Sources:** [smartcross/envs/obs/sumo_obs.py:83-96]()

### Observation Aggregation

The `_to_agent_processor()` method aggregates features across all traffic lights:

```mermaid
sequenceDiagram
    participant Proc as "_to_agent_processor()"
    participant Cross as "Crossing Objects"
    participant Utils as "squeeze_obs()"
    
    loop For each traffic light
        Proc->>Cross: _get_tls_feature(tl_id)
        Cross-->>Proc: tl_obs dictionary
        Note over Proc: Store in obs[tl_id]
    end
    
    Proc->>Utils: squeeze_obs(obs)
    Utils-->>Proc: global_obs (flattened list)
    
    alt Centralized mode
        Proc-->>Proc: Return global_obs
    else Decentralized mode
        loop For each agent
            Proc->>Proc: Optionally pad observation
            Proc->>Proc: Flatten agent observation
        end
        Proc-->>Proc: Return dict with agent_state, global_state, action_mask
    end
```

**Key steps:**
1. Collect features from each traffic light (lines 101-103)
2. Flatten into global observation using `squeeze_obs()` (line 104)
3. If centralized, return global observation (lines 105-106)
4. If decentralized:
   - Optionally pad agent observations to uniform shape (lines 110-111)
   - Flatten each agent's observation (line 112)
   - Create action masks (lines 114-115)
   - Return dictionary structure (lines 116-120)

**Sources:** [smartcross/envs/obs/sumo_obs.py:98-120](), [smartcross/utils/env_utils.py:4-13]()

---

## Observation Space Computation

The observation space is computed during initialization to inform the RL framework of the expected observation structure:

### Centralized Space

For centralized observations, the space is a single continuous box:

```python
# Total features = sum of all traffic light feature dimensions
total_features = sum([cross1_features, cross2_features, ...])
space = gym.spaces.Box(low=0, high=1, shape=(total_features,), dtype=np.float32)
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:55-57]()

### Decentralized Space

For decentralized observations, computation depends on the padding setting:

**With padding (`padding=True`):**
- Each traffic light may have different numbers of lanes/phases
- `agent_state_shape` = maximum feature dimensions across all traffic lights
- Smaller observations are zero-padded to match this shape
- Computed using `max_dict()` helper function (lines 133-141)

**Without padding (`padding=False`):**
- `agent_state_shape` = maximum observation size among all traffic lights
- No padding applied; assumes homogeneous traffic light configurations

**Global state shape:**
- Always equals the sum of all traffic light feature dimensions
- Same as centralized observation dimension

**Sources:** [smartcross/envs/obs/sumo_obs.py:59-76](), [smartcross/envs/obs/sumo_obs.py:133-141]()

---

## Padding Mechanism

When `padding=True` in decentralized mode, observations are padded to create uniform agent state dimensions:

```mermaid
graph TB
    subgraph "Traffic Light Heterogeneity"
        TL1["TL1: 4 phases, 8 lanes"] --> Shape1["Features: 52"]
        TL2["TL2: 4 phases, 12 lanes"] --> Shape2["Features: 76"]
        TL3["TL3: 4 phases, 10 lanes"] --> Shape3["Features: 64"]
    end
    
    subgraph "Max Shape Computation"
        Shape1 --> MaxDict["max_dict()"]
        Shape2 --> MaxDict
        Shape3 --> MaxDict
        MaxDict --> MaxShape["Max features per type:<br/>phases=4, lanes=12"]
    end
    
    subgraph "Padding Application"
        MaxShape --> Pad1["Pad TL1 lanes: 8→12"]
        MaxShape --> Pad2["TL2 no padding"]
        MaxShape --> Pad3["Pad TL3 lanes: 10→12"]
    end
    
    Pad1 --> Uniform["Uniform agent_state_shape: 76"]
    Pad2 --> Uniform
    Pad3 --> Uniform
```

The `padding_obs_by_fearure()` function (lines 144-148) appends zeros to each feature type until it reaches the maximum dimension for that feature type.

**Sources:** [smartcross/envs/obs/sumo_obs.py:110-111](), [smartcross/envs/obs/sumo_obs.py:144-148]()

---

## Data Flow in Environment Step

This sequence diagram shows how observations are collected during environment execution:

```mermaid
sequenceDiagram
    participant Env as "SumoEnv"
    participant Runner as "SumoObsRunner"
    participant Core as "SumoObs"
    participant Cross as "Crossing Objects"
    participant SUMO as "SUMO Simulator"
    
    Note over Env,SUMO: After simulation steps complete
    
    Env->>Runner: obs = obs_runner.get()
    Runner->>Core: _to_agent_processor()
    
    loop For each traffic light
        Core->>Core: _get_tls_feature(tl_id)
        Core->>Cross: Query state (phase, lanes)
        Cross->>SUMO: traci API calls
        SUMO-->>Cross: Vehicle data
        Cross-->>Core: Processed features
        Note over Core: Accumulate tl_obs[tl_id]
    end
    
    Core->>Core: squeeze_obs(obs_dict)
    Note over Core: Flatten to global observation
    
    alt Centralized mode
        Core-->>Runner: global_obs array
    else Decentralized mode
        Core->>Core: Format agent_state, global_state, action_mask
        Core-->>Runner: observation dictionary
    end
    
    Runner->>Runner: to_ndarray(obs, dtype=np.float32)
    Runner-->>Env: Formatted observation
    Env-->>Env: Return obs, reward, done, info
```

**Key points:**
1. `SumoObsRunner.get()` is called after each simulation step
2. `SumoObs._to_agent_processor()` orchestrates feature collection
3. Each Crossing object queries SUMO via TraCI for vehicle data
4. Features are extracted, normalized, and formatted according to configuration
5. Final observation is converted to numpy array with consistent dtype

**Sources:** [smartcross/envs/obs/sumo_obs_runner.py:30-39](), [smartcross/envs/obs/sumo_obs.py:98-120]()

---

## Configuration Parameters

The observation system is configured via environment configuration files:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `obs_type` | List[str] | List of observation types to include | `['phase', 'lane_pos_vec']` |
| `use_centralized_obs` | bool | Whether to use centralized (True) or decentralized (False) observations | `True` |
| `padding` | bool | Whether to pad agent observations to uniform shape (decentralized only) | `False` |
| `lane_grid_num` | int | Number of grid cells for discretizing vehicle positions (if `lane_pos_vec` in obs_type) | `10` |
| `queue_len_ratio` | float | Normalization factor for queue length (if `queue_len` in obs_type) | `0.01` |

**Example configuration (YAML):**
```yaml
obs:
  obs_type: ['phase', 'lane_pos_vec', 'queue_len']
  use_centralized_obs: false
  padding: true
  lane_grid_num: 10
  queue_len_ratio: 0.01
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:25-32]()

---

## Helper Functions

### squeeze_obs()

Recursively flattens nested dictionaries and lists into a single flat list:

```python
def squeeze_obs(obs: Dict) -> List:
    # Input: {'tl1': {'phase': [0,1,0], 'queue': [5,3]}, 'tl2': {...}}
    # Output: [0, 1, 0, 5, 3, ...]  # sorted by key
```

This utility ensures consistent ordering of features in the global observation by sorting dictionary keys before flattening.

**Sources:** [smartcross/utils/env_utils.py:4-13]()

### max_dict()

Recursively computes element-wise maximum across two dictionaries with matching structure:

```python
def max_dict(dict1: Dict, dict2: Dict) -> Dict:
    # Used to find maximum feature dimensions across traffic lights
    # Example: max_dict({'phase': 4, 'lanes': 8}, {'phase': 4, 'lanes': 12})
    # Returns: {'phase': 4, 'lanes': 12}
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:133-141]()

### padding_obs_by_fearure()

Pads observation features with zeros to reach target dimensions:

```python
def padding_obs_by_fearure(tl_obs: Dict, tl_feature_shape: Dict) -> Dict:
    # If tl_obs['lanes'] = [1,2,3] and tl_feature_shape['lanes'] = 5
    # Returns: tl_obs['lanes'] = [1,2,3,0,0]
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:144-148]()

---

## Integration with Environment

The observation system integrates with the environment through the runner pattern:

```mermaid
graph LR
    subgraph "SumoEnv Initialization"
        EnvInit["__init__()"] --> CreateRunner["obs_runner = SumoObsRunner(cfg)"]
        CreateRunner --> InitRunner["obs_runner._init(engine, cfg)"]
    end
    
    subgraph "Environment Reset"
        Reset["reset()"] --> SimReset["Simulator reset"]
        SimReset --> ObsReset["obs_runner.reset()"]
        ObsReset --> ReturnObs1["Return initial observation"]
    end
    
    subgraph "Environment Step"
        Step["step(action)"] --> SimStep["Execute action in simulator"]
        SimStep --> ObsGet["obs_runner.get()"]
        ObsGet --> ReturnObs2["Return observation, reward, done, info"]
    end
    
    subgraph "Observation Space"
        GetSpace["observation_space property"] --> RunnerSpace["obs_runner.space"]
    end
```

The environment stores the `SumoObsRunner` instance and delegates all observation-related operations to it, maintaining separation of concerns.

**Sources:** [smartcross/envs/obs/sumo_obs_runner.py:18-28](), [smartcross/envs/obs/sumo_obs_runner.py:30-39]()

---

## Extensibility

The modular design allows easy extension of the observation system:

1. **Adding new observation types:**
   - Add type name to `ALL_OBS_TPYE` set
   - Implement getter method in Crossing class
   - Add feature extraction logic in `_get_tls_feature()`
   - Update shape computation in `_init()`

2. **Custom observation processing:**
   - Subclass `SumoObs` and override `_to_agent_processor()`
   - Register custom observation class in environment configuration

3. **Alternative observation formats:**
   - Modify `_to_agent_processor()` to return different structures
   - Update `_space` definition to match new format

For creating custom observations, see [Custom Observations](#7.2).

**Sources:** [smartcross/envs/obs/sumo_obs.py:11-11](), [smartcross/envs/obs/sumo_obs.py:83-96]()

---

# Page: Action System

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/action/__init__.py](smartcross/envs/action/__init__.py)
- [smartcross/envs/action/sumo_action.py](smartcross/envs/action/sumo_action.py)
- [smartcross/envs/action/sumo_action_runner.py](smartcross/envs/action/sumo_action_runner.py)
- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)

</details>



## Purpose and Scope

The Action System is responsible for converting RL agent actions into simulator commands for traffic light control. This system handles action space definition, action encoding/decoding, and safety mechanisms like yellow phase transitions that prevent abrupt signal changes. 

The Action System operates between the RL agent and the environment's traffic light control. For information about traffic light state management, see [Crossing Management](#2.3). For details on how the environment coordinates all components, see [SUMO Environments](#2.1) and [CityFlow Environments](#2.2).

---

## Overview

The Action System differs between SUMO and CityFlow environments in implementation but shares common principles:

| Feature | SUMO Implementation | CityFlow Implementation |
|---------|---------------------|------------------------|
| **Location** | Modular (`SumoAction`, `SumoActionRunner`) | Embedded in `CityflowEnv` |
| **Action Space** | `MultiDiscrete` (discrete not implemented) | `MultiDiscrete` or `Discrete` |
| **Yellow Phases** | Managed via `Crossing` objects | Managed in `_simulate()` method |
| **State Tracking** | `SumoActionRunner` tracks `_last_action` | `CityflowEnv` tracks `_current_phases` |
| **Configuration** | Via `action_type`, `use_multi_discrete` | Via `from_discrete` flag |

**Sources:** [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41](), [smartcross/envs/cityflow_env.py:1-255]()

---

## Action Spaces

### MultiDiscrete Action Space

The default action space is `gym.spaces.MultiDiscrete`, where each crossing (traffic light) has an independent action dimension:

```
MultiDiscrete([n_phases_crossing_0, n_phases_crossing_1, ..., n_phases_crossing_N])
```

For example, with 3 crossings having 4, 3, and 4 available phases respectively:
- Action space: `MultiDiscrete([4, 3, 4])`
- Sample action: `[2, 1, 3]` (crossing 0 → phase 2, crossing 1 → phase 1, crossing 2 → phase 3)

### Discrete Action Space (CityFlow Only)

CityFlow environments support flattening the multi-discrete space into a single discrete action via the `from_discrete` configuration flag:

```mermaid
graph LR
    Agent["Agent Output<br/>(Discrete)"]
    D2MD["d2md()<br/>Decoder"]
    MD["Multi-Discrete<br/>[a0, a1, a2, a3]"]
    Sim["Simulator<br/>Commands"]
    
    Agent -->|"single integer"| D2MD
    D2MD -->|"array of indices"| MD
    MD --> Sim
```

The conversion uses base-4 arithmetic (assuming 4 phases per crossing). For 4 crossings with 4 phases each:
- Discrete range: `0` to `4^4 - 1 = 255`
- Discrete action `138` decodes to multi-discrete `[2, 0, 2, 2]`

**Implementation:** [smartcross/envs/cityflow_env.py:15-30]()

**Sources:** [smartcross/envs/action/sumo_action.py:29-49](), [smartcross/envs/cityflow_env.py:15-30](), [smartcross/envs/cityflow_env.py:115-118]()

---

## SUMO Action System Architecture

The SUMO action system follows a modular two-class design:

```mermaid
graph TB
    subgraph "Action Processing Flow"
        Agent["RL Agent"]
        Runner["SumoActionRunner<br/>(lifecycle management)"]
        Core["SumoAction<br/>(logic implementation)"]
        Crossings["Crossing Objects<br/>(phase indexing)"]
        Simulator["SUMO TraCI<br/>(simulator control)"]
    end
    
    Agent -->|"raw action array"| Runner
    Runner -->|"tracks last_action"| Runner
    Runner -->|"constructs data dict"| Core
    Core -->|"queries phase indices"| Crossings
    Core -->|"returns yellow/green phases"| Runner
    Runner -->|"phase commands"| Simulator
    
    subgraph "Configuration"
        Config["action config"]
        Config -->|"action_type"| Core
        Config -->|"use_multi_discrete"| Core
    end
```

**Sources:** [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41]()

### SumoAction Class

`SumoAction` is an `EnvElement` that defines the action space and processes actions.

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `_init(env, cfg)` | Initialize action space based on crossing phases | None |
| `_from_agent_processor(data)` | Convert agent actions to yellow/green phase commands | `Dict[str, Dict[str, int]]` |
| `space` (property) | Get the Gym action space | `gym.spaces.MultiDiscrete` |

**Action Space Construction:** [smartcross/envs/action/sumo_action.py:29-49]()

```python
# For each crossing, add number of available phases to action_shape
action_shape = []
for tl, cross in self._env.crosses.items():
    if self._action_type == 'change':
        action_shape.append(cross.phase_num)
        
# Create MultiDiscrete space
self._space = gym.spaces.MultiDiscrete(action_shape)
```

**Action Processing:** [smartcross/envs/action/sumo_action.py:51-64]()

The `_from_agent_processor()` method determines whether a yellow phase transition is needed:

```python
for k, v in data.items():
    act, last_act = v['action'], v['last_action']
    
    # If phase changed, insert yellow transition
    if last_act is not None and act != last_act:
        yellow_phase = self._env.crosses[k].get_yellow_phase_index(last_act)
    else:
        yellow_phase = None
        
    action[k]['yellow'] = yellow_phase
    action[k]['green'] = self._env.crosses[k].get_green_phase_index(act)
```

**Sources:** [smartcross/envs/action/sumo_action.py:10-73]()

### SumoActionRunner Class

`SumoActionRunner` is an `EnvElementRunner` that manages action state across timesteps.

**Key Responsibilities:**
- Track previous actions to detect phase changes
- Convert raw agent actions (numpy arrays) to structured dictionaries
- Coordinate between agent output and `SumoAction` processing

**State Management:** [smartcross/envs/action/sumo_action_runner.py:25-36]()

```python
def get(self, raw_action):
    raw_action = np.squeeze(raw_action)
    
    # Initialize last_action on first call
    if self._last_action is None:
        self._last_action = [None for _ in range(len(raw_action))]
    
    # Construct data dict with action and last_action
    data = {}
    for tl, act, last_act in zip(self._engine.crosses.keys(), raw_action, self._last_action):
        data[tl] = {'action': act, 'last_action': last_act}
    
    # Process through SumoAction
    action = self._core._from_agent_processor(data)
    return action
```

**Reset Behavior:** [smartcross/envs/action/sumo_action_runner.py:35-36]()

On environment reset, the runner clears `_last_action` to ensure the first action of a new episode doesn't incorrectly trigger yellow phases.

**Sources:** [smartcross/envs/action/sumo_action_runner.py:11-41]()

---

## CityFlow Action System

CityFlow embeds action processing directly in the `CityflowEnv` class rather than using separate components.

### Action Encoding/Decoding

**Multi-Discrete to Discrete Conversion:**

```mermaid
graph LR
    MD["Multi-Discrete<br/>[a0, a1, a2, a3]"]
    Encode["md2d()<br/>encoder"]
    Discrete["Discrete<br/>single integer"]
    Decode["d2md()<br/>decoder"]
    
    MD -->|"base-4 encoding"| Encode
    Encode --> Discrete
    Discrete -->|"base-4 decoding"| Decode
    Decode --> MD
```

**Implementation:** [smartcross/envs/cityflow_env.py:15-30]()

```python
def md2d(md_action):
    """Convert multi-discrete to discrete"""
    res = 0
    for i in md_action:
        res *= 4  # Base-4 encoding
        res += i
    return res

def d2md(d_action):
    """Convert discrete to multi-discrete"""
    res = []
    tmp = d_action
    for _ in range(4):  # Hardcoded for 4 crossings
        res.append(tmp % 4)
        tmp = tmp // 4
    res.reverse()
    return res
```

**Note:** The hardcoded range(4) assumes 4 crossings, limiting flexibility.

**Sources:** [smartcross/envs/cityflow_env.py:15-30]()

### Phase Transition Logic

CityFlow's `_simulate()` method handles multi-phase transitions with configurable durations:

```mermaid
graph TD
    Start["Action Received"]
    CheckChange{"Phase<br/>Changed?"}
    SamePhase["Set Green Phase<br/>(no transition)"]
    RedPhase["Set Red Phase"]
    YellowPhase["Set Yellow Phase<br/>(based on last phase)"]
    GreenPhase["Set Green Phase<br/>(new phase)"]
    Simulate["Simulate Steps"]
    End["Action Complete"]
    
    Start --> CheckChange
    CheckChange -->|"No"| SamePhase
    CheckChange -->|"Yes"| RedPhase
    SamePhase --> Simulate
    RedPhase -->|"red_duration steps"| YellowPhase
    YellowPhase -->|"yellow_duration steps"| GreenPhase
    GreenPhase --> Simulate
    Simulate -->|"green_duration steps"| End
```

**Implementation:** [smartcross/envs/cityflow_env.py:162-201]()

The key logic:

1. **No Change:** If action equals current phase, directly set green and simulate
2. **Phase Change:** Execute three-stage transition:
   - **Red Phase:** `red_duration` steps (if configured > 0)
   - **Yellow Phase:** `yellow_duration` steps using yellow phase corresponding to **last** action
   - **Green Phase:** `green_duration` steps with new action

**Yellow Phase Selection:** [smartcross/envs/cityflow_env.py:189-193]()

```python
for cross, (act, cur_act) in changed_tl_id.items():
    # Use yellow phase corresponding to PREVIOUS action
    yellow_phase = self._crossing_phases[cross]['Y'][cur_act]
    self._eng.set_tl_phase(cross, yellow_phase)
```

This ensures the yellow signal corresponds to the outgoing phase, not the incoming phase.

**Sources:** [smartcross/envs/cityflow_env.py:162-201]()

---

## Action Processing Pipeline

### SUMO Pipeline

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "SumoEnv"
    participant Runner as "SumoActionRunner"
    participant Core as "SumoAction"
    participant Cross as "Crossing"
    participant SUMO as "SUMO TraCI"
    
    Note over Agent,SUMO: Step 1: Agent Decision
    Agent->>Env: step(action=[2,1,3])
    
    Note over Agent,SUMO: Step 2: Action Processing
    Env->>Runner: get(action=[2,1,3])
    Runner->>Runner: Compare with last_action=[1,1,2]
    Runner->>Core: _from_agent_processor(data)
    
    Note over Agent,SUMO: Step 3: Yellow Phase Query
    Core->>Cross: get_yellow_phase_index(last_act=1)
    Cross-->>Core: yellow_phase_idx
    Core->>Cross: get_green_phase_index(act=2)
    Cross-->>Core: green_phase_idx
    Core-->>Runner: {yellow: idx, green: idx}
    Runner-->>Env: action_dict
    
    Note over Agent,SUMO: Step 4: Simulation
    Env->>SUMO: Set yellow phases
    Env->>SUMO: simulationStep() × yellow_duration
    Env->>SUMO: Set green phases
    Env->>SUMO: simulationStep() × green_duration
    
    Note over Agent,SUMO: Step 5: State Update
    Runner->>Runner: Update last_action=[2,1,3]
```

**Sources:** [smartcross/envs/action/sumo_action_runner.py:25-33](), [smartcross/envs/action/sumo_action.py:51-64]()

### CityFlow Pipeline

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CityflowEnv"
    participant Engine as "CityFlow Engine"
    
    Note over Agent,Engine: Step 1: Action Decoding
    Agent->>Env: step(action=138)
    Env->>Env: d2md(138) → [2,0,2,2]
    
    Note over Agent,Engine: Step 2: Change Detection
    Env->>Env: Compare with _current_phases
    Env->>Env: Identify changed_tl_id={tl1: (2,1)}
    
    Note over Agent,Engine: Step 3: Red Phase (if configured)
    alt red_duration > 0
        Env->>Engine: set_tl_phase(tl, red_phase)
        loop red_duration times
            Env->>Engine: next_step()
        end
    end
    
    Note over Agent,Engine: Step 4: Yellow Phase
    Env->>Engine: set_tl_phase(tl, yellow_of_last_phase)
    loop yellow_duration times
        Env->>Engine: next_step()
    end
    
    Note over Agent,Engine: Step 5: Green Phase
    Env->>Engine: set_tl_phase(tl, green_of_new_phase)
    loop green_duration times
        Env->>Engine: next_step()
    end
    
    Note over Agent,Engine: Step 6: State Update
    Env->>Env: Update _current_phases
```

**Sources:** [smartcross/envs/cityflow_env.py:162-201](), [smartcross/envs/cityflow_env.py:216-231]()

---

## Configuration

### SUMO Action Configuration

Configuration is passed to `SumoAction._init()` and `SumoActionRunner._init()`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `action_type` | `str` | `'change'` | Type of action (only 'change' implemented) |
| `use_multi_discrete` | `bool` | `True` | Use `MultiDiscrete` space; discrete not implemented |

**Example Configuration (YAML):**

```yaml
action:
  action_type: 'change'
  use_multi_discrete: true
```

**Sources:** [smartcross/envs/action/sumo_action.py:30-44]()

### CityFlow Action Configuration

Configuration is read in `CityflowEnv.__init__()`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `from_discrete` | `bool` | `False` | Convert discrete action to multi-discrete via `d2md()` |
| `green_duration` | `int` | Required | Steps to hold green phase |
| `yellow_duration` | `int` | Required | Steps to hold yellow phase during transition |
| `red_duration` | `int` | `0` | Steps to hold red phase before yellow (optional) |

**Example Configuration (YAML):**

```yaml
env:
  from_discrete: false
  green_duration: 30
  yellow_duration: 5
  red_duration: 0
```

**Sources:** [smartcross/envs/cityflow_env.py:36-46]()

---

## Action Space Properties

### Dimensionality

The action space dimensionality depends on the number of crossings and phases:

**SUMO Environments:**
- **WJ3:** 3 crossings × 4 phases = `MultiDiscrete([4, 4, 4])`
- **Arterial7:** 7 crossings × phases (varies) = `MultiDiscrete([n1, n2, ..., n7])`

**CityFlow Environments:**
- **Grid 2×3:** 6 crossings × 4 phases = `MultiDiscrete([4, 4, 4, 4, 4, 4])`
- **Discrete equivalent:** `Discrete(4^6 = 4096)`

### Constraints

**Action Validity:** All action indices must be within `[0, n_phases-1]` for the corresponding crossing. Invalid actions may cause simulator errors or undefined behavior.

**Timing Constraints:**
- Yellow duration must be sufficient for safety (typically 3-5 seconds)
- Green duration must accommodate traffic flow (typically 20-60 seconds)
- Total action duration = `red_duration + yellow_duration + green_duration`

**Sources:** [smartcross/envs/action/sumo_action.py:29-49](), [smartcross/envs/cityflow_env.py:100-118]()

---

## Key Design Decisions

### Why Track Last Action?

Tracking `_last_action` (SUMO) or `_current_phases` (CityFlow) is essential for safety:

1. **Yellow Phase Selection:** The yellow signal must correspond to the **outgoing** phase to safely clear vehicles
2. **Transition Detection:** Only crossings that change phase need yellow transitions
3. **Efficiency:** Crossings maintaining the same phase skip yellow and continue green

### Why Use Yellow Phase Index of Last Action?

Traffic engineering principles require that yellow lights warn drivers of the **currently active** directions, not the upcoming ones. Using `get_yellow_phase_index(last_act)` ensures:

- Vehicles already in the intersection under the previous green can safely clear
- Vehicles approaching under the previous green receive warning
- Opposing traffic doesn't receive premature green signal

**Implementation References:**
- SUMO: [smartcross/envs/action/sumo_action.py:58-59]()
- CityFlow: [smartcross/envs/cityflow_env.py:189-191]()

### Why Modular Design for SUMO but Not CityFlow?

**SUMO's Modular Design:**
- Reuses DI-engine's `EnvElement` and `EnvElementRunner` abstractions
- Separates concerns: lifecycle (`Runner`) vs. logic (`Action`)
- Allows easier extension to other action types (switch, etc.)

**CityFlow's Embedded Design:**
- Simpler implementation for a single action type
- Tighter coupling with environment's phase management
- Fewer abstractions for easier understanding

Both approaches are valid; SUMO prioritizes extensibility while CityFlow prioritizes simplicity.

**Sources:** [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41](), [smartcross/envs/cityflow_env.py:162-201]()

---

## Related Components

The Action System interacts with:

- **[Crossing Management](#2.3):** Provides phase indexing methods (`get_green_phase_index`, `get_yellow_phase_index`)
- **[Observation System](#2.4):** Runs in parallel; observations collected after actions executed
- **[Reward System](#2.6):** Uses metrics affected by action choices (queue length, wait time)
- **[Environment Configuration](#5.2):** Defines action parameters (durations, encoding types)

**Sources:** [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41](), [smartcross/envs/cityflow_env.py:1-255]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)
- [smartcross/envs/reward/__init__.py](smartcross/envs/reward/__init__.py)
- [smartcross/envs/reward/sumo_reward.py](smartcross/envs/reward/sumo_reward.py)
- [smartcross/envs/reward/sumo_reward_runner.py](smartcross/envs/reward/sumo_reward_runner.py)

</details>



The reward system defines how traffic control performance is evaluated at each simulation step. It computes scalar reward signals based on traffic metrics such as queue lengths, waiting times, and pressure at individual crossings. The system supports multiple reward types that can be combined with configurable weights, and allows both centralized (single global reward) and distributed (per-crossing rewards) configurations.

For information about how observations are collected from traffic lights, see [Observation System](#2.4). For details on configuring reward functions, see [Environment Configuration](#5.2).

## Architecture Overview

The reward system is implemented differently for SUMO and CityFlow environments:

**Title: Reward System Architecture**

```mermaid
graph TB
    subgraph "SUMO Implementation"
        SumoRewardRunner["SumoRewardRunner<br/>(lifecycle & state)"]
        SumoReward["SumoReward<br/>(computation logic)"]
        SumoEnv["SumoEnv"]
    end
    
    subgraph "CityFlow Implementation"
        CityflowEnv["CityflowEnv<br/>(_get_reward method)"]
    end
    
    subgraph "Data Sources"
        Crossings["Crossing objects<br/>(traffic light metrics)"]
        CFEngine["CityFlow Engine<br/>(lane metrics)"]
    end
    
    subgraph "Reward Types"
        QueueLen["queue_len<br/>(vehicle count)"]
        WaitTime["wait_time<br/>(waiting duration)"]
        DelayTime["delay_time<br/>(travel delay)"]
        Pressure["pressure<br/>(in-out difference)"]
    end
    
    SumoEnv --> SumoRewardRunner
    SumoRewardRunner --> SumoReward
    SumoReward --> Crossings
    
    CityflowEnv --> CFEngine
    
    SumoReward --> QueueLen
    SumoReward --> WaitTime
    SumoReward --> DelayTime
    SumoReward --> Pressure
    
    CityflowEnv --> Pressure
    
    style SumoRewardRunner fill:#e1f5ff
    style SumoReward fill:#ffe1e1
    style CityflowEnv fill:#e1ffe1
```

**Sources:** [smartcross/envs/reward/sumo_reward_runner.py:1-37](), [smartcross/envs/reward/sumo_reward.py:1-61](), [smartcross/envs/cityflow_env.py:146-160]()

## SUMO Reward Implementation

SUMO environments use a modular two-class architecture separating lifecycle management from computation logic.

### SumoRewardRunner Class

The `SumoRewardRunner` class manages reward state and lifecycle. It wraps the core `SumoReward` computation logic and tracks cumulative reward across an episode.

**Key Responsibilities:**
- Initialize the reward computation core
- Aggregate rewards across episode steps
- Provide `get()` method called by `SumoEnv` during `step()`
- Track `_final_eval_reward` for episode-level metrics

**Implementation:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `_init(engine, cfg)` | Initialize runner with engine and config | None |
| `get()` | Compute current step reward and accumulate | Reward value |
| `reset()` | Reset cumulative reward counter | None |

**Sources:** [smartcross/envs/reward/sumo_reward_runner.py:10-37]()

### SumoReward Class

The `SumoReward` class implements the core reward computation logic. It extends `EnvElement` from DI-engine and computes rewards based on multiple configurable traffic metrics.

**Title: SumoReward Computation Flow**

```mermaid
graph TB
    SumoReward["SumoReward<br/>_to_agent_processor()"]
    
    subgraph "Per-Crossing Metrics"
        QueueMetric["get_lane_queue_len()<br/>→ average queue length"]
        WaitMetric["get_lane_wait_time()<br/>→ average wait time"]
        DelayMetric["get_lane_delay_time()<br/>→ average delay time"]
        PressureMetric["get_pressure()<br/>→ in-out pressure"]
    end
    
    subgraph "Reward Computation"
        WeightedSum["Weighted sum:<br/>queue_len * -queue +<br/>wait_time * -wait +<br/>delay_time * -delay +<br/>pressure * -pressure"]
    end
    
    subgraph "Aggregation"
        CentralizedCheck{"use_centralized_reward?"}
        PerCrossing["Per-crossing rewards<br/>Dict[str, float]"]
        GlobalSum["Global reward<br/>sum(rewards)"]
    end
    
    SumoReward --> QueueMetric
    SumoReward --> WaitMetric
    SumoReward --> DelayMetric
    SumoReward --> PressureMetric
    
    QueueMetric --> WeightedSum
    WaitMetric --> WeightedSum
    DelayMetric --> WeightedSum
    PressureMetric --> WeightedSum
    
    WeightedSum --> CentralizedCheck
    CentralizedCheck -->|"True"| GlobalSum
    CentralizedCheck -->|"False"| PerCrossing
```

**Reward Type Details:**

| Reward Type | Metric Source | Computation | Typical Weight |
|-------------|---------------|-------------|----------------|
| `queue_len` | `cross.get_lane_queue_len()` | `-avg(queue_lengths)` | Negative (penalize queues) |
| `wait_time` | `cross.get_lane_wait_time()` | `-avg(wait_times)` | Negative (penalize waiting) |
| `delay_time` | `cross.get_lane_delay_time()` | `-avg(delay_times)` | Negative (penalize delays) |
| `pressure` | `cross.get_pressure()` | `-pressure` | Negative (penalize imbalance) |

**Configuration:**

The reward types are specified in the environment configuration with weights:

```yaml
reward_type:
  queue_len: 1.0     # Weight for queue length penalty
  wait_time: 0.0     # Weight for wait time penalty (disabled)
  delay_time: 0.0    # Weight for delay time penalty (disabled)
  pressure: 0.0      # Weight for pressure penalty (disabled)
use_centralized_reward: true
```

**Code Flow:**

The `_to_agent_processor()` method [smartcross/envs/reward/sumo_reward.py:38-56]() iterates through all crossings and:

1. Initializes reward dictionary: `reward = {k: 0 for k in self._env.crosses.keys()}`
2. For each enabled reward type, queries the corresponding `Crossing` method
3. Computes lane-level averages using `np.average()`
4. Applies configured weight (negative to penalize)
5. Accumulates to crossing's reward
6. If centralized, returns `sum(reward.values())`; otherwise returns dict

**Sources:** [smartcross/envs/reward/sumo_reward.py:10-61]()

### Reward Type Implementations

**Queue Length (`queue_len`):**
- Queries `cross.get_lane_queue_len()` which returns vehicles halted or moving slowly
- Averaged across all incoming lanes
- Negated and weighted: `reward[k] += weight * -queue_len`
- **Purpose:** Minimize traffic congestion

**Wait Time (`wait_time`):**
- Queries `cross.get_lane_wait_time()` which returns cumulative waiting duration
- Averaged across all incoming lanes
- Negated and weighted: `reward[k] += weight * -wait_time`
- **Purpose:** Minimize vehicle delays at intersections

**Delay Time (`delay_time`):**
- Queries `cross.get_lane_delay_time()` which compares actual vs ideal travel time
- Averaged across all incoming lanes
- Negated and weighted: `reward[k] += weight * -delay_time`
- **Purpose:** Minimize overall travel time degradation

**Pressure (`pressure`):**
- Queries `cross.get_pressure()` which computes difference between incoming and outgoing vehicles
- Not averaged (single scalar per crossing)
- Negated and weighted: `reward[k] += weight * -pressure`
- **Purpose:** Balance traffic flow through intersection

**Sources:** [smartcross/envs/reward/sumo_reward.py:42-53]()

## CityFlow Reward Implementation

CityFlow environments implement reward computation inline within the `CityflowEnv` class rather than using separate components.

**Title: CityFlow Reward Architecture**

```mermaid
graph TB
    CityflowEnv["CityflowEnv"]
    GetReward["_get_reward()"]
    CFEngine["cityflow.Engine"]
    
    subgraph "Metrics Query"
        WaitingVehicles["get_lane_waiting_vehicle_count()<br/>Dict[lane_id, count]"]
    end
    
    subgraph "Per-Crossing Computation"
        InRoads["Sum waiting vehicles<br/>in incoming roads"]
        OutRoads["Sum waiting vehicles<br/>in outgoing roads"]
        Pressure["Pressure = in - out"]
    end
    
    subgraph "Aggregation"
        CrossingRewards["reward[cross] = -pressure"]
        GlobalReward["sum(reward.values())"]
    end
    
    CityflowEnv --> GetReward
    GetReward --> CFEngine
    CFEngine --> WaitingVehicles
    
    WaitingVehicles --> InRoads
    WaitingVehicles --> OutRoads
    InRoads --> Pressure
    OutRoads --> Pressure
    Pressure --> CrossingRewards
    CrossingRewards --> GlobalReward
```

**Implementation:**

The `_get_reward()` method [smartcross/envs/cityflow_env.py:146-160]() computes a pressure-based reward:

1. **Initialize:** Create reward dict for all crossings
2. **Query metrics:** Call `self._eng.get_lane_waiting_vehicle_count()`
3. **Per-crossing calculation:**
   - Sum waiting vehicles on incoming roads (`cross_reward += v`)
   - Subtract waiting vehicles on outgoing roads (`cross_reward -= v`)
   - Negate result: `reward[cross] = -cross_reward`
4. **Return:** Dictionary of per-crossing rewards

**Key Differences from SUMO:**
- Only implements pressure-based reward (no queue length, wait time, or delay time options)
- Uses waiting vehicle count instead of generic lane metrics
- No separate runner/core separation
- Always computes per-crossing rewards (aggregated in `step()`)

**Sources:** [smartcross/envs/cityflow_env.py:146-160]()

## Reward Computation During Episode Execution

**Title: Reward Computation Sequence**

```mermaid
sequenceDiagram
    participant Env as "SumoEnv/CityflowEnv"
    participant RewardRunner as "SumoRewardRunner<br/>(SUMO only)"
    participant RewardCore as "SumoReward<br/>(SUMO only)"
    participant Crossings as "Crossing objects"
    participant CFEngine as "CityFlow Engine<br/>(CityFlow only)"
    
    Note over Env,CFEngine: Episode Step (after action execution)
    
    alt SUMO Environment
        Env->>RewardRunner: get()
        RewardRunner->>RewardCore: _to_agent_processor()
        
        loop For each crossing
            RewardCore->>Crossings: get_lane_queue_len()
            Crossings-->>RewardCore: lane queues
            RewardCore->>Crossings: get_lane_wait_time()
            Crossings-->>RewardCore: lane wait times
            RewardCore->>Crossings: get_lane_delay_time()
            Crossings-->>RewardCore: lane delays
            RewardCore->>Crossings: get_pressure()
            Crossings-->>RewardCore: pressure value
            
            RewardCore->>RewardCore: Compute weighted sum
        end
        
        RewardCore-->>RewardRunner: reward (scalar or dict)
        RewardRunner->>RewardRunner: Accumulate to _final_eval_reward
        RewardRunner-->>Env: reward
    end
    
    alt CityFlow Environment
        Env->>Env: _get_reward()
        Env->>CFEngine: get_lane_waiting_vehicle_count()
        CFEngine-->>Env: waiting vehicle counts
        
        loop For each crossing
            Env->>Env: Sum in_road waiting vehicles
            Env->>Env: Sum out_road waiting vehicles
            Env->>Env: Compute pressure = in - out
            Env->>Env: reward[cross] = -pressure
        end
        
        Env-->>Env: reward dict
    end
    
    Note over Env: Return reward in step() timestep
```

**Sources:** [smartcross/envs/reward/sumo_reward_runner.py:30-33](), [smartcross/envs/reward/sumo_reward.py:38-56](), [smartcross/envs/cityflow_env.py:146-160]()

## Centralized vs Distributed Rewards

The SUMO implementation supports two reward aggregation modes:

**Centralized Reward (`use_centralized_reward: true`):**
- Single global reward computed as sum of all crossing rewards
- Used for single-agent training where one policy controls all traffic lights
- Encourages global traffic optimization
- Implementation: `reward = sum(reward.values())` [smartcross/envs/reward/sumo_reward.py:54-55]()
- Reward shape: `(1,)` [smartcross/envs/reward/sumo_reward.py:33]()

**Distributed Reward (`use_centralized_reward: false`):**
- Individual reward per crossing
- Used for multi-agent training where each traffic light has its own policy
- Encourages local optimization with potential emergent coordination
- Implementation: Return reward dict directly
- **Note:** Currently marked as `NotImplementedError` [smartcross/envs/reward/sumo_reward.py:35]()

**Sources:** [smartcross/envs/reward/sumo_reward.py:31-36](), [smartcross/envs/reward/sumo_reward.py:54-56]()

## Configuration

### SUMO Reward Configuration

Reward configuration is specified in environment YAML files:

```yaml
reward:
  reward_type:
    queue_len: 1.0      # Enable queue length penalty with weight 1.0
    wait_time: 0.0      # Disable wait time penalty
    delay_time: 0.0     # Disable delay time penalty  
    pressure: 0.0       # Disable pressure penalty
  use_centralized_reward: true  # Single global reward
```

**Validation:**
- All reward types must be in `ALL_REWARD_TYPE = {'queue_len', 'wait_time', 'delay_time', 'pressure'}` [smartcross/envs/reward/sumo_reward.py:7]()
- Config validated via assertion: `assert set(self._reward_type.keys()).issubset(ALL_REWARD_TYPE)` [smartcross/envs/reward/sumo_reward.py:30]()

**Multiple Reward Types:**
Rewards can be combined by enabling multiple types with non-zero weights:

```yaml
reward_type:
  queue_len: 0.5      # 50% weight on queue length
  wait_time: 0.3      # 30% weight on wait time
  pressure: 0.2       # 20% weight on pressure
```

### CityFlow Reward Configuration

CityFlow environments use a fixed pressure-based reward with no configuration options. The reward is always computed as the negative pressure (incoming - outgoing waiting vehicles).

**Sources:** [smartcross/envs/reward/sumo_reward.py:7-36](), [smartcross/envs/cityflow_env.py:146-160]()

## Reward Space Definition

The reward space is defined as part of the environment's Gym interface:

**SUMO:**
- Defined in `SumoReward._init()` via `self._value` [smartcross/envs/reward/sumo_reward.py:36]()
- Range: `[-inf, inf]` (unbounded)
- Type: `float`
- Shape: `(1,)` for centralized rewards

**CityFlow:**
- Defined in `CityflowEnv._init_info()` [smartcross/envs/cityflow_env.py:118]()
- `self._reward_space = gym.spaces.Box(low=-float('inf'), high=0, shape=(1,), dtype=np.float32)`
- Range: `[-inf, 0]` (non-positive)
- Type: `np.float32`
- Shape: `(1,)`

**Sources:** [smartcross/envs/reward/sumo_reward.py:36](), [smartcross/envs/cityflow_env.py:118]()

## Summary

**Title: Reward System Component Mapping**

```mermaid
graph LR
    subgraph "SUMO Path"
        SumoEnvStep["SumoEnv.step()"]
        SRRunner["SumoRewardRunner.get()"]
        SRCore["SumoReward._to_agent_processor()"]
        CrossingMethods["Crossing.get_lane_*()"]
    end
    
    subgraph "CityFlow Path"
        CFEnvStep["CityflowEnv.step()"]
        CFGetReward["CityflowEnv._get_reward()"]
        CFEngineAPI["Engine.get_lane_waiting_vehicle_count()"]
    end
    
    subgraph "Reward Types"
        QueueLen["queue_len"]
        WaitTime["wait_time"]
        DelayTime["delay_time"]
        Pressure["pressure"]
    end
    
    SumoEnvStep --> SRRunner
    SRRunner --> SRCore
    SRCore --> CrossingMethods
    SRCore --> QueueLen
    SRCore --> WaitTime
    SRCore --> DelayTime
    SRCore --> Pressure
    
    CFEnvStep --> CFGetReward
    CFGetReward --> CFEngineAPI
    CFGetReward --> Pressure
    
    style SRRunner fill:#e1f5ff
    style SRCore fill:#ffe1e1
    style CFGetReward fill:#e1ffe1
```

The reward system provides flexible traffic performance evaluation:

- **SUMO**: Modular architecture with `SumoRewardRunner` and `SumoReward`, supporting four reward types (queue length, wait time, delay time, pressure) with configurable weights
- **CityFlow**: Inline implementation with fixed pressure-based reward
- **Aggregation**: SUMO supports centralized (global) or distributed (per-crossing) rewards
- **Extensibility**: New reward types can be added to `SumoReward` by implementing metric queries and adding to `ALL_REWARD_TYPE`

**Sources:** [smartcross/envs/reward/sumo_reward.py:1-61](), [smartcross/envs/reward/sumo_reward_runner.py:1-37](), [smartcross/envs/cityflow_env.py:146-160]()

---

# Page: Policies

# Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.style.yapf](.style.yapf)
- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/sumo_eval](entry/sumo_eval)
- [format.sh](format.sh)
- [smartcross/policy/__init__.py](smartcross/policy/__init__.py)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)

</details>



This page provides an overview of the policy system in DI-smartcross, which implements decision-making strategies for traffic signal control. Policies determine which traffic signal phases to activate at each decision point based on observed traffic conditions.

For detailed information about baseline policies (RandomPolicy, FixedPolicy), see [Baseline Policies](#3.1). For RL algorithm implementations (DQN, PPO, Rainbow), see [RL Policies](#3.2). For neural network model architectures, see [Model Architectures](#3.3).

For information about how policies are configured, see [Policy Configuration](#5.3). For training pipelines that use these policies, see [Training Pipeline](#4.1).

## Policy Types

DI-smartcross supports two categories of policies:

| Policy Category | Implementations | Purpose | Use Case |
|-----------------|-----------------|---------|----------|
| **Baseline Policies** | `RandomPolicy`, `FixedPolicy` | Simple heuristic strategies | Benchmarking, baseline comparison |
| **RL Policies** | `DQN`, `PPO`, `Rainbow` | Learned neural network policies | Adaptive traffic control, optimization |

**Baseline policies** provide deterministic or random control strategies that require no training. They serve as performance baselines for comparing learned policies.

**RL policies** use deep reinforcement learning algorithms from DI-engine to learn optimal control strategies through interaction with traffic simulation environments.

Sources: [smartcross/policy/default_policy.py:10-90](), [entry/sumo_eval:19-50]()

## Policy Integration Architecture

```mermaid
graph TB
    subgraph "DI-engine Framework"
        PolicyRegistry["POLICY_REGISTRY"]
        CreatePolicy["create_policy()"]
        DIEnginePolicy["DI-engine Policy Base"]
    end
    
    subgraph "DI-smartcross Policies"
        RandomPolicy["RandomPolicy<br/>@register('smartcross_random')"]
        FixedPolicy["FixedPolicy<br/>@register('smartcross_fix')"]
        DQNPolicy["DQN Policy<br/>via DI-engine"]
        PPOPolicy["PPO Policy<br/>via DI-engine"]
        RainbowPolicy["Rainbow Policy<br/>via DI-engine"]
    end
    
    subgraph "Environment System"
        EnvManager["Environment Manager"]
        ActionSpace["action_space<br/>MultiDiscrete"]
        ObsSpace["observation_space"]
    end
    
    subgraph "Execution Components"
        Collector["Collector<br/>data collection"]
        Learner["Learner<br/>policy updates"]
        Evaluator["Evaluator<br/>performance assessment"]
    end
    
    PolicyRegistry --> RandomPolicy
    PolicyRegistry --> FixedPolicy
    CreatePolicy --> DQNPolicy
    CreatePolicy --> PPOPolicy
    CreatePolicy --> RainbowPolicy
    
    DIEnginePolicy --> DQNPolicy
    DIEnginePolicy --> PPOPolicy
    DIEnginePolicy --> RainbowPolicy
    
    ActionSpace --> RandomPolicy
    ActionSpace --> FixedPolicy
    
    RandomPolicy --> Evaluator
    FixedPolicy --> Evaluator
    DQNPolicy --> Collector
    DQNPolicy --> Learner
    DQNPolicy --> Evaluator
    PPOPolicy --> Collector
    PPOPolicy --> Learner
    PPOPolicy --> Evaluator
    RainbowPolicy --> Collector
    RainbowPolicy --> Learner
    RainbowPolicy --> Evaluator
    
    Collector --> EnvManager
    Evaluator --> EnvManager
```

**Diagram: Policy Integration in DI-smartcross**

Policies integrate with the system through two paths:

1. **Baseline policies** (`RandomPolicy`, `FixedPolicy`) are registered directly with `POLICY_REGISTRY` and instantiated with the environment's action space
2. **RL policies** are created through DI-engine's `create_policy()` function, which handles neural network instantiation and training infrastructure

All policies interact with the `Environment Manager` through the `Collector` (for training) and `Evaluator` (for assessment).

Sources: [smartcross/policy/default_policy.py:10-90](), [entry/sumo_eval:36-49](), [entry/cityflow_eval:36-48]()

## Policy Interface

### Common Methods

All policies implement a common interface for interaction with the environment system:

| Method | Signature | Purpose | Required |
|--------|-----------|---------|----------|
| `__init__()` | `__init__(act_space)` or via config | Initialize policy with action space or configuration | Yes |
| `forward()` | `forward(data: Dict) -> Dict[int, Dict]` | Generate actions for given observations | Yes |
| `reset()` | `reset(*args, **kwargs) -> None` | Reset internal state between episodes | Yes |
| `default_config()` | `default_config() -> EasyDict` | Return default configuration | Baseline only |
| `load_state_dict()` | `load_state_dict(state_dict)` | Load trained model weights | RL only |

### Forward Method Contract

The `forward()` method receives a dictionary mapping environment IDs to observation data and returns a dictionary mapping environment IDs to action dictionaries:

```python
# Input format
data = {
    env_id_0: {'obs': observation_tensor, ...},
    env_id_1: {'obs': observation_tensor, ...},
}

# Output format
output = {
    env_id_0: {'action': [torch.LongTensor([action_0]), ...]},
    env_id_1: {'action': [torch.LongTensor([action_1]), ...]},
}
```

Each action is a list of `torch.LongTensor` values, one per traffic signal (crossing). The action values correspond to phase indices in the environment's action space.

Sources: [smartcross/policy/default_policy.py:26-32](), [smartcross/policy/default_policy.py:77-83]()

## Policy Lifecycle

```mermaid
sequenceDiagram
    participant Entry as "Entry Point<br/>(sumo_train/eval)"
    participant Registry as "POLICY_REGISTRY"
    participant CreatePol as "create_policy()"
    participant Policy as "Policy Instance"
    participant EnvMgr as "Environment Manager"
    participant Worker as "Collector/Evaluator"
    
    Note over Entry,Worker: Initialization Phase
    Entry->>Entry: "Parse args & config"
    alt Baseline Policy (random/fix)
        Entry->>EnvMgr: "get action_space"
        EnvMgr-->>Entry: "MultiDiscrete action_space"
        Entry->>Registry: "Policy = POLICY_REGISTRY['smartcross_random/fix']"
        Registry-->>Entry: "Policy class"
        Entry->>Policy: "policy = Policy(action_space)"
    else RL Policy (dqn/ppo/rainbow)
        Entry->>CreatePol: "create_policy(cfg.policy)"
        CreatePol-->>Entry: "policy instance"
        opt Load Checkpoint
            Entry->>Policy: "policy.load_state_dict(state_dict)"
        end
        Entry->>Policy: "policy = policy.eval_mode"
    end
    
    Note over Entry,Worker: Episode Execution
    Entry->>Worker: "Create Collector/Evaluator(policy)"
    Worker->>Policy: "reset()"
    loop Each Decision Step
        Worker->>EnvMgr: "Get observations"
        EnvMgr-->>Worker: "obs_dict"
        Worker->>Policy: "forward(obs_dict)"
        Policy->>Policy: "Process observations"
        Policy-->>Worker: "action_dict"
        Worker->>EnvMgr: "step(actions)"
        EnvMgr-->>Worker: "next_obs, reward, done"
    end
    
    Note over Entry,Worker: Cleanup Phase
    Worker->>Worker: "Aggregate metrics"
    Worker->>Entry: "Return eval_reward"
    Entry->>EnvMgr: "close()"
```

**Diagram: Policy Lifecycle During Evaluation**

The lifecycle differs between baseline and RL policies:

1. **Baseline policies** are instantiated directly with the action space from the environment
2. **RL policies** are created through DI-engine's factory pattern and optionally loaded from checkpoints
3. Both types implement the same `forward()` interface for generating actions
4. The `reset()` method is called at the start of each episode to clear internal state

Sources: [entry/sumo_eval:36-60](), [entry/cityflow_eval:36-53]()

## Policy Selection in Entry Points

### Command-Line Policy Selection

Entry points support policy selection via command-line arguments:

```bash
# SUMO evaluation with different policies
python entry/sumo_eval -e env_config.yaml -p random    # RandomPolicy
python entry/sumo_eval -e env_config.yaml -p fix       # FixedPolicy
python entry/sumo_eval -e env_config.yaml -p dqn       # DQN (RL)
python entry/sumo_eval -e env_config.yaml -p rainbow   # Rainbow (RL)
python entry/sumo_eval -e env_config.yaml -p ppo       # PPO (RL)

# CityFlow evaluation
python entry/cityflow_eval -e env_config.json -p fix   # FixedPolicy
python entry/cityflow_eval -e env_config.json -p dqn   # DQN (RL)
python entry/cityflow_eval -e env_config.json -p ppo   # PPO (RL)
```

### Policy Type Configuration

The policy type is set through configuration merging:

| Policy Type | Config Modification | Creation Method |
|-------------|---------------------|-----------------|
| `random` | `create_config.policy['type'] = 'smartcross_random'` | Direct instantiation |
| `fix` | `create_config.policy['type'] = 'smartcross_fix'` | Direct instantiation |
| `dqn` | Uses config from file | `create_policy()` |
| `ppo` | Uses config from file | `create_policy()` |
| `rainbow` | Uses config from file | `create_policy()` |

Sources: [entry/sumo_eval:19-50](), [entry/cityflow_eval:17-48]()

## Policy Registry System

### Registration Decorators

Baseline policies are registered with DI-engine's policy registry using decorators:

```python
@POLICY_REGISTRY.register('smartcross_random')
class RandomPolicy():
    # ... implementation
    
@POLICY_REGISTRY.register('smartcross_fix')
class FixedPolicy():
    # ... implementation
```

This registration allows policies to be instantiated by name through the configuration system. RL policies (DQN, PPO, Rainbow) are already registered within DI-engine and accessed through the standard `create_policy()` interface.

### Policy Discovery

The policy module exports baseline policies for easy access:

```python
from smartcross.policy import RandomPolicy, FixedPolicy
```

RL policies are accessed through DI-engine's policy creation system and do not require direct imports.

Sources: [smartcross/policy/default_policy.py:10-11](), [smartcross/policy/default_policy.py:54-55](), [smartcross/policy/__init__.py:1]()

## Code Entity Reference

```mermaid
graph LR
    subgraph "File: smartcross/policy/default_policy.py"
        RandomPolicyClass["RandomPolicy<br/>class (lines 11-38)"]
        FixedPolicyClass["FixedPolicy<br/>class (lines 55-89)"]
        GetRandomFunc["get_random_sample_func()<br/>function (lines 41-51)"]
    end
    
    subgraph "File: smartcross/policy/__init__.py"
        PolicyExports["Exports:<br/>RandomPolicy, FixedPolicy"]
    end
    
    subgraph "File: entry/sumo_eval"
        SumoEvalMain["main()<br/>function (lines 18-60)"]
        SumoEvalCLI["CLI parser<br/>(lines 64-76)"]
    end
    
    subgraph "File: entry/cityflow_eval"
        CFEvalMain["main()<br/>function (lines 17-53)"]
        CFEvalCLI["CLI parser<br/>(lines 57-68)"]
    end
    
    subgraph "External: DI-engine"
        DIRegistry["POLICY_REGISTRY"]
        DICreatePolicy["create_policy()"]
    end
    
    RandomPolicyClass --> PolicyExports
    FixedPolicyClass --> PolicyExports
    
    RandomPolicyClass -.registered with.-> DIRegistry
    FixedPolicyClass -.registered with.-> DIRegistry
    
    PolicyExports -.imported by.-> SumoEvalMain
    PolicyExports -.imported by.-> CFEvalMain
    
    DICreatePolicy -.used by.-> SumoEvalMain
    DICreatePolicy -.used by.-> CFEvalMain
    
    SumoEvalCLI --> SumoEvalMain
    CFEvalCLI --> CFEvalMain
```

**Diagram: Code Entity Mapping for Policy System**

This diagram maps natural language concepts to specific code entities:

- **RandomPolicy class**: [smartcross/policy/default_policy.py:11-38]()
- **FixedPolicy class**: [smartcross/policy/default_policy.py:55-89]()
- **Policy exports**: [smartcross/policy/__init__.py:1]()
- **SUMO evaluation entry point**: [entry/sumo_eval:18-60]()
- **CityFlow evaluation entry point**: [entry/cityflow_eval:17-53]()
- **Policy registry decorator**: [smartcross/policy/default_policy.py:10](), [smartcross/policy/default_policy.py:54]()

Sources: [smartcross/policy/default_policy.py:1-90](), [smartcross/policy/__init__.py:1](), [entry/sumo_eval:1-78](), [entry/cityflow_eval:1-69]()

## Multi-Environment Support

Policies in DI-smartcross operate across multiple parallel environments simultaneously. The `forward()` method receives observations from all active environment instances and returns actions for each:

```python
# Example: forward() with 3 parallel environments
data = {
    0: {'obs': env_0_observation},  # Environment 0
    1: {'obs': env_1_observation},  # Environment 1  
    2: {'obs': env_2_observation},  # Environment 2
}

output = policy.forward(data)
# Returns actions for all 3 environments
```

This batched processing is essential for efficient parallel training and evaluation. During training, the `Collector` typically manages 15 parallel environments ([Diagram 2 in high-level architecture]()), while the `Evaluator` uses a configurable number (default 1-5).

Sources: [smartcross/policy/default_policy.py:26-32](), [entry/sumo_eval:31-34]()

---

# Page: Baseline Policies

# Baseline Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/sumo_eval](entry/sumo_eval)
- [smartcross/envs/tests/test_cityflow_env.py](smartcross/envs/tests/test_cityflow_env.py)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)
- [smartcross/policy/tests/test_policy.py](smartcross/policy/tests/test_policy.py)

</details>



## Purpose and Scope

This page documents the baseline policy implementations in DI-smartcross: `RandomPolicy` and `FixedPolicy`. These policies serve as benchmarks for evaluating the performance of reinforcement learning algorithms. They provide deterministic reference points that help assess whether learned policies are actually improving traffic signal control beyond trivial strategies.

For information about RL-based policies (DQN, PPO, Rainbow), see [RL Policies](#3.2). For details on model architectures used by RL policies, see [Model Architectures](#3.3).

**Sources:** [smartcross/policy/default_policy.py:1-90]()

---

## Overview

DI-smartcross provides two baseline policies for benchmarking:

| Policy | Registry Name | Behavior | Use Case |
|--------|---------------|----------|----------|
| `RandomPolicy` | `smartcross_random` | Randomly samples actions from the action space | Lower bound baseline; tests environment stability |
| `FixedPolicy` | `smartcross_fix` | Cycles through all actions in sequential order | Deterministic baseline; tests phase cycling performance |

Both policies implement a minimal interface compatible with DI-engine's policy framework, allowing them to be used interchangeably with RL policies in training and evaluation scripts.

**Sources:** [smartcross/policy/default_policy.py:10-89]()

---

## Policy Architecture

```mermaid
classDiagram
    class POLICY_REGISTRY {
        <<registry>>
        +register(name)
    }
    
    class RandomPolicy {
        +config: dict
        -_act_space: Any
        +__init__(act_space)
        +reset()
        +get_random_action() List
        +forward(data) Dict
        +default_config() EasyDict
    }
    
    class FixedPolicy {
        +config: dict
        -_act_space: Any
        -_nvec: ndarray
        -_last_act: Dict
        +__init__(act_space)
        +reset()
        +get_next_action(i) List
        +forward(data) Dict
        +default_config() EasyDict
    }
    
    class ActionSpace {
        <<gym.spaces.MultiDiscrete>>
        +nvec: ndarray
        +shape: tuple
        +sample() ndarray
    }
    
    POLICY_REGISTRY ..> RandomPolicy : "registers as\n'smartcross_random'"
    POLICY_REGISTRY ..> FixedPolicy : "registers as\n'smartcross_fix'"
    RandomPolicy --> ActionSpace : "uses"
    FixedPolicy --> ActionSpace : "uses"
```

**Diagram: Baseline Policy Class Structure**

Both policies are registered with DI-engine's `POLICY_REGISTRY` and accept a `gym.spaces.MultiDiscrete` action space during initialization. The action space defines the number of possible actions for each traffic light in the environment.

**Sources:** [smartcross/policy/default_policy.py:7-89]()

---

## RandomPolicy Implementation

### Class Definition

`RandomPolicy` is registered as `'smartcross_random'` in the policy registry and provides random action selection for benchmarking purposes.

```mermaid
graph TD
    Init["RandomPolicy.__init__(act_space)"]
    Store["Store _act_space"]
    Forward["forward(data)"]
    GetRandom["get_random_action()"]
    Sample["_act_space.sample()"]
    Convert["Convert to LongTensor list"]
    Output["Return action dict"]
    
    Init --> Store
    Forward --> GetRandom
    GetRandom --> Sample
    Sample --> Convert
    Convert --> Output
```

**Diagram: RandomPolicy Action Generation Flow**

**Sources:** [smartcross/policy/default_policy.py:10-38]()

### Key Methods

#### `__init__(act_space: Any)`
Initializes the policy with the environment's action space [smartcross/policy/default_policy.py:15-16]().

#### `get_random_action() -> List`
Generates a random action by:
1. Sampling from `_act_space` using the gym interface
2. Converting each action component to a `torch.LongTensor`
3. Wrapping each value in a list format expected by the environment

[smartcross/policy/default_policy.py:21-24]()

#### `forward(data: Dict) -> Dict[int, Dict]`
Main policy interface that:
- Accepts a dictionary of observations keyed by environment ID
- Generates random actions for each environment
- Returns actions in the format `{env_id: {'action': action_list}}`

[smartcross/policy/default_policy.py:26-32]()

#### `reset(*args, **kwargs)`
No-op method for interface compatibility [smartcross/policy/default_policy.py:18-19]().

### Helper Function

The module also provides `get_random_sample_func(act_space)` which returns a closure function for random sampling. This functional approach is used in some evaluation contexts [smartcross/policy/default_policy.py:41-51]().

**Sources:** [smartcross/policy/default_policy.py:10-51]()

---

## FixedPolicy Implementation

### Class Definition

`FixedPolicy` is registered as `'smartcross_fix'` and cycles through all possible actions in a deterministic sequential order. This provides a more structured baseline than random selection.

```mermaid
graph TD
    Init["FixedPolicy.__init__(act_space)"]
    Store["Store _act_space, _nvec"]
    InitDict["Initialize _last_act = {}"]
    Forward["forward(data)"]
    GetNext["get_next_action(env_id)"]
    Check{{"env_id in\n_last_act?"}}
    InitZero["action = zeros"]
    Increment["action = _last_act[i] + 1"]
    Wrap["action[action >= _nvec] = 0"]
    UpdateState["_last_act[i] = action"]
    Convert["Convert to LongTensor list"]
    Output["Return action dict"]
    
    Init --> Store
    Store --> InitDict
    Forward --> GetNext
    GetNext --> Check
    Check -->|No| InitZero
    Check -->|Yes| Increment
    InitZero --> UpdateState
    Increment --> Wrap
    Wrap --> UpdateState
    UpdateState --> Convert
    Convert --> Output
```

**Diagram: FixedPolicy Sequential Action Generation**

**Sources:** [smartcross/policy/default_policy.py:54-89]()

### Key Attributes

- `_act_space`: The gym MultiDiscrete action space
- `_nvec`: Array of maximum values for each action dimension (extracted from action space)
- `_last_act`: Dictionary mapping environment IDs to their last action, enabling per-environment state tracking

[smartcross/policy/default_policy.py:59-62]()

### Key Methods

#### `__init__(act_space: Any)`
Initializes the policy with:
- Action space reference
- Extracted `nvec` bounds for each action dimension
- Empty `_last_act` dictionary for tracking state

[smartcross/policy/default_policy.py:59-62]()

#### `get_next_action(i: int) -> List`
Generates the next action for environment `i` by:
1. **First call**: Returns zeros (all traffic lights to first phase)
2. **Subsequent calls**: Increments previous action element-wise
3. **Wraparound**: When any dimension reaches its maximum (`_nvec`), wraps to 0
4. **State update**: Stores current action in `_last_act[i]`
5. **Conversion**: Converts to list of `torch.LongTensor`

[smartcross/policy/default_policy.py:67-75]()

#### `forward(data: Dict) -> Dict[int, Dict]`
Identical interface to `RandomPolicy`, iterating through environment IDs and generating sequential actions for each [smartcross/policy/default_policy.py:77-83]().

#### `reset(*args, **kwargs)`
Clears the `_last_act` dictionary, resetting all environments to start from action zero on the next forward call [smartcross/policy/default_policy.py:64-65]().

**Sources:** [smartcross/policy/default_policy.py:54-89]()

---

## Usage in Evaluation Scripts

Both baseline policies can be used in evaluation scripts through command-line arguments, making them interchangeable with RL policies for benchmarking.

### SUMO Evaluation

```mermaid
graph LR
    CLI["sumo_eval command"]
    ArgParser["argparse"]
    PolicyType{{"policy_type?"}}
    CreateRandom["RandomPolicy(action_space)"]
    CreateFixed["FixedPolicy(action_space)"]
    CreateRL["create_policy(cfg)"]
    Evaluator["InteractionSerialEvaluator"]
    
    CLI --> ArgParser
    ArgParser --> PolicyType
    PolicyType -->|"'random'"| CreateRandom
    PolicyType -->|"'fix'"| CreateFixed
    PolicyType -->|"'dqn'/'ppo'/etc"| CreateRL
    CreateRandom --> Evaluator
    CreateFixed --> Evaluator
    CreateRL --> Evaluator
```

**Diagram: Policy Selection in Evaluation Pipeline**

**Sources:** [entry/sumo_eval:1-78]()

#### Command Line Interface

The `sumo_eval` script accepts baseline policies via the `--policy-type` argument:

```bash
# Random policy evaluation
./entry/sumo_eval -e path/to/env_config.yaml -p random

# Fixed policy evaluation
./entry/sumo_eval -e path/to/env_config.yaml -p fix

# RL policy evaluation for comparison
./entry/sumo_eval -e path/to/env_config.yaml -p dqn -c checkpoint.pth
```

**Policy Selection Logic** [entry/sumo_eval:19-49]():
1. If `policy_type` is `'random'` or `'fix'`, the script loads a minimal configuration
2. Creates the appropriate baseline policy with `evaluator_env.action_space`
3. Otherwise, creates an RL policy and loads checkpoint weights

### CityFlow Evaluation

The `cityflow_eval` script provides similar functionality but only supports `FixedPolicy` (not `RandomPolicy`):

```bash
# Fixed policy evaluation
./entry/cityflow_eval -e path/to/config.json -p fix

# RL policy evaluation for comparison
./entry/cityflow_eval -e path/to/config.json -p dqn -c checkpoint.pth
```

**Policy Selection Logic** [entry/cityflow_eval:21-42]():
- If `policy_type == 'fix'`, sets `create_config.policy['type'] = 'smartcross_fix'`
- Creates `FixedPolicy` instance with environment action space
- Otherwise creates RL policy with checkpoint loading

**Sources:** [entry/sumo_eval:18-60](), [entry/cityflow_eval:17-53]()

---

## Policy Interface Compatibility

Both baseline policies implement a minimal interface compatible with DI-engine's policy framework, allowing seamless integration with the training and evaluation pipeline.

### Standard Policy Interface

```mermaid
graph TB
    subgraph "Policy Interface"
        Forward["forward(data: Dict) → Dict"]
        Reset["reset()"]
        Config["default_config() → EasyDict"]
    end
    
    subgraph "Input Format"
        InputData["data = {env_id: obs}"]
    end
    
    subgraph "Output Format"
        OutputData["output = {env_id: {'action': action_list}}"]
    end
    
    subgraph "Action Format"
        ActionList["action_list = [LongTensor([v1]), LongTensor([v2]), ...]"]
    end
    
    InputData --> Forward
    Forward --> OutputData
    OutputData --> ActionList
```

**Diagram: Baseline Policy Input/Output Interface**

### Method Signatures

All baseline policies implement these methods:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `__init__` | `(act_space: Any) -> None` | Initialize with environment action space |
| `forward` | `(data: Dict) -> Dict[int, Dict]` | Generate actions for given observations |
| `reset` | `(*args, **kwargs) -> None` | Reset internal state (if any) |
| `default_config` | `() -> EasyDict` | Return default configuration dict |

### Action Format

Actions are returned as a list of `torch.LongTensor` objects, one per traffic light:
- **Single crossing**: `[LongTensor([phase_id])]`
- **Multiple crossings**: `[LongTensor([phase0]), LongTensor([phase1]), ...]`

This format matches the expected input for both SUMO and CityFlow environments [smartcross/policy/default_policy.py:23-24](), [smartcross/policy/default_policy.py:74-75]().

**Sources:** [smartcross/policy/default_policy.py:1-89]()

---

## Testing

Both policies are tested in the policy test suite to ensure correct behavior and compatibility with environments.

### Test Coverage

```mermaid
graph TD
    Setup["Setup: Load WJ3 env config"]
    CreateEnv["Create SumoEnv"]
    TestRandom["test_random_policy()"]
    TestFixed["test_fix_policy()"]
    
    subgraph "Random Policy Test"
        CreateRandom["policy = RandomPolicy(action_space)"]
        StepLoop1["10 step loop"]
        ValidateAction1["Validate action format"]
        ValidateLength1["Validate action length"]
    end
    
    subgraph "Fixed Policy Test"
        CreateFixed["policy = FixedPolicy(action_space)"]
        StepLoop2["10 step loop"]
        ValidateAction2["Validate action format"]
        ValidateSequence["Validate sequential cycling"]
    end
    
    Setup --> CreateEnv
    CreateEnv --> TestRandom
    CreateEnv --> TestFixed
    
    TestRandom --> CreateRandom
    CreateRandom --> StepLoop1
    StepLoop1 --> ValidateAction1
    ValidateAction1 --> ValidateLength1
    
    TestFixed --> CreateFixed
    CreateFixed --> StepLoop2
    StepLoop2 --> ValidateAction2
    ValidateAction2 --> ValidateSequence
```

**Diagram: Policy Test Flow**

### RandomPolicy Tests

[smartcross/policy/tests/test_policy.py:22-34]() validates:
- Action dictionary contains correct environment ID
- Action list length matches `env.action_space.nvec`
- Actions can be successfully applied to environment
- 10 consecutive steps execute without errors

### FixedPolicy Tests

[smartcross/policy/tests/test_policy.py:36-49]() validates:
- Action dictionary contains correct environment ID
- Action list length matches `env.action_space.nvec`
- Sequential cycling behavior: `action[0] == i % nvec[0]` for step `i`
- Actions can be successfully applied to environment
- 10 consecutive steps execute without errors

**Sources:** [smartcross/policy/tests/test_policy.py:1-50]()

---

## Performance Characteristics

### RandomPolicy

**Advantages:**
- Simple to implement and understand
- No internal state to manage
- Provides lower bound on expected performance
- Useful for testing environment stability

**Limitations:**
- No learning or adaptation
- Poor traffic flow efficiency
- High variance in performance across episodes

### FixedPolicy

**Advantages:**
- Deterministic and reproducible
- Systematic exploration of all phase combinations
- Provides structured baseline for comparison
- Better than random in some scenarios due to regular cycling

**Limitations:**
- No adaptation to traffic conditions
- May cycle through phases with no waiting vehicles
- Cannot prioritize heavily congested directions
- Performance depends on traffic patterns matching cycle timing

Both policies serve as sanity checks: if an RL policy cannot outperform these simple baselines, it indicates issues with the learning setup, reward function, or model architecture.

**Sources:** [smartcross/policy/default_policy.py:1-90]()

---

## Configuration

Both baseline policies use an empty configuration dictionary, as they require no hyperparameters beyond the action space:

```python
config = dict()
```

[smartcross/policy/default_policy.py:13](), [smartcross/policy/default_policy.py:57]()

The `default_config()` classmethod wraps this empty dict in an `EasyDict` with a `cfg_type` attribute for consistency with DI-engine's configuration system [smartcross/policy/default_policy.py:35-38](), [smartcross/policy/default_policy.py:86-89]().

**Sources:** [smartcross/policy/default_policy.py:13-38](), [smartcross/policy/default_policy.py:57-89]()

---

# Page: RL Policies

# RL Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [entry/cityflow_config/cityflow_grid_dqn_default_config.py](entry/cityflow_config/cityflow_grid_dqn_default_config.py)
- [entry/cityflow_config/cityflow_ppo_22_config.py](entry/cityflow_config/cityflow_ppo_22_config.py)
- [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py](entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents the Reinforcement Learning (RL) algorithms supported by DI-smartcross for traffic signal control, including DQN, PPO, and Rainbow DQN. It covers their configurations, parameters, and integration with the environment system. For baseline policies (RandomPolicy, FixedPolicy) used for benchmarking, see [Baseline Policies](#3.1). For neural network model architectures (VAC, SPVAC, DEVAC), see [Model Architectures](#3.3).

DI-smartcross leverages [DI-engine](https://github.com/opendilab/DI-engine) as its underlying RL framework, providing battle-tested implementations of these algorithms with traffic-specific configurations.

**Sources:** [README.md:62-65](), [README.md:23-25]()

## Supported RL Algorithms

DI-smartcross supports three primary RL algorithms for traffic signal control:

| Algorithm | Type | Key Features | Best Use Case |
|-----------|------|--------------|---------------|
| **DQN** | Off-policy, Value-based | Experience replay, target network, dueling architecture | Discrete action spaces, stable learning |
| **PPO** | On-policy, Policy gradient | Clipped objective, GAE, lower sample efficiency | Continuous or multi-discrete actions, stable convergence |
| **Rainbow DQN** | Off-policy, Value-based | Combines 6+ DQN improvements (dueling, prioritized replay, n-step, etc.) | Maximum performance, complex scenarios |

All algorithms support **multi-discrete action spaces** where each traffic crossing independently selects an action, enabling both single-agent (centralized) and multi-agent (distributed) control paradigms.

**Sources:** [README.md:62-65]()

## Algorithm Integration Architecture

```mermaid
graph TB
    subgraph "DI-engine Framework"
        Policy[Policy Interface]
        DQNImpl["DQN Implementation<br/>(md_dqn)"]
        PPOImpl["PPO Implementation<br/>(md_ppo)"]
        RainbowImpl["Rainbow Implementation<br/>(rainbow)"]
        
        Policy --> DQNImpl
        Policy --> PPOImpl
        Policy --> RainbowImpl
    end
    
    subgraph "DI-smartcross Configuration"
        DQNConfig["cityflow_grid_dqn_default_config.py<br/>sumo_wj3_dqn_default_config.py"]
        PPOConfig["cityflow_ppo_22_config.py<br/>sumo_arterial7_ppo_default_config.py"]
        RainbowConfig["Rainbow Config Files"]
    end
    
    subgraph "Environment Layer"
        SumoEnv["SumoEnv"]
        CityflowEnv["CityflowEnv"]
    end
    
    DQNConfig --> DQNImpl
    PPOConfig --> PPOImpl
    RainbowConfig --> RainbowImpl
    
    DQNImpl --> SumoEnv
    DQNImpl --> CityflowEnv
    PPOImpl --> SumoEnv
    PPOImpl --> CityflowEnv
    RainbowImpl --> SumoEnv
    RainbowImpl --> CityflowEnv
```

**Sources:** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:101-113](), [entry/cityflow_config/cityflow_ppo_22_config.py:82-94]()

## DQN (Deep Q-Network)

DQN is an off-policy value-based algorithm that learns a Q-function to estimate action values. DI-smartcross uses the **multi-discrete DQN (md_dqn)** variant from DI-engine, which handles independent action selection for multiple traffic crossings.

### Key Features

- **Experience Replay Buffer**: Stores transitions for off-policy learning with configurable size (typically 400,000 samples)
- **Target Network**: Separate network updated periodically for stable learning
- **Dueling Architecture**: Separates state value and action advantage estimation
- **Prioritized Experience Replay**: Samples important transitions more frequently
- **Epsilon-Greedy Exploration**: Decays from high exploration to exploitation

### Configuration Structure

```mermaid
graph LR
    Config[DQN Config Dict]
    
    Config --> EnvCfg["env:<br/>obs_type, episode_duration,<br/>collector/evaluator nums"]
    Config --> PolicyCfg["policy"]
    
    PolicyCfg --> ModelCfg["model:<br/>obs_shape, action_shape,<br/>dueling=True"]
    PolicyCfg --> LearnCfg["learn:<br/>batch_size, learning_rate,<br/>target_update_freq"]
    PolicyCfg --> CollectCfg["collect:<br/>n_sample, unroll_len"]
    PolicyCfg --> OtherCfg["other:<br/>eps (exploration),<br/>replay_buffer"]
    
    Config --> CreateCfg["create_config:<br/>env_manager type,<br/>policy import path"]
```

### DQN Configuration Parameters

| Parameter | Location | Typical Value | Description |
|-----------|----------|---------------|-------------|
| `obs_shape` | `policy.model` | 264 (CityFlow), varies | Flattened observation dimension |
| `action_shape` | `policy.model` | `[4] * 6` | List of action dims per crossing |
| `dueling` | `policy.model` | `True` | Enable dueling architecture |
| `priority` | `policy` | `True` | Enable prioritized replay |
| `nstep` | `policy` | 1 | N-step TD learning |
| `batch_size` | `policy.learn` | 64 | Training batch size |
| `learning_rate` | `policy.learn` | 1e-4 | Adam optimizer learning rate |
| `target_update_freq` | `policy.learn` | 100 | Steps between target network updates |
| `update_per_collect` | `policy.learn` | 200 | Training steps per data collection |
| `n_sample` | `policy.collect` | 600 | Samples collected per iteration |
| `eps.start` | `policy.other.eps` | 0.95 | Initial exploration rate |
| `eps.end` | `policy.other.eps` | 0.1 | Final exploration rate |
| `eps.decay` | `policy.other.eps` | 50000 | Decay steps |
| `replay_buffer_size` | `policy.other.replay_buffer` | 400000 | Maximum buffer capacity |

**Sources:** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117]()

### DQN Policy Creation

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant Registry as Policy Registry
    participant DIEngine as DI-engine
    participant Policy as md_dqn Policy
    participant Env as Environment
    
    Script->>Registry: Load config with import_names
    Registry->>DIEngine: Import 'dizoo.common.policy.md_dqn'
    DIEngine->>Policy: create_policy(cfg)
    Policy->>Policy: Initialize Q-network
    Policy->>Policy: Initialize target network
    Policy->>Policy: Initialize optimizer
    Script->>Env: Create collector/evaluator envs
    Script->>Policy: Attach to environments
    
    Note over Script,Policy: Ready for training loop
```

The policy type is specified in `create_config`:

```python
policy=dict(
    import_names=['dizoo.common.policy.md_dqn'],
    type='md_dqn',
)
```

**Sources:** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:109-112]()

## PPO (Proximal Policy Optimization)

PPO is an on-policy policy gradient algorithm that optimizes a surrogate objective with a clipped probability ratio. DI-smartcross uses **multi-discrete PPO (md_ppo)** which supports independent action distributions for each crossing.

### Key Features

- **Clipped Surrogate Objective**: Prevents large policy updates that could destabilize training
- **Generalized Advantage Estimation (GAE)**: Balances bias-variance tradeoff in advantage computation
- **On-policy Learning**: Uses fresh data from current policy (lower sample efficiency but more stable)
- **Value Function**: Learns both policy (actor) and value (critic) networks
- **Multiple Epochs**: Trains on collected batch multiple times before discarding

### Model Variants

PPO in DI-smartcross supports multiple neural network architectures via the `model_name` parameter:

| Model Name | Description | Configuration |
|------------|-------------|---------------|
| `vac` | Standard Value-Actor-Critic | Single encoder for both policy and value |
| `devac` | Different Encoder VAC | Separate encoders for policy and value heads |
| `spvac` | Specialized VAC | Custom architecture for traffic signals |

See [Model Architectures](#3.3) for detailed architecture specifications.

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:29](), [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py:29]()

### PPO Configuration Structure

```mermaid
graph LR
    Config[PPO Config Dict]
    
    Config --> EnvCfg["env:<br/>obs_type, durations,<br/>collector/evaluator nums"]
    Config --> PolicyCfg["policy"]
    
    PolicyCfg --> ModelCfg["model:<br/>obs_shape, action_shape,<br/>model_name (vac/devac/spvac)"]
    PolicyCfg --> LearnCfg["learn:<br/>epoch_per_collect,<br/>batch_size, clip_ratio,<br/>value_weight, entropy_weight"]
    PolicyCfg --> CollectCfg["collect:<br/>n_sample, unroll_len,<br/>discount_factor, gae_lambda"]
```

### PPO Configuration Parameters

| Parameter | Location | Typical Value | Description |
|-----------|----------|---------------|-------------|
| `model_name` | `policy` | `'vac'` | Neural network architecture |
| `obs_shape` | `policy.model` | 176 | Flattened observation dimension |
| `action_shape` | `policy.model` | `[4] * 4` | List of action dims per crossing |
| `continuous` | `policy` | `False` | Use discrete action space |
| `epoch_per_collect` | `policy.learn` | 4 | Training epochs per data batch |
| `batch_size` | `policy.learn` | 64 | Training batch size |
| `learning_rate` | `policy.learn` | 1e-4 | Adam optimizer learning rate |
| `value_weight` | `policy.learn` | 0.5 | Value loss coefficient |
| `entropy_weight` | `policy.learn` | 0.01 | Entropy bonus coefficient |
| `clip_ratio` | `policy.learn` | 0.2 | PPO clip parameter (ε) |
| `n_sample` | `policy.collect` | 600 | Samples collected per iteration |
| `unroll_len` | `policy.collect` | 1 | Trajectory segment length |
| `discount_factor` | `policy.collect` | 0.99 | Reward discount (γ) |
| `gae_lambda` | `policy.collect` | 0.95 | GAE parameter (λ) |

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:1-102]()

### PPO Policy Creation

The policy type is specified in `create_config`:

```python
policy=dict(
    import_names=['dizoo.common.policy.md_ppo'],
    type='md_ppo',
)
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:90-93]()

## Rainbow DQN

Rainbow DQN combines multiple DQN improvements into a single algorithm for state-of-the-art performance:

1. **Double DQN**: Reduces overestimation bias in Q-value updates
2. **Dueling Networks**: Separates value and advantage streams
3. **Prioritized Experience Replay**: Focuses on important transitions
4. **Multi-step Learning**: Uses n-step returns for faster propagation
5. **Distributional RL**: Models Q-value distributions (C51)
6. **Noisy Networks**: Learnable exploration parameters

Rainbow configurations in DI-smartcross follow the same structure as DQN but enable additional features. The exact configuration files are similar to DQN with extended parameters for distributional learning and noisy networks.

**Sources:** [README.md:62-63]()

## Multi-Discrete Action Space Support

A key feature of all RL policies in DI-smartcross is native support for **multi-discrete action spaces**, where each traffic crossing independently selects an action.

### Action Space Representation

```mermaid
graph TB
    subgraph "Single-Agent Mode"
        SA_Policy[Central Policy]
        SA_Action["Joint Action<br/>[a1, a2, ..., an]"]
        
        SA_Policy --> SA_Action
        SA_Action --> C1[Crossing 1]
        SA_Action --> C2[Crossing 2]
        SA_Action --> Cn[Crossing n]
    end
    
    subgraph "Multi-Agent Mode"
        MA_P1[Agent 1]
        MA_P2[Agent 2]
        MA_Pn[Agent n]
        
        MA_P1 --> C1_MA[Crossing 1]
        MA_P2 --> C2_MA[Crossing 2]
        MA_Pn --> Cn_MA[Crossing n]
    end
    
    subgraph "Action Space Definition"
        ActionShape["action_shape = [4, 4, 4, 4]"]
        Note["Each element represents<br/>number of actions<br/>for one crossing"]
        
        ActionShape -.-> Note
    end
```

### Configuration Example

In configuration files, `action_shape` is specified as a list where each element represents the number of discrete actions available to one crossing:

```python
model=dict(
    obs_shape=176,
    action_shape=[4] * 4,  # 4 crossings, each with 4 phase choices
)
```

For a 2x3 grid with 6 crossings:
```python
model=dict(
    obs_shape=264,
    action_shape=[4] * 6,  # 6 crossings, each with 4 phase choices
)
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:34-37](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:37-42]()

## Training Loop Integration

```mermaid
sequenceDiagram
    participant Script as Training Entry Point
    participant Config as Configuration
    participant Policy as RL Policy
    participant Collector as Data Collector
    participant Learner as Policy Learner
    participant Evaluator as Policy Evaluator
    participant ReplayBuffer as Replay Buffer (DQN only)
    
    Script->>Config: Load environment + policy configs
    Script->>Policy: create_policy(config)
    Script->>Collector: Create with 15 collector envs
    Script->>Evaluator: Create with 1 evaluator env
    
    loop Training Loop
        Collector->>Policy: collect(n_sample=600)
        Policy->>Collector: Return trajectories
        
        alt DQN (Off-policy)
            Collector->>ReplayBuffer: Push trajectories
            ReplayBuffer->>Learner: Sample batch_size=64
        else PPO (On-policy)
            Collector->>Learner: Send trajectories directly
        end
        
        Learner->>Policy: train(batch_data)
        Policy->>Learner: Return loss metrics
        
        alt Every eval_freq steps
            Evaluator->>Policy: evaluate()
            Policy->>Evaluator: Return episode rewards
        end
    end
```

**Sources:** [README.md:62-81]()

## Policy Configuration Files

DI-smartcross provides pre-configured policy files for common scenarios:

### SUMO Environments

| Configuration File | Algorithm | Environment | Key Features |
|-------------------|-----------|-------------|--------------|
| `entry/sumo_config/sumo_wj3_dqn_default_config.py` | DQN | WJ3 (3 crossings) | Single-agent, prioritized replay |
| `entry/sumo_config/sumo_arterial7_dqn_default_config.py` | DQN | Arterial7 (7 crossings) | Dynamic traffic flows |
| `entry/sumo_config/sumo_wj3_ppo_default_config.py` | PPO | WJ3 (3 crossings) | On-policy, GAE |
| `entry/sumo_config/sumo_arterial7_ppo_default_config.py` | PPO | Arterial7 (7 crossings) | Multiple epochs |

### CityFlow Environments

| Configuration File | Algorithm | Environment | Key Features |
|-------------------|-----------|-------------|--------------|
| `entry/cityflow_config/cityflow_grid_dqn_default_config.py` | DQN | Grid 2x3 (6 crossings) | Dueling architecture |
| `entry/cityflow_config/cityflow_ppo_22_config.py` | PPO | Grid 2x2 (4 crossings) | VAC model |
| `entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py` | PPO | Grid 2x2 (4 crossings) | DEVAC model |

**Sources:** [README.md:70-96]()

## Using RL Policies

### Training with DQN

```bash
# SUMO environment
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/config/sumo_wj3_dqn_default_config.py

# CityFlow environment  
cityflow_train -e ./smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_dqn_default_config.py
```

### Training with PPO

```bash
# SUMO environment
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/config/sumo_wj3_ppo_default_config.py

# CityFlow environment
cityflow_train -e ./smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_ppo_22_config.py
```

**Sources:** [README.md:70-81]()

## Configuration Merging Process

```mermaid
graph TB
    EnvYAML["Environment Config<br/>(YAML/JSON)"]
    PolicyPY["Policy Config<br/>(Python file)"]
    
    EnvYAML --> Merge["compile_config()"]
    PolicyPY --> Merge
    
    Merge --> Compiled["Compiled Config"]
    
    Compiled --> EnvManager["Environment Manager"]
    Compiled --> PolicyCreate["create_policy()"]
    
    EnvManager --> Envs["15 Collector Envs<br/>1 Evaluator Env"]
    PolicyCreate --> Policy["Instantiated Policy<br/>(DQN/PPO/Rainbow)"]
    
    Envs --> Training["Training Loop"]
    Policy --> Training
```

The configuration system merges environment-specific settings (observation types, reward functions, episode duration) with policy-specific settings (learning rates, network architecture, training parameters) to create a complete training configuration.

**Sources:** [README.md:62-65]()

## Key Differences: DQN vs PPO

| Aspect | DQN | PPO |
|--------|-----|-----|
| **Learning Type** | Off-policy | On-policy |
| **Sample Efficiency** | High (reuses data) | Lower (fresh data only) |
| **Stability** | Requires careful tuning | Generally more stable |
| **Memory Usage** | High (replay buffer) | Low (no replay buffer) |
| **Training Speed** | Slower per step | Faster per step |
| **Exploration** | Epsilon-greedy | Policy entropy |
| **Best For** | Discrete actions, sample-limited | Continuous/multi-discrete, stability |

**Sources:** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117](), [entry/cityflow_config/cityflow_ppo_22_config.py:1-102]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_config/cityflow_ppo_22_config.py](entry/cityflow_config/cityflow_ppo_22_config.py)
- [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py](entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py)
- [smartcross/models/__init__.py](smartcross/models/__init__.py)
- [smartcross/models/different_encoder_vac.py](smartcross/models/different_encoder_vac.py)

</details>



This document describes the neural network architectures used by RL policies in DI-smartcross. These models implement Actor-Critic architectures that process traffic observations and output action distributions and value estimates. For information about how these models are used by policies, see [RL Policies](#3.2). For configuration parameters, see [Policy Configuration](#5.3).

## Overview

DI-smartcross provides three Actor-Critic model architectures, each with different encoder-sharing strategies:

| Model | Full Name | Encoder Strategy | Use Case |
|-------|-----------|------------------|----------|
| `VAC` | Value-Actor-Critic | Shared encoder for actor and critic | Basic single-agent or homogeneous multi-agent scenarios |
| `SPVAC` | Separate VAC | Separate networks but shared encoder pattern | Intermediate complexity |
| `DEVAC` | Different Encoder VAC | Separate encoders per action head and critic | Heterogeneous multi-agent with diverse action spaces |

All models inherit the Actor-Critic paradigm, where:
- **Actor** produces action distributions (policy)
- **Critic** estimates state values for policy gradient methods

Sources: [smartcross/models/__init__.py:1-2](), [entry/cityflow_config/cityflow_ppo_22_config.py:29](), [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py:29]()

## Model Architecture Hierarchy

```mermaid
graph TB
    subgraph "Actor-Critic Models"
        BaseModel["nn.Module<br/>(PyTorch Base)"]
        VAC["VAC<br/>Shared Encoder"]
        SPVAC["SPVAC<br/>Separate VAC"]
        DEVAC["DEVAC<br/>Different Encoder VAC"]
    end
    
    subgraph "Encoder Components"
        FCEncoder["FCEncoder<br/>(Fully Connected)"]
        ConvEncoder["ConvEncoder<br/>(Convolutional)"]
        IMPALAConvEncoder["IMPALAConvEncoder<br/>(IMPALA CNN)"]
    end
    
    subgraph "Head Components"
        DiscreteHead["DiscreteHead<br/>(Categorical Actions)"]
        RegressionHead["RegressionHead<br/>(Value Estimation)"]
    end
    
    BaseModel --> VAC
    BaseModel --> SPVAC
    BaseModel --> DEVAC
    
    VAC --> FCEncoder
    VAC --> ConvEncoder
    SPVAC --> FCEncoder
    SPVAC --> ConvEncoder
    DEVAC --> FCEncoder
    DEVAC --> ConvEncoder
    DEVAC --> IMPALAConvEncoder
    
    VAC --> DiscreteHead
    VAC --> RegressionHead
    SPVAC --> DiscreteHead
    SPVAC --> RegressionHead
    DEVAC --> DiscreteHead
    DEVAC --> RegressionHead
```

Sources: [smartcross/models/different_encoder_vac.py:12-19](), [smartcross/models/__init__.py:1-2]()

## VAC (Value-Actor-Critic)

The `VAC` model is the basic Actor-Critic architecture with a **shared encoder** between actor and critic networks. This design is computationally efficient and suitable for scenarios where the actor and critic benefit from shared feature representations.

### Architecture

```mermaid
graph LR
    Input["Observation<br/>(obs_shape)"]
    SharedEncoder["Shared Encoder<br/>(FCEncoder/ConvEncoder)"]
    ActorHead["Actor Head<br/>(DiscreteHead)"]
    CriticHead["Critic Head<br/>(RegressionHead)"]
    ActionOutput["Action Logits<br/>(action_shape)"]
    ValueOutput["Value Estimate<br/>(scalar)"]
    
    Input --> SharedEncoder
    SharedEncoder --> ActorHead
    SharedEncoder --> CriticHead
    ActorHead --> ActionOutput
    CriticHead --> ValueOutput
```

### Configuration Example

```python
model_name='vac'
model=dict(
    obs_shape=176,           # Flattened observation dimension
    action_shape=[4] * 4,    # Multi-discrete: 4 actions, each with 4 choices
)
```

Sources: [entry/cityflow_config/cityflow_ppo_22_config.py:29-37]()

## SPVAC (Separate VAC)

The `SPVAC` model uses **separate networks** for actor and critic, but maintains a consistent encoder pattern. This provides more flexibility than VAC while still maintaining some structural similarity between actor and critic.

Sources: [smartcross/models/__init__.py:2]()

## DEVAC (Different Encoder VAC)

The `DEVAC` model implements the most flexible architecture with **separate encoders** for each component. For multi-discrete action spaces, it creates **one encoder per action dimension**, allowing each action head to learn specialized feature representations.

### Key Features

- **Multiple Actor Encoders**: One encoder per discrete action dimension
- **Separate Critic Encoder**: Independent feature extraction for value estimation
- **Multi-Head Actor**: Each action dimension has its own DiscreteHead
- **Flexible Encoder Types**: Supports FCEncoder, ConvEncoder, and IMPALAConvEncoder

### Architecture

```mermaid
graph TB
    Input["Observation Tensor<br/>(batch_size, obs_shape)"]
    
    subgraph "Actor Branch"
        ActorEnc1["actor_encoder[0]<br/>(FCEncoder)"]
        ActorEnc2["actor_encoder[1]<br/>(FCEncoder)"]
        ActorEnc3["actor_encoder[2]<br/>(FCEncoder)"]
        ActorEnc4["actor_encoder[3]<br/>(FCEncoder)"]
        
        ActorHead1["actor_head[0]<br/>(DiscreteHead)"]
        ActorHead2["actor_head[1]<br/>(DiscreteHead)"]
        ActorHead3["actor_head[2]<br/>(DiscreteHead)"]
        ActorHead4["actor_head[3]<br/>(DiscreteHead)"]
        
        Logit1["logit[0]<br/>(4 actions)"]
        Logit2["logit[1]<br/>(4 actions)"]
        Logit3["logit[2]<br/>(4 actions)"]
        Logit4["logit[3]<br/>(4 actions)"]
    end
    
    subgraph "Critic Branch"
        CriticEnc["critic_encoder<br/>(FCEncoder)"]
        CriticHead["critic_head<br/>(RegressionHead)"]
        Value["value<br/>(scalar)"]
    end
    
    Input --> ActorEnc1
    Input --> ActorEnc2
    Input --> ActorEnc3
    Input --> ActorEnc4
    Input --> CriticEnc
    
    ActorEnc1 --> ActorHead1
    ActorEnc2 --> ActorHead2
    ActorEnc3 --> ActorHead3
    ActorEnc4 --> ActorHead4
    
    ActorHead1 --> Logit1
    ActorHead2 --> Logit2
    ActorHead3 --> Logit3
    ActorHead4 --> Logit4
    
    CriticEnc --> CriticHead
    CriticHead --> Value
```

### Implementation Structure

The `DEVAC` class implements three forward modes via the `mode` parameter:

| Mode | Method | Input | Output | Purpose |
|------|--------|-------|--------|---------|
| `compute_actor` | `compute_actor()` | Observation tensor | `{'logit': [...]}` | Action inference during collection |
| `compute_critic` | `compute_critic()` | Observation tensor | `{'value': scalar}` | Value estimation for advantage calculation |
| `compute_actor_critic` | `compute_actor_critic()` | Observation tensor | `{'logit': [...], 'value': scalar}` | Combined forward for training |

Sources: [smartcross/models/different_encoder_vac.py:12-143]()

### Constructor Parameters

```python
def __init__(
    self,
    obs_shape: Union[int, SequenceType],              # Observation dimension
    action_shape: Union[int, SequenceType, EasyDict],  # Action space structure
    action_space: str = 'discrete',                    # Action type
    share_encoder: bool = True,                        # (not used in DEVAC)
    encoder_hidden_size_list: SequenceType = [128, 128, 64],  # Encoder layers
    actor_head_hidden_size: int = 64,                  # Actor head input size
    actor_head_layer_num: int = 1,                     # Actor head layers
    critic_head_hidden_size: int = 64,                 # Critic head input size
    critic_head_layer_num: int = 1,                    # Critic head layers
    activation: Optional[nn.Module] = nn.ReLU(),       # Activation function
    norm_type: Optional[str] = None,                   # Normalization type
    encoder: Optional[torch.nn.Module] = None,         # Custom encoder
    impala_cnn_encoder: bool = False,                  # Use IMPALA CNN
) -> None:
```

Sources: [smartcross/models/different_encoder_vac.py:21-36]()

### Encoder Creation Logic

The model dynamically selects encoder type based on observation shape:

```mermaid
graph TD
    Start["new_encoder(outsize)"]
    CheckIMPALA{"impala_cnn_encoder?"}
    CheckObsShape{"obs_shape type?"}
    CheckDim{"len(obs_shape)?"}
    
    IMPALAEncoder["IMPALAConvEncoder<br/>(obs_shape, channels, outsize)"]
    FCEncoder["FCEncoder<br/>(obs_shape, hidden_size_list)"]
    ConvEncoder["ConvEncoder<br/>(obs_shape, hidden_size_list)"]
    Error["RuntimeError<br/>(unsupported shape)"]
    
    Start --> CheckIMPALA
    CheckIMPALA -->|True| IMPALAEncoder
    CheckIMPALA -->|False| CheckObsShape
    CheckObsShape -->|int or len==1| FCEncoder
    CheckObsShape -->|sequence| CheckDim
    CheckDim -->|len==3| ConvEncoder
    CheckDim -->|other| Error
```

Sources: [smartcross/models/different_encoder_vac.py:66-88]()

### Multi-Discrete Action Handling

For multi-discrete action spaces (e.g., `action_shape=[4, 4, 4, 4]`), DEVAC creates:

1. **Actor Encoders**: `nn.ModuleList` with `len(action_shape)` encoders
2. **Actor Heads**: `nn.ModuleList` with `len(action_shape)` DiscreteHeads
3. **Output**: Dictionary with `logit` containing list of logits per action dimension

```python
# Creation (line 93-113)
self.actor_encoder = nn.ModuleList([
    new_encoder(actor_head_hidden_size) 
    for _ in range(len(action_shape))
])

self.actor_head = nn.ModuleList([
    actor_head_cls(
        actor_head_hidden_size, i, actor_head_layer_num, 
        activation=activation, norm_type=norm_type
    ) for i in action_shape
])
```

Sources: [smartcross/models/different_encoder_vac.py:93-113]()

### Forward Pass Implementation

```python
def compute_actor(self, x: torch.Tensor) -> Dict:
    return lists_to_dicts([
        self.actor_head[i](self.actor_encoder[i](x)) 
        for i in range(len(self.action_shape))
    ])

def compute_critic(self, x: torch.Tensor) -> Dict:
    x = self.critic_encoder(x)
    x = self.critic_head(x)
    return {'value': x['pred']}

def compute_actor_critic(self, x: torch.Tensor) -> Dict:
    critic_embedding = self.critic_encoder(x)
    value = self.critic_head(critic_embedding)['pred']
    
    logit = lists_to_dicts([
        self.actor_head[i](self.actor_encoder[i](x))
        for i in range(len(self.action_shape))
    ])['logit']
    return {'logit': logit, 'value': value}
```

Sources: [smartcross/models/different_encoder_vac.py:129-143]()

## Encoder Types

### FCEncoder (Fully Connected)

Used for flat, 1-dimensional observations (common in traffic signal control).

**Input Shape**: `(batch_size, obs_shape)` where `obs_shape` is an integer  
**Architecture**: Multi-layer perceptron with configurable hidden sizes  
**Example Configuration**: `encoder_hidden_size_list=[128, 128, 64]`

### ConvEncoder (Convolutional)

Used for 3-dimensional spatial observations (e.g., image-based observations).

**Input Shape**: `(batch_size, channels, height, width)`  
**Architecture**: Convolutional layers followed by flattening

### IMPALAConvEncoder

Specialized convolutional architecture based on IMPALA (Importance Weighted Actor-Learner Architecture).

**Activation**: Set via `impala_cnn_encoder=True` parameter  
**Use Case**: Complex visual observations requiring deep CNN features

Sources: [smartcross/models/different_encoder_vac.py:66-88]()

## Head Types

### DiscreteHead

Outputs categorical action distributions for discrete action spaces.

**Input**: Encoder output (hidden features)  
**Output**: Logits for each action choice  
**Used By**: Actor networks for discrete action selection

### RegressionHead

Outputs continuous value estimates.

**Input**: Encoder output (hidden features)  
**Output**: Single scalar value  
**Used By**: Critic networks for state value estimation

Sources: [smartcross/models/different_encoder_vac.py:97-113]()

## Configuration Integration

### Model Selection

Models are selected in policy configurations via the `model_name` parameter:

```python
policy=dict(
    model_name='vac',     # or 'spvac', 'devac'
    model=dict(
        obs_shape=176,
        action_shape=[4] * 4,
    ),
    # ... other policy config
)
```

Sources: [entry/cityflow_config/cityflow_ppo_22_config.py:26-37](), [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py:26-37]()

### Shape Specifications

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `obs_shape` | `int` or `tuple` | Observation dimension(s) | `176` (flat) or `(3, 84, 84)` (image) |
| `action_shape` | `int` or `list` | Action space structure | `4` (single discrete) or `[4, 4, 4, 4]` (multi-discrete) |

For multi-discrete action spaces:
- `action_shape=[4, 4, 4, 4]` means 4 independent discrete actions, each with 4 choices
- Used for multi-agent scenarios where each intersection has its own action
- DEVAC creates separate encoder/head pairs for each dimension

Sources: [entry/cityflow_config/cityflow_ppo_22_config.py:34-37]()

## Model-Policy Integration

```mermaid
graph LR
    Config["Policy Config<br/>(model_name, model)"]
    Create["create_policy()"]
    Policy["PPO/DQN Policy"]
    Model["VAC/SPVAC/DEVAC"]
    
    ForwardActor["forward(mode='compute_actor')"]
    ForwardCritic["forward(mode='compute_critic')"]
    ForwardBoth["forward(mode='compute_actor_critic')"]
    
    Collect["Collection Phase<br/>(get actions)"]
    Learn["Learning Phase<br/>(compute gradients)"]
    
    Config --> Create
    Create --> Policy
    Policy --> Model
    
    Model --> ForwardActor
    Model --> ForwardCritic
    Model --> ForwardBoth
    
    ForwardActor --> Collect
    ForwardBoth --> Learn
    ForwardCritic --> Learn
```

The policy instantiates the model and calls its forward methods with different modes:
- **Collection**: `compute_actor` mode to get action logits
- **Learning**: `compute_actor_critic` mode to get both logits and values for gradient computation

Sources: [smartcross/models/different_encoder_vac.py:19](), [smartcross/models/different_encoder_vac.py:125-127]()

## Usage Examples

### Basic VAC Configuration

```python
# From cityflow_ppo_22_config.py
policy=dict(
    cuda=True,
    model_name='vac',
    model=dict(
        obs_shape=176,        # Flattened observation
        action_shape=[4] * 4, # 4 intersections, 4 phases each
    ),
)
```

### DEVAC Configuration

```python
# From cityflow_ppo_22_different_encoder_config.py
policy=dict(
    cuda=True,
    model_name='devac',
    model=dict(
        obs_shape=176,        # Same observation space
        action_shape=[4] * 4, # Same action space
    ),
    # DEVAC will create 4 separate actor encoders + 1 critic encoder
)
```

The key difference is `model_name` - the observation and action shapes can remain the same, but DEVAC will create a more flexible architecture internally.

Sources: [entry/cityflow_config/cityflow_ppo_22_config.py:26-37](), [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py:26-37]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/cityflow_train](entry/cityflow_train)
- [entry/sumo_eval](entry/sumo_eval)
- [entry/sumo_train](entry/sumo_train)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)

</details>



## Purpose and Scope

This document describes the training and evaluation pipeline in DI-smartcross, covering the complete workflow from starting a training run to evaluating trained policies. It explains the training loop structure, the role of each training component, and how to use the command-line entry points for both SUMO and CityFlow environments.

For information about configuring training parameters, see [Configuration](#5). For details on specific policy implementations, see [Policies](#3). For environment setup, see [Environments](#2).

## Training Pipeline Architecture

The DI-smartcross training system follows a standard reinforcement learning pipeline built on top of DI-engine components. The system supports both on-policy (e.g., PPO) and off-policy (e.g., DQN, Rainbow) algorithms with parallel data collection.

```mermaid
graph TB
    subgraph "Entry Points"
        SumoTrain["sumo_train\n(entry/sumo_train)"]
        CityFlowTrain["cityflow_train\n(entry/cityflow_train)"]
    end
    
    subgraph "Configuration Loading"
        ConfigCompile["compile_config()"]
        EnvConfig["Environment Config\n(YAML/JSON)"]
        DingConfig["DI-engine Config\n(Python)"]
    end
    
    subgraph "Initialization"
        EnvManager["create_env_manager()\nEnvironment Manager"]
        PolicyCreation["create_policy()\nPolicy Instance"]
        ComponentInit["Component Initialization"]
    end
    
    subgraph "Training Components"
        Learner["BaseLearner\nPolicy updates"]
        Collector["create_serial_collector()\nData collection"]
        Evaluator["InteractionSerialEvaluator\nPerformance assessment"]
        ReplayBuffer["create_buffer()\nExperience storage"]
    end
    
    subgraph "Parallel Environments"
        CollectorEnvs["Collector Environments\n(default: 15)"]
        EvaluatorEnv["Evaluator Environment\n(default: 1)"]
    end
    
    SumoTrain --> ConfigCompile
    CityFlowTrain --> ConfigCompile
    EnvConfig --> ConfigCompile
    DingConfig --> ConfigCompile
    
    ConfigCompile --> EnvManager
    ConfigCompile --> PolicyCreation
    
    EnvManager --> CollectorEnvs
    EnvManager --> EvaluatorEnv
    
    PolicyCreation --> ComponentInit
    ComponentInit --> Learner
    ComponentInit --> Collector
    ComponentInit --> Evaluator
    ComponentInit --> ReplayBuffer
    
    Collector --> CollectorEnvs
    Evaluator --> EvaluatorEnv
    
    CollectorEnvs -.data.-> Collector
    Collector --> ReplayBuffer
    ReplayBuffer --> Learner
    EvaluatorEnv -.metrics.-> Evaluator
```

**Sources:** [entry/sumo_train:1-124](), [entry/cityflow_train:1-142]()

## Training Loop Structure

The main training loop implements a standard RL training cycle with periodic evaluation. The structure differs slightly between on-policy and off-policy algorithms.

### Main Training Loop Flow

```mermaid
graph TD
    Start["Training Start"]
    BeforeRun["learner.call_hook('before_run')"]
    RandomCollect{"Random Collection\ncfg.policy.random_collect_size > 0?"}
    RandomPhase["Random Policy Collection\nWarm-up replay buffer"]
    MainLoop["Main Training Loop\nfor _ in range(train_iterations)"]
    
    ShouldEval{"evaluator.should_eval()?"}
    Evaluate["evaluator.eval()\nAssess performance"]
    StopCheck{"Stop signal?"}
    
    Collect["collector.collect()\nGather transitions"]
    EpsilonDecay["Apply epsilon greedy\nepsilon_greedy(collector.envstep)"]
    
    OnPolicy{"On-policy algorithm?"}
    DirectTrain["learner.train(new_data)"]
    BufferPush["replay_buffer.push(new_data)"]
    
    UpdateLoop["for i in range(update_per_collect)"]
    Sample["replay_buffer.sample(batch_size)"]
    DataCheck{"train_data != None?"}
    OffTrain["learner.train(train_data)"]
    PriorityUpdate["replay_buffer.update(priority_info)"]
    
    AfterRun["learner.call_hook('after_run')"]
    Cleanup["Close components"]
    End["Training End"]
    
    Start --> BeforeRun
    BeforeRun --> RandomCollect
    RandomCollect -->|Yes| RandomPhase
    RandomCollect -->|No| MainLoop
    RandomPhase --> MainLoop
    
    MainLoop --> ShouldEval
    ShouldEval -->|Yes| Evaluate
    ShouldEval -->|No| Collect
    Evaluate --> StopCheck
    StopCheck -->|Yes| AfterRun
    StopCheck -->|No| Collect
    
    Collect --> EpsilonDecay
    EpsilonDecay --> OnPolicy
    
    OnPolicy -->|Yes| DirectTrain
    OnPolicy -->|No| BufferPush
    DirectTrain --> MainLoop
    
    BufferPush --> UpdateLoop
    UpdateLoop --> Sample
    Sample --> DataCheck
    DataCheck -->|Yes| OffTrain
    DataCheck -->|No| MainLoop
    OffTrain --> PriorityUpdate
    PriorityUpdate --> UpdateLoop
    
    AfterRun --> Cleanup
    Cleanup --> End
```

**Sources:** [entry/sumo_train:54-109](), [entry/cityflow_train:71-124]()

### Random Warm-up Phase

For off-policy algorithms, the training begins with a random collection phase to populate the replay buffer with initial experiences:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Collector as Collector
    participant RandomPolicy as Random Policy
    participant Envs as Collector Envs
    participant Buffer as Replay Buffer
    
    Config->>Config: Check random_collect_size > 0
    Config->>Collector: action_space = collector_env.action_space
    Config->>RandomPolicy: Create random policy<br/>get_random_sample_func()
    Config->>Collector: collector.reset_policy(random_policy)
    Collector->>Envs: collect(n_sample=random_collect_size)
    Envs-->>Collector: new_data (random transitions)
    Collector->>Buffer: replay_buffer.push(new_data)
    Config->>Collector: collector.reset_policy(policy.collect_mode)
    
    Note over Config,Buffer: Warm-up complete, begin training
```

**Sources:** [entry/sumo_train:62-69](), [entry/cityflow_train:81-88]()

## Entry Points

### SUMO Training Entry Point

The `sumo_train` script provides the command-line interface for training policies on SUMO environments.

#### Command-Line Arguments

| Argument | Short | Type | Required | Description |
|----------|-------|------|----------|-------------|
| `--ding-cfg` | `-d` | string | Yes | Path to DI-engine configuration file (Python) |
| `--env-cfg` | `-e` | string | Yes | Path to SUMO environment configuration (YAML) |
| `--seed` | `-s` | int | No | Random seed for reproducibility |
| `--dynamic-flow` | | flag | No | Enable dynamic traffic flow (Arterial7) |
| `--collect-env-num` | `-cn` | int | No | Number of parallel collector environments (default: 1) |
| `--evaluate-env-num` | `-en` | int | No | Number of parallel evaluator environments (default: 1) |
| `--exp-name` | | string | No | Experiment name for logs and checkpoints |

#### Usage Example

```bash
./entry/sumo_train \
  -d entry/sumo_config/sumo_wj3_dqn_default_config.py \
  -e smartcross/envs/sumo_env/data/wj3.yaml \
  -s 0 \
  -cn 15 \
  -en 1 \
  --exp-name wj3_dqn_experiment
```

#### Initialization Process

```mermaid
graph LR
    Args["Command-Line Args"]
    LoadConfig["get_sumo_config(args)\nLoad and merge configs"]
    UpdateConfig["Apply CLI overrides:\ncollect_env_num,\nevaluate_env_num,\nexp_name, dynamic_flow"]
    Compile["compile_config()\nMerge and validate"]
    CreateEnv["create_env_manager()\nSet up env instances"]
    CreatePolicy["create_policy()\nInitialize policy"]
    CreateComponents["Initialize:\nLearner, Collector,\nEvaluator, Buffer"]
    Seed["Seed environments\nand RNG"]
    
    Args --> LoadConfig
    LoadConfig --> UpdateConfig
    UpdateConfig --> Compile
    Compile --> CreateEnv
    Compile --> CreatePolicy
    CreatePolicy --> CreateComponents
    CreateEnv --> Seed
```

**Sources:** [entry/sumo_train:18-36](), [entry/sumo_train:112-123]()

### CityFlow Training Entry Point

The `cityflow_train` script provides training for CityFlow environments with similar structure to SUMO training.

#### Command-Line Arguments

| Argument | Short | Type | Required | Description |
|----------|-------|------|----------|-------------|
| `--ding-cfg` | `-d` | string | Yes | Path to DI-engine configuration file (Python) |
| `--env-cfg` | `-e` | string | Yes | Path to CityFlow configuration (JSON) |
| `--seed` | `-s` | int | No | Random seed for reproducibility |
| `--collect-env-num` | `-cn` | int | No | Number of parallel collector environments (default: 1) |
| `--evaluate-env-num` | `-en` | int | No | Number of parallel evaluator environments (default: 1) |
| `--exp-name` | | string | No | Experiment name for logs and checkpoints |

#### Model Selection for PPO

For PPO (md_ppo policy type), CityFlow training supports multiple model architectures:

```mermaid
graph TD
    PolicyType{"Policy Type"}
    CheckModel{"policy.model_name"}
    
    VAC["VAC Model\nding.model.VAC"]
    SPVAC["SPVAC Model\nsplitting phase model"]
    DEVAC["DEVAC Model\ndueling splitting model"]
    OtherModel["Other Policies\nmodel = None"]
    
    CreatePolicy["create_policy(cfg.policy, model)"]
    
    PolicyType -->|md_ppo| CheckModel
    PolicyType -->|Other| OtherModel
    
    CheckModel -->|vac| VAC
    CheckModel -->|spvac| SPVAC
    CheckModel -->|devac| DEVAC
    
    VAC --> CreatePolicy
    SPVAC --> CreatePolicy
    DEVAC --> CreatePolicy
    OtherModel --> CreatePolicy
```

**Sources:** [entry/cityflow_train:42-55](), [entry/cityflow_train:131-141]()

## Training Components

### BaseLearner

The `BaseLearner` component manages policy updates and training statistics. It is responsible for:

- Calling the policy's `learn_mode.forward()` and `learn_mode.update()` methods
- Tracking training iterations (`train_iter`)
- Logging training metrics to TensorBoard
- Saving model checkpoints via `save_checkpoint()` hook
- Managing before/after run hooks

```mermaid
graph TB
    Learner["BaseLearner"]
    Policy["policy.learn_mode"]
    TBLogger["TensorBoard Logger"]
    Hooks["Training Hooks"]
    
    Learner -->|train\train_data| Policy
    Learner -->|metrics| TBLogger
    Learner -->|before_run,\nafter_run| Hooks
    
    Policy -.loss,\ngradients.-> Learner
    Hooks -.checkpoints.-> Learner
```

**Initialization:**
```python
learner = BaseLearner(
    cfg.policy.learn.learner,
    policy.learn_mode,
    tb_logger,
    exp_name=cfg.exp_name
)
```

**Sources:** [entry/sumo_train:39](), [entry/cityflow_train:58]()

### Serial Collector

The collector gathers experience data from parallel environments using the current policy.

**Key Methods:**
- `collect(n_sample, train_iter, policy_kwargs)` - Collects `n_sample` transitions
- `reset_policy(policy)` - Updates the policy used for collection
- `.envstep` - Tracks total environment steps collected

**Epsilon-Greedy Collection (for DQN-like policies):**

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant EpsFunc as epsilon_greedy function
    participant Collector as Collector
    participant Policy as Policy
    participant Envs as Environments
    
    Loop->>EpsFunc: epsilon_greedy(collector.envstep)
    EpsFunc-->>Loop: eps value
    Loop->>Collector: collect(n_sample,<br/>policy_kwargs={'eps': eps})
    Collector->>Policy: forward(obs, eps=eps)
    Policy-->>Collector: actions (with exploration)
    Collector->>Envs: step(actions)
    Envs-->>Collector: transitions
    Collector-->>Loop: new_data
```

**Sources:** [entry/sumo_train:40-46](), [entry/sumo_train:78-84](), [entry/cityflow_train:59-65](), [entry/cityflow_train:97-103]()

### Replay Buffer

For off-policy algorithms, the replay buffer stores and samples experience data.

**Key Operations:**
- `push(new_data, cur_collector_envstep)` - Add new transitions
- `sample(batch_size, train_iter)` - Sample mini-batch for training
- `update(priority_info)` - Update priorities for prioritized replay

**Buffer Usage Pattern:**

```mermaid
graph LR
    Collector["Collector"]
    Buffer["Replay Buffer"]
    Learner["Learner"]
    
    Collector -->|push\new_data| Buffer
    Buffer -->|sample\nbatch_size| Learner
    Learner -->|update\npriority_info| Buffer
    
    Buffer -.storage\ncapacity.-> Buffer
```

**Sources:** [entry/sumo_train:51](), [entry/sumo_train:88-102](), [entry/cityflow_train:70](), [entry/cityflow_train:107-121]()

### Interaction Serial Evaluator

The evaluator periodically assesses policy performance on separate evaluation environments.

**Key Methods:**
- `should_eval(train_iter)` - Checks if evaluation should run this iteration
- `eval(save_checkpoint_fn, train_iter, collector_envstep)` - Runs evaluation episodes
- Returns: `(stop_flag, reward_info)` - stop signal and reward statistics

**Evaluation Scheduling:**

```mermaid
graph TD
    TrainLoop["Training Loop Iteration"]
    ShouldEval{"evaluator.should_eval(\nlearner.train_iter)?"}
    RunEval["evaluator.eval(\nlearner.save_checkpoint,\nlearner.train_iter,\ncollector.envstep)"]
    SaveCkpt["Save checkpoint if\nperformance improves"]
    StopCheck{"stop == True?"}
    Continue["Continue training"]
    Stop["Stop training"]
    
    TrainLoop --> ShouldEval
    ShouldEval -->|Yes| RunEval
    ShouldEval -->|No| Continue
    RunEval --> SaveCkpt
    SaveCkpt --> StopCheck
    StopCheck -->|Yes| Stop
    StopCheck -->|No| Continue
```

**Sources:** [entry/sumo_train:47-49](), [entry/sumo_train:72-75](), [entry/cityflow_train:66-68](), [entry/cityflow_train:91-95]()

## Training Data Flow

### On-Policy Training (PPO)

For on-policy algorithms, collected data is used immediately for training without a replay buffer:

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant Collector as Collector
    participant Envs as Environments
    participant Learner as Learner
    participant Policy as Policy
    
    Loop->>Collector: collect(n_sample)
    Collector->>Envs: Interact using current policy
    Envs-->>Collector: new_data (trajectories)
    Collector-->>Loop: new_data
    
    Note over Loop: cfg.policy.on_policy == True
    
    Loop->>Learner: train(new_data, collector.envstep)
    Learner->>Policy: forward(new_data)
    Policy-->>Learner: loss values
    Learner->>Policy: update parameters
    Learner-->>Loop: training complete
    
    Note over Collector,Policy: Data discarded after training
```

**Sources:** [entry/sumo_train:85-86](), [entry/cityflow_train:104-105]()

### Off-Policy Training (DQN, Rainbow)

For off-policy algorithms, data is stored in a replay buffer and sampled multiple times:

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant Collector as Collector
    participant Buffer as Replay Buffer
    participant Learner as Learner
    participant Policy as Policy
    
    Loop->>Collector: collect(n_sample)
    Collector-->>Loop: new_data
    Loop->>Buffer: push(new_data)
    
    Note over Loop: for i in range(update_per_collect)
    
    loop Multiple Updates
        Loop->>Buffer: sample(batch_size)
        Buffer-->>Loop: train_data (mini-batch)
        
        alt train_data is None
            Loop->>Loop: Break (insufficient data)
        else train_data available
            Loop->>Learner: train(train_data)
            Learner->>Policy: forward and update
            Learner-->>Loop: priority_info
            Loop->>Buffer: update(priority_info)
        end
    end
    
    Note over Buffer: Data retained for future sampling
```

**Sources:** [entry/sumo_train:88-102](), [entry/cityflow_train:107-121]()

## Evaluation System

### Evaluation Entry Points

DI-smartcross provides separate evaluation scripts for testing trained policies or baseline policies without training.

#### SUMO Evaluation

The `sumo_eval` script supports evaluating trained RL policies, random policies, or fixed-cycle policies.

**Command-Line Arguments:**

| Argument | Short | Type | Choices | Description |
|----------|-------|------|---------|-------------|
| `--ding-cfg` | `-d` | string | | DI-engine configuration path (optional for baseline) |
| `--env-cfg` | `-e` | string | | SUMO environment configuration (required) |
| `--seed` | `-s` | int | | Random seed |
| `--policy-type` | `-p` | string | random, fix, dqn, rainbow, ppo | Policy type to evaluate |
| `--env-num` | `-n` | int | | Number of evaluation environments |
| `--gui` | | flag | | Open SUMO GUI for visualization |
| `--ckpt-path` | `-c` | string | | Model checkpoint path (for RL policies) |

**Policy Selection Logic:**

```mermaid
graph TD
    Args["Command-Line Args"]
    PolicyType{"policy_type"}
    
    RandomFix["Baseline Policy:\nRandomPolicy or\nFixedPolicy"]
    LoadDefaults["Load default config:\nsumo_eval_default_config"]
    CreateBaseline["Create baseline policy\nwith action_space"]
    
    RLPolicy["RL Policy:\nDQN, Rainbow, PPO"]
    LoadDingCfg["Load DI-engine config:\nget_sumo_config(args)"]
    CreateRLPolicy["create_policy(cfg.policy)"]
    LoadCheckpoint["Load checkpoint:\ntorch.load(ckpt_path)"]
    
    RunEval["InteractionSerialEvaluator.eval()"]
    Results["Print evaluation results"]
    
    Args --> PolicyType
    PolicyType -->|random, fix| RandomFix
    PolicyType -->|dqn, rainbow, ppo| RLPolicy
    
    RandomFix --> LoadDefaults
    LoadDefaults --> CreateBaseline
    CreateBaseline --> RunEval
    
    RLPolicy --> LoadDingCfg
    LoadDingCfg --> CreateRLPolicy
    CreateRLPolicy --> LoadCheckpoint
    LoadCheckpoint --> RunEval
    
    RunEval --> Results
```

**Sources:** [entry/sumo_eval:18-60](), [entry/sumo_eval:63-77]()

#### CityFlow Evaluation

The `cityflow_eval` script provides similar functionality for CityFlow environments.

**Command-Line Arguments:**

| Argument | Short | Type | Choices | Description |
|----------|-------|------|---------|-------------|
| `--ding-cfg` | `-d` | string | | DI-engine configuration path |
| `--env-cfg` | `-e` | string | | CityFlow JSON configuration (required) |
| `--seed` | `-s` | int | | Random seed |
| `--policy-type` | `-p` | string | fix, dqn, ppo | Policy type to evaluate |
| `--env-num` | `-n` | int | | Number of evaluation environments |
| `--ckpt-path` | `-c` | string | | Model checkpoint path |

**Sources:** [entry/cityflow_eval:17-53](), [entry/cityflow_eval:56-68]()

### Evaluation Process

```mermaid
sequenceDiagram
    participant Script as Eval Script
    participant Config as Configuration
    participant EnvMgr as Environment Manager
    participant Policy as Policy
    participant Evaluator as InteractionSerialEvaluator
    participant Envs as Evaluation Envs
    
    Script->>Config: Load config and compile
    Script->>EnvMgr: create_env_manager(evaluator_env_cfg)
    Script->>Policy: Create/load policy
    
    alt RL Policy
        Script->>Policy: torch.load(ckpt_path)
        Script->>Policy: policy.load_state_dict(state_dict)
    end
    
    Script->>Evaluator: Initialize evaluator
    Script->>Evaluator: eval(n_episode=n_evaluator_episode)
    
    loop For each episode
        Evaluator->>Envs: reset()
        loop Until done
            Evaluator->>Policy: forward(obs)
            Policy-->>Evaluator: action
            Evaluator->>Envs: step(action)
            Envs-->>Evaluator: obs, reward, done
        end
        Evaluator->>Evaluator: Aggregate episode reward
    end
    
    Evaluator-->>Script: evaluation results
    Script->>Script: Print performance
```

**Sources:** [entry/sumo_eval:30-59](), [entry/cityflow_eval:24-53]()

### Baseline Policies

DI-smartcross provides two baseline policies for benchmarking:

#### RandomPolicy

Samples actions uniformly from the action space at each step.

**Implementation:**
- `forward(data)` - Returns random action for each environment
- `get_random_action()` - Samples from `action_space.sample()`

```python
def get_random_action(self) -> List:
    action = self._act_space.sample()
    action = [torch.LongTensor([v]) for v in action]
    return action
```

**Sources:** [smartcross/policy/default_policy.py:10-38]()

#### FixedPolicy

Cycles through all possible traffic light phases in a fixed order.

**Implementation:**
- Maintains `_last_act` dictionary tracking current phase per environment
- Increments phase index on each call, wrapping to 0 when reaching max
- Provides deterministic baseline with fixed cycle timing

```python
def get_next_action(self, i: int) -> List:
    if i not in self._last_act:
        action = np.zeros(self._act_space.shape)
    else:
        action = self._last_act[i] + 1
        action[action >= self._nvec] = 0
    self._last_act[i] = action
    return action
```

**Sources:** [smartcross/policy/default_policy.py:54-89]()

### Evaluation Metrics

The evaluator returns performance metrics for each episode:

- `final_eval_reward` - Total cumulative reward for the episode
- Episode-level statistics aggregated across all evaluation environments
- Metrics are logged to TensorBoard during training for tracking

**Metric Extraction:**
```python
eval_reward = [r['final_eval_reward'].item() for r in eval_reward]
print('Eval is over! The performance is {}'.format(eval_reward))
```

**Sources:** [entry/sumo_eval:56-58](), [entry/cityflow_eval:49-51]()

## Configuration and Seed Management

### Configuration Compilation

Both training scripts use `compile_config()` to merge and validate configurations from multiple sources:

```mermaid
graph LR
    MainConfig["Main Config\n(DI-engine policy config)"]
    CreateConfig["Create Config\n(Environment type)"]
    EnvConfig["Environment Config\n(YAML/JSON)"]
    CLIArgs["CLI Overrides"]
    
    Merge["deep_merge_dicts()"]
    Compile["compile_config(\nmain_config,\ncreate_cfg,\nseed, auto=True)"]
    
    FinalConfig["Final Compiled Config"]
    
    MainConfig --> Merge
    EnvConfig --> Merge
    Merge --> Compile
    CreateConfig --> Compile
    CLIArgs --> Merge
    
    Compile --> FinalConfig
```

**Sources:** [entry/sumo_train:28](), [entry/cityflow_train:33]()

### Seed Management

Proper seeding ensures reproducible experiments:

```mermaid
graph TD
    Seed["Seed from CLI args"]
    CompileConfig["compile_config(..., seed=seed)"]
    SeedCollector["collector_env.seed(cfg.seed)"]
    SeedEvaluator["evaluator_env.seed(cfg.seed,\ndynamic_seed=False)"]
    SetPkgSeed["set_pkg_seed(cfg.seed,\nuse_cuda=cfg.policy.cuda)"]
    
    Seed --> CompileConfig
    CompileConfig --> SeedCollector
    CompileConfig --> SeedEvaluator
    CompileConfig --> SetPkgSeed
    
    SeedCollector -.Seeds collector\nenvironments.-> SeedCollector
    SeedEvaluator -.Seeds evaluator\nenvironment.-> SeedEvaluator
    SetPkgSeed -.Seeds PyTorch, NumPy,\nPython random.-> SetPkgSeed
```

**Key Points:**
- Evaluator environments use `dynamic_seed=False` for consistent evaluation
- Collector environments can use dynamic seeding for varied training data
- `set_pkg_seed()` seeds all random number generators (PyTorch, NumPy, Python)

**Sources:** [entry/sumo_train:32-35](), [entry/cityflow_train:37-40]()

## Output and Logging

### TensorBoard Integration

Training metrics are logged to TensorBoard for real-time monitoring:

**Logger Initialization:**
```python
tb_logger = SummaryWriter('./{}/tensorboard/'.format(cfg.exp_name))
```

**Logged by Components:**
- `BaseLearner` - Training loss, learning rate, gradient norms
- `Collector` - Episode rewards, episode lengths, collection statistics
- `Evaluator` - Evaluation rewards, best reward tracking
- `ReplayBuffer` - Buffer statistics (if applicable)

**Sources:** [entry/sumo_train:38](), [entry/cityflow_train:57]()

### Checkpoint Management

Model checkpoints are saved automatically during training:

**Checkpoint Saving:**
- Triggered by evaluator when performance improves
- Saved via `learner.save_checkpoint` callback
- Stored in experiment directory: `./{exp_name}/ckpt/`
- Named by iteration number: `iteration_{train_iter}.pth.tar`

**Checkpoint Loading for Evaluation:**
```python
state_dict = torch.load(args.ckpt_path, map_location='cpu')
policy.load_state_dict(state_dict)
```

**Sources:** [entry/sumo_train:74](), [entry/sumo_eval:48-49](), [entry/cityflow_eval:41-42]()

### Cleanup

Proper resource cleanup at training end:

```python
learner.close()
collector.close()
evaluator.close()
```

This ensures:
- Environments are properly shut down
- Simulator processes are terminated
- File handles are closed
- TensorBoard logger is flushed

**Sources:** [entry/sumo_train:106-109](), [entry/cityflow_train:126-128]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_train](entry/cityflow_train)
- [entry/sumo_train](entry/sumo_train)

</details>



This page documents the core training loop that orchestrates data collection, policy learning, evaluation, and checkpointing. The training pipeline is the central execution flow that connects environments, policies, and learning algorithms into a complete reinforcement learning system.

**Scope**: This page focuses on the general training pipeline architecture and execution flow that is common to both SUMO and CityFlow environments. For simulator-specific training entry points and command-line options, see [SUMO Training](#4.2) and [CityFlow Training](#4.3). For detailed evaluation metrics and assessment procedures, see [Evaluation](#4.4). For configuration loading and merging, see [Configuration System](#5.1).

## Overview

The training pipeline in DI-smartcross follows a standard RL training loop with the following major phases:

1. **Initialization**: Configuration compilation, environment creation, policy instantiation
2. **Random Collection** (optional): Gather initial random experience for off-policy algorithms
3. **Main Training Loop**: Iterative data collection, learning, and evaluation
4. **Cleanup**: Resource cleanup and final checkpoint saving

The pipeline supports both **on-policy** algorithms (PPO) and **off-policy** algorithms (DQN, Rainbow) with different data flow paths.

## Training Components

### Core Components

The training pipeline instantiates and coordinates five primary components:

| Component | Class | Purpose | Key Methods |
|-----------|-------|---------|-------------|
| **Learner** | `BaseLearner` | Policy gradient updates and optimization | `train()`, `save_checkpoint()`, `call_hook()` |
| **Collector** | `SerialCollector` | Gather experience from parallel environments | `collect()`, `reset_policy()`, `envstep` |
| **Evaluator** | `InteractionSerialEvaluator` | Assess policy performance on evaluation envs | `eval()`, `should_eval()` |
| **Replay Buffer** | `Buffer` (various types) | Store and sample experience (off-policy only) | `push()`, `sample()`, `update()` |
| **Policy** | `Policy` (DQN/PPO/Rainbow) | Decision-making logic with learn/collect/eval modes | `forward()`, `learn_mode`, `collect_mode`, `eval_mode` |

**Sources**: [entry/cityflow_train:1-141](), [entry/sumo_train:1-124]()

### Component Initialization Flow

```mermaid
graph TB
    subgraph "Configuration Phase"
        Args["Command-line Arguments"]
        DingCfg["DI-engine Config<br/>(policy, training params)"]
        EnvCfg["Environment Config<br/>(YAML/JSON)"]
        
        Args --> Merge["compile_config()"]
        DingCfg --> Merge
        EnvCfg --> Merge
        Merge --> CompiledCfg["Compiled Configuration"]
    end
    
    subgraph "Environment Setup"
        CompiledCfg --> EnvSetting["get_vec_env_setting()"]
        EnvSetting --> EnvFn["env_fn + configs"]
        EnvFn --> CollectorEnvMgr["create_env_manager()<br/>collector_env"]
        EnvFn --> EvaluatorEnvMgr["create_env_manager()<br/>evaluator_env"]
    end
    
    subgraph "Policy and Training Components"
        CompiledCfg --> CreatePolicy["create_policy()"]
        CreatePolicy --> Policy["Policy Instance<br/>learn/collect/eval modes"]
        
        CompiledCfg --> TBLogger["SummaryWriter<br/>TensorBoard logger"]
        
        Policy --> Learner["BaseLearner"]
        TBLogger --> Learner
        
        Policy --> Collector["create_serial_collector()"]
        CollectorEnvMgr --> Collector
        TBLogger --> Collector
        
        Policy --> Evaluator["InteractionSerialEvaluator"]
        EvaluatorEnvMgr --> Evaluator
        TBLogger --> Evaluator
        
        CompiledCfg --> Buffer["create_buffer()<br/>(off-policy only)"]
        TBLogger --> Buffer
    end
    
    subgraph "Random Seed Management"
        CompiledCfg --> SeedMgmt["set_pkg_seed()"]
        SeedMgmt --> CollectorEnvMgr
        SeedMgmt --> EvaluatorEnvMgr
    end
```

**Component Initialization Sequence**:

1. **Configuration Compilation**: `compile_config()` merges command-line args, DI-engine config, and environment config into a unified configuration object [entry/cityflow_train:33](), [entry/sumo_train:28]()

2. **Environment Manager Creation**: `get_vec_env_setting()` generates environment factory functions and per-environment configs, then `create_env_manager()` creates parallel environment managers for collection and evaluation [entry/cityflow_train:34-36](), [entry/sumo_train:29-31]()

3. **Seed Setting**: Random seeds are propagated to environments and PyTorch/NumPy for reproducibility [entry/cityflow_train:37-40](), [entry/sumo_train:32-35]()

4. **Model Creation**: For PPO policies with custom models (VAC, SPVAC, DEVAC), the model is instantiated before policy creation [entry/cityflow_train:42-53]()

5. **Policy Instantiation**: `create_policy()` builds the policy with three modes (learn, collect, eval) enabled [entry/cityflow_train:55](), [entry/sumo_train:36]()

6. **Training Component Instantiation**: Learner, Collector, Evaluator, and optionally Replay Buffer are created with references to the policy, environments, and logger [entry/cityflow_train:57-70](), [entry/sumo_train:38-51]()

**Sources**: [entry/cityflow_train:21-70](), [entry/sumo_train:18-51]()

## Training Execution Flow

### Main Training Loop

The training loop iterates for a fixed number of iterations specified by `cfg.policy.learn.learner.train_iterations`. Each iteration performs data collection, policy updates, and periodic evaluation.

```mermaid
sequenceDiagram
    participant MainLoop as "Main Loop<br/>(train_iterations)"
    participant Evaluator as "Evaluator"
    participant Collector as "Collector"
    participant Envs as "Collector Environments<br/>(parallel)"
    participant Buffer as "Replay Buffer<br/>(off-policy only)"
    participant Learner as "Learner"
    participant Policy as "Policy"
    
    Note over MainLoop: Initialization Phase
    MainLoop->>Learner: call_hook('before_run')
    
    opt Random Collection (off-policy)
        MainLoop->>Collector: reset_policy(random_policy)
        MainLoop->>Collector: collect(n_sample=random_collect_size)
        Collector->>Envs: step(random_action)
        Envs-->>Collector: transitions
        Collector-->>MainLoop: random_data
        MainLoop->>Buffer: push(random_data)
        MainLoop->>Collector: reset_policy(policy.collect_mode)
    end
    
    Note over MainLoop: Training Loop Starts
    
    loop For each train_iteration
        alt Evaluation Check
            Evaluator->>Evaluator: should_eval(train_iter)?
            Evaluator->>Envs: eval episodes
            Evaluator->>Learner: save_checkpoint()
        end
        
        Note over MainLoop,Envs: Data Collection Phase
        opt Epsilon-Greedy Exploration
            MainLoop->>MainLoop: eps = epsilon_greedy(envstep)
        end
        
        MainLoop->>Collector: collect(n_sample, eps)
        
        loop Until n_sample collected
            Collector->>Policy: forward(obs, eps)
            Policy-->>Collector: action
            Collector->>Envs: step(action)
            Envs-->>Collector: obs, reward, done, info
        end
        
        Collector-->>MainLoop: new_data (transitions)
        
        alt On-Policy (PPO)
            MainLoop->>Learner: train(new_data)
            Learner->>Policy: update(new_data)
        else Off-Policy (DQN/Rainbow)
            MainLoop->>Buffer: push(new_data)
            
            loop update_per_collect times
                MainLoop->>Buffer: sample(batch_size)
                Buffer-->>MainLoop: train_data
                MainLoop->>Learner: train(train_data)
                Learner->>Policy: update(train_data)
                
                opt Prioritized Replay
                    Learner-->>MainLoop: priority_info
                    MainLoop->>Buffer: update(priority_info)
                end
            end
        end
    end
    
    Note over MainLoop: Training Complete
    MainLoop->>Learner: call_hook('after_run')
    MainLoop->>Learner: close()
    MainLoop->>Collector: close()
    MainLoop->>Evaluator: close()
```

**Sources**: [entry/cityflow_train:71-128](), [entry/sumo_train:54-109]()

### Training Loop Breakdown

#### 1. Pre-Training Hooks

Before entering the main loop, the learner's `before_run` hook is called to perform any initialization tasks [entry/cityflow_train:75](), [entry/sumo_train:56]().

#### 2. Epsilon-Greedy Exploration Setup

For off-policy algorithms (DQN, Rainbow), epsilon-greedy exploration is configured with decay schedule:

```python
eps_cfg = cfg.policy.other.get('eps', None)
if eps_cfg is not None:
    epsilon_greedy = get_epsilon_greedy_fn(
        eps_cfg.start,    # Initial epsilon (e.g., 0.95)
        eps_cfg.end,      # Final epsilon (e.g., 0.1)
        eps_cfg.decay,    # Decay steps (e.g., 100000)
        eps_cfg.type      # Decay type ('exp' or 'linear')
    )
```

**Sources**: [entry/cityflow_train:76-78](), [entry/sumo_train:57-59]()

#### 3. Random Collection Phase

For off-policy algorithms, an initial batch of random experience is collected to populate the replay buffer before training begins:

| Step | Action | Purpose |
|------|--------|---------|
| 1. Get action space | `action_space = collector_env.action_space` | Determine valid action range |
| 2. Create random sampler | `get_random_sample_func(action_space)` | Generate random action function |
| 3. Create random policy | `PolicyFactory.get_random_policy()` | Wrap random actions in policy interface |
| 4. Collect random data | `collector.collect(n_sample=random_collect_size)` | Gather transitions with random actions |
| 5. Populate buffer | `replay_buffer.push(new_data)` | Store initial experience |
| 6. Reset to trained policy | `collector.reset_policy(policy.collect_mode)` | Switch back to trained policy |

This phase ensures the replay buffer has sufficient diversity before learning starts, typically configured with `cfg.policy.random_collect_size` (e.g., 10,000 samples).

**Sources**: [entry/cityflow_train:81-88](), [entry/sumo_train:62-69]()

#### 4. Main Training Iteration

Each iteration of the main loop (`train_iterations` times) performs:

**4a. Evaluation Check**

```python
if evaluator.should_eval(learner.train_iter):
    stop, reward = evaluator.eval(
        learner.save_checkpoint, 
        learner.train_iter, 
        collector.envstep
    )
    if stop:
        break  # Early stopping if performance threshold reached
```

The evaluator checks whether it's time to evaluate based on `eval_freq` configuration. If evaluation occurs, it runs episodes on separate evaluation environments and saves a checkpoint if the policy improves.

**Sources**: [entry/cityflow_train:92-95](), [entry/sumo_train:73-76]()

**4b. Data Collection**

Collection happens in one of two modes:

1. **With Exploration (DQN/Rainbow)**:
   ```python
   collect_kwargs = {'eps': epsilon_greedy(collector.envstep)}
   new_data = collector.collect(
       cfg.policy.collect.n_sample,
       train_iter=learner.train_iter,
       policy_kwargs=collect_kwargs
   )
   ```

2. **Without Exploration (PPO)**:
   ```python
   new_data = collector.collect(
       cfg.policy.collect.n_sample,
       train_iter=learner.train_iter
   )
   ```

The collector gathers `n_sample` transitions (e.g., 1,000) from parallel environments by repeatedly calling `policy.forward()` and `env.step()`.

**Sources**: [entry/cityflow_train:97-103](), [entry/sumo_train:78-84]()

**4c. Policy Update**

The update path differs significantly between on-policy and off-policy algorithms:

**On-Policy (PPO) Path**:
```python
if cfg.policy.on_policy:
    learner.train(new_data, collector.envstep)
```
Directly trains on collected data without replay buffer.

**Off-Policy (DQN/Rainbow) Path**:
```python
replay_buffer.push(new_data, cur_collector_envstep=collector.envstep)

for i in range(cfg.policy.learn.update_per_collect):
    train_data = replay_buffer.sample(cfg.policy.learn.batch_size, learner.train_iter)
    if train_data is None:
        logging.warning("Replay buffer's data can only train for {} steps.".format(i))
        break
    learner.train(train_data, collector.envstep)
    
    # Update priorities for prioritized experience replay
    if learner.policy.get_attribute('priority'):
        replay_buffer.update(learner.priority_info)
```

Off-policy algorithms:
1. Push new data to replay buffer
2. Sample `batch_size` transitions multiple times (`update_per_collect`)
3. Train on sampled batches
4. Update priorities if using Prioritized Experience Replay (PER)

**Sources**: [entry/cityflow_train:104-121](), [entry/sumo_train:85-102]()

#### 5. Post-Training Cleanup

After all training iterations complete:

```python
learner.call_hook('after_run')  # Final hooks (e.g., save final checkpoint)
learner.close()
collector.close()
evaluator.close()
```

This ensures proper resource cleanup, including closing environment connections, saving final models, and closing TensorBoard loggers.

**Sources**: [entry/cityflow_train:124-128](), [entry/sumo_train:105-109]()

## On-Policy vs Off-Policy Execution

### Execution Path Comparison

```mermaid
graph TB
    Start["Start Training Iteration"]
    Eval["Evaluation Check<br/>evaluator.should_eval()"]
    Collect["Data Collection<br/>collector.collect(n_sample)"]
    
    subgraph "On-Policy Path (PPO)"
        OnPolicyCheck{"cfg.policy.on_policy<br/>== True?"}
        DirectTrain["learner.train(new_data)<br/>No replay buffer"]
        OnPolicyEnd["End Iteration"]
    end
    
    subgraph "Off-Policy Path (DQN/Rainbow)"
        OffPolicyCheck{"cfg.policy.on_policy<br/>== False?"}
        BufferPush["replay_buffer.push(new_data)"]
        UpdateLoop["For i in range(update_per_collect)"]
        BufferSample["train_data = replay_buffer.sample(batch_size)"]
        CheckData{"train_data<br/>is None?"}
        OffPolicyTrain["learner.train(train_data)"]
        PriorityCheck{"Use Priority<br/>Replay?"}
        UpdatePriority["replay_buffer.update(priority_info)"]
        OffPolicyEnd["End Iteration"]
    end
    
    Start --> Eval
    Eval --> Collect
    Collect --> OnPolicyCheck
    Collect --> OffPolicyCheck
    
    OnPolicyCheck -->|Yes| DirectTrain
    DirectTrain --> OnPolicyEnd
    
    OffPolicyCheck -->|Yes| BufferPush
    BufferPush --> UpdateLoop
    UpdateLoop --> BufferSample
    BufferSample --> CheckData
    CheckData -->|No| OffPolicyTrain
    CheckData -->|Yes| OffPolicyEnd
    OffPolicyTrain --> PriorityCheck
    PriorityCheck -->|Yes| UpdatePriority
    PriorityCheck -->|No| UpdateLoop
    UpdatePriority --> UpdateLoop
    UpdateLoop -->|Done| OffPolicyEnd
```

### Key Differences

| Aspect | On-Policy (PPO) | Off-Policy (DQN/Rainbow) |
|--------|-----------------|--------------------------|
| **Data Usage** | Train immediately on collected data, then discard | Store in replay buffer, sample repeatedly |
| **Sample Efficiency** | Lower (each sample used once) | Higher (samples reused multiple times) |
| **Update Frequency** | Once per collection | `update_per_collect` times per collection |
| **Exploration** | Policy inherent exploration (stochastic policy) | Epsilon-greedy with decay |
| **Replay Buffer** | Not used (`cfg.policy.on_policy = True`) | Required (`cfg.policy.on_policy = False`) |
| **Random Collection** | Skipped | Initial random data population phase |

**Sources**: [entry/cityflow_train:104-121](), [entry/sumo_train:85-102]()

## Configuration Parameters

### Key Training Configuration

The training pipeline behavior is controlled by these configuration parameters:

| Parameter Path | Description | Typical Value | Impact |
|----------------|-------------|---------------|--------|
| `cfg.policy.learn.learner.train_iterations` | Total training iterations | 5000 | Controls training duration |
| `cfg.policy.collect.n_sample` | Transitions per collection | 1000 | Data gathering frequency |
| `cfg.policy.learn.batch_size` | Training batch size | 64 | Memory and convergence speed |
| `cfg.policy.learn.update_per_collect` | Updates per collection (off-policy) | 10 | Learning rate vs data collection ratio |
| `cfg.policy.random_collect_size` | Initial random samples (off-policy) | 10000 | Replay buffer initialization |
| `cfg.policy.eval.evaluator.eval_freq` | Evaluation frequency | 500 | How often to assess performance |
| `cfg.env.collector_env_num` | Parallel collection envs | 15 | Collection throughput |
| `cfg.env.evaluator_env_num` | Parallel evaluation envs | 1 | Evaluation speed |
| `cfg.policy.other.eps.start` | Initial epsilon (DQN/Rainbow) | 0.95 | Exploration at start |
| `cfg.policy.other.eps.end` | Final epsilon | 0.1 | Exploration after decay |
| `cfg.policy.other.eps.decay` | Epsilon decay steps | 100000 | Exploration schedule |

These parameters can be overridden via command-line arguments (e.g., `--collect-env-num`, `--evaluate-env-num`) or by modifying the configuration files.

**Sources**: [entry/cityflow_train:21-141](), [entry/sumo_train:18-124]()

## TensorBoard Logging

All training components log metrics to TensorBoard for monitoring:

| Component | Logged Metrics |
|-----------|----------------|
| **Learner** | Loss values, gradient norms, learning rate, training time |
| **Collector** | Episode returns, episode lengths, collection time, environment steps |
| **Evaluator** | Evaluation returns, evaluation episode lengths, best checkpoint info |
| **Replay Buffer** | Buffer size, sample time, priority statistics (if PER) |

TensorBoard logs are saved to `./{exp_name}/tensorboard/` and can be viewed with:
```bash
tensorboard --logdir=./{exp_name}/tensorboard/
```

**Sources**: [entry/cityflow_train:57](), [entry/sumo_train:38]()

## Checkpoint Management

Checkpoints are saved automatically during training:

- **Evaluation Checkpoints**: Saved when `evaluator.should_eval()` returns True and evaluation completes [entry/cityflow_train:93](), [entry/sumo_train:74]()
- **Location**: `./{exp_name}/ckpt/` directory
- **Format**: PyTorch state dictionaries containing model weights, optimizer state, and metadata
- **Best Model Tracking**: Evaluator tracks best performance and saves best checkpoint separately

The `learner.save_checkpoint()` method is called by the evaluator to persist model state.

**Sources**: [entry/cityflow_train:92-95](), [entry/sumo_train:73-76]()

## Error Handling

The training pipeline includes several safeguards:

### Replay Buffer Underflow

When the replay buffer doesn't have enough data for all requested updates:

```python
train_data = replay_buffer.sample(cfg.policy.learn.batch_size, learner.train_iter)
if train_data is None:
    logging.warning(
        "Replay buffer's data can only train for {} steps. ".format(i) +
        "You can modify data collect config, e.g. increasing n_sample, n_episode."
    )
    break
```

This prevents crashes when `update_per_collect` is too large relative to buffer size.

**Sources**: [entry/cityflow_train:111-118](), [entry/sumo_train:92-99]()

### Early Stopping

The evaluator can signal early stopping when performance reaches a threshold:

```python
stop, reward = evaluator.eval(learner.save_checkpoint, learner.train_iter, collector.envstep)
if stop:
    break
```

This allows training to terminate before `train_iterations` if the policy is sufficiently good.

**Sources**: [entry/cityflow_train:93-95](), [entry/sumo_train:74-76]()

## Summary

The training pipeline orchestrates a complete RL training workflow:

1. **Initialization**: Compiles configuration, creates parallel environments, instantiates policy and training components
2. **Random Collection**: Optionally gathers initial random experience for off-policy algorithms
3. **Main Loop**: Iteratively collects data, updates policy, and evaluates performance
4. **Cleanup**: Saves final checkpoint and releases resources

The pipeline is **simulator-agnostic** (works with both SUMO and CityFlow), **algorithm-flexible** (supports both on-policy and off-policy methods), and **highly configurable** through the DI-engine configuration system.

For running specific training experiments, see [SUMO Training](#4.2) and [CityFlow Training](#4.3) for entry point documentation and command-line usage.

**Sources**: [entry/cityflow_train:1-141](), [entry/sumo_train:1-124]()

---

# Page: SUMO Training

# SUMO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/quick_start.rst](docs/source/quick_start.rst)
- [entry/sumo_train](entry/sumo_train)

</details>



## Purpose and Scope

This document describes the `sumo_train` entry point, which provides the command-line interface for training reinforcement learning policies on SUMO-based traffic signal control environments. It covers command-line arguments, configuration loading, component initialization, and the training loop orchestration.

For general information about the training pipeline architecture, see [Training Pipeline](#4.1). For SUMO environment details, see [SUMO Environments](#2.1). For CityFlow training, see [CityFlow Training](#4.3). For policy evaluation, see [Evaluation](#4.4).

**Sources:** [entry/sumo_train:1-124]()

---

## Entry Point Overview

The `sumo_train` script is the primary entry point for training RL policies on SUMO environments. It is installed as a command-line executable and orchestrates the entire training process by:

1. Loading and merging configuration from multiple sources
2. Creating parallel SUMO environments for data collection and evaluation
3. Initializing the policy, learner, collector, and evaluator components
4. Running the training loop with periodic evaluation and checkpoint saving

The script supports both on-policy algorithms (PPO) and off-policy algorithms (DQN, Rainbow) with automatic handling of replay buffers and exploration strategies.

**Main Function:** `main(args, seed=None)` at [entry/sumo_train:18-110]()

**Sources:** [entry/sumo_train:1-124]()

---

## Command-Line Interface

The `sumo_train` executable accepts the following command-line arguments:

| Argument | Short | Type | Required | Default | Description |
|----------|-------|------|----------|---------|-------------|
| `--ding-cfg` | `-d` | str | Yes | - | Path to DI-engine configuration file (policy parameters) |
| `--env-cfg` | `-e` | str | Yes | - | Path to SUMO environment configuration file (YAML) |
| `--seed` | `-s` | int | No | None | Random seed for reproducibility |
| `--dynamic-flow` | - | flag | No | False | Enable dynamic traffic flow (Arterial7 only) |
| `--collect-env-num` | `-cn` | int | No | 1 | Number of parallel collector environments |
| `--evaluate-env-num` | `-en` | int | No | 1 | Number of parallel evaluator environments |
| `--exp-name` | - | str | No | None | Experiment name for logs and checkpoints |

**Argument Parsing:** [entry/sumo_train:113-122]()

**Sources:** [entry/sumo_train:113-122](), [docs/source/quick_start.rst:22-40]()

---

## Configuration Loading Flow

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>(argparse)"]
    DingCfg["DI-engine Config<br/>(--ding-cfg)"]
    EnvCfg["Environment Config<br/>(--env-cfg)"]
    
    GetConfig["get_sumo_config(args)"]
    MainConfig["main_config<br/>(policy, env, training params)"]
    CreateConfig["create_config<br/>(env creation params)"]
    
    Override["Override Parameters<br/>(collect_env_num, exp_name, etc.)"]
    CompileConfig["compile_config()<br/>(merge + validation)"]
    FinalCfg["cfg<br/>(complete configuration)"]
    
    CLI --> GetConfig
    DingCfg --> GetConfig
    EnvCfg --> GetConfig
    
    GetConfig --> MainConfig
    GetConfig --> CreateConfig
    
    MainConfig --> Override
    CLI --> Override
    
    Override --> CompileConfig
    CreateConfig --> CompileConfig
    
    CompileConfig --> FinalCfg
    
    FinalCfg --> EnvSetup["Environment Setup"]
    FinalCfg --> PolicySetup["Policy Setup"]
    FinalCfg --> TrainSetup["Training Setup"]
```

**Configuration Loading Process:**

1. **Load Configs:** `get_sumo_config(args)` loads both DI-engine and environment configurations [entry/sumo_train:19]()
2. **Override Parameters:** Command-line arguments override config values [entry/sumo_train:20-27]()
3. **Compile Configuration:** `compile_config()` merges, validates, and auto-completes configuration [entry/sumo_train:28]()
4. **Extract Settings:** `get_vec_env_setting()` extracts vectorized environment settings [entry/sumo_train:29]()

The `compile_config` function from DI-engine handles:
- Merging main config with create config
- Setting random seed across all components
- Auto-completing missing fields with defaults
- Validating configuration consistency

**Sources:** [entry/sumo_train:19-29]()

---

## Component Initialization

```mermaid
graph TB
    subgraph "Configuration"
        Cfg["cfg<br/>(compiled config)"]
    end
    
    subgraph "Environment Managers"
        EnvFn["env_fn<br/>(environment factory)"]
        CollectorEnvCfg["collector_env_cfg<br/>(list of configs)"]
        EvaluatorEnvCfg["evaluator_env_cfg<br/>(list of configs)"]
        
        CollectorEnv["collector_env<br/>(EnvManager with N envs)"]
        EvaluatorEnv["evaluator_env<br/>(EnvManager with 1 env)"]
    end
    
    subgraph "Policy and Training Components"
        Policy["policy<br/>(DQN/PPO/Rainbow)"]
        LearnMode["policy.learn_mode"]
        CollectMode["policy.collect_mode"]
        EvalMode["policy.eval_mode"]
        
        TbLogger["tb_logger<br/>(SummaryWriter)"]
        Learner["learner<br/>(BaseLearner)"]
        Collector["collector<br/>(SerialCollector)"]
        Evaluator["evaluator<br/>(InteractionSerialEvaluator)"]
        ReplayBuffer["replay_buffer<br/>(optional, off-policy only)"]
    end
    
    Cfg --> EnvFn
    Cfg --> CollectorEnvCfg
    Cfg --> EvaluatorEnvCfg
    
    EnvFn --> CollectorEnv
    EnvFn --> EvaluatorEnv
    CollectorEnvCfg --> CollectorEnv
    EvaluatorEnvCfg --> EvaluatorEnv
    
    Cfg --> Policy
    Policy --> LearnMode
    Policy --> CollectMode
    Policy --> EvalMode
    
    Cfg --> TbLogger
    
    LearnMode --> Learner
    CollectMode --> Collector
    EvalMode --> Evaluator
    
    TbLogger --> Learner
    TbLogger --> Collector
    TbLogger --> Evaluator
    
    CollectorEnv --> Collector
    EvaluatorEnv --> Evaluator
    
    Cfg -.off-policy.-> ReplayBuffer
```

**Initialization Steps:**

1. **Environment Managers:** Create collector and evaluator environment managers [entry/sumo_train:30-31]()
   - Collector manager typically runs 15 parallel environments for data collection
   - Evaluator manager runs 1 environment for performance assessment
   - Each manager uses subprocesses for isolation

2. **Random Seed Setting:** Set seeds for environments and policy [entry/sumo_train:32-35]()
   - Collector environments use dynamic seeding for variation
   - Evaluator environments use fixed seeding for consistency

3. **Policy Creation:** `create_policy()` instantiates the RL algorithm [entry/sumo_train:36]()
   - Supports `learn`, `collect`, and `eval` modes
   - Automatically detects policy type from configuration

4. **TensorBoard Logger:** Creates logger for metrics tracking [entry/sumo_train:38]()
   - Logs to `./{exp_name}/tensorboard/` directory

5. **Training Components:** Initialize learner, collector, and evaluator [entry/sumo_train:39-49]()
   - `BaseLearner`: Handles policy updates and checkpoint saving
   - `SerialCollector`: Gathers data from collector environments
   - `InteractionSerialEvaluator`: Evaluates policy performance

6. **Replay Buffer:** Create buffer for off-policy algorithms [entry/sumo_train:50-51]()
   - Only created when `cfg.policy.on_policy == False`

**Sources:** [entry/sumo_train:29-51]()

---

## Training Loop Architecture

```mermaid
graph TB
    Start["Start Training"]
    BeforeRun["learner.call_hook('before_run')"]
    
    EpsSetup["Setup epsilon_greedy<br/>(if configured)"]
    RandomCollect["Random Collection Phase<br/>(if random_collect_size > 0)"]
    
    LoopStart["Training Iteration Loop<br/>(train_iterations times)"]
    
    ShouldEval{"evaluator.should_eval()?"}
    Eval["evaluator.eval()<br/>(save checkpoint)"]
    CheckStop{"Early stop?"}
    
    Collect["collector.collect()<br/>(n_sample data)"]
    
    OnPolicy{"cfg.policy.on_policy?"}
    
    DirectTrain["learner.train(new_data)"]
    
    PushBuffer["replay_buffer.push(new_data)"]
    UpdateLoop["Update Loop<br/>(update_per_collect times)"]
    Sample["replay_buffer.sample(batch_size)"]
    BufferTrain["learner.train(train_data)"]
    UpdatePriority{"priority replay?"}
    UpdatePriorityInfo["replay_buffer.update(priority_info)"]
    
    NextIter["Next Iteration"]
    
    AfterRun["learner.call_hook('after_run')"]
    Close["Close all components"]
    End["End Training"]
    
    Start --> BeforeRun
    BeforeRun --> EpsSetup
    EpsSetup --> RandomCollect
    RandomCollect --> LoopStart
    
    LoopStart --> ShouldEval
    ShouldEval -->|Yes| Eval
    ShouldEval -->|No| Collect
    Eval --> CheckStop
    CheckStop -->|Yes| AfterRun
    CheckStop -->|No| Collect
    
    Collect --> OnPolicy
    
    OnPolicy -->|Yes| DirectTrain
    OnPolicy -->|No| PushBuffer
    
    DirectTrain --> NextIter
    
    PushBuffer --> UpdateLoop
    UpdateLoop --> Sample
    Sample --> BufferTrain
    BufferTrain --> UpdatePriority
    UpdatePriority -->|Yes| UpdatePriorityInfo
    UpdatePriority -->|No| NextIter
    UpdatePriorityInfo --> NextIter
    
    NextIter --> LoopStart
    
    AfterRun --> Close
    Close --> End
```

**Training Loop Structure:**

The main training loop [entry/sumo_train:71-103]() follows this sequence:

1. **Evaluation Check:** Periodically evaluate policy and save checkpoints [entry/sumo_train:73-76]()
2. **Data Collection:** Collect `n_sample` transitions from collector environments [entry/sumo_train:78-84]()
3. **Training Branch:** Different paths for on-policy vs off-policy algorithms
4. **Loop Continuation:** Repeat for `train_iterations` iterations

**Sources:** [entry/sumo_train:56-103]()

---

## On-Policy vs Off-Policy Training

The training script supports both training paradigms with automatic branching:

### Off-Policy Training (DQN, Rainbow)

```mermaid
graph LR
    Collector["Collector<br/>(15 envs)"]
    NewData["new_data<br/>(collected transitions)"]
    ReplayBuffer["replay_buffer<br/>(experience storage)"]
    
    Sample["Sampled Batches<br/>(batch_size)"]
    Learner["Learner<br/>(policy updates)"]
    
    PriorityUpdate["Priority Update<br/>(if using PER)"]
    
    Collector -->|"collect(n_sample)"| NewData
    NewData -->|"push()"| ReplayBuffer
    
    ReplayBuffer -->|"sample(batch_size)"| Sample
    Sample -->|"train()"| Learner
    
    Learner -.priority_info.-> PriorityUpdate
    PriorityUpdate -.update.-> ReplayBuffer
```

**Off-Policy Flow** [entry/sumo_train:87-102]():

1. Push collected data to replay buffer [entry/sumo_train:88]()
2. For each update iteration (`update_per_collect` times):
   - Sample a batch from replay buffer [entry/sumo_train:92]()
   - Train policy on sampled batch [entry/sumo_train:100]()
   - Update priorities if using Prioritized Experience Replay [entry/sumo_train:101-102]()

**Configuration Parameter:** `cfg.policy.on_policy = False`

### On-Policy Training (PPO)

```mermaid
graph LR
    Collector["Collector<br/>(15 envs)"]
    NewData["new_data<br/>(collected transitions)"]
    Learner["Learner<br/>(policy updates)"]
    
    Collector -->|"collect(n_sample)"| NewData
    NewData -->|"train()"| Learner
```

**On-Policy Flow** [entry/sumo_train:85-86]():

1. Train directly on collected data [entry/sumo_train:86]()
2. No replay buffer needed
3. Data is used once and discarded

**Configuration Parameter:** `cfg.policy.on_policy = True`

**Sources:** [entry/sumo_train:85-102]()

---

## Random Collection Phase

Before training begins, off-policy algorithms can collect random samples to pre-populate the replay buffer:

```mermaid
graph LR
    Config["cfg.policy.random_collect_size<br/>(e.g., 10000)"]
    ActionSpace["collector_env.action_space"]
    
    RandomFunc["get_random_sample_func(action_space)"]
    RandomPolicy["PolicyFactory.get_random_policy()"]
    
    Collector["collector.reset_policy(random_policy)"]
    Collect["collector.collect(n_sample)"]
    Push["replay_buffer.push(new_data)"]
    
    ResetPolicy["collector.reset_policy(policy.collect_mode)"]
    
    Config --> RandomFunc
    ActionSpace --> RandomFunc
    
    RandomFunc --> RandomPolicy
    RandomPolicy --> Collector
    Collector --> Collect
    Collect --> Push
    Push --> ResetPolicy
```

**Random Collection Process** [entry/sumo_train:62-69]():

1. Get random sampling function for action space [entry/sumo_train:64]()
2. Create random policy wrapper [entry/sumo_train:65]()
3. Temporarily set collector to use random policy [entry/sumo_train:66]()
4. Collect `random_collect_size` samples [entry/sumo_train:67]()
5. Push to replay buffer [entry/sumo_train:68]()
6. Reset collector to actual policy [entry/sumo_train:69]()

This ensures the replay buffer contains diverse samples before training begins, which can improve stability and initial learning speed.

**Configuration Parameter:** `cfg.policy.random_collect_size` (default: 0, disabled)

**Sources:** [entry/sumo_train:62-69]()

---

## Epsilon-Greedy Exploration

For off-policy algorithms, epsilon-greedy exploration balances exploitation and exploration:

```mermaid
graph TB
    EpsCfg["eps_cfg<br/>(start, end, decay, type)"]
    
    GetFn["get_epsilon_greedy_fn()<br/>(returns decay function)"]
    EpsGreedy["epsilon_greedy(envstep)<br/>(current epsilon value)"]
    
    CollectKwargs["collect_kwargs = {'eps': epsilon}"]
    Collect["collector.collect(n_sample,<br/>policy_kwargs=collect_kwargs)"]
    
    Policy["policy.collect_mode<br/>(uses epsilon for exploration)"]
    
    EpsCfg --> GetFn
    GetFn --> EpsGreedy
    
    EpsGreedy -->|"epsilon value"| CollectKwargs
    CollectKwargs --> Collect
    Collect --> Policy
```

**Epsilon-Greedy Setup** [entry/sumo_train:57-59]():

- Creates decay function from config: `start` → `end` over `decay` steps
- Supports multiple decay types (e.g., exponential, linear)

**Usage During Collection** [entry/sumo_train:78-82]():

1. Compute current epsilon based on environment steps [entry/sumo_train:79]()
2. Pass epsilon to collector as policy kwargs [entry/sumo_train:80-81]()
3. Policy uses epsilon for action selection (e.g., random action with probability ε)

**Configuration Structure:**
```python
cfg.policy.other.eps = {
    'start': 0.95,      # Initial epsilon
    'end': 0.1,         # Final epsilon
    'decay': 100000,    # Decay steps
    'type': 'exp'       # Decay type
}
```

**Sources:** [entry/sumo_train:57-82]()

---

## Output and Logging

The training script produces several outputs:

### Directory Structure

```
./{exp_name}/
├── tensorboard/          # TensorBoard event files
│   └── events.out.tfevents.*
├── ckpt/                 # Model checkpoints
│   ├── ckpt_best.pth.tar
│   ├── iteration_*.pth.tar
│   └── eval_*.json
└── log/                  # Text logs
    └── train.log
```

### TensorBoard Metrics

The `SummaryWriter` logs metrics to `./{exp_name}/tensorboard/` [entry/sumo_train:38]():

- **Learner metrics:** Loss, gradient norms, learning rate
- **Collector metrics:** Episode rewards, episode lengths, environment steps
- **Evaluator metrics:** Average reward, success rate, evaluation episodes

### Checkpoints

The `BaseLearner` saves checkpoints during evaluation [entry/sumo_train:74]():

- **Best checkpoint:** `ckpt_best.pth.tar` (highest evaluation reward)
- **Periodic checkpoints:** `iteration_*.pth.tar` (configurable interval)
- **Checkpoint contents:** Policy state dict, optimizer state, training iteration

**Sources:** [entry/sumo_train:38-49](), [entry/sumo_train:74]()

---

## Usage Examples

### Basic Training with DQN

Train DQN on WJ3 environment with default configuration:

```bash
sumo_train \
  -d entry/config/sumo_wj3_dqn_default_config.py \
  -e smartcross/envs/sumo_wj3_default_config.yaml
```

### Training with Custom Parameters

Train with more collector environments and custom experiment name:

```bash
sumo_train \
  -d entry/config/sumo_wj3_dqn_default_config.py \
  -e smartcross/envs/sumo_wj3_default_config.yaml \
  -cn 20 \
  -en 1 \
  --exp-name wj3_dqn_20collectors \
  -s 42
```

### Training with Dynamic Flow

Train on Arterial7 with dynamic traffic flow (only supported for Arterial7):

```bash
sumo_train \
  -d entry/config/sumo_arterial7_dqn_default_config.py \
  -e smartcross/envs/sumo_arterial7_default_config.yaml \
  --dynamic-flow \
  -cn 15 \
  --exp-name arterial7_dynamic
```

### PPO Training

Train PPO (on-policy) on WJ3:

```bash
sumo_train \
  -d entry/config/sumo_wj3_ppo_default_config.py \
  -e smartcross/envs/sumo_wj3_default_config.yaml \
  -cn 10
```

### Rainbow Training

Train Rainbow DQN with distributed prioritized experience replay:

```bash
sumo_train \
  -d entry/config/sumo_wj3_rainbow_default_config.py \
  -e smartcross/envs/sumo_wj3_default_config.yaml \
  -cn 15
```

**Sources:** [docs/source/quick_start.rst:43-51](), [entry/sumo_train:113-122]()

---

## Component Cleanup

At the end of training, all components are properly closed [entry/sumo_train:107-109]():

```python
learner.close()      # Save final checkpoint, close logger
collector.close()    # Close collector environments
evaluator.close()    # Close evaluator environments
```

This ensures:
- Final checkpoint is saved
- All SUMO processes are terminated
- File handles and loggers are closed
- Resources are released

**Sources:** [entry/sumo_train:104-109]()

---

# Page: CityFlow Training

# CityFlow Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/quick_start.rst](docs/source/quick_start.rst)
- [entry/cityflow_train](entry/cityflow_train)

</details>



## Purpose and Scope

This document covers the `cityflow_train` entry point, which provides command-line training for CityFlow-based traffic signal control environments. It explains the command-line arguments, configuration handling, model selection, and training workflow specific to CityFlow. For general training pipeline concepts (learner, collector, evaluator), see [Training Pipeline](#4.1). For SUMO-specific training, see [SUMO Training](#4.2). For evaluation, see [Evaluation](#4.4).

**Sources:** [entry/cityflow_train:1-142](), [docs/source/quick_start.rst:91-121]()

---

## Overview

The `cityflow_train` script is the main entry point for training RL policies on CityFlow simulator environments. It orchestrates the complete training pipeline by:

- Parsing command-line arguments for configuration paths and training parameters
- Loading and merging DI-engine policy configurations with CityFlow environment configurations
- Creating parallel environments for data collection and evaluation
- Instantiating policy models (VAC, SPVAC, or DEVAC for PPO-based policies)
- Running the training loop with data collection, learning, and periodic evaluation
- Supporting both on-policy (PPO) and off-policy (DQN) training paradigms

**Sources:** [entry/cityflow_train:21-129]()

---

## Command-Line Interface

### Usage

```bash
cityflow_train -d DING_CFG -e ENV_CFG [OPTIONS]
```

### Required Arguments

| Argument | Short | Description |
|----------|-------|-------------|
| `--ding-cfg` | `-d` | Path to DI-engine policy configuration file (e.g., DQN or PPO config) |
| `--env-cfg` | `-e` | Path to CityFlow JSON configuration file specifying road network and traffic flows |

### Optional Arguments

| Argument | Short | Default | Description |
|----------|-------|---------|-------------|
| `--seed` | `-s` | `None` | Random seed for reproducibility |
| `--collect-env-num` | `-cn` | `1` | Number of parallel collector environments for training |
| `--evaluate-env-num` | `-en` | `1` | Number of parallel evaluator environments |
| `--exp-name` | | `None` | Custom experiment name for logs and checkpoints |

### Example Usage

```bash
# Train DQN on grid environment
cityflow_train \
  -d entry/config/cityflow_grid_dqn_default_config.py \
  -e smartcross/envs/cityflow_grid_config.json \
  -s 0 \
  -cn 15 \
  -en 1 \
  --exp-name cityflow_dqn_experiment

# Train PPO with custom configuration
cityflow_train \
  -d entry/config/cityflow_grid_ppo_default_config.py \
  -e smartcross/envs/cityflow_grid_config.json \
  --seed 42
```

**Sources:** [entry/cityflow_train:131-141](), [docs/source/quick_start.rst:101-121]()

---

## Configuration Handling

### Configuration Merge Flow

```mermaid
graph TB
    DingCfg["DI-engine Config<br/>(--ding-cfg)"]
    EnvCfg["CityFlow Config<br/>(--env-cfg)"]
    CLIArgs["CLI Arguments<br/>(collect_env_num, evaluate_env_num, etc.)"]
    
    ReadDing["read_ding_config()"]
    DeepMerge["deep_merge_dicts()"]
    CompileConfig["compile_config()"]
    
    MainConfig["main_config"]
    CreateConfig["create_config"]
    CompiledCfg["cfg<br/>(compiled config)"]
    
    DingCfg --> ReadDing
    ReadDing --> MainConfig
    ReadDing --> CreateConfig
    
    EnvCfg --> CityFlowDict["{'config_path': env_cfg}"]
    CityFlowDict --> DeepMerge
    MainConfig --> DeepMerge
    CLIArgs --> DeepMerge
    
    DeepMerge --> MergedConfig["merged main_config"]
    MergedConfig --> CompileConfig
    CreateConfig --> CompileConfig
    
    CompileConfig --> CompiledCfg
```

**Diagram: Configuration merge process in cityflow_train**

The configuration system merges settings from three sources:

1. **DI-engine Configuration** ([entry/cityflow_train:22-23]()): Contains policy-specific settings (learning rate, batch size, network architecture, etc.)

2. **CityFlow Environment Configuration** ([entry/cityflow_train:24-25]()): JSON file specifying road network, intersections, and traffic flow patterns

3. **Command-Line Overrides** ([entry/cityflow_train:26-31]()): Runtime parameters that override config file values

The merge process:

```python
# Load DI-engine config
main_config, create_config = read_ding_config(ding_cfg)

# Create environment config dict
cityflow_env_config = {'config_path': args.env_cfg}

# Deep merge into main config
main_config.env = deep_merge_dicts(main_config.env, cityflow_env_config)

# Apply CLI overrides
if args.collect_env_num > 0:
    main_config.env.collector_env_num = args.collect_env_num
if args.evaluate_env_num > 0:
    main_config.env.evaluator_env_num = args.evaluate_env_num
if args.exp_name is not None:
    main_config.exp_name = args.exp_name

# Compile final config
cfg = compile_config(main_config, create_cfg=create_config, seed=seed, auto=True)
```

**Sources:** [entry/cityflow_train:22-33]()

---

## Environment Setup

### Environment Creation Flow

```mermaid
graph LR
    CompileConfig["compile_config()"]
    GetVecEnv["get_vec_env_setting()"]
    CreateCollector["create_env_manager()<br/>(collector)"]
    CreateEvaluator["create_env_manager()<br/>(evaluator)"]
    
    CollectorEnvs["Collector Environments<br/>(n parallel instances)"]
    EvaluatorEnvs["Evaluator Environments<br/>(m parallel instances)"]
    
    CompileConfig --> GetVecEnv
    GetVecEnv --> EnvFn["env_fn"]
    GetVecEnv --> CollectorCfg["collector_env_cfg"]
    GetVecEnv --> EvaluatorCfg["evaluator_env_cfg"]
    
    EnvFn --> CreateCollector
    CollectorCfg --> CreateCollector
    CreateCollector --> CollectorEnvs
    
    EnvFn --> CreateEvaluator
    EvaluatorCfg --> CreateEvaluator
    CreateEvaluator --> EvaluatorEnvs
```

**Diagram: Environment manager creation for CityFlow training**

The environment setup process ([entry/cityflow_train:34-40]()):

1. **Vector Environment Configuration**: `get_vec_env_setting()` extracts environment configuration and prepares separate configs for collector and evaluator environments

2. **Collector Environment Manager**: Creates multiple parallel CityFlow environments for data collection during training

3. **Evaluator Environment Manager**: Creates separate environments for policy evaluation

4. **Seeding**: If a seed is provided, both environment managers are seeded for reproducibility:
   - Collector environments use dynamic seeding (different seeds per instance)
   - Evaluator environments use static seeding (same seed for consistent evaluation)

**Sources:** [entry/cityflow_train:34-40]()

---

## Model Selection

### PPO Model Architecture Selection

For multi-discrete PPO policies (`md_ppo`), the training script supports three neural network architectures:

```mermaid
graph TB
    PolicyType{"cfg.policy.type<br/>== 'md_ppo'?"}
    ModelType{"cfg.policy.model_name"}
    
    VAC["VAC<br/>(Value-Actor-Critic)"]
    SPVAC["SPVAC<br/>(Shared Projection VAC)"]
    DEVAC["DEVAC<br/>(Dueling Encoder VAC)"]
    NoModel["model = None<br/>(DQN uses default)"]
    
    PolicyType -->|Yes| ModelType
    PolicyType -->|No| NoModel
    
    ModelType -->|"'vac'"| VAC
    ModelType -->|"'spvac'"| SPVAC
    ModelType -->|"'devac'"| DEVAC
    ModelType -->|Other| Error["NotImplementedError()"]
```

**Diagram: Model instantiation logic**

#### Model Instantiation Code

[entry/cityflow_train:42-53]()

```python
if cfg.policy.type == 'md_ppo':
    model_type = cfg.policy.model_name
    if model_type == 'vac':
        model = VAC(**cfg.policy.model)
    elif model_type == 'spvac':
        model = SPVAC(**cfg.policy.model)
    elif model_type == 'devac':
        model = DEVAC(**cfg.policy.model)
    else:
        raise NotImplementedError()
else:
    model = None  # DQN and other policies use default models
```

### Model Architectures

| Model | Description | Use Case |
|-------|-------------|----------|
| **VAC** | Standard Value-Actor-Critic network from DI-engine | General-purpose PPO training |
| **SPVAC** | Shared Projection VAC with additional projection layers | Enhanced feature extraction for complex observations |
| **DEVAC** | Dueling Encoder VAC with separate value/advantage streams | Better value estimation in multi-discrete action spaces |

For DQN-based policies, the model is created automatically by `create_policy()` and does not require explicit instantiation.

**Sources:** [entry/cityflow_train:42-53](), [entry/cityflow_train:17-18]()

---

## Training Components

### Component Initialization

After model creation, the training script initializes four core components:

```mermaid
graph TB
    Policy["create_policy()"]
    
    TBLogger["SummaryWriter<br/>(TensorBoard logger)"]
    
    Learner["BaseLearner<br/>(policy.learn_mode)"]
    Collector["create_serial_collector()<br/>(policy.collect_mode)"]
    Evaluator["InteractionSerialEvaluator<br/>(policy.eval_mode)"]
    ReplayBuffer["create_buffer()<br/>(for off-policy only)"]
    
    Policy --> Learner
    Policy --> Collector
    Policy --> Evaluator
    
    TBLogger --> Learner
    TBLogger --> Collector
    TBLogger --> Evaluator
    TBLogger --> ReplayBuffer
    
    CollectorEnv["collector_env"] --> Collector
    EvaluatorEnv["evaluator_env"] --> Evaluator
```

**Diagram: Training component instantiation**

#### Policy Creation

[entry/cityflow_train:55]()

```python
policy = create_policy(cfg.policy, model=model, enable_field=['learn', 'collect', 'eval'])
```

The policy is created with three operational modes:
- `learn`: For updating policy parameters
- `collect`: For gathering training data
- `eval`: For performance assessment

#### Learner

[entry/cityflow_train:57-58]()

Handles policy updates using training batches. Manages gradient computation, optimizer steps, and checkpoint saving.

#### Collector

[entry/cityflow_train:59-65]()

Gathers experience data from parallel collector environments. Executes the current policy and collects observations, actions, rewards, and done flags.

#### Evaluator

[entry/cityflow_train:66-68]()

Periodically evaluates policy performance on separate evaluator environments. Uses deterministic action selection (no exploration).

#### Replay Buffer

[entry/cityflow_train:69-70]()

For off-policy algorithms (DQN), stores collected experience and provides random sampling for learning. Not used for on-policy algorithms (PPO).

**Sources:** [entry/cityflow_train:55-70]()

---

## Training Loop

### Main Training Workflow

```mermaid
graph TB
    Start["Training Start"]
    BeforeRun["learner.call_hook('before_run')"]
    
    EpsGreedy["Setup epsilon_greedy_fn<br/>(if DQN)"]
    RandomCollect{"cfg.policy.random_collect_size > 0?"}
    CollectRandom["Collect random samples<br/>using random_sample_func"]
    PushRandom["replay_buffer.push()"]
    
    TrainLoop{"For train_iterations"}
    ShouldEval{"evaluator.should_eval()?"}
    Eval["evaluator.eval()"]
    StopCheck{"stop?"}
    
    EpsKwargs{"eps_cfg exists?"}
    CollectWithEps["collector.collect()<br/>with epsilon-greedy"]
    CollectNormal["collector.collect()<br/>without epsilon"]
    
    OnPolicy{"cfg.policy.on_policy?"}
    TrainOnPolicy["learner.train(new_data)"]
    PushOffPolicy["replay_buffer.push(new_data)"]
    
    UpdateLoop["For update_per_collect"]
    Sample["replay_buffer.sample()"]
    SampleCheck{"train_data is None?"}
    TrainOffPolicy["learner.train(train_data)"]
    Priority{"learner.policy.priority?"}
    UpdateBuffer["replay_buffer.update()"]
    
    AfterRun["learner.call_hook('after_run')"]
    Close["Close learner, collector, evaluator"]
    End["Training End"]
    
    Start --> BeforeRun
    BeforeRun --> EpsGreedy
    EpsGreedy --> RandomCollect
    
    RandomCollect -->|Yes| CollectRandom
    CollectRandom --> PushRandom
    PushRandom --> TrainLoop
    RandomCollect -->|No| TrainLoop
    
    TrainLoop -->|Each iteration| ShouldEval
    ShouldEval -->|Yes| Eval
    Eval --> StopCheck
    StopCheck -->|Yes| AfterRun
    StopCheck -->|No| EpsKwargs
    ShouldEval -->|No| EpsKwargs
    
    EpsKwargs -->|Yes| CollectWithEps
    EpsKwargs -->|No| CollectNormal
    CollectWithEps --> OnPolicy
    CollectNormal --> OnPolicy
    
    OnPolicy -->|Yes| TrainOnPolicy
    OnPolicy -->|No| PushOffPolicy
    TrainOnPolicy --> TrainLoop
    
    PushOffPolicy --> UpdateLoop
    UpdateLoop --> Sample
    Sample --> SampleCheck
    SampleCheck -->|Yes| TrainLoop
    SampleCheck -->|No| TrainOffPolicy
    TrainOffPolicy --> Priority
    Priority -->|Yes| UpdateBuffer
    Priority -->|No| UpdateLoop
    UpdateBuffer --> UpdateLoop
    UpdateLoop -->|Done| TrainLoop
    
    TrainLoop -->|Finished| AfterRun
    AfterRun --> Close
    Close --> End
```

**Diagram: Complete training loop flow**

### Initialization Phase

#### Before Run Hook

[entry/cityflow_train:74-75]()

Executes any pre-training setup defined in the learner's hooks.

#### Epsilon-Greedy Setup

[entry/cityflow_train:76-78]()

For DQN policies with exploration, creates an epsilon decay function:

```python
eps_cfg = cfg.policy.other.get('eps', None)
if eps_cfg is not None:
    epsilon_greedy = get_epsilon_greedy_fn(eps_cfg.start, eps_cfg.end, eps_cfg.decay, eps_cfg.type)
```

#### Random Data Collection

[entry/cityflow_train:81-88]()

Before training begins, optionally collect random experience to populate the replay buffer:

```python
if cfg.policy.get('random_collect_size', 0) > 0:
    action_space = collector_env.action_space
    random_sample_func = get_random_sample_func(action_space)
    random_policy = PolicyFactory.get_random_policy(policy.collect_mode, forward_fn=random_sample_func)
    collector.reset_policy(random_policy)
    new_data = collector.collect(n_sample=cfg.policy.random_collect_size)
    replay_buffer.push(new_data, cur_collector_envstep=0)
    collector.reset_policy(policy.collect_mode)
```

### Main Training Iteration

[entry/cityflow_train:90-122]()

#### Evaluation

```python
if evaluator.should_eval(learner.train_iter):
    stop, reward = evaluator.eval(learner.save_checkpoint, learner.train_iter, collector.envstep)
    if stop:
        break
```

Periodically evaluates the current policy and saves checkpoints. Training stops if the evaluator signals completion.

#### Data Collection

```python
if eps_cfg is not None:
    collect_kwargs = {'eps': epsilon_greedy(collector.envstep)}
    new_data = collector.collect(
        cfg.policy.collect.n_sample, train_iter=learner.train_iter, policy_kwargs=collect_kwargs
    )
else:
    new_data = collector.collect(cfg.policy.collect.n_sample, train_iter=learner.train_iter)
```

Collects experience data from parallel environments. For DQN, uses epsilon-greedy exploration that decays over time.

#### On-Policy Learning (PPO)

```python
if cfg.policy.on_policy:
    learner.train(new_data, collector.envstep)
```

For on-policy algorithms, directly trains on newly collected data.

#### Off-Policy Learning (DQN)

```python
else:
    replay_buffer.push(new_data, cur_collector_envstep=collector.envstep)
    for i in range(cfg.policy.learn.update_per_collect):
        train_data = replay_buffer.sample(cfg.policy.learn.batch_size, learner.train_iter)
        if train_data is None:
            logging.warning("Replay buffer's data can only train for {} steps.".format(i))
            break
        learner.train(train_data, collector.envstep)
        if learner.policy.get_attribute('priority'):
            replay_buffer.update(learner.priority_info)
```

For off-policy algorithms:
1. Push new data to replay buffer
2. Sample random batches for training
3. Update policy multiple times per collection phase
4. Update priorities if using prioritized experience replay

### Cleanup Phase

[entry/cityflow_train:123-128]()

```python
learner.call_hook('after_run')
learner.close()
collector.close()
evaluator.close()
```

Properly closes all training components and releases resources.

**Sources:** [entry/cityflow_train:74-128]()

---

## Key Differences from SUMO Training

### CityFlow-Specific Features

| Feature | CityFlow | SUMO |
|---------|----------|------|
| **Dynamic Flow** | Not supported | `--dynamic-flow` flag available |
| **Configuration Format** | JSON | YAML |
| **GUI Support** | Not available in training script | `--gui` flag in evaluation |
| **Environment Config Key** | `config_path` | `sumo_config_path` |
| **Random Seed Handling** | Generic seed parameter | SUMO-specific seed parameter |

### Configuration Differences

**CityFlow** ([entry/cityflow_train:24-25]()):
```python
cityflow_env_config = {'config_path': args.env_cfg}
main_config.env = deep_merge_dicts(main_config.env, cityflow_env_config)
```

**SUMO** (comparison):
```python
sumo_env_config = {'sumo_config_path': args.env_cfg, 'use_gui': args.gui, 'is_libsumo': False}
if args.dynamic_flow:
    sumo_env_config['dynamic_flow_path'] = ...
```

### Command-Line Simplicity

CityFlow training has a simpler command-line interface because:
- No dynamic traffic flow support (feature only in SUMO Arterial7)
- No GUI visualization option
- Simpler environment configuration

### Model Support

Both training scripts support the same policy types and model architectures, with identical model instantiation logic for PPO variants (VAC, SPVAC, DEVAC).

**Sources:** [entry/cityflow_train:24-25](), [docs/source/quick_start.rst:91-148]()

---

## Output and Logging

### Directory Structure

Training produces the following output structure:

```
{exp_name}/
├── tensorboard/          # TensorBoard logs
│   └── events.out.tfevents...
├── ckpt/                 # Policy checkpoints
│   ├── iteration_*.pth.tar
│   └── eval_*.pth.tar
└── log/                  # Text logs
    └── log.txt
```

### TensorBoard Integration

[entry/cityflow_train:57]()

```python
tb_logger = SummaryWriter('./{}/tensorboard/'.format(cfg.exp_name))
```

The TensorBoard logger records:
- Training loss and policy metrics
- Collection statistics (episode return, length)
- Evaluation performance
- Learning rate schedules
- Exploration parameters (epsilon for DQN)

### Monitoring Training

View training progress in real-time:

```bash
tensorboard --logdir={exp_name}/tensorboard
```

**Sources:** [entry/cityflow_train:57-68]()

---

## Complete Entry Point Flow

### End-to-End Execution

```mermaid
graph TB
    CLI["Command-Line Arguments"]
    Main["main(args, seed)"]
    
    subgraph "Configuration"
        ReadCfg["read_ding_config()"]
        MergeCfg["Merge environment config"]
        ApplyOverrides["Apply CLI overrides"]
        Compile["compile_config()"]
    end
    
    subgraph "Environment Setup"
        CreateCollEnv["Create collector environments"]
        CreateEvalEnv["Create evaluator environments"]
        SeedEnvs["Seed environments"]
    end
    
    subgraph "Policy & Model"
        InstModel["Instantiate model<br/>(VAC/SPVAC/DEVAC)"]
        CreatePol["create_policy()"]
    end
    
    subgraph "Training Components"
        InitLogger["Initialize TensorBoard"]
        InitLearner["Initialize BaseLearner"]
        InitCollector["Initialize Collector"]
        InitEvaluator["Initialize Evaluator"]
        InitBuffer["Initialize ReplayBuffer<br/>(off-policy only)"]
    end
    
    subgraph "Training Execution"
        BeforeHook["before_run hook"]
        RandomPhase["Random collection phase"]
        TrainIter["Training iterations loop"]
        AfterHook["after_run hook"]
        Cleanup["Close all components"]
    end
    
    CLI --> Main
    Main --> ReadCfg
    ReadCfg --> MergeCfg
    MergeCfg --> ApplyOverrides
    ApplyOverrides --> Compile
    
    Compile --> CreateCollEnv
    CreateCollEnv --> CreateEvalEnv
    CreateEvalEnv --> SeedEnvs
    
    SeedEnvs --> InstModel
    InstModel --> CreatePol
    
    CreatePol --> InitLogger
    InitLogger --> InitLearner
    InitLearner --> InitCollector
    InitCollector --> InitEvaluator
    InitEvaluator --> InitBuffer
    
    InitBuffer --> BeforeHook
    BeforeHook --> RandomPhase
    RandomPhase --> TrainIter
    TrainIter --> AfterHook
    AfterHook --> Cleanup
```

**Diagram: Complete cityflow_train execution flow**

**Sources:** [entry/cityflow_train:21-129](), [entry/cityflow_train:131-141]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/quick_start.rst](docs/source/quick_start.rst)
- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/sumo_eval](entry/sumo_eval)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)

</details>



## Purpose and Scope

This page documents the evaluation system in DI-smartcross, which is used to assess the performance of trained traffic signal control policies. Evaluation can be performed on both reinforcement learning (RL) policies and baseline policies across SUMO and CityFlow simulators. The evaluation system supports loading trained model checkpoints, running episodes in parallel environments, and computing performance metrics.

For information about the training pipeline, see [Training Pipeline](#4.1). For details on specific training entry points, see [SUMO Training](#4.2) and [CityFlow Training](#4.3). For baseline policy implementations, see [Baseline Policies](#3.1).

## Evaluation Entry Points

DI-smartcross provides two evaluation entry points corresponding to the two supported simulators:

| Entry Point | Simulator | Location | Supported Policies |
|-------------|-----------|----------|-------------------|
| `sumo_eval` | SUMO | [entry/sumo_eval:1-78]() | random, fix, dqn, rainbow, ppo |
| `cityflow_eval` | CityFlow | [entry/cityflow_eval:1-69]() | fix, dqn, ppo |

Both entry points follow a similar architecture but differ in configuration handling and available policy types. SUMO evaluation includes a `random` policy option, while CityFlow uses fixed-time control by default when not in RL mode.

Sources: [entry/sumo_eval:1-78](), [entry/cityflow_eval:1-69]()

## Evaluation Workflow

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>--env-cfg, --ding-cfg<br/>--policy-type, --ckpt-path"]
    
    ConfigLoad["Configuration Loading<br/>read_ding_config()<br/>get_sumo_config()"]
    
    ConfigMerge["Config Compilation<br/>compile_config()<br/>merge environment configs"]
    
    PolicyBranch{"Policy Type?"}
    
    BaselinePolicy["Baseline Policy<br/>RandomPolicy / FixedPolicy<br/>from action_space"]
    
    RLPolicy["RL Policy<br/>create_policy()<br/>load_state_dict()"]
    
    EnvSetup["Environment Setup<br/>get_vec_env_setting()<br/>create_env_manager()"]
    
    Evaluator["InteractionSerialEvaluator<br/>eval() method"]
    
    Episodes["Run n_evaluator_episode<br/>collect rewards"]
    
    Metrics["Output Metrics<br/>final_eval_reward"]
    
    CLI --> ConfigLoad
    ConfigLoad --> ConfigMerge
    ConfigMerge --> PolicyBranch
    ConfigMerge --> EnvSetup
    
    PolicyBranch -->|"random / fix"| BaselinePolicy
    PolicyBranch -->|"dqn / ppo / rainbow"| RLPolicy
    
    BaselinePolicy --> Evaluator
    RLPolicy --> Evaluator
    EnvSetup --> Evaluator
    
    Evaluator --> Episodes
    Episodes --> Metrics
```

**Evaluation Pipeline Workflow**

The evaluation process follows these steps:

1. **Configuration Loading**: Parse command-line arguments and load configuration files
2. **Configuration Compilation**: Merge environment and policy configurations using `compile_config`
3. **Policy Creation**: Instantiate either baseline or RL policy based on `--policy-type`
4. **Environment Setup**: Create evaluation environment manager with specified number of parallel environments
5. **Evaluation Execution**: Use `InteractionSerialEvaluator` to run episodes and collect metrics
6. **Metrics Output**: Return episode rewards and performance statistics

Sources: [entry/sumo_eval:18-60](), [entry/cityflow_eval:17-53]()

## Policy Type Handling

```mermaid
graph LR
    subgraph "Baseline Policies"
        Random["RandomPolicy<br/>smartcross_random<br/>action_space.sample()"]
        Fixed["FixedPolicy<br/>smartcross_fix<br/>cycle through phases"]
    end
    
    subgraph "RL Policies"
        CreatePolicy["create_policy()<br/>DI-engine factory"]
        LoadCheckpoint["torch.load()<br/>state_dict"]
        EvalMode["policy.eval_mode"]
    end
    
    subgraph "Initialization"
        ActionSpace["evaluator_env.action_space<br/>Multi-Discrete space"]
    end
    
    ActionSpace --> Random
    ActionSpace --> Fixed
    
    CreatePolicy --> LoadCheckpoint
    LoadCheckpoint --> EvalMode
```

**Policy Instantiation by Type**

### Baseline Policies

Baseline policies are instantiated directly from the environment's action space without requiring trained checkpoints:

- **RandomPolicy** [smartcross/policy/default_policy.py:10-38](): Samples random actions from the action space at each timestep
- **FixedPolicy** [smartcross/policy/default_policy.py:54-89](): Cycles through signal phases in a fixed sequence

For baseline policies, the configuration type is set to `smartcross_random` or `smartcross_fix` [entry/sumo_eval:25]().

### RL Policies

RL policies are created using DI-engine's `create_policy` factory [entry/sumo_eval:46]() and require a checkpoint file:

1. Create policy instance in eval mode using configuration
2. Load trained weights from checkpoint using `torch.load()` [entry/sumo_eval:48]()
3. Apply state dict to policy model [entry/sumo_eval:49]()

Sources: [smartcross/policy/default_policy.py:1-90](), [entry/sumo_eval:41-49](), [entry/cityflow_eval:36-42]()

## SUMO Evaluation Command-Line Interface

The `sumo_eval` entry point provides the following command-line arguments:

| Argument | Short | Type | Required | Default | Description |
|----------|-------|------|----------|---------|-------------|
| `--ding-cfg` | `-d` | str | No | None | DI-engine policy configuration path |
| `--env-cfg` | `-e` | str | Yes | - | SUMO environment configuration YAML path |
| `--seed` | `-s` | int | No | None | Random seed for reproducibility |
| `--policy-type` | `-p` | str | No | 'dqn' | Policy type: random, fix, dqn, rainbow, ppo |
| `--dynamic-flow` | - | flag | No | False | Enable dynamic traffic flow (arterial7 only) |
| `--env-num` | `-n` | int | No | 1 | Number of parallel evaluation environments |
| `--gui` | - | flag | No | False | Open SUMO GUI for visualization |
| `--ckpt-path` | `-c` | str | No | None | Model checkpoint path for RL policies |

### Usage Examples

Evaluate random baseline policy on WJ3 environment:
```bash
sumo_eval -p random -e smartcross/envs/sumo_wj3_default_config.yaml
```

Evaluate trained DQN policy with checkpoint:
```bash
sumo_eval -p dqn -e smartcross/envs/sumo_wj3_default_config.yaml \
  -d entry/config/sumo_wj3_dqn_default_config.py \
  -c path/to/checkpoint.pth
```

Evaluate with GUI visualization:
```bash
sumo_eval -p dqn --gui -e smartcross/envs/sumo_wj3_default_config.yaml \
  -c path/to/checkpoint.pth
```

Sources: [entry/sumo_eval:63-78](), [docs/source/quick_start.rst:59-89]()

## CityFlow Evaluation Command-Line Interface

The `cityflow_eval` entry point provides the following command-line arguments:

| Argument | Short | Type | Required | Default | Description |
|----------|-------|------|----------|---------|-------------|
| `--ding-cfg` | `-d` | str | No | None | DI-engine policy configuration path |
| `--env-cfg` | `-e` | str | Yes | - | CityFlow JSON configuration path |
| `--seed` | `-s` | int | No | None | Random seed for reproducibility |
| `--policy-type` | `-p` | str | No | 'dqn' | Policy type: fix, dqn, ppo |
| `--env-num` | `-n` | int | No | 1 | Number of parallel evaluation environments |
| `--ckpt-path` | `-c` | str | No | None | Model checkpoint path for RL policies |

### Usage Examples

Evaluate fixed-time baseline policy:
```bash
cityflow_eval -p fix -e path/to/cityflow_config.json
```

Evaluate trained PPO policy with checkpoint:
```bash
cityflow_eval -p ppo -e path/to/cityflow_config.json \
  -d entry/config/cityflow_ppo_config.py \
  -c path/to/checkpoint.pth
```

Sources: [entry/cityflow_eval:56-68](), [docs/source/quick_start.rst:122-148]()

## Environment Configuration for Evaluation

```mermaid
graph TB
    EnvConfig["Environment Config<br/>evaluator_env_num<br/>n_evaluator_episode"]
    
    EnvNumOverride["Command-Line Override<br/>--env-num"]
    
    GetVecEnvSetting["get_vec_env_setting()<br/>parse config"]
    
    EnvFn["env_fn<br/>partial functions"]
    
    EvaluatorEnvCfg["evaluator_env_cfg<br/>list of configs"]
    
    CreateEnvManager["create_env_manager()<br/>cfg.env.manager"]
    
    EnvManager["Environment Manager<br/>parallel environments"]
    
    Seeding["env.seed()<br/>dynamic_seed=False"]
    
    EnvConfig --> EnvNumOverride
    EnvNumOverride --> GetVecEnvSetting
    
    GetVecEnvSetting --> EnvFn
    GetVecEnvSetting --> EvaluatorEnvCfg
    
    EnvFn --> CreateEnvManager
    EvaluatorEnvCfg --> CreateEnvManager
    
    CreateEnvManager --> EnvManager
    EnvManager --> Seeding
```

**Environment Setup Process**

The evaluation system creates environment managers with the following configuration:

1. **Environment Count Override** [entry/sumo_eval:31-34](): Command-line `--env-num` overrides config settings
2. **Episode Count Adjustment** [entry/sumo_eval:33-34](): Ensures `n_evaluator_episode >= evaluator_env_num`
3. **Environment Creation** [entry/sumo_eval:35-36](): Uses `get_vec_env_setting` and `create_env_manager`
4. **Seeding** [entry/sumo_eval:37-39](): Sets fixed seed with `dynamic_seed=False` for reproducibility

The environment manager created for evaluation differs from training in that it typically uses fewer parallel environments (default 1) and runs with deterministic seeding for consistent benchmarking.

Sources: [entry/sumo_eval:31-39](), [entry/cityflow_eval:25-34]()

## InteractionSerialEvaluator Component

```mermaid
graph TB
    subgraph "InteractionSerialEvaluator"
        EvalConfig["cfg.policy.eval.evaluator<br/>stop_value, etc."]
        EvalEnv["evaluator_env<br/>environment manager"]
        EvalPolicy["policy<br/>eval_mode"]
    end
    
    subgraph "eval() Method"
        Input["eval(None, -1, -1, n_episodes)"]
        RunEpisodes["Run episodes<br/>collect observations<br/>execute actions"]
        CollectRewards["Aggregate rewards<br/>per episode"]
        Output["return stop_flag, eval_reward"]
    end
    
    EvalConfig --> Input
    EvalEnv --> Input
    EvalPolicy --> Input
    
    Input --> RunEpisodes
    RunEpisodes --> CollectRewards
    CollectRewards --> Output
```

**Evaluator Execution Flow**

The `InteractionSerialEvaluator` [entry/sumo_eval:51-55]() is instantiated with:
- **Configuration**: Evaluator-specific settings from `cfg.policy.eval.evaluator`
- **Environment Manager**: Parallel evaluation environments
- **Policy**: Policy instance in eval mode

The `eval()` method [entry/sumo_eval:56]() is called with:
- First three arguments set to `None`, `-1`, `-1` (unused in serial evaluation)
- `n_evaluator_episode`: Number of episodes to run from `cfg.env.n_evaluator_episode`

The method returns:
- **stop_flag**: Boolean indicating if stop condition reached (ignored in standalone evaluation)
- **eval_reward**: List of dictionaries containing `final_eval_reward` for each episode

Sources: [entry/sumo_eval:51-57](), [entry/cityflow_eval:44-50]()

## Evaluation Metrics and Output

```mermaid
graph LR
    EpisodeRuns["Episode Executions<br/>n_evaluator_episode times"]
    
    RewardCollection["Reward Collection<br/>final_eval_reward per episode"]
    
    TensorExtract["Extract Tensor Values<br/>.item() method"]
    
    ListFormat["List of Rewards<br/>[reward1, reward2, ...]"]
    
    PrintOutput["Console Output<br/>Performance summary"]
    
    EpisodeRuns --> RewardCollection
    RewardCollection --> TensorExtract
    TensorExtract --> ListFormat
    ListFormat --> PrintOutput
```

**Metrics Processing**

After evaluation completes, metrics are processed as follows [entry/sumo_eval:56-58]():

1. **Raw Output**: `evaluator.eval()` returns list of dictionaries with `final_eval_reward` tensors
2. **Extraction**: Convert tensors to Python floats using `.item()` method
3. **List Creation**: Aggregate into simple list of reward values
4. **Output**: Print formatted string showing all episode rewards

The `final_eval_reward` metric represents the cumulative reward over an entire episode, which is the primary performance indicator for traffic signal control policies. Lower values (less negative) generally indicate better performance, as rewards in traffic control are often negative penalties based on queue lengths, wait times, or delays.

Example output:
```
Eval is over! The performance is [-234.5, -245.2, -221.8]
```

Sources: [entry/sumo_eval:56-58](), [entry/cityflow_eval:49-51]()

## Configuration Merging for Evaluation

### SUMO Configuration Merging

```mermaid
graph TB
    PolicyType{"Policy Type"}
    
    subgraph "Baseline Path"
        DefaultConfig["sumo_eval_default_config<br/>main_config, create_config"]
        LoadEnvYAML["yaml.safe_load()<br/>sumoenv_cfg"]
        DeepMerge["deep_merge_dicts()<br/>env cfg into main"]
        SetPolicyType["create_config.policy.type<br/>= 'smartcross_X'"]
    end
    
    subgraph "RL Path"
        GetSumoConfig["get_sumo_config(args)<br/>load ding_cfg + env_cfg"]
    end
    
    CompileConfig["compile_config()<br/>auto=True, save_cfg=False"]
    
    PolicyType -->|"random/fix"| DefaultConfig
    PolicyType -->|"dqn/rainbow/ppo"| GetSumoConfig
    
    DefaultConfig --> LoadEnvYAML
    LoadEnvYAML --> DeepMerge
    DeepMerge --> SetPolicyType
    
    SetPolicyType --> CompileConfig
    GetSumoConfig --> CompileConfig
```

**SUMO Evaluation Configuration Process**

For baseline policies [entry/sumo_eval:19-26]():
1. Import default evaluation config from `entry/sumo_config/sumo_eval_default_config`
2. Load SUMO environment config from YAML file
3. Merge environment config into main config using `deep_merge_dicts`
4. Set policy type to `smartcross_random` or `smartcross_fix`

For RL policies [entry/sumo_eval:27]():
1. Use `get_sumo_config()` utility to load both DI-engine config and environment config
2. Policy type is automatically parsed from DI-engine config file

Additional overrides [entry/sumo_eval:28-29]():
- `--gui` flag enables SUMO visualization
- Configuration is compiled with `auto=True` and `save_cfg=False` for evaluation

Sources: [entry/sumo_eval:18-30]()

### CityFlow Configuration Merging

```mermaid
graph TB
    LoadDingCfg["read_ding_config(ding_cfg)<br/>main_config, create_config"]
    
    EnvCfgPath["cityflow_env_config<br/>config_path: args.env_cfg"]
    
    PolicyOverride["create_config.policy.type<br/>= 'smartcross_fix' if fix"]
    
    DeepMerge["deep_merge_dicts()<br/>env config into main"]
    
    CompileConfig["compile_config()<br/>auto=True, save_cfg=False"]
    
    LoadDingCfg --> PolicyOverride
    EnvCfgPath --> DeepMerge
    PolicyOverride --> DeepMerge
    DeepMerge --> CompileConfig
```

**CityFlow Evaluation Configuration Process**

The CityFlow evaluation follows a simpler merging process [entry/cityflow_eval:18-24]():

1. Load DI-engine configuration using `read_ding_config()`
2. Create environment config dictionary with `config_path` pointing to CityFlow JSON
3. Override policy type to `smartcross_fix` if using fixed-time baseline
4. Merge configs and compile with `compile_config()`

Note: CityFlow does not have a `random` policy option; fixed-time control is the only baseline.

Sources: [entry/cityflow_eval:17-24]()

## Parallel Evaluation Environments

The evaluation system supports running multiple environments in parallel to speed up evaluation:

| Configuration | Default | Override | Purpose |
|---------------|---------|----------|---------|
| `evaluator_env_num` | 1 | `--env-num` | Number of parallel environments |
| `n_evaluator_episode` | varies | auto-adjusted | Total episodes to run |

When `--env-num` is specified, the system ensures `n_evaluator_episode >= evaluator_env_num` [entry/sumo_eval:33-34]() so that each environment runs at least one episode. Episodes are distributed across the parallel environments by the environment manager.

For deterministic evaluation results, it is recommended to use `--env-num 1` with a fixed `--seed` value.

Sources: [entry/sumo_eval:31-34](), [entry/cityflow_eval:25-28]()

## Evaluation Cleanup

After evaluation completes, the system properly closes resources:

```python
evaluator.close()
```

This ensures:
- All environment processes are terminated [entry/sumo_eval:59]()
- SUMO/CityFlow simulator connections are closed
- Temporary files are cleaned up
- Resources are released

The return value (list of episode rewards) is then available for further analysis or comparison with other policies.

Sources: [entry/sumo_eval:59-60](), [entry/cityflow_eval:52-53]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_dqn_default_config.py](entry/cityflow_config/cityflow_grid_dqn_default_config.py)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



This document provides an overview of the configuration system in DI-smartcross. Configuration controls all aspects of training and evaluation, including environment setup, observation/action/reward definitions, policy hyperparameters, and training parameters.

For detailed information on specific configuration topics, see:
- [Configuration System](#5.1) - Configuration loading, merging, and compilation mechanisms
- [Environment Configuration](#5.2) - Environment-specific parameters (observations, actions, rewards)
- [Policy Configuration](#5.3) - Policy architecture and learning parameters
- [Multi-Agent Configuration](#5.4) - Single-agent vs multi-agent setup

## Configuration System Overview

DI-smartcross uses a two-level configuration architecture that separates concerns between the RL framework (DI-engine) and the traffic simulation environment:

```mermaid
graph TB
    subgraph "Configuration Sources"
        DingConfig["DI-engine Config<br/>(Python/YAML)"]
        EnvConfig["Environment Config<br/>(YAML)"]
        SUMOConfig["SUMO Config<br/>(XML .sumocfg)"]
    end
    
    subgraph "Configuration Processing"
        ReadDing["read_ding_config()"]
        LoadEnv["yaml.safe_load()"]
        MergeConfig["deep_merge_dicts()"]
    end
    
    subgraph "Configuration Outputs"
        MainConfig["main_config"]
        CreateConfig["create_config"]
    end
    
    subgraph "Runtime Components"
        EnvManager["Environment Manager"]
        Policy["Policy Instance"]
        Learner["Learner"]
        Collector["Collector"]
        Evaluator["Evaluator"]
    end
    
    DingConfig --> ReadDing
    EnvConfig --> LoadEnv
    
    ReadDing --> MainConfig
    ReadDing --> CreateConfig
    LoadEnv --> MergeConfig
    MainConfig --> MergeConfig
    
    MergeConfig --> MainConfig
    
    MainConfig --> EnvManager
    MainConfig --> Policy
    MainConfig --> Learner
    MainConfig --> Collector
    MainConfig --> Evaluator
    
    CreateConfig --> EnvManager
    CreateConfig --> Policy
    
    SUMOConfig -.referenced by.-> EnvConfig
    
    style MainConfig fill:#f9f9f9
    style CreateConfig fill:#f9f9f9
```

**Diagram 1: Configuration System Architecture**

Sources: [smartcross/utils/config_utils.py:10-26](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117]()

### Two-Level Configuration Architecture

The configuration system separates **DI-engine configuration** (policy, training loop, replay buffer) from **environment configuration** (observations, actions, rewards, simulator settings).

**DI-engine Configuration** includes:
- `main_config`: Policy parameters, training hyperparameters, evaluation settings
- `create_config`: Component instantiation instructions (environment type, policy type, manager type)

**Environment Configuration** includes:
- Simulator settings (SUMO/CityFlow paths, episode duration, phase durations)
- Observation definitions (types, grid sizes, normalization)
- Action definitions (action space type, multi-discrete encoding)
- Reward definitions (reward types, weighting)

Sources: [smartcross/utils/config_utils.py:10-38](), [docs/source/rl_environments.rst:11-42]()

### Configuration File Formats

DI-smartcross supports multiple configuration file formats:

| Format | Extension | Use Case | Required Variables |
|--------|-----------|----------|-------------------|
| Python | `.py` | DI-engine policy configs | `main_config`, `create_config` |
| YAML | `.yaml` | Environment configs | `env` dictionary |
| JSON | `.json` | CityFlow simulator configs | CityFlow-specific schema |
| XML | `.sumocfg` | SUMO simulator configs | SUMO-specific schema |

The `read_ding_config()` function [smartcross/utils/config_utils.py:10-26]() handles both Python and YAML formats for DI-engine configurations, dynamically importing Python modules or parsing YAML files as needed.

Sources: [smartcross/utils/config_utils.py:10-26]()

## Configuration Structure

```mermaid
graph TB
    subgraph "DI-engine Config File"
        MainConfig["main_config dict"]
        CreateConfig["create_config dict"]
    end
    
    subgraph "main_config Structure"
        EnvSection["env:<br/>- manager settings<br/>- obs_type<br/>- durations<br/>- collector/evaluator nums"]
        PolicySection["policy:<br/>- cuda<br/>- model<br/>- learn<br/>- collect<br/>- eval<br/>- other"]
    end
    
    subgraph "create_config Structure"
        EnvManagerType["env_manager:<br/>- type"]
        EnvType["env:<br/>- import_names<br/>- type"]
        PolicyType["policy:<br/>- import_names<br/>- type"]
    end
    
    subgraph "Environment Config File"
        EnvDict["env dict"]
    end
    
    subgraph "env dict Structure"
        SimSettings["Simulator Settings:<br/>- sumocfg_path/cityflow_cfg<br/>- gui<br/>- max_episode_steps<br/>- green_duration<br/>- yellow_duration"]
        ObsSettings["obs:<br/>- obs_type<br/>- lane_grid_num<br/>- use_centralized_obs"]
        ActionSettings["action:<br/>- action_type<br/>- use_multi_discrete"]
        RewardSettings["reward:<br/>- reward_type<br/>- use_centralized_reward"]
    end
    
    MainConfig --> EnvSection
    MainConfig --> PolicySection
    CreateConfig --> EnvManagerType
    CreateConfig --> EnvType
    CreateConfig --> PolicyType
    
    EnvDict --> SimSettings
    EnvDict --> ObsSettings
    EnvDict --> ActionSettings
    EnvDict --> RewardSettings
    
    EnvDict -.merged into.-> EnvSection
    
    style MainConfig fill:#f9f9f9
    style CreateConfig fill:#f9f9f9
    style EnvDict fill:#f9f9f9
```

**Diagram 2: Configuration Structure Hierarchy**

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-117](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

### Main Configuration Components

The `main_config` dictionary contains two primary sections:

**`env` section**: Environment and data collection parameters
- `manager`: Subprocess management settings (`shared_memory`, `context`, `retry_type`)
- `obs_type`: List of observation types (e.g., `['phase', 'lane_vehicle_num']`)
- `max_episode_steps` or `max_episode_duration`: Episode length
- `green_duration`, `yellow_duration`: Traffic phase durations
- `collector_env_num`: Number of parallel data collection environments
- `evaluator_env_num`: Number of parallel evaluation environments
- `n_evaluator_episode`: Episodes per evaluation
- `stop_value`: Training convergence threshold

**`policy` section**: Policy architecture and training parameters
- `cuda`: GPU usage flag
- `model`: Neural network architecture specification
- `learn`: Learning hyperparameters (batch size, learning rate, etc.)
- `collect`: Data collection parameters (unroll length, sample count)
- `eval`: Evaluation frequency and settings
- `other`: Algorithm-specific parameters (epsilon decay, replay buffer)

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-98](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:3-76]()

### Environment Configuration Section

Environment configurations define simulator-specific and RL interface parameters:

**SUMO Environment Configuration** [smartcross/envs/sumo_wj3_default_config.yaml:1-24]():
```yaml
env:
  sumocfg_path: 'sumo_wj3/rl_wj.sumocfg'
  gui: False
  inference: False
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  tls: ['ftddj_wjj', 'ftddj_frj', 'htddj_gsndj']
  obs:
    obs_type: [phase, lane_pos_vec]
    lane_grid_num: 10
    queue_len_ratio: 7.5
    use_centralized_obs: True
    padding: False
  action:
    action_type: change
    use_multi_discrete: True
  reward:
    use_centralized_reward: True
    reward_type:
      queue_len: 1.0
```

**CityFlow Environment Configuration** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:6-23]():
```python
env=dict(
    obs_type=['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num'],
    max_episode_duration=1000,
    green_duration=30,
    yellow_duration=5,
    red_duration=0,
    n_evaluator_episode=1,
    stop_value=0,
    collector_env_num=15,
    evaluator_env_num=1,
)
```

Sources: [smartcross/envs/sumo_wj3_default_config.yaml:1-24](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:6-23](), [docs/source/rl_environments.rst:29-41]()

### Policy Configuration Section

Policy configuration includes model architecture and training algorithm parameters:

**DQN Policy Configuration** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:25-97]():
- `model`: Network architecture (observation shape, action shape, dueling head)
- `learn`: Training parameters (update frequency, batch size, target network update)
- `collect`: Data collection (unroll length, sample count per collect)
- `other`: DQN-specific settings (epsilon decay, replay buffer size)

**PPO Policy Configuration** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:24-76]():
- `model`: Actor-critic architecture specification
- `learn`: On-policy training (epochs per collect, clip ratio, entropy weight)
- `collect`: GAE parameters (discount factor, lambda)

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:25-97](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:24-76]()

### Create Configuration Section

The `create_config` dictionary specifies how components are instantiated:

```python
create_config = dict(
    env_manager=dict(type='subprocess'),
    env=dict(
        import_names=['smartcross.envs.cityflow_env'],
        type='cityflow_env',
    ),
    policy=dict(
        import_names=['dizoo.common.policy.md_dqn'],
        type='md_dqn',
    ),
)
```

- `env_manager.type`: Environment manager type (`'subprocess'` or `'base'`)
- `env.import_names`: Module paths to import for environment registration
- `env.type`: Environment registry key
- `policy.import_names`: Module paths to import for policy registration
- `policy.type`: Policy registry key

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:101-113](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:79-91]()

## Configuration Loading Process

```mermaid
sequenceDiagram
    participant User
    participant ConfigUtils["config_utils"]
    participant DingEngine["DI-engine"]
    participant EnvFactory["Environment Factory"]
    participant PolicyFactory["Policy Factory"]
    
    Note over User,PolicyFactory: Configuration Loading Phase
    User->>ConfigUtils: get_sumo_config(args)
    ConfigUtils->>ConfigUtils: read_ding_config(ding_cfg)
    
    alt Config is .py file
        ConfigUtils->>ConfigUtils: import_module(cfg_module)
        ConfigUtils->>ConfigUtils: Extract main_config, create_config
    else Config is .yaml file
        ConfigUtils->>ConfigUtils: yaml.safe_load()
        ConfigUtils->>ConfigUtils: EasyDict conversion
    end
    
    ConfigUtils->>ConfigUtils: yaml.safe_load(env_cfg)
    ConfigUtils->>ConfigUtils: deep_merge_dicts(env_cfg, main_cfg)
    ConfigUtils-->>User: main_config, create_config
    
    Note over User,PolicyFactory: Component Instantiation
    User->>DingEngine: compile_config(main_config, create_config)
    DingEngine-->>User: compiled_config
    
    User->>EnvFactory: create_env_manager(compiled_config)
    EnvFactory->>EnvFactory: Import from env.import_names
    EnvFactory->>EnvFactory: Create env instances
    EnvFactory-->>User: env_manager
    
    User->>PolicyFactory: create_policy(compiled_config)
    PolicyFactory->>PolicyFactory: Import from policy.import_names
    PolicyFactory->>PolicyFactory: Instantiate policy
    PolicyFactory-->>User: policy
```

**Diagram 3: Configuration Loading and Component Instantiation Sequence**

Sources: [smartcross/utils/config_utils.py:10-38]()

### Reading Configuration Files

The `read_ding_config()` function handles DI-engine configuration loading:

1. **Determine file type** from extension (`.py` or `.yaml`)
2. **Python files**: Import module dynamically, extract `main_config` and `create_config` from module namespace
3. **YAML files**: Use `yaml.safe_load()` to parse, convert to `EasyDict` for dot notation access
4. **Validation**: Ensure both `main_config` and `create_config` are present

```python
# Example usage from tests
with open('smartcross/envs/sumo_wj3_default_config.yaml') as f:
    cfg = yaml.safe_load(f)
cfg = EasyDict(cfg)
env = SumoEnv(config=cfg.env)
```

Sources: [smartcross/utils/config_utils.py:10-26](), [smartcross/envs/tests/test_sumo_env.py:12-16](), [docs/source/rl_environments.rst:16-25]()

### Configuration Merging

The `get_sumo_config()` function merges environment configuration with DI-engine configuration:

1. **Load DI-engine config** using `read_ding_config(args.ding_cfg)`
2. **Load environment config** from YAML file using `yaml.safe_load(args.env_cfg)`
3. **Merge configurations** using `deep_merge_dicts(sumoenv_cfg, main_cfg)`
   - Environment config values override DI-engine config for conflicting keys
   - Nested dictionaries are merged recursively
4. **Return merged config** for environment instantiation

The merging ensures environment-specific settings (observations, actions, rewards) take precedence while preserving policy and training settings from the DI-engine config.

Sources: [smartcross/utils/config_utils.py:29-38]()

## Configuration Examples

### SUMO Environment Configuration

**WJ3 Environment** [smartcross/envs/sumo_wj3_default_config.yaml:1-24]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sumocfg_path` | `'sumo_wj3/rl_wj.sumocfg'` | Path to SUMO configuration XML |
| `gui` | `False` | Disable SUMO GUI for training |
| `max_episode_steps` | `1500` | Maximum steps per episode |
| `green_duration` | `10` | Green phase duration (seconds) |
| `yellow_duration` | `3` | Yellow phase duration (seconds) |
| `tls` | `['ftddj_wjj', 'ftddj_frj', 'htddj_gsndj']` | Traffic light IDs |
| `obs.obs_type` | `[phase, lane_pos_vec]` | Observation types |
| `obs.lane_grid_num` | `10` | Grid subdivisions for lane occupancy |
| `obs.use_centralized_obs` | `True` | Concatenate all crossing observations |
| `action.use_multi_discrete` | `True` | Use MultiDiscrete action space |
| `reward.reward_type.queue_len` | `1.0` | Queue length reward weight |

Sources: [smartcross/envs/sumo_wj3_default_config.yaml:1-24](), [docs/source/rl_environments.rst:29-66]()

### CityFlow Environment Configuration

**Grid 2x3 DQN Configuration** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-98]():

**Environment Section**:
- `obs_type`: `['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']`
- `max_episode_duration`: `1000` steps
- `green_duration`: `30` seconds
- `yellow_duration`: `5` seconds
- `collector_env_num`: `15` parallel environments
- `evaluator_env_num`: `1` evaluation environment

**Policy Section**:
- `model.obs_shape`: `264` (observation dimension)
- `model.action_shape`: `[4] * 6` (4 phases × 6 crossings)
- `model.dueling`: `True` (dueling DQN architecture)
- `learn.batch_size`: `64`
- `learn.learning_rate`: `1e-4`
- `learn.target_update_freq`: `100` steps
- `collect.n_sample`: `600` samples per collect
- `other.eps.start`: `0.95` (initial exploration)
- `other.eps.end`: `0.1` (final exploration)
- `other.replay_buffer.replay_buffer_size`: `400000`

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-98]()

### Policy Configuration

**PPO Multi-Agent Configuration** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:3-76]():

Key differences from DQN:
- `learn.epoch_per_collect`: `4` (on-policy learning)
- `learn.clip_ratio`: `0.2` (PPO clipping)
- `learn.entropy_weight`: `0.01` (exploration bonus)
- `collect.gae_lambda`: `0.95` (GAE parameter)
- No replay buffer (on-policy algorithm)

Sources: [entry/cityflow_config/cityflow_grid_ppo_default_config.py:3-76](), [docs/source/rl_environments.rst:68-74]()

## Configuration Best Practices

### Observation Configuration
- Use `use_centralized_obs: True` for single-agent control of multiple crossings
- Set `use_centralized_obs: False` with `multi_agent` policy config for multi-agent training
- Choose `obs_type` based on environment complexity (simple: `phase` only, complex: add `lane_pos_vec`, `queue_len`)

### Action Configuration
- Set `use_multi_discrete: True` to reduce action space dimensionality
- Use `action_type: change` for explicit phase change actions

### Reward Configuration
- Weight multiple reward types (e.g., `queue_len: 1.0, wait_time: 0.5`)
- Use `use_centralized_reward: True` for single-agent scenarios
- Set `use_centralized_reward: False` for independent multi-agent rewards

### Training Configuration
- Increase `collector_env_num` for faster data collection (15-30 typical)
- Set `evaluator_env_num: 1` (single environment sufficient for evaluation)
- Adjust `max_episode_steps` based on traffic pattern complexity (1000-3000 typical)

Sources: [docs/source/rl_environments.rst:11-74](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_train](entry/cityflow_train)
- [entry/sumo_train](entry/sumo_train)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



## Purpose and Scope

The Configuration System manages how DI-smartcross loads, merges, and compiles configuration parameters from multiple sources. This system handles both DI-engine policy configurations and environment-specific settings, merging them into a single unified configuration object that drives training and evaluation.

This page covers the configuration infrastructure and merging mechanisms. For specific configuration parameters, see [Environment Configuration](#5.2) for observation/action/reward settings, [Policy Configuration](#5.3) for learning hyperparameters, and [Multi-Agent Configuration](#5.4) for single vs. multi-agent modes.

## Configuration Architecture

The configuration system operates in three distinct phases: loading from multiple sources, merging into a unified structure, and compiling into runtime-ready objects.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command-Line Arguments<br/>--ding-cfg, --env-cfg, --seed"]
        DingCfg["DI-engine Config<br/>.py or .yaml files"]
        EnvCfg["Environment Config<br/>.yaml files"]
        XMLCfg["SUMO XML Config<br/>.sumocfg files"]
    end
    
    subgraph "Loading Layer"
        ReadDing["read_ding_config()<br/>smartcross/utils/config_utils.py"]
        GetSumo["get_sumo_config()<br/>smartcross/utils/config_utils.py"]
        ParseXML["get_sumocfg_inputs()<br/>smartcross/utils/config_utils.py"]
    end
    
    subgraph "Merging Layer"
        DeepMerge["deep_merge_dicts()<br/>ding.utils"]
        Override["CLI argument overrides<br/>env_num, exp_name, etc"]
    end
    
    subgraph "Compilation Layer"
        CompileConfig["compile_config()<br/>ding.config"]
        AutoComplete["Auto-completion<br/>seed, spaces, etc"]
    end
    
    subgraph "Output"
        RuntimeCfg["Runtime Configuration<br/>cfg object with .env, .policy"]
        EnvSettings["Environment Settings<br/>get_vec_env_setting()"]
    end
    
    CLI --> Override
    DingCfg --> ReadDing
    EnvCfg --> ReadDing
    EnvCfg --> GetSumo
    XMLCfg --> ParseXML
    
    ReadDing --> DeepMerge
    GetSumo --> DeepMerge
    Override --> DeepMerge
    
    DeepMerge --> CompileConfig
    CompileConfig --> AutoComplete
    AutoComplete --> RuntimeCfg
    RuntimeCfg --> EnvSettings
```

**Diagram: Configuration Processing Pipeline**

Sources: [entry/cityflow_train:1-141](), [entry/sumo_train:1-124](), [smartcross/utils/config_utils.py:1-59]()

## Configuration Sources

DI-smartcross accepts configuration from four primary sources, each serving a distinct purpose:

| Source Type | Format | Purpose | Examples |
|------------|--------|---------|----------|
| DI-engine Config | Python or YAML | Policy hyperparameters, model architecture, training settings | `dqn_config.py`, `ppo_config.yaml` |
| Environment Config | YAML | Observation/action/reward types, episode settings | `sumo_wj3_default_config.yaml` |
| SUMO XML Config | XML | SUMO-specific simulation parameters, network files, routes | `rl_wj.sumocfg` |
| Command-Line Args | CLI flags | Runtime overrides for env counts, seeds, experiment names | `--collect-env-num 15` |

Sources: [entry/cityflow_train:22-31](), [entry/sumo_train:18-27]()

## Configuration Loading

### DI-engine Configuration Loading

The `read_ding_config()` function loads DI-engine configurations from either Python modules or YAML files:

```mermaid
graph LR
    Input["Config File Path<br/>cfg_path"]
    CheckSuffix["Check file suffix"]
    PyPath["Python Module<br/>.py"]
    YAMLPath["YAML File<br/>.yaml"]
    ImportModule["import_module()<br/>load as Python module"]
    YAMLLoad["yaml.safe_load()<br/>parse YAML"]
    Extract["Extract main_config<br/>and create_config"]
    Output["Return<br/>(main_config, create_config)"]
    
    Input --> CheckSuffix
    CheckSuffix -->|".py"| PyPath
    CheckSuffix -->|".yaml"| YAMLPath
    PyPath --> ImportModule
    YAMLPath --> YAMLLoad
    ImportModule --> Extract
    YAMLLoad --> Extract
    Extract --> Output
```

**Diagram: read_ding_config() Flow**

The function expects two variables in the configuration file:
- `main_config`: Core configuration dictionary containing `env` and `policy` sections
- `create_config`: Factory configuration for creating policy/environment instances

Sources: [smartcross/utils/config_utils.py:10-26]()

### SUMO Configuration Loading

For SUMO environments, `get_sumo_config()` performs a two-stage load:

1. **Load DI-engine config** via `read_ding_config()`
2. **Load environment YAML** containing SUMO-specific settings
3. **Deep merge** environment config into main config

```mermaid
sequenceDiagram
    participant Caller as "Training Script"
    participant GetSumo as "get_sumo_config()"
    participant ReadDing as "read_ding_config()"
    participant DeepMerge as "deep_merge_dicts()"
    
    Caller->>GetSumo: args (ding_cfg, env_cfg)
    GetSumo->>ReadDing: args.ding_cfg
    ReadDing-->>GetSumo: main_cfg, create_config
    GetSumo->>GetSumo: Load args.env_cfg as YAML
    GetSumo->>DeepMerge: (sumoenv_cfg, main_cfg)
    DeepMerge-->>GetSumo: merged main_cfg
    GetSumo-->>Caller: (main_cfg, create_config)
```

**Diagram: SUMO Configuration Loading Sequence**

Sources: [smartcross/utils/config_utils.py:29-38](), [entry/sumo_train:19]()

### CityFlow Configuration Loading

CityFlow uses a simpler approach since its environment configuration is embedded in JSON files:

1. **Load DI-engine config** via `read_ding_config()`
2. **Create minimal dict** with `config_path` pointing to CityFlow JSON
3. **Deep merge** into `main_config.env`

Sources: [entry/cityflow_train:22-25]()

### SUMO XML Configuration Parsing

The `get_sumocfg_inputs()` function parses SUMO's `.sumocfg` XML files to extract file paths for network definitions, route files, and additional files:

```python
# Example XML structure parsed:
# <configuration>
#   <input>
#     <net-file value="network.net.xml"/>
#     <route-files value="routes.rou.xml"/>
#   </input>
# </configuration>
```

The function:
- Parses XML using `xml.etree.ElementTree`
- Extracts values from `<input>` tags
- Converts relative paths to absolute paths
- Handles comma-separated lists of files

Sources: [smartcross/utils/config_utils.py:41-58]()

## Configuration Merging

### Deep Merge Strategy

DI-smartcross uses `deep_merge_dicts()` from DI-engine to recursively merge configuration dictionaries. The merge strategy follows these rules:

| Scenario | Behavior |
|----------|----------|
| Both values are dicts | Recursively merge nested dicts |
| Source value exists, target doesn't | Add source key-value to target |
| Both values exist, non-dict | Source value overwrites target value |
| Source is None | Target value preserved |

Sources: [smartcross/utils/config_utils.py:36](), [entry/cityflow_train:25]()

### Command-Line Argument Overrides

After loading and merging file-based configs, command-line arguments provide final overrides:

```mermaid
graph TB
    MergedCfg["Merged Configuration<br/>main_config"]
    
    subgraph "CLI Overrides"
        CollectNum["--collect-env-num<br/>Override collector_env_num"]
        EvalNum["--evaluate-env-num<br/>Override evaluator_env_num"]
        ExpName["--exp-name<br/>Override exp_name"]
        DynFlow["--dynamic-flow<br/>Enable dynamic routes"]
    end
    
    FinalCfg["Final Configuration<br/>Ready for compilation"]
    
    MergedCfg --> CollectNum
    MergedCfg --> EvalNum
    MergedCfg --> ExpName
    MergedCfg --> DynFlow
    
    CollectNum --> FinalCfg
    EvalNum --> FinalCfg
    ExpName --> FinalCfg
    DynFlow --> FinalCfg
```

**Diagram: Command-Line Override Application**

Sources: [entry/cityflow_train:26-31](), [entry/sumo_train:20-27]()

### Merge Order and Priority

Configuration values are applied in the following priority order (later overrides earlier):

1. **DI-engine defaults** (from policy/algorithm implementations)
2. **DI-engine config file** (`.py` or `.yaml`)
3. **Environment config file** (`.yaml`)
4. **Command-line arguments** (highest priority)

This allows users to maintain base configurations in files while flexibly overriding specific values at runtime.

Sources: [entry/cityflow_train:22-31](), [entry/sumo_train:18-27]()

## Configuration Compilation

### The compile_config() Function

After merging, `compile_config()` from DI-engine transforms the configuration into a runtime-ready object:

```python
cfg = compile_config(
    main_config,           # Merged configuration dict
    create_cfg=create_config,  # Factory configuration
    seed=seed,            # Random seed
    auto=True            # Enable auto-completion
)
```

The compilation process:

1. **Validates** configuration structure and required fields
2. **Auto-completes** missing fields with sensible defaults
3. **Converts** plain dicts to `EasyDict` objects for attribute access
4. **Injects** seed into relevant subsystems
5. **Resolves** dependencies between configuration sections

Sources: [entry/cityflow_train:33](), [entry/sumo_train:28]()

### Auto-Completion Features

When `auto=True`, `compile_config()` automatically:

| Feature | Description |
|---------|-------------|
| **Environment counts** | Sets collector/evaluator environment numbers if not specified |
| **Action/Observation spaces** | Infers spaces from environment type |
| **Batch sizes** | Calculates batch sizes based on algorithm and environment count |
| **Logging paths** | Creates experiment directories based on `exp_name` |
| **Seed propagation** | Distributes seed to all components requiring randomization |

Sources: [entry/cityflow_train:33](), [entry/sumo_train:28]()

### Configuration Object Structure

After compilation, the `cfg` object has this structure:

```mermaid
graph TB
    cfg["cfg<br/>(compiled EasyDict)"]
    
    subgraph "Top-Level Keys"
        env["cfg.env<br/>Environment settings"]
        policy["cfg.policy<br/>Policy configuration"]
        seed["cfg.seed<br/>Random seed"]
        exp["cfg.exp_name<br/>Experiment name"]
    end
    
    subgraph "cfg.env Structure"
        envType["env.type<br/>'sumo_wj3', 'cityflow'"]
        envManager["env.manager<br/>subprocess/base"]
        envCollector["env.collector_env_num"]
        envEvaluator["env.evaluator_env_num"]
        envObs["env.obs<br/>observation config"]
        envAction["env.action<br/>action config"]
        envReward["env.reward<br/>reward config"]
    end
    
    subgraph "cfg.policy Structure"
        polType["policy.type<br/>'dqn', 'ppo', etc"]
        polLearn["policy.learn<br/>learner config"]
        polCollect["policy.collect<br/>collector config"]
        polEval["policy.eval<br/>evaluator config"]
        polModel["policy.model<br/>network architecture"]
        polOther["policy.other<br/>buffer, eps, etc"]
    end
    
    cfg --> env
    cfg --> policy
    cfg --> seed
    cfg --> exp
    
    env --> envType
    env --> envManager
    env --> envCollector
    env --> envEvaluator
    env --> envObs
    env --> envAction
    env --> envReward
    
    policy --> polType
    policy --> polLearn
    policy --> polCollect
    policy --> polEval
    policy --> polModel
    policy --> polOther
```

**Diagram: Compiled Configuration Structure**

Sources: [entry/cityflow_train:33-36](), [entry/sumo_train:28-31]()

## Configuration Flow in Training Scripts

The complete configuration flow from script invocation to component initialization:

```mermaid
sequenceDiagram
    participant User as "User (CLI)"
    participant Script as "Training Script<br/>sumo_train/cityflow_train"
    participant ConfigUtil as "Config Utils<br/>config_utils.py"
    participant DingCompile as "compile_config()<br/>ding.config"
    participant EnvMgr as "Environment Manager"
    participant Policy as "Policy"
    
    User->>Script: python sumo_train<br/>--ding-cfg X --env-cfg Y
    Script->>ConfigUtil: get_sumo_config(args)<br/>or read_ding_config()
    ConfigUtil->>ConfigUtil: Load DI-engine config
    ConfigUtil->>ConfigUtil: Load environment config
    ConfigUtil->>ConfigUtil: deep_merge_dicts()
    ConfigUtil-->>Script: main_config, create_config
    Script->>Script: Apply CLI overrides
    Script->>DingCompile: compile_config(main_config)
    DingCompile->>DingCompile: Validate & auto-complete
    DingCompile-->>Script: cfg (compiled)
    Script->>Script: get_vec_env_setting(cfg.env)
    Script->>EnvMgr: create_env_manager(cfg.env.manager)
    Script->>Policy: create_policy(cfg.policy)
    EnvMgr-->>Script: collector_env, evaluator_env
    Policy-->>Script: policy instance
    Script->>Script: Start training loop
```

**Diagram: Configuration Flow Through Training Pipeline**

Sources: [entry/cityflow_train:21-36](), [entry/sumo_train:18-36]()

## Configuration Examples

### SUMO Environment Configuration

Example YAML configuration structure:

```yaml
env:
  sumocfg_path: 'sumo_wj3/rl_wj.sumocfg'
  gui: False
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  tls: ['ftddj_wjj', 'ftddj_frj', 'htddj_gsndj']
  obs:
    obs_type: [phase, lane_pos_vec]
    lane_grid_num: 10
    use_centralized_obs: True
  action:
    action_type: change
    use_multi_discrete: True
  reward:
    use_centralized_reward: True
    reward_type:
      queue_len: 1.0
```

Sources: [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

### Configuration in Tests

Test files demonstrate minimal configuration loading:

```python
# Load from YAML file
with open('sumo_wj3_default_config.yaml') as f:
    cfg = yaml.safe_load(f)
cfg = EasyDict(cfg)

# Use env section directly
env = SumoEnv(cfg.env)
```

Sources: [smartcross/envs/tests/test_sumo_env.py:12-16]()

## Configuration Validation

While explicit validation logic is minimal in the provided sources, the configuration system relies on:

1. **Assertion checks** in `read_ding_config()` ensuring `main_config` and `create_config` exist
2. **DI-engine validation** within `compile_config()` checking required fields
3. **Runtime validation** in environment/policy constructors that fail on invalid parameters

Sources: [smartcross/utils/config_utils.py:24-25]()

## Key Configuration Functions Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `read_ding_config()` | [smartcross/utils/config_utils.py:10-26]() | Load Python or YAML DI-engine configs |
| `get_sumo_config()` | [smartcross/utils/config_utils.py:29-38]() | Load and merge SUMO environment configs |
| `get_sumocfg_inputs()` | [smartcross/utils/config_utils.py:41-58]() | Parse SUMO XML configuration files |
| `compile_config()` | DI-engine (external) | Validate, auto-complete, and compile configs |
| `deep_merge_dicts()` | DI-engine (external) | Recursively merge configuration dictionaries |

Sources: [smartcross/utils/config_utils.py:1-59]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



This document describes the configuration parameters for traffic simulation environments in DI-smartcross. Environment configuration controls the simulation behavior, observation spaces, action spaces, reward functions, and episode settings for both SUMO and CityFlow environments.

For information about how configurations are loaded and merged from multiple sources, see [Configuration System](#5.1). For policy-specific configuration parameters, see [Policy Configuration](#5.3). For multi-agent setup, see [Multi-Agent Configuration](#5.4).

## Configuration Structure Overview

Environment configuration in DI-smartcross follows a hierarchical structure with simulator-specific formats. SUMO environments use YAML configuration files, while CityFlow environments use Python dictionaries embedded in DI-engine config files.

```mermaid
graph TB
    subgraph "SUMO Environment Config"
        SumoYAML["YAML File<br/>(e.g., sumo_wj3_default_config.yaml)"]
        SumoEnvDict["env dict"]
        
        SumoYAML --> SumoEnvDict
        
        SumoBasic["Basic Settings<br/>sumocfg_path<br/>max_episode_steps<br/>green_duration<br/>yellow_duration<br/>tls"]
        SumoObs["obs dict<br/>obs_type<br/>lane_grid_num<br/>use_centralized_obs"]
        SumoAction["action dict<br/>action_type<br/>use_multi_discrete"]
        SumoReward["reward dict<br/>reward_type<br/>use_centralized_reward"]
        
        SumoEnvDict --> SumoBasic
        SumoEnvDict --> SumoObs
        SumoEnvDict --> SumoAction
        SumoEnvDict --> SumoReward
    end
    
    subgraph "CityFlow Environment Config"
        CFDict["Python Dict<br/>(in DI-engine config)"]
        CFEnvDict["env dict"]
        
        CFDict --> CFEnvDict
        
        CFBasic["Basic Settings<br/>max_episode_duration<br/>green_duration<br/>yellow_duration<br/>red_duration"]
        CFObs["obs_type list<br/>phase<br/>lane_vehicle_num<br/>lane_waiting_vehicle_num"]
        CFReward["Reward<br/>(pressure)"]
        
        CFEnvDict --> CFBasic
        CFEnvDict --> CFObs
        CFEnvDict --> CFReward
    end
    
    subgraph "Environment Instances"
        SumoEnvClass["SumoEnv(config=cfg.env)"]
        CityFlowEnvClass["CityflowEnv(config=cfg.env)"]
    end
    
    SumoEnvDict --> SumoEnvClass
    CFEnvDict --> CityFlowEnvClass
```

**Sources:** [docs/source/rl_environments.rst:11-42](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:5-23]()

## SUMO Environment Configuration

SUMO environment configuration is stored in YAML files and loaded using the `yaml` module. The configuration is passed to the `SumoEnv` class constructor.

### Loading Configuration

```python
import yaml
from easydict import EasyDict
from smartcross.env import SumoEnv

with open('smartcross/envs/sumo_wj3_default_config.yaml') as f:
    cfg = yaml.safe_load(f)
cfg = EasyDict(cfg)
env = SumoEnv(config=cfg.env)
```

**Sources:** [docs/source/rl_environments.rst:16-25](), [smartcross/envs/tests/test_sumo_env.py:12-16]()

### Basic Settings

The top-level environment parameters control the simulation lifecycle and traffic light timing.

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `sumocfg_path` | string | Path to SUMO configuration file (`.sumocfg`) | `'sumo_wj3/rl_wj.sumocfg'` |
| `gui` | boolean | Whether to display SUMO GUI during simulation | `False` |
| `inference` | boolean | Whether running in inference mode | `False` |
| `max_episode_steps` | integer | Maximum steps per episode | `1500` |
| `green_duration` | integer | Duration of green phase in simulation steps | `10` |
| `yellow_duration` | integer | Duration of yellow phase in simulation steps | `3` |
| `tls` | list[string] | List of traffic light signal IDs to control | `['ftddj_wjj', 'ftddj_frj', 'htddj_gsndj']` |

**Sources:** [smartcross/envs/sumo_wj3_default_config.yaml:1-8](), [docs/source/rl_environments.rst:27-41]()

### Observation Configuration

The `obs` dictionary configures what information is included in the observation vector returned to the RL agent. Observations are generated by `SumoObsRunner` and `SumoObs` classes.

```yaml
obs:
  obs_type: [phase, lane_pos_vec]
  lane_grid_num: 10
  queue_len_ratio: 7.5
  use_centralized_obs: True
  padding: False
```

#### Observation Parameters

| Parameter | Type | Description | Related Classes |
|-----------|------|-------------|-----------------|
| `obs_type` | list[string] | Types of observations to include | `SumoObs` |
| `lane_grid_num` | integer | Number of grid cells for lane position vector | `SumoObs` |
| `queue_len_ratio` | float | Ratio for normalizing queue length and traffic volume | `SumoObs` |
| `use_centralized_obs` | boolean | Whether to concatenate all crossings' observations | `SumoObsRunner` |
| `padding` | boolean | Whether to pad observations to fixed size | `SumoObsRunner` |

**Sources:** [smartcross/envs/sumo_wj3_default_config.yaml:9-14](), [docs/source/rl_environments.rst:43-51]()

#### Supported Observation Types

```mermaid
graph LR
    subgraph "obs_type Options"
        Phase["phase<br/>One-hot phase vector"]
        LanePosVec["lane_pos_vec<br/>Lane occupancy grid"]
        TrafficVol["traffic_volume<br/>Vehicle count per lane"]
        QueueLen["queue_len<br/>Waiting queue length"]
    end
    
    subgraph "Data Sources"
        Crossing["Crossing objects"]
        TraCI["SUMO TraCI API"]
    end
    
    subgraph "Processing"
        SumoObs["SumoObs.get()"]
        SumoObsRunner["SumoObsRunner.get()"]
    end
    
    Phase --> SumoObs
    LanePosVec --> SumoObs
    TrafficVol --> SumoObs
    QueueLen --> SumoObs
    
    SumoObs --> Crossing
    Crossing --> TraCI
    
    SumoObs --> SumoObsRunner
    SumoObsRunner --> Agent["RL Agent"]
```

**Observation Type Descriptions:**

- **`phase`**: One-hot encoded vector representing the current traffic light phase
- **`lane_pos_vec`**: Lane occupancy represented as a grid with `lane_grid_num` cells per lane
- **`traffic_volume`**: Vehicle count per lane, normalized as `vehicle_num / lane_length * volume_ratio`
- **`queue_len`**: Waiting vehicle queue length per lane, normalized as `waiting_num / lane_length * volume_ratio`

**Sources:** [docs/source/rl_environments.rst:43-51]()

### Action Configuration

The `action` dictionary specifies how the RL agent controls traffic lights.

```yaml
action:
  action_type: change
  use_multi_discrete: True
```

| Parameter | Type | Description | Related Classes |
|-----------|------|-------------|-----------------|
| `action_type` | string | Action semantics (currently only `'change'` supported) | `SumoAction` |
| `use_multi_discrete` | boolean | Whether to use multi-discrete action space (one action per crossing) | `SumoActionRunner` |

When `use_multi_discrete` is `True`, the action space becomes `MultiDiscrete([n_phases] * n_crossings)`, reducing the total action space size compared to a single discrete space with `n_phases^n_crossings` actions.

**Sources:** [smartcross/envs/sumo_wj3_default_config.yaml:15-17](), [docs/source/rl_environments.rst:53-56]()

### Reward Configuration

The `reward` dictionary defines the reward function by specifying reward components and their weights.

```yaml
reward:
  use_centralized_reward: True
  reward_type:
    queue_len: 1.0
    # wait_time: 1.0
    # delay_time: 1.0
    # pressure: 1.0
```

#### Reward Parameters

| Parameter | Type | Description | Related Classes |
|-----------|------|-------------|-----------------|
| `use_centralized_reward` | boolean | Whether to sum rewards across all crossings | `SumoRewardRunner` |
| `reward_type` | dict[string, float] | Dictionary mapping reward component names to weights | `SumoReward` |

#### Supported Reward Components

Each reward component can be assigned a weight. The final reward is the weighted sum of active components.

| Component | Description | Calculation |
|-----------|-------------|-------------|
| `queue_len` | Negative of total waiting vehicle queue length | `-sum(waiting_vehicles_per_lane)` |
| `wait_time` | Negative of wait time increment | `-sum(wait_time_increment_per_lane)` |
| `delay_time` | Negative of total delay time | `-sum(delay_time_all_vehicles)` |
| `pressure` | Negative of traffic pressure | `-abs(incoming_vehicles - outgoing_vehicles)` |

**Sources:** [smartcross/envs/sumo_wj3_default_config.yaml:18-24](), [docs/source/rl_environments.rst:58-66]()

## CityFlow Environment Configuration

CityFlow environments use Python dictionary configuration embedded directly in DI-engine config files rather than separate YAML files.

### Configuration Structure

```python
main_config = dict(
    env=dict(
        manager=dict(
            shared_memory=False,
            context='spawn',
            retry_type='renew',
            max_retry=5,
        ),
        obs_type=['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num'],
        max_episode_duration=1000,
        green_duration=30,
        yellow_duration=5,
        red_duration=0,
        n_evaluator_episode=1,
        stop_value=0,
        collector_env_num=15,
        evaluator_env_num=1,
    ),
    # ... policy config ...
)
```

**Sources:** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:3-23](), [docs/source/rl_environments.rst:80-98]()

### Basic Settings

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_episode_duration` | integer | Maximum simulation steps per episode | `1000` |
| `green_duration` | integer | Duration of green phase in seconds | `30` |
| `yellow_duration` | integer | Duration of yellow phase in seconds | `5` |
| `red_duration` | integer | Duration of red phase in seconds | `0` |
| `n_evaluator_episode` | integer | Number of episodes for evaluation | `1` |
| `stop_value` | float | Training stops when evaluation reward reaches this value | `0` |
| `collector_env_num` | integer | Number of parallel collector environments | `15` |
| `evaluator_env_num` | integer | Number of parallel evaluator environments | `1` |

**Sources:** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:12-22]()

### Observation Configuration

CityFlow observations are specified as a list of observation type strings in the `obs_type` parameter.

```python
obs_type=['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']
```

#### Supported Observation Types

| Type | Description | Dimension |
|------|-------------|-----------|
| `phase` | One-hot encoded current traffic light phase | Number of phases |
| `lane_vehicle_num` | Total vehicle count in each incoming lane | Number of incoming lanes |
| `lane_waiting_vehicle_num` | Waiting vehicle count in each incoming lane | Number of incoming lanes |

These observations are collected by the `CityflowEnv` class and concatenated into a single observation vector.

**Sources:** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:12](), [docs/source/rl_environments.rst:100-107]()

### Action Configuration

CityFlow environments use multi-discrete action spaces where each crossing selects a target phase. The action space is automatically determined from the CityFlow configuration file:

```python
action_shape=[4] * 6  # 6 crossings, each with 4 possible phases
```

This creates a `MultiDiscrete([4, 4, 4, 4, 4, 4])` action space.

**Sources:** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:33](), [docs/source/rl_environments.rst:109-112]()

### Reward Configuration

CityFlow environments currently use **pressure** as the reward metric. Pressure is calculated as the absolute difference between incoming and outgoing vehicle counts at each crossing.

```
reward = -|incoming_vehicles - outgoing_vehicles|
```

The reward is negative to encourage minimizing pressure (balancing traffic flow).

**Sources:** [docs/source/rl_environments.rst:114-117]()

## Configuration Flow Diagram

This diagram shows how configuration files are loaded and processed into environment instances.

```mermaid
graph TB
    subgraph "Configuration Files"
        SumoYAML["sumo_wj3_default_config.yaml"]
        DingCfgPy["DI-engine config .py"]
        EnvCfgArg["--env_cfg argument"]
        DingCfgArg["--ding_cfg argument"]
    end
    
    subgraph "Loading Functions"
        ReadDing["read_ding_config()<br/>(config_utils.py:10)"]
        GetSumoConfig["get_sumo_config()<br/>(config_utils.py:29)"]
        YamlLoad["yaml.safe_load()"]
    end
    
    subgraph "Merging"
        DeepMerge["deep_merge_dicts()<br/>(DI-engine)"]
        EasyDict["EasyDict conversion"]
    end
    
    subgraph "Environment Creation"
        SumoEnvInit["SumoEnv.__init__(config)"]
        CityFlowEnvInit["CityflowEnv.__init__(config)"]
        
        ObsRunnerInit["SumoObsRunner(config.obs)"]
        ActionRunnerInit["SumoActionRunner(config.action)"]
        RewardRunnerInit["SumoRewardRunner(config.reward)"]
    end
    
    EnvCfgArg --> GetSumoConfig
    DingCfgArg --> GetSumoConfig
    GetSumoConfig --> ReadDing
    ReadDing --> DingCfgPy
    
    GetSumoConfig --> YamlLoad
    YamlLoad --> SumoYAML
    
    ReadDing --> DeepMerge
    YamlLoad --> DeepMerge
    
    DeepMerge --> EasyDict
    EasyDict --> SumoEnvInit
    EasyDict --> CityFlowEnvInit
    
    SumoEnvInit --> ObsRunnerInit
    SumoEnvInit --> ActionRunnerInit
    SumoEnvInit --> RewardRunnerInit
```

**Sources:** [smartcross/utils/config_utils.py:10-38](), [docs/source/rl_environments.rst:16-25]()

## Configuration Validation

Configuration parameters are validated when environment instances are created. Key validation points include:

### SUMO Configuration Validation

- **`sumocfg_path`**: Must point to a valid SUMO configuration file
- **`tls`**: Traffic light IDs must exist in the SUMO network
- **`obs_type`**: Must contain valid observation type strings
- **`action_type`**: Currently only `'change'` is supported
- **`reward_type`**: Keys must be valid reward component names

### CityFlow Configuration Validation

- **`obs_type`**: Must contain valid observation type strings from the supported set
- **`action_shape`**: Must match the number and phases of crossings in the CityFlow config

## Configuration Best Practices

### Episode Length Tuning

- **SUMO**: `max_episode_steps` typically ranges from 1000-3600 depending on traffic flow characteristics
- **CityFlow**: `max_episode_duration` is in seconds; common range is 1000-3600 seconds

### Phase Duration Selection

```yaml
# Fast-switching scenario (urban)
green_duration: 10
yellow_duration: 3

# Slow-switching scenario (highway)
green_duration: 30
yellow_duration: 5
```

Shorter durations allow more frequent control but may cause instability. Longer durations reduce oscillation but slow adaptation.

### Observation Design

For centralized control:
```yaml
use_centralized_obs: True  # Concatenates all crossings
```

For distributed control:
```yaml
use_centralized_obs: False  # Each crossing observed separately
```

### Reward Shaping

Multiple reward components can be combined with weights:

```yaml
reward_type:
  queue_len: 0.5     # Prioritize reducing queues
  wait_time: 0.3     # Secondary: reduce wait time
  pressure: 0.2      # Tertiary: balance flow
```

The weights determine the relative importance of each objective.

**Sources:** [docs/source/rl_environments.rst:27-66](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

## Environment Manager Configuration

Both SUMO and CityFlow environments support parallel execution via DI-engine's environment manager:

```python
manager=dict(
    shared_memory=False,  # Whether to use shared memory for IPC
    context='spawn',      # Process spawning method ('spawn', 'fork', 'forkserver')
    retry_type='renew',   # How to handle failed environments ('renew' or 'reset')
    max_retry=5,          # Maximum retry attempts for failed environments
)
```

These settings affect the stability and performance of parallel environment execution during training.

**Sources:** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:6-11]()

## Related Configuration Topics

- For loading and merging configuration from multiple sources, see [Configuration System](#5.1)
- For policy neural network and learning parameters, see [Policy Configuration](#5.3)
- For converting single-agent to multi-agent configuration, see [Multi-Agent Configuration](#5.4)
- For specific environment details, see [SUMO Environments](#2.1) and [CityFlow Environments](#2.2)

---

# Page: Policy Configuration

# Policy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_config/cityflow_grid_dqn_default_config.py](entry/cityflow_config/cityflow_grid_dqn_default_config.py)
- [entry/cityflow_config/cityflow_ppo_22_config.py](entry/cityflow_config/cityflow_ppo_22_config.py)
- [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py](entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py)

</details>



## Purpose and Scope

This page documents the configuration of reinforcement learning policies in DI-smartcross, including model architectures, learning hyperparameters, data collection settings, and algorithm-specific parameters. Policy configuration defines how RL agents learn from traffic data, including neural network architectures, optimization parameters, exploration strategies, and evaluation schedules.

For information about environment-specific configuration (observations, actions, rewards), see [Environment Configuration](#5.2). For multi-agent mode configuration, see [Multi-Agent Configuration](#5.4). For details on specific model architectures (VAC, SPVAC, DEVAC), see [Model Architectures](#3.3).

---

## Configuration Structure

Policy configurations in DI-smartcross follow a hierarchical structure with two main dictionaries: `main_config` and `create_config`. The `main_config` contains all training hyperparameters, while `create_config` specifies which implementations to use.

```mermaid
graph TB
    ConfigFile["Configuration File<br/>(e.g., cityflow_ppo_22_config.py)"]
    
    MainConfig["main_config dict"]
    CreateConfig["create_config dict"]
    
    ExpName["exp_name: str"]
    EnvSection["env: dict"]
    PolicySection["policy: dict"]
    
    EnvManager["env_manager<br/>type: 'subprocess'"]
    EnvType["env<br/>type: 'cityflow_env'"]
    PolicyType["policy<br/>type: 'md_ppo'"]
    
    ModelConfig["model: dict<br/>obs_shape, action_shape"]
    LearnConfig["learn: dict<br/>lr, batch_size"]
    CollectConfig["collect: dict<br/>n_sample, unroll_len"]
    EvalConfig["eval: dict<br/>eval_freq"]
    OtherConfig["other: dict<br/>eps, replay_buffer"]
    
    ConfigFile --> MainConfig
    ConfigFile --> CreateConfig
    
    MainConfig --> ExpName
    MainConfig --> EnvSection
    MainConfig --> PolicySection
    
    CreateConfig --> EnvManager
    CreateConfig --> EnvType
    CreateConfig --> PolicyType
    
    PolicySection --> ModelConfig
    PolicySection --> LearnConfig
    PolicySection --> CollectConfig
    PolicySection --> EvalConfig
    PolicySection --> OtherConfig
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:1-102](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117]()

---

## Policy Type Specification

The `create_config` dictionary specifies which policy implementation to instantiate. DI-smartcross supports multiple RL algorithms through the DI-engine framework.

| Configuration Key | Purpose | Example Values |
|------------------|---------|---------------|
| `policy.type` | Policy algorithm identifier | `'md_ppo'`, `'md_dqn'`, `'rainbow'` |
| `policy.import_names` | Module path for policy class | `['dizoo.common.policy.md_ppo']` |
| `env_manager.type` | Environment parallelization method | `'subprocess'`, `'base'` |
| `env.type` | Environment implementation | `'cityflow_env'`, `'sumo_env'` |

### Example Policy Type Configuration

```mermaid
graph LR
    CreateConfig["create_config"]
    
    PolicySpec["policy"]
    EnvManagerSpec["env_manager"]
    EnvSpec["env"]
    
    PolicyType["type: 'md_ppo'"]
    PolicyImport["import_names:<br/>['dizoo.common.policy.md_ppo']"]
    
    EnvManagerType["type: 'subprocess'"]
    
    EnvType["type: 'cityflow_env'"]
    EnvImport["import_names:<br/>['smartcross.envs.cityflow_env']"]
    
    CreateConfig --> PolicySpec
    CreateConfig --> EnvManagerSpec
    CreateConfig --> EnvSpec
    
    PolicySpec --> PolicyType
    PolicySpec --> PolicyImport
    
    EnvManagerSpec --> EnvManagerType
    
    EnvSpec --> EnvType
    EnvSpec --> EnvImport
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:82-94](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:101-113]()

---

## Model Architecture Configuration

The `policy.model` section defines the neural network architecture, including input/output dimensions and architecture-specific parameters.

### Model Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `obs_shape` | int | Flattened observation dimension | `176` (PPO), `264` (DQN) |
| `action_shape` | list[int] | Action dimensions per agent | `[4] * 4` (4 agents, 4 actions each) |
| `dueling` | bool | Use dueling architecture (DQN only) | `True` |

The `model_name` field in the policy config selects the architecture type:

- **`vac`**: Basic Value-Actor-Critic network
- **`spvac`**: Shared Parameter VAC (parameter sharing across agents)
- **`devac`**: Different Encoder VAC (separate encoders per agent)

```mermaid
graph TB
    PolicyConfig["policy dict"]
    
    ModelName["model_name: str<br/>'vac', 'spvac', 'devac'"]
    ModelDict["model: dict"]
    
    ObsShape["obs_shape: int<br/>Total flattened observation size"]
    ActionShape["action_shape: list[int]<br/>Actions per agent"]
    Dueling["dueling: bool<br/>DQN dueling head (optional)"]
    
    PolicyConfig --> ModelName
    PolicyConfig --> ModelDict
    
    ModelDict --> ObsShape
    ModelDict --> ActionShape
    ModelDict --> Dueling
    
    ObsShape -.calculate.-> ObsCalc["obs_type features × lanes × agents"]
    ActionShape -.example.-> ActionEx["[4, 4, 4, 4] = 4 agents<br/>with 4 actions each"]
```

**Example:** For a 4-agent system with observations `['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']` on 12 lanes each:
- `obs_shape = 176` (calculated from observation space)
- `action_shape = [4] * 4` (4 phase actions per agent, 4 agents)

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:29-37](), [entry/cityflow_config/cityflow_ppo_22_different_encoder_config.py:29-37](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:37-42]()

---

## Learning Parameters

The `policy.learn` section configures the learning process, including optimization hyperparameters and training schedules.

### Core Learning Parameters

| Parameter | PPO | DQN | Description |
|-----------|-----|-----|-------------|
| `learning_rate` | `1e-4` | `1e-4` | Adam optimizer learning rate |
| `batch_size` | `64` | `64` | Batch size for gradient updates |
| `update_per_collect` | N/A | `200` | Training steps per data collection (off-policy) |
| `epoch_per_collect` | `4` | N/A | Training epochs per data collection (on-policy) |
| `target_update_freq` | N/A | `100` | Target network update frequency (DQN) |
| `ignore_done` | N/A | `True` | Ignore episode termination in TD calculation |

### PPO-Specific Learning Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `value_weight` | `0.5` | Weight for value loss in total loss |
| `entropy_weight` | `0.01` | Weight for entropy bonus (exploration) |
| `clip_ratio` | `0.2` | PPO clipping parameter (ε) |

### Learner Hooks

The `learn.learner.hook` section configures checkpointing and logging:

```mermaid
graph LR
    LearnConfig["learn dict"]
    
    LearnerConfig["learner: dict"]
    HookConfig["hook: dict"]
    
    SaveCkpt["save_ckpt_after_iter: int<br/>Checkpoint save frequency"]
    LogShow["log_show_after_iter: int<br/>Console log frequency"]
    
    LearnConfig --> LearnerConfig
    LearnerConfig --> HookConfig
    
    HookConfig --> SaveCkpt
    HookConfig --> LogShow
```

**Example Configuration:**
```python
learn=dict(
    batch_size=64,
    learning_rate=1e-4,
    value_weight=0.5,
    entropy_weight=0.01,
    clip_ratio=0.2,
    learner=dict(
        hook=dict(
            save_ckpt_after_iter=1000,
            log_show_after_iter=1000,
        ),
    ),
)
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:39-54](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:44-58]()

---

## Collection Parameters

The `policy.collect` section configures how experience data is collected from the environment.

### Collection Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `unroll_len` | int | Trajectory segment length | `1` |
| `n_sample` | int | Samples to collect per iteration | `600` |
| `n_episode` | int | Episodes to collect (alternative to `n_sample`) | (optional) |
| `discount_factor` | float | Reward discount factor (γ) | `0.99` |
| `gae_lambda` | float | GAE lambda (λ) for advantage calculation (PPO) | `0.95` |

### Collector Configuration

The `collect.collector` subsection configures the Collector component:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `transform_obs` | bool | Apply observation transformation | `True` |
| `collect_print_freq` | int | Console output frequency during collection | `1000` |

```mermaid
graph TB
    CollectConfig["collect dict"]
    
    UnrollLen["unroll_len: 1<br/>Trajectory segment length"]
    NSample["n_sample: 600<br/>Samples per collection"]
    DiscountFactor["discount_factor: 0.99<br/>Gamma for TD calculation"]
    GAELambda["gae_lambda: 0.95<br/>Lambda for advantage (PPO)"]
    
    CollectorConfig["collector: dict"]
    TransformObs["transform_obs: True<br/>Normalize observations"]
    PrintFreq["collect_print_freq: 1000<br/>Logging frequency"]
    
    CollectConfig --> UnrollLen
    CollectConfig --> NSample
    CollectConfig --> DiscountFactor
    CollectConfig --> GAELambda
    CollectConfig --> CollectorConfig
    
    CollectorConfig --> TransformObs
    CollectorConfig --> PrintFreq
```

**Note:** Use either `n_sample` (sample-based) or `n_episode` (episode-based) collection, not both. For traffic control, `n_sample` is typically preferred for more consistent training batches.

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:56-70](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:60-72]()

---

## Evaluation Parameters

The `policy.eval` section configures periodic policy evaluation during training.

### Evaluation Configuration

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `evaluator.eval_freq` | int | Training steps between evaluations | `1000` |

Evaluation uses the `env.n_evaluator_episode` parameter (defined in environment config) to determine how many episodes to run per evaluation.

```mermaid
graph LR
    EvalConfig["eval dict"]
    EvaluatorConfig["evaluator: dict"]
    EvalFreq["eval_freq: 1000<br/>Steps between evaluations"]
    
    EvalConfig --> EvaluatorConfig
    EvaluatorConfig --> EvalFreq
    
    EnvConfig["env dict<br/>(separate section)"]
    NEvalEpisode["n_evaluator_episode: 1<br/>Episodes per evaluation"]
    
    EnvConfig --> NEvalEpisode
    
    EvalFreq -.triggers.-> Evaluation["Evaluation Process"]
    NEvalEpisode -.configures.-> Evaluation
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:71-76](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:73-78]()

---

## Algorithm-Specific Parameters

Different RL algorithms require specific configuration parameters. These are defined in the `policy.other` section (and sometimes at the top level of `policy`).

### DQN-Specific Parameters

#### Exploration (Epsilon Greedy)

DQN uses epsilon-greedy exploration with decay:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `other.eps.type` | Decay schedule type | `'exp'` or `'linear'` |
| `other.eps.start` | Initial epsilon value | `0.95` |
| `other.eps.end` | Final epsilon value | `0.1` |
| `other.eps.decay` | Decay duration (steps) | `50000` |

#### Replay Buffer

Off-policy algorithms like DQN require a replay buffer:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `other.replay_buffer.replay_buffer_size` | Maximum buffer capacity | `400000` |
| `other.replay_buffer.max_use` | Maximum times to use each sample | `10000` |
| `other.replay_buffer.monitor.sampled_data_attr.print_freq` | Monitoring print frequency | `300` |
| `other.replay_buffer.monitor.periodic_thruput.seconds` | Throughput monitoring interval | `300` |

#### Priority Experience Replay

| Parameter | Description | Default |
|-----------|-------------|---------|
| `priority` | Enable prioritized replay | `True` |
| `priority_IS_weight` | Use importance sampling weights | `True` |
| `nstep` | N-step TD learning | `1` |

#### Random Collection

| Parameter | Description | Default |
|-----------|-------------|---------|
| `random_collect_size` | Random samples before training | `10000` |

```mermaid
graph TB
    PolicyConfig["policy dict (DQN)"]
    
    TopLevel["Top-level parameters"]
    Priority["priority: True"]
    PriorityIS["priority_IS_weight: True"]
    NStep["nstep: 1"]
    RandomCollect["random_collect_size: 10000"]
    
    OtherConfig["other: dict"]
    
    EpsConfig["eps: dict"]
    EpsType["type: 'exp'"]
    EpsStart["start: 0.95"]
    EpsEnd["end: 0.1"]
    EpsDecay["decay: 50000"]
    
    ReplayConfig["replay_buffer: dict"]
    BufferSize["replay_buffer_size: 400000"]
    MaxUse["max_use: 10000"]
    MonitorConfig["monitor: dict"]
    
    PolicyConfig --> TopLevel
    PolicyConfig --> OtherConfig
    
    TopLevel --> Priority
    TopLevel --> PriorityIS
    TopLevel --> NStep
    TopLevel --> RandomCollect
    
    OtherConfig --> EpsConfig
    OtherConfig --> ReplayConfig
    
    EpsConfig --> EpsType
    EpsConfig --> EpsStart
    EpsConfig --> EpsEnd
    EpsConfig --> EpsDecay
    
    ReplayConfig --> BufferSize
    ReplayConfig --> MaxUse
    ReplayConfig --> MonitorConfig
```

**Sources:** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:3-98]()

### PPO-Specific Parameters

PPO is an on-policy algorithm with different requirements:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `continuous` | Continuous action space | `False` |
| `model_name` | Architecture type | `'vac'`, `'spvac'`, `'devac'` |

PPO does not require a replay buffer or epsilon-greedy exploration, as it uses policy entropy for exploration (controlled by `entropy_weight`).

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:26-79]()

---

## Complete Configuration Examples

### PPO Configuration Example

```python
# cityflow_ppo_22_config.py structure
main_config = dict(
    exp_name='cityflow_grid22_md_ppo',
    env=dict(
        # Environment parameters (see Environment Configuration page)
        ...
    ),
    policy=dict(
        cuda=True,
        model_name='vac',  # or 'spvac', 'devac'
        priority=False,
        continuous=False,
        model=dict(
            obs_shape=176,
            action_shape=[4] * 4,
        ),
        learn=dict(
            epoch_per_collect=4,
            batch_size=64,
            learning_rate=1e-4,
            value_weight=0.5,
            entropy_weight=0.01,
            clip_ratio=0.2,
            learner=dict(
                hook=dict(
                    save_ckpt_after_iter=1000,
                    log_show_after_iter=1000,
                ),
            ),
        ),
        collect=dict(
            unroll_len=1,
            discount_factor=0.99,
            gae_lambda=0.95,
            n_sample=600,
            collector=dict(
                transform_obs=True,
                collect_print_freq=1000,
            ),
        ),
        eval=dict(
            evaluator=dict(
                eval_freq=1000,
            )
        ),
        other=dict(),
    ),
)

create_config = dict(
    env_manager=dict(type='subprocess'),
    env=dict(
        import_names=['smartcross.envs.cityflow_env'],
        type='cityflow_env',
    ),
    policy=dict(
        import_names=['dizoo.common.policy.md_ppo'],
        type='md_ppo',
    ),
)
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:1-102]()

### DQN Configuration Example

```python
# cityflow_grid_dqn_default_config.py structure
nstep = 1
main_config = dict(
    exp_name='cityflow_grid23_md_dqn',
    env=dict(
        # Environment parameters (see Environment Configuration page)
        ...
    ),
    policy=dict(
        cuda=True,
        priority=True,
        priority_IS_weight=True,
        nstep=nstep,
        discount_factor=0.99,
        random_collect_size=10000,
        model=dict(
            obs_shape=264,
            action_shape=[4] * 6,
            dueling=True,
        ),
        learn=dict(
            update_per_collect=200,
            batch_size=64,
            learning_rate=1e-4,
            target_update_freq=100,
            learner=dict(
                hook=dict(
                    save_ckpt_after_iter=1000,
                    log_show_after_iter=1000,
                ),
            ),
            ignore_done=True,
        ),
        collect=dict(
            unroll_len=1,
            n_sample=600,
            collector=dict(
                transform_obs=True,
                collect_print_freq=1000,
            ),
        ),
        eval=dict(
            evaluator=dict(
                eval_freq=1000,
            )
        ),
        other=dict(
            eps=dict(
                type='exp',
                start=0.95,
                end=0.1,
                decay=50000,
            ),
            replay_buffer=dict(
                replay_buffer_size=400000,
                max_use=10000,
                monitor=dict(
                    sampled_data_attr=dict(print_freq=300),
                    periodic_thruput=dict(seconds=300),
                ),
            ),
        ),
    ),
)

create_config = dict(
    env_manager=dict(type='subprocess'),
    env=dict(
        import_names=['smartcross.envs.cityflow_env'],
        type='cityflow_env',
    ),
    policy=dict(
        import_names=['dizoo.common.policy.md_dqn'],
        type='md_dqn',
    ),
)
```

**Sources:** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117]()

---

## Configuration Parameter Reference

### Summary Table

The following table summarizes all policy configuration parameters:

| Section | Parameter | PPO | DQN | Type | Description |
|---------|-----------|-----|-----|------|-------------|
| **policy** | `cuda` | ✓ | ✓ | bool | Use GPU acceleration |
| **policy** | `model_name` | ✓ | - | str | Architecture: `vac`, `spvac`, `devac` |
| **policy** | `priority` | ✓ | ✓ | bool | Use prioritized experience replay |
| **policy** | `continuous` | ✓ | - | bool | Continuous action space |
| **policy** | `nstep` | - | ✓ | int | N-step TD learning |
| **policy** | `discount_factor` | - | ✓ | float | Reward discount (γ) |
| **policy** | `random_collect_size` | - | ✓ | int | Random samples before training |
| **model** | `obs_shape` | ✓ | ✓ | int | Observation dimension |
| **model** | `action_shape` | ✓ | ✓ | list | Actions per agent |
| **model** | `dueling` | - | ✓ | bool | Dueling DQN architecture |
| **learn** | `learning_rate` | ✓ | ✓ | float | Optimizer learning rate |
| **learn** | `batch_size` | ✓ | ✓ | int | Training batch size |
| **learn** | `epoch_per_collect` | ✓ | - | int | Training epochs (on-policy) |
| **learn** | `update_per_collect` | - | ✓ | int | Training steps (off-policy) |
| **learn** | `value_weight` | ✓ | - | float | Value loss weight |
| **learn** | `entropy_weight` | ✓ | - | float | Entropy bonus weight |
| **learn** | `clip_ratio` | ✓ | - | float | PPO clipping parameter |
| **learn** | `target_update_freq` | - | ✓ | int | Target network update frequency |
| **learn** | `ignore_done` | - | ✓ | bool | Ignore episode termination |
| **collect** | `unroll_len` | ✓ | ✓ | int | Trajectory segment length |
| **collect** | `n_sample` | ✓ | ✓ | int | Samples per collection |
| **collect** | `discount_factor` | ✓ | - | float | Reward discount (γ) |
| **collect** | `gae_lambda` | ✓ | - | float | GAE lambda (λ) |
| **collect.collector** | `transform_obs` | ✓ | ✓ | bool | Normalize observations |
| **collect.collector** | `collect_print_freq` | ✓ | ✓ | int | Console log frequency |
| **eval.evaluator** | `eval_freq` | ✓ | ✓ | int | Steps between evaluations |
| **other.eps** | `type` | - | ✓ | str | Exploration decay type |
| **other.eps** | `start` | - | ✓ | float | Initial epsilon |
| **other.eps** | `end` | - | ✓ | float | Final epsilon |
| **other.eps** | `decay` | - | ✓ | int | Decay duration |
| **other.replay_buffer** | `replay_buffer_size` | - | ✓ | int | Buffer capacity |
| **other.replay_buffer** | `max_use` | - | ✓ | int | Max sample reuse |

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:1-102](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117]()

---

## Configuration Workflow

The following diagram illustrates how policy configurations flow through the training system:

```mermaid
graph TB
    ConfigFile["Configuration File<br/>(cityflow_ppo_22_config.py)"]
    
    MainConfig["main_config dict"]
    CreateConfig["create_config dict"]
    
    CompileConfig["compile_config()<br/>DI-engine function"]
    
    FinalConfig["Compiled Config<br/>(merged with defaults)"]
    
    CreatePolicy["create_policy()<br/>Factory function"]
    PolicyInstance["Policy Instance<br/>(e.g., MDPPOPolicy)"]
    
    Learner["BaseLearner<br/>Policy updates"]
    Collector["Collector<br/>Data gathering"]
    Evaluator["Evaluator<br/>Performance assessment"]
    
    ConfigFile --> MainConfig
    ConfigFile --> CreateConfig
    
    MainConfig --> CompileConfig
    CreateConfig --> CreatePolicy
    
    CompileConfig --> FinalConfig
    FinalConfig --> CreatePolicy
    
    CreatePolicy --> PolicyInstance
    
    PolicyInstance --> Learner
    PolicyInstance --> Collector
    PolicyInstance --> Evaluator
    
    Learner -.uses.-> LearnParams["learn parameters"]
    Collector -.uses.-> CollectParams["collect parameters"]
    Evaluator -.uses.-> EvalParams["eval parameters"]
    
    FinalConfig --> LearnParams
    FinalConfig --> CollectParams
    FinalConfig --> EvalParams
```

**Sources:** [entry/cityflow_config/cityflow_ppo_22_config.py:1-102](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117]()

---

# Page: Multi-Agent Configuration

# Multi-Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [setup.py](setup.py)

</details>



This page explains how to configure DI-smartcross to run in either **single-agent** (centralized control) or **multi-agent** (distributed agents) mode. The platform supports one-step configuration changes that convert standard RL algorithms into their multi-agent counterparts, allowing each traffic crossing to be controlled by an independent agent.

For general configuration system details, see [Configuration System](#5.1). For environment-specific observation and action settings, see [Environment Configuration](#5.2). For policy-specific neural network and learning parameters, see [Policy Configuration](#5.3).

---

## Single-Agent vs Multi-Agent Control

In traffic signal control, there are two fundamental coordination paradigms:

| Mode | Description | Agent Structure | Observation | Action | Reward |
|------|-------------|-----------------|-------------|--------|--------|
| **Single-Agent** | Centralized controller manages all crossings | One agent controls all traffic lights | Concatenated observations from all crossings | Multi-discrete action for each crossing | Sum of rewards from all crossings |
| **Multi-Agent** | Distributed controllers, one per crossing | Each crossing has its own agent | Individual crossing observation | Single crossing action | Individual crossing reward |

```mermaid
graph TB
    subgraph "Single-Agent Mode"
        SA_Agent["Central Agent"]
        SA_Obs["Concatenated Observations<br/>(all crossings)"]
        SA_Act["Multi-Discrete Actions<br/>[crossing1, crossing2, ..., crossingN]"]
        SA_Rew["Summed Reward"]
        
        SA_Obs --> SA_Agent
        SA_Agent --> SA_Act
        SA_Act --> SA_Rew
    end
    
    subgraph "Multi-Agent Mode"
        MA_Agent1["Agent 1<br/>(crossing 1)"]
        MA_Agent2["Agent 2<br/>(crossing 2)"]
        MA_AgentN["Agent N<br/>(crossing N)"]
        
        MA_Obs1["Obs 1"] --> MA_Agent1
        MA_Obs2["Obs 2"] --> MA_Agent2
        MA_ObsN["Obs N"] --> MA_AgentN
        
        MA_Agent1 --> MA_Act1["Action 1"]
        MA_Agent2 --> MA_Act2["Action 2"]
        MA_AgentN --> MA_ActN["Action N"]
        
        MA_Act1 --> MA_Rew1["Reward 1"]
        MA_Act2 --> MA_Rew2["Reward 2"]
        MA_ActN --> MA_RewN["Reward N"]
    end
```

**Sources:** [README.md:29](), [docs/source/rl_environments.rst:68-74]()

---

## Key Configuration Parameters

Two configuration parameters control the single-agent vs multi-agent behavior:

### Environment Configuration: `use_centralized_obs`

Located in the environment YAML/JSON configuration file, this parameter determines observation structure:

- **`use_centralized_obs: false`** (multi-agent): Each crossing returns its own observation
- **`use_centralized_obs: true`** (single-agent): All crossing observations are concatenated into one vector

### Policy Configuration: `multi_agent`

Located in the DI-engine policy configuration file, this parameter enables multi-agent policy behavior:

- **Not present or `false`**: Standard single-agent policy (e.g., PPO)
- **`multi_agent: true`**: Multi-agent policy variant (e.g., MAPPO - Multi-Agent PPO)

| Configuration File | Parameter | Single-Agent Value | Multi-Agent Value |
|-------------------|-----------|-------------------|-------------------|
| Environment config (`.yaml` / `.json`) | `use_centralized_obs` | `true` | `false` |
| Policy config (`.py`) | `multi_agent` | Not present or `false` | `true` |

**Sources:** [docs/source/rl_environments.rst:68-74]()

---

## Policy Conversion Examples

DI-smartcross automatically converts standard RL policies into their multi-agent counterparts when `multi_agent: true` is set:

```mermaid
graph LR
    subgraph "Single-Agent Policies"
        PPO["PPO<br/>(Proximal Policy Optimization)"]
        DQN["DQN<br/>(Deep Q-Network)"]
        Rainbow["Rainbow DQN"]
    end
    
    subgraph "Multi-Agent Policies"
        MAPPO["MAPPO<br/>(Multi-Agent PPO)"]
        MADQN["MA-DQN<br/>(Multi-Agent DQN)"]
        MARainbow["MA-Rainbow"]
    end
    
    PPO -->|"multi_agent: true"| MAPPO
    DQN -->|"multi_agent: true"| MADQN
    Rainbow -->|"multi_agent: true"| MARainbow
    
    Config["Policy Config<br/>multi_agent: true"]
    Config -.-> MAPPO
    Config -.-> MADQN
    Config -.-> MARainbow
```

The policy conversion is handled by DI-engine's multi-agent policy wrappers. No code changes are required beyond the configuration parameter.

**Sources:** [docs/source/rl_environments.rst:72-73](), [README.md:62-64]()

---

## Multi-Agent Configuration Files

DI-smartcross provides dedicated multi-agent configuration files for SUMO environments:

### Available Multi-Agent Configurations

| Environment | Single-Agent Config | Multi-Agent Config | Crossings |
|-------------|-------------------|-------------------|-----------|
| **WJ3** (Beijing road network) | `sumo_wj3_default_config.yaml` | `sumo_wj3_multi_agent_config.yaml` | 3 |
| **Arterial7** (Synthetic arterial) | `sumo_arterial7_default_config.yaml` | `sumo_arterial7_multi_agent_config.yaml` | 7 |

```mermaid
graph TB
    subgraph "Environment Configuration Files"
        WJ3_SA["smartcross/envs/<br/>sumo_wj3_default_config.yaml"]
        WJ3_MA["smartcross/envs/<br/>sumo_wj3_multi_agent_config.yaml"]
        Art7_SA["smartcross/envs/<br/>sumo_arterial7_default_config.yaml"]
        Art7_MA["smartcross/envs/<br/>sumo_arterial7_multi_agent_config.yaml"]
    end
    
    subgraph "Key Difference"
        Param["use_centralized_obs"]
        SA_Val["true<br/>(single-agent)"]
        MA_Val["false<br/>(multi-agent)"]
    end
    
    WJ3_SA --> SA_Val
    Art7_SA --> SA_Val
    WJ3_MA --> MA_Val
    Art7_MA --> MA_Val
    
    Param --> SA_Val
    Param --> MA_Val
```

**Sources:** [README.md:131-135]()

---

## Step-by-Step Configuration

### Single-Agent Configuration Example

**Environment Config** (`sumo_wj3_default_config.yaml`):
```yaml
env:
  sumocfg_path: 'wj3/rl_wj.sumocfg'
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  obs:
    use_centralized_obs: true  # All observations concatenated
    obs_type: ['phase', 'lane_pos_vec']
  action:
    # Multi-discrete action for all crossings
  reward:
    # Rewards from all crossings summed
```

**Policy Config** (`sumo_wj3_ppo_default_config.py`):
```python
main_config = dict(
    policy=dict(
        # No multi_agent parameter = single-agent mode
        model=dict(
            obs_shape=<total_concatenated_size>,  # Large obs space
            action_shape=[4, 4, 4],  # Actions for 3 crossings
        ),
        # Standard PPO configuration
    )
)
```

### Multi-Agent Configuration Example

**Environment Config** (`sumo_wj3_multi_agent_config.yaml`):
```yaml
env:
  sumocfg_path: 'wj3/rl_wj.sumocfg'
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  obs:
    use_centralized_obs: false  # Each crossing gets its own obs
    obs_type: ['phase', 'lane_pos_vec']
  action:
    # Each crossing returns individual action
  reward:
    # Each crossing gets individual reward
```

**Policy Config** (`sumo_wj3_mappo_config.py`):
```python
main_config = dict(
    policy=dict(
        multi_agent=True,  # Enable multi-agent mode
        model=dict(
            obs_shape=<single_crossing_size>,  # Smaller obs space per agent
            action_shape=4,  # Action for single crossing
        ),
        # MAPPO configuration (automatically used)
    )
)
```

**Sources:** [docs/source/rl_environments.rst:68-74](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:1-96]()

---

## Configuration Workflow Diagram

```mermaid
graph TB
    Start["Start Configuration"]
    
    Decision{"Choose Control Mode"}
    
    subgraph "Single-Agent Path"
        SA_Env["Set use_centralized_obs: true<br/>in environment config"]
        SA_Policy["Omit multi_agent parameter<br/>in policy config"]
        SA_Result["Single agent controls<br/>all crossings"]
    end
    
    subgraph "Multi-Agent Path"
        MA_Env["Set use_centralized_obs: false<br/>in environment config"]
        MA_Policy["Set multi_agent: true<br/>in policy config"]
        MA_Result["Each crossing has<br/>independent agent"]
    end
    
    Start --> Decision
    Decision -->|"Centralized"| SA_Env
    Decision -->|"Distributed"| MA_Env
    
    SA_Env --> SA_Policy
    SA_Policy --> SA_Result
    
    MA_Env --> MA_Policy
    MA_Policy --> MA_Result
    
    SA_Result --> Train["Run Training<br/>sumo_train / cityflow_train"]
    MA_Result --> Train
```

**Sources:** [docs/source/rl_environments.rst:68-74]()

---

## Observation and Reward Handling

### Observation Structure

```mermaid
graph TB
    subgraph "Single-Agent Observation Flow"
        SA_Cross1["Crossing 1<br/>Obs Vector"]
        SA_Cross2["Crossing 2<br/>Obs Vector"]
        SA_Cross3["Crossing 3<br/>Obs Vector"]
        SA_Concat["Concatenate Operation"]
        SA_Final["Single Combined<br/>Observation Vector"]
        
        SA_Cross1 --> SA_Concat
        SA_Cross2 --> SA_Concat
        SA_Cross3 --> SA_Concat
        SA_Concat --> SA_Final
    end
    
    subgraph "Multi-Agent Observation Flow"
        MA_Cross1["Crossing 1<br/>Obs Vector"]
        MA_Cross2["Crossing 2<br/>Obs Vector"]
        MA_Cross3["Crossing 3<br/>Obs Vector"]
        MA_Agent1["Agent 1 Receives"]
        MA_Agent2["Agent 2 Receives"]
        MA_Agent3["Agent 3 Receives"]
        
        MA_Cross1 --> MA_Agent1
        MA_Cross2 --> MA_Agent2
        MA_Cross3 --> MA_Agent3
    end
```

The `use_centralized_obs` parameter is handled by observation runners (`SumoObsRunner`, `CityFlowObsRunner`), which determine whether to concatenate observations from all crossings or return them separately.

### Reward Aggregation

| Mode | Reward Calculation | Returned Value |
|------|-------------------|----------------|
| **Single-Agent** (`use_centralized_obs: true`) | Individual crossing rewards calculated | Sum of all crossing rewards |
| **Multi-Agent** (`use_centralized_obs: false`) | Individual crossing rewards calculated | List/dict of individual rewards |

The reward runners (`SumoRewardRunner`) compute rewards for each crossing independently. The aggregation behavior depends on the `use_centralized_obs` flag.

**Sources:** [docs/source/rl_environments.rst:46-47](), [docs/source/rl_environments.rst:59-66]()

---

## Training Command Examples

### Single-Agent Training

```bash
# SUMO environment with default (single-agent) config
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/config/sumo_wj3_ppo_default_config.py

# CityFlow environment (single-agent)
cityflow_train -e smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_ppo_default_config.py
```

### Multi-Agent Training

```bash
# SUMO environment with multi-agent config
sumo_train -e smartcross/envs/sumo_wj3_multi_agent_config.yaml \
           -d entry/config/sumo_wj3_mappo_config.py

# Arterial7 with multi-agent
sumo_train -e smartcross/envs/sumo_arterial7_multi_agent_config.yaml \
           -d entry/config/sumo_arterial7_mappo_config.py
```

**Sources:** [README.md:69-81](), [README.md:132-133](), [README.md:135-136]()

---

## Implementation Details

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Environment Layer"
        SumoEnv["SumoEnv<br/>smartcross/envs/sumo_env.py"]
        CityFlowEnv["CityflowEnv<br/>smartcross/envs/cityflow_env.py"]
        
        ObsRunner["ObsRunner<br/>smartcross/envs/obs/"]
        ActionRunner["ActionRunner<br/>smartcross/envs/action/"]
        RewardRunner["RewardRunner<br/>smartcross/envs/reward/"]
    end
    
    subgraph "Configuration Files"
        EnvConfig["Environment Config<br/>*.yaml / *.json"]
        PolicyConfig["Policy Config<br/>*.py"]
    end
    
    subgraph "Key Parameters"
        UseCenter["use_centralized_obs"]
        MultiAgent["multi_agent"]
    end
    
    subgraph "DI-Engine Policy Layer"
        SinglePolicy["Single-Agent Policy<br/>(PPO, DQN, Rainbow)"]
        MultiPolicy["Multi-Agent Policy<br/>(MAPPO, MA-DQN, MA-Rainbow)"]
    end
    
    EnvConfig --> UseCenter
    PolicyConfig --> MultiAgent
    
    UseCenter --> ObsRunner
    UseCenter --> RewardRunner
    
    MultiAgent --> MultiPolicy
    MultiAgent -.not set.-> SinglePolicy
    
    SumoEnv --> ObsRunner
    SumoEnv --> ActionRunner
    SumoEnv --> RewardRunner
    
    CityFlowEnv --> ObsRunner
    CityFlowEnv --> ActionRunner
    CityFlowEnv --> RewardRunner
```

The `use_centralized_obs` parameter is read by environment implementations and passed to observation and reward runners. The `multi_agent` parameter is processed by DI-engine's policy creation system, which automatically instantiates the appropriate multi-agent policy wrapper.

**Sources:** [docs/source/rl_environments.rst:68-74](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:1-96]()

---

## Summary Table

| Aspect | Single-Agent | Multi-Agent |
|--------|-------------|-------------|
| **Environment config parameter** | `use_centralized_obs: true` | `use_centralized_obs: false` |
| **Policy config parameter** | No `multi_agent` or `multi_agent: false` | `multi_agent: true` |
| **Number of agents** | 1 | N (number of crossings) |
| **Observation shape** | Concatenated, larger | Individual, smaller |
| **Action space** | Multi-discrete for all crossings | Single crossing discrete |
| **Reward** | Sum of all crossing rewards | Individual crossing reward |
| **Policy type** | PPO, DQN, Rainbow | MAPPO, MA-DQN, MA-Rainbow |
| **Configuration files** | `*_default_config.yaml` | `*_multi_agent_config.yaml` |
| **Coordination** | Centralized decision-making | Distributed decision-making |

**Sources:** [docs/source/rl_environments.rst:68-74](), [README.md:29]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.style.yapf](.style.yapf)
- [LICENSE](LICENSE)
- [cloc.sh](cloc.sh)
- [format.sh](format.sh)
- [smartcross/envs/sumo_arterial_7roads/route/1100/2_eg.rou.xml](smartcross/envs/sumo_arterial_7roads/route/1100/2_eg.rou.xml)
- [smartcross/policy/__init__.py](smartcross/policy/__init__.py)

</details>



This page provides a comprehensive guide for developers working on the DI-smartcross codebase. It covers the project's development infrastructure, including testing frameworks, continuous integration/continuous deployment (CI/CD) pipelines, code quality standards, and contribution workflows. This information is essential for understanding how to maintain code quality, run tests, and contribute to the project effectively.

For information about the project structure and module organization, see [Project Structure](#6.1). For details on testing environments and policies, see [Testing](#6.2). For CI/CD workflows, see [CI/CD Pipeline](#6.3). For code formatting and style guidelines, see [Code Quality and Style](#6.4).

## Development Infrastructure Overview

The DI-smartcross project employs a comprehensive development infrastructure that ensures code quality, maintainability, and reliability through automated testing, style enforcement, and documentation generation.

```mermaid
graph TB
    subgraph "Developer Workflow"
        Dev["Developer"]
        LocalTest["Local Testing<br/>pytest"]
        LocalFormat["Local Formatting<br/>format.sh"]
        Commit["Git Commit"]
        Push["Git Push"]
    end
    
    subgraph "CI/CD Automation"
        TestWorkflow["test.yml<br/>Code Test Workflow"]
        StyleWorkflow["style.yml<br/>Style Workflow"]
        DocWorkflow["doc.yml<br/>Docs Deploy Workflow"]
    end
    
    subgraph "Quality Gates"
        Pytest["pytest execution<br/>envtest + policytest"]
        Flake8["flake8 linting"]
        YapfCheck["yapf format check"]
        ClocMetrics["cloc metrics"]
        Codecov["codecov upload"]
    end
    
    subgraph "Outputs"
        Badges["GitHub Gist Badges<br/>LOC + Comments"]
        GHPages["GitHub Pages<br/>Documentation"]
        Coverage["Coverage Reports"]
    end
    
    Dev --> LocalTest
    Dev --> LocalFormat
    LocalTest --> Commit
    LocalFormat --> Commit
    Commit --> Push
    
    Push --> TestWorkflow
    Push --> StyleWorkflow
    Push --> DocWorkflow
    
    TestWorkflow --> Pytest
    Pytest --> Codecov
    Codecov --> Coverage
    
    StyleWorkflow --> Flake8
    StyleWorkflow --> YapfCheck
    StyleWorkflow --> ClocMetrics
    ClocMetrics --> Badges
    
    DocWorkflow --> GHPages
```

**Development Infrastructure Components**

Sources: [.github/workflows/test.yml](), [.github/workflows/style.yml](), [.github/workflows/doc.yml](), [format.sh](), [cloc.sh]()

The development infrastructure consists of three primary automated workflows triggered on code changes, along with local development tools that developers use before committing code.

## Continuous Integration Workflows

The project uses GitHub Actions to automate testing, style checking, and documentation deployment. All workflows are located in [.github/workflows/]().

### Test Workflow

```mermaid
graph LR
    subgraph "test.yml Trigger"
        PushEvent["git push event"]
        SkipCheck["Check commit message<br/>for 'ci skip'"]
    end
    
    subgraph "Matrix Build"
        Py36["Python 3.6"]
        Py37["Python 3.7"]
        Py38["Python 3.8"]
    end
    
    subgraph "Setup Phase"
        InstallSUMO["Install SUMO<br/>from ppa:sumo/stable"]
        InstallCityFlow["Clone & Install<br/>CityFlow from source"]
        InstallPkg["pip install -e .<br/>pip install -e .[test]"]
        ModifyTraci["modify_traci_connect<br/>_timeout.sh"]
    end
    
    subgraph "Test Execution"
        EnvTest["pytest -sv -m envtest"]
        PolicyTest["pytest -sv -m policytest"]
    end
    
    subgraph "Reporting"
        CoverageUpload["codecov upload<br/>coverage.xml"]
    end
    
    PushEvent --> SkipCheck
    SkipCheck --> Py36
    SkipCheck --> Py37
    SkipCheck --> Py38
    
    Py36 --> InstallSUMO
    Py37 --> InstallSUMO
    Py38 --> InstallSUMO
    
    InstallSUMO --> InstallCityFlow
    InstallCityFlow --> InstallPkg
    InstallPkg --> ModifyTraci
    
    ModifyTraci --> EnvTest
    ModifyTraci --> PolicyTest
    
    EnvTest --> CoverageUpload
    PolicyTest --> CoverageUpload
```

**Test Workflow Details**

The test workflow defined in [.github/workflows/test.yml:1-62]() executes on every push event and performs the following:

| Stage | Actions | Configuration |
|-------|---------|---------------|
| **Trigger** | Push events | Skips if commit message contains `'ci skip'` |
| **Matrix** | Python 3.6, 3.7, 3.8 | Ubuntu latest runner |
| **SUMO Setup** | `sudo add-apt-repository ppa:sumo/stable`<br/>`sudo apt-get install sumo sumo-tools` | Sets `SUMO_HOME=/usr/share/sumo/tools` |
| **CityFlow Setup** | Clone from GitHub<br/>`python -m pip install -e .` | Builds from source |
| **Package Install** | `python -m pip install -e .`<br/>`python -m pip install -e ".[test]"` | Installs with test dependencies |
| **TraCI Patch** | `./modify_traci_connect_timeout.sh` | Increases timeout for CI environment |
| **Test Execution** | `pytest -sv -m envtest`<br/>`pytest -sv -m policytest` | Separate runs for environment and policy tests |
| **Coverage** | Upload to Codecov | Uses `CODECOV_TOKEN` secret |

The workflow uses pytest markers to categorize tests:
- `envtest`: Tests for SUMO and CityFlow environment implementations
- `policytest`: Tests for baseline and RL policy implementations

Sources: [.github/workflows/test.yml:1-62]()

### Style Workflow

```mermaid
graph TB
    subgraph "style.yml Triggers"
        Push["Push Event"]
        PR["Pull Request Event"]
    end
    
    subgraph "Code Style Checks"
        YapfFormat["yapf format check<br/>format.sh --test"]
        Flake8Lint["flake8 ./smartcross"]
    end
    
    subgraph "Code Metrics"
        ClocExec["cloc execution"]
        LOCCalc["Calculate LOC<br/>./cloc.sh --loc"]
        CommentCalc["Calculate Comments %<br/>./cloc.sh --percentage"]
    end
    
    subgraph "Badge Generation"
        LOCBadge["Lines of Code Badge<br/>dynamic-badges-action"]
        CommentBadge["Comments Badge<br/>dynamic-badges-action"]
        GistUpdate["Update GitHub Gist<br/>loc.json + comments.json"]
    end
    
    Push --> YapfFormat
    PR --> YapfFormat
    Push --> Flake8Lint
    PR --> Flake8Lint
    
    YapfFormat --> ClocExec
    Flake8Lint --> ClocExec
    
    ClocExec --> LOCCalc
    ClocExec --> CommentCalc
    
    LOCCalc --> LOCBadge
    CommentCalc --> CommentBadge
    
    LOCBadge --> GistUpdate
    CommentBadge --> GistUpdate
```

**Style Workflow Details**

The style workflow defined in [.github/workflows/style.yml:1-57]() enforces code quality standards:

**Code Style Verification:**
- Executes `format.sh ./smartcross --test` to verify yapf formatting ([.github/workflows/style.yml:28]())
- Runs `flake8 ./smartcross` to check for linting violations ([.github/workflows/style.yml:29]())
- Uses Python 3.7 as the standard version for style checks

**Code Metrics Collection:**
- Uses `cloc` (Count Lines Of Code) tool to analyze Python code ([.github/workflows/style.yml:36]())
- Calculates total lines of code via `./cloc.sh --loc` ([.github/workflows/style.yml:37]())
- Calculates comment percentage via `./cloc.sh --percentage` ([.github/workflows/style.yml:38]())

**Dynamic Badge Updates:**
- Updates "Lines of Code" badge in GitHub Gist ([.github/workflows/style.yml:39-47]())
- Updates "Comments" percentage badge ([.github/workflows/style.yml:48-56]())
- Requires `GIST_SECRET` and `BADGE_GIST_ID` secrets for authentication

Sources: [.github/workflows/style.yml:1-57](), [format.sh:1-21](), [cloc.sh:1-70]()

### Documentation Workflow

The documentation workflow in [.github/workflows/doc.yml:1-43]() automatically builds and deploys Sphinx documentation:

**Trigger Conditions:**
- Push to `main` branch
- Push to branches matching `doc/*` or `dev/*`
- Published releases

**Build Process:**
1. Installs system dependencies: `make`, `wget`, `curl`, `cloc`, `graphviz`, `pandoc`
2. Installs Python documentation dependencies: `pip install -e .[doc]`
3. Generates HTML documentation: `make -C ./docs html`
4. Deploys to `gh-pages` branch using `JamesIves/github-pages-deploy-action`

Sources: [.github/workflows/doc.yml:1-43]()

## Local Development Tools

### Code Formatting Script

```mermaid
graph LR
    subgraph "format.sh Script"
        Entry["format.sh TARGET"]
        VersionCheck["Check yapf version<br/>Require 0.29.0"]
        Format["yapf --in-place --recursive<br/>--style .style.yapf"]
        TestMode["--test flag check"]
        GitDiff["git diff --quiet"]
        Success["Exit 0"]
        Failure["Exit 1"]
    end
    
    Entry --> VersionCheck
    VersionCheck -->|"version != 0.29.0"| Failure
    VersionCheck -->|"version == 0.29.0"| Format
    Format --> TestMode
    TestMode -->|"no --test"| Success
    TestMode -->|"--test"| GitDiff
    GitDiff -->|"no changes"| Success
    GitDiff -->|"has changes"| Failure
```

**Formatting Tool Configuration**

The [format.sh:1-21]() script provides local code formatting:

**Usage:**
```bash
# Format code in-place
bash format.sh ./smartcross

# Check formatting (CI mode)
bash format.sh ./smartcross --test
```

**Requirements:**
- yapf version 0.29.0 exactly ([format.sh:5-9]())
- Configuration from [.style.yapf]() file

**Style Configuration ([.style.yapf:1-12]()):**

| Setting | Value | Description |
|---------|-------|-------------|
| `BASED_ON_STYLE` | `pep8` | Base style guideline |
| `COLUMN_LIMIT` | `120` | Maximum line length |
| `DEDENT_CLOSING_BRACKETS` | `True` | Closing bracket indentation |
| `SPLIT_BEFORE_FIRST_ARGUMENT` | `True` | Function argument formatting |
| `ALLOW_SPLIT_BEFORE_DICT_VALUE` | `False` | Dictionary value placement |
| `JOIN_MULTIPLE_LINES` | `False` | Preserve line breaks |
| `BLANK_LINE_BEFORE_NESTED_CLASS_OR_DEF` | `True` | Spacing for nested definitions |
| `BLANK_LINES_AROUND_TOP_LEVEL_DEFINITION` | `2` | Spacing between top-level items |
| `SPACES_AROUND_POWER_OPERATOR` | `True` | Spacing for `**` operator |

Sources: [format.sh:1-21](), [.style.yapf:1-12]()

### Code Metrics Script

The [cloc.sh:1-70]() script provides detailed code metrics:

**Script Functionality:**
1. Executes `cloc` on Python files in the repository ([cloc.sh:16]())
2. Parses markdown table output to extract metrics
3. Adjusts comment count to exclude copyright headers and separator comments ([cloc.sh:34-36]())

**Usage:**
```bash
# Show all metrics
./cloc.sh

# Show lines of code only
./cloc.sh --loc

# Show comment lines only
./cloc.sh --comments

# Show comment percentage only
./cloc.sh --percentage
```

**Metric Adjustments:**
- Subtracts 5-line copyright header per file
- Excludes separator comments (e.g., `//////`, `// ----------`)
- Provides conservative estimate of meaningful comments

Sources: [cloc.sh:1-70]()

## Version Control Configuration

### Git Ignore Patterns

The [.gitignore:1-143]() file specifies which files should not be tracked by version control:

**Python Artifacts:**
- `__pycache__/`, `*.py[cod]`, `*$py.class` - Bytecode files ([.gitignore:2-4]())
- `*.egg-info/`, `dist/`, `build/` - Package distribution files ([.gitignore:9-28]())

**Testing and Coverage:**
- `.pytest_cache/`, `.coverage`, `coverage.xml` - Test artifacts ([.gitignore:40-52]())
- `htmlcov/`, `.tox/` - Coverage reports ([.gitignore:41-42]())

**Documentation:**
- `docs/_build/` - Sphinx build output ([.gitignore:72]())

**Environment Files:**
- `.venv/`, `env/`, `venv/` - Virtual environments ([.gitignore:104-111]())

**SUMO-Specific Exclusions:**
```
*.out.xml               # SUMO output files
*eg.rou.xml            # Generated route files (except specific test files)
*_case_info.json       # Case information files
*_flow*.sumocfg        # Flow configuration files
```
([.gitignore:132-136]())

**IDE and Experiment Outputs:**
- `.vscode` - VSCode settings ([.gitignore:138]())
- `debug`, `exp*` - Debugging and experiment outputs ([.gitignore:139-140]())
- `replay*.json`, `replay*.txt` - Replay files ([.gitignore:141-142]())

Sources: [.gitignore:1-143]()

## Issue and Pull Request Templates

### Issue Template Structure

The project provides a structured issue template at [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md:1-23]():

**Required Information:**
- Issue categories (exception bug, RL algorithm bug, system bug, documentation, feature request)
- Confirmation of reviewing README and searching existing issues
- Version information: `smartcross.__version__`, `torch.__version__`, `sys.version`, `sys.platform`

### Pull Request Template

The PR template at [.github/pull_request_template.md:1-15]() requires:

**Pre-merge Checklist:**
- Merge latest source branch and resolve conflicts
- Pass style check (yapf + flake8)
- Pass all tests (pytest)

**Documentation:**
- Description of changes
- Related issue reference
- TODO items if applicable

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md:1-23](), [.github/pull_request_template.md:1-15]()

## Development Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Local as Local Environment
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant Codecov as Codecov
    participant Gist as GitHub Gist
    participant Pages as GitHub Pages
    
    Dev->>Local: Write code
    Dev->>Local: Run pytest locally
    Dev->>Local: Run format.sh
    
    Dev->>Git: git commit
    Dev->>Git: git push
    
    Git->>GHA: Trigger workflows
    
    par Test Workflow (test.yml)
        GHA->>GHA: Setup Python 3.6, 3.7, 3.8
        GHA->>GHA: Install SUMO & CityFlow
        GHA->>GHA: pytest -m envtest
        GHA->>GHA: pytest -m policytest
        GHA->>Codecov: Upload coverage.xml
    end
    
    par Style Workflow (style.yml)
        GHA->>GHA: yapf format check
        GHA->>GHA: flake8 linting
        GHA->>GHA: cloc metrics
        GHA->>Gist: Update LOC badge
        GHA->>Gist: Update Comments badge
    end
    
    par Doc Workflow (doc.yml)
        GHA->>GHA: make -C ./docs html
        GHA->>Pages: Deploy to gh-pages
    end
    
    GHA-->>Dev: Workflow results
    Codecov-->>Dev: Coverage report
```

**Workflow Sequence**

This diagram illustrates the complete development cycle from code changes to automated quality assurance and deployment. Developers work locally, run tests and formatting, then push to the repository. GitHub Actions automatically executes parallel workflows for testing, style checking, and documentation deployment.

Sources: [.github/workflows/test.yml](), [.github/workflows/style.yml](), [.github/workflows/doc.yml]()

## Testing Infrastructure

The project uses pytest with custom markers to organize tests:

**Test Markers:**
- `envtest`: Environment tests for SUMO and CityFlow wrappers
- `policytest`: Policy implementation tests

**Test Execution in CI:**
```bash
export SUMO_HOME=/usr/share/sumo/tools
pytest -sv -m envtest
pytest -sv -m policytest
```

Tests are executed separately to provide clear failure isolation and faster debugging. The `-sv` flags enable verbose output with detailed test names and print statements.

**Required Environment:**
- SUMO installation with `SUMO_HOME` set
- CityFlow installed from source
- Modified TraCI timeout (via `modify_traci_connect_timeout.sh`)

For detailed information about test implementations, see [Testing](#6.2).

Sources: [.github/workflows/test.yml:49-53]()

## Licensing

The project is licensed under Apache License 2.0 as specified in [LICENSE:1-202](). This permissive open-source license allows:
- Commercial use
- Distribution
- Modification
- Patent use
- Private use

With conditions requiring:
- License and copyright notice
- State changes
- Disclaimer of warranty
- Limitation of liability

Sources: [LICENSE:1-202]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [setup.py](setup.py)
- [smartcross/__init__.py](smartcross/__init__.py)
- [smartcross/envs/__init__.py](smartcross/envs/__init__.py)
- [smartcross/envs/sumo_arterial_7roads/route/1100/2_eg.rou.xml](smartcross/envs/sumo_arterial_7roads/route/1100/2_eg.rou.xml)
- [smartcross/utils/env_utils.py](smartcross/utils/env_utils.py)

</details>



This page documents the directory layout and module organization of the DI-smartcross repository. It explains the purpose of each major directory, how the Python package is structured, and where to find key components of the system.

For information about specific environment implementations, see [Environments](#2). For configuration system details, see [Configuration System](#5.1). For development workflows and CI/CD, see [CI/CD Pipeline](#6.3).

## Repository Layout

The DI-smartcross repository follows a standard Python project structure with clear separation between source code, entry points, documentation, and development tools.

```mermaid
graph TB
    Root["DI-smartcross/<br/>(repository root)"]
    
    SmartCross["smartcross/<br/>(main package)"]
    Entry["entry/<br/>(CLI scripts)"]
    Docs["docs/<br/>(documentation)"]
    
    Setup["setup.py<br/>(package configuration)"]
    License["LICENSE<br/>(Apache 2.0)"]
    Readme["README.md<br/>(project overview)"]
    GitIgnore[".gitignore<br/>(version control)"]
    
    FormatSh["format.sh<br/>(code formatting)"]
    StyleYapf[".style.yapf<br/>(style config)"]
    Flake8[".flake8<br/>(linting config)"]
    ModifyTraci["modify_traci_connect_timeout.sh<br/>(SUMO configuration)"]
    
    Root --> SmartCross
    Root --> Entry
    Root --> Docs
    Root --> Setup
    Root --> License
    Root --> Readme
    Root --> GitIgnore
    Root --> FormatSh
    Root --> StyleYapf
    Root --> Flake8
    Root --> ModifyTraci
    
    style Root fill:#f9f9f9
    style SmartCross fill:#e1f5ff
    style Entry fill:#ffe1e1
    style Docs fill:#e1ffe1
```

**Sources:** [README.md:101-153](), [setup.py:1-89](), [.gitignore:1-143]()

## Core Package Structure

The `smartcross/` directory contains the main Python package with all core functionality organized into four primary modules: environments, policies, utilities, and tests.

```mermaid
graph TB
    SmartCross["smartcross/<br/>(main package)"]
    
    Init["__init__.py<br/>(package metadata + SIMULATORS)"]
    
    Envs["envs/<br/>(environment implementations)"]
    Policy["policy/<br/>(baseline policies)"]
    Utils["utils/<br/>(shared utilities)"]
    
    SmartCross --> Init
    SmartCross --> Envs
    SmartCross --> Policy
    SmartCross --> Utils
    
    EnvsInit["__init__.py<br/>(imports SumoEnv, CityflowEnv)"]
    SumoEnv["sumo_env.py<br/>(SumoEnv class)"]
    CityflowEnv["cityflow_env.py<br/>(CityflowEnv class)"]
    Crossing["crossing.py<br/>(Crossing class)"]
    
    Obs["obs/<br/>(observation components)"]
    Action["action/<br/>(action components)"]
    Reward["reward/<br/>(reward components)"]
    
    SumoWj3["sumo_wj3/<br/>(WJ3 environment data)"]
    SumoArterial["sumo_arterial_7roads/<br/>(Arterial7 environment data)"]
    CityflowGrid["cityflow_grid/<br/>(Grid environment data)"]
    
    EnvTests["tests/<br/>(environment tests)"]
    
    Envs --> EnvsInit
    Envs --> SumoEnv
    Envs --> CityflowEnv
    Envs --> Crossing
    Envs --> Obs
    Envs --> Action
    Envs --> Reward
    Envs --> SumoWj3
    Envs --> SumoArterial
    Envs --> CityflowGrid
    Envs --> EnvTests
    
    PolicyInit["__init__.py"]
    DefaultPolicy["default_policy.py<br/>(RandomPolicy, FixedPolicy)"]
    PolicyTests["tests/<br/>(policy tests)"]
    
    Policy --> PolicyInit
    Policy --> DefaultPolicy
    Policy --> PolicyTests
    
    ConfigUtils["config_utils.py<br/>(configuration helpers)"]
    EnvUtils["env_utils.py<br/>(observation utilities)"]
    
    Utils --> ConfigUtils
    Utils --> EnvUtils
    
    style SmartCross fill:#e1f5ff
    style Envs fill:#ffe1e1
    style Policy fill:#e1ffe1
    style Utils fill:#fff4e1
```

**Sources:** [README.md:125-153](), [smartcross/__init__.py:1-11](), [smartcross/envs/__init__.py:1-7]()

### Package Metadata

The package root [smartcross/__init__.py:1-11]() defines key metadata constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `__TITLE__` | `'DI-smartcross'` | Package display name |
| `__VERSION__` | `'v0.1.0'` | Current version identifier |
| `__DESCRIPTION__` | `'OpenDILab Decision Intelligence Traffic Crossing Signal Control Platform'` | Package description |
| `__AUTHOR__` | `"OpenDILab Contributors"` | Author information |
| `SIMULATORS` | `['sumo', 'cityflow']` | List of available simulators |

The `SIMULATORS` list controls conditional imports in [smartcross/envs/__init__.py:3-6]() to gracefully handle missing simulator dependencies.

**Sources:** [smartcross/__init__.py:1-11]()

## Environment Module Organization

The `smartcross/envs/` directory contains all environment-related code, organized by simulator type and component function.

```mermaid
graph LR
    subgraph "Core Wrappers"
        SumoEnv["sumo_env.py<br/>SumoEnv"]
        CityflowEnv["cityflow_env.py<br/>CityflowEnv"]
        Crossing["crossing.py<br/>Crossing"]
    end
    
    subgraph "Modular Components"
        ObsDir["obs/<br/>SumoObs, SumoObsRunner"]
        ActionDir["action/<br/>SumoAction, SumoActionRunner"]
        RewardDir["reward/<br/>SumoReward, SumoRewardRunner"]
    end
    
    subgraph "Environment Data"
        WJ3["sumo_wj3/<br/>WJ3 configs + network files"]
        Arterial7["sumo_arterial_7roads/<br/>Arterial7 configs + routes"]
        Grid["cityflow_grid/<br/>Grid configs + roadnet"]
    end
    
    subgraph "Configuration Files"
        WJ3Config["sumo_wj3_default_config.yaml"]
        WJ3Multi["sumo_wj3_multi_agent_config.yaml"]
        Arterial7Config["sumo_arterial7_default_config.yaml"]
        Arterial7Multi["sumo_arterial7_multi_agent_config.yaml"]
    end
    
    SumoEnv --> Crossing
    SumoEnv --> ObsDir
    SumoEnv --> ActionDir
    SumoEnv --> RewardDir
    
    CityflowEnv --> Crossing
    
    WJ3 --> WJ3Config
    WJ3 --> WJ3Multi
    Arterial7 --> Arterial7Config
    Arterial7 --> Arterial7Multi
    
    style SumoEnv fill:#e1f5ff
    style CityflowEnv fill:#e1f5ff
    style Crossing fill:#ffe1e1
```

**Environment wrapper classes** (`SumoEnv`, `CityflowEnv`) provide the standard Gym interface and manage simulator lifecycle.

**Modular components** (`obs/`, `action/`, `reward/`) implement pluggable observation extraction, action processing, and reward calculation logic.

**Environment data directories** contain simulator-specific configuration files, network definitions, traffic flow data, and route files.

**YAML configuration files** at the root of `envs/` define default parameters for each environment variant (single-agent and multi-agent).

**Sources:** [README.md:127-142](), [smartcross/envs/__init__.py:1-7]()

## Entry Point Scripts

The `entry/` directory contains executable scripts that serve as command-line interfaces for training and evaluation. These scripts are registered as console entry points in [setup.py:40-45]().

```mermaid
graph TB
    subgraph "SUMO Entry Points"
        SumoTrain["entry/sumo_train<br/>(trains RL policies on SUMO envs)"]
        SumoEval["entry/sumo_eval<br/>(evaluates policies on SUMO envs)"]
    end
    
    subgraph "CityFlow Entry Points"
        CityflowTrain["entry/cityflow_train<br/>(trains RL policies on CityFlow envs)"]
        CityflowEval["entry/cityflow_eval<br/>(evaluates policies on CityFlow envs)"]
    end
    
    subgraph "SUMO Configuration Files"
        SumoConfig["entry/sumo_config/<br/>(DQN, PPO, Rainbow configs)"]
    end
    
    subgraph "CityFlow Configuration Files"
        CityflowConfig["entry/cityflow_config/<br/>(DQN, PPO configs)"]
    end
    
    SumoTrain --> SumoConfig
    SumoEval --> SumoConfig
    CityflowTrain --> CityflowConfig
    CityflowEval --> CityflowConfig
    
    style SumoTrain fill:#e1f5ff
    style SumoEval fill:#e1f5ff
    style CityflowTrain fill:#ffe1e1
    style CityflowEval fill:#ffe1e1
```

### Script Registration

The [setup.py:40-45]() file registers these scripts as console entry points:

```python
scripts=[
    'entry/sumo_train',
    'entry/sumo_eval',
    'entry/cityflow_train',
    'entry/cityflow_eval',
]
```

This allows users to execute commands like `sumo_train` and `cityflow_eval` directly from the command line after installation.

**Configuration directories** (`entry/sumo_config/`, `entry/cityflow_config/`) contain Python configuration files for different RL algorithms (DQN, PPO, Rainbow) that define:
- Neural network architectures
- Hyperparameters (learning rate, batch size, etc.)
- Training parameters (number of episodes, evaluation frequency, etc.)
- Buffer configurations for off-policy algorithms

**Sources:** [README.md:118-124](), [setup.py:40-45](), [README.md:67-96]()

## Documentation Structure

The `docs/` directory contains Sphinx-based documentation that is automatically built and deployed via GitHub Actions.

```mermaid
graph TB
    Docs["docs/"]
    
    Source["source/<br/>(RST documentation files)"]
    Figs["figs/<br/>(images and diagrams)"]
    Makefile["Makefile<br/>(build configuration)"]
    DocsGitignore[".gitignore<br/>(build artifacts)"]
    
    Docs --> Source
    Docs --> Figs
    Docs --> Makefile
    Docs --> DocsGitignore
    
    InstallRst["installation.rst"]
    QuickstartRst["quickstart.rst"]
    EnvRst["environment docs"]
    ApiRst["API reference"]
    
    Source --> InstallRst
    Source --> QuickstartRst
    Source --> EnvRst
    Source --> ApiRst
    
    Banner["di-smartcross_banner.png"]
    QR["qr.png<br/>(community QR code)"]
    
    Figs --> Banner
    Figs --> QR
    
    style Docs fill:#e1ffe1
    style Source fill:#f9f9f9
```

The documentation is built using Sphinx and deployed to GitHub Pages via the workflow defined in `.github/workflows/doc.yml`. Documentation dependencies are specified in [setup.py:55-60]().

**Sources:** [README.md:113-117](), [setup.py:55-60]()

## Development and Testing Infrastructure

The repository includes comprehensive tooling for code quality, testing, and continuous integration.

### Code Quality Tools

```mermaid
graph LR
    subgraph "Formatting"
        FormatSh["format.sh<br/>(runs yapf on smartcross/)"]
        StyleYapf[".style.yapf<br/>(PEP8 + 120 char lines)"]
    end
    
    subgraph "Linting"
        Flake8[".flake8<br/>(flake8 configuration)"]
    end
    
    subgraph "Version Control"
        GitIgnore[".gitignore<br/>(excludes build artifacts,<br/>SUMO outputs, experiment results)"]
    end
    
    FormatSh --> StyleYapf
    
    style FormatSh fill:#fff4e1
    style Flake8 fill:#ffe1e1
    style GitIgnore fill:#e1f5ff
```

**`.style.yapf`** configures the `yapf` formatter with:
- PEP8 base style
- 120 character line width
- Specific indentation and spacing rules

**`.flake8`** configures the `flake8` linter to enforce code style consistency.

**`.gitignore`** [.gitignore:131-143]() excludes:
- SUMO output files: `*.out.xml`, `*_flow*.sumocfg`
- Generated route files: `*eg.rou.xml` (except specific test files)
- Case info files: `*_case_info.json`
- Experiment results: `exp*`, `replay*.json`, `replay*.txt`
- IDE configurations: `.vscode`, `debug`

**Sources:** [README.md:105-112](), [.gitignore:131-143]()

### Test Structure

```mermaid
graph TB
    subgraph "Environment Tests"
        EnvTestDir["smartcross/envs/tests/"]
        SumoEnvTest["test_sumo_env.py"]
        CityflowEnvTest["test_cityflow_env.py"]
        
        EnvTestDir --> SumoEnvTest
        EnvTestDir --> CityflowEnvTest
    end
    
    subgraph "Policy Tests"
        PolicyTestDir["smartcross/policy/tests/"]
        PolicyTest["test_policy.py"]
        
        PolicyTestDir --> PolicyTest
    end
    
    subgraph "Test Dependencies"
        SetupPy["setup.py extras_require['test']"]
        Pytest["pytest==5.1.1"]
        PytestXdist["pytest-xdist==1.31.0"]
        PytestCov["pytest-cov==2.8.1"]
        Other["pytest-forked, pytest-mock,<br/>pytest-rerunfailures, etc."]
        
        SetupPy --> Pytest
        SetupPy --> PytestXdist
        SetupPy --> PytestCov
        SetupPy --> Other
    end
    
    style EnvTestDir fill:#e1f5ff
    style PolicyTestDir fill:#ffe1e1
```

Test dependencies are defined in [setup.py:61-71]() as extras that can be installed with `pip install .[test]`.

**Sources:** [README.md:143-149](), [setup.py:61-71]()

## Package Dependencies

The project has three dependency categories defined in [setup.py:46-76]():

### Core Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `di-engine` | `>=0.3` | Reinforcement learning framework |
| `gym` | `<=0.25.1` | Standard RL environment interface |
| `torch` | `>=1.4,<=1.8` | Neural network framework |
| `sumolib` | (latest) | SUMO Python library |
| `traci` | (latest) | SUMO Traffic Control Interface |
| `MarkupSafe` | `<=2.0.1` | Template safety (transitive) |

### Documentation Dependencies (`extras_require['doc']`)

Includes Sphinx, sphinx_rtd_theme, enum_tools, and sphinx-toolbox for building documentation.

### Test Dependencies (`extras_require['test']`)

Includes pytest and related plugins for running the test suite.

### Style Dependencies (`extras_require['style']`)

Includes yapf and flake8 for code formatting and linting.

**Sources:** [setup.py:46-76]()

## File Type Organization

The `.gitignore` file [.gitignore:1-143]() excludes several categories of files:

| Category | Patterns | Purpose |
|----------|----------|---------|
| Python artifacts | `__pycache__/`, `*.pyc`, `*.egg-info/`, `build/`, `dist/` | Compiled and distribution files |
| Test artifacts | `.pytest_cache/`, `.coverage`, `htmlcov/` | Test execution results |
| Documentation | `docs/_build/` | Generated documentation HTML |
| IDE files | `.vscode`, `.spyderproject`, `.idea` | Editor-specific configuration |
| SUMO outputs | `*.out.xml`, `*eg.rou.xml`, `*_flow*.sumocfg` | Simulation output files |
| Experiments | `exp*`, `replay*.json`, `debug` | Training run artifacts |

**Sources:** [.gitignore:1-143]()

## Installation Configuration

The [setup.py:29-88]() file defines package metadata and installation behavior:

```python
packages=[
    *find_packages(include=('smartcross', 'smartcross.*')),
],
scripts=[
    'entry/sumo_train',
    'entry/sumo_eval',
    'entry/cityflow_train',
    'entry/cityflow_eval',
],
```

This configuration:
- Discovers all packages under `smartcross/` using `find_packages()`
- Registers four executable scripts as command-line entry points
- Specifies license as Apache 2.0 [setup.py:35]()
- Declares compatibility with Python 3.6, 3.7, and 3.8 [setup.py:83-85]()
- Categorizes project as "Production/Stable" [setup.py:78]()

**Sources:** [setup.py:29-88]()

## Module Import Pattern

The conditional import pattern in [smartcross/envs/__init__.py:1-7]() allows the package to function even when specific simulators are not installed:

```python
import smartcross

if 'sumo' in smartcross.SIMULATORS:
    from .sumo_env import SumoEnv
if 'cityflow' in smartcross.SIMULATORS:
    from .cityflow_env import CityflowEnv
```

The `SIMULATORS` list in [smartcross/__init__.py:10]() is static, but this pattern could be extended to detect installed simulators at runtime.

**Sources:** [smartcross/__init__.py:10](), [smartcross/envs/__init__.py:1-7]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [cloc.sh](cloc.sh)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_cityflow_env.py](smartcross/envs/tests/test_cityflow_env.py)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/policy/tests/test_policy.py](smartcross/policy/tests/test_policy.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



## Purpose and Scope

This document describes the test suite for DI-smartcross, including test organization, execution methods, and continuous integration pipelines. The test suite validates environment implementations, policy functionality, and integration between components using the pytest framework with custom markers for different test categories.

For information about code quality and style enforcement, see [Code Quality and Style](#6.4). For development workflow details, see [CI/CD Pipeline](#6.3).

---

## Test Organization

The DI-smartcross test suite is organized into two primary categories, each located in dedicated test directories:

| Test Category | Location | Purpose | Marker |
|---------------|----------|---------|---------|
| Environment Tests | `smartcross/envs/tests/` | Validate environment lifecycle, action/observation spaces, and simulator integration | `@pytest.mark.envtest` |
| Policy Tests | `smartcross/policy/tests/` | Validate policy forward passes and action generation | `@pytest.mark.policytest` |

```mermaid
graph TB
    subgraph "Test Suite Organization"
        TestRoot["smartcross/"]
        
        subgraph "Environment Tests"
            EnvTestDir["envs/tests/"]
            SumoTest["test_sumo_env.py"]
            CityFlowTest["test_cityflow_env.py"]
        end
        
        subgraph "Policy Tests"
            PolicyTestDir["policy/tests/"]
            PolicyTest["test_policy.py"]
        end
        
        TestRoot --> EnvTestDir
        TestRoot --> PolicyTestDir
        
        EnvTestDir --> SumoTest
        EnvTestDir --> CityFlowTest
        PolicyTestDir --> PolicyTest
    end
    
    subgraph "Pytest Markers"
        EnvMarker["@pytest.mark.envtest"]
        PolicyMarker["@pytest.mark.policytest"]
    end
    
    SumoTest -.-> EnvMarker
    CityFlowTest -.-> EnvMarker
    PolicyTest -.-> PolicyMarker
```

**Sources:** [smartcross/envs/tests/test_sumo_env.py:19](), [smartcross/envs/tests/test_cityflow_env.py:27](), [smartcross/policy/tests/test_policy.py:19]()

---

## Running Tests

### Local Execution

Tests can be executed locally using pytest with specific markers to run subsets of the test suite:

```bash
# Run all environment tests
pytest -sv -m envtest

# Run all policy tests
pytest -sv -m policytest

# Run all tests
pytest -sv

# Run specific test file
pytest -sv smartcross/envs/tests/test_sumo_env.py

# Run specific test method
pytest -sv smartcross/envs/tests/test_sumo_env.py::TestSumoEnv::test_naive
```

**Prerequisites:**
- SUMO installed and `SUMO_HOME` environment variable set to `/usr/share/sumo/tools` (or equivalent installation path)
- CityFlow installed (`pip install cityflow`)
- Test dependencies installed: `pip install -e ".[test]"`

**Sources:** [.github/workflows/test.yml:50-53]()

### Continuous Integration

Tests run automatically on every push via GitHub Actions. The CI pipeline executes tests across multiple Python versions:

| Python Version | Status |
|----------------|--------|
| 3.6 | Tested |
| 3.7 | Tested |
| 3.8 | Tested |

```mermaid
graph LR
    subgraph "CI Test Pipeline"
        Push["git push"]
        
        subgraph "Setup Phase"
            Checkout["Checkout code"]
            SetupPython["Setup Python<br/>3.6, 3.7, 3.8"]
            InstallDeps["Install Dependencies"]
        end
        
        subgraph "Installation Steps"
            InstallSUMO["Install SUMO<br/>from PPA"]
            CloneCityFlow["Clone CityFlow<br/>from GitHub"]
            InstallCityFlow["Install CityFlow"]
            InstallProject["Install DI-smartcross"]
            ModifyTraci["Modify traci timeout"]
        end
        
        subgraph "Test Execution"
            RunEnvTest["pytest -sv -m envtest"]
            RunPolicyTest["pytest -sv -m policytest"]
        end
        
        subgraph "Reporting"
            UploadCoverage["Upload to Codecov"]
        end
    end
    
    Push --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallDeps
    
    InstallDeps --> InstallSUMO
    InstallSUMO --> CloneCityFlow
    CloneCityFlow --> InstallCityFlow
    InstallCityFlow --> InstallProject
    InstallProject --> ModifyTraci
    
    ModifyTraci --> RunEnvTest
    RunEnvTest --> RunPolicyTest
    RunPolicyTest --> UploadCoverage
```

**Skip CI**: Add `ci skip` to commit message to bypass testing.

**Sources:** [.github/workflows/test.yml:1-62]()

---

## Environment Tests

Environment tests validate the core RL environment implementations for both SUMO and CityFlow simulators. These tests ensure proper lifecycle management, correct observation/action space definitions, and successful simulator integration.

### SUMO Environment Tests

The `TestSumoEnv` class in [smartcross/envs/tests/test_sumo_env.py]() validates the SumoEnv implementation:

```mermaid
graph TB
    subgraph "test_sumo_env.py Flow"
        SetupConfig["setup_config fixture<br/>Load sumo_wj3_default_config.yaml"]
        
        subgraph "test_naive Method"
            CreateEnv["Create SumoEnv instance"]
            Reset["env.reset()"]
            CheckObs["Verify obs shape<br/>matches observation_space"]
            
            subgraph "Episode Loop (10 steps)"
                SampleAction["get_random_action()<br/>Sample from action_space"]
                Step["env.step(action)"]
                PrintReward["Print timestep.reward"]
            end
            
            Close["env.close()"]
        end
    end
    
    SetupConfig --> CreateEnv
    CreateEnv --> Reset
    Reset --> CheckObs
    CheckObs --> SampleAction
    SampleAction --> Step
    Step --> PrintReward
    PrintReward --> SampleAction
    PrintReward --> Close
```

**Key Test Components:**

1. **Configuration Fixture** ([test_sumo_env.py:11-16]()):
   - Loads configuration from `sumo_wj3_default_config.yaml`
   - Uses pytest `@fixture(scope='function')` for per-test isolation
   - Returns `EasyDict` configuration object

2. **Random Action Generation** ([test_sumo_env.py:22-25]()):
   - Samples actions from `env.action_space`
   - Converts numpy arrays to `torch.LongTensor` for compatibility
   - Handles multi-discrete action spaces

3. **Naive Test** ([test_sumo_env.py:27-37]()):
   - Creates environment instance
   - Validates observation shape matches `observation_space.shape[0]`
   - Executes 10 random steps
   - Prints reward at each step
   - Properly closes environment

**Sources:** [smartcross/envs/tests/test_sumo_env.py:1-38]()

### CityFlow Environment Tests

The `TestCityFlowEnv` class in [smartcross/envs/tests/test_cityflow_env.py]() validates the CityflowEnv implementation with a similar structure:

**Configuration Fixture** ([test_cityflow_env.py:11-24]()):
- Defines inline configuration dictionary
- Specifies observation types: `['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']`
- Sets episode parameters: `max_episode_duration=1000`, `green_duration=30`, `yellow_duration=5`
- Points to grid configuration: `smartcross/envs/cityflow_grid/cityflow_grid_config.json`

**Test Execution** ([test_cityflow_env.py:33-43]()):
- Similar structure to SUMO tests
- Validates observation length
- Executes 10 steps with random actions
- Uses `action_space.sample()` directly (no tensor conversion needed)

**Sources:** [smartcross/envs/tests/test_cityflow_env.py:1-44]()

---

## Policy Tests

Policy tests validate that policy implementations correctly generate actions from observations. The test suite covers both baseline policies (RandomPolicy, FixedPolicy) used for benchmarking.

```mermaid
sequenceDiagram
    participant Test as test_policy.py
    participant Fixture as setup_env fixture
    participant Env as SumoEnv
    participant Policy as RandomPolicy/FixedPolicy
    
    Note over Test,Policy: Test Initialization
    Test->>Fixture: Request environment
    Fixture->>Env: Load sumo_wj3_default_config.yaml
    Fixture->>Env: Create SumoEnv(cfg.env)
    Fixture-->>Test: Return env
    
    Test->>Env: reset()
    Env-->>Test: initial observation
    
    Test->>Policy: Create policy(env.action_space)
    
    Note over Test,Policy: Test Loop (10 iterations)
    loop 10 times
        Test->>Policy: forward({0: obs})
        Policy-->>Test: action dict {0: {'action': [...]}}
        
        Test->>Test: Assert action structure<br/>- Key 0 exists<br/>- Action length matches nvec
        
        Test->>Env: step(action[0]['action'])
        Env-->>Test: timestep (obs, reward, done, info)
        
        Test->>Test: Print action
    end
    
    Test->>Env: close()
```

### Random Policy Tests

The `test_random_policy` method ([test_policy.py:22-34]()) validates RandomPolicy behavior:

**Validation Steps:**
1. Creates RandomPolicy with environment's action space
2. Generates 10 actions via `policy.forward({0: obs})`
3. **Assertions**:
   - Action dictionary contains key `0`
   - Action length equals `len(env.action_space.nvec)` for multi-discrete spaces
4. Executes actions in environment
5. Prints action for debugging

**Sources:** [smartcross/policy/tests/test_policy.py:22-34]()

### Fixed Policy Tests

The `test_fix_policy` method ([test_policy.py:36-49]()) validates FixedPolicy behavior:

**Key Differences:**
- FixedPolicy cycles through action space systematically
- **Additional Assertion**: `action[0]['action'][0].item() == i % env.action_space.nvec[0]`
- Verifies deterministic action progression

**Sources:** [smartcross/policy/tests/test_policy.py:36-49]()

---

## Test Fixtures and Markers

### Pytest Fixtures

DI-smartcross uses function-scoped fixtures to ensure test isolation:

| Fixture | Location | Scope | Purpose |
|---------|----------|-------|---------|
| `setup_config` | test_sumo_env.py | function | Loads SUMO WJ3 configuration |
| `setup_config` | test_cityflow_env.py | function | Creates CityFlow grid configuration |
| `setup_env` | test_policy.py | function | Instantiates configured SumoEnv |

**Fixture Pattern:**
```python
@pytest.fixture(scope='function')
def setup_env():
    # Load configuration
    with open(config_path) as f:
        cfg = yaml.safe_load(f)
    cfg = EasyDict(cfg)
    # Create and return environment
    env = SumoEnv(cfg.env)
    return env
```

**Sources:** [smartcross/envs/tests/test_sumo_env.py:11-16](), [smartcross/envs/tests/test_cityflow_env.py:11-24](), [smartcross/policy/tests/test_policy.py:10-16]()

### Custom Pytest Markers

Tests are categorized using custom markers for selective execution:

```python
# Environment tests marker
@pytest.mark.envtest
class TestSumoEnv:
    ...

# Policy tests marker  
@pytest.mark.policytest
class TestPolicy:
    ...
```

**Usage in CI:**
- Environment tests: `pytest -sv -m envtest`
- Policy tests: `pytest -sv -m policytest`

**Sources:** [smartcross/envs/tests/test_sumo_env.py:19](), [smartcross/policy/tests/test_policy.py:19](), [.github/workflows/test.yml:52-53]()

---

## CI/CD Integration

### Test Workflow Architecture

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        Trigger["Push Event"]
        SkipCheck["Check commit message<br/>for 'ci skip'"]
        
        subgraph "Matrix Strategy"
            Python36["Python 3.6 Job"]
            Python37["Python 3.7 Job"]
            Python38["Python 3.8 Job"]
        end
        
        subgraph "Dependency Installation"
            AddRepo["Add SUMO PPA<br/>sudo add-apt-repository"]
            InstallSUMO["Install SUMO<br/>sudo apt-get install sumo"]
            CloneCity["Clone CityFlow<br/>git clone cityflow-project"]
            InstallCity["pip install CityFlow"]
            InstallSelf["pip install -e .[test]"]
            ModifyScript["./modify_traci_connect_timeout.sh"]
        end
        
        subgraph "Test Execution"
            SetSUMOHome["export SUMO_HOME=/usr/share/sumo/tools"]
            VerifyEnv["Verify SUMO installation<br/>sumo command"]
            RunEnvTests["pytest -sv -m envtest"]
            RunPolicyTests["pytest -sv -m policytest"]
        end
        
        subgraph "Coverage Reporting"
            UploadCov["Upload to Codecov<br/>coverage.xml"]
        end
    end
    
    Trigger --> SkipCheck
    SkipCheck -->|Not skipped| Python36
    SkipCheck -->|Not skipped| Python37
    SkipCheck -->|Not skipped| Python38
    
    Python36 --> AddRepo
    Python37 --> AddRepo
    Python38 --> AddRepo
    
    AddRepo --> InstallSUMO
    InstallSUMO --> CloneCity
    CloneCity --> InstallCity
    InstallCity --> InstallSelf
    InstallSelf --> ModifyScript
    
    ModifyScript --> SetSUMOHome
    SetSUMOHome --> VerifyEnv
    VerifyEnv --> RunEnvTests
    RunEnvTests --> RunPolicyTests
    RunPolicyTests --> UploadCov
```

### Workflow Configuration

The test workflow is defined in [.github/workflows/test.yml:1-62]() with the following key configurations:

**Trigger:** All push events (unless commit message contains `ci skip`)

**Matrix Strategy** ([test.yml:14-15]()):
```yaml
matrix:
  python-version: [3.6, 3.7, 3.8]
```

**Critical Environment Setup** ([test.yml:29-39]()):
1. Add SUMO stable PPA repository
2. Install SUMO and build tools
3. Set `SUMO_HOME=/usr/share/sumo/tools`
4. Clone and install CityFlow from source
5. Install DI-smartcross with test dependencies
6. Run `modify_traci_connect_timeout.sh` to adjust TRACI connection parameters

**Test Commands** ([test.yml:50-53]()):
```bash
export SUMO_HOME=/usr/share/sumo/tools
pytest -sv -m envtest
pytest -sv -m policytest
```

**Sources:** [.github/workflows/test.yml:1-62]()

---

## Coverage Reporting

Test coverage is automatically collected and reported to Codecov after successful test execution.

### Coverage Upload

The workflow uploads coverage data using the codecov-action:

**Configuration** ([test.yml:54-61]()):
```yaml
- name: Upload coverage to Codecov
  uses: codecov/codecov-action@v1
  with:
    token: ${{ secrets.CODECOV_TOKEN }}
    file: ./coverage.xml
    flags: unittests
    name: codecov-umbrella
    fail_ci_if_error: false
```

**Key Settings:**
- Coverage file: `./coverage.xml` (generated by pytest-cov)
- Flags: `unittests` for categorization
- `fail_ci_if_error: false` - Coverage upload failures don't break CI

**Sources:** [.github/workflows/test.yml:54-61]()

---

## Test Execution Flow

The following diagram illustrates the complete flow of a test execution from fixture setup through environment interaction:

```mermaid
graph TB
    subgraph "Test Lifecycle"
        Start["Test Method Invoked"]
        
        subgraph "Setup Phase"
            RequestFixture["Request pytest fixture"]
            LoadConfig["Load YAML configuration"]
            CreateEnv["Instantiate Environment<br/>SumoEnv/CityflowEnv"]
            ReturnFixture["Return to test method"]
        end
        
        subgraph "Test Execution Phase"
            ResetEnv["env.reset()"]
            LaunchSim["Launch SUMO/CityFlow"]
            InitObs["Receive initial observation"]
            
            subgraph "Step Loop"
                GenAction["Generate action<br/>random or policy.forward()"]
                ValidateAction["Assert action structure"]
                StepEnv["env.step(action)"]
                SimStep["Simulator steps<br/>yellow + green phases"]
                CalcReward["Calculate reward"]
                GetObs["Collect new observation"]
                ReturnTimestep["Return timestep object"]
            end
        end
        
        subgraph "Teardown Phase"
            CloseEnv["env.close()"]
            ShutdownSim["Shutdown simulator"]
            Cleanup["Cleanup resources"]
        end
        
        subgraph "Verification"
            AssertObs["Assert observation shape"]
            AssertAction["Assert action validity"]
            PrintDebug["Print debug info"]
        end
    end
    
    Start --> RequestFixture
    RequestFixture --> LoadConfig
    LoadConfig --> CreateEnv
    CreateEnv --> ReturnFixture
    
    ReturnFixture --> ResetEnv
    ResetEnv --> LaunchSim
    LaunchSim --> InitObs
    InitObs --> AssertObs
    
    AssertObs --> GenAction
    GenAction --> ValidateAction
    ValidateAction --> AssertAction
    AssertAction --> StepEnv
    
    StepEnv --> SimStep
    SimStep --> CalcReward
    CalcReward --> GetObs
    GetObs --> ReturnTimestep
    
    ReturnTimestep --> PrintDebug
    PrintDebug --> GenAction
    PrintDebug --> CloseEnv
    
    CloseEnv --> ShutdownSim
    ShutdownSim --> Cleanup
```

**Sources:** [smartcross/envs/tests/test_sumo_env.py:27-37](), [smartcross/policy/tests/test_policy.py:22-34]()

---

## Running Specific Test Scenarios

### Testing Individual Components

```bash
# Test only SUMO environment
pytest -sv smartcross/envs/tests/test_sumo_env.py

# Test only CityFlow environment
pytest -sv smartcross/envs/tests/test_cityflow_env.py

# Test only RandomPolicy
pytest -sv smartcross/policy/tests/test_policy.py::TestPolicy::test_random_policy

# Test only FixedPolicy
pytest -sv smartcross/policy/tests/test_policy.py::TestPolicy::test_fix_policy
```

### Testing with Verbose Output

The `-sv` flags provide detailed output:
- `-s`: Disable output capturing (show print statements)
- `-v`: Verbose mode (show individual test names)

### Testing with Coverage

```bash
# Generate coverage report
pytest -sv --cov=smartcross --cov-report=xml --cov-report=term

# Generate HTML coverage report
pytest -sv --cov=smartcross --cov-report=html
```

**Sources:** [.github/workflows/test.yml:50-53]()

---

## Test Dependencies

The test suite requires additional dependencies beyond the core DI-smartcross requirements:

**Test Framework:**
- `pytest` - Test framework
- `pytest-cov` - Coverage plugin

**Installed via:**
```bash
pip install -e ".[test]"
```

**External Dependencies:**
- SUMO (installed via system package manager)
- CityFlow (installed from GitHub source)

**Environment Variables:**
- `SUMO_HOME` - Must point to SUMO tools directory

**Sources:** [.github/workflows/test.yml:26-39]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [cloc.sh](cloc.sh)
- [entry/cityflow_config/cityflow_grid_dqn_default_config.py](entry/cityflow_config/cityflow_grid_dqn_default_config.py)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for DI-smartcross. The CI/CD pipeline is implemented using GitHub Actions and consists of three primary workflows that automate testing, code quality enforcement, and documentation deployment.

For information about the testing framework and test implementation, see [Testing](#6.2). For code quality standards and formatting rules, see [Code Quality and Style](#6.4).

## Overview

The DI-smartcross CI/CD system consists of three GitHub Actions workflows that run automatically on code commits:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| Code Test | `.github/workflows/test.yml` | Push | Execute unit tests across Python versions, upload coverage |
| Style | `.github/workflows/style.yml` | Push, Pull Request | Enforce code formatting, run linting, generate metrics badges |
| Docs Deploy | `.github/workflows/doc.yml` | Push to main/doc/dev branches, Release | Build and deploy Sphinx documentation to GitHub Pages |

All workflows can be skipped by including `ci skip` in the commit message for the test workflow.

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push Event"]
        PR["Pull Request"]
        Release["Release Event"]
    end
    
    subgraph "GitHub Actions Workflows"
        TestWorkflow["test.yml<br/>Code Test Workflow"]
        StyleWorkflow["style.yml<br/>Style Workflow"]
        DocWorkflow["doc.yml<br/>Docs Deploy Workflow"]
    end
    
    subgraph "Test Jobs"
        SetupPy36["Python 3.6 Setup"]
        SetupPy37["Python 3.7 Setup"]
        SetupPy38["Python 3.8 Setup"]
        InstallDeps["Install SUMO + CityFlow"]
        RunEnvTest["pytest -m envtest"]
        RunPolicyTest["pytest -m policytest"]
    end
    
    subgraph "Style Jobs"
        InstallPkg["Install Package"]
        FormatCheck["format.sh --test"]
        Flake8["flake8 ./smartcross"]
        ClocMetrics["cloc.sh metrics"]
        BadgeGen["Generate Badges"]
    end
    
    subgraph "Documentation Jobs"
        SphinxBuild["make -C ./docs html"]
        GHPagesDeploy["Deploy to gh-pages"]
    end
    
    subgraph "External Services"
        Codecov["Codecov<br/>Coverage Reports"]
        GitHubPages["GitHub Pages<br/>Hosted Docs"]
        Gist["GitHub Gist<br/>Badge Storage"]
    end
    
    Push --> TestWorkflow
    Push --> StyleWorkflow
    Push --> DocWorkflow
    PR --> StyleWorkflow
    Release --> DocWorkflow
    
    TestWorkflow --> SetupPy36
    TestWorkflow --> SetupPy37
    TestWorkflow --> SetupPy38
    SetupPy36 --> InstallDeps
    SetupPy37 --> InstallDeps
    SetupPy38 --> InstallDeps
    InstallDeps --> RunEnvTest
    InstallDeps --> RunPolicyTest
    RunEnvTest --> Codecov
    RunPolicyTest --> Codecov
    
    StyleWorkflow --> InstallPkg
    InstallPkg --> FormatCheck
    InstallPkg --> Flake8
    InstallPkg --> ClocMetrics
    ClocMetrics --> BadgeGen
    BadgeGen --> Gist
    
    DocWorkflow --> SphinxBuild
    SphinxBuild --> GHPagesDeploy
    GHPagesDeploy --> GitHubPages
```

Sources: [.github/workflows/test.yml:1-62](), [.github/workflows/style.yml:1-57](), [.github/workflows/doc.yml:1-43]()

## Test Workflow

The test workflow (`test.yml`) validates code correctness across multiple Python versions and reports test coverage. It runs on every push unless the commit message contains `ci skip`.

### Matrix Testing Strategy

The workflow uses a matrix strategy to test against Python 3.6, 3.7, and 3.8:

```yaml
strategy:
  matrix:
    python-version: [3.6, 3.7, 3.8]
```

Each matrix job runs independently, ensuring compatibility across all supported Python versions.

**Test Workflow Execution Flow**

```mermaid
sequenceDiagram
    participant GH as "GitHub Push Event"
    participant Runner as "Ubuntu Runner"
    participant SUMO as "SUMO Installation"
    participant CF as "CityFlow Installation"
    participant Pytest as "pytest Framework"
    participant Codecov as "Codecov Service"
    
    GH->>Runner: "Trigger test_unitest job"
    Note over Runner: "Check: !contains(commit.message, 'ci skip')"
    Runner->>Runner: "Checkout code (fetch-depth: 20)"
    Runner->>Runner: "Setup Python 3.6/3.7/3.8"
    
    Runner->>SUMO: "add-apt-repository ppa:sumo/stable"
    SUMO->>Runner: "Install sumo + sumo-tools"
    Runner->>Runner: "export SUMO_HOME=/usr/share/sumo/tools"
    
    Runner->>CF: "git clone CityFlow"
    CF->>Runner: "pip install -e ."
    
    Runner->>Runner: "pip install -e .[test]"
    Runner->>Runner: "./modify_traci_connect_timeout.sh"
    
    Runner->>Pytest: "pytest -sv -m envtest"
    Pytest-->>Runner: "Environment test results"
    Runner->>Pytest: "pytest -sv -m policytest"
    Pytest-->>Runner: "Policy test results"
    
    Runner->>Codecov: "Upload coverage.xml"
    Codecov-->>GH: "Coverage report + badge"
```

Sources: [.github/workflows/test.yml:1-62]()

### Dependency Installation

The workflow installs both traffic simulators from source:

| Dependency | Installation Method | Configuration |
|------------|-------------------|---------------|
| SUMO | APT repository (`ppa:sumo/stable`) | `SUMO_HOME=/usr/share/sumo/tools` |
| CityFlow | Git clone + pip install | Cloned from `github.com/cityflow-project/CityFlow` |
| DI-smartcross | Editable install | `pip install -e .` and `pip install -e ".[test]"` |

The workflow also runs `modify_traci_connect_timeout.sh` to adjust TraCI connection timeouts for CI environments.

Sources: [.github/workflows/test.yml:26-39]()

### Test Execution

Tests are organized using pytest markers and executed in two separate commands:

```bash
pytest -sv -m envtest      # Environment integration tests
pytest -sv -m policytest   # Policy unit tests
```

The `-sv` flags enable verbose output with print statements, which is useful for debugging CI failures.

Sources: [.github/workflows/test.yml:50-53]()

### Coverage Reporting

Test coverage is uploaded to Codecov using the `codecov-action@v1`:

```yaml
- name: Upload coverage to Codecov
  uses: codecov/codecov-action@v1
  with:
    token: ${{ secrets.CODECOV_TOKEN }}
    file: ./coverage.xml
    flags: unittests
    name: codecov-umbrella
    fail_ci_if_error: false
```

The `fail_ci_if_error: false` setting ensures that coverage upload failures do not block the CI pipeline.

Sources: [.github/workflows/test.yml:54-61]()

## Style Workflow

The style workflow (`style.yml`) enforces code formatting standards, runs linting checks, and generates code metrics badges. It triggers on both push and pull request events.

**Style Workflow Job Structure**

```mermaid
graph LR
    subgraph "style_job"
        Checkout["actions/checkout@v2"]
        SetupPython["actions/setup-python@v2<br/>Python 3.7"]
        Install["pip install .<br/>import smartcross test"]
        
        subgraph "Code Quality Checks"
            FormatTest["format.sh --test<br/>yapf validation"]
            Flake8Check["flake8 ./smartcross<br/>linting"]
        end
        
        subgraph "Metrics Generation"
            ClocInstall["apt-get install cloc"]
            ClocRun["cloc.sh --loc<br/>cloc.sh --percentage"]
            BadgeLOC["dynamic-badges-action<br/>loc.json"]
            BadgeComments["dynamic-badges-action<br/>comments.json"]
        end
    end
    
    Checkout --> SetupPython
    SetupPython --> Install
    Install --> FormatTest
    Install --> Flake8Check
    Flake8Check --> ClocInstall
    ClocInstall --> ClocRun
    ClocRun --> BadgeLOC
    ClocRun --> BadgeComments
```

Sources: [.github/workflows/style.yml:1-57]()

### Code Formatting Validation

The workflow validates code formatting using `yapf` through the `format.sh` script:

```bash
bash format.sh ./smartcross --test
```

The `--test` flag runs yapf in check-only mode, which exits with a non-zero status if any files would be reformatted. This ensures all committed code adheres to the project's formatting standards.

Sources: [.github/workflows/style.yml:25-28]()

### Linting

The workflow runs `flake8` on the entire `smartcross` package:

```bash
flake8 ./smartcross
```

Flake8 checks for PEP 8 compliance, common errors, and code complexity issues. Configuration is controlled by `.style.yapf` and project-level settings.

Sources: [.github/workflows/style.yml:29]()

### Code Metrics and Badges

The workflow generates two dynamic badges that display on the README:

**Badge Generation Process**

```mermaid
graph TB
    ClocTool["cloc tool<br/>counts Python files"]
    ClocScript["cloc.sh script"]
    EnvVarLOC["CODE_LINES env var"]
    EnvVarComments["COMMENT_LINES env var"]
    
    BadgeActionLOC["schneegans/dynamic-badges-action<br/>loc.json"]
    BadgeActionComments["schneegans/dynamic-badges-action<br/>comments.json"]
    
    Gist["GitHub Gist Storage<br/>BADGE_GIST_ID"]
    
    ClocTool --> ClocScript
    ClocScript --> EnvVarLOC
    ClocScript --> EnvVarComments
    
    EnvVarLOC --> BadgeActionLOC
    EnvVarComments --> BadgeActionComments
    
    BadgeActionLOC --> Gist
    BadgeActionComments --> Gist
    
    Note1["Lines of Code<br/>lightgrey badge"]
    Note2["Comments<br/>green badge"]
    
    Gist -.displays.-> Note1
    Gist -.displays.-> Note2
```

The workflow extracts metrics using environment variables:

```bash
echo "CODE_LINES=$(./cloc.sh --loc)" >> $GITHUB_ENV
echo "COMMENT_LINES=$(./cloc.sh --percentage)%" >> $GITHUB_ENV
```

These values are then used by the `dynamic-badges-action` to update JSON badge definitions stored in a GitHub Gist.

| Badge | File | Label | Metric | Color |
|-------|------|-------|--------|-------|
| Lines of Code | `loc.json` | "Lines of Code" | `${{ env.CODE_LINES }}` | lightgrey |
| Comments | `comments.json` | "Comments" | `${{ env.COMMENT_LINES }}` | green |

Sources: [.github/workflows/style.yml:30-56](), [cloc.sh:1-70]()

### cloc.sh Script Details

The `cloc.sh` script provides three output modes:

| Flag | Output | Calculation |
|------|--------|-------------|
| `--loc` | Lines of code in thousands | `LINES_OF_CODE / 1000` |
| `--comments` | Comment lines in thousands | `(COMMENT_LINES - copyright_headers - dumb_comments) / 1000` |
| `--percentage` | Comment percentage | `100 * COMMENT_LINES / LINES_OF_CODE` |

The script filters out copyright headers (5 lines per file) and decorative comments (`//////` and `// -----`) to provide more accurate comment metrics.

Sources: [cloc.sh:1-70]()

## Documentation Workflow

The documentation workflow (`doc.yml`) builds Sphinx documentation and deploys it to GitHub Pages. It triggers on pushes to specific branches and release events.

### Trigger Conditions

```yaml
on:
  push:
    branches: [ main, 'doc/*', 'dev/*' ]
  release:
    types: [ published ]
```

This allows documentation updates from main development branches and ensures documentation is automatically updated when releases are published.

Sources: [.github/workflows/doc.yml:3-7]()

### Build Process

**Documentation Build and Deploy Flow**

```mermaid
sequenceDiagram
    participant Push as "Push/Release Event"
    participant Runner as "Ubuntu Runner"
    participant Make as "make -C ./docs"
    participant Sphinx as "Sphinx Builder"
    participant Deploy as "github-pages-deploy-action"
    participant GHPages as "gh-pages Branch"
    
    Push->>Runner: "Trigger doc job"
    Runner->>Runner: "Checkout code"
    Runner->>Runner: "Setup Python 3.7"
    Runner->>Runner: "apt-get install make wget curl cloc graphviz pandoc"
    Runner->>Runner: "pip install -e .[doc]"
    
    Runner->>Make: "git fetch --all --tags"
    Make->>Sphinx: "sphinx-build source build"
    Sphinx-->>Make: "HTML documentation"
    Make->>Runner: "docs/build/html"
    
    Runner->>Runner: "mv docs/build/html public"
    Runner->>Runner: "rm -rf docs/build"
    
    Runner->>Deploy: "Deploy FOLDER=public to BRANCH=gh-pages"
    Deploy->>GHPages: "Update documentation files"
    Deploy->>GHPages: "Remove deleted files (CLEAN=true)"
    
    Note over GHPages: "Available at github.io URL"
```

The workflow installs several system dependencies required for documentation generation:

| Tool | Purpose |
|------|---------|
| `make` | Build system for Sphinx |
| `graphviz` | Generate diagrams from dot files |
| `pandoc` | Convert between documentation formats |
| `cloc` | Code metrics for documentation |

Sources: [.github/workflows/doc.yml:9-43]()

### Deployment Configuration

The workflow uses `JamesIves/github-pages-deploy-action@3.7.1` to deploy built documentation:

```yaml
- name: Deploy to Github Page
  uses: JamesIves/github-pages-deploy-action@3.7.1
  with:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    BRANCH: gh-pages
    FOLDER: public
    CLEAN: true
```

The `CLEAN: true` setting automatically removes files from the `gh-pages` branch that no longer exist in the source, preventing outdated documentation from persisting.

Sources: [.github/workflows/doc.yml:37-43]()

## Secrets and External Services

The CI/CD pipeline integrates with external services using GitHub Secrets:

| Secret | Used By | Purpose |
|--------|---------|---------|
| `CODECOV_TOKEN` | test.yml | Authenticate coverage uploads to Codecov |
| `GIST_SECRET` | style.yml | Write badge data to GitHub Gist |
| `BADGE_GIST_ID` | style.yml | Identify the Gist containing badge JSON files |
| `GITHUB_TOKEN` | doc.yml | Deploy to gh-pages branch (auto-provided) |

### Service Integration

```mermaid
graph LR
    subgraph "DI-smartcross Repository"
        TestJob["test.yml Job"]
        StyleJob["style.yml Job"]
        DocJob["doc.yml Job"]
    end
    
    subgraph "External Services"
        CodecovAPI["Codecov API<br/>codecov.io"]
        GistAPI["GitHub Gist API<br/>gist.github.com"]
        PagesAPI["GitHub Pages<br/>*.github.io"]
    end
    
    subgraph "Public Artifacts"
        CoverageBadge["Coverage Badge"]
        LOCBadge["Lines of Code Badge"]
        CommentBadge["Comments Badge"]
        Documentation["Hosted Documentation"]
    end
    
    TestJob -->|"CODECOV_TOKEN"| CodecovAPI
    CodecovAPI --> CoverageBadge
    
    StyleJob -->|"GIST_SECRET<br/>BADGE_GIST_ID"| GistAPI
    GistAPI --> LOCBadge
    GistAPI --> CommentBadge
    
    DocJob -->|"GITHUB_TOKEN"| PagesAPI
    PagesAPI --> Documentation
```

Sources: [.github/workflows/test.yml:54-61](), [.github/workflows/style.yml:39-56](), [.github/workflows/doc.yml:37-43]()

## Conditional Execution

### Test Workflow Skip

The test workflow includes a conditional check that skips execution if the commit message contains `ci skip`:

```yaml
if: "!contains(github.event.head_commit.message, 'ci skip')"
```

This allows developers to bypass time-consuming tests for documentation-only changes or other non-code commits.

Sources: [.github/workflows/test.yml:12]()

### Branch-Specific Documentation

The documentation workflow only runs on specific branches:

- `main` - Production documentation
- `doc/*` - Documentation development branches
- `dev/*` - Feature development branches

This prevents unnecessary builds on every feature branch while ensuring documentation stays current on important branches.

Sources: [.github/workflows/doc.yml:4-5]()

## Failure Handling

The CI/CD pipeline is configured to be resilient to external service failures:

| Component | Failure Behavior | Configuration |
|-----------|-----------------|---------------|
| Codecov upload | Non-blocking | `fail_ci_if_error: false` |
| Environment retries | Automatic retry | `max_retry: 5` in environment manager |
| Test collection | Subprocess renewal | `retry_type: 'renew'` |

The style and documentation workflows have no explicit failure handling, so failures in these jobs will block merges if they occur.

Sources: [.github/workflows/test.yml:61](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:9-11]()

## Workflow Summary

The complete CI/CD pipeline provides:

1. **Comprehensive Testing**: Multi-version Python testing with SUMO and CityFlow integration
2. **Code Quality Enforcement**: Automated formatting and linting checks on every commit
3. **Documentation Automation**: Sphinx documentation built and deployed automatically
4. **Coverage Reporting**: Test coverage tracked and displayed via Codecov badge
5. **Code Metrics**: Dynamic badges showing lines of code and comment percentage
6. **Release Integration**: Documentation automatically updated on release publication

All workflows run on GitHub-hosted Ubuntu runners and use standard GitHub Actions for checkout, Python setup, and deployment operations.

Sources: [.github/workflows/test.yml:1-62](), [.github/workflows/style.yml:1-57](), [.github/workflows/doc.yml:1-43]()

---

# Page: Code Quality and Style

# Code Quality and Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.style.yapf](.style.yapf)
- [cloc.sh](cloc.sh)
- [format.sh](format.sh)
- [smartcross/policy/__init__.py](smartcross/policy/__init__.py)

</details>



This document describes the code quality standards and style enforcement mechanisms in DI-smartcross. It covers code formatting rules (YAPF), linting standards (flake8), code metrics (cloc), and the automated workflows that ensure consistent code quality across the codebase.

For information about the broader CI/CD pipeline including testing and documentation deployment, see [CI/CD Pipeline](#6.3). For details on the test suite itself, see [Testing](#6.2).

---

## Code Formatting Standards

DI-smartcross uses **YAPF (Yet Another Python Formatter)** version 0.29.0 for automated code formatting. The formatting style is based on PEP8 with project-specific customizations defined in [.style.yapf:1-12]().

### YAPF Configuration

The project's formatting rules are configured as follows:

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| `BASED_ON_STYLE` | `pep8` | Foundation style guide (PEP8 compliance) |
| `COLUMN_LIMIT` | `120` | Maximum line length (120 characters) |
| `DEDENT_CLOSING_BRACKETS` | `True` | Closing brackets align with opening line |
| `SPLIT_BEFORE_FIRST_ARGUMENT` | `True` | Function arguments start on new line when split |
| `ALLOW_SPLIT_BEFORE_DICT_VALUE` | `False` | Dictionary values stay with keys |
| `JOIN_MULTIPLE_LINES` | `False` | Preserve intentional line breaks |
| `BLANK_LINE_BEFORE_NESTED_CLASS_OR_DEF` | `True` | Add spacing before nested definitions |
| `BLANK_LINES_AROUND_TOP_LEVEL_DEFINITION` | `2` | Two blank lines between top-level definitions |
| `SPACES_AROUND_POWER_OPERATOR` | `True` | Spaces around `**` operator |

**Key Design Decisions:**

1. **120-character line limit**: Provides more horizontal space than standard 80 characters while remaining readable on modern displays
2. **PEP8 foundation**: Ensures compatibility with Python community standards
3. **Consistent bracket alignment**: Improves readability of multi-line function calls and data structures
4. **Preserved line breaks**: Allows developers to maintain intentional code structure

Sources: [.style.yapf:1-12]()

---

## Code Formatting Workflow

### Format Script

The [format.sh:1-21]() script automates code formatting using YAPF:

```mermaid
graph TB
    Dev["Developer"]
    FormatSh["format.sh"]
    YapfCheck["YAPF Version Check"]
    YapfRun["yapf --in-place<br/>--recursive<br/>--style .style.yapf"]
    TestMode["Test Mode Check<br/>(--test flag)"]
    GitDiff["git diff --quiet"]
    Success["Code style test passed!"]
    Failure["Reformat required error"]
    
    Dev --> FormatSh
    FormatSh --> YapfCheck
    YapfCheck -->|"Version == 0.29.0"| YapfRun
    YapfCheck -->|"Version != 0.29.0"| Failure
    YapfRun --> TestMode
    TestMode -->|"CI mode (--test)"| GitDiff
    TestMode -->|"Local mode"| Success
    GitDiff -->|"No changes"| Success
    GitDiff -->|"Uncommitted changes"| Failure
    
    style YapfCheck fill:#f9f9f9
    style GitDiff fill:#f9f9f9
```

**Usage:**

```bash
# Format code locally (modifies files in-place)
bash format.sh ./smartcross

# Test formatting without modifications (CI mode)
bash format.sh ./smartcross --test
```

**Version Requirement:** The script enforces YAPF version 0.29.0 [format.sh:5-9]() to ensure consistent formatting across all development environments.

Sources: [format.sh:1-21]()

---

## Linting Rules

DI-smartcross uses **flake8** for static code analysis and style checking. The linter runs on all Python files in the `smartcross` directory.

### Flake8 Execution

The linting process [.github/workflows/style.yml:26-29]() checks for:

- PEP8 style violations
- Syntax errors
- Unused imports
- Undefined names
- Code complexity issues

**Command:**
```bash
flake8 ./smartcross
```

The project does not use a custom `.flake8` configuration file, relying on flake8's default settings which include:

- Maximum line length: 79 characters (overridden by YAPF's 120-character formatting)
- McCabe complexity threshold: 10
- Standard PEP8 error codes (E, W)
- Pyflakes error codes (F)

Sources: [.github/workflows/style.yml:26-29]()

---

## Code Metrics

### Lines of Code Tracking

The [cloc.sh:1-70]() script counts code lines, comments, and blank lines using the `cloc` tool:

```mermaid
graph LR
    ClocSh["cloc.sh"]
    ClocTool["cloc command<br/>--include-lang=Python"]
    Parse["Parse markdown output<br/>Extract tokens"]
    Adjust["Adjust for headers<br/>Subtract copyright lines<br/>Remove dumb comments"]
    Output["Output metrics:<br/>- Lines of code<br/>- Comment lines<br/>- Comment percentage"]
    
    ClocSh --> ClocTool
    ClocTool --> Parse
    Parse --> Adjust
    Adjust --> Output
    
    style ClocTool fill:#f9f9f9
    style Adjust fill:#f9f9f9
```

**Metric Adjustments [cloc.sh:28-36]():**

1. **Copyright header subtraction**: 5 lines per file removed from comment count
2. **Dumb comment removal**: Lines matching `//////` or `// -----` patterns excluded
3. **Conservative estimate**: Inline comments not counted by cloc remain excluded

**Usage:**

```bash
# Show all metrics
./cloc.sh

# Show only lines of code
./cloc.sh --loc

# Show only comment lines
./cloc.sh --comments

# Show comment percentage
./cloc.sh --percentage
```

**Output format:**
- Lines of code: Displayed in thousands (e.g., `10.5k`)
- Comment percentage: Ratio of comment lines to code lines

Sources: [cloc.sh:1-70]()

---

## Style Enforcement in CI

### GitHub Actions Style Workflow

The style workflow [.github/workflows/style.yml:1-57]() runs on every push and pull request:

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push Event"]
        PR["Pull Request"]
    end
    
    subgraph "Style Workflow Jobs"
        Setup["Setup Python 3.7<br/>Install dependencies"]
        Import["Verify import<br/>python -c 'import smartcross'"]
        Format["Run format.sh --test<br/>Check YAPF compliance"]
        Flake["Run flake8<br/>Check linting errors"]
        Cloc["Run cloc<br/>Count code lines"]
        Badge["Generate badges:<br/>- Lines of Code<br/>- Comment Percentage"]
    end
    
    subgraph "External Services"
        Gist["GitHub Gist<br/>Badge storage"]
    end
    
    Push --> Setup
    PR --> Setup
    Setup --> Import
    Import --> Format
    Format --> Flake
    Flake --> Cloc
    Cloc --> Badge
    Badge --> Gist
    
    style Setup fill:#f9f9f9
    style Badge fill:#f9f9f9
```

**Workflow Steps:**

1. **Environment setup** [.github/workflows/style.yml:16-24](): Python 3.7 installation and dependency setup
2. **Import verification** [.github/workflows/style.yml:21-24](): Ensures package installs correctly
3. **Format check** [.github/workflows/style.yml:25-28](): Runs `format.sh --test` to verify YAPF compliance
4. **Linting** [.github/workflows/style.yml:29](): Executes `flake8 ./smartcross`
5. **Code metrics** [.github/workflows/style.yml:30-38](): Runs cloc and extracts metrics to environment variables
6. **Badge generation** [.github/workflows/style.yml:39-56](): Creates dynamic badges for:
   - Lines of code (lightgrey badge)
   - Comment percentage (green badge)

**Badge Configuration:**

| Badge | Label | Value Source | Color |
|-------|-------|--------------|-------|
| Lines of Code | "Lines of Code" | `./cloc.sh --loc` | lightgrey |
| Comments | "Comments" | `./cloc.sh --percentage` | green |

Badges are stored in a GitHub Gist using the `schneegans/dynamic-badges-action` and accessed via repository secrets:
- `GIST_SECRET`: Authentication token
- `BADGE_GIST_ID`: Target gist identifier

Sources: [.github/workflows/style.yml:1-57]()

---

## Development Guidelines

### Pre-Commit Formatting

**Before committing code:**

1. Run the format script from the repository root:
   ```bash
   bash format.sh ./smartcross
   ```

2. Verify no linting errors:
   ```bash
   flake8 ./smartcross
   ```

3. Review changes and commit formatted code

### Pull Request Requirements

The pull request template [.github/pull_request_template.md:10-15]() includes a style check requirement:

**Checklist item:** "pass style check"

This ensures:
- Code is formatted with YAPF 0.29.0
- No flake8 violations exist
- Style workflow passes in CI

**Automatic Rejection:** If the style workflow fails, the PR cannot be merged. The failure message from [format.sh:15-16]() indicates:

```
*** You have not reformatted your codes! Please run [bash format.sh] at root directory before commit! Thanks! ***
```

Sources: [.github/pull_request_template.md:10-15](), [format.sh:13-19]()

---

## Code Quality Enforcement Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Environment"
    participant Git as "Git Repository"
    participant CI as "GitHub Actions"
    participant Badge as "Badge Service"
    
    Note over Dev,Badge: Development Phase
    Dev->>Local: Write/modify code
    Dev->>Local: bash format.sh ./smartcross
    Local->>Local: YAPF formats code
    Dev->>Local: flake8 ./smartcross
    Local->>Dev: Report linting results
    
    Note over Dev,Badge: Commit Phase
    Dev->>Git: git commit & push
    Git->>CI: Trigger style workflow
    
    Note over Dev,Badge: CI Phase
    CI->>CI: Setup Python 3.7
    CI->>CI: pip install .[style]
    CI->>CI: format.sh --test (read-only)
    alt Formatting incorrect
        CI->>Dev: ❌ Formatting error
    end
    CI->>CI: flake8 ./smartcross
    alt Linting errors
        CI->>Dev: ❌ Linting violations
    end
    CI->>CI: cloc (count lines)
    CI->>Badge: Update LOC badge
    CI->>Badge: Update comment % badge
    CI->>Dev: ✅ Style check passed
    
    Note over Dev,Badge: Badge Update
    Badge->>Git: Display updated metrics
```

**Key Integration Points:**

1. **Local development**: Developers run `format.sh` locally before committing
2. **CI validation**: GitHub Actions verifies formatting in read-only mode [format.sh:13-19]()
3. **Metric tracking**: Code metrics updated on every successful push
4. **Public visibility**: Badges display current code quality metrics

Sources: [.github/workflows/style.yml:1-57](), [format.sh:1-21]()

---

## Style Configuration Files

### File Hierarchy

```mermaid
graph TB
    Root["./ (Repository Root)"]
    StyleYapf[".style.yapf<br/>YAPF configuration"]
    FormatSh["format.sh<br/>Formatting script"]
    ClocSh["cloc.sh<br/>Metrics script"]
    
    subgraph "GitHub Workflows"
        StyleYml[".github/workflows/style.yml<br/>Style CI workflow"]
        TestYml[".github/workflows/test.yml<br/>Test CI workflow"]
    end
    
    subgraph "GitHub Templates"
        IssueTemplate[".github/ISSUE_TEMPLATE/<br/>Issue templates"]
        PRTemplate[".github/pull_request_template.md<br/>PR checklist"]
    end
    
    Root --> StyleYapf
    Root --> FormatSh
    Root --> ClocSh
    Root --> StyleYml
    Root --> TestYml
    Root --> IssueTemplate
    Root --> PRTemplate
    
    FormatSh -.reads.-> StyleYapf
    StyleYml -.executes.-> FormatSh
    StyleYml -.executes.-> ClocSh
    
    style StyleYapf fill:#f9f9f9
    style FormatSh fill:#f9f9f9
    style StyleYml fill:#f9f9f9
```

**Configuration Dependencies:**

- `format.sh` reads `.style.yapf` configuration [format.sh:11]()
- `style.yml` workflow executes both `format.sh` and `cloc.sh`
- PR template references style check requirement

Sources: [.style.yapf:1-12](), [format.sh:1-21](), [cloc.sh:1-70](), [.github/workflows/style.yml:1-57](), [.github/pull_request_template.md:10-15]()

---

## Version Control Integration

### Issue Template Quality Checklist

The issue template [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md:1-23]() includes categories for code quality:

**Quality-related categories:**
- `code design/refactor`: For architectural improvements
- `documentation request`: For documentation quality

**Environment reporting:** The template requests version information:
```python
import smartcross, torch, sys
print(smartcross.__version__, torch.__version__, sys.version, sys.platform)
```

This helps maintainers diagnose platform-specific formatting or style issues.

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md:1-23]()

---

## Testing Integration

While detailed in [Testing](#6.2), the test workflow [.github/workflows/test.yml:1-62]() also performs basic quality checks:

1. **Dependency installation** [.github/workflows/test.yml:26-39](): Ensures consistent environment
2. **Import verification** [.github/workflows/test.yml:40-48](): Tests basic package integrity
3. **Multi-version testing**: Python 3.6, 3.7, and 3.8 [.github/workflows/test.yml:15]()

The style workflow complements testing by ensuring code consistency before tests run.

Sources: [.github/workflows/test.yml:1-62]()

---

## Summary

DI-smartcross maintains code quality through:

1. **Automated formatting**: YAPF 0.29.0 with 120-character lines and PEP8 base
2. **Static analysis**: flake8 linting for error detection
3. **Metrics tracking**: cloc-based line counting with dynamic badge generation
4. **CI enforcement**: GitHub Actions workflows validate every push/PR
5. **Developer tools**: Local scripts (`format.sh`, `cloc.sh`) for pre-commit checks

**Developer workflow:**
```bash
# 1. Format code
bash format.sh ./smartcross

# 2. Check linting
flake8 ./smartcross

# 3. Verify metrics (optional)
./cloc.sh

# 4. Commit and push (triggers CI)
git commit -m "your message"
git push
```

All style checks must pass before code can be merged, ensuring consistent code quality across the entire codebase.

Sources: All files referenced throughout this document

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/action/__init__.py](smartcross/envs/action/__init__.py)
- [smartcross/envs/action/sumo_action.py](smartcross/envs/action/sumo_action.py)
- [smartcross/envs/action/sumo_action_runner.py](smartcross/envs/action/sumo_action_runner.py)
- [smartcross/envs/obs/sumo_obs.py](smartcross/envs/obs/sumo_obs.py)
- [smartcross/envs/reward/__init__.py](smartcross/envs/reward/__init__.py)
- [smartcross/envs/reward/sumo_reward.py](smartcross/envs/reward/sumo_reward.py)
- [smartcross/envs/reward/sumo_reward_runner.py](smartcross/envs/reward/sumo_reward_runner.py)

</details>



This page provides an overview of DI-smartcross's customization capabilities, explaining the modular architecture that enables developers to extend the platform with custom environment components. This section is intended for advanced users who need to go beyond the provided environments, observations, actions, and rewards.

For step-by-step guides on implementing specific customizations, see:
- Custom Environments: [7.1](#7.1)
- Custom Observations: [7.2](#7.2)
- Custom Actions: [7.3](#7.3)
- Custom Rewards: [7.4](#7.4)

For configuration of existing components, see the Configuration section [5](#5).

## Modular Component Architecture

DI-smartcross employs a two-tier component architecture that separates state management from core processing logic. This design enables component reusability and independent customization of each environment subsystem.

### Component Hierarchy

```mermaid
graph TB
    subgraph "DI-engine Base Classes"
        EnvElement["EnvElement<br/>(ding.envs.common)"]
        EnvElementRunner["EnvElementRunner<br/>(ding.envs.common)"]
    end
    
    subgraph "Observation Components"
        SumoObs["SumoObs<br/>smartcross/envs/obs/sumo_obs.py"]
        SumoObsRunner["SumoObsRunner<br/>smartcross/envs/obs/sumo_obs_runner.py"]
    end
    
    subgraph "Action Components"
        SumoAction["SumoAction<br/>smartcross/envs/action/sumo_action.py"]
        SumoActionRunner["SumoActionRunner<br/>smartcross/envs/action/sumo_action_runner.py"]
    end
    
    subgraph "Reward Components"
        SumoReward["SumoReward<br/>smartcross/envs/reward/sumo_reward.py"]
        SumoRewardRunner["SumoRewardRunner<br/>smartcross/envs/reward/sumo_reward_runner.py"]
    end
    
    subgraph "Environment Integration"
        SumoEnv["SumoEnv / CityflowEnv<br/>Uses runners in reset() and step()"]
    end
    
    EnvElement --> SumoObs
    EnvElement --> SumoAction
    EnvElement --> SumoReward
    
    EnvElementRunner --> SumoObsRunner
    EnvElementRunner --> SumoActionRunner
    EnvElementRunner --> SumoRewardRunner
    
    SumoObsRunner --> SumoObs
    SumoActionRunner --> SumoAction
    SumoRewardRunner --> SumoReward
    
    SumoEnv --> SumoObsRunner
    SumoEnv --> SumoActionRunner
    SumoEnv --> SumoRewardRunner
```

**Component Hierarchy Diagram**: Shows the inheritance and composition relationships between base classes, component implementations, and environment integration.

Sources: [smartcross/envs/obs/sumo_obs.py:14](), [smartcross/envs/action/sumo_action.py:10](), [smartcross/envs/reward/sumo_reward.py:10](), [smartcross/envs/action/sumo_action_runner.py:11](), [smartcross/envs/reward/sumo_reward_runner.py:10]()

### Two-Tier Pattern: Core and Runner

Each environment component follows a consistent two-tier pattern:

| Tier | Base Class | Responsibilities | Example |
|------|-----------|------------------|---------|
| **Core** | `EnvElement` | Defines spaces, processes data, implements core logic | `SumoObs`, `SumoAction`, `SumoReward` |
| **Runner** | `EnvElementRunner` | Manages state, handles lifecycle (reset/get), wraps Core | `SumoObsRunner`, `SumoActionRunner`, `SumoRewardRunner` |

**Core Components** (`EnvElement` subclasses):
- Define the `space` property (observation_space, action_space, reward_space)
- Implement `_init(env, cfg)` to initialize from configuration
- Provide data processing methods (`_to_agent_processor`, `_from_agent_processor`)
- Remain stateless or maintain minimal internal state

**Runner Components** (`EnvElementRunner` subclasses):
- Wrap a Core component instance
- Maintain episode state (e.g., `_last_action`, `_final_eval_reward`)
- Provide `reset()` method to clear episode state
- Provide `get()` method to retrieve processed data
- Expose the Core's `space` property

Sources: [smartcross/envs/obs/sumo_obs.py:14-25](), [smartcross/envs/action/sumo_action_runner.py:11-24](), [smartcross/envs/reward/sumo_reward_runner.py:10-28]()

## Customizable Component Types

DI-smartcross supports customization of four primary component types:

```mermaid
graph LR
    subgraph "Customizable Components"
        Obs["Observation<br/>What the agent sees"]
        Action["Action<br/>How the agent acts"]
        Reward["Reward<br/>What the agent optimizes"]
        Env["Environment<br/>Complete simulation wrapper"]
    end
    
    subgraph "Observation Features"
        ObsPhase["phase: Current signal phases"]
        ObsLanePos["lane_pos_vec: Vehicle positions"]
        ObsVolume["traffic_volumn: Lane occupancy"]
        ObsQueue["queue_len: Queue lengths"]
        ObsCustom["Custom features..."]
    end
    
    subgraph "Action Types"
        ActionChange["change: Phase selection"]
        ActionSwitch["switch: Next phase toggle"]
        ActionCustom["Custom actions..."]
    end
    
    subgraph "Reward Metrics"
        RewardQueue["queue_len: Minimize queues"]
        RewardWait["wait_time: Minimize waiting"]
        RewardDelay["delay_time: Minimize delays"]
        RewardPressure["pressure: Balance flow"]
        RewardCustom["Custom metrics..."]
    end
    
    Obs --> ObsPhase
    Obs --> ObsLanePos
    Obs --> ObsVolume
    Obs --> ObsQueue
    Obs --> ObsCustom
    
    Action --> ActionChange
    Action --> ActionSwitch
    Action --> ActionCustom
    
    Reward --> RewardQueue
    Reward --> RewardWait
    Reward --> RewardDelay
    Reward --> RewardPressure
    Reward --> RewardCustom
```

**Customizable Components Diagram**: Shows the four main component types and their extensible features.

### 1. Observation Components

Observations define what information the RL agent receives about the traffic state. The `SumoObs` class demonstrates the supported observation types:

- `phase`: One-hot encoded current traffic light phase [smartcross/envs/obs/sumo_obs.py:38-39]()
- `lane_pos_vec`: Discretized vehicle positions on lanes [smartcross/envs/obs/sumo_obs.py:40-42]()
- `traffic_volumn`: Number of vehicles per lane [smartcross/envs/obs/sumo_obs.py:43-44]()
- `queue_len`: Queue length per lane [smartcross/envs/obs/sumo_obs.py:45-47]()

The observation configuration also controls:
- **Centralized vs. Decentralized**: `use_centralized_obs` determines whether agents receive global or local observations [smartcross/envs/obs/sumo_obs.py:31]()
- **Padding**: `padding` enables feature dimension alignment across heterogeneous intersections [smartcross/envs/obs/sumo_obs.py:32]()

For implementation details, see [7.2](#7.2).

### 2. Action Components

Actions define how the RL agent controls traffic lights. The `SumoAction` class shows the action processing pattern:

- `change`: Select a specific phase index from available phases [smartcross/envs/action/sumo_action.py:34-35]()
- Yellow phase transitions: Automatically inserted when changing phases [smartcross/envs/action/sumo_action_runner.py:29-32]()

Action encoding supports:
- **Multi-Discrete**: Separate action dimension per traffic light [smartcross/envs/action/sumo_action.py:39-41]()
- **Naive Discrete**: Single discrete action (not implemented) [smartcross/envs/action/sumo_action.py:43-44]()

For implementation details, see [7.3](#7.3).

### 3. Reward Components

Rewards define the optimization objective for the RL agent. The `SumoReward` class implements four reward types:

- `queue_len`: Negative average queue length across lanes [smartcross/envs/reward/sumo_reward.py:42-44]()
- `wait_time`: Negative average wait time per vehicle [smartcross/envs/reward/sumo_reward.py:45-47]()
- `delay_time`: Negative average delay time per vehicle [smartcross/envs/reward/sumo_reward.py:48-50]()
- `pressure`: Negative difference between incoming and outgoing flows [smartcross/envs/reward/sumo_reward.py:51-53]()

Rewards can be:
- **Weighted combinations**: Multiple metrics with configurable coefficients [smartcross/envs/reward/sumo_reward.py:29-30]()
- **Centralized**: Sum across all intersections [smartcross/envs/reward/sumo_reward.py:54-55]()

For implementation details, see [7.4](#7.4).

### 4. Environment Components

Complete environment wrappers integrate observations, actions, and rewards with traffic simulators. Custom environments can:
- Wrap new simulators beyond SUMO and CityFlow
- Implement custom simulation logic
- Define new traffic scenarios

For implementation details, see [7.1](#7.1).

Sources: [smartcross/envs/obs/sumo_obs.py:11](), [smartcross/envs/action/sumo_action.py:7](), [smartcross/envs/reward/sumo_reward.py:7]()

## Component Integration Flow

The following diagram shows how custom components integrate into the environment execution cycle:

```mermaid
sequenceDiagram
    participant Env as "SumoEnv<br/>(environment wrapper)"
    participant ObsRunner as "SumoObsRunner<br/>(state manager)"
    participant ObsCore as "SumoObs<br/>(processing logic)"
    participant ActionRunner as "SumoActionRunner<br/>(state manager)"
    participant ActionCore as "SumoAction<br/>(processing logic)"
    participant RewardRunner as "SumoRewardRunner<br/>(state manager)"
    participant RewardCore as "SumoReward<br/>(processing logic)"
    participant Crossing as "Crossing objects<br/>(traffic lights)"
    
    Note over Env,Crossing: Initialization Phase
    Env->>ObsRunner: _init(env, cfg)
    ObsRunner->>ObsCore: create SumoObs(env, cfg)
    ObsCore->>ObsCore: Define observation_space
    
    Env->>ActionRunner: _init(env, cfg)
    ActionRunner->>ActionCore: create SumoAction(env, cfg)
    ActionCore->>ActionCore: Define action_space
    
    Env->>RewardRunner: _init(env, cfg)
    RewardRunner->>RewardCore: create SumoReward(env, cfg)
    
    Note over Env,Crossing: Episode Reset
    Env->>ObsRunner: reset()
    ObsRunner->>ObsRunner: Clear episode state
    Env->>ActionRunner: reset()
    ActionRunner->>ActionRunner: _last_action = None
    Env->>RewardRunner: reset()
    RewardRunner->>RewardRunner: _final_eval_reward = 0
    
    Env->>ObsRunner: get()
    ObsRunner->>ObsCore: _to_agent_processor()
    ObsCore->>Crossing: get_onehot_phase(), get_lane_queue_len()
    Crossing-->>ObsCore: traffic state data
    ObsCore-->>ObsRunner: processed observation
    ObsRunner-->>Env: observation
    
    Note over Env,Crossing: Episode Step
    Env->>ActionRunner: get(raw_action)
    ActionRunner->>ActionCore: _from_agent_processor(data)
    ActionCore->>Crossing: get_yellow_phase_index(), get_green_phase_index()
    Crossing-->>ActionCore: phase indices
    ActionCore-->>ActionRunner: yellow/green phases
    ActionRunner-->>Env: processed action
    
    Env->>Env: Execute simulation steps
    Env->>Crossing: update_timestep()
    
    Env->>ObsRunner: get()
    ObsRunner->>ObsCore: _to_agent_processor()
    ObsCore->>Crossing: Query new state
    ObsCore-->>ObsRunner: new observation
    ObsRunner-->>Env: observation
    
    Env->>RewardRunner: get()
    RewardRunner->>RewardCore: _to_agent_processor()
    RewardCore->>Crossing: get_lane_queue_len(), get_lane_wait_time()
    Crossing-->>RewardCore: reward metrics
    RewardCore-->>RewardRunner: reward value
    RewardRunner->>RewardRunner: Accumulate to _final_eval_reward
    RewardRunner-->>Env: reward
```

**Component Integration Flow Diagram**: Shows the complete lifecycle of component initialization, reset, and step execution with actual method names and classes.

This flow demonstrates several key integration points:

1. **Initialization**: Runners instantiate Core components with environment and configuration [smartcross/envs/action/sumo_action_runner.py:13-23]()
2. **Reset**: Runners clear episode-specific state [smartcross/envs/action/sumo_action_runner.py:35-36](), [smartcross/envs/reward/sumo_reward_runner.py:35-36]()
3. **Observation Collection**: Core extracts features from Crossing objects [smartcross/envs/obs/sumo_obs.py:83-96]()
4. **Action Processing**: Runner maintains `_last_action` for yellow phase logic [smartcross/envs/action/sumo_action_runner.py:25-33]()
5. **Reward Calculation**: Core aggregates metrics across intersections [smartcross/envs/reward/sumo_reward.py:38-56]()

Sources: [smartcross/envs/obs/sumo_obs.py:25-82](), [smartcross/envs/action/sumo_action_runner.py:13-36](), [smartcross/envs/reward/sumo_reward_runner.py:19-36]()

## Configuration-Driven Instantiation

Custom components are instantiated through configuration dictionaries passed to their `_init()` methods. This pattern enables component customization without code changes:

```mermaid
graph TB
    subgraph "Configuration Files"
        YAMLConfig["YAML/JSON Config<br/>envs/sumo_wj3_default_config.yaml"]
    end
    
    subgraph "Configuration Parsing"
        EnvCfg["env_cfg = config.env<br/>Contains obs, action, reward sub-configs"]
        ObsCfg["obs_cfg = env_cfg.obs"]
        ActionCfg["action_cfg = env_cfg.action"]
        RewardCfg["reward_cfg = env_cfg.reward"]
    end
    
    subgraph "Component Instantiation"
        ObsInit["SumoObsRunner._init(engine, obs_cfg)"]
        ActionInit["SumoActionRunner._init(engine, action_cfg)"]
        RewardInit["SumoRewardRunner._init(engine, reward_cfg)"]
    end
    
    subgraph "Configuration Parameters"
        ObsParams["obs_type: ['phase', 'queue_len']<br/>use_centralized_obs: True<br/>padding: False<br/>lane_grid_num: 20"]
        ActionParams["action_type: 'change'<br/>use_multi_discrete: True"]
        RewardParams["reward_type:<br/>  queue_len: -0.25<br/>  wait_time: -0.01<br/>use_centralized_reward: True"]
    end
    
    YAMLConfig --> EnvCfg
    
    EnvCfg --> ObsCfg
    EnvCfg --> ActionCfg
    EnvCfg --> RewardCfg
    
    ObsCfg --> ObsParams
    ActionCfg --> ActionParams
    RewardCfg --> RewardParams
    
    ObsParams --> ObsInit
    ActionParams --> ActionInit
    RewardParams --> RewardInit
```

**Configuration-Driven Instantiation Diagram**: Shows how configuration files map to component initialization parameters.

Key configuration patterns:

| Component | Key Configuration Parameters | File Reference |
|-----------|------------------------------|----------------|
| **Observation** | `obs_type`, `use_centralized_obs`, `padding`, `lane_grid_num`, `queue_len_ratio` | [smartcross/envs/obs/sumo_obs.py:25-32]() |
| **Action** | `action_type`, `use_multi_discrete` | [smartcross/envs/action/sumo_action.py:20-32]() |
| **Reward** | `reward_type` (dict with weights), `use_centralized_reward` | [smartcross/envs/reward/sumo_reward.py:20-31]() |

The `_init()` method signature is standardized across all components:

```python
def _init(self, env: BaseEnv, cfg: Dict) -> None:
    self._env = env  # or self._engine for runners
    self._cfg = cfg
    # Component-specific initialization using cfg parameters
```

This pattern allows custom components to:
- Accept arbitrary configuration parameters
- Validate parameters against allowed values (e.g., `ALL_OBS_TYPE`, `ALL_ACTION_TYPE`, `ALL_REWARD_TYPE`)
- Dynamically construct spaces based on configuration
- Share configuration structure with built-in components

Sources: [smartcross/envs/obs/sumo_obs.py:25-82](), [smartcross/envs/action/sumo_action.py:20-49](), [smartcross/envs/reward/sumo_reward.py:20-36]()

## Space Definition Requirements

Each component type must define appropriate Gym spaces that the RL framework can query:

| Component Type | Required Space | Typical Implementation |
|---------------|---------------|------------------------|
| **Observation** | `observation_space` | `gym.spaces.Box` for continuous features<br/>`gym.spaces.Dict` for multi-agent with agent_state, global_state, action_mask |
| **Action** | `action_space` | `gym.spaces.MultiDiscrete` for per-agent discrete actions<br/>`gym.spaces.Discrete` for centralized discrete actions |
| **Reward** | `reward_space` (optional) | Typically unbounded, defined by `_value` dict with min/max/dtype |

Example space definitions from existing components:

**Observation Space** [smartcross/envs/obs/sumo_obs.py:55-76]():
```python
# Centralized
self._space = gym.spaces.Box(low=0, high=1, shape=(self._shape,), dtype=np.float32)

# Multi-agent
self._space = gym.spaces.Dict({
    'agent_state': gym.spaces.Box(low=0, high=1, shape=(agent_state_shape,)),
    'global_state': gym.spaces.Box(low=0, high=1, shape=(global_state_shape,)),
    'action_mask': gym.spaces.Box(low=0, high=1, shape=(self._tl_num,))
})
```

**Action Space** [smartcross/envs/action/sumo_action.py:39-44]():
```python
# Multi-discrete (per-agent discrete actions)
self._space = gym.spaces.MultiDiscrete(action_shape)  # e.g., [8, 8, 8] for 3 agents with 8 phases each
```

Sources: [smartcross/envs/obs/sumo_obs.py:55-81](), [smartcross/envs/action/sumo_action.py:29-49]()

## Extension Points Summary

The following table summarizes the primary extension points for customizing DI-smartcross:

| Customization Goal | Implementation Approach | Key Classes to Extend | Configuration Parameters |
|-------------------|------------------------|----------------------|-------------------------|
| **New observation features** | Add to `obs_type` set, implement extraction in `_get_tls_feature()` | `SumoObs` [7.2](#7.2) | `obs_type`, feature-specific params |
| **New action types** | Add to `action_type` set, implement processing in `_from_agent_processor()` | `SumoAction` [7.3](#7.3) | `action_type`, encoding params |
| **New reward metrics** | Add to `reward_type` dict, implement calculation in `_to_agent_processor()` | `SumoReward` [7.4](#7.4) | `reward_type` (metric: weight) |
| **New environment** | Implement environment wrapper with standard RL interface | `BaseEnv` subclass [7.1](#7.1) | Environment-specific config |

For detailed implementation guides, see the corresponding sub-pages:
- [7.1 Custom Environments](#7.1)
- [7.2 Custom Observations](#7.2)
- [7.3 Custom Actions](#7.3)
- [7.4 Custom Rewards](#7.4)

Sources: [smartcross/envs/obs/sumo_obs.py](), [smartcross/envs/action/sumo_action.py](), [smartcross/envs/reward/sumo_reward.py](), [smartcross/envs/action/__init__.py](), [smartcross/envs/reward/__init__.py]()

---

# Page: Custom Environments

# Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/__init__.py](smartcross/__init__.py)
- [smartcross/envs/__init__.py](smartcross/envs/__init__.py)
- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)
- [smartcross/envs/crossing.py](smartcross/envs/crossing.py)
- [smartcross/envs/sumo_env.py](smartcross/envs/sumo_env.py)
- [smartcross/utils/env_utils.py](smartcross/utils/env_utils.py)

</details>



This guide covers how to create custom traffic simulation environments in DI-smartcross. A custom environment wraps a traffic simulator (like SUMO or CityFlow) and provides a standardized reinforcement learning interface that integrates with DI-engine.

For information about customizing specific components within an environment, see:
- Custom observations: [7.2](#7.2)
- Custom actions: [7.3](#7.3)
- Custom rewards: [7.4](#7.4)

## Purpose and Scope

This document explains how to create a complete custom environment that:
- Wraps a traffic simulator backend
- Implements the DI-engine `BaseEnv` interface
- Manages environment lifecycle (initialization, reset, step, cleanup)
- Integrates with the configuration system
- Registers with the environment registry

This guide assumes you want to add support for a new simulator or create a significantly different environment structure. If you only need to customize observations, actions, or rewards within existing SUMO or CityFlow environments, refer to sections [7.2](#7.2), [7.3](#7.3), and [7.4](#7.4).

---

## Environment Architecture Overview

Custom environments in DI-smartcross serve as the bridge between traffic simulators and RL algorithms. They follow a modular architecture that separates concerns between environment lifecycle, observation processing, action execution, and reward calculation.

**High-Level Environment Structure**

```mermaid
graph TB
    subgraph CustomEnvironment["Custom Environment Class"]
        Lifecycle["Lifecycle Management<br/>__init__, reset, close"]
        StepExec["Step Execution<br/>step(action)"]
        Spaces["Space Properties<br/>observation_space<br/>action_space<br/>reward_space"]
    end
    
    subgraph Components["Modular Components"]
        ObsRunner["ObsRunner<br/>observation processing"]
        ActionRunner["ActionRunner<br/>action processing"]
        RewardRunner["RewardRunner<br/>reward calculation"]
    end
    
    subgraph Backend["Simulator Backend"]
        Simulator["SUMO / CityFlow /<br/>Custom Simulator"]
        TrafficLights["Traffic Light Objects<br/>(Crossing or custom)"]
    end
    
    subgraph Interface["DI-engine Interface"]
        BaseEnv["BaseEnv<br/>abstract base class"]
        Registry["ENV_REGISTRY<br/>@ENV_REGISTRY.register"]
    end
    
    CustomEnvironment --> Components
    CustomEnvironment --> Backend
    CustomEnvironment -.implements.-> BaseEnv
    CustomEnvironment -.registers to.-> Registry
    
    ObsRunner --> TrafficLights
    ActionRunner --> TrafficLights
    RewardRunner --> TrafficLights
    
    StepExec --> ObsRunner
    StepExec --> ActionRunner
    StepExec --> RewardRunner
    StepExec --> Simulator
```

Sources: [smartcross/envs/sumo_env.py:22-191](), [smartcross/envs/cityflow_env.py:33-254]()

---

## BaseEnv Interface Requirements

All custom environments must inherit from `ding.envs.BaseEnv` and implement the required interface. The following table summarizes the mandatory methods and properties:

### Required Methods

| Method | Signature | Purpose | Return Type |
|--------|-----------|---------|-------------|
| `__init__` | `__init__(self, cfg: Dict)` | Initialize environment from configuration | `None` |
| `reset` | `reset(self) -> Any` | Reset environment to initial state | Observation |
| `step` | `step(self, action: Any) -> BaseEnvTimestep` | Execute one environment step | `BaseEnvTimestep` |
| `close` | `close(self) -> None` | Clean up resources | `None` |
| `seed` | `seed(self, seed: int, dynamic_seed: bool)` | Set random seed | `None` |
| `__repr__` | `__repr__(self) -> str` | String representation | `str` |

### Required Properties

| Property | Type | Purpose |
|----------|------|---------|
| `observation_space` | `gym.spaces.Space` | Defines observation structure and bounds |
| `action_space` | `gym.spaces.Space` | Defines action structure and bounds |
| `reward_space` | `gym.spaces.Space` | Defines reward structure and bounds |

### BaseEnvTimestep Structure

The `step` method must return a `BaseEnvTimestep` object containing:

```python
BaseEnvTimestep(
    obs,      # Current observation (numpy array)
    reward,   # Reward value (numpy array)
    done,     # Episode termination flag (bool)
    info      # Additional information (dict)
)
```

Sources: [smartcross/envs/sumo_env.py:25-191](), [smartcross/envs/cityflow_env.py:36-254]()

---

## Creating a Custom Environment

### Step 1: Define Environment Class

Create a new class that inherits from `BaseEnv` and registers with `ENV_REGISTRY`:

```python
from ding.envs import BaseEnv, BaseEnvTimestep
from ding.utils import ENV_REGISTRY
import gym
import numpy as np

@ENV_REGISTRY.register('my_custom_env')
class MyCustomEnv(BaseEnv):
    
    def __init__(self, cfg: Dict) -> None:
        self._cfg = cfg
        # Initialize simulator connection
        # Initialize traffic light objects
        # Initialize observation/action/reward runners
        # Define spaces
```

**Key Implementation Patterns from Existing Environments:**

```mermaid
graph LR
    subgraph Init["Initialization Pattern"]
        ParseConfig["1. Parse configuration"]
        ConnectSim["2. Connect to simulator"]
        CreateTL["3. Create traffic light objects"]
        InitRunners["4. Initialize runners"]
        DefineSpaces["5. Define gym spaces"]
        
        ParseConfig --> ConnectSim
        ConnectSim --> CreateTL
        CreateTL --> InitRunners
        InitRunners --> DefineSpaces
    end
```

Sources: [smartcross/envs/sumo_env.py:25-53](), [smartcross/envs/cityflow_env.py:36-118]()

### Step 2: Implement Initialization

The `__init__` method should extract configuration parameters and set up the environment infrastructure:

**Configuration Extraction Pattern (SumoEnv example):**

[smartcross/envs/sumo_env.py:25-42]() demonstrates extracting:
- Simulator configuration file path (`sumocfg_path`)
- GUI mode flag (`gui`)
- Dynamic traffic flow settings (`dynamic_flow`, `flow_range`)
- Traffic light IDs (`tls`)
- Episode parameters (`max_episode_steps`)
- Phase durations (`yellow_duration`, `green_duration`)

**Infrastructure Setup Pattern (SumoEnv example):**

[smartcross/envs/sumo_env.py:38-53]() demonstrates:
1. Launching environment to query simulator structure
2. Creating traffic light management objects (`Crossing`)
3. Initializing runner components for obs/action/reward
4. Closing temporary connection
5. Extracting and storing gym spaces from runners

### Step 3: Implement Reset Method

The `reset` method initializes a new episode and returns the initial observation:

```mermaid
sequenceDiagram
    participant Agent
    participant Env["Custom Environment"]
    participant Sim["Simulator Backend"]
    participant TL["Traffic Lights"]
    participant Runners["Obs/Action/Reward Runners"]
    
    Agent->>Env: reset()
    
    Note over Env: Reset internal state
    Env->>Env: _current_steps = 0<br/>_total_reward = 0<br/>_last_action = None
    
    Env->>Sim: Close existing connection
    Env->>Sim: Launch new simulation
    
    Env->>TL: Create/reset traffic light objects
    Env->>Runners: Reset runner states
    
    Env->>TL: update_timestep()
    Env->>Runners: get() initial observation
    
    Env-->>Agent: Initial observation
```

**Reset Implementation Pattern (SumoEnv):**

[smartcross/envs/sumo_env.py:106-124]() shows:
1. Reset step counter and reward accumulator
2. Clear previous state (traffic lights, vehicle info, runners)
3. Handle dynamic configuration (e.g., traffic flow variations)
4. Close existing simulator connection
5. Launch new simulator instance
6. Create fresh traffic light objects
7. Update initial measurements
8. Return initial observation from runner

Sources: [smartcross/envs/sumo_env.py:106-124](), [smartcross/envs/cityflow_env.py:203-214]()

### Step 4: Implement Step Method

The `step` method executes one environment transition:

**Step Execution Flow**

```mermaid
graph TB
    Input["step(action)"]
    
    ProcessAction["ActionRunner.get(action)<br/>Convert to simulator format"]
    
    Simulate["Execute simulation steps<br/>Yellow phase → Green phase"]
    
    UpdateState["Update traffic light measurements<br/>crossing.update_timestep()"]
    
    GetObs["ObsRunner.get()<br/>Collect observations"]
    
    CalcReward["RewardRunner.get()<br/>Calculate rewards"]
    
    CheckDone["Check termination<br/>steps > max_episode_steps"]
    
    Return["Return BaseEnvTimestep<br/>(obs, reward, done, info)"]
    
    Input --> ProcessAction
    ProcessAction --> Simulate
    Simulate --> UpdateState
    UpdateState --> GetObs
    GetObs --> CalcReward
    CalcReward --> CheckDone
    CheckDone --> Return
```

**Step Implementation Pattern (SumoEnv):**

[smartcross/envs/sumo_env.py:126-140]() demonstrates:
1. Process action through `ActionRunner` to get per-traffic-light actions
2. Execute simulation with `_simulate` method
3. Update all traffic light measurements
4. Collect observations from `ObsRunner`
5. Calculate rewards from `RewardRunner`
6. Accumulate total reward
7. Check episode termination condition
8. Populate info dict (include `final_eval_reward` if done)
9. Convert reward to numpy array
10. Return `BaseEnvTimestep`

Sources: [smartcross/envs/sumo_env.py:126-140](), [smartcross/envs/cityflow_env.py:216-231]()

### Step 5: Implement Simulation Logic

The simulation logic varies by simulator backend. Here are the two main patterns:

**SUMO Pattern (Two-Phase Execution):**

[smartcross/envs/sumo_env.py:81-93]() implements:
1. Set yellow phases for all changed traffic lights
2. Advance simulation by `yellow_duration` steps
3. Set green phases for all traffic lights
4. Advance simulation by `green_duration` steps

**CityFlow Pattern (Selective Phase Changes):**

[smartcross/envs/cityflow_env.py:162-201]() implements:
1. Identify which traffic lights are changing phases
2. For unchanged lights: set green phase, simulate full duration
3. For changed lights:
   - Optional red phase duration
   - Yellow phase transition
   - New green phase
4. Advance simulation by total duration

Sources: [smartcross/envs/sumo_env.py:81-93](), [smartcross/envs/cityflow_env.py:162-201]()

### Step 6: Implement Cleanup Methods

**Close Method:**

[smartcross/envs/sumo_env.py:147-153]() shows proper resource cleanup:
- Check if environment is launched (`_launch_env_flag`)
- Close simulator connection
- Reset launch flag

**Seed Method:**

[smartcross/envs/sumo_env.py:142-145]() demonstrates:
- Store seed and dynamic_seed flag
- Seed numpy random generator
- Optionally seed simulator (CityFlow example: [smartcross/envs/cityflow_env.py:236-239]())

### Step 7: Define Gym Spaces

Spaces define the structure and bounds of observations, actions, and rewards. These are typically derived from runner components:

**Example Space Definitions:**

```python
# From ObsRunner
self._observation_space = self._obs_runner.space

# From ActionRunner  
self._action_space = self._action_runner.space

# Standard reward space (negative rewards)
self._reward_space = gym.spaces.Box(
    low=-float('inf'), 
    high=0, 
    shape=(1,), 
    dtype=np.float32
)
```

**Common Space Types:**

| Space Type | Use Case | Example |
|------------|----------|---------|
| `Box` | Continuous/bounded observations | Lane counts, queue lengths |
| `Discrete` | Single categorical action | Phase selection (single agent) |
| `MultiDiscrete` | Multiple categorical actions | Phase selection (multi-agent) |
| `Dict` | Structured observations | Named observation components |

Sources: [smartcross/envs/sumo_env.py:50-52](), [smartcross/envs/cityflow_env.py:116-118]()

---

## Environment Registration

To make your custom environment discoverable by the training pipeline, register it with `ENV_REGISTRY`:

**Registration Pattern:**

```python
from ding.utils import ENV_REGISTRY

@ENV_REGISTRY.register('my_custom_env')
class MyCustomEnv(BaseEnv):
    # Implementation
```

**Registration Requirements:**

1. Use `@ENV_REGISTRY.register(name)` decorator
2. Choose a unique environment name (string identifier)
3. Place registration before class definition
4. The name is used in configuration files to select the environment

**Conditional Registration Based on Simulator Availability:**

[smartcross/envs/__init__.py:1-6]() shows conditional imports:

```python
if 'sumo' in smartcross.SIMULATORS:
    from .sumo_env import SumoEnv
if 'cityflow' in smartcross.SIMULATORS:
    from .cityflow_env import CityflowEnv
```

The `SIMULATORS` list is defined in [smartcross/__init__.py:10]() and can be extended for custom simulators.

Sources: [smartcross/envs/sumo_env.py:22](), [smartcross/envs/cityflow_env.py:33](), [smartcross/envs/__init__.py:1-6]()

---

## Integration Patterns

### Traffic Light Management

Both existing environments use the `Crossing` class to manage individual traffic light state and measurements. For custom environments, you can:

**Option 1: Use Existing Crossing Class**

If using SUMO, leverage the existing `Crossing` implementation:

[smartcross/envs/sumo_env.py:44-45]() creates Crossing objects:
```python
for tl in self._cfg.tls:
    self._crosses[tl] = Crossing(tl, self)
```

The `Crossing` class [smartcross/envs/crossing.py:8-159]() provides:
- Phase state tracking
- Lane vehicle information
- Measurement methods (queue length, wait time, delay, pressure)
- Phase control via TraCI

**Option 2: Create Custom Traffic Light Manager**

For non-SUMO simulators, implement a custom traffic light manager:

[smartcross/envs/cityflow_env.py:49-88]() parses configuration to extract:
- Incoming/outgoing roads per crossing
- Available phases (green, yellow, red)
- Lane information

The CityFlow environment doesn't use `Crossing` objects; instead, it maintains:
- `_crossing_in_roads`: Dict mapping crossing IDs to incoming roads
- `_crossing_out_roads`: Dict mapping crossing IDs to outgoing roads
- `_crossing_phases`: Dict mapping crossing IDs to phase definitions
- `_current_phases`: Dict tracking current phase per crossing

### Component Runners

Custom environments should use runner components for modularity:

**Runner Integration Pattern:**

```mermaid
graph TB
    EnvInit["Environment __init__"]
    
    CreateObs["self._obs_runner =<br/>CustomObsRunner(self, cfg.obs)"]
    CreateAction["self._action_runner =<br/>CustomActionRunner(self, cfg.action)"]
    CreateReward["self._reward_runner =<br/>CustomRewardRunner(self, cfg.reward)"]
    
    ExtractSpaces["self._observation_space = self._obs_runner.space<br/>self._action_space = self._action_runner.space"]
    
    EnvInit --> CreateObs
    EnvInit --> CreateAction
    EnvInit --> CreateReward
    CreateObs --> ExtractSpaces
    CreateAction --> ExtractSpaces
```

**Runner Usage in Step Method:**

```python
def step(self, action):
    # Process action
    action_per_tl = self._action_runner.get(action)
    
    # Execute simulation
    self._simulate(action_per_tl)
    
    # Collect observation
    obs = self._obs_runner.get()
    
    # Calculate reward
    reward = self._reward_runner.get()
    
    return BaseEnvTimestep(obs, reward, done, info)
```

For information about creating custom runner implementations, see [7.2](#7.2), [7.3](#7.3), and [7.4](#7.4).

Sources: [smartcross/envs/sumo_env.py:46-48](), [smartcross/envs/sumo_env.py:127-132]()

### Simulator Connection Management

**SUMO Connection Pattern:**

[smartcross/envs/sumo_env.py:54-79]() demonstrates:
1. Check for `SUMO_HOME` environment variable
2. Determine binary (sumo vs sumo-gui) based on configuration
3. Build command line arguments from configuration
4. Launch with unique label for parallel environments
5. Use `traci` module for all simulator interactions

**CityFlow Connection Pattern:**

[smartcross/envs/cityflow_env.py:44]() shows simpler initialization:
```python
self._eng = cityflow.Engine(self._config_path)
```

CityFlow uses a single engine object with direct method calls (no separate connection management).

### Dynamic Configuration

**Dynamic Traffic Flow (SUMO example):**

[smartcross/envs/sumo_env.py:30-32]() enables dynamic traffic patterns:
```python
if self._dynamic_flow:
    self._flow_range = cfg.flow_range
```

[smartcross/envs/sumo_env.py:95-104]() implements flow variation:
1. Select random flow level from configured range
2. Locate corresponding route file
3. Update simulator configuration
4. Applied on each reset

This pattern allows training across varied traffic conditions without creating separate environments.

Sources: [smartcross/envs/sumo_env.py:30-32](), [smartcross/envs/sumo_env.py:95-104]()

---

## Configuration Setup

Custom environments require configuration dictionaries that specify all environment parameters. Configuration is typically loaded from YAML files and passed to the environment constructor.

### Required Configuration Fields

**Core Environment Configuration:**

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `env_id` | str | Environment registry name | `'my_custom_env'` |
| `max_episode_steps` | int | Maximum steps per episode | `3600` |
| `gui` | bool | Enable visualization (if supported) | `False` |

**Simulator-Specific Configuration:**

For SUMO environments:
- `sumocfg_path`: Path to SUMO configuration file
- `tls`: List of traffic light IDs to control
- `yellow_duration`: Yellow phase duration (seconds)
- `green_duration`: Green phase duration (seconds)
- `dynamic_flow`: Enable dynamic traffic flow
- `flow_range`: Range of flow levels (if dynamic)

For CityFlow environments:
- `config_path`: Path to CityFlow configuration file
- `obs_type`: List of observation types
- `max_episode_duration`: Maximum episode duration
- `from_discrete`: Convert from discrete action space

**Component Configuration:**

Each environment should include nested configurations for runners:

```python
cfg = {
    'env_id': 'my_custom_env',
    'max_episode_steps': 3600,
    'obs': {
        'type': 'custom_obs_type',
        # Observation-specific parameters
    },
    'action': {
        'type': 'custom_action_type',
        # Action-specific parameters
    },
    'reward': {
        'type': 'custom_reward_type',
        # Reward-specific parameters
    }
}
```

### Configuration Access Pattern

[smartcross/envs/sumo_env.py:25-36]() demonstrates accessing configuration:

```python
def __init__(self, cfg: Dict) -> None:
    self._cfg = cfg
    self._sumocfg_path = os.path.dirname(__file__) + '/' + cfg.sumocfg_path
    self._gui = cfg.get('gui', False)  # Default to False
    self._dynamic_flow = cfg.get('dynamic_flow', False)
    if self._dynamic_flow:
        self._flow_range = cfg.flow_range
    self._tls = cfg.tls
    self._max_episode_steps = cfg.max_episode_steps
```

Use `cfg.get(key, default)` for optional parameters and direct access `cfg.key` for required parameters.

Sources: [smartcross/envs/sumo_env.py:25-36](), [smartcross/envs/cityflow_env.py:36-46]()

---

## Complete Custom Environment Template

Here is a minimal template that implements all required methods and properties:

```python
from typing import Dict, Any
import gym
import numpy as np
from ding.envs import BaseEnv, BaseEnvTimestep
from ding.utils import ENV_REGISTRY
from ding.torch_utils import to_ndarray

@ENV_REGISTRY.register('my_custom_env')
class MyCustomEnv(BaseEnv):
    
    def __init__(self, cfg: Dict) -> None:
        """Initialize environment from configuration"""
        self._cfg = cfg
        self._max_episode_steps = cfg.max_episode_steps
        
        # Initialize simulator connection
        # self._simulator = ...
        
        # Create traffic light management objects
        # self._traffic_lights = {...}
        
        # Initialize component runners
        # self._obs_runner = CustomObsRunner(self, cfg.obs)
        # self._action_runner = CustomActionRunner(self, cfg.action)
        # self._reward_runner = CustomRewardRunner(self, cfg.reward)
        
        # Define gym spaces
        self._observation_space = gym.spaces.Box(
            low=0, high=100, shape=(obs_dim,), dtype=np.float32
        )
        self._action_space = gym.spaces.Discrete(num_actions)
        self._reward_space = gym.spaces.Box(
            low=-float('inf'), high=0, shape=(1,), dtype=np.float32
        )
    
    def reset(self) -> Any:
        """Reset environment to initial state"""
        self._current_steps = 0
        self._total_reward = 0
        
        # Reset simulator
        # self._simulator.reset()
        
        # Reset traffic lights
        # for tl in self._traffic_lights.values():
        #     tl.reset()
        
        # Reset runners
        # self._obs_runner.reset()
        # self._action_runner.reset()
        # self._reward_runner.reset()
        
        # Get initial observation
        # obs = self._obs_runner.get()
        obs = np.zeros(self._observation_space.shape, dtype=np.float32)
        return obs
    
    def step(self, action: Any) -> BaseEnvTimestep:
        """Execute one environment step"""
        # Process action
        # processed_action = self._action_runner.get(action)
        
        # Execute simulation
        # self._simulate(processed_action)
        self._current_steps += 1
        
        # Update traffic light measurements
        # for tl in self._traffic_lights.values():
        #     tl.update()
        
        # Collect observation
        # obs = self._obs_runner.get()
        obs = np.zeros(self._observation_space.shape, dtype=np.float32)
        
        # Calculate reward
        # reward = self._reward_runner.get()
        reward = to_ndarray([0.0], dtype=np.float32)
        self._total_reward += reward
        
        # Check termination
        done = self._current_steps >= self._max_episode_steps
        
        # Populate info
        info = {}
        if done:
            info['final_eval_reward'] = self._total_reward
            self.close()
        
        return BaseEnvTimestep(obs, reward, done, info)
    
    def close(self) -> None:
        """Clean up resources"""
        # Close simulator connection
        # if self._simulator is not None:
        #     self._simulator.close()
        pass
    
    def seed(self, seed: int, dynamic_seed: bool = True) -> None:
        """Set random seed"""
        self._seed = seed
        self._dynamic_seed = dynamic_seed
        np.random.seed(self._seed)
        # self._simulator.set_seed(seed)
    
    def __repr__(self) -> str:
        """String representation"""
        return "MyCustomEnv"
    
    @property
    def observation_space(self) -> gym.spaces.Space:
        return self._observation_space
    
    @property
    def action_space(self) -> gym.spaces.Space:
        return self._action_space
    
    @property
    def reward_space(self) -> gym.spaces.Space:
        return self._reward_space
```

This template can be extended with simulator-specific logic, custom traffic light management, and component runners as needed.

Sources: [smartcross/envs/sumo_env.py:22-191](), [smartcross/envs/cityflow_env.py:33-254]()

---

# Page: Custom Observations

# Custom Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/obs/__init__.py](smartcross/envs/obs/__init__.py)
- [smartcross/envs/obs/sumo_obs.py](smartcross/envs/obs/sumo_obs.py)
- [smartcross/envs/obs/sumo_obs_runner.py](smartcross/envs/obs/sumo_obs_runner.py)

</details>



This page provides a comprehensive guide to implementing custom observation types and processing logic in DI-smartcross. Custom observations allow you to define what information from the traffic simulation is provided to RL agents for decision-making.

For information about customizing environment lifecycle and simulator integration, see [Custom Environments](#7.1). For reward customization, see [Custom Rewards](#7.4). For general observation system documentation, see [Observation System](#2.4).

## Purpose and Scope

This guide covers:
- The observation system architecture and key classes
- Built-in observation types and their configuration
- Step-by-step instructions for implementing custom observation types
- Data flow from traffic lights through the observation pipeline
- Handling centralized vs. decentralized observation modes

## Observation System Architecture

The observation system uses a two-component design pattern that separates lifecycle management from feature extraction logic:

```mermaid
graph TB
    subgraph "Observation System Components"
        SumoObsRunner["SumoObsRunner<br/>(EnvElementRunner)"]
        SumoObs["SumoObs<br/>(EnvElement)"]
    end
    
    subgraph "Environment Core"
        SumoEnv["SumoEnv"]
        Crosses["crosses: Dict[int, Crossing]"]
    end
    
    subgraph "Configuration"
        ObsConfig["obs_type: List[str]<br/>use_centralized_obs: bool<br/>padding: bool<br/>lane_grid_num: int<br/>queue_len_ratio: float"]
    end
    
    subgraph "Gym Interface"
        ObsSpace["observation_space<br/>(gym.Space)"]
    end
    
    SumoEnv -->|"creates"| SumoObsRunner
    SumoObsRunner -->|"instantiates"| SumoObs
    ObsConfig -->|"configures"| SumoObs
    SumoObs -->|"queries"| Crosses
    SumoObs -->|"defines"| ObsSpace
    SumoObsRunner -->|"exposes"| ObsSpace
    
    SumoObsRunner -->|"get()"| SumoObs
    SumoObs -->|"_to_agent_processor()"| Formatted["Formatted Observation"]
    SumoObs -->|"_get_tls_feature(tl_id)"| Crosses
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:14-131](), [smartcross/envs/obs/sumo_obs_runner.py:10-51]()

### Core Components

| Component | File | Role | Key Methods |
|-----------|------|------|-------------|
| `SumoObs` | [smartcross/envs/obs/sumo_obs.py:14]() | Core observation logic - feature extraction and space definition | `_init()`, `_get_tls_feature()`, `_to_agent_processor()` |
| `SumoObsRunner` | [smartcross/envs/obs/sumo_obs_runner.py:10]() | Lifecycle management - wraps SumoObs and provides runner interface | `_init()`, `get()`, `reset()` |

**`SumoObs` (EnvElement)** [smartcross/envs/obs/sumo_obs.py:14-131]():
- Defines what observation types are available (`ALL_OBS_TPYE`)
- Computes observation space based on configuration
- Extracts features from `Crossing` objects
- Formats observations for centralized or decentralized modes

**`SumoObsRunner` (EnvElementRunner)** [smartcross/envs/obs/sumo_obs_runner.py:10-51]():
- Manages observation state across episodes
- Provides the `get()` interface for retrieving current observations
- Exposes `observation_space` property to the environment

**Sources:** [smartcross/envs/obs/sumo_obs.py:1-149](), [smartcross/envs/obs/sumo_obs_runner.py:1-52]()

## Built-in Observation Types

DI-smartcross provides four built-in observation types that can be combined in any configuration:

```mermaid
graph LR
    subgraph "ALL_OBS_TPYE"
        Phase["'phase'"]
        LanePosVec["'lane_pos_vec'"]
        TrafficVolumn["'traffic_volumn'"]
        QueueLen["'queue_len'"]
    end
    
    subgraph "Crossing Methods"
        GetPhase["get_onehot_phase()"]
        GetLaneVec["get_lane_vehicle_pos_vector()"]
        GetVolumn["get_lane_traffic_volumn()"]
        GetQueue["get_lane_queue_len()"]
    end
    
    subgraph "Output Shape Per Traffic Light"
        PhaseShape["cross.phase_num"]
        LaneVecShape["cross.lane_num × lane_grid_num"]
        VolumnShape["cross.lane_num"]
        QueueShape["cross.lane_num"]
    end
    
    Phase -->|"calls"| GetPhase
    LanePosVec -->|"calls"| GetLaneVec
    TrafficVolumn -->|"calls"| GetVolumn
    QueueLen -->|"calls"| GetQueue
    
    GetPhase -->|"returns"| PhaseShape
    GetLaneVec -->|"returns"| LaneVecShape
    GetVolumn -->|"returns"| VolumnShape
    GetQueue -->|"returns"| QueueShape
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:11](), [smartcross/envs/obs/sumo_obs.py:83-96]()

### Observation Type Details

| Type | Description | Configuration Parameters | Output Shape | Source Method |
|------|-------------|-------------------------|--------------|---------------|
| `phase` | One-hot encoding of current traffic light phase | None | `cross.phase_num` | `cross.get_onehot_phase()` [sumo_obs.py:87]() |
| `lane_pos_vec` | Discretized vehicle positions on each incoming lane | `lane_grid_num` (int) | `cross.lane_num × lane_grid_num` | `cross.get_lane_vehicle_pos_vector()` [sumo_obs.py:89-91]() |
| `traffic_volumn` | Number of vehicles on each incoming lane | None | `cross.lane_num` | `cross.get_lane_traffic_volumn()` [sumo_obs.py:93]() |
| `queue_len` | Queue length on each incoming lane | `queue_len_ratio` (float) | `cross.lane_num` | `cross.get_lane_queue_len()` [sumo_obs.py:95]() |

**Sources:** [smartcross/envs/obs/sumo_obs.py:38-47](), [smartcross/envs/obs/sumo_obs.py:86-95]()

### Observation Type Validation

The observation system validates configured types at initialization:

```python
# From sumo_obs.py:11
ALL_OBS_TPYE = set(['phase', 'lane_pos_vec', 'traffic_volumn', 'queue_len'])

# From sumo_obs.py:29-30
self._obs_type = self._cfg.obs_type
assert set(self._obs_type).issubset(ALL_OBS_TPYE)
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:11](), [smartcross/envs/obs/sumo_obs.py:29-30]()

## Observation Configuration

Observations are configured through the environment configuration dictionary passed to `SumoObs._init()`:

### Configuration Parameters

| Parameter | Type | Description | Default | Used By |
|-----------|------|-------------|---------|---------|
| `obs_type` | `List[str]` | List of observation types to include | Required | All types |
| `use_centralized_obs` | `bool` | Whether to use centralized observation mode | Required | Formatting |
| `padding` | `bool` | Whether to pad observations to max shape in multi-agent mode | Required | Multi-agent |
| `lane_grid_num` | `int` | Number of grid cells for discretizing lane positions | Required if `'lane_pos_vec'` in `obs_type` | `lane_pos_vec` |
| `queue_len_ratio` | `float` | Speed threshold ratio for determining queued vehicles | Required if `'queue_len'` in `obs_type` | `queue_len` |

**Sources:** [smartcross/envs/obs/sumo_obs.py:25-46]()

### Centralized vs. Decentralized Observations

The observation format depends on the `use_centralized_obs` configuration:

**Centralized Mode** [sumo_obs.py:55-57]():
- Single flat observation vector containing all traffic light features concatenated
- Space: `gym.spaces.Box(low=0, high=1, shape=(total_shape,), dtype=np.float32)`
- Use case: Single-agent controlling all traffic lights

**Decentralized Mode** [sumo_obs.py:59-76]():
- Dictionary observation with separate agent states and global state
- Space: `gym.spaces.Dict` with keys:
  - `agent_state`: Per-agent observations (padded or max-sized)
  - `global_state`: Concatenated features from all agents (repeated for each agent)
  - `action_mask`: Action availability mask
- Use case: Multi-agent with independent policies

**Sources:** [smartcross/envs/obs/sumo_obs.py:55-76](), [smartcross/envs/obs/sumo_obs.py:98-120]()

## Implementing Custom Observations

Follow these steps to add a new observation type to the system:

### Step 1: Add Observation Type to Registry

Extend the `ALL_OBS_TPYE` set with your new observation type name:

```python
# In smartcross/envs/obs/sumo_obs.py
ALL_OBS_TPYE = set(['phase', 'lane_pos_vec', 'traffic_volumn', 'queue_len', 'your_new_type'])
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:11]()

### Step 2: Add Shape Computation in `_init()`

Add shape computation logic in the `_init()` method where observation shapes are calculated:

```python
# In SumoObs._init(), add to the loop at lines 36-48
for tl, cross in self._core.crosses.items():
    tl_obs_shape_map = {}
    # ... existing types ...
    
    if 'your_new_type' in self._obs_type:
        # Load any required configuration parameters
        self._your_param = self._cfg.your_param
        # Compute the shape for this observation type
        tl_obs_shape_map['your_new_type'] = compute_your_shape(cross)
    
    obs_shape.append(sum(tl_obs_shape_map.values()))
```

The shape computation must account for each traffic light potentially having different dimensions (e.g., different numbers of lanes or phases).

**Sources:** [smartcross/envs/obs/sumo_obs.py:34-53]()

### Step 3: Implement Feature Extraction in `_get_tls_feature()`

Add feature extraction logic for your observation type:

```python
# In SumoObs._get_tls_feature(), add to lines 83-96
def _get_tls_feature(self, tl_id: int) -> Dict:
    cross = self._core.crosses[tl_id]
    tl_obs = {}
    # ... existing types ...
    
    if 'your_new_type' in self._obs_type:
        # Extract features from the Crossing object
        tl_obs['your_new_type'] = extract_your_features(cross, self._your_param)
    
    return tl_obs
```

The method should return a dictionary mapping observation type names to lists or arrays of feature values.

**Sources:** [smartcross/envs/obs/sumo_obs.py:83-96]()

### Step 4: (Optional) Add Helper Methods to Crossing Class

If your observation requires new data from the traffic simulator, add helper methods to the `Crossing` class:

```python
# In smartcross/envs/sumo_env.py or similar
class Crossing:
    # ... existing methods ...
    
    def get_your_custom_metric(self, param):
        """
        Extract custom metric from traffic light state.
        """
        # Query SUMO via TraCI
        # Process and return data
        return your_metric_data
```

Reference the existing `Crossing` methods like `get_onehot_phase()`, `get_lane_vehicle_pos_vector()`, `get_lane_traffic_volumn()`, and `get_lane_queue_len()` for examples.

**Sources:** [smartcross/envs/obs/sumo_obs.py:87-95]()

### Step 5: Update Configuration Documentation

Document your new observation type in the environment configuration files and documentation, including:
- Required configuration parameters
- Expected output shape
- Valid value ranges
- Example usage

## Data Flow and Processing

The following diagram illustrates how observations flow from the simulator through the observation system to the RL agent:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Runner as "SumoObsRunner"
    participant Core as "SumoObs"
    participant Crosses as "crosses: Dict[int, Crossing]"
    participant SUMO as "SUMO Simulator"
    
    Note over Agent,SUMO: Environment Step/Reset
    
    Agent->>Runner: get()
    Runner->>Core: _to_agent_processor()
    
    loop For each traffic light
        Core->>Core: _get_tls_feature(tl_id)
        Core->>Crosses: Get Crossing object for tl_id
        
        alt 'phase' in obs_type
            Core->>Crosses: cross.get_onehot_phase()
            Crosses->>SUMO: Query current phase via TraCI
            SUMO-->>Crosses: Phase data
            Crosses-->>Core: One-hot phase vector
        end
        
        alt 'lane_pos_vec' in obs_type
            Core->>Crosses: cross.get_lane_vehicle_pos_vector(grid_num)
            Crosses->>SUMO: Query vehicle positions via TraCI
            SUMO-->>Crosses: Vehicle positions
            Crosses-->>Core: Discretized position vectors
        end
        
        alt 'traffic_volumn' in obs_type
            Core->>Crosses: cross.get_lane_traffic_volumn()
            Crosses->>SUMO: Query vehicle counts via TraCI
            SUMO-->>Crosses: Vehicle counts
            Crosses-->>Core: Lane volume array
        end
        
        alt 'queue_len' in obs_type
            Core->>Crosses: cross.get_lane_queue_len(ratio)
            Crosses->>SUMO: Query vehicle speeds via TraCI
            SUMO-->>Crosses: Speed data
            Crosses-->>Core: Queue length array
        end
    end
    
    Core->>Core: Format observations
    
    alt use_centralized_obs == True
        Core->>Core: squeeze_obs(obs)
        Core-->>Runner: Flat observation vector
    else use_centralized_obs == False
        Core->>Core: Build agent_state, global_state, action_mask
        Core-->>Runner: Dict with agent/global states
    end
    
    Runner->>Runner: to_ndarray(obs, dtype=float32)
    Runner-->>Agent: Formatted observation
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:83-120](), [smartcross/envs/obs/sumo_obs_runner.py:30-39]()

### Processing Steps

1. **Feature Extraction** [sumo_obs.py:83-96](): For each traffic light, `_get_tls_feature()` queries the corresponding `Crossing` object to extract features for each configured observation type.

2. **Data Collection** [sumo_obs.py:98-104](): Features from all traffic lights are collected into a dictionary structure `{tl_id: {obs_type: values}}`.

3. **Observation Formatting** [sumo_obs.py:104-120]():
   - **Centralized**: All features concatenated into a single flat vector via `squeeze_obs()` utility
   - **Decentralized**: Features formatted into multi-agent structure with:
     - Individual agent observations (with optional padding)
     - Global state (repeated for each agent)
     - Action masks

4. **Type Conversion** [sumo_obs_runner.py:38-39](): The `SumoObsRunner` converts the observation to `np.float32` ndarray format via `to_ndarray()`.

**Sources:** [smartcross/envs/obs/sumo_obs.py:98-120](), [smartcross/envs/obs/sumo_obs_runner.py:30-39]()

## Observation Space Definition

The observation space is computed dynamically based on configuration and traffic light topology:

```mermaid
graph TB
    Config["Configuration<br/>obs_type, use_centralized_obs, padding"]
    Topology["Traffic Light Topology<br/>crosses: Dict[int, Crossing]"]
    
    Config --> ShapeCalc["Shape Calculation"]
    Topology --> ShapeCalc
    
    ShapeCalc --> CentralizedCheck{"use_centralized_obs?"}
    
    CentralizedCheck -->|"True"| CentralizedSpace["gym.spaces.Box<br/>shape=(sum_of_all_features,)"]
    CentralizedCheck -->|"False"| PaddingCheck{"padding?"}
    
    PaddingCheck -->|"True"| PaddedSpace["gym.spaces.Dict<br/>agent_state: max feature shape<br/>global_state: sum of all features"]
    PaddingCheck -->|"False"| MaxSpace["gym.spaces.Dict<br/>agent_state: max obs_shape<br/>global_state: sum of all features"]
    
    subgraph "Shape per Traffic Light"
        Phase["phase_num"]
        LaneVec["lane_num × grid_num"]
        Volume["lane_num"]
        Queue["lane_num"]
    end
    
    Phase --> ShapeCalc
    LaneVec --> ShapeCalc
    Volume --> ShapeCalc
    Queue --> ShapeCalc
```

**Sources:** [smartcross/envs/obs/sumo_obs.py:34-76]()

### Space Computation Details

**Centralized Space** [sumo_obs.py:55-57]():
```python
self._shape = sum(obs_shape)  # Sum across all traffic lights
self._space = gym.spaces.Box(low=0, high=1, shape=(self._shape,), dtype=np.float32)
```

**Decentralized Space with Padding** [sumo_obs.py:59-62]():
```python
global_state_shape = sum(obs_shape)  # All features concatenated
agent_state_shape = sum(self._tl_feature_shape.values())  # Max feature counts across traffic lights
```

**Decentralized Space without Padding** [sumo_obs.py:63-64]():
```python
agent_state_shape = max(obs_shape)  # Max total observation size
```

The `max_dict()` utility function [sumo_obs.py:133-141]() computes the maximum dimension for each feature type across all traffic lights, enabling proper padding in heterogeneous traffic networks.

**Sources:** [smartcross/envs/obs/sumo_obs.py:55-76](), [smartcross/envs/obs/sumo_obs.py:133-141]()

## Helper Utilities

### Observation Padding

When `padding=True` in decentralized mode, observations are padded to a consistent shape using `padding_obs_by_fearure()`:

```python
# From sumo_obs.py:144-148
def padding_obs_by_fearure(tl_obs: Dict, tl_feature_shape: Dict) -> Dict:
    for feature in tl_obs:
        if len(tl_obs[feature]) < tl_feature_shape[feature]:
            tl_obs[feature] += [0] * (tl_feature_shape[feature] - len(tl_obs[feature]))
    return tl_obs
```

This ensures all agent observations have the same shape even when traffic lights have different numbers of lanes or phases.

**Sources:** [smartcross/envs/obs/sumo_obs.py:144-148]()

### Observation Squeezing

The `squeeze_obs()` utility (imported from `smartcross.utils.env_utils`) flattens nested observation dictionaries into a single list for centralized mode.

**Sources:** [smartcross/envs/obs/sumo_obs.py:9](), [smartcross/envs/obs/sumo_obs.py:104]()

## Example: Complete Custom Observation

Here's a conceptual example of adding a custom "average_speed" observation:

**Step 1 - Register Type:**
```python
ALL_OBS_TPYE = set(['phase', 'lane_pos_vec', 'traffic_volumn', 'queue_len', 'average_speed'])
```

**Step 2 - Add Shape:**
```python
if 'average_speed' in self._obs_type:
    # One average speed value per incoming lane
    tl_obs_shape_map['average_speed'] = cross.lane_num
```

**Step 3 - Extract Features:**
```python
if 'average_speed' in self._obs_type:
    tl_obs['average_speed'] = list(cross.get_lane_average_speed().values())
```

**Step 4 - Add Crossing Method:**
```python
# In Crossing class
def get_lane_average_speed(self):
    """Calculate average speed for each incoming lane."""
    speeds = {}
    for lane_id in self.lanes_in:
        vehicle_ids = traci.lane.getLastStepVehicleIDs(lane_id)
        if vehicle_ids:
            avg_speed = np.mean([traci.vehicle.getSpeed(v) for v in vehicle_ids])
        else:
            avg_speed = 0.0
        speeds[lane_id] = avg_speed / traci.lane.getMaxSpeed(lane_id)  # Normalize
    return speeds
```

This pattern can be applied to add any custom observation derived from the SUMO simulator state.

## Module Exports

The observation system exports the following classes:

```python
# From smartcross/envs/obs/__init__.py
from .sumo_obs import SumoObs
from .sumo_obs_runner import SumoObsRunner
```

These are the primary interfaces for integrating custom observations into the environment system.

**Sources:** [smartcross/envs/obs/__init__.py:1-3]()

---

# Page: Custom Actions

# Custom Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/action/__init__.py](smartcross/envs/action/__init__.py)
- [smartcross/envs/action/sumo_action.py](smartcross/envs/action/sumo_action.py)
- [smartcross/envs/action/sumo_action_runner.py](smartcross/envs/action/sumo_action_runner.py)

</details>



This guide explains how to implement custom action spaces and action processing logic in DI-smartcross. Actions define how RL agents control traffic signals, translating agent outputs into simulator commands.

**Scope**: This document covers the action system architecture, the default implementation for traffic signal phase control, and how to create custom action types. For information about other environment customizations, see [Custom Environments](#7.1), [Custom Observations](#7.2), and [Custom Rewards](#7.4).

## Purpose and Use Cases

Custom action implementations allow you to:

- Define new action spaces beyond phase selection (e.g., timing duration control, partial phase activation)
- Implement domain-specific action constraints or preprocessing
- Support different action encodings (discrete, multi-discrete, continuous)
- Add custom yellow phase transition logic
- Integrate with specialized traffic control strategies

The default implementation provides a multi-discrete action space for phase selection with automatic yellow phase transitions. Custom implementations extend or replace this functionality.

**Sources**: [smartcross/envs/action/sumo_action.py:1-73]()

## Action System Architecture

The action system follows a two-layer architecture separating core logic from lifecycle management:

### Component Relationships

```mermaid
graph TB
    Agent["RL Agent/Policy"]
    Env["Environment<br/>(SumoEnv/CityflowEnv)"]
    ActionRunner["ActionRunner<br/>(SumoActionRunner)"]
    ActionCore["ActionCore<br/>(SumoAction)"]
    Crossing["Crossing Objects<br/>(Traffic Lights)"]
    Simulator["SUMO/CityFlow<br/>Simulator"]
    
    Agent -->|"raw action"| Env
    Env -->|"delegates to"| ActionRunner
    ActionRunner -->|"maintains last_action<br/>state"| ActionRunner
    ActionRunner -->|"calls"| ActionCore
    ActionCore -->|"_from_agent_processor()"| ActionCore
    ActionCore -->|"queries phase info"| Crossing
    ActionCore -->|"returns processed<br/>action dict"| ActionRunner
    ActionRunner -->|"processed action"| Env
    Env -->|"sets yellow phases"| Simulator
    Env -->|"sets green phases"| Simulator
```

**Sources**: [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41]()

### Separation of Concerns

| Component | Responsibility | State Management |
|-----------|---------------|------------------|
| `SumoAction` | Define action space, implement processing logic | Stateless |
| `SumoActionRunner` | Manage action lifecycle, track previous actions | Stateful |
| Environment | Execute actions in simulator, coordinate timing | Manages simulator |
| Crossing | Provide phase metadata (indices, yellow phases) | Traffic light state |

**Sources**: [smartcross/envs/action/sumo_action.py:10-73](), [smartcross/envs/action/sumo_action_runner.py:11-41]()

## Default Action Implementation

### SumoAction Core Class

The `SumoAction` class extends `EnvElement` and implements the core action logic:

```mermaid
graph TB
    subgraph "SumoAction Class"
        Init["_init(env, cfg)"]
        Processor["_from_agent_processor(data)"]
        Space["space property"]
        Details["_details()"]
    end
    
    subgraph "Initialization"
        ParseCfg["Parse action_type<br/>and use_multi_discrete"]
        BuildShape["Build action_shape<br/>from Crossing.phase_num"]
        CreateSpace["Create gym.spaces.MultiDiscrete"]
    end
    
    subgraph "Processing"
        CheckTransition["Check if action != last_action"]
        GetYellow["Get yellow_phase_index<br/>from Crossing"]
        GetGreen["Get green_phase_index<br/>from Crossing"]
        ReturnDict["Return {'yellow': ..., 'green': ...}"]
    end
    
    Init --> ParseCfg
    ParseCfg --> BuildShape
    BuildShape --> CreateSpace
    
    Processor --> CheckTransition
    CheckTransition -->|"different"| GetYellow
    CheckTransition -->|"same"| GetGreen
    GetYellow --> GetGreen
    GetGreen --> ReturnDict
```

**Sources**: [smartcross/envs/action/sumo_action.py:10-73]()

### Key Methods and Properties

#### `_init(env, cfg)`

Initializes the action space based on configuration:

```python
# From smartcross/envs/action/sumo_action.py:20-49
- Validates action_type in ALL_ACTION_TYPE (currently only 'change' supported)
- Retrieves phase_num from each Crossing object
- Creates gym.spaces.MultiDiscrete with shape [phase_num_1, phase_num_2, ...]
- Stores use_multi_discrete flag (naive discrete not yet implemented)
```

**Configuration Parameters**:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `action_type` | str | Type of action ('change' for phase selection) | `"change"` |
| `use_multi_discrete` | bool | Use MultiDiscrete space (True) vs Discrete (False) | `true` |

**Sources**: [smartcross/envs/action/sumo_action.py:20-49]()

#### `_from_agent_processor(data)`

Converts agent actions to simulator commands with yellow phase handling:

```mermaid
sequenceDiagram
    participant Runner as ActionRunner
    participant Core as SumoAction
    participant Cross as Crossing
    
    Runner->>Core: _from_agent_processor(data)
    
    loop For each traffic light
        Core->>Core: Extract action and last_action
        
        alt action != last_action
            Core->>Cross: get_yellow_phase_index(last_action)
            Cross-->>Core: yellow_phase_index
        else action == last_action
            Core->>Core: yellow_phase = None
        end
        
        Core->>Cross: get_green_phase_index(action)
        Cross-->>Core: green_phase_index
        
        Core->>Core: Store {'yellow': ..., 'green': ...}
    end
    
    Core-->>Runner: Processed action dict
```

**Sources**: [smartcross/envs/action/sumo_action.py:51-64]()

### SumoActionRunner Lifecycle Manager

The `SumoActionRunner` class extends `EnvElementRunner` and manages stateful action processing:

```mermaid
graph LR
    subgraph "SumoActionRunner Methods"
        Init["_init(engine, cfg)"]
        Get["get(raw_action)"]
        Reset["reset()"]
        SpaceProp["space property"]
    end
    
    subgraph "State Management"
        LastAction["_last_action<br/>(list or None)"]
    end
    
    Init -->|"initializes"| LastAction
    Get -->|"reads/writes"| LastAction
    Reset -->|"clears"| LastAction
    
    Init -.creates.-> CoreInstance["_core: SumoAction"]
    Get -.calls.-> CoreProcessor["_core._from_agent_processor()"]
```

**Sources**: [smartcross/envs/action/sumo_action_runner.py:11-41]()

#### State Tracking

The runner maintains `_last_action` to enable yellow phase detection:

```python
# From smartcross/envs/action/sumo_action_runner.py:25-33
def get(self, raw_action):
    raw_action = np.squeeze(raw_action)
    if self._last_action is None:
        self._last_action = [None for _ in range(len(raw_action))]
    data = {}
    for tl, act, last_act in zip(self._engine.crosses.keys(), raw_action, self._last_action):
        data[tl] = {'action': act, 'last_action': last_act}
    action = self._core._from_agent_processor(data)
    return action
```

**Note**: The runner updates `_last_action` implicitly during processing. The environment is responsible for updating it after successful action execution.

**Sources**: [smartcross/envs/action/sumo_action_runner.py:25-36]()

## Creating Custom Action Types

To implement a custom action type, you need to create two classes following the established pattern.

### Step 1: Define Custom Action Core

Create a new class extending `EnvElement`:

```mermaid
graph TB
    EnvElement["EnvElement<br/>(from ding.envs.common)"]
    CustomAction["CustomActionCore<br/>(your implementation)"]
    
    EnvElement -->|"extends"| CustomAction
    
    subgraph "Required Methods"
        InitMethod["_init(env, cfg)"]
        ProcessorMethod["_from_agent_processor(data)"]
        SpaceProperty["space property"]
    end
    
    subgraph "Required State"
        Name["_name: str"]
        Space["_space: gym.Space"]
        Shape["_shape: int or tuple"]
        Value["_value: dict"]
    end
    
    CustomAction --> InitMethod
    CustomAction --> ProcessorMethod
    CustomAction --> SpaceProperty
    CustomAction --> Name
    CustomAction --> Space
    CustomAction --> Shape
    CustomAction --> Value
```

**Example Implementation Pattern**:

| Method/Property | Purpose | Return Type |
|-----------------|---------|-------------|
| `_name` (class var) | Identifier for this action type | `str` |
| `_init(env, cfg)` | Initialize action space and configuration | `None` |
| `_from_agent_processor(data)` | Convert agent actions to simulator format | `Dict` |
| `space` (property) | Return Gym action space | `gym.Space` |
| `_details()` | Optional: return debug string | `str` |

**Sources**: [smartcross/envs/action/sumo_action.py:10-73]()

### Step 2: Define Custom Action Runner

Create a runner class extending `EnvElementRunner`:

```mermaid
graph TB
    EnvElementRunner["EnvElementRunner<br/>(from ding.envs.common)"]
    CustomRunner["CustomActionRunner<br/>(your implementation)"]
    
    EnvElementRunner -->|"extends"| CustomRunner
    
    subgraph "Required Methods"
        InitR["_init(engine, cfg)"]
        GetR["get(raw_action)"]
        ResetR["reset()"]
        SpaceR["space property"]
    end
    
    subgraph "Required State"
        Engine["_engine: BaseEnv"]
        Core["_core: CustomActionCore"]
        CustomState["Custom state variables"]
    end
    
    CustomRunner --> InitR
    CustomRunner --> GetR
    CustomRunner --> ResetR
    CustomRunner --> SpaceR
    CustomRunner --> Engine
    CustomRunner --> Core
    CustomRunner --> CustomState
```

**Sources**: [smartcross/envs/action/sumo_action_runner.py:11-41]()

### Step 3: Implement Action Processing Logic

Your custom `_from_agent_processor` should return a dictionary with the following structure:

```python
{
    'traffic_light_id_1': {
        'yellow': yellow_phase_index_or_None,
        'green': green_phase_index
    },
    'traffic_light_id_2': {
        'yellow': yellow_phase_index_or_None,
        'green': green_phase_index
    },
    # ... for each traffic light
}
```

**Yellow Phase Handling**: If transitioning between different phases, include a yellow phase to safely clear the intersection. If continuing the same phase, set `yellow` to `None`.

**Sources**: [smartcross/envs/action/sumo_action.py:51-64]()

## Example: Duration Control Action

Here's a conceptual example of a custom action type that controls both phase selection and duration:

```mermaid
graph TB
    subgraph "DurationAction Core"
        InitD["_init():<br/>Create Box space<br/>[phase_discrete, duration_continuous]"]
        ProcessD["_from_agent_processor():<br/>1. Extract phase and duration<br/>2. Convert to yellow/green<br/>3. Store duration in action dict"]
    end
    
    subgraph "DurationActionRunner"
        InitDR["_init():<br/>Create core<br/>Initialize duration state"]
        GetDR["get():<br/>Parse phase and duration<br/>Call core processor<br/>Update last_action and last_duration"]
        ResetDR["reset():<br/>Clear duration state"]
    end
    
    subgraph "Integration Points"
        CrossingPhase["Crossing.get_yellow_phase_index()<br/>Crossing.get_green_phase_index()"]
        EnvExec["Environment reads<br/>'duration' key<br/>from action dict"]
    end
    
    InitD --> ProcessD
    InitDR --> GetDR
    GetDR --> ResetDR
    ProcessD --> CrossingPhase
    GetDR --> EnvExec
```

**Key considerations**:
- Action space would be `gym.spaces.Dict` or custom `Box` space
- Runner must track both `_last_action` and `_last_duration`
- Environment must be modified to respect duration values
- Crossing methods remain unchanged

**Sources**: [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41]()

## Integration with Environment

### Registration and Initialization

To use a custom action, modify the environment initialization:

```mermaid
graph LR
    EnvInit["Environment __init__"]
    CreateRunner["Create ActionRunner<br/>instance"]
    PassConfig["Pass cfg.action"]
    RunnerInit["Runner._init()"]
    CoreInit["Core._init()"]
    
    EnvInit --> CreateRunner
    CreateRunner --> PassConfig
    PassConfig --> RunnerInit
    RunnerInit --> CoreInit
```

**Environment integration points**:
1. Import your custom action classes: [smartcross/envs/action/__init__.py:1-3]()
2. Instantiate runner in environment `__init__`: Pass environment and action config
3. Call `runner.reset()` in environment `reset()` method
4. Call `runner.get(raw_action)` in environment `step()` method

**Sources**: [smartcross/envs/action/__init__.py:1-3]()

### Action Execution Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Env
    participant ActionRunner
    participant ActionCore
    participant Simulator
    
    Note over Agent,Simulator: Step Execution
    Agent->>Env: step(raw_action)
    Env->>ActionRunner: get(raw_action)
    ActionRunner->>ActionRunner: Update state
    ActionRunner->>ActionCore: _from_agent_processor(data)
    ActionCore->>ActionCore: Process actions
    ActionCore-->>ActionRunner: Processed dict
    ActionRunner-->>Env: action = {'tl1': {'yellow': ..., 'green': ...}, ...}
    
    Note over Env,Simulator: Yellow Phase
    Env->>Simulator: Set yellow phases
    Env->>Simulator: simulationStep() × yellow_duration
    
    Note over Env,Simulator: Green Phase
    Env->>Simulator: Set green phases
    Env->>Simulator: simulationStep() × green_duration
    
    Env->>Env: Update _last_action
    Env-->>Agent: obs, reward, done, info
```

**Sources**: [smartcross/envs/action/sumo_action_runner.py:25-33]()

## Configuration

### Action Configuration Schema

Configuration is passed through the environment config under the `action` key:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `action_type` | str | Yes | - | Type of action (e.g., 'change', 'switch') |
| `use_multi_discrete` | bool | Yes | - | Use MultiDiscrete space (True) or Discrete (False) |
| Custom params | various | No | - | Additional parameters for custom implementations |

**Example configuration** (YAML):

```yaml
action:
  action_type: 'change'
  use_multi_discrete: true
  # Custom parameters
  allow_same_phase_selection: false
  min_phase_duration: 10
```

**Sources**: [smartcross/envs/action/sumo_action.py:20-31]()

### Accessing Crossing Metadata

Custom actions can query traffic light information from Crossing objects:

```mermaid
graph TB
    ActionCore["Custom Action Core"]
    
    subgraph "Crossing Interface"
        PhaseNum["phase_num:<br/>Number of available phases"]
        GetYellow["get_yellow_phase_index(phase):<br/>Yellow transition index"]
        GetGreen["get_green_phase_index(phase):<br/>Green phase index"]
        PhaseInfo["Additional phase metadata"]
    end
    
    ActionCore -->|"self._env.crosses[tl_id]"| PhaseNum
    ActionCore -->|"self._env.crosses[tl_id]"| GetYellow
    ActionCore -->|"self._env.crosses[tl_id]"| GetGreen
    ActionCore -->|"self._env.crosses[tl_id]"| PhaseInfo
```

**Available Crossing properties**:
- `phase_num`: Total number of phases
- `get_yellow_phase_index(phase)`: Get yellow transition phase for given phase
- `get_green_phase_index(phase)`: Convert action index to green phase index
- Additional properties depending on simulator (SUMO vs CityFlow)

**Sources**: [smartcross/envs/action/sumo_action.py:59-63]()

## Best Practices

### Design Principles

1. **Stateless Core**: Keep `SumoAction` (core) stateless. All state management should be in the runner.

2. **Yellow Phase Safety**: Always include yellow phase transitions when changing phases to prevent collisions.

3. **Validation**: Validate action values in `_from_agent_processor` before querying Crossing objects.

4. **Space Definition**: Ensure `_space` property matches the actual expected action format.

### Common Patterns

| Pattern | Use Case | Implementation |
|---------|----------|----------------|
| Multi-Discrete | Multiple independent traffic lights | `gym.spaces.MultiDiscrete(action_shape)` |
| Box (Continuous) | Duration control, soft phase selection | `gym.spaces.Box(low, high, shape)` |
| Discrete | Single intersection or flattened action | `gym.spaces.Discrete(n)` |
| Dict | Heterogeneous actions per traffic light | `gym.spaces.Dict({'tl1': ..., 'tl2': ...})` |

**Sources**: [smartcross/envs/action/sumo_action.py:29-44]()

### Testing Custom Actions

Verify your implementation by:

1. **Space consistency**: `runner.space` matches expected format
2. **Action processing**: Raw actions correctly transform to yellow/green dicts
3. **State reset**: `reset()` properly clears state variables
4. **Yellow transitions**: Phase changes include yellow phases
5. **Integration**: Environment executes actions without errors

**Sources**: [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41]()

## Extension Points Summary

```mermaid
graph TB
    subgraph "Core Extension Points"
        ActionType["New action_type<br/>in ALL_ACTION_TYPE"]
        SpaceType["New gym.Space type<br/>(Box, Dict, etc.)"]
        ProcessLogic["Custom processing logic<br/>in _from_agent_processor"]
    end
    
    subgraph "Runner Extension Points"
        StateVars["Additional state variables<br/>(durations, histories, etc.)"]
        Preprocessing["Action preprocessing<br/>in get() method"]
        Validation["Action validation logic"]
    end
    
    subgraph "Integration Points"
        CrossingQuery["Query Crossing metadata<br/>for constraints"]
        ConfigParams["Custom config parameters"]
        EnvModification["Modify environment<br/>to handle new action types"]
    end
    
    ActionType --> ProcessLogic
    SpaceType --> ProcessLogic
    StateVars --> Preprocessing
    Preprocessing --> Validation
    ProcessLogic --> CrossingQuery
    ConfigParams --> ActionType
    ConfigParams --> SpaceType
    ProcessLogic --> EnvModification
```

**Key files to modify**:
- Core logic: Extend pattern from [smartcross/envs/action/sumo_action.py:10-73]()
- Runner: Extend pattern from [smartcross/envs/action/sumo_action_runner.py:11-41]()
- Registration: Add to [smartcross/envs/action/__init__.py:1-3]()

**Sources**: [smartcross/envs/action/sumo_action.py:1-73](), [smartcross/envs/action/sumo_action_runner.py:1-41](), [smartcross/envs/action/__init__.py:1-3]()

---

# Page: Custom Rewards

# Custom Rewards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/reward/__init__.py](smartcross/envs/reward/__init__.py)
- [smartcross/envs/reward/sumo_reward.py](smartcross/envs/reward/sumo_reward.py)
- [smartcross/envs/reward/sumo_reward_runner.py](smartcross/envs/reward/sumo_reward_runner.py)

</details>



This page provides a comprehensive guide to implementing custom reward functions for traffic signal control in DI-smartcross. It covers the reward system architecture, built-in reward types, and how to extend the system with custom metrics and reward calculations.

For information about configuring existing reward types, see [Environment Configuration](#5.2). For the overview of how rewards fit into the environment system, see [Reward System](#2.6).

## Purpose and Scope

This guide is intended for users who want to:
- Define custom reward metrics beyond the four built-in types
- Implement domain-specific reward functions for traffic optimization
- Combine multiple metrics with custom weighting schemes
- Create reward functions that use custom Crossing measurements

## Reward System Architecture

The reward system in DI-smartcross follows a modular two-layer architecture consisting of a core reward calculator and a runner that manages lifecycle.

### Component Diagram

```mermaid
graph TB
    subgraph "Environment Layer"
        SumoEnv["SumoEnv<br/>(environment)"]
        Crosses["crosses<br/>(Dict[str, Crossing])"]
    end
    
    subgraph "Reward Runner Layer"
        RewardRunner["SumoRewardRunner<br/>(lifecycle manager)"]
    end
    
    subgraph "Reward Core Layer"
        RewardCore["SumoReward<br/>(EnvElement)"]
        Config["cfg.reward_type<br/>(Dict[str, float])"]
    end
    
    subgraph "Calculation Methods"
        ToAgent["_to_agent_processor()<br/>(compute rewards)"]
        QueueLen["queue_len metric"]
        WaitTime["wait_time metric"]
        DelayTime["delay_time metric"]
        Pressure["pressure metric"]
    end
    
    subgraph "Crossing Data Sources"
        GetQueueLen["get_lane_queue_len()"]
        GetWaitTime["get_lane_wait_time()"]
        GetDelayTime["get_lane_delay_time()"]
        GetPressure["get_pressure()"]
    end
    
    SumoEnv --> RewardRunner
    SumoEnv --> Crosses
    RewardRunner --> RewardCore
    Config --> RewardCore
    
    RewardCore --> ToAgent
    ToAgent --> QueueLen
    ToAgent --> WaitTime
    ToAgent --> DelayTime
    ToAgent --> Pressure
    
    QueueLen --> GetQueueLen
    WaitTime --> GetWaitTime
    DelayTime --> GetDelayTime
    Pressure --> GetPressure
    
    GetQueueLen --> Crosses
    GetWaitTime --> Crosses
    GetDelayTime --> Crosses
    GetPressure --> Crosses
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:1-61](), [smartcross/envs/reward/sumo_reward_runner.py:1-37]()

### Data Flow

```mermaid
sequenceDiagram
    participant Env as SumoEnv
    participant Runner as SumoRewardRunner
    participant Core as SumoReward
    participant Cross as Crossing
    
    Note over Env,Cross: Initialization
    Env->>Runner: _init(engine, cfg)
    Runner->>Core: SumoReward(engine, cfg)
    Core->>Core: Parse cfg.reward_type
    Core->>Core: Set use_centralized_reward
    
    Note over Env,Cross: Step Execution
    Env->>Runner: get()
    Runner->>Core: _to_agent_processor()
    
    loop For each crossing
        Core->>Cross: get_lane_queue_len()
        Cross-->>Core: Dict[lane_id, queue_len]
        Core->>Cross: get_lane_wait_time()
        Cross-->>Core: Dict[lane_id, wait_time]
        Core->>Cross: get_lane_delay_time()
        Cross-->>Core: Dict[lane_id, delay_time]
        Core->>Cross: get_pressure()
        Cross-->>Core: pressure value
        Core->>Core: Weighted sum of metrics
    end
    
    Core->>Core: Aggregate (centralized/distributed)
    Core-->>Runner: reward value
    Runner->>Runner: Accumulate final_eval_reward
    Runner-->>Env: reward
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:38-56](), [smartcross/envs/reward/sumo_reward_runner.py:30-33]()

## Built-in Reward Types

DI-smartcross provides four built-in reward types that can be used individually or in combination. All rewards are calculated as negative values (penalties) and weighted by configurable coefficients.

### Reward Types Table

| Reward Type | Method Called | Metric Source | Description |
|-------------|---------------|---------------|-------------|
| `queue_len` | `get_lane_queue_len()` | Crossing lanes | Average number of vehicles queued per lane |
| `wait_time` | `get_lane_wait_time()` | Crossing lanes | Average waiting time of vehicles per lane |
| `delay_time` | `get_lane_delay_time()` | Crossing lanes | Average delay time of vehicles per lane |
| `pressure` | `get_pressure()` | Crossing | Difference between incoming and outgoing vehicle counts |

**Sources:** [smartcross/envs/reward/sumo_reward.py:7-7](), [smartcross/envs/reward/sumo_reward.py:42-53]()

### Reward Calculation Formula

For each crossing `k`, the reward is computed as:

```
reward[k] = Σ (weight_i × -metric_i)
```

Where:
- `weight_i` is the coefficient from `cfg.reward_type[metric_name]`
- `metric_i` is the averaged metric value for that crossing
- The negative sign converts metrics into penalties

If centralized reward is enabled, all crossing rewards are summed:

```
total_reward = Σ reward[k] for all k
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:38-56]()

## Implementing Custom Rewards

To implement custom reward functions, you need to extend the `SumoReward` class and override the `_to_agent_processor()` method.

### Step 1: Create Custom Reward Class

Create a new file for your custom reward implementation:

```python
# smartcross/envs/reward/custom_reward.py
from typing import Dict
import numpy as np
from ding.envs import BaseEnv
from .sumo_reward import SumoReward

class CustomReward(SumoReward):
    """
    Custom reward implementation with additional metrics
    """
    
    def _init(self, env: BaseEnv, cfg: Dict) -> None:
        # Call parent initialization
        super()._init(env, cfg)
        
        # Add custom reward types to validation
        self._custom_types = set(['throughput', 'speed_variance'])
        
        # Validate custom types
        assert set(self._reward_type.keys()).issubset(
            ALL_REWARD_TYPE.union(self._custom_types)
        )
    
    def _to_agent_processor(self):
        reward = {k: 0 for k in self._env.crosses.keys()}
        
        # Include built-in reward types
        reward = super()._to_agent_processor()
        
        # Add custom metrics
        for k in self._env.crosses.keys():
            cross = self._env.crosses[k]
            
            if 'throughput' in self._reward_type:
                # Calculate throughput (vehicles passing through)
                throughput = self._calculate_throughput(cross)
                reward[k] += self._reward_type['throughput'] * throughput
            
            if 'speed_variance' in self._reward_type:
                # Penalize high speed variance
                variance = self._calculate_speed_variance(cross)
                reward[k] += self._reward_type['speed_variance'] * -variance
        
        if self._use_centralized_reward:
            reward = sum(reward.values())
        
        return reward
    
    def _calculate_throughput(self, cross):
        """Calculate number of vehicles that passed through"""
        # Implement custom logic using cross methods
        pass
    
    def _calculate_speed_variance(self, cross):
        """Calculate variance in vehicle speeds"""
        # Implement custom logic using cross methods
        pass
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:10-61]()

### Step 2: Add Metrics to Crossing Class

If your custom reward requires new measurements from traffic lights, extend the `Crossing` class:

```python
# In your custom crossing or as methods added to Crossing
def get_throughput(self):
    """
    Return number of vehicles that passed through in last timestep
    """
    # Access SUMO traci to get vehicle counts
    pass

def get_lane_speeds(self):
    """
    Return Dict[lane_id, average_speed]
    """
    # Query vehicle speeds per lane
    pass
```

### Step 3: Update Configuration

Add your custom reward types to the environment configuration:

```yaml
# config/custom_reward_config.yaml
env:
  reward_type:
    queue_len: -0.25      # Built-in type
    wait_time: -0.01      # Built-in type
    throughput: 1.0       # Custom type (positive reward)
    speed_variance: -0.5  # Custom type (penalty)
  use_centralized_reward: true
```

### Step 4: Register Custom Reward

Update the reward module to use your custom implementation:

```python
# smartcross/envs/reward/__init__.py
from .sumo_reward import SumoReward
from .sumo_reward_runner import SumoRewardRunner
from .custom_reward import CustomReward  # Add import
```

Then modify your environment initialization to use the custom reward:

```python
# In SumoEnv.__init__ or similar
from smartcross.envs.reward import CustomReward
self._reward_runner = SumoRewardRunner(self, cfg.reward)
self._reward_runner._core = CustomReward(self, cfg.reward)
```

**Sources:** [smartcross/envs/reward/__init__.py:1-3](), [smartcross/envs/reward/sumo_reward_runner.py:19-27]()

## Advanced Reward Patterns

### Multi-Objective Rewards

Implement multi-objective optimization by returning a dictionary of reward components:

```python
def _to_agent_processor(self):
    reward_components = {}
    
    for k in self._env.crosses.keys():
        cross = self._env.crosses[k]
        
        # Safety objective
        reward_components['safety'] = -self._calculate_collisions(cross)
        
        # Efficiency objective
        reward_components['efficiency'] = -cross.get_lane_wait_time()
        
        # Fairness objective
        reward_components['fairness'] = -self._calculate_wait_variance(cross)
    
    # Scalarize with weights
    reward = sum(
        self._reward_type.get(obj, 0) * val 
        for obj, val in reward_components.items()
    )
    
    return reward
```

### Time-Varying Rewards

Implement rewards that change based on time of day or traffic conditions:

```python
def _to_agent_processor(self):
    reward = {k: 0 for k in self._env.crosses.keys()}
    
    # Get current simulation time
    current_time = self._env.get_simulation_time()
    
    for k in self._env.crosses.keys():
        cross = self._env.crosses[k]
        
        # Apply different weights during peak hours
        if self._is_peak_hour(current_time):
            queue_weight = self._reward_type['queue_len'] * 2.0
        else:
            queue_weight = self._reward_type['queue_len']
        
        queue_len = np.average(list(cross.get_lane_queue_len().values()))
        reward[k] += queue_weight * -queue_len
    
    return sum(reward.values()) if self._use_centralized_reward else reward
```

### Shaped Rewards

Implement reward shaping to guide learning:

```python
def _to_agent_processor(self):
    reward = super()._to_agent_processor()
    
    # Add potential-based shaping
    for k in self._env.crosses.keys():
        cross = self._env.crosses[k]
        
        # Reward for reducing queue compared to previous timestep
        current_queue = sum(cross.get_lane_queue_len().values())
        previous_queue = getattr(self, f'_prev_queue_{k}', current_queue)
        
        queue_reduction = previous_queue - current_queue
        reward[k] += 0.1 * queue_reduction
        
        # Store for next timestep
        setattr(self, f'_prev_queue_{k}', current_queue)
    
    return sum(reward.values()) if self._use_centralized_reward else reward
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:38-56]()

## Custom Reward Runner

For advanced use cases, you may want to customize the `SumoRewardRunner` to add reward tracking, logging, or post-processing:

```python
# smartcross/envs/reward/custom_reward_runner.py
from typing import Any
from .sumo_reward_runner import SumoRewardRunner

class CustomRewardRunner(SumoRewardRunner):
    
    def _init(self, engine, cfg: dict) -> None:
        super()._init(engine, cfg)
        
        # Add custom tracking
        self._reward_history = []
        self._reward_components = {}
    
    def get(self) -> Any:
        reward = self._core._to_agent_processor()
        
        # Track reward history
        self._reward_history.append(reward)
        
        # Log components if available
        if hasattr(self._core, 'get_reward_components'):
            self._reward_components = self._core.get_reward_components()
        
        # Accumulate final reward
        self._final_eval_reward += reward
        
        return reward
    
    def reset(self) -> None:
        super().reset()
        self._reward_history = []
        self._reward_components = {}
    
    def get_statistics(self):
        """Return reward statistics"""
        import numpy as np
        return {
            'mean': np.mean(self._reward_history),
            'std': np.std(self._reward_history),
            'min': np.min(self._reward_history),
            'max': np.max(self._reward_history),
        }
```

**Sources:** [smartcross/envs/reward/sumo_reward_runner.py:10-37]()

## Implementation Checklist

When implementing custom rewards, ensure you:

- [ ] Extend `SumoReward` class and override `_to_agent_processor()`
- [ ] Validate custom reward type names in `_init()` method
- [ ] Handle both centralized and distributed reward modes
- [ ] Return appropriate data types (float for centralized, dict for distributed)
- [ ] Add necessary methods to `Crossing` class for new metrics
- [ ] Update configuration with reward weights
- [ ] Test reward calculation with various traffic scenarios
- [ ] Document the physical meaning of custom metrics
- [ ] Verify reward scales are appropriate for RL algorithms

## Reward Design Best Practices

| Practice | Rationale |
|----------|-----------|
| Use negative rewards for penalties | Consistent with built-in types, easier to combine |
| Normalize metrics by lane count | Prevents bias toward crossings with more lanes |
| Avoid sparse rewards | Dense feedback improves learning efficiency |
| Scale rewards to [-10, 0] range | Compatible with typical RL hyperparameters |
| Test reward gradient | Ensure reward increases with policy improvement |
| Log reward components | Helps debug multi-objective conflicts |

## Complete Example: Carbon Emissions Reward

Here's a complete example implementing a reward based on vehicle carbon emissions:

```python
# smartcross/envs/reward/emissions_reward.py
from typing import Dict
import numpy as np
from ding.envs import BaseEnv
from .sumo_reward import SumoReward, ALL_REWARD_TYPE

# Extend supported types
EMISSIONS_REWARD_TYPE = ALL_REWARD_TYPE.union({'co2_emissions', 'fuel_consumption'})

class EmissionsReward(SumoReward):
    """
    Reward function that penalizes carbon emissions and fuel consumption
    """
    
    def _init(self, env: BaseEnv, cfg: Dict) -> None:
        self._env = env
        self._cfg = cfg
        self._reward_type = cfg.reward_type
        
        # Validate reward types
        assert set(self._reward_type.keys()).issubset(EMISSIONS_REWARD_TYPE)
        
        self._use_centralized_reward = cfg.use_centralized_reward
        if self._use_centralized_reward:
            self._shape = (1, )
        else:
            raise NotImplementedError
        self._value = {'min': '-inf', 'max': 'inf', 'dtype': float}
        
        # CO2 emission factor (g/L of fuel)
        self._co2_factor = 2.31  # kg CO2 per liter of gasoline
    
    def _to_agent_processor(self):
        reward = {k: 0 for k in self._env.crosses.keys()}
        
        for k in self._env.crosses.keys():
            cross = self._env.crosses[k]
            
            # Built-in reward types
            if 'queue_len' in self._reward_type:
                queue_len = np.average(list(cross.get_lane_queue_len().values()))
                reward[k] += self._reward_type['queue_len'] * -queue_len
            
            if 'wait_time' in self._reward_type:
                wait_time = np.average(list(cross.get_lane_wait_time().values()))
                reward[k] += self._reward_type['wait_time'] * -wait_time
            
            # Custom emission-based rewards
            if 'co2_emissions' in self._reward_type:
                # Calculate total CO2 from fuel consumption
                fuel = self._get_lane_fuel_consumption(cross)
                co2 = fuel * self._co2_factor
                reward[k] += self._reward_type['co2_emissions'] * -co2
            
            if 'fuel_consumption' in self._reward_type:
                fuel = self._get_lane_fuel_consumption(cross)
                reward[k] += self._reward_type['fuel_consumption'] * -fuel
        
        if self._use_centralized_reward:
            reward = sum(reward.values())
        
        return reward
    
    def _get_lane_fuel_consumption(self, cross):
        """
        Calculate fuel consumption for all lanes of a crossing
        Returns fuel in liters
        """
        # This would use SUMO traci to get fuel consumption
        # For now, approximate based on vehicle count and speed
        total_fuel = 0.0
        
        for lane_id, vehicle_count in cross.get_lane_vehicle_num().items():
            # Simplified model: stopped vehicles consume ~0.8 L/h
            # Moving vehicles consume based on speed
            queue_len = cross.get_lane_queue_len().get(lane_id, 0)
            moving_vehicles = vehicle_count - queue_len
            
            # Idling fuel (vehicles in queue)
            idle_fuel = queue_len * 0.8 / 3600  # L/h to L/s
            
            # Moving fuel (simplified)
            moving_fuel = moving_vehicles * 0.1 / 3600
            
            total_fuel += idle_fuel + moving_fuel
        
        return total_fuel
```

**Configuration:**

```yaml
# config/emissions_reward_config.yaml
env:
  reward_type:
    queue_len: -0.2
    wait_time: -0.01
    co2_emissions: -10.0    # Heavy penalty for CO2
    fuel_consumption: -5.0   # Moderate penalty for fuel
  use_centralized_reward: true
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:10-61]()

## Integration with Environment

### Class Hierarchy

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>(DI-engine)"]
    SumoEnv["SumoEnv<br/>(smartcross)"]
    EnvElement["EnvElement<br/>(DI-engine)"]
    EnvElementRunner["EnvElementRunner<br/>(DI-engine)"]
    
    SumoReward["SumoReward<br/>(core logic)"]
    CustomReward["CustomReward<br/>(user implementation)"]
    
    SumoRewardRunner["SumoRewardRunner<br/>(lifecycle)"]
    CustomRewardRunner["CustomRewardRunner<br/>(user lifecycle)"]
    
    BaseEnv --> SumoEnv
    EnvElement --> SumoReward
    SumoReward --> CustomReward
    
    EnvElementRunner --> SumoRewardRunner
    SumoRewardRunner --> CustomRewardRunner
    
    SumoEnv --> SumoRewardRunner
    SumoRewardRunner --> SumoReward
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:10-18](), [smartcross/envs/reward/sumo_reward_runner.py:10-18]()

### Initialization Flow

```mermaid
graph LR
    Config["env_cfg.reward"]
    EnvInit["SumoEnv.__init__()"]
    RunnerInit["SumoRewardRunner(env, cfg)"]
    CoreInit["SumoReward(env, cfg)"]
    
    Config --> EnvInit
    EnvInit --> RunnerInit
    RunnerInit --> CoreInit
    
    CoreInit --> ParseTypes["Parse reward_type dict"]
    ParseTypes --> ValidateTypes["Validate against ALL_REWARD_TYPE"]
    ValidateTypes --> SetCentralized["Set use_centralized_reward"]
    SetCentralized --> DefineShape["Define reward shape"]
```

**Sources:** [smartcross/envs/reward/sumo_reward.py:20-36](), [smartcross/envs/reward/sumo_reward_runner.py:19-28]()

## Summary

Custom rewards in DI-smartcross are implemented by:

1. **Extending** `SumoReward` class and overriding `_to_agent_processor()`
2. **Adding** custom metric calculation methods that query `Crossing` objects
3. **Configuring** reward weights in YAML configuration files
4. **Registering** the custom reward class with the environment

The modular architecture allows mixing built-in and custom reward types, supports both centralized and distributed modes, and integrates seamlessly with the DI-engine training pipeline.

For more information on reward configuration, see [Environment Configuration](#5.2). For training with custom rewards, see [Training Pipeline](#4.1).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/sumo_eval](entry/sumo_eval)
- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)
- [smartcross/envs/crossing.py](smartcross/envs/crossing.py)
- [smartcross/envs/sumo_env.py](smartcross/envs/sumo_env.py)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)

</details>



This page provides a consolidated reference for key classes, methods, and functions in the DI-smartcross codebase. It serves as a quick lookup guide for developers working with the platform's core APIs.

For detailed explanations of how these components work together, see [Architecture Overview](#1.3). For configuration details, see [Configuration](#5). For extending the system with custom components, see [Advanced Topics](#7).

## Core Environment APIs

The DI-smartcross platform provides two main environment implementations that wrap traffic simulators with standard RL interfaces.

### SumoEnv Class

The `SumoEnv` class wraps SUMO (Simulation of Urban MObility) with a gym-compatible interface.

**Class Definition:**

```python
@ENV_REGISTRY.register('sumo_env')
class SumoEnv(BaseEnv)
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cfg` | `Dict` | Configuration dictionary containing environment settings |

**Key Configuration Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sumocfg_path` | `str` | Yes | Path to SUMO configuration file (relative to envs directory) |
| `tls` | `List[str]` | Yes | List of traffic light IDs to control |
| `max_episode_steps` | `int` | Yes | Maximum simulation steps per episode |
| `yellow_duration` | `int` | Yes | Duration of yellow phase transitions (in steps) |
| `green_duration` | `int` | Yes | Duration of green phases (in steps) |
| `gui` | `bool` | No | Whether to launch SUMO GUI (default: False) |
| `dynamic_flow` | `bool` | No | Whether to use dynamic traffic flows (default: False) |
| `flow_range` | `Tuple[int, int]` | Conditional | Range for dynamic flow selection (required if `dynamic_flow=True`) |
| `obs` | `Dict` | Yes | Observation system configuration |
| `action` | `Dict` | Yes | Action system configuration |
| `reward` | `Dict` | Yes | Reward system configuration |

**Primary Methods:**

```python
def reset(self) -> Any
```
Resets environment to initial state. Returns initial observation.
- Closes existing SUMO instance if running
- Optionally selects new traffic flow pattern if `dynamic_flow=True`
- Launches new SUMO simulation
- Creates `Crossing` objects for each traffic light
- Initializes observation, action, and reward runners
- Returns: Initial observation from `SumoObsRunner`

```python
def step(self, action: Any) -> BaseEnvTimestep
```
Executes one environment step with given action.
- Processes action through `SumoActionRunner`
- Simulates yellow phase transition (if needed) and green phase
- Updates all `Crossing` objects with current state
- Collects observation, reward, and done signal
- Returns: `BaseEnvTimestep(obs, reward, done, info)`

```python
def close(self) -> None
```
Closes SUMO connection and cleans up resources.

```python
def seed(self, seed: int, dynamic_seed: bool = True) -> None
```
Sets random seed for reproducibility.

**Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `observation_space` | `gym.spaces.Space` | Observation space definition |
| `action_space` | `gym.spaces.Space` | Action space definition (MultiDiscrete) |
| `reward_space` | `gym.spaces.Space` | Reward space definition (Box) |
| `vehicle_info` | `Dict[str, Dict]` | Per-vehicle tracking information |
| `crosses` | `Dict[int, Crossing]` | Dictionary of `Crossing` objects by traffic light ID |
| `duration` | `Tuple[float]` | Returns `(green_duration, yellow_duration)` |

**Internal Methods:**

```python
def _launch_env(self, gui: bool = False) -> None
```
Launches SUMO simulation process via TraCI.

```python
def _simulate(self, action: Dict) -> None
```
Executes simulation steps for yellow and green phases.

```python
def _set_route_flow(self, route_flow: int) -> None
```
Changes traffic flow pattern for dynamic flow scenarios.

**Sources:** [smartcross/envs/sumo_env.py:22-191]()

---

### CityflowEnv Class

The `CityflowEnv` class wraps CityFlow traffic simulator with a gym-compatible interface.

**Class Definition:**

```python
@ENV_REGISTRY.register('cityflow_env')
class CityflowEnv(BaseEnv)
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cfg` | `Dict` | Configuration dictionary containing environment settings |

**Key Configuration Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `config_path` | `str` | Yes | Path to CityFlow JSON configuration file |
| `obs_type` | `List[str]` | Yes | Observation types: `['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']` |
| `max_episode_duration` | `int` | Yes | Maximum episode duration in simulation seconds |
| `green_duration` | `int` | Yes | Duration of green phases |
| `yellow_duration` | `int` | Yes | Duration of yellow phase transitions |
| `red_duration` | `int` | Yes | Duration of red phases (all-red clearance) |
| `from_discrete` | `bool` | Yes | Whether to convert from discrete to multi-discrete actions |

**Primary Methods:**

```python
def reset(self) -> np.ndarray
```
Resets CityFlow engine to initial state.
- Calls `engine.reset()`
- Sets all traffic lights to initial phase (phase 0, green)
- Returns: Flattened initial observation array

```python
def step(self, action: Any) -> BaseEnvTimestep
```
Executes one environment step.
- Converts discrete action to multi-discrete if `from_discrete=True`
- Simulates phase transitions (red → yellow → green) for changed traffic lights
- Maintains green phase for unchanged traffic lights
- Collects observations and calculates rewards
- Returns: `BaseEnvTimestep(obs, reward, done, info)`

```python
def close(self) -> None
```
Placeholder close method (CityFlow handles cleanup internally).

```python
def seed(self, seed: int, dynamic_seed: bool = True) -> None
```
Sets CityFlow engine random seed.

**Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `observation_space` | `gym.spaces.Box` | Observation space (flattened vector) |
| `action_space` | `gym.spaces.MultiDiscrete` | Action space with phase counts per crossing |
| `reward_space` | `gym.spaces.Box` | Reward space definition |

**Internal Methods:**

```python
def _parse_config_file(self) -> None
```
Parses CityFlow configuration to extract:
- Crossing in-roads and out-roads
- Phase definitions (Green, Yellow, Red)
- Lane configurations

```python
def _init_info(self) -> None
```
Initializes observation and action space dimensions based on configuration.

```python
def _get_obs(self) -> Dict
```
Collects current observations from CityFlow engine.
- Phase: One-hot encoded current phase
- Lane vehicle num: Vehicle count per lane
- Lane waiting vehicle num: Waiting vehicle count per lane

```python
def _get_reward(self) -> Dict
```
Calculates rewards based on waiting vehicles at intersections.
- Reward = -(incoming waiting vehicles - outgoing waiting vehicles)

```python
def _simulate(self, action) -> None
```
Executes simulation steps with phase transitions.

**Sources:** [smartcross/envs/cityflow_env.py:33-255]()

---

### Action Space Conversion Utilities

**Multi-Discrete to Discrete Conversion:**

```python
def md2d(md_action: List[int]) -> int
```
Converts multi-discrete action (list) to single discrete integer.
- Formula: Treats each dimension as base-4 digit
- Example: `[1, 2, 0, 3]` → `1*64 + 2*16 + 0*4 + 3 = 115`

```python
def d2md(d_action: int) -> List[int]
```
Converts discrete integer to multi-discrete action (list).
- Reverses `md2d` conversion
- Returns: List of 4 integers (one per crossing)

**Sources:** [smartcross/envs/cityflow_env.py:15-31]()

---

## Crossing Management API

The `Crossing` class manages individual traffic light state and provides methods for querying lane-level metrics.

### Crossing Class

**Class Definition:**

```python
class Crossing
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `tls_id` | `str` | Traffic light system ID |
| `env` | `BaseEnv` | Reference to parent environment |

**Initialization:**
- Queries SUMO via TraCI to get controlled lanes (incoming and outgoing)
- Extracts lane lengths for normalization
- Identifies green and yellow phase indices from signal definition
- Initializes vehicle tracking dictionaries

**State Update Methods:**

```python
def update_timestep(self) -> None
```
Updates crossing state for current simulation step.
- Copies previous vehicle dictionary
- Updates phase measurements from TraCI
- Updates lane vehicle information
- Called by environment after each simulation step

**Phase Control Methods:**

```python
def set_phase(self, phase_id: int, duration: float) -> None
```
Sets traffic light phase and duration via TraCI.

```python
def get_onehot_phase(self) -> List[int]
```
Returns one-hot encoded current phase.

```python
def get_green_phase_index(self, idx: int) -> int
```
Converts phase index to SUMO green phase ID.

```python
def get_yellow_phase_index(self, idx: int) -> int
```
Converts phase index to SUMO yellow phase ID.

**Observation Methods:**

The following methods return per-lane dictionaries for observations:

```python
def get_lane_vehicle_pos_vector(self, grid_num: int) -> Dict[str, List[int]]
```
Returns spatial vehicle positions binned into grid cells.
- Parameters: `grid_num` - number of grid cells along lane length
- Returns: Dict mapping lane ID to binary vector indicating occupied cells

```python
def get_lane_traffic_volumn(self) -> Dict[str, float]
```
Returns traffic volume (vehicles passing through per second).
- Counts vehicles that left the lane since last timestep
- Normalizes by phase duration

```python
def get_lane_occupancy(self) -> Dict[str, float]
```
Returns lane occupancy percentage from TraCI.

```python
def get_lane_queue_len(self, len_ratio: Optional[float] = None) -> Dict[str, float]
```
Returns number of halted vehicles per lane.
- Parameters: `len_ratio` - if provided, normalizes by lane length

**Reward Methods:**

```python
def get_lane_wait_time(self) -> Dict[str, float]
```
Returns accumulated waiting time for vehicles in each lane.
- Tracks per-vehicle waiting time in `env.vehicle_info`
- Returns delta since last measurement

```python
def get_lane_delay_time(self) -> Dict[str, float]
```
Returns delay time (difference between actual and ideal travel).
- Calculates: `(ideal_distance - actual_distance) / max_speed`
- Tracks per-vehicle position and time in `env.vehicle_info`

```python
def get_pressure(self) -> float
```
Returns traffic pressure: `abs(incoming_halted - outgoing_halted)`

**Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `current_phase` | `Tuple[int, float]` | Returns `(phase_index, phase_duration)` |
| `phase_num` | `int` | Number of green phases |
| `lane_num` | `int` | Number of incoming lanes |

**Sources:** [smartcross/envs/crossing.py:8-159]()

---

## Observation, Action, and Reward Runner APIs

These runner classes manage the observation, action, and reward computation logic for SUMO environments. They follow a modular architecture where "Runner" classes handle lifecycle and state management, while "Core" classes implement the computation logic.

```mermaid
graph TB
    SumoEnv["SumoEnv"]
    ObsRunner["SumoObsRunner"]
    ActionRunner["SumoActionRunner"]
    RewardRunner["SumoRewardRunner"]
    
    ObsCore["SumoObs<br/>(computation logic)"]
    ActionCore["SumoAction<br/>(computation logic)"]
    RewardCore["SumoReward<br/>(computation logic)"]
    
    Crossing["Crossing objects"]
    
    SumoEnv -->|"creates & calls"| ObsRunner
    SumoEnv -->|"creates & calls"| ActionRunner
    SumoEnv -->|"creates & calls"| RewardRunner
    
    ObsRunner -->|"delegates to"| ObsCore
    ActionRunner -->|"delegates to"| ActionCore
    RewardRunner -->|"delegates to"| RewardCore
    
    ObsCore -->|"queries"| Crossing
    ActionCore -->|"queries"| Crossing
    RewardCore -->|"queries"| Crossing
```

**Sources:** [smartcross/envs/sumo_env.py:46-48]()

### SumoObsRunner

**Responsibilities:**
- Defines observation space based on configuration
- Manages observation lifecycle (reset, get)
- Delegates computation to `SumoObs` instance

**Configuration:**

The `obs` configuration dictionary supports:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Observation type: `'lane_vehicle_num'`, `'lane_vehicle_pos'`, etc. |
| Additional fields depend on observation type (see [Observation System](#2.4))

**Methods:**

```python
def reset(self) -> None
```
Resets observation state (if stateful).

```python
def get(self) -> Any
```
Collects current observation from all crossings.
- Queries `SumoObs` instance
- Returns observation in format matching `observation_space`

**Property:**

```python
@property
def space(self) -> gym.spaces.Space
```
Returns the observation space definition.

**Sources:** Referenced in [smartcross/envs/sumo_env.py:46]()

---

### SumoActionRunner

**Responsibilities:**
- Defines action space (MultiDiscrete) based on traffic light configuration
- Processes actions to include yellow phase transitions
- Maintains last action state for phase change detection

**Methods:**

```python
def reset(self) -> None
```
Resets last action state.

```python
def get(self, action: Any) -> Dict[str, Dict[str, int]]
```
Processes action to produce yellow/green phase commands.
- Input: Multi-discrete action (one phase index per traffic light)
- Output: Dict mapping traffic light ID to `{'yellow': phase_id, 'green': phase_id}`
- Yellow phase is `None` if no phase change from last action

**Property:**

```python
@property
def space(self) -> gym.spaces.MultiDiscrete
```
Returns MultiDiscrete action space with phase counts per traffic light.

**Sources:** Referenced in [smartcross/envs/sumo_env.py:47]()

---

### SumoRewardRunner

**Responsibilities:**
- Calculates reward based on configured metric
- Aggregates rewards across all traffic lights

**Configuration:**

The `reward` configuration dictionary supports:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Reward type: `'queue_len'`, `'wait_time'`, `'delay_time'`, `'pressure'` |
| Additional fields depend on reward type (see [Reward System](#2.6))

**Methods:**

```python
def reset(self) -> None
```
Resets reward computation state.

```python
def get(self) -> float
```
Calculates current reward.
- Queries reward metric from all crossings
- Aggregates (typically sum or average)
- Returns: Scalar reward value

**Property:**

```python
@property
def space(self) -> gym.spaces.Box
```
Returns Box reward space (typically `[-inf, 0]`).

**Sources:** Referenced in [smartcross/envs/sumo_env.py:48]()

---

## Policy APIs

DI-smartcross provides baseline policies for benchmarking and testing.

### RandomPolicy Class

Samples random actions from the action space.

**Class Definition:**

```python
@POLICY_REGISTRY.register('smartcross_random')
class RandomPolicy()
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `act_space` | `gym.spaces.Space` | Action space to sample from |

**Methods:**

```python
def reset(self, *args, **kwargs) -> None
```
No-op reset (stateless policy).

```python
def get_random_action(self) -> List[torch.LongTensor]
```
Samples random action from action space.
- Returns: List of tensors (one per action dimension)

```python
def forward(self, data: Dict[int, Any]) -> Dict[int, Dict]
```
Generates random actions for each environment.
- Input: Dict mapping environment ID to observation
- Output: Dict mapping environment ID to `{'action': action}`

**Sources:** [smartcross/policy/default_policy.py:10-39]()

---

### FixedPolicy Class

Cycles through all possible actions in a fixed sequence.

**Class Definition:**

```python
@POLICY_REGISTRY.register('smartcross_fix')
class FixedPolicy()
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `act_space` | `gym.spaces.MultiDiscrete` | Action space |

**Methods:**

```python
def reset(self, *args, **kwargs) -> None
```
Clears last action tracking.

```python
def get_next_action(self, i: int) -> List[torch.LongTensor]
```
Returns next action in cycle for environment `i`.
- Maintains per-environment action counter
- Increments each dimension, wrapping at max value
- Returns: List of tensors

```python
def forward(self, data: Dict[int, Any]) -> Dict[int, Dict]
```
Generates next fixed actions for each environment.
- Input: Dict mapping environment ID to observation
- Output: Dict mapping environment ID to `{'action': action}`

**Sources:** [smartcross/policy/default_policy.py:54-89]()

---

### get_random_sample_func

Utility function to create a random action sampler.

```python
def get_random_sample_func(act_space) -> Callable
```

Returns a function that samples random actions from the given action space.

**Parameters:**
- `act_space`: `gym.spaces.Space` - Action space to sample from

**Returns:**
- Callable function with signature: `(data: Dict[int, Any]) -> Dict[int, Any]`
- Output format: Dict mapping env ID to `{'action': sampled_action}`

**Sources:** [smartcross/policy/default_policy.py:41-51]()

---

## Entry Point APIs

Entry scripts provide command-line interfaces for training and evaluation.

### SUMO Evaluation Entry Point

**Script:** `entry/sumo_eval`

**Command-Line Arguments:**

| Argument | Short | Type | Required | Default | Description |
|----------|-------|------|----------|---------|-------------|
| `--ding-cfg` | `-d` | `str` | No | `None` | DI-engine configuration path |
| `--env-cfg` | `-e` | `str` | Yes | - | SUMO environment configuration path (YAML) |
| `--seed` | `-s` | `int` | No | `None` | Random seed |
| `--policy-type` | `-p` | `str` | No | `'dqn'` | Policy type: `'random'`, `'fix'`, `'dqn'`, `'rainbow'`, `'ppo'` |
| `--dynamic-flow` | - | flag | No | `False` | Enable dynamic traffic flows |
| `--env-num` | `-n` | `int` | No | `1` | Number of evaluation environments |
| `--gui` | - | flag | No | `False` | Launch SUMO GUI for visualization |
| `--ckpt-path` | `-c` | `str` | No | `None` | Model checkpoint path (for RL policies) |

**Function Signature:**

```python
def main(args, seed: Optional[int] = None) -> List[float]
```

**Returns:**
- List of evaluation rewards (one per episode)

**Usage Examples:**

```bash
# Evaluate random policy
./entry/sumo_eval -e smartcross/envs/sumo_wj3_default.yaml -p random -n 5

# Evaluate trained DQN policy
./entry/sumo_eval -e smartcross/envs/sumo_wj3_default.yaml -p dqn -c model.pth

# Evaluate with GUI visualization
./entry/sumo_eval -e smartcross/envs/sumo_wj3_default.yaml --gui -p fix
```

**Sources:** [entry/sumo_eval:1-78]()

---

### CityFlow Evaluation Entry Point

**Script:** `entry/cityflow_eval`

**Command-Line Arguments:**

| Argument | Short | Type | Required | Default | Description |
|----------|-------|------|----------|---------|-------------|
| `--ding-cfg` | `-d` | `str` | No | `None` | DI-engine configuration path |
| `--env-cfg` | `-e` | `str` | Yes | - | CityFlow configuration path (JSON) |
| `--seed` | `-s` | `int` | No | `None` | Random seed |
| `--policy-type` | `-p` | `str` | No | `'dqn'` | Policy type: `'fix'`, `'dqn'`, `'ppo'` |
| `--env-num` | `-n` | `int` | No | `1` | Number of evaluation environments |
| `--ckpt-path` | `-c` | `str` | No | `None` | Model checkpoint path |

**Function Signature:**

```python
def main(args, seed: Optional[int] = None) -> List[float]
```

**Returns:**
- List of evaluation rewards (one per episode)

**Usage Examples:**

```bash
# Evaluate fixed policy
./entry/cityflow_eval -e smartcross/envs/cityflow_2x3/config.json -p fix

# Evaluate trained PPO policy
./entry/cityflow_eval -e smartcross/envs/cityflow_2x3/config.json -p ppo -c model.pth -n 3
```

**Sources:** [entry/cityflow_eval:1-69]()

---

## Environment Registry

DI-smartcross uses DI-engine's registry system for environment registration.

### Registration

Environments are registered using the `@ENV_REGISTRY.register` decorator:

```python
from ding.utils import ENV_REGISTRY

@ENV_REGISTRY.register('sumo_env')
class SumoEnv(BaseEnv):
    ...

@ENV_REGISTRY.register('cityflow_env')
class CityflowEnv(BaseEnv):
    ...
```

### Creating Environments

Environments are created through DI-engine's factory functions:

```python
from ding.envs import get_vec_env_setting, create_env_manager

# Get environment factory function
env_fn, _, evaluator_env_cfg = get_vec_env_setting(cfg.env)

# Create environment manager with multiple environments
env_manager = create_env_manager(
    cfg.env.manager,
    [partial(env_fn, cfg=c) for c in evaluator_env_cfg]
)
```

**Sources:** [smartcross/envs/sumo_env.py:22](), [smartcross/envs/cityflow_env.py:33]()

---

## Common Interfaces and Types

### BaseEnvTimestep

Standard timestep format returned by environment `step()` methods.

```python
class BaseEnvTimestep:
    obs: Any              # Observation (np.ndarray or dict)
    reward: np.ndarray    # Reward (scalar in array)
    done: bool            # Episode termination flag
    info: Dict            # Additional information
```

**Info Dictionary Contents:**

When `done=True`, the `info` dict contains:
- `'final_eval_reward'`: Total accumulated reward for the episode

**Sources:** [smartcross/envs/sumo_env.py:140](), [smartcross/envs/cityflow_env.py:231]()

---

### Gym Spaces

DI-smartcross environments use standard gym spaces:

**Box Space:**
```python
gym.spaces.Box(low=0, high=100, shape=(obs_len,), dtype=np.float32)
```
Used for continuous observation vectors (CityFlow) and reward spaces.

**MultiDiscrete Space:**
```python
gym.spaces.MultiDiscrete([n_phases_1, n_phases_2, ..., n_phases_n])
```
Used for action spaces where each traffic light selects a phase independently.

**Sources:** [smartcross/envs/sumo_env.py:52](), [smartcross/envs/cityflow_env.py:116-118]()

---

## Configuration Utilities

### get_sumocfg_inputs

Parses SUMO configuration file to extract inputs.

```python
def get_sumocfg_inputs(sumocfg_path: str) -> Dict[str, str]
```

**Parameters:**
- `sumocfg_path`: Path to `.sumocfg` file

**Returns:**
- Dictionary of SUMO configuration parameters

**Sources:** [smartcross/envs/sumo_env.py:19]()

---

### Environment Utility Functions

Located in `smartcross/utils/env_utils.py`:

```python
def get_suffix_num(id_str: str) -> Tuple[int, ...]
```
Extracts numeric suffixes from ID strings (e.g., `"road_1_2"` → `(1, 2)`).

```python
def squeeze_obs(obs: Dict[str, List]) -> List
```
Flattens multi-crossing observation dict into single list.

```python
def get_onehot_obs(obs: Dict[str, List]) -> np.ndarray
```
Converts observation dict to one-hot encoded array.

**Sources:** [smartcross/envs/cityflow_env.py:12]()

---

## Class Hierarchy Diagram

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>(DI-engine)"]
    
    SumoEnv["SumoEnv<br/>@ENV_REGISTRY.register('sumo_env')"]
    CityflowEnv["CityflowEnv<br/>@ENV_REGISTRY.register('cityflow_env')"]
    
    Crossing["Crossing<br/>(traffic light management)"]
    
    SumoObsRunner["SumoObsRunner<br/>(observation lifecycle)"]
    SumoActionRunner["SumoActionRunner<br/>(action processing)"]
    SumoRewardRunner["SumoRewardRunner<br/>(reward calculation)"]
    
    RandomPolicy["RandomPolicy<br/>@POLICY_REGISTRY.register('smartcross_random')"]
    FixedPolicy["FixedPolicy<br/>@POLICY_REGISTRY.register('smartcross_fix')"]
    
    BaseEnv -->|inherits| SumoEnv
    BaseEnv -->|inherits| CityflowEnv
    
    SumoEnv -->|"creates (one per TL)"| Crossing
    SumoEnv -->|"creates"| SumoObsRunner
    SumoEnv -->|"creates"| SumoActionRunner
    SumoEnv -->|"creates"| SumoRewardRunner
    
    SumoObsRunner -->|"queries"| Crossing
    SumoActionRunner -->|"queries"| Crossing
    SumoRewardRunner -->|"queries"| Crossing
```

**Sources:** [smartcross/envs/sumo_env.py:22-53](), [smartcross/envs/cityflow_env.py:33-46](), [smartcross/envs/crossing.py:8-16](), [smartcross/policy/default_policy.py:10-89]()

---

## Data Flow API Reference

This section documents the key data transformations and flow through the system.

### Environment Step Cycle

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "SumoEnv<br/>/CityflowEnv"
    participant ActionR as "ActionRunner"
    participant Simulator as "SUMO/CityFlow"
    participant Crossing
    participant ObsR as "ObsRunner"
    participant RewardR as "RewardRunner"
    
    Agent->>Env: "step(action)"
    Env->>ActionR: "get(action)"
    ActionR-->>Env: "processed_action"
    Env->>Simulator: "set phases & simulate"
    Env->>Crossing: "update_timestep()"
    Crossing->>Simulator: "query vehicle data"
    Env->>ObsR: "get()"
    ObsR->>Crossing: "get_lane_metrics()"
    ObsR-->>Env: "observation"
    Env->>RewardR: "get()"
    RewardR->>Crossing: "get_reward_metrics()"
    RewardR-->>Env: "reward"
    Env-->>Agent: "BaseEnvTimestep(obs, reward, done, info)"
```

**Key Transformations:**

1. **Action Processing:** Multi-discrete action → Phase commands with yellow transitions
2. **Simulation:** Phase commands → Simulator state updates
3. **State Update:** Simulator state → Crossing internal state
4. **Observation Collection:** Crossing state → Formatted observation
5. **Reward Calculation:** Crossing metrics → Scalar reward

**Sources:** [smartcross/envs/sumo_env.py:126-140](), [smartcross/envs/cityflow_env.py:216-231]()

---

## Type Annotations Summary

Common type signatures used throughout the codebase:

| Type | Description | Example |
|------|-------------|---------|
| `Dict[str, Crossing]` | Traffic light ID to Crossing mapping | `{'tl_0': <Crossing>, 'tl_1': <Crossing>}` |
| `Dict[str, Dict[str, float]]` | Per-lane metrics by traffic light | `{'tl_0': {'lane_0': 3.5, 'lane_1': 2.1}}` |
| `List[torch.LongTensor]` | Multi-discrete action format | `[torch.LongTensor([2]), torch.LongTensor([1])]` |
| `Dict[int, Dict[str, Any]]` | Environment ID to data mapping | `{0: {'obs': [...], 'action': [...]}}` |
| `BaseEnvTimestep` | Standard RL timestep | `(obs, reward, done, info)` |

**Sources:** [smartcross/envs/sumo_env.py:6](), [smartcross/envs/cityflow_env.py:5](), [smartcross/policy/default_policy.py:1-2]()