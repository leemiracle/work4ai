# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/guide/algos.rst](docs/guide/algos.rst)
- [docs/guide/examples.rst](docs/guide/examples.rst)
- [docs/index.rst](docs/index.rst)
- [docs/misc/changelog.rst](docs/misc/changelog.rst)
- [setup.py](setup.py)
- [stable_baselines/__init__.py](stable_baselines/__init__.py)

</details>



## Purpose and Scope

Stable Baselines is a comprehensive reinforcement learning library that provides improved implementations of state-of-the-art RL algorithms based on OpenAI Baselines. This document covers the high-level architecture and core components of the stable-baselines codebase. For specific algorithm details, see [Core Algorithms](#3). For environment handling specifics, see [Environment Management](#5). For training workflows, see [Training and Monitoring](#6).

The library serves as a production-ready toolkit for reinforcement learning research and applications, emphasizing code quality, documentation, and ease of use with a sklearn-like API interface.

**Note**: This package is in maintenance mode. Users should migrate to Stable-Baselines3 for active development and support.

Sources: [README.md:1-239](), [stable_baselines/__init__.py:32-34](), [setup.py:48-66]()

## High-Level Architecture

The stable-baselines repository follows a modular architecture organized around three primary layers: algorithm implementations, common infrastructure, and development tooling.

```mermaid
graph TB
    subgraph "stable_baselines Package"
        INIT["__init__.py<br/>Algorithm Exports & Version"]
        VERSION["version.txt<br/>2.10.0a0"]
    end
    
    subgraph "Algorithm Layer"
        ONPOLICY["On-Policy Algorithms<br/>A2C, PPO2, TRPO, ACER"]
        OFFPOLICY["Off-Policy Algorithms<br/>DQN, DDPG, SAC, TD3"]
        METALEARNING["Meta-Learning<br/>GAIL, HER"]
    end
    
    subgraph "Infrastructure Layer"
        POLICIES["stable_baselines.common.policies<br/>BasePolicy, MlpPolicy, CnnPolicy"]
        VECENV["stable_baselines.common.vec_env<br/>VecEnv, SubprocVecEnv, DummyVecEnv"]
        UTILS["stable_baselines.common<br/>Monitor, Logger, Evaluation"]
    end
    
    subgraph "Base Classes"
        BASERL["stable_baselines.common.base_class<br/>BaseRLModel"]
        ACTORCRITIC["stable_baselines.common.base_class<br/>ActorCriticRLModel"]
        OFFPOLICYBASE["stable_baselines.common.base_class<br/>OffPolicyRLModel"]
    end
    
    INIT --> ONPOLICY
    INIT --> OFFPOLICY
    INIT --> METALEARNING
    
    ONPOLICY --> BASERL
    OFFPOLICY --> BASERL
    METALEARNING --> BASERL
    
    BASERL --> ACTORCRITIC
    BASERL --> OFFPOLICYBASE
    
    ONPOLICY --> POLICIES
    OFFPOLICY --> POLICIES
    ONPOLICY --> VECENV
    OFFPOLICY --> VECENV
    
    POLICIES --> UTILS
    VECENV --> UTILS
```

Sources: [stable_baselines/__init__.py:1-35](), [setup.py:120-135](), [README.md:159-184]()

## Core Algorithm Implementations

Stable Baselines implements 12 reinforcement learning algorithms organized into distinct categories based on their learning paradigms and architectural requirements.

```mermaid
graph TD
    subgraph "stable_baselines Root"
        A2C_MOD["a2c/<br/>A2C Class"]
        ACER_MOD["acer/<br/>ACER Class"]
        ACKTR_MOD["acktr/<br/>ACKTR Class"]
        DQN_MOD["deepq/<br/>DQN Class"]
        PPO2_MOD["ppo2/<br/>PPO2 Class"]
        SAC_MOD["sac/<br/>SAC Class"]
        TD3_MOD["td3/<br/>TD3 Class"]
        HER_MOD["her/<br/>HER Class"]
    end
    
    subgraph "MPI-Dependent Algorithms"
        DDPG_MOD["ddpg/<br/>DDPG Class"]
        GAIL_MOD["gail/<br/>GAIL Class"]  
        PPO1_MOD["ppo1/<br/>PPO1 Class"]
        TRPO_MOD["trpo_mpi/<br/>TRPO Class"]
    end
    
    subgraph "Algorithm Categories"
        ONPOLICY_ALG["On-Policy<br/>Multi-step TD Learning"]
        OFFPOLICY_ALG["Off-Policy<br/>Replay Buffer Learning"]
        IMITATION_ALG["Imitation Learning<br/>Expert Demonstrations"]
        GOALCOND_ALG["Goal-Conditioned<br/>HER Extension"]
    end
    
    A2C_MOD --> ONPOLICY_ALG
    ACER_MOD --> ONPOLICY_ALG
    ACKTR_MOD --> ONPOLICY_ALG
    PPO1_MOD --> ONPOLICY_ALG
    PPO2_MOD --> ONPOLICY_ALG
    TRPO_MOD --> ONPOLICY_ALG
    
    DQN_MOD --> OFFPOLICY_ALG
    DDPG_MOD --> OFFPOLICY_ALG
    SAC_MOD --> OFFPOLICY_ALG
    TD3_MOD --> OFFPOLICY_ALG
    
    GAIL_MOD --> IMITATION_ALG
    HER_MOD --> GOALCOND_ALG
```

### Algorithm Import Structure

The main package conditionally imports algorithms based on dependency availability:

| Algorithm Category | Import Condition | Code Location |
|-------------------|------------------|---------------|
| Core Algorithms | Always available | [stable_baselines/__init__.py:4-11]() |
| MPI Algorithms | `mpi4py` installed | [stable_baselines/__init__.py:19-23]() |

### Action Space Support Matrix

| Algorithm | Box (Continuous) | Discrete | Multi-Processing |
|-----------|------------------|----------|------------------|
| `A2C` | ✓ | ✓ | ✓ |
| `DDPG` | ✓ | ✗ | ✓ (MPI) |
| `DQN` | ✗ | ✓ | ✗ |
| `PPO2` | ✓ | ✓ | ✓ |
| `SAC` | ✓ | ✗ | ✗ |
| `TD3` | ✓ | ✗ | ✗ |

Sources: [stable_baselines/__init__.py:4-24](), [README.md:161-180](), [docs/guide/algos.rst:15-30]()

## Common Infrastructure Components

The infrastructure layer provides shared functionality across all algorithm implementations through the `stable_baselines.common` module structure.

```mermaid
graph LR
    subgraph "Policy Networks"
        BASEPOLICY["common.policies.BasePolicy<br/>Abstract Policy Interface"]
        FEEDFORWARD["common.policies.FeedForwardPolicy<br/>MLP/CNN Base Implementation"]
        RECURRENT["common.policies.RecurrentActorCriticPolicy<br/>LSTM Policy Base"]
        DDPGPOL["ddpg.policies.DDPGPolicy<br/>Actor-Critic for DDPG"]
        DQNPOL["deepq.policies.DQNPolicy<br/>Q-Network Policy"]
    end
    
    subgraph "Environment Handling"  
        VECENV["common.vec_env.VecEnv<br/>Vectorized Environment Interface"]
        SUBPROC["common.vec_env.SubprocVecEnv<br/>Multi-process Parallel Execution"]
        DUMMY["common.vec_env.DummyVecEnv<br/>Sequential Execution"]
        MONITOR["common.monitor.Monitor<br/>Episode Statistics Wrapper"]
    end
    
    subgraph "Training Infrastructure"
        CALLBACKS["common.callbacks.BaseCallback<br/>Training Event Hooks"]
        LOGGER["common.logger<br/>TensorBoard/CSV/JSON Logging"]
        EVALUATION["common.evaluation.evaluate_policy<br/>Policy Performance Assessment"]
    end
    
    BASEPOLICY --> FEEDFORWARD
    BASEPOLICY --> RECURRENT
    BASEPOLICY --> DDPGPOL
    BASEPOLICY --> DQNPOL
    
    VECENV --> SUBPROC
    VECENV --> DUMMY
    
    MONITOR --> LOGGER
    CALLBACKS --> LOGGER
```

### Key Infrastructure Classes

- **`BaseRLModel`**: Abstract base class providing common interface for all algorithms
- **`VecEnv`**: Vectorized environment abstraction enabling parallel environment execution
- **`Monitor`**: Environment wrapper for episode statistics collection and logging
- **`BaseCallback`**: Extensible callback system for training monitoring and control

Sources: [README.md:241-305](), [docs/guide/vec_envs.rst](), [docs/guide/callbacks.rst]()

## Package Dependencies and Setup

The stable-baselines package requires specific dependency management due to TensorFlow compatibility constraints and optional MPI functionality.

### Core Dependencies

```mermaid
graph TD
    subgraph "Required Dependencies"
        GYM["gym[atari,classic_control]==0.19.0<br/>Environment Interface"]
        TF["tensorflow>=1.8.0,<2.0.0<br/>Deep Learning Framework"]
        SCIPY["scipy<br/>Scientific Computing"]
        NUMPY["numpy<br/>Numerical Operations"]
        OPENCV["opencv-python<br/>Image Processing"]
    end
    
    subgraph "Optional Dependencies"
        MPI4PY["mpi4py<br/>Multi-Processing Interface"]
        PYTEST["pytest + pytest-cov<br/>Testing Framework"]  
        SPHINX["sphinx + sphinx-rtd-theme<br/>Documentation"]
    end
    
    subgraph "Auto-Detection Logic"
        GPU_CHECK["GPU Detection<br/>nvidia-smi command"]
        TF_CHECK["TensorFlow Version Check<br/>>=1.8.0 requirement"]
    end
    
    GYM --> TF
    TF --> GPU_CHECK
    GPU_CHECK --> TF_CHECK
    MPI4PY --> MPI4PY
```

### Installation Configuration

The setup process includes automatic TensorFlow variant selection based on GPU availability:

- **CPU Installation**: `tensorflow>=1.8.0,<2.0.0` 
- **GPU Installation**: `tensorflow-gpu>=1.8.0,<2.0.0` (when NVIDIA GPU detected)
- **MPI Support**: Optional `mpi4py` dependency for distributed algorithms

Sources: [setup.py:16-45](), [setup.py:126-152](), [README.md:68-102]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/guide/algos.rst](docs/guide/algos.rst)
- [docs/guide/examples.rst](docs/guide/examples.rst)
- [docs/guide/install.rst](docs/guide/install.rst)
- [docs/index.rst](docs/index.rst)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/run_docker_cpu.sh](scripts/run_docker_cpu.sh)
- [scripts/run_docker_gpu.sh](scripts/run_docker_gpu.sh)

</details>



This document provides an overview of how to get started with Stable Baselines, covering the essential concepts, installation approaches, and basic workflow for training reinforcement learning agents. This page introduces the core system architecture and guides you through your first steps.

For detailed installation instructions including platform-specific considerations and Docker setup, see [Installation](#2.1). For complete examples and advanced usage patterns, see [Basic Usage](#2.2).

## What is Stable Baselines

Stable Baselines is an improved implementation of reinforcement learning algorithms based on OpenAI Baselines. It provides a unified, sklearn-like interface for training RL agents with state-of-the-art algorithms including PPO2, A2C, DQN, DDPG, SAC, TD3, and specialized extensions like HER and GAIL.

**Key Features:**
- Unified structure across all algorithms via `BaseRLModel`
- Comprehensive documentation and testing
- Support for custom environments and policies
- Vectorized environment processing
- TensorBoard integration and monitoring tools
- Docker containers for reproducible environments

**Important Note:** This package is in maintenance mode. For active development, use [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3).

Sources: [README.md:9-16](), [docs/index.rst:9-33]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserCode["User Code"]
        Examples["Example Scripts"]
    end
    
    subgraph "Algorithm Layer" 
        BaseRL["BaseRLModel<br/>Abstract Interface"]
        OnPolicy["On-Policy Algorithms<br/>PPO2, A2C, TRPO"]
        OffPolicy["Off-Policy Algorithms<br/>DQN, DDPG, SAC, TD3"]
        Extensions["Extensions<br/>HER, GAIL"]
    end
    
    subgraph "Policy Layer"
        BasePolicy["BasePolicy"]
        MlpPolicy["MlpPolicy"]
        CnnPolicy["CnnPolicy"] 
        LstmPolicy["LstmPolicy"]
        CustomPolicy["Custom Policies"]
    end
    
    subgraph "Environment Layer"
        GymEnv["gym.Env"]
        VecEnv["VecEnv Interface"]
        SubprocVec["SubprocVecEnv"]
        DummyVec["DummyVecEnv"]
        Wrappers["Environment Wrappers<br/>Monitor, VecNormalize"]
    end
    
    subgraph "Infrastructure Layer"
        Logger["Logger System"]
        Callbacks["Callbacks"]
        Utils["Utilities<br/>Results Plotter, Evaluation"]
    end
    
    UserCode --> BaseRL
    Examples --> BaseRL
    
    BaseRL --> OnPolicy
    BaseRL --> OffPolicy
    BaseRL --> Extensions
    
    OnPolicy --> BasePolicy
    OffPolicy --> BasePolicy
    Extensions --> BasePolicy
    
    BasePolicy --> MlpPolicy
    BasePolicy --> CnnPolicy
    BasePolicy --> LstmPolicy
    BasePolicy --> CustomPolicy
    
    BaseRL --> VecEnv
    GymEnv --> VecEnv
    VecEnv --> SubprocVec
    VecEnv --> DummyVec
    VecEnv --> Wrappers
    
    BaseRL --> Logger
    BaseRL --> Callbacks
    BaseRL --> Utils
```

This architecture provides a clean separation between algorithms, policies, environments, and infrastructure components, enabling flexible composition and extensibility.

Sources: [stable_baselines/__init__.py](), [README.md:159-183](), [docs/guide/algos.rst:15-30]()

## Basic Workflow and Code Entities

```mermaid
graph LR
    subgraph "Environment Setup"
        gym_make["gym.make()"]
        env_wrap["Environment Wrapping"]
        vec_env["VecEnv Creation"]
    end
    
    subgraph "Model Configuration" 
        policy_select["Policy Selection<br/>MlpPolicy, CnnPolicy"]
        algo_init["Algorithm Initialization<br/>PPO2(), DQN(), SAC()"]
        hyperparams["Hyperparameter Config"]
    end
    
    subgraph "Training Process"
        model_learn["model.learn(total_timesteps)"]
        callbacks_exec["Callback Execution"]
        logging["Logger.record()"]
    end
    
    subgraph "Model Usage"
        model_predict["model.predict(obs)"]
        model_save["model.save()"]
        model_load["Model.load()"]
    end
    
    subgraph "Evaluation"
        evaluate_policy["evaluate_policy()"]
        results_plot["results_plotter.plot_results()"]
        monitor_stats["Monitor Statistics"]
    end
    
    gym_make --> env_wrap
    env_wrap --> vec_env
    vec_env --> algo_init
    
    policy_select --> algo_init
    hyperparams --> algo_init
    
    algo_init --> model_learn
    model_learn --> callbacks_exec
    model_learn --> logging
    
    model_learn --> model_predict
    model_learn --> model_save
    model_save --> model_load
    
    model_predict --> evaluate_policy
    logging --> results_plot
    env_wrap --> monitor_stats
    monitor_stats --> results_plot
```

The workflow follows a standard pattern: environment setup → model configuration → training → evaluation/usage. Each step involves specific Stable Baselines classes and functions.

Sources: [README.md:109-142](), [docs/guide/examples.rst:58-89]()

## Prerequisites Overview

Stable Baselines requires specific system dependencies and Python packages:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.5+ with dev headers | Core runtime |
| TensorFlow | 1.8.0 - 1.15.0 | Neural network backend |
| OpenMPI | System package | Multi-processing for DDPG, PPO1, TRPO, GAIL |
| CMake | System package | Building dependencies |
| zlib | System package | Compression support |

**Platform-Specific Dependencies:**
- **Ubuntu**: `cmake libopenmpi-dev python3-dev zlib1g-dev`
- **macOS**: `cmake openmpi` (via Homebrew)
- **Windows**: Anaconda recommended, MPI for Windows optional

Sources: [README.md:68-89](), [docs/guide/install.rst:6-46]()

## Installation Methods

Stable Baselines offers multiple installation approaches:

### 1. PyPI Installation (Recommended for most users)
```bash
# Full installation with MPI support
pip install stable-baselines[mpi]

# Basic installation without MPI
pip install stable-baselines
```

### 2. Docker Installation (Recommended for consistent environments)
```bash
# CPU-only image
docker pull stablebaselines/stable-baselines-cpu

# GPU-enabled image  
docker pull stablebaselines/stable-baselines
```

### 3. Development Installation
```bash
git clone https://github.com/hill-a/stable-baselines
cd stable-baselines
pip install -e .[docs,tests,mpi]
```

The MPI installation includes algorithms that use multi-processing: DDPG, GAIL, PPO1, and TRPO. The basic installation supports PPO2, A2C, DQN, SAC, TD3, ACER, ACKTR, and HER.

Sources: [README.md:91-102](), [docs/guide/install.rst:56-100]()

## Quick Start Example

Here's the minimal code to train and use a PPO2 agent:

```python
import gym
from stable_baselines.common.policies import MlpPolicy
from stable_baselines import PPO2

# Environment setup
env = gym.make('CartPole-v1')

# Model creation and training
model = PPO2(MlpPolicy, env, verbose=1)
model.learn(total_timesteps=10000)

# Model usage
obs = env.reset()
for i in range(1000):
    action, _states = model.predict(obs)
    obs, rewards, dones, info = env.step(action)
    env.render()
```

This example demonstrates the core classes:
- `MlpPolicy`: Multi-layer perceptron policy network
- `PPO2`: Proximal Policy Optimization algorithm
- `model.learn()`: Training method
- `model.predict()`: Action prediction method

Sources: [README.md:109-132]()

## Available Algorithms and Capabilities

| Algorithm | Type | Continuous Actions | Discrete Actions | Recurrent | Multi-Processing |
|-----------|------|-------------------|------------------|-----------|------------------|
| PPO2 | On-Policy | ✓ | ✓ | ✓ | ✓ |
| A2C | On-Policy | ✓ | ✓ | ✓ | ✓ |
| DQN | Off-Policy | ✗ | ✓ | ✗ | ✗ |
| DDPG | Off-Policy | ✓ | ✗ | ✗ | ✓ (MPI) |
| SAC | Off-Policy | ✓ | ✗ | ✗ | ✗ |
| TD3 | Off-Policy | ✓ | ✗ | ✗ | ✗ |
| HER | Extension | ✓ | ✓ | ✗ | ✗ |
| GAIL | Extension | ✓ | ✓ | ✗ | ✓ (MPI) |

**Policy Types:**
- `MlpPolicy`: Feed-forward networks for vector observations
- `CnnPolicy`: Convolutional networks for image observations  
- `LstmPolicy`: Recurrent networks for sequence data
- Custom policies: User-defined architectures

Sources: [README.md:161-180](), [docs/guide/algos.rst:15-30]()

## Environment Integration

Stable Baselines supports various environment configurations:

```mermaid
graph TD
    subgraph "Environment Types"
        Standard["Standard gym.Env"]
        Atari["Atari Games<br/>make_atari_env()"]
        Custom["Custom Environments"] 
        GoalEnv["Goal-Conditioned<br/>gym.GoalEnv"]
    end
    
    subgraph "Vectorization"
        DummyVecEnv["DummyVecEnv<br/>Sequential Processing"]
        SubprocVecEnv["SubprocVecEnv<br/>Parallel Processing"]
    end
    
    subgraph "Wrappers"
        Monitor["Monitor<br/>Episode Statistics"] 
        VecNormalize["VecNormalize<br/>Observation/Reward Scaling"]
        VecFrameStack["VecFrameStack<br/>Frame History"]
    end
    
    Standard --> DummyVecEnv
    Standard --> SubprocVecEnv
    Atari --> SubprocVecEnv
    Custom --> DummyVecEnv
    GoalEnv --> DummyVecEnv
    
    DummyVecEnv --> Monitor
    SubprocVecEnv --> Monitor
    Monitor --> VecNormalize
    VecNormalize --> VecFrameStack
```

Most algorithms automatically wrap single environments with `DummyVecEnv`. For multi-processing, use `SubprocVecEnv` or the `make_vec_env()` helper function.

Sources: [docs/guide/examples.rst:103-147](), [stable_baselines/common/vec_env/]()

## Next Steps

1. **Installation**: Follow the detailed [Installation](#2.1) guide for your platform
2. **Basic Usage**: Explore comprehensive examples in [Basic Usage](#2.2)
3. **Algorithm Selection**: Review [Core Algorithms](#3) for algorithm-specific guidance
4. **Environment Setup**: Learn about [Environment Management](#5) for custom environments
5. **Training Monitoring**: Set up [Training and Monitoring](#6) for tracking progress

For immediate experimentation, try the [Google Colab notebooks](https://github.com/Stable-Baselines-Team/rl-colab-notebooks) which provide ready-to-run examples in a browser environment.

Sources: [README.md:145-157](), [docs/guide/examples.rst:6-31]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/guide/install.rst](docs/guide/install.rst)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/run_docker_cpu.sh](scripts/run_docker_cpu.sh)
- [scripts/run_docker_gpu.sh](scripts/run_docker_gpu.sh)
- [scripts/run_tests.sh](scripts/run_tests.sh)
- [setup.cfg](setup.cfg)
- [tests/test_tensorboard.py](tests/test_tensorboard.py)

</details>



This document provides comprehensive installation instructions for stable-baselines, covering system prerequisites, multiple installation methods, and Docker containerization options. The installation process varies depending on your intended use case, from basic usage to development contributions.

For information about basic usage after installation, see [Basic Usage](#2.2). For development workflow and testing setup, see [Testing Framework](#7.1).

## Prerequisites and System Requirements

Stable-baselines requires Python 3.5 or higher with development headers, plus several system-level dependencies. The library supports TensorFlow versions 1.8.0 to 1.15.0 and does not work with TensorFlow 2.0+.

### Required System Dependencies

The core system packages required across all platforms include:

- **Python 3.5+** with development headers
- **CMake** for building native extensions
- **OpenMPI** for distributed algorithms (optional but recommended)
- **zlib** for compression support

### Platform-Specific Installation

**Ubuntu/Debian Systems:**
```bash
sudo apt-get update && sudo apt-get install cmake libopenmpi-dev python3-dev zlib1g-dev
```

**macOS with Homebrew:**
```bash
brew install cmake openmpi
```

**Windows 10:**
Windows users should use Anaconda for package management. MPI support requires installing [Microsoft MPI](https://www.microsoft.com/en-us/download/details.aspx?id=57467) separately.

Sources: [docs/guide/install.rst:9-52]()

## Installation Methods

### Standard Installation Decision Tree

```mermaid
flowchart TD
    START["Start Installation"] --> DECIDE["Choose Installation Method"]
    
    DECIDE --> STABLE["Stable Release"]
    DECIDE --> BLEEDING["Bleeding Edge"]
    DECIDE --> DEV["Development"]
    DECIDE --> DOCKER["Docker"]
    
    STABLE --> MPI_DECIDE["Need MPI Algorithms?<br/>(GAIL, DDPG, TRPO, PPO1)"]
    MPI_DECIDE -->|Yes| MPI_INSTALL["pip install stable-baselines[mpi]"]
    MPI_DECIDE -->|No| NO_MPI_INSTALL["pip install stable-baselines"]
    
    BLEEDING --> GIT_INSTALL["pip install git+https://github.com/hill-a/stable-baselines"]
    
    DEV --> CLONE["git clone + pip install -e .[docs,tests,mpi]"]
    
    DOCKER --> DOCKER_DECIDE["CPU or GPU?"]
    DOCKER_DECIDE -->|CPU| CPU_DOCKER["docker pull stablebaselines/stable-baselines-cpu"]
    DOCKER_DECIDE -->|GPU| GPU_DOCKER["docker pull stablebaselines/stable-baselines"]
    
    MPI_INSTALL --> VERIFY["Verify Installation"]
    NO_MPI_INSTALL --> VERIFY
    GIT_INSTALL --> VERIFY
    CLONE --> VERIFY
    CPU_DOCKER --> VERIFY
    GPU_DOCKER --> VERIFY
```

### Stable Release Installation

The stable release provides the most tested version of stable-baselines. Choose between MPI and non-MPI variants based on your algorithm requirements.

**With MPI Support (Full Algorithm Suite):**
```bash
pip install stable-baselines[mpi]
```

**Without MPI (Core Algorithms Only):**
```bash
pip install stable-baselines
```

The MPI variant supports `GAIL`, `DDPG`, `TRPO`, and `PPO1` algorithms that use parallel training. The non-MPI installation excludes these algorithms but avoids potential TensorFlow-OpenMPI conflicts.

**Disabling MPI After Installation:**
```bash
pip uninstall mpi4py
```

Sources: [docs/guide/install.rst:56-75]()

### Development Installation

For contributors or users who need the latest features, install from source with development dependencies:

```bash
git clone https://github.com/hill-a/stable-baselines && cd stable-baselines
pip install -e .[docs,tests,mpi]
```

This installs the package in editable mode with documentation building, testing, and MPI support.

**Bleeding-Edge Installation:**
```bash
pip install git+https://github.com/hill-a/stable-baselines
```

Sources: [docs/guide/install.rst:82-101]()

## Docker Installation and Setup

### Docker Image Architecture

```mermaid
graph TD
    subgraph "Base Images"
        UBUNTU["ubuntu:16.04<br/>CPU Base"]
        NVIDIA["nvidia/cuda:9.0-cudnn7-runtime-ubuntu16.04<br/>GPU Base"]
    end
    
    subgraph "Stable-Baselines Images"
        CPU_IMAGE["stablebaselines/stable-baselines-cpu<br/>Development Environment"]
        GPU_IMAGE["stablebaselines/stable-baselines<br/>GPU Development Environment"]
    end
    
    subgraph "Image Components"
        SYSTEM_DEPS["System Dependencies<br/>cmake, libopenmpi-dev, python3-dev<br/>zlib1g-dev, git, curl, jq"]
        PYTHON_ENV["Python Virtual Environment<br/>pip, virtualenv, stable-baselines[mpi,tests,docs]"]
        CODACY["Codacy Coverage Reporter<br/>codacy-coverage-reporter.jar"]
    end
    
    subgraph "Build Process"
        BUILD_SCRIPT["scripts/build_docker.sh"]
        DOCKERFILE["Dockerfile"]
        MAKEFILE["Makefile docker targets"]
    end
    
    UBUNTU --> CPU_IMAGE
    NVIDIA --> GPU_IMAGE
    
    CPU_IMAGE --> SYSTEM_DEPS
    GPU_IMAGE --> SYSTEM_DEPS
    
    SYSTEM_DEPS --> PYTHON_ENV
    PYTHON_ENV --> CODACY
    
    BUILD_SCRIPT --> DOCKERFILE
    MAKEFILE --> BUILD_SCRIPT
```

### Pre-built Docker Images

**CPU-Only Image:**
```bash
docker pull stablebaselines/stable-baselines-cpu
```

**GPU-Enabled Image:**
```bash
docker pull stablebaselines/stable-baselines
```

The GPU image requires `nvidia-docker` for GPU access. Both images include all development dependencies and testing tools.

### Building Custom Docker Images

**Using Makefile:**
```bash
make docker-cpu    # Build CPU image
make docker-gpu    # Build GPU image  
make docker        # Build both variants
```

**Direct Build Commands:**
```bash
./scripts/build_docker.sh                    # CPU image
USE_GPU=True ./scripts/build_docker.sh       # GPU image
```

Sources: [Dockerfile:1-48](), [scripts/build_docker.sh:1-23](), [Makefile:21-29]()

### Docker Container Execution

```mermaid
graph LR
    subgraph "Host System"
        HOST_CODE["Local Codebase<br/>stable-baselines/"]
        HOST_LOGS["Log Directory"]
    end
    
    subgraph "Docker Container"
        CONTAINER_CODE["/root/code/stable-baselines/<br/>Mounted Volume"]
        VENV["/root/venv/<br/>Python Environment"]
        EXEC["Command Execution<br/>pytest, training, etc."]
    end
    
    subgraph "Network & IPC"
        NETWORK["--network host<br/>Host Network Access"]
        IPC["--ipc=host<br/>Shared Memory"]
    end
    
    HOST_CODE -->|Mount Bind| CONTAINER_CODE
    CONTAINER_CODE --> VENV
    VENV --> EXEC
    
    NETWORK --> EXEC
    IPC --> EXEC
```

**Running CPU Container:**
```bash
./scripts/run_docker_cpu.sh pytest tests/
```

**Running GPU Container:**
```bash
./scripts/run_docker_gpu.sh pytest tests/
```

**Manual Container Execution:**
```bash
docker run -it --rm --network host --ipc=host \
  --mount src=$(pwd),target=/root/code/stable-baselines,type=bind \
  stablebaselines/stable-baselines-cpu \
  bash -c 'cd /root/code/stable-baselines/ && pytest tests/'
```

The container mounts the local codebase, enabling development and testing with consistent environment isolation.

Sources: [docs/guide/install.rst:149-194](), [scripts/run_docker_cpu.sh:1-12](), [scripts/run_docker_gpu.sh:1-20]()

## Continuous Integration Setup

The project uses Docker-based CI through Travis CI, demonstrating production deployment patterns:

```mermaid
graph TD
    subgraph "Travis CI Pipeline"
        TRIGGER["Git Push/PR"] --> PULL["docker pull stablebaselines/stable-baselines-cpu:v2.10.0"]
        PULL --> PARALLEL["Parallel Test Execution"]
        
        PARALLEL --> TEST_A["Unit Tests a-h<br/>./scripts/run_tests_travis.sh"]
        PARALLEL --> TEST_B["Unit Tests i-l"]  
        PARALLEL --> TEST_C["Unit Tests m-sa"]
        PARALLEL --> TEST_D["Unit Tests sb-z"]
        PARALLEL --> TEST_E["Determinism Tests"]
        
        PARALLEL --> DOCS["Sphinx Documentation<br/>make clean && make html"]
        PARALLEL --> TYPE["Type Checking<br/>pytype --version && pytype"]
        
        TEST_A --> CODACY["Codacy Coverage Report"]
        TEST_B --> CODACY
        TEST_C --> CODACY  
        TEST_D --> CODACY
        TEST_E --> CODACY
    end
    
    subgraph "Docker Environment"
        IMAGE["stablebaselines/stable-baselines-cpu:v2.10.0"]
        MOUNT["Mount Source Code<br/>/root/code/stable-baselines"]
        VENV_PATH["/root/venv/bin in PATH"]
    end
    
    PULL --> IMAGE
    IMAGE --> MOUNT
    MOUNT --> VENV_PATH
```

The CI configuration demonstrates proper Docker usage patterns for testing and deployment.

Sources: [.travis.yml:1-53]()

## Installation Verification

### Basic Import Test
```python
import stable_baselines
from stable_baselines import PPO2, DQN, A2C

# Check version
print(stable_baselines.__version__)
```

### Algorithm Availability Check
```python
# Test MPI-dependent algorithms (if installed with MPI)
try:
    from stable_baselines import TRPO, PPO1, GAIL
    print("MPI algorithms available")
except ImportError:
    print("MPI algorithms not available")
```

### Environment Test
```python
from stable_baselines import PPO2
from stable_baselines.common.policies import MlpPolicy

# Quick training test
model = PPO2(MlpPolicy, 'CartPole-v1', verbose=1)
model.learn(total_timesteps=1000)
```

## Troubleshooting

### Common Installation Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| TensorFlow Version | `ImportError` or version conflicts | Install TensorFlow 1.8.0-1.15.0 manually |
| MPI Dependencies | `TRPO`/`PPO1` import failures | Install with `[mpi]` extra or install `mpi4py` |
| Windows DLL Issues | Atari environment errors | Install Visual C++ redistributables |
| Docker GPU Access | CUDA not available in container | Install `nvidia-docker` and use GPU image |
| Permission Errors | Docker mount failures | Check file permissions and Docker daemon access |

### Dependency Conflicts

The setup configuration handles common dependency conflicts through filtering:

- TensorFlow deprecation warnings are suppressed
- Gym parameter loading warnings are filtered
- Python hash randomization is disabled for deterministic testing

Sources: [setup.cfg:5-19](), [docs/guide/install.rst:77-80]()

### Docker Proxy Configuration

For corporate environments with proxies, additional build arguments are required:

```bash
docker build \
  --network=host \
  --build-arg HTTP_PROXY=http://your.proxy.fr:8080/ \
  --build-arg HTTPS_PROXY=https://your.proxy.fr:8080/ \
  -t custom-stable-baselines .
```

Sources: [docs/guide/install.rst:142-148]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/guide/algos.rst](docs/guide/algos.rst)
- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/guide/examples.rst](docs/guide/examples.rst)
- [docs/index.rst](docs/index.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



## Purpose and Scope

This page demonstrates the fundamental workflow for training and using reinforcement learning models in stable-baselines. It covers the essential steps from environment creation to model training and inference using common algorithms like PPO2 and DQN.

For installation instructions, see [Installation](#2.1). For comprehensive algorithm details and advanced features, see [Core Algorithms](#3). For environment management and vectorization, see [Environment Management](#5).

## Basic Workflow

The typical stable-baselines workflow follows a standardized pattern that applies across all algorithms:

```mermaid
graph TD
    ENV["`**gym.make()**
    Create Environment`"]
    MODEL["`**Algorithm(policy, env)**
    Initialize Model`"]
    TRAIN["`**model.learn()**
    Train Model`"]
    PREDICT["`**model.predict()**
    Get Actions`"]
    SAVE["`**model.save()**
    Save Model`"]
    LOAD["`**Algorithm.load()**
    Load Model`"]
    
    ENV --> MODEL
    MODEL --> TRAIN
    TRAIN --> PREDICT
    TRAIN --> SAVE
    SAVE --> LOAD
    LOAD --> PREDICT
    
    classDef workflow fill:#f9f9f9,stroke:#333,stroke-width:2px
    class ENV,MODEL,TRAIN,PREDICT,SAVE,LOAD workflow
```

**Sources:** [README.md:105-141](), [docs/guide/examples.rst:34-89]()

## Quick Start Examples

### PPO2 on CartPole

The simplest way to get started is with PPO2 on the CartPole environment:

```python
import gym
from stable_baselines.common.policies import MlpPolicy
from stable_baselines import PPO2

# Create environment
env = gym.make('CartPole-v1')

# Create model
model = PPO2(MlpPolicy, env, verbose=1)

# Train the model
model.learn(total_timesteps=10000)

# Use the trained model
obs = env.reset()
for i in range(1000):
    action, _states = model.predict(obs)
    obs, rewards, dones, info = env.step(action)
    env.render()
env.close()
```

For even simpler usage, you can use the one-liner approach:

```python
from stable_baselines import PPO2
model = PPO2('MlpPolicy', 'CartPole-v1').learn(10000)
```

**Sources:** [README.md:109-141](), [docs/guide/examples.rst:58-89]()

### DQN on LunarLander

For discrete action spaces with more complex environments:

```python
import gym
from stable_baselines import DQN
from stable_baselines.common.evaluation import evaluate_policy

# Create environment
env = gym.make('LunarLander-v2')

# Create and train DQN model
model = DQN('MlpPolicy', env, learning_rate=1e-3, prioritized_replay=True, verbose=1)
model.learn(total_timesteps=int(2e5))

# Evaluate the trained model
mean_reward, std_reward = evaluate_policy(model, model.get_env(), n_eval_episodes=10)

# Save and load
model.save("dqn_lunar")
model = DQN.load("dqn_lunar")
```

**Sources:** [docs/guide/examples.rst:58-89](), [docs/modules/dqn.rst:63-86]()

## Core Components Architecture

The stable-baselines library is built around several key components that work together:

```mermaid
graph TB
    subgraph "Policy Networks"
        MLPPOLICY["`**MlpPolicy**
        stable_baselines.common.policies`"]
        CNNPOLICY["`**CnnPolicy** 
        stable_baselines.common.policies`"]
        CUSTOMPOLICY["`**Custom Policies**
        User-defined`"]
    end
    
    subgraph "RL Algorithms"
        PPO2["`**PPO2**
        stable_baselines.PPO2`"]
        DQN["`**DQN**
        stable_baselines.DQN`"]
        SAC["`**SAC**
        stable_baselines.SAC`"]
        DDPG["`**DDPG**
        stable_baselines.DDPG`"]
    end
    
    subgraph "Environment Interface"
        GYMENV["`**gym.Env**
        OpenAI Gym Environment`"]
        VECENV["`**VecEnv**
        stable_baselines.common.vec_env`"]
        DUMMYVEC["`**DummyVecEnv**
        Single-process wrapper`"]
    end
    
    subgraph "Training & Evaluation"
        LEARN["`**learn()**
        Training method`"]
        PREDICT["`**predict()**
        Inference method`"]
        EVALUATE["`**evaluate_policy()**
        stable_baselines.common.evaluation`"]
    end
    
    MLPPOLICY --> PPO2
    MLPPOLICY --> DQN
    CNNPOLICY --> PPO2
    CUSTOMPOLICY --> PPO2
    
    GYMENV --> DUMMYVEC
    DUMMYVEC --> VECENV
    VECENV --> PPO2
    GYMENV --> DQN
    
    PPO2 --> LEARN
    DQN --> LEARN
    PPO2 --> PREDICT
    DQN --> PREDICT
    
    PPO2 --> EVALUATE
    DQN --> EVALUATE
```

**Sources:** [stable_baselines/__init__.py](), [stable_baselines/common/policies.py](), [stable_baselines/common/vec_env/__init__.py]()

## Essential Classes and Methods

### BaseRLModel Interface

All stable-baselines algorithms inherit from `BaseRLModel` and provide a consistent interface:

| Method | Purpose |
|--------|---------|
| `learn(total_timesteps)` | Train the model for specified timesteps |
| `predict(observation)` | Get action from trained model |
| `save(path)` | Save model to disk |
| `load(path)` | Load model from disk |
| `get_env()` | Get the training environment |
| `set_env(env)` | Change the environment |

**Sources:** [stable_baselines/common/base_class.py]()

### Policy Types

| Policy Class | Use Case | Input Types |
|-------------|----------|-------------|
| `MlpPolicy` | Simple vector observations | Box, Discrete spaces |
| `CnnPolicy` | Image-based observations | Box (image) spaces |
| `LstmPolicy` | Sequential/recurrent policies | Any space with memory |

**Sources:** [stable_baselines/common/policies.py](), [docs/guide/custom_policy.rst:6-7]()

## Common Usage Patterns

### Training and Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Model as "RL Algorithm"
    participant Env as "Environment"
    participant Eval as "evaluate_policy"
    
    User->>Model: model.learn(total_timesteps)
    loop Training Steps
        Model->>Env: env.step(action)
        Env->>Model: obs, reward, done, info
    end
    
    User->>Eval: evaluate_policy(model, env)
    loop Evaluation Episodes
        Eval->>Model: model.predict(obs)
        Model->>Eval: action
        Eval->>Env: env.step(action)
        Env->>Eval: obs, reward, done, info
    end
    Eval->>User: mean_reward, std_reward
    
    User->>Model: model.save(path)
```

**Sources:** [docs/guide/examples.rst:58-89](), [stable_baselines/common/evaluation.py]()

### Save and Load Pattern

Models can be saved and loaded with automatic parameter preservation:

```python
# Save model
model.save("my_model")

# Load model (recreates from scratch)
model = PPO2.load("my_model")

# Load with different environment
new_env = gym.make('CartPole-v1')
model = PPO2.load("my_model", env=new_env)
```

The `load()` method recreates the model architecture and loads trained parameters. For faster parameter-only loading, use `load_parameters()` on an existing model instance.

**Sources:** [docs/guide/examples.rst:54-56](), [stable_baselines/common/base_class.py]()

### Environment Auto-wrapping

Stable-baselines automatically handles environment vectorization:

```python
# These are equivalent:
model = PPO2(MlpPolicy, 'CartPole-v1')

# Manual approach:
env = gym.make('CartPole-v1')
env = DummyVecEnv([lambda: env])
model = PPO2(MlpPolicy, env)
```

PPO2 and other vectorized algorithms automatically wrap single environments in `DummyVecEnv` when needed.

**Sources:** [README.md:117-120](), [stable_baselines/ppo2/ppo2.py]()

---

# Page: Core Algorithms

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stable_baselines/a2c/a2c.py](stable_baselines/a2c/a2c.py)
- [stable_baselines/acer/acer_simple.py](stable_baselines/acer/acer_simple.py)
- [stable_baselines/acktr/acktr.py](stable_baselines/acktr/acktr.py)
- [stable_baselines/common/base_class.py](stable_baselines/common/base_class.py)
- [stable_baselines/ddpg/ddpg.py](stable_baselines/ddpg/ddpg.py)
- [stable_baselines/deepq/dqn.py](stable_baselines/deepq/dqn.py)
- [stable_baselines/ppo1/pposgd_simple.py](stable_baselines/ppo1/pposgd_simple.py)
- [stable_baselines/ppo2/ppo2.py](stable_baselines/ppo2/ppo2.py)
- [stable_baselines/sac/sac.py](stable_baselines/sac/sac.py)
- [stable_baselines/td3/td3.py](stable_baselines/td3/td3.py)
- [stable_baselines/trpo_mpi/trpo_mpi.py](stable_baselines/trpo_mpi/trpo_mpi.py)

</details>



This page provides a comprehensive overview of the reinforcement learning algorithms implemented in stable-baselines. The library implements a wide range of state-of-the-art algorithms divided into two main categories: on-policy and off-policy methods. For information about policy networks used by these algorithms, see [Policy Networks](#4). For details about environment management and vectorization, see [Environment Management](#5).

## Algorithm Architecture

All algorithms in stable-baselines inherit from a common base class hierarchy that provides standardized interfaces for training, prediction, and model management.

### Base Class Hierarchy

```mermaid
graph TD
    BaseRLModel["BaseRLModel<br/>Abstract Base Class"]
    ActorCriticRLModel["ActorCriticRLModel<br/>On-Policy Base"]
    OffPolicyRLModel["OffPolicyRLModel<br/>Off-Policy Base"]
    
    PPO2["PPO2<br/>Proximal Policy Optimization"]
    A2C["A2C<br/>Advantage Actor-Critic"]
    TRPO["TRPO<br/>Trust Region Policy Optimization"]
    PPO1["PPO1<br/>PPO with MPI"]
    ACER["ACER<br/>Actor-Critic with Experience Replay"]
    ACKTR["ACKTR<br/>Actor-Critic using Kronecker-Factored Trust Region"]
    
    DQN["DQN<br/>Deep Q-Network"]
    DDPG["DDPG<br/>Deep Deterministic Policy Gradient"]
    SAC["SAC<br/>Soft Actor-Critic"]
    TD3["TD3<br/>Twin Delayed Deep Deterministic Policy Gradient"]
    
    BaseRLModel --> ActorCriticRLModel
    BaseRLModel --> OffPolicyRLModel
    
    ActorCriticRLModel --> PPO2
    ActorCriticRLModel --> A2C
    ActorCriticRLModel --> TRPO
    ActorCriticRLModel --> PPO1
    ActorCriticRLModel --> ACER
    ActorCriticRLModel --> ACKTR
    
    OffPolicyRLModel --> DQN
    OffPolicyRLModel --> DDPG
    OffPolicyRLModel --> SAC
    OffPolicyRLModel --> TD3
```

**Sources:** [stable_baselines/common/base_class.py:25-42](), [stable_baselines/ppo2/ppo2.py:16](), [stable_baselines/ddpg/ddpg.py:141](), [stable_baselines/deepq/dqn.py:16]()

The `BaseRLModel` class defines the core interface that all algorithms must implement:

| Method | Purpose |
|--------|---------|
| `learn()` | Main training loop |
| `predict()` | Action selection for trained models |
| `save()` / `load()` | Model persistence |
| `setup_model()` | Algorithm-specific network construction |

### Training Loop Structure

Different algorithm types follow distinct training patterns based on their theoretical foundations:

```mermaid
graph LR
    subgraph "On-Policy Algorithms"
        OnPolicyEnv["Environment<br/>Interaction"] --> OnPolicyBuffer["Experience<br/>Collection"]
        OnPolicyBuffer --> OnPolicyTrain["Policy/Value<br/>Update"]
        OnPolicyTrain --> OnPolicyEnv
    end
    
    subgraph "Off-Policy Algorithms"
        OffPolicyEnv["Environment<br/>Interaction"] --> ReplayBuffer["ReplayBuffer<br/>Storage"]
        ReplayBuffer --> OffPolicySample["Batch<br/>Sampling"]
        OffPolicySample --> OffPolicyTrain["Q-Function/Policy<br/>Update"]
        OffPolicyTrain --> OffPolicyEnv
    end
```

**Sources:** [stable_baselines/common/runners.py](), [stable_baselines/common/buffers.py]()

## On-Policy Algorithms

On-policy algorithms learn from experience generated by the current policy. They typically use actors that collect trajectories and update both policy and value functions based on these trajectories.

### PPO2 (Proximal Policy Optimization)

`PPO2` is the main GPU-optimized implementation of Proximal Policy Optimization, designed for vectorized environments.

**Key Components:**
- **Policy Network**: Produces both action probabilities and state values
- **Clipped Surrogate Loss**: Prevents large policy updates via ratio clipping
- **Generalized Advantage Estimation (GAE)**: Balances bias-variance in advantage computation

```python
# Core loss computation in PPO2
ratio = tf.exp(self.old_neglog_pac_ph - neglogpac)
pg_losses = -self.advs_ph * ratio
pg_losses2 = -self.advs_ph * tf.clip_by_value(ratio, 1.0 - self.clip_range_ph, 1.0 + self.clip_range_ph)
self.pg_loss = tf.reduce_mean(tf.maximum(pg_losses, pg_losses2))
```

**Sources:** [stable_baselines/ppo2/ppo2.py:16-56](), [stable_baselines/ppo2/ppo2.py:180-184]()

### A2C (Advantage Actor-Critic)

`A2C` implements the synchronous version of A3C (Asynchronous Advantage Actor-Critic) using multiple parallel environments.

**Key Features:**
- **Actor-Critic Architecture**: Shared network producing policy and value outputs
- **N-step Bootstrap**: Uses n-step returns for value updates  
- **Entropy Regularization**: Encourages exploration through policy entropy

**Sources:** [stable_baselines/a2c/a2c.py:33-69](), [stable_baselines/a2c/a2c.py:151-158]()

### TRPO (Trust Region Policy Optimization)

`TRPO` constrains policy updates using KL divergence to ensure stable learning.

**Key Mechanisms:**
- **Conjugate Gradient**: Efficiently solves trust region constraint
- **Line Search**: Ensures constraint satisfaction and improvement
- **Natural Policy Gradients**: Uses Fisher Information Matrix

**Sources:** [stable_baselines/trpo_mpi/trpo_mpi.py:23-49](), [stable_baselines/trpo_mpi/trpo_mpi.py:384-404]()

### Algorithm Comparison

| Algorithm | Update Rule | Key Advantage | Best Use Case |
|-----------|-------------|---------------|---------------|
| PPO2 | Clipped ratios | Stable, simple | General purpose |
| A2C | Direct gradients | Fast, lightweight | Simple environments |
| TRPO | Trust region | Theoretical guarantees | Continuous control |
| ACER | Experience replay | Sample efficiency | Complex environments |

## Off-Policy Algorithms

Off-policy algorithms can learn from experience generated by different policies, typically using replay buffers to store and reuse past transitions.

### Deep Q-Network (DQN)

`DQN` learns action-value functions for discrete action spaces using experience replay and target networks.

**Core Components:**
- **Experience Replay**: `ReplayBuffer` stores transitions for batch sampling
- **Target Network**: Stabilizes learning with periodic updates
- **Double-Q Learning**: Reduces overestimation bias (when `double_q=True`)

```mermaid
graph LR
    Environment["env.step()"] --> ReplayBuffer["ReplayBuffer.add()"]
    ReplayBuffer --> Sampling["replay_buffer.sample()"]
    Sampling --> Training["_train_step()"]
    Training --> TargetUpdate["update_target()"]
    TargetUpdate --> Environment
```

**Sources:** [stable_baselines/deepq/dqn.py:16-56](), [stable_baselines/deepq/dqn.py:261-308]()

### DDPG (Deep Deterministic Policy Gradient)

`DDPG` extends DQN to continuous action spaces using deterministic policies and critic networks.

**Architecture:**
- **Actor Network**: Deterministic policy μ(s)
- **Critic Network**: Q-function Q(s,a)  
- **Target Networks**: Both actor and critic have target counterparts
- **Ornstein-Uhlenbeck Noise**: Exploration in action space

**Sources:** [stable_baselines/ddpg/ddpg.py:141-198](), [stable_baselines/ddpg/ddpg.py:454-462]()

### SAC (Soft Actor-Critic)

`SAC` maximizes both reward and policy entropy for robust learning in continuous control.

**Key Innovations:**
- **Maximum Entropy Objective**: Balances reward and exploration
- **Automatic Temperature Tuning**: Learns entropy coefficient α
- **Twin Critics**: Uses two Q-functions to reduce overestimation

**Sources:** [stable_baselines/sac/sac.py:16-59](), [stable_baselines/sac/sac.py:213-248]()

### TD3 (Twin Delayed DDPG)

`TD3` improves upon DDPG with three key modifications for better performance.

**Improvements over DDPG:**
1. **Twin Critics**: Two Q-functions, use minimum for updates
2. **Delayed Policy Updates**: Update policy less frequently than critics  
3. **Target Policy Smoothing**: Add noise to target actions

**Sources:** [stable_baselines/td3/td3.py:16-57](), [stable_baselines/td3/td3.py:173-189]()

### Off-Policy Algorithm Comparison

| Algorithm | Action Space | Key Feature | Sample Efficiency |
|-----------|--------------|-------------|-------------------|
| DQN | Discrete | Experience replay | Medium |
| DDPG | Continuous | Deterministic policy | Medium |
| SAC | Continuous | Maximum entropy | High |
| TD3 | Continuous | Improved stability | High |

## Training Configuration

Each algorithm exposes key hyperparameters through its constructor:

```python
# PPO2 example
model = PPO2(
    policy=MlpPolicy,
    env=env,
    n_steps=128,        # Rollout length
    nminibatches=4,     # Training batch subdivision
    noptepochs=4,       # Training epochs per rollout
    cliprange=0.2       # Clipping parameter
)

# SAC example  
model = SAC(
    policy=MlpPolicy,
    env=env,
    buffer_size=50000,  # Replay buffer size
    tau=0.005,          # Target network update rate
    ent_coef='auto'     # Automatic entropy tuning
)
```

**Sources:** [stable_baselines/ppo2/ppo2.py:53-56](), [stable_baselines/sac/sac.py:61-67]()

---

# Page: On-Policy Algorithms

# On-Policy Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/a2c.rst](docs/modules/a2c.rst)
- [docs/modules/acer.rst](docs/modules/acer.rst)
- [docs/modules/acktr.rst](docs/modules/acktr.rst)
- [docs/modules/gail.rst](docs/modules/gail.rst)
- [docs/modules/ppo1.rst](docs/modules/ppo1.rst)
- [docs/modules/ppo2.rst](docs/modules/ppo2.rst)
- [docs/modules/trpo.rst](docs/modules/trpo.rst)
- [stable_baselines/a2c/a2c.py](stable_baselines/a2c/a2c.py)
- [stable_baselines/acer/acer_simple.py](stable_baselines/acer/acer_simple.py)
- [stable_baselines/ppo1/pposgd_simple.py](stable_baselines/ppo1/pposgd_simple.py)
- [stable_baselines/ppo2/ppo2.py](stable_baselines/ppo2/ppo2.py)
- [stable_baselines/trpo_mpi/trpo_mpi.py](stable_baselines/trpo_mpi/trpo_mpi.py)

</details>



On-policy algorithms learn directly from the current policy's experience without using replay buffers from past policies. This document covers the implementation and architecture of on-policy reinforcement learning algorithms in stable-baselines, including their common patterns, individual characteristics, and code organization.

For off-policy algorithms that learn from replay buffers, see [Off-Policy Algorithms](#3.2). For advanced extensions like imitation learning, see [Advanced Extensions](#3.3).

## Algorithm Categories and Inheritance

On-policy algorithms in stable-baselines inherit from the `ActorCriticRLModel` base class and share common architectural patterns while implementing different policy optimization strategies.

### Class Hierarchy

```mermaid
graph TD
    BaseRL["BaseRLModel<br/>Common Interface"] --> ActorCritic["ActorCriticRLModel<br/>On-Policy Base Class"]
    
    ActorCritic --> PPO2["PPO2<br/>Vectorized GPU Implementation"]
    ActorCritic --> PPO1["PPO1<br/>MPI-based Implementation"] 
    ActorCritic --> A2C["A2C<br/>Synchronous A3C"]
    ActorCritic --> TRPO["TRPO<br/>Trust Region Optimization"]
    ActorCritic --> ACER["ACER<br/>Experience Replay Extension"]
    ActorCritic --> ACKTR["ACKTR<br/>Kronecker-Factored Trust Region"]
    
    PPO2 --> PPO2Runner["Runner<br/>Environment Interaction"]
    A2C --> A2CRunner["A2CRunner<br/>Environment Interaction"]
    ACER --> ACERRunner["_Runner<br/>Environment Interaction"]
```

Sources: [stable_baselines/ppo2/ppo2.py:16](), [stable_baselines/a2c/a2c.py:33](), [stable_baselines/trpo_mpi/trpo_mpi.py:23](), [stable_baselines/acer/acer_simple.py:140](), [stable_baselines/ppo1/pposgd_simple.py:22]()

### Common Architecture Components

All on-policy algorithms share several key architectural components that handle policy networks, environment interaction, and training loops.

```mermaid
graph LR
    subgraph "Policy Networks"
        ActorCriticPolicy["ActorCriticPolicy<br/>Base Policy Interface"]
        MlpPolicy["MlpPolicy<br/>Multi-Layer Perceptron"]
        CnnPolicy["CnnPolicy<br/>Convolutional Networks"]
        LstmPolicy["LstmPolicy<br/>Recurrent Networks"]
    end
    
    subgraph "Environment Interaction"
        VecEnv["VecEnv<br/>Vectorized Environment"]
        Runner["AbstractEnvRunner<br/>Experience Collection"]
        Observations["obs, rewards, dones<br/>Environment Data"]
    end
    
    subgraph "Training Components"
        TrainStep["_train_step()<br/>Gradient Updates"]
        Learn["learn()<br/>Main Training Loop"]
        LossCalculation["Policy + Value Losses<br/>Objective Functions"]
    end
    
    ActorCriticPolicy --> MlpPolicy
    ActorCriticPolicy --> CnnPolicy  
    ActorCriticPolicy --> LstmPolicy
    
    VecEnv --> Runner
    Runner --> Observations
    
    Observations --> TrainStep
    TrainStep --> LossCalculation
    LossCalculation --> Learn
```

Sources: [stable_baselines/common/policies.py](), [stable_baselines/common/runners.py](), [stable_baselines/ppo2/ppo2.py:244-300](), [stable_baselines/a2c/a2c.py:198-242]()

## Core Algorithms

### PPO2 (Proximal Policy Optimization)

PPO2 is the primary GPU-optimized implementation using vectorized environments and clipped policy gradients.

**Key Features:**
- Vectorized environment support via `n_envs` parameter
- Clipped policy gradient with `cliprange` parameter  
- Generalized Advantage Estimation (GAE) with `lam` parameter
- Value function clipping via `cliprange_vf`

**Core Implementation:**
- Main class: `PPO2` [stable_baselines/ppo2/ppo2.py:16]()
- Training method: `_train_step()` [stable_baselines/ppo2/ppo2.py:244]()
- Environment runner: `Runner` [stable_baselines/ppo2/ppo2.py:442]()

```mermaid
graph LR
    subgraph "PPO2 Training Flow"
        RunnerRun["Runner.run()<br/>Collect n_steps Experience"]
        AdvantageCalc["GAE Calculation<br/>lambda=0.95"]
        MinibatchSplit["Split into nminibatches<br/>Default: 4"]
        PolicyUpdate["Clipped Policy Loss<br/>cliprange=0.2"]
        ValueUpdate["Value Function Loss<br/>vf_coef=0.5"]
        EntropyReg["Entropy Regularization<br/>ent_coef=0.01"]
    end
    
    RunnerRun --> AdvantageCalc
    AdvantageCalc --> MinibatchSplit
    MinibatchSplit --> PolicyUpdate
    MinibatchSplit --> ValueUpdate
    MinibatchSplit --> EntropyReg
```

Sources: [stable_baselines/ppo2/ppo2.py:306-411](), [stable_baselines/ppo2/ppo2.py:457-529]()

### A2C (Advantage Actor-Critic)

A2C implements synchronous advantage actor-critic with multiple parallel environments.

**Key Features:**
- Synchronous updates across all environments
- Simple advantage estimation: `rewards - values`
- RMSProp optimizer with learning rate scheduling
- Configurable number of steps per update via `n_steps`

**Core Implementation:**
- Main class: `A2C` [stable_baselines/a2c/a2c.py:33]()
- Training method: `_train_step()` [stable_baselines/a2c/a2c.py:198]()
- Environment runner: `A2CRunner` [stable_baselines/a2c/a2c.py:332]()

```mermaid
graph LR
    subgraph "A2C Training Flow"
        A2CRun["A2CRunner._run()<br/>Collect n_steps"]
        DiscountRewards["discount_with_dones()<br/>Compute Returns"]
        AdvCalc["advs = rewards - values<br/>Simple Advantage"]
        PolicyGrad["Policy Gradient Loss<br/>advs * neglogpac"]
        ValueLoss["Value Function MSE<br/>mse(value_flat, rewards)"]
        RMSPropUpdate["RMSProp Optimizer<br/>lr_schedule"]
    end
    
    A2CRun --> DiscountRewards
    DiscountRewards --> AdvCalc
    AdvCalc --> PolicyGrad
    AdvCalc --> ValueLoss
    PolicyGrad --> RMSPropUpdate
    ValueLoss --> RMSPropUpdate
```

Sources: [stable_baselines/a2c/a2c.py:248-303](), [stable_baselines/a2c/a2c.py:345-413](), [stable_baselines/a2c/a2c.py:16-30]()

### TRPO (Trust Region Policy Optimization)

TRPO uses trust region constraints to ensure stable policy updates through conjugate gradient optimization.

**Key Features:**
- KL divergence constraint via `max_kl` parameter
- Conjugate gradient for policy updates
- Fisher vector products for second-order optimization
- MPI-based distributed training

**Core Implementation:**
- Main class: `TRPO` [stable_baselines/trpo_mpi/trpo_mpi.py:23]()
- Conjugate gradient: `conjugate_gradient()` [stable_baselines/common/cg.py]()
- MPI utilities: `MpiAdam` [stable_baselines/common/mpi_adam.py]()

Sources: [stable_baselines/trpo_mpi/trpo_mpi.py:277-505](), [stable_baselines/trpo_mpi/trpo_mpi.py:384-416]()

### ACER (Actor-Critic with Experience Replay)

ACER extends actor-critic methods with off-policy experience replay while maintaining on-policy characteristics.

**Key Features:**
- Experience replay buffer via `buffer_size` parameter
- Importance sampling for off-policy corrections
- Q-retrace for value function updates
- Trust region optimization option

**Core Implementation:**
- Main class: `ACER` [stable_baselines/acer/acer_simple.py:140]()
- Q-retrace function: `q_retrace()` [stable_baselines/acer/acer_simple.py:50]()
- Experience buffer: `Buffer` [stable_baselines/acer/buffer.py]()

Sources: [stable_baselines/acer/acer_simple.py:185-508](), [stable_baselines/acer/acer_simple.py:50-79]()

## Algorithm Comparison

| Algorithm | Vectorization | MPI Support | Key Innovation | Default Parameters |
|-----------|---------------|-------------|----------------|-------------------|
| **PPO2** | ✓ | ❌ | Clipped policy gradients | `cliprange=0.2`, `n_steps=128` |
| **PPO1** | ❌ | ✓ | MPI-based clipping | `clip_param=0.2`, `timesteps_per_actorbatch=256` |
| **A2C** | ✓ | ❌ | Synchronous A3C | `n_steps=5`, `lr_schedule='constant'` |
| **TRPO** | ❌ | ✓ | Trust region constraints | `max_kl=0.01`, `cg_iters=10` |
| **ACER** | ✓ | ❌ | Experience replay | `replay_ratio=4`, `buffer_size=5000` |
| **ACKTR** | ✓ | ❌ | Kronecker-factored trust region | Natural gradients |

Sources: [stable_baselines/ppo2/ppo2.py:53-56](), [stable_baselines/a2c/a2c.py:66-69](), [stable_baselines/trpo_mpi/trpo_mpi.py:50-53](), [stable_baselines/acer/acer_simple.py:185-190]()

## Environment Runner Pattern

On-policy algorithms use runner classes to collect experience from environments in a standardized way.

### Runner Architecture

```mermaid
graph TD
    AbstractRunner["AbstractEnvRunner<br/>Base Runner Interface"] --> PPO2Runner["Runner<br/>PPO2 Experience Collection"]
    AbstractRunner --> A2CRunner["A2CRunner<br/>A2C Experience Collection"]
    AbstractRunner --> ACERRunner["_Runner<br/>ACER Experience Collection"]
    
    PPO2Runner --> GAE["GAE Computation<br/>mb_advs calculation"]
    A2CRunner --> DiscountRewards["discount_with_dones()<br/>Return calculation"]
    ACERRunner --> ExperienceBuffer["Buffer.put()<br/>Replay buffer storage"]
    
    subgraph "Shared Runner Methods"
        RunMethod["_run()<br/>Environment stepping"]
        ObsCollection["mb_obs, mb_rewards<br/>Experience collection"]
        StepExecution["env.step(actions)<br/>Environment interaction"]
    end
    
    PPO2Runner --> RunMethod
    A2CRunner --> RunMethod
    ACERRunner --> RunMethod
```

Sources: [stable_baselines/common/runners.py](), [stable_baselines/ppo2/ppo2.py:442-529](), [stable_baselines/a2c/a2c.py:332-413]()

### Experience Collection Flow

The standardized experience collection pattern across all on-policy algorithms:

1. **Environment Stepping**: `env.step(actions)` [stable_baselines/ppo2/ppo2.py:486]()
2. **Experience Storage**: `mb_obs.append()`, `mb_rewards.append()` [stable_baselines/ppo2/ppo2.py:477-502]()
3. **Advantage Calculation**: Algorithm-specific methods [stable_baselines/ppo2/ppo2.py:512-524]()
4. **Batch Preparation**: `swap_and_flatten()` [stable_baselines/ppo2/ppo2.py:533-541]()

## Training Loop Structure

All on-policy algorithms follow a consistent training loop pattern implemented in their `learn()` methods.

### Universal Training Pattern

```mermaid
graph LR
    subgraph "Training Loop Components"
        InitCallback["_init_callback()<br/>Setup callbacks"]
        SetupLearn["_setup_learn()<br/>Initialize training"]
        RunnerCollect["runner.run()<br/>Collect experience"]
        TrainStep["_train_step()<br/>Update parameters"]
        LogResults["logger.logkv()<br/>Record metrics"]
        CallbackCheck["callback.on_step()<br/>Check stopping"]
    end
    
    InitCallback --> SetupLearn
    SetupLearn --> RunnerCollect
    RunnerCollect --> TrainStep
    TrainStep --> LogResults
    LogResults --> CallbackCheck
    CallbackCheck --> RunnerCollect
```

**Key Methods:**
- Training entry: `learn(total_timesteps)` [stable_baselines/ppo2/ppo2.py:306]()
- Parameter updates: `_train_step()` [stable_baselines/ppo2/ppo2.py:244]()
- Experience collection: `runner.run()` [stable_baselines/ppo2/ppo2.py:340]()

Sources: [stable_baselines/ppo2/ppo2.py:306-411](), [stable_baselines/a2c/a2c.py:248-303](), [stable_baselines/trpo_mpi/trpo_mpi.py:277-505]()

---

# Page: Off-Policy Algorithms

# Off-Policy Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [stable_baselines/acktr/acktr.py](stable_baselines/acktr/acktr.py)
- [stable_baselines/common/base_class.py](stable_baselines/common/base_class.py)
- [stable_baselines/ddpg/ddpg.py](stable_baselines/ddpg/ddpg.py)
- [stable_baselines/deepq/dqn.py](stable_baselines/deepq/dqn.py)
- [stable_baselines/sac/sac.py](stable_baselines/sac/sac.py)
- [stable_baselines/td3/td3.py](stable_baselines/td3/td3.py)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



## Purpose and Scope

This document covers the off-policy reinforcement learning algorithms implemented in stable-baselines. Off-policy algorithms learn from experiences stored in replay buffers, allowing them to reuse past experiences and learn from data generated by different policies. The covered algorithms include DQN, DDPG, SAC, and TD3.

For information about on-policy algorithms that learn directly from current policy experiences, see [On-Policy Algorithms](#3.1). For advanced extensions like HER and GAIL, see [Advanced Extensions](#3.3).

## Off-Policy Algorithm Architecture

Off-policy algorithms in stable-baselines share a common architectural foundation built around experience replay and target networks. All off-policy algorithms inherit from the `OffPolicyRLModel` base class.

### Class Hierarchy

```mermaid
graph TD
    BaseRLModel["BaseRLModel<br/>stable_baselines.common.base_class"]
    OffPolicyRLModel["OffPolicyRLModel<br/>stable_baselines.common.base_class"]
    
    DQN["DQN<br/>stable_baselines.deepq.dqn"]
    DDPG["DDPG<br/>stable_baselines.ddpg.ddpg"]
    SAC["SAC<br/>stable_baselines.sac.sac"]
    TD3["TD3<br/>stable_baselines.td3.td3"]
    
    BaseRLModel --> OffPolicyRLModel
    OffPolicyRLModel --> DQN
    OffPolicyRLModel --> DDPG
    OffPolicyRLModel --> SAC
    OffPolicyRLModel --> TD3
```

Sources: [stable_baselines/common/base_class.py:25-97](), [stable_baselines/deepq/dqn.py:16](), [stable_baselines/ddpg/ddpg.py:141](), [stable_baselines/sac/sac.py:16](), [stable_baselines/td3/td3.py:16]()

### Core Components

Off-policy algorithms share several key components that enable learning from stored experiences:

#### Replay Buffer System

```mermaid
graph LR
    Environment["Environment<br/>gym.Env"]
    ReplayBuffer["ReplayBuffer<br/>stable_baselines.common.buffers"]
    PrioritizedReplayBuffer["PrioritizedReplayBuffer<br/>stable_baselines.common.buffers"]
    
    Algorithm["Off-Policy Algorithm<br/>DQN/DDPG/SAC/TD3"]
    
    Environment -->|"store_transition"| ReplayBuffer
    Environment -->|"store_transition"| PrioritizedReplayBuffer
    ReplayBuffer -->|"sample(batch_size)"| Algorithm
    PrioritizedReplayBuffer -->|"sample(batch_size, beta)"| Algorithm
    
    Algorithm -->|"replay_buffer_add"| ReplayBuffer
```

Sources: [stable_baselines/common/buffers.py](), [stable_baselines/deepq/dqn.py:163-174](), [stable_baselines/ddpg/ddpg.py:330](), [stable_baselines/sac/sac.py:139](), [stable_baselines/td3/td3.py:129]()

## Algorithm Implementations

### DQN (Deep Q-Network)

`DQN` handles discrete action spaces using Q-value estimation with experience replay and target networks.

| Feature | Implementation |
|---------|----------------|
| Action Space | Discrete only |
| Network Architecture | Q-function approximator |
| Extensions | Double-Q, Dueling, Prioritized Replay |
| Policy Class | `DQNPolicy` |

Key components:
- `build_train()` function constructs the training graph [stable_baselines/deepq/build_graph.py]()
- `act()` function for action selection with epsilon-greedy exploration
- `update_target()` for periodic target network updates

Sources: [stable_baselines/deepq/dqn.py:16-402](), [docs/modules/dqn.rst:6-226]()

### DDPG (Deep Deterministic Policy Gradient)

`DDPG` implements actor-critic methods for continuous action spaces with deterministic policies.

```mermaid
graph TD
    ProcessedObs["processed_obs<br/>tf.Tensor"]
    
    Actor["actor_tf<br/>policy_tf.make_actor()"]
    Critic["critic_tf<br/>policy_tf.make_critic()"]
    TargetActor["target_policy.make_actor()"]
    TargetCritic["target_policy.make_critic()"]
    
    ProcessedObs --> Actor
    ProcessedObs --> Critic
    ProcessedObs --> TargetActor
    ProcessedObs --> TargetCritic
    
    Actor -->|"deterministic_action"| Critic
    TargetActor -->|"target_action"| TargetCritic
    
    Critic -->|"actor_loss = -mean(critic_with_actor)"| ActorOptimizer["MpiAdam<br/>actor_optimizer"]
    Critic -->|"critic_loss = mse(target_q, critic)"| CriticOptimizer["MpiAdam<br/>critic_optimizer"]
```

Sources: [stable_baselines/ddpg/ddpg.py:141-802](), [stable_baselines/ddpg/ddpg.py:386-397](), [stable_baselines/ddpg/ddpg.py:489-505](), [stable_baselines/ddpg/ddpg.py:506-536]()

### SAC (Soft Actor-Critic)

`SAC` implements maximum entropy reinforcement learning with stochastic policies and automatic entropy tuning.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Actor | Stochastic policy with entropy regularization | `policy_tf.make_actor()` |
| Critic | Twin Q-functions (QF1, QF2) | `policy_tf.make_critics()` |
| Value Function | State value estimation | `policy_tf.make_critics()` |
| Entropy Coefficient | Automatic tuning of exploration | `log_ent_coef` variable |

Key features:
- Entropy regularization: `policy_loss = ent_coef * logp_pi - qf1_pi`
- Twin Q-functions to reduce overestimation bias
- Soft target updates with `tau` parameter

Sources: [stable_baselines/sac/sac.py:16-527](), [stable_baselines/sac/sac.py:161-314]()

### TD3 (Twin Delayed DDPG)

`TD3` extends DDPG with three key improvements: twin critic networks, delayed policy updates, and target policy smoothing.

```mermaid
graph LR
    BatchSample["replay_buffer.sample()<br/>batch_obs, batch_actions, batch_rewards"]
    
    TwinCritics["Twin Critics<br/>qf1, qf2 = make_critics()"]
    PolicyNetwork["Policy Network<br/>policy_out = make_actor()"]
    TargetNetworks["Target Networks<br/>target_policy_out + noise"]
    
    BatchSample --> TwinCritics
    BatchSample --> PolicyNetwork
    BatchSample --> TargetNetworks
    
    TwinCritics -->|"min(qf1_target, qf2_target)"| TargetQ["Target Q Backup"]
    PolicyNetwork -->|"delayed updates"| PolicyLoss["-mean(qf1_pi)"]
    TargetNetworks -->|"policy_delay steps"| SoftUpdate["Polyak Update<br/>tau * source + (1-tau) * target"]
```

Sources: [stable_baselines/td3/td3.py:16-464](), [stable_baselines/td3/td3.py:122-241](), [stable_baselines/td3/td3.py:242-274]()

## Common Training Patterns

### Experience Collection and Storage

All off-policy algorithms follow a similar pattern for collecting and storing experiences:

1. **Environment Interaction**: Execute action in environment
2. **Experience Storage**: Store `(obs, action, reward, next_obs, done)` tuple
3. **Replay Sampling**: Sample batch from replay buffer
4. **Network Updates**: Update networks using sampled batch

```python
# Common pattern from training loops
action = self.policy_tf.step(obs)  # Get action from policy
new_obs, reward, done, info = env.step(action)  # Environment step
self.replay_buffer_add(obs, action, reward, new_obs, done, info)  # Store experience
```

Sources: [stable_baselines/deepq/dqn.py:216-236](), [stable_baselines/ddpg/ddpg.py:628-643](), [stable_baselines/sac/sac.py:428-429](), [stable_baselines/td3/td3.py:348-349]()

### Target Network Updates

Off-policy algorithms use target networks for stable learning:

| Algorithm | Update Method | Update Frequency |
|-----------|---------------|------------------|
| DQN | Hard copy | Every `target_network_update_freq` steps |
| DDPG | Soft update (Polyak) | Every training step |
| SAC | Soft update (Polyak) | Every `target_update_interval` steps |
| TD3 | Soft update (Polyak) | Every `policy_delay` steps |

Target update implementations use `get_target_updates()` for soft updates or direct assignment for hard updates.

Sources: [stable_baselines/ddpg/ddpg.py:76-98](), [stable_baselines/ddpg/ddpg.py:454-462](), [stable_baselines/sac/sac.py:264-273](), [stable_baselines/td3/td3.py:206-216]()

### Policy-Specific Features

Each algorithm implements unique policy mechanisms:

- **DQN**: Epsilon-greedy exploration with linear schedule
- **DDPG**: Action noise (Ornstein-Uhlenbeck, Normal) and parameter noise
- **SAC**: Entropy regularization with automatic tuning
- **TD3**: Target policy smoothing and delayed policy updates

The learning process integrates these features through algorithm-specific `learn()` methods that handle the training loop, logging, and callback integration.

Sources: [stable_baselines/deepq/dqn.py:152-327](), [stable_baselines/ddpg/ddpg.py:803-1052](), [stable_baselines/sac/sac.py:354-527](), [stable_baselines/td3/td3.py:275-464]()

---

# Page: Advanced Extensions

# Advanced Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [stable_baselines/gail/dataset/dataset.py](stable_baselines/gail/dataset/dataset.py)
- [stable_baselines/gail/dataset/record_expert.py](stable_baselines/gail/dataset/record_expert.py)
- [stable_baselines/gail/model.py](stable_baselines/gail/model.py)
- [stable_baselines/her/her.py](stable_baselines/her/her.py)
- [stable_baselines/version.txt](stable_baselines/version.txt)
- [tests/test_atari.py](tests/test_atari.py)
- [tests/test_continuous.py](tests/test_continuous.py)
- [tests/test_gail.py](tests/test_gail.py)
- [tests/test_identity.py](tests/test_identity.py)
- [tests/test_lstm_policy.py](tests/test_lstm_policy.py)
- [tests/test_save.py](tests/test_save.py)

</details>



This document covers specialized reinforcement learning algorithms that extend the core on-policy and off-policy methods with advanced techniques. These extensions address specific problem domains: imitation learning from expert demonstrations and goal-conditioned reinforcement learning.

For information about basic RL algorithms, see [On-Policy Algorithms](#3.1) and [Off-Policy Algorithms](#3.2). For policy network architectures used with these extensions, see [Policy Networks](#4).

## Overview

Advanced extensions in stable-baselines implement meta-learning approaches that augment standard RL algorithms:

- **GAIL (Generative Adversarial Imitation Learning)**: Learns policies from expert demonstrations using adversarial training
- **HER (Hindsight Experience Replay)**: Enables learning in sparse-reward, goal-conditioned environments by relabeling experiences

These extensions wrap or modify base algorithms rather than implementing entirely new learning paradigms.

Sources: [stable_baselines/gail/model.py:1-55](), [stable_baselines/her/her.py:1-164]()

## GAIL (Generative Adversarial Imitation Learning)

### Architecture and Design

GAIL implements imitation learning by training a discriminator to distinguish between expert and agent trajectories, while the policy generator learns to fool the discriminator. The implementation extends TRPO as the base policy optimization algorithm.

#### GAIL System Architecture

```mermaid
graph TD
    subgraph "GAIL Components"
        GAIL_MODEL[GAIL] --> TRPO_BASE[TRPO]
        GAIL_MODEL --> EXPERT_DATASET[ExpertDataset]
        GAIL_MODEL --> DISCRIMINATOR["Adversarial Network"]
    end
    
    subgraph "Expert Data Pipeline"
        EXPERT_TRAJ[generate_expert_traj] --> NPZ_FILES["Expert .npz Files"]
        NPZ_FILES --> EXPERT_DATASET
        EXPERT_DATASET --> DATALOADER[DataLoader]
    end
    
    subgraph "Training Process"
        DISCRIMINATOR --> REWARD_SIGNAL["Adversarial Rewards"]
        REWARD_SIGNAL --> TRPO_BASE
        TRPO_BASE --> POLICY_UPDATE["Policy Updates"]
        POLICY_UPDATE --> DISCRIMINATOR
    end
    
    GAIL_MODEL --> G_STEP["g_step: Policy Training Steps"]
    GAIL_MODEL --> D_STEP["d_step: Discriminator Training Steps"]
```

The `GAIL` class inherits from `TRPO` and adds adversarial training components. Key parameters control the training balance between generator and discriminator:

- `g_step`: Number of policy optimization steps per training iteration
- `d_step`: Number of discriminator training steps per training iteration  
- `hidden_size_adversary`: Architecture of the discriminator network
- `adversary_entcoeff`: Entropy coefficient for adversarial loss

Sources: [stable_baselines/gail/model.py:4-55](), [stable_baselines/trpo_mpi/__init__.py]()

### Expert Dataset Management

The `ExpertDataset` class handles loading and preprocessing expert demonstrations stored in `.npz` format. It supports both file-based and memory-based loading with trajectory limitation and train/validation splitting.

#### Expert Data Structure

| Key | Description | Shape |
|-----|-------------|-------|
| `obs` | Observations | `(N*L, observation_dim)` |
| `actions` | Actions taken | `(N*L, action_dim)` |
| `rewards` | Rewards received | `(N*L,)` |
| `episode_returns` | Total episode returns | `(N_episodes,)` |
| `episode_starts` | Episode boundary markers | `(N*L,)` |

Where `N` is the number of episodes and `L` is the average episode length.

The dataset supports image-based observations by storing image file paths and using the `DataLoader` class for on-demand loading and preprocessing.

Sources: [stable_baselines/gail/dataset/dataset.py:12-161]()

### Expert Trajectory Generation

The `generate_expert_traj` function creates expert demonstrations from trained models or callable policies:

```mermaid
graph LR
    subgraph "Input Sources"
        TRAINED_MODEL[BaseRLModel] 
        CALLABLE_EXPERT["Callable Expert Function"]
    end
    
    subgraph "Generation Process"
        ENV_INTERACTION["Environment Interaction"]
        IMAGE_RECORDING["Image Recording (Optional)"]
        DATA_COLLECTION["Trajectory Data Collection"]
    end
    
    subgraph "Output Formats"
        NPZ_FILE[".npz Archive"]
        IMAGE_FOLDER["Image Files"]
        NUMPY_DICT["In-Memory Dict"]
    end
    
    TRAINED_MODEL --> ENV_INTERACTION
    CALLABLE_EXPERT --> ENV_INTERACTION
    ENV_INTERACTION --> IMAGE_RECORDING
    ENV_INTERACTION --> DATA_COLLECTION
    IMAGE_RECORDING --> IMAGE_FOLDER
    DATA_COLLECTION --> NPZ_FILE
    DATA_COLLECTION --> NUMPY_DICT
```

Key features:
- Supports both vectorized and single environments
- Handles image observations with compression
- Configurable episode and timestep limits
- Automatic data validation and consistency checks

Sources: [stable_baselines/gail/dataset/record_expert.py:14-184]()

### Usage Patterns

GAIL training requires expert datasets and follows this typical workflow:

1. **Dataset Preparation**: Load or generate expert trajectories
2. **Model Initialization**: Create GAIL instance with expert dataset
3. **Training**: Run adversarial training loop
4. **Evaluation**: Test learned policy performance

The algorithm supports behavior cloning pre-training through the `pretrain` method inherited from the base TRPO class.

Sources: [tests/test_gail.py:23-44](), [tests/test_gail.py:132-153]()

## HER (Hindsight Experience Replay)

### Architecture and Design

HER addresses sparse reward problems in goal-conditioned environments by relabeling failed experiences with alternative goals that were actually achieved. It wraps existing off-policy algorithms rather than implementing a new learning algorithm.

#### HER System Architecture  

```mermaid
graph TD
    subgraph "HER Wrapper Components"
        HER_MODEL[HER] --> MODEL_CLASS["Off-Policy Base Algorithm"]
        HER_MODEL --> REPLAY_WRAPPER[HindsightExperienceReplayWrapper]
        HER_MODEL --> GOAL_ENV_WRAPPER[HERGoalEnvWrapper]
    end
    
    subgraph "Supported Base Algorithms"
        DQN_ALG[DQN]
        DDPG_ALG[DDPG] 
        SAC_ALG[SAC]
        TD3_ALG[TD3]
    end
    
    subgraph "Goal Selection Strategies"
        FUTURE_STRATEGY["future"]
        EPISODE_STRATEGY["episode"] 
        RANDOM_STRATEGY["random"]
    end
    
    MODEL_CLASS --> DQN_ALG
    MODEL_CLASS --> DDPG_ALG
    MODEL_CLASS --> SAC_ALG
    MODEL_CLASS --> TD3_ALG
    
    REPLAY_WRAPPER --> FUTURE_STRATEGY
    REPLAY_WRAPPER --> EPISODE_STRATEGY
    REPLAY_WRAPPER --> RANDOM_STRATEGY
    
    HER_MODEL --> N_SAMPLED_GOAL["n_sampled_goal"]
    HER_MODEL --> GOAL_SELECTION["goal_selection_strategy"]
```

The `HER` class acts as a meta-algorithm that:
- Wraps any `OffPolicyRLModel` implementation
- Adds hindsight experience replay to the training process
- Handles goal-conditioned observation spaces
- Manages replay buffer modifications

Sources: [stable_baselines/her/her.py:11-55]()

### Goal-Conditioned Environment Handling

HER requires environments with goal-conditioned observation spaces (typically `gym.GoalEnv` interface). The `HERGoalEnvWrapper` converts standard environments to the required format:

- Observation space becomes a dictionary with `observation`, `desired_goal`, and `achieved_goal` keys
- Reward computation uses goal-specific reward functions
- Episode termination considers goal achievement

The wrapper ensures compatibility with HER's experience relabeling mechanism.

Sources: [stable_baselines/her/utils.py](), [stable_baselines/her/her.py:56-73]()

### Replay Buffer Integration

The `HindsightExperienceReplayWrapper` modifies the standard replay buffer used by off-policy algorithms:

#### Goal Selection Strategies

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| `future` | Sample goals from future states in same episode | Default strategy, most effective |
| `episode` | Sample goals from any state in same episode | Alternative for exploration |
| `random` | Sample goals randomly from replay buffer | Baseline comparison |

The `n_sampled_goal` parameter controls how many additional goal-relabeled transitions are added to the replay buffer for each original transition.

Sources: [stable_baselines/her/replay_buffer.py](), [stable_baselines/her/her.py:38-44]()

### Model Delegation Pattern

HER uses Python's `__getattr__` mechanism to delegate most operations to the wrapped base algorithm:

```python
def __getattr__(self, attr):
    if attr in self.__dict__:
        return getattr(self, attr)
    return getattr(self.model, attr)
```

This allows HER instances to be used as drop-in replacements for base algorithms while adding hindsight experience replay functionality.

Sources: [stable_baselines/her/her.py:86-102]()

## Integration and Testing

### Test Coverage

Both GAIL and HER have comprehensive test suites covering:

- **Algorithm Integration**: Tests with multiple base algorithms
- **Data Pipeline**: Expert dataset loading and trajectory generation
- **Environment Compatibility**: Various observation and action spaces
- **Serialization**: Save/load functionality with proper metadata handling

The identity environment tests validate that algorithms can learn simple mappings, serving as smoke tests for the extensions.

Sources: [tests/test_gail.py:1-171](), [tests/test_identity.py:1-137]()

### Performance Validation

Test environments include:
- **Continuous Control**: Pendulum-v0 for GAIL imitation learning
- **Discrete Control**: CartPole-v1 for behavior cloning validation  
- **Visual Observations**: Atari environments for image-based learning
- **Goal-Conditioned**: Custom environments for HER validation

Each extension maintains compatibility with the broader stable-baselines ecosystem including vectorized environments, monitoring, and evaluation utilities.

Sources: [tests/test_gail.py:47-81](), [tests/test_continuous.py:34-115]()

---

# Page: Policy Networks

# Policy Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [stable_baselines/common/policies.py](stable_baselines/common/policies.py)
- [stable_baselines/common/tf_util.py](stable_baselines/common/tf_util.py)
- [stable_baselines/ddpg/policies.py](stable_baselines/ddpg/policies.py)
- [stable_baselines/deepq/build_graph.py](stable_baselines/deepq/build_graph.py)
- [stable_baselines/deepq/policies.py](stable_baselines/deepq/policies.py)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



Policy networks are the neural network architectures that map observations to actions in reinforcement learning algorithms. This document covers the policy network implementations in stable-baselines, including the class hierarchy, built-in architectures, and customization mechanisms.

For information about the algorithms that use these policies, see [On-Policy Algorithms](#3.1) and [Off-Policy Algorithms](#3.2). For details on creating custom policies, see [Custom Policy Creation](#4.2).

## Policy Architecture Overview

The policy system in stable-baselines follows a hierarchical design where different algorithms share common policy interfaces while implementing algorithm-specific behaviors.

```mermaid
graph TD
    BasePolicy["BasePolicy<br/>Abstract Base Class"]
    ActorCriticPolicy["ActorCriticPolicy<br/>Actor-Critic Interface"]
    RecurrentActorCriticPolicy["RecurrentActorCriticPolicy<br/>Recurrent Policy Interface"]
    
    FeedForwardPolicy["FeedForwardPolicy<br/>Feed-Forward Networks"]
    LstmPolicy["LstmPolicy<br/>LSTM Networks"]
    
    MlpPolicy["MlpPolicy<br/>Multi-Layer Perceptron"]
    CnnPolicy["CnnPolicy<br/>Convolutional Networks"]
    CnnLstmPolicy["CnnLstmPolicy<br/>CNN + LSTM"]
    MlpLstmPolicy["MlpLstmPolicy<br/>MLP + LSTM"]
    
    DDPGPolicy["DDPGPolicy<br/>DDPG-Specific"]
    DQNPolicy["DQNPolicy<br/>DQN-Specific"]
    
    BasePolicy --> ActorCriticPolicy
    BasePolicy --> DDPGPolicy
    BasePolicy --> DQNPolicy
    
    ActorCriticPolicy --> RecurrentActorCriticPolicy
    ActorCriticPolicy --> FeedForwardPolicy
    
    RecurrentActorCriticPolicy --> LstmPolicy
    
    FeedForwardPolicy --> MlpPolicy
    FeedForwardPolicy --> CnnPolicy
    
    LstmPolicy --> CnnLstmPolicy
    LstmPolicy --> MlpLstmPolicy
```

Sources: [stable_baselines/common/policies.py:92-753](), [stable_baselines/ddpg/policies.py:7-262](), [stable_baselines/deepq/policies.py:9-254]()

## Base Policy Classes

### BasePolicy

The `BasePolicy` class provides the fundamental interface for all policy networks, handling observation processing and action selection.

| Property | Description | Type |
|----------|-------------|------|
| `obs_ph` | Observation placeholder | `tf.Tensor` |
| `processed_obs` | Processed observation tensor | `tf.Tensor` |
| `action_ph` | Action placeholder (optional) | `tf.Tensor` |
| `is_discrete` | Whether action space is discrete | `bool` |
| `initial_state` | Initial state for recurrent policies | `np.ndarray` |

Key methods:
- `step(obs, state, mask)` - Returns actions for given observations
- `proba_step(obs, state, mask)` - Returns action probabilities

Sources: [stable_baselines/common/policies.py:92-204]()

### ActorCriticPolicy

The `ActorCriticPolicy` extends `BasePolicy` for algorithms that use separate actor and critic networks, such as PPO2, A2C, and TRPO.

```mermaid
graph LR
    Observations["observations<br/>tf.Tensor"] --> FeatureExtraction["Feature Extraction<br/>CNN or MLP"]
    FeatureExtraction --> PolicyLatent["Policy Latent<br/>pi_latent"]
    FeatureExtraction --> ValueLatent["Value Latent<br/>vf_latent"]
    
    PolicyLatent --> PolicyOutput["Policy Output<br/>action logits"]
    ValueLatent --> ValueOutput["Value Output<br/>state value"]
    
    PolicyOutput --> ProbabilityDistribution["Probability Distribution<br/>action sampling"]
    ProbabilityDistribution --> Actions["actions<br/>sampled/deterministic"]
```

Sources: [stable_baselines/common/policies.py:206-319]()

## Neural Network Architectures

### Multi-Layer Perceptron (MLP) Extractor

The `mlp_extractor` function creates flexible MLP architectures with shared and separate layers for policy and value networks.

Network architecture specification uses the `net_arch` parameter:
- `[64, 64]` - Two shared layers of 64 units each
- `[128, dict(vf=[256, 256], pi=[128])]` - Shared 128-unit layer, then separate value (256x2) and policy (128) layers

Sources: [stable_baselines/common/policies.py:32-89]()

### Convolutional Neural Network (CNN) Extractor

The `nature_cnn` function implements the CNN architecture from the Nature DQN paper for processing image observations.

Architecture:
1. Conv2D: 32 filters, 8x8 kernel, stride 4, ReLU activation
2. Conv2D: 64 filters, 4x4 kernel, stride 2, ReLU activation  
3. Conv2D: 64 filters, 3x3 kernel, stride 1, ReLU activation
4. Fully Connected: 512 units, ReLU activation

Sources: [stable_baselines/common/policies.py:16-29]()

### LSTM Networks

The `LstmPolicy` class supports recurrent policies using LSTM layers for environments requiring memory of past observations.

```mermaid
graph TD
    ProcessedObs["processed_obs<br/>tf.Tensor"] --> FeatureExtraction["Feature Extraction<br/>CNN/MLP layers"]
    FeatureExtraction --> BatchToSeq["batch_to_seq<br/>Reshape for LSTM"]
    
    States["states_ph<br/>LSTM states"] --> LSTMLayer["LSTM Layer<br/>n_lstm units"]
    BatchToSeq --> LSTMLayer
    DonesMask["dones_ph<br/>Episode masks"] --> LSTMLayer
    
    LSTMLayer --> SeqToBatch["seq_to_batch<br/>Reshape output"]
    LSTMLayer --> NewStates["new_states<br/>Updated LSTM states"]
    
    SeqToBatch --> PolicyValue["Policy/Value Heads<br/>Separate networks"]
```

Sources: [stable_baselines/common/policies.py:376-515]()

## Built-in Policy Types

### Feed-Forward Policies

| Policy Class | Feature Extraction | Architecture |
|--------------|-------------------|--------------|
| `MlpPolicy` | MLP | 2 layers of 64 units (default) |
| `CnnPolicy` | CNN | Nature CNN + fully connected |
| `CnnLstmPolicy` | CNN + LSTM | Nature CNN → LSTM → outputs |
| `MlpLstmPolicy` | MLP + LSTM | MLP → LSTM → outputs |
| `CnnLnLstmPolicy` | CNN + Layer-Norm LSTM | With layer normalization |
| `MlpLnLstmPolicy` | MLP + Layer-Norm LSTM | With layer normalization |

Sources: [stable_baselines/common/policies.py:517-702]()

### Algorithm-Specific Policies

Different algorithms require specialized policy interfaces:

**DDPG Policies** - Implement deterministic actor-critic for continuous control:
- `make_actor()` - Creates deterministic policy network
- `make_critic()` - Creates Q-value network that takes state-action pairs

**DQN Policies** - Implement Q-networks for discrete action spaces:
- Support dueling architecture (separate value and advantage streams)
- Output Q-values for each discrete action

Sources: [stable_baselines/ddpg/policies.py:7-262](), [stable_baselines/deepq/policies.py:9-254]()

## Policy Registration System

The policy registration system allows dynamic policy lookup and custom policy registration.

```mermaid
graph TD
    PolicyRegistry["_policy_registry<br/>Global Registry Dict"]
    
    BaseClasses["Base Policy Classes<br/>ActorCriticPolicy, etc."] --> PolicyRegistry
    PolicyRegistry --> GetPolicyFromName["get_policy_from_name()<br/>Lookup function"]
    PolicyRegistry --> RegisterPolicy["register_policy()<br/>Registration function"]
    
    GetPolicyFromName --> AlgorithmInit["Algorithm.__init__()<br/>Policy instantiation"]
    RegisterPolicy --> CustomPolicies["Custom Policy Classes<br/>User-defined"]
```

Key functions:
- `get_policy_from_name(base_policy_type, name)` - Retrieves registered policy by string name
- `register_policy(name, policy)` - Registers new policy class with string identifier

Sources: [stable_baselines/common/policies.py:704-753]()

## Policy Integration with Algorithms

Policies integrate with RL algorithms through a standardized interface:

```mermaid
graph LR
    Environment["Environment<br/>gym.Env"] --> Observations["observations"]
    Observations --> PolicyStep["policy.step()<br/>Action selection"]
    
    PolicyStep --> Actions["actions"]
    PolicyStep --> Values["values<br/>(Actor-Critic only)"]
    PolicyStep --> States["states<br/>(Recurrent only)"]
    PolicyStep --> Neglogp["neglogp<br/>Log probabilities"]
    
    Actions --> Environment
    Values --> AlgorithmUpdate["Algorithm Update<br/>Loss computation"]
    Neglogp --> AlgorithmUpdate
```

The policy's `step()` method is called during both training and inference to:
1. Process observations through the neural network
2. Sample actions from the policy distribution
3. Return additional information needed by the algorithm

Sources: [stable_baselines/common/policies.py:182-204](), [stable_baselines/common/policies.py:295-318]()

---

# Page: Built-in Policies

# Built-in Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stable_baselines/common/policies.py](stable_baselines/common/policies.py)
- [stable_baselines/common/tf_util.py](stable_baselines/common/tf_util.py)
- [stable_baselines/ddpg/policies.py](stable_baselines/ddpg/policies.py)
- [stable_baselines/deepq/build_graph.py](stable_baselines/deepq/build_graph.py)
- [stable_baselines/deepq/policies.py](stable_baselines/deepq/policies.py)

</details>



This document covers the pre-built neural network policy architectures available in stable-baselines. These policies define the neural network structures that map observations to actions and value estimates for reinforcement learning algorithms.

For information about creating custom policies, see [Custom Policy Creation](#4.2). For details about specific algorithms that use these policies, see [Core Algorithms](#3).

## Policy Architecture Overview

The stable-baselines policy system is built around a hierarchical class structure with abstract base classes defining common interfaces and concrete implementations providing specific neural network architectures.

### Policy Class Hierarchy

```mermaid
graph TD
    BasePolicy["BasePolicy<br/>Abstract Base Class"]
    ActorCriticPolicy["ActorCriticPolicy<br/>Actor-Critic Interface"]
    RecurrentActorCriticPolicy["RecurrentActorCriticPolicy<br/>Recurrent Policy Base"]
    
    FeedForwardPolicy["FeedForwardPolicy<br/>Feed-Forward Networks"]
    LstmPolicy["LstmPolicy<br/>LSTM Networks"]
    
    MlpPolicy["MlpPolicy<br/>Multi-Layer Perceptron"]
    CnnPolicy["CnnPolicy<br/>Convolutional Neural Network"]
    CnnLstmPolicy["CnnLstmPolicy<br/>CNN + LSTM"]
    CnnLnLstmPolicy["CnnLnLstmPolicy<br/>CNN + Layer-Norm LSTM"]
    MlpLstmPolicy["MlpLstmPolicy<br/>MLP + LSTM"]
    MlpLnLstmPolicy["MlpLnLstmPolicy<br/>MLP + Layer-Norm LSTM"]
    
    BasePolicy --> ActorCriticPolicy
    ActorCriticPolicy --> RecurrentActorCriticPolicy
    ActorCriticPolicy --> FeedForwardPolicy
    RecurrentActorCriticPolicy --> LstmPolicy
    
    FeedForwardPolicy --> MlpPolicy
    FeedForwardPolicy --> CnnPolicy
    LstmPolicy --> CnnLstmPolicy
    LstmPolicy --> CnnLnLstmPolicy
    LstmPolicy --> MlpLstmPolicy
    LstmPolicy --> MlpLnLstmPolicy
```

**Sources:** [stable_baselines/common/policies.py:92-753]()

### Algorithm-Specific Policy Systems

Different algorithms require specialized policy interfaces beyond the standard actor-critic pattern:

```mermaid
graph TD
    BasePolicy["BasePolicy"]
    
    DDPGPolicy["DDPGPolicy<br/>Continuous Control"]
    DQNPolicy["DQNPolicy<br/>Discrete Actions"]
    
    DDPGFeedForward["DDPG FeedForwardPolicy"]
    DQNFeedForward["DQN FeedForwardPolicy"]
    
    DDPGCnn["DDPG CnnPolicy"]
    DDPGMlp["DDPG MlpPolicy"]
    DDPGLnCnn["DDPG LnCnnPolicy"]
    DDPGLnMlp["DDPG LnMlpPolicy"]
    
    DQNCnn["DQN CnnPolicy"]
    DQNMlp["DQN MlpPolicy"]
    DQNLnCnn["DQN LnCnnPolicy"]
    DQNLnMlp["DQN LnMlpPolicy"]
    
    BasePolicy --> DDPGPolicy
    BasePolicy --> DQNPolicy
    
    DDPGPolicy --> DDPGFeedForward
    DQNPolicy --> DQNFeedForward
    
    DDPGFeedForward --> DDPGCnn
    DDPGFeedForward --> DDPGMlp
    DDPGFeedForward --> DDPGLnCnn
    DDPGFeedForward --> DDPGLnMlp
    
    DQNFeedForward --> DQNCnn
    DQNFeedForward --> DQNMlp
    DQNFeedForward --> DQNLnCnn
    DQNFeedForward --> DQNLnMlp
```

**Sources:** [stable_baselines/ddpg/policies.py:7-262](), [stable_baselines/deepq/policies.py:9-254]()

## Core Policy Types

### MLP Policies

Multi-Layer Perceptron policies use fully connected layers for feature extraction from flat observation spaces.

| Policy Class | Feature Extraction | Layer Normalization | Use Case |
|--------------|-------------------|---------------------|----------|
| `MlpPolicy` | MLP | No | Standard vector observations |
| `MlpLstmPolicy` | MLP + LSTM | No | Sequential vector observations |
| `MlpLnLstmPolicy` | MLP + LSTM | Yes | Sequential observations with normalization |

**Default Architecture:** Two hidden layers with 64 units each, using `tanh` activation.

**Sources:** [stable_baselines/common/policies.py:645-661](), [stable_baselines/common/policies.py:664-681](), [stable_baselines/common/policies.py:684-701]()

### CNN Policies

Convolutional Neural Network policies use the Nature CNN architecture for image-based observations.

| Policy Class | Feature Extraction | Layer Normalization | Use Case |
|--------------|-------------------|---------------------|----------|
| `CnnPolicy` | Nature CNN | No | Image observations (Atari, etc.) |
| `CnnLstmPolicy` | Nature CNN + LSTM | No | Sequential image observations |
| `CnnLnLstmPolicy` | Nature CNN + LSTM | Yes | Sequential images with normalization |

**Nature CNN Architecture:**
- Conv Layer 1: 32 filters, 8x8 kernel, stride 4
- Conv Layer 2: 64 filters, 4x4 kernel, stride 2  
- Conv Layer 3: 64 filters, 3x3 kernel, stride 1
- Fully Connected: 512 units

**Sources:** [stable_baselines/common/policies.py:586-602](), [stable_baselines/common/policies.py:16-29](), [stable_baselines/common/policies.py:605-622](), [stable_baselines/common/policies.py:625-642]()

### LSTM Policies

LSTM policies add recurrent connections to handle partial observability and temporal dependencies.

**Key Features:**
- **State Shape:** `(2 * n_lstm,)` for cell and hidden states
- **Default LSTM Units:** 256
- **Sequence Processing:** Batch-to-sequence conversion for training
- **Layer Normalization:** Optional layer normalization within LSTM cells

**Network Architecture Configuration:**
```python
# Legacy mode - deprecated layers parameter
layers = [64, 64]

# Modern net_arch parameter with LSTM placement
net_arch = [64, "lstm", dict(vf=[128], pi=[64])]
```

**Sources:** [stable_baselines/common/policies.py:376-515]()

## Algorithm-Specific Policies

### DDPG Policies

DDPG policies implement separate actor and critic networks for continuous control:

```mermaid
graph LR
    Observation["Observation Input"]
    Actor["Actor Network<br/>make_actor()"]
    Critic["Critic Network<br/>make_critic()"]
    Action["Action Output<br/>tanh activation"]
    QValue["Q-Value Output"]
    
    Observation --> Actor
    Observation --> Critic
    Actor --> Action
    Action --> Critic
    Critic --> QValue
```

**Key Methods:**
- `make_actor()`: Creates deterministic policy network
- `make_critic()`: Creates Q-function network with action input
- Action space constraint: `gym.spaces.Box` only

**Sources:** [stable_baselines/ddpg/policies.py:7-84](), [stable_baselines/ddpg/policies.py:126-181]()

### DQN Policies

DQN policies output Q-values for discrete action selection:

**Features:**
- **Dueling Architecture:** Optional separate value and advantage streams
- **Action Selection:** Argmax for deterministic, softmax sampling for stochastic
- **Action Space:** `gym.spaces.Discrete` only

**Dueling Architecture:**
```
Q(s,a) = V(s) + A(s,a) - mean(A(s,·))
```

**Sources:** [stable_baselines/deepq/policies.py:9-67](), [stable_baselines/deepq/policies.py:119-133]()

## Network Architecture Configuration

### MLP Extractor Configuration

The `mlp_extractor` function allows flexible network architecture specification through the `net_arch` parameter:

```python
# Shared layers only
net_arch = [128, 128]

# Shared + separate policy/value layers  
net_arch = [64, dict(vf=[128, 128], pi=[64])]

# No shared layers
net_arch = [dict(vf=[256, 256], pi=[128, 128])]
```

**Architecture Components:**
1. **Shared Layers:** Integer values specify fully connected layer sizes
2. **Separate Layers:** Dictionary with `'pi'` (policy) and `'vf'` (value function) keys
3. **LSTM Integration:** `"lstm"` string specifies LSTM layer placement

**Sources:** [stable_baselines/common/policies.py:32-89]()

### Feature Extraction Types

| Type | Description | Observation Processing |
|------|-------------|----------------------|
| `"cnn"` | Convolutional feature extraction | `nature_cnn()` function, input scaling enabled |
| `"mlp"` | Multi-layer perceptron | Flatten observations, no input scaling |

**Sources:** [stable_baselines/common/policies.py:558-561](), [stable_baselines/common/policies.py:417-420]()

## Policy Registration System

The policy registration system allows algorithms to discover and instantiate policies by name:

```mermaid
graph TD
    Registry["_policy_registry<br/>Global Registry"]
    BaseType["Base Policy Type<br/>ActorCriticPolicy"]
    PolicyName["Policy Name<br/>'MlpPolicy'"]
    PolicyClass["Policy Class<br/>MlpPolicy"]
    
    RegisterFunc["register_policy()<br/>Registration Function"]
    GetFunc["get_policy_from_name()<br/>Lookup Function"]
    
    RegisterFunc --> Registry
    Registry --> GetFunc
    BaseType --> GetFunc
    PolicyName --> GetFunc
    GetFunc --> PolicyClass
```

**Registry Structure:**
```python
_policy_registry = {
    ActorCriticPolicy: {
        "CnnPolicy": CnnPolicy,
        "MlpPolicy": MlpPolicy,
        "CnnLstmPolicy": CnnLstmPolicy,
        # ... more policies
    }
}
```

**Key Functions:**
- `register_policy(name, policy)`: Register a policy class with a string name
- `get_policy_from_name(base_type, name)`: Retrieve policy class by base type and name

**Sources:** [stable_baselines/common/policies.py:704-753](), [stable_baselines/ddpg/policies.py:259-262](), [stable_baselines/deepq/policies.py:251-254]()

## Policy Interface Methods

All policies implement these core methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `step(obs, state, mask, deterministic)` | Single step action selection | actions, values, states, neglogp |
| `proba_step(obs, state, mask)` | Action probabilities | probability distributions |
| `value(obs, state, mask)` | Value function evaluation | state values |

**Recurrent Policy Extensions:**
- `initial_state`: Property returning initial hidden states
- `states_ph`: Placeholder for LSTM hidden states  
- `dones_ph`: Placeholder for episode termination masks

**Sources:** [stable_baselines/common/policies.py:182-204](), [stable_baselines/common/policies.py:295-318](), [stable_baselines/common/policies.py:502-514]()

---

# Page: Custom Policy Creation

# Custom Policy Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [stable_baselines/common/policies.py](stable_baselines/common/policies.py)
- [stable_baselines/common/tf_util.py](stable_baselines/common/tf_util.py)
- [stable_baselines/ddpg/policies.py](stable_baselines/ddpg/policies.py)
- [stable_baselines/deepq/build_graph.py](stable_baselines/deepq/build_graph.py)
- [stable_baselines/deepq/policies.py](stable_baselines/deepq/policies.py)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



This document covers the creation and registration of custom neural network policies in stable-baselines. Custom policies allow users to define specialized architectures beyond the built-in `MlpPolicy`, `CnnPolicy`, and `LstmPolicy` options.

For information about using the built-in policy types, see [Built-in Policies](#4.1). For environment-specific considerations, see [Environment Management](#5).

## Policy Architecture Overview

The stable-baselines policy system uses a hierarchical class structure with algorithm-specific implementations. All policies inherit from `BasePolicy` and implement algorithm-specific interfaces.

### Policy Class Hierarchy

```mermaid
graph TD
    BasePolicy["BasePolicy<br/>(Abstract Base)"]
    ActorCriticPolicy["ActorCriticPolicy<br/>(On-Policy Base)"]
    RecurrentActorCriticPolicy["RecurrentActorCriticPolicy<br/>(Recurrent Base)"]
    FeedForwardPolicy["FeedForwardPolicy<br/>(Feed-Forward)"]
    LstmPolicy["LstmPolicy<br/>(LSTM Recurrent)"]
    
    DDPGPolicy["DDPGPolicy<br/>(DDPG Base)"]
    DQNPolicy["DQNPolicy<br/>(DQN Base)"]
    
    MlpPolicy["MlpPolicy"]
    CnnPolicy["CnnPolicy"]
    CnnLstmPolicy["CnnLstmPolicy"]
    
    DDPGFeedForward["DDPG FeedForwardPolicy"]
    DQNFeedForward["DQN FeedForwardPolicy"]
    
    BasePolicy --> ActorCriticPolicy
    BasePolicy --> DDPGPolicy
    BasePolicy --> DQNPolicy
    
    ActorCriticPolicy --> RecurrentActorCriticPolicy
    ActorCriticPolicy --> FeedForwardPolicy
    
    RecurrentActorCriticPolicy --> LstmPolicy
    FeedForwardPolicy --> MlpPolicy
    FeedForwardPolicy --> CnnPolicy
    LstmPolicy --> CnnLstmPolicy
    
    DDPGPolicy --> DDPGFeedForward
    DQNPolicy --> DQNFeedForward
```

**Sources:** [stable_baselines/common/policies.py:92-753](), [stable_baselines/ddpg/policies.py:7-257](), [stable_baselines/deepq/policies.py:9-249]()

### Policy Registration System

```mermaid
graph LR
    CustomPolicy["Custom Policy Class"]
    register_policy["register_policy()"]
    _policy_registry["_policy_registry<br/>{BaseClass: {name: policy}}"]
    get_policy_from_name["get_policy_from_name()"]
    Algorithm["Algorithm Instance"]
    
    CustomPolicy --> register_policy
    register_policy --> _policy_registry
    _policy_registry --> get_policy_from_name
    get_policy_from_name --> Algorithm
    
    subgraph "Registry Structure"
        ActorCriticKey["ActorCriticPolicy"]
        DDPGKey["DDPGPolicy"] 
        DQNKey["DQNPolicy"]
        
        ActorCriticPolicies["{'MlpPolicy': MlpPolicy,<br/>'CnnPolicy': CnnPolicy,<br/>'CustomPolicy': CustomPolicy}"]
        DDPGPolicies["{'MlpPolicy': DDPG.MlpPolicy,<br/>'CnnPolicy': DDPG.CnnPolicy}"]
        DQNPolicies["{'MlpPolicy': DQN.MlpPolicy,<br/>'CnnPolicy': DQN.CnnPolicy}"]
        
        ActorCriticKey --> ActorCriticPolicies
        DDPGKey --> DDPGPolicies
        DQNKey --> DQNPolicies
    end
```

**Sources:** [stable_baselines/common/policies.py:704-753](), [stable_baselines/ddpg/policies.py:259-262](), [stable_baselines/deepq/policies.py:251-254]()

## Creating Custom Policies

### Method 1: Extending Built-in Policy Classes

The most common approach is to extend existing policy base classes and override constructor parameters.

#### For On-Policy Algorithms (PPO2, A2C, TRPO)

Custom policies for on-policy algorithms extend `stable_baselines.common.policies.FeedForwardPolicy`:

```python
from stable_baselines.common.policies import FeedForwardPolicy

class CustomPolicy(FeedForwardPolicy):
    def __init__(self, *args, **kwargs):
        super(CustomPolicy, self).__init__(*args, **kwargs,
                                           net_arch=[dict(pi=[128, 128, 128],
                                                          vf=[128, 128, 128])],
                                           feature_extraction="mlp")
```

**Key Parameters:**
- `net_arch`: Network architecture specification using shared and separate layers
- `feature_extraction`: Either `"mlp"` or `"cnn"`
- `act_fun`: Activation function (default: `tf.tanh`)

**Sources:** [docs/guide/custom_policy.rst:45-75](), [stable_baselines/common/policies.py:517-584]()

#### For Off-Policy Algorithms

##### DQN Custom Policies

DQN policies extend `stable_baselines.deepq.policies.FeedForwardPolicy`:

```python
from stable_baselines.deepq.policies import FeedForwardPolicy

class CustomDQNPolicy(FeedForwardPolicy):
    def __init__(self, *args, **kwargs):
        super(CustomDQNPolicy, self).__init__(*args, **kwargs,
                                             layers=[32, 32],
                                             layer_norm=False,
                                             feature_extraction="mlp")
```

**Sources:** [docs/modules/dqn.rst:144-173](), [stable_baselines/deepq/policies.py:69-153]()

##### DDPG Custom Policies

DDPG policies extend `stable_baselines.ddpg.policies.FeedForwardPolicy`:

```python
from stable_baselines.ddpg.policies import FeedForwardPolicy

class CustomDDPGPolicy(FeedForwardPolicy):
    def __init__(self, *args, **kwargs):
        super(CustomDDPGPolicy, self).__init__(*args, **kwargs,
                                             layers=[16, 16],
                                             layer_norm=False,
                                             feature_extraction="mlp")
```

**Sources:** [docs/modules/ddpg.rst:138-163](), [stable_baselines/ddpg/policies.py:86-181]()

### Method 2: Policy Architecture Specification

#### Network Architecture Format

The `net_arch` parameter uses a specific format for on-policy algorithms:

| Format | Description | Example |
|--------|-------------|---------|
| `[int, int, ...]` | Shared layers only | `[64, 64]` |
| `[int, dict(pi=[...], vf=[...])]` | Shared + separate layers | `[128, dict(pi=[64], vf=[64, 64])]` |
| `[dict(pi=[...], vf=[...])]` | Separate layers only | `[dict(pi=[128, 128], vf=[64])]` |

#### Network Architecture Examples

```mermaid
graph TD
    subgraph "Shared Layers: [128, 128]"
        obs1["Observation"] --> shared1["128 units"]
        shared1 --> shared2["128 units"]
        shared2 --> pi1["Policy Head"]
        shared2 --> vf1["Value Head"]
    end
    
    subgraph "Mixed: [128, dict(pi=[64], vf=[64, 64])]"
        obs2["Observation"] --> shared3["128 units (shared)"]
        shared3 --> pi2["64 units (policy)"]
        shared3 --> vf2["64 units (value)"]
        pi2 --> pi_out["Policy Output"]
        vf2 --> vf3["64 units (value)"]
        vf3 --> vf_out["Value Output"]
    end
```

**Sources:** [stable_baselines/common/policies.py:32-89](), [docs/guide/custom_policy.rst:113-168]()

### Method 3: Complete Policy Implementation

For advanced use cases, implement the full policy class by extending `ActorCriticPolicy`:

```python
from stable_baselines.common.policies import ActorCriticPolicy, nature_cnn
import tensorflow as tf

class CustomAdvancedPolicy(ActorCriticPolicy):
    def __init__(self, sess, ob_space, ac_space, n_env, n_steps, n_batch, reuse=False, **kwargs):
        super(CustomAdvancedPolicy, self).__init__(sess, ob_space, ac_space, n_env, n_steps, n_batch, 
                                                  reuse=reuse, scale=True)
        
        with tf.variable_scope("model", reuse=reuse):
            # Custom feature extraction
            extracted_features = nature_cnn(self.processed_obs, **kwargs)
            extracted_features = tf.layers.flatten(extracted_features)
            
            # Custom policy network
            pi_h = extracted_features
            for i, layer_size in enumerate([128, 128, 128]):
                pi_h = tf.nn.relu(tf.layers.dense(pi_h, layer_size, name='pi_fc' + str(i)))
            pi_latent = pi_h
            
            # Custom value network  
            vf_h = extracted_features
            for i, layer_size in enumerate([32, 32]):
                vf_h = tf.nn.relu(tf.layers.dense(vf_h, layer_size, name='vf_fc' + str(i)))
            value_fn = tf.layers.dense(vf_h, 1, name='vf')
            vf_latent = vf_h
            
            # Create probability distribution
            self._proba_distribution, self._policy, self.q_value = \
                self.pdtype.proba_distribution_from_latent(pi_latent, vf_latent, init_scale=0.01)
                
        self._value_fn = value_fn
        self._setup_init()
```

**Sources:** [docs/guide/custom_policy.rst:185-247](), [stable_baselines/common/policies.py:206-319]()

## Policy Registration and Usage

### Registering Custom Policies

Use the `register_policy()` function to make custom policies available by string name:

```python
from stable_baselines.common.policies import register_policy

# Register the custom policy
register_policy('CustomPolicy', CustomPolicy)

# Now use by string name
model = A2C(policy='CustomPolicy', env='LunarLander-v2')
```

The registration system validates that policies inherit from the correct base class and prevents name conflicts.

**Sources:** [stable_baselines/common/policies.py:732-753](), [docs/guide/custom_policy.rst:82-106]()

### Loading and Saving Custom Policies

When loading models with custom policies, the policy class must be explicitly provided:

```python
# Saving (normal)
model.save("custom_model")

# Loading requires explicit policy
model = A2C.load("custom_model", policy=CustomPolicy)
```

**Sources:** [docs/guide/custom_policy.rst:76-80](), [tests/test_custom_policy.py:92-96]()

## Policy Integration with Algorithms

### Algorithm-Policy Compatibility

Different algorithms support different policy types:

| Algorithm | Supported Base Classes | Notes |
|-----------|----------------------|-------|
| PPO2, A2C, TRPO | `ActorCriticPolicy`, `FeedForwardPolicy`, `LstmPolicy` | Standard on-policy |
| DQN | `DQNPolicy` | Q-learning specific |
| DDPG | `DDPGPolicy` | Actor-critic with continuous actions |
| SAC | SAC-specific policies | Maximum entropy |

**Sources:** [docs/modules/dqn.rst:14-18](), [docs/modules/ddpg.rst:15-18](), [docs/modules/sac.rst:15-18]()

### Policy Instantiation Process

```mermaid
sequenceDiagram
    participant Algorithm
    participant get_policy_from_name
    participant _policy_registry
    participant PolicyClass
    participant TensorFlow
    
    Algorithm->>get_policy_from_name: Request policy by name/class
    get_policy_from_name->>_policy_registry: Lookup policy class
    _policy_registry-->>get_policy_from_name: Return policy class
    get_policy_from_name-->>Algorithm: Return policy class
    Algorithm->>PolicyClass: Instantiate with (sess, ob_space, ac_space, ...)
    PolicyClass->>TensorFlow: Build computation graph
    TensorFlow-->>PolicyClass: Return tensors
    PolicyClass-->>Algorithm: Return initialized policy
```

**Sources:** [stable_baselines/common/policies.py:716-729](), experimental knowledge from algorithm implementations

### Policy Validation and Error Handling

The policy system includes validation for:

- **Inheritance validation**: Policies must inherit from correct base classes
- **Parameter validation**: Using `_kwargs_check()` to validate feature extraction parameters  
- **Name conflicts**: `register_policy()` prevents overwriting existing names
- **Loading validation**: Ensures loaded policies match expected signatures

**Sources:** [stable_baselines/common/policies.py:164-180](), [stable_baselines/common/policies.py:744-752](), [tests/test_custom_policy.py:116-119]()

---

# Page: Environment Management

# Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/issue-template.md](.github/ISSUE_TEMPLATE/issue-template.md)
- [docs/common/env_checker.rst](docs/common/env_checker.rst)
- [docs/guide/custom_env.rst](docs/guide/custom_env.rst)
- [docs/guide/rl_tips.rst](docs/guide/rl_tips.rst)
- [docs/guide/vec_envs.rst](docs/guide/vec_envs.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [stable_baselines/common/vec_env/base_vec_env.py](stable_baselines/common/vec_env/base_vec_env.py)
- [stable_baselines/common/vec_env/dummy_vec_env.py](stable_baselines/common/vec_env/dummy_vec_env.py)
- [stable_baselines/common/vec_env/subproc_vec_env.py](stable_baselines/common/vec_env/subproc_vec_env.py)
- [tests/test_vec_envs.py](tests/test_vec_envs.py)

</details>



Environment management in stable-baselines encompasses the creation, validation, vectorization, and manipulation of reinforcement learning environments. This system provides a unified interface for handling single and multiple environments, enabling efficient parallel training and standardized environment interactions across all algorithms.

For information about specific vectorized environment implementations, see [Vectorized Environments](#5.1). For guidance on creating custom environments, see [Custom Environments](#5.2). For details on environment transformation and normalization, see [Environment Wrappers](#5.3).

## Core Architecture

The environment management system is built around the `VecEnv` abstraction, which provides a unified interface for both single and multiple environments. This design enables algorithms to work seamlessly with different environment configurations without modification.

### VecEnv Class Hierarchy

```mermaid
graph TD
    VecEnv["VecEnv<br/>Abstract Base Class"] --> DummyVecEnv["DummyVecEnv<br/>Sequential Processing"]
    VecEnv --> SubprocVecEnv["SubprocVecEnv<br/>Parallel Processing"]
    VecEnv --> VecEnvWrapper["VecEnvWrapper<br/>Base Wrapper Class"]
    
    VecEnvWrapper --> VecNormalize["VecNormalize<br/>Observation/Reward Normalization"]
    VecEnvWrapper --> VecFrameStack["VecFrameStack<br/>Frame Stacking"]
    VecEnvWrapper --> VecVideoRecorder["VecVideoRecorder<br/>Video Recording"]
    VecEnvWrapper --> VecCheckNan["VecCheckNan<br/>NaN Detection"]
    
    GymEnv["gym.Env<br/>Standard Gym Environment"] --> VecEnv
    CustomEnv["CustomEnv<br/>User-Defined Environment"] --> VecEnv
```

Sources: [stable_baselines/common/vec_env/base_vec_env.py:35-335](), [stable_baselines/common/vec_env/dummy_vec_env.py:11-118](), [stable_baselines/common/vec_env/subproc_vec_env.py:51-185]()

### Environment Lifecycle and Operations

The `VecEnv` interface defines a standardized set of operations that all environments must support:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Reset | `reset()` | Initialize environment state |
| Step | `step_async()` + `step_wait()` | Execute actions asynchronously |
| Attribute Access | `get_attr()` / `set_attr()` | Access environment properties |
| Method Calls | `env_method()` | Call environment methods |
| Seeding | `seed()` | Set random seeds |
| Cleanup | `close()` | Release resources |

Sources: [stable_baselines/common/vec_env/base_vec_env.py:52-141]()

## Vectorization Strategies

Stable-baselines provides two primary vectorization approaches, each optimized for different use cases:

### DummyVecEnv - Sequential Processing

`DummyVecEnv` executes multiple environments sequentially in a single Python process. This approach is optimal for computationally simple environments where multiprocessing overhead exceeds environment computation time.

```mermaid
graph LR
    subgraph "DummyVecEnv Process"
        Env1["Environment 1"] --> Env2["Environment 2"]
        Env2 --> Env3["Environment 3"]
        Env3 --> Env1
    end
    
    Actions["actions[0:n]"] --> Env1
    Env3 --> Observations["observations[0:n]"]
```

**Key Characteristics:**
- Single-process execution via [stable_baselines/common/vec_env/dummy_vec_env.py:22-118]()
- Internal buffering with `buf_obs`, `buf_rews`, `buf_dones` [stable_baselines/common/vec_env/dummy_vec_env.py:29-34]()
- Suitable for simple environments like CartPole

Sources: [stable_baselines/common/vec_env/dummy_vec_env.py:11-118]()

### SubprocVecEnv - Parallel Processing

`SubprocVecEnv` distributes environments across separate processes, enabling true parallelism for computationally intensive environments.

```mermaid
graph TB
    subgraph "Main Process"
        MainThread["Main Thread<br/>SubprocVecEnv"]
    end
    
    subgraph "Worker Processes"
        Worker1["Process 1<br/>Environment 1"]
        Worker2["Process 2<br/>Environment 2"]
        Worker3["Process 3<br/>Environment 3"]
    end
    
    MainThread -.->|"Pipe Communication"| Worker1
    MainThread -.->|"Pipe Communication"| Worker2
    MainThread -.->|"Pipe Communication"| Worker3
    
    Worker1 -.->|"Results"| MainThread
    Worker2 -.->|"Results"| MainThread
    Worker3 -.->|"Results"| MainThread
```

**Key Characteristics:**
- Multi-process execution using `multiprocessing.Process` [stable_baselines/common/vec_env/subproc_vec_env.py:99-105]()
- Inter-process communication via `multiprocessing.Pipe` [stable_baselines/common/vec_env/subproc_vec_env.py:97]()
- Worker function `_worker()` handles environment operations [stable_baselines/common/vec_env/subproc_vec_env.py:12-49]()
- Configurable start methods: `forkserver`, `spawn`, or `fork` [stable_baselines/common/vec_env/subproc_vec_env.py:85-95]()

Sources: [stable_baselines/common/vec_env/subproc_vec_env.py:51-185]()

## Environment Validation

The environment validation system ensures that custom environments conform to the expected interface and behavioral requirements.

### Validation Process

```mermaid
graph TD
    CustomEnv["Custom Environment"] --> CheckEnv["check_env()"]
    CheckEnv --> Interface["Interface Validation<br/>step(), reset(), etc."]
    CheckEnv --> Spaces["Space Validation<br/>action_space, observation_space"]
    CheckEnv --> Behavior["Behavioral Validation<br/>reset after done, etc."]
    
    Interface --> Pass["✓ Valid Environment"]
    Spaces --> Pass
    Behavior --> Pass
    
    Interface --> Fail["✗ Validation Error"]
    Spaces --> Fail
    Behavior --> Fail
```

The `check_env()` function performs comprehensive validation including:
- Method signature verification
- Space consistency checks  
- Episode termination behavior
- Observation/action type validation

Sources: [docs/guide/custom_env.rst:57-66](), [stable_baselines/common/env_checker.py]()

## Environment Wrapper System

Environment wrappers provide a modular way to transform environment behavior without modifying the underlying environment. The `VecEnvWrapper` base class enables chaining multiple transformations.

### Wrapper Composition

```mermaid
graph LR
    BaseEnv["Base Environment"] --> Wrapper1["VecNormalize<br/>Normalization"]
    Wrapper1 --> Wrapper2["VecFrameStack<br/>Frame Stacking"]
    Wrapper2 --> Wrapper3["VecVideoRecorder<br/>Recording"]
    Wrapper3 --> Algorithm["RL Algorithm"]
```

**Common Wrappers:**
- `VecNormalize`: Observation and reward normalization
- `VecFrameStack`: Stacking multiple frames for temporal information
- `VecVideoRecorder`: Recording environment episodes
- `VecCheckNan`: Detecting NaN values in observations/rewards

Sources: [stable_baselines/common/vec_env/base_vec_env.py:214-319](), [docs/guide/vec_envs.rst:57-86]()

## Integration with Training Pipeline

Environment management integrates seamlessly with the algorithm training pipeline, providing standardized interfaces regardless of the underlying environment complexity.

### Training Integration Flow

```mermaid
graph TD
    subgraph "Environment Layer"
        GymEnv["gym.Env"] --> VecEnv["VecEnv"]
        CustomEnv["CustomEnv"] --> VecEnv
        VecEnv --> Wrappers["Environment Wrappers"]
    end
    
    subgraph "Algorithm Layer"
        Wrappers --> BaseRLModel["BaseRLModel"]
        BaseRLModel --> PPO2["PPO2"]
        BaseRLModel --> DQN["DQN"]
        BaseRLModel --> SAC["SAC"]
    end
    
    subgraph "Training Loop"
        PPO2 --> Collect["collect_rollouts()"]
        DQN --> Collect
        SAC --> Collect
        Collect --> Update["update_policy()"]
        Update --> Collect
    end
```

**Key Integration Points:**
- Algorithms call `env.step()` and `env.reset()` uniformly
- Vectorized observations/actions handled transparently
- Environment metadata accessible via `get_attr()` and `env_method()`
- Automatic environment reset on episode termination with terminal observation preservation [stable_baselines/common/vec_env/dummy_vec_env.py:45-48]()

Sources: [stable_baselines/common/vec_env/base_vec_env.py:142-151](), [stable_baselines/common/vec_env/dummy_vec_env.py:41-51](), [stable_baselines/common/vec_env/subproc_vec_env.py:116-120]()

## Performance Considerations

Environment choice significantly impacts training performance:

| Environment Type | Use Case | Performance Characteristics |
|------------------|----------|----------------------------|
| `DummyVecEnv` | Simple environments (CartPole, LunarLander) | Low overhead, sequential execution |
| `SubprocVecEnv` | Complex environments (Atari, MuJoCo) | Parallel execution, higher memory usage |

**Threading Safety:** `SubprocVecEnv` defaults to `forkserver` or `spawn` start methods for thread safety with TensorFlow and other non-thread-safe libraries [stable_baselines/common/vec_env/subproc_vec_env.py:59-67]().

Sources: [stable_baselines/common/vec_env/subproc_vec_env.py:52-75](), [tests/test_vec_envs.py:277-296]()

---

# Page: Vectorized Environments

# Vectorized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/vec_envs.rst](docs/guide/vec_envs.rst)
- [stable_baselines/common/vec_env/base_vec_env.py](stable_baselines/common/vec_env/base_vec_env.py)
- [stable_baselines/common/vec_env/dummy_vec_env.py](stable_baselines/common/vec_env/dummy_vec_env.py)
- [stable_baselines/common/vec_env/subproc_vec_env.py](stable_baselines/common/vec_env/subproc_vec_env.py)
- [tests/test_vec_envs.py](tests/test_vec_envs.py)

</details>



This page covers the vectorized environment system in stable-baselines, which allows running multiple environment instances in parallel to improve training efficiency. The system provides both single-process and multi-process implementations for different use cases.

For information about creating custom environments that work with vectorized environments, see [Custom Environments](#5.2). For environment wrappers that work with vectorized environments, see [Environment Wrappers](#5.3).

## Overview

Vectorized environments enable training reinforcement learning agents on multiple environment instances simultaneously. Instead of processing one environment step at a time, vectorized environments process `n` environments per step, where actions, observations, rewards, and done signals are all batched as vectors or arrays.

```mermaid
graph TD
    RL_AGENT["RL Agent"]
    VECENV["VecEnv<br/>(n environments)"]
    ENV1["Environment 1"]
    ENV2["Environment 2"]
    ENV3["Environment n"]
    
    RL_AGENT -->|"actions[n]"| VECENV
    VECENV -->|"obs[n], rewards[n], dones[n]"| RL_AGENT
    
    VECENV --> ENV1
    VECENV --> ENV2
    VECENV --> ENV3
```

**Architecture Overview**
Sources: [stable_baselines/common/vec_env/base_vec_env.py:35-51](), [docs/guide/vec_envs.rst:8-14]()

## VecEnv Base Class

The `VecEnv` abstract base class defines the interface for all vectorized environments. It implements an asynchronous step pattern where environment steps can be initiated and results collected separately.

### Core Interface

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `step_async(actions)` | Initiate environment steps | `actions`: Array of actions for each env | None |
| `step_wait()` | Wait for and collect step results | None | `(obs, rewards, dones, infos)` |
| `reset()` | Reset all environments | None | `obs` array |
| `close()` | Clean up resources | None | None |

```mermaid
graph LR
    subgraph "VecEnv Interface"
        STEP_ASYNC["step_async(actions)"]
        STEP_WAIT["step_wait()"]
        RESET["reset()"]
        CLOSE["close()"]
    end
    
    subgraph "Environment Access"
        GET_ATTR["get_attr(attr_name)"]
        SET_ATTR["set_attr(attr_name, value)"]
        ENV_METHOD["env_method(method_name)"]
    end
    
    STEP_ASYNC --> STEP_WAIT
    GET_ATTR -.-> ENV_METHOD
    SET_ATTR -.-> ENV_METHOD
```

**VecEnv Core Methods**
Sources: [stable_baselines/common/vec_env/base_vec_env.py:52-141]()

### Environment Method Forwarding

The `VecEnv` class provides methods to interact with individual environment instances:

- `get_attr(attr_name, indices=None)`: Retrieve attributes from environments
- `set_attr(attr_name, value, indices=None)`: Set attributes in environments  
- `env_method(method_name, *args, indices=None, **kwargs)`: Call methods on environments

Sources: [stable_baselines/common/vec_env/base_vec_env.py:95-128]()

## DummyVecEnv Implementation

`DummyVecEnv` provides single-process vectorization by sequentially calling each environment on the current Python process. This implementation is suitable for computationally simple environments where multiprocessing overhead would outweigh benefits.

### Architecture

```mermaid
graph TD
    subgraph "DummyVecEnv Process"
        DUMMYVEC["DummyVecEnv"]
        ENVS["self.envs[]<br/>List of Environment Instances"]
        BUFFERS["Observation Buffers<br/>buf_obs, buf_rewards, buf_dones"]
    end
    
    DUMMYVEC --> ENVS
    DUMMYVEC --> BUFFERS
    ENVS -->|"Sequential Execution"| BUFFERS
```

**DummyVecEnv Architecture**
Sources: [stable_baselines/common/vec_env/dummy_vec_env.py:11-37]()

### Key Implementation Details

The `DummyVecEnv` maintains pre-allocated buffers for observations, rewards, and done flags:

- `buf_obs`: OrderedDict of observation arrays
- `buf_rews`: Reward array  
- `buf_dones`: Done flags array
- `buf_infos`: Info dictionaries list

When `step_wait()` is called, it iterates through all environments sequentially, executing each step and storing results in the buffers.

Sources: [stable_baselines/common/vec_env/dummy_vec_env.py:29-51]()

## SubprocVecEnv Implementation

`SubprocVecEnv` provides true parallel processing by running each environment in a separate subprocess. This implementation is beneficial for computationally intensive environments.

### Multiprocess Architecture

```mermaid
graph TD
    subgraph "Main Process"
        SUBPROCVEC["SubprocVecEnv"]
        REMOTES["self.remotes[]<br/>Communication Pipes"]
    end
    
    subgraph "Worker Process 1"
        WORKER1["_worker()"]
        ENV1["Environment Instance"]
    end
    
    subgraph "Worker Process 2"
        WORKER2["_worker()"]
        ENV2["Environment Instance"]
    end
    
    subgraph "Worker Process n"
        WORKERn["_worker()"]
        ENVn["Environment Instance"]
    end
    
    SUBPROCVEC --> REMOTES
    REMOTES -.->|"Commands"| WORKER1
    REMOTES -.->|"Commands"| WORKER2
    REMOTES -.->|"Commands"| WORKERn
    
    WORKER1 --> ENV1
    WORKER2 --> ENV2
    WORKERn --> ENVn
```

**SubprocVecEnv Multiprocess Architecture**
Sources: [stable_baselines/common/vec_env/subproc_vec_env.py:51-110]()

### Worker Communication Protocol

Each worker process runs the `_worker()` function which listens for commands:

| Command | Purpose | Data | Response |
|---------|---------|------|----------|
| `'step'` | Execute environment step | `action` | `(obs, reward, done, info)` |
| `'reset'` | Reset environment | `None` | `observation` |
| `'seed'` | Set random seed | `seed` | Seed result |
| `'render'` | Render environment | `mode` | Rendered output |
| `'get_spaces'` | Get observation/action spaces | `None` | `(obs_space, action_space)` |
| `'env_method'` | Call environment method | `(method_name, args, kwargs)` | Method result |
| `'get_attr'` | Get environment attribute | `attr_name` | Attribute value |
| `'set_attr'` | Set environment attribute | `(attr_name, value)` | `None` |

Sources: [stable_baselines/common/vec_env/subproc_vec_env.py:12-49]()

### Process Start Methods

`SubprocVecEnv` supports different multiprocessing start methods:

- **`'forkserver'`**: Thread-safe, recommended for TensorFlow/GPU usage
- **`'spawn'`**: Thread-safe, works on all platforms, requires `if __name__ == "__main__"`
- **`'fork'`**: Default on Linux, not thread-safe, may cause deadlocks

The implementation automatically selects `'forkserver'` if available, otherwise `'spawn'`.

Sources: [stable_baselines/common/vec_env/subproc_vec_env.py:85-95]()

## Observation Space Handling

Both vectorized environment implementations handle complex observation spaces through the `_flatten_obs()` function, which processes observations based on space type:

### Observation Space Types

| Space Type | Handling | Output Format |
|------------|----------|---------------|
| `gym.spaces.Dict` | Stack each key's observations | `OrderedDict` with stacked arrays |
| `gym.spaces.Tuple` | Stack each tuple element | `tuple` of stacked arrays |
| Simple spaces | Direct stacking | Single stacked array |

```mermaid
graph LR
    subgraph "Observation Processing"
        MULTI_OBS["Multiple Environment<br/>Observations"]
        FLATTEN["_flatten_obs()"]
        STACKED["Stacked Observations<br/>(batch dimension first)"]
    end
    
    MULTI_OBS --> FLATTEN
    FLATTEN --> STACKED
    
    subgraph "Space Types"
        DICT_SPACE["Dict Space<br/>→ OrderedDict"]
        TUPLE_SPACE["Tuple Space<br/>→ tuple"]
        SIMPLE_SPACE["Simple Space<br/>→ ndarray"]
    end
    
    FLATTEN --> DICT_SPACE
    FLATTEN --> TUPLE_SPACE
    FLATTEN --> SIMPLE_SPACE
```

**Observation Flattening Process**
Sources: [stable_baselines/common/vec_env/subproc_vec_env.py:187-211]()

## Terminal Observation Handling

Both implementations automatically reset environments when episodes terminate. The original terminal observation is preserved in the `info` dictionary under the `'terminal_observation'` key, allowing access to the final state before reset.

Sources: [stable_baselines/common/vec_env/dummy_vec_env.py:45-48](), [stable_baselines/common/vec_env/subproc_vec_env.py:20-24]()

## VecEnvWrapper Base Class

The `VecEnvWrapper` class provides a base for creating environment wrappers that work with vectorized environments. It implements the full `VecEnv` interface by delegating to the wrapped environment.

### Wrapper Features

- **Attribute forwarding**: Automatically forwards attribute access to wrapped environment
- **Recursive attribute lookup**: Supports nested wrapper chains
- **Attribute shadowing detection**: Prevents ambiguous attribute access in complex wrapper hierarchies

Sources: [stable_baselines/common/vec_env/base_vec_env.py:214-319]()

## Usage Patterns

### Basic Usage Comparison

| Scenario | Recommended Implementation | Reason |
|----------|---------------------------|---------|
| Simple environments (CartPole, etc.) | `DummyVecEnv` | Low computational cost, no multiprocessing overhead |
| Complex environments (Atari, robotics) | `SubprocVecEnv` | High computational cost benefits from parallelization |
| Environments with external dependencies | `SubprocVecEnv` | Process isolation prevents interference |
| Debugging/development | `DummyVecEnv` | Easier to debug, no multiprocessing complexity |

Sources: [stable_baselines/common/vec_env/dummy_vec_env.py:12-16](), [stable_baselines/common/vec_env/subproc_vec_env.py:52-58]()

---

# Page: Custom Environments

# Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/issue-template.md](.github/ISSUE_TEMPLATE/issue-template.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/common/env_checker.rst](docs/common/env_checker.rst)
- [docs/guide/custom_env.rst](docs/guide/custom_env.rst)
- [docs/guide/rl_tips.rst](docs/guide/rl_tips.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [stable_baselines/common/env_checker.py](stable_baselines/common/env_checker.py)
- [stable_baselines/common/identity_env.py](stable_baselines/common/identity_env.py)
- [stable_baselines/results_plotter.py](stable_baselines/results_plotter.py)
- [tests/test_envs.py](tests/test_envs.py)

</details>



This document covers how to create and integrate custom reinforcement learning environments with stable-baselines. Custom environments allow you to define your own problem domains while maintaining compatibility with all algorithms in the library.

For information about using existing environments and vectorization, see [Vectorized Environments](#5.1). For environment wrappers and transformations, see [Environment Wrappers](#5.3).

## Environment Interface Requirements

Custom environments in stable-baselines must follow the OpenAI Gym interface by inheriting from `gym.Env` and implementing specific required methods. This ensures compatibility with all reinforcement learning algorithms in the library.

### Core Interface Methods

```mermaid
graph TD
    GymEnv["gym.Env<br/>Base Class"]
    CustomEnv["CustomEnv<br/>User Implementation"]
    
    StepMethod["step(action)<br/>Execute action, return obs, reward, done, info"]
    ResetMethod["reset()<br/>Reset environment, return initial observation"]
    RenderMethod["render(mode='human')<br/>Visualize environment state"]
    CloseMethod["close()<br/>Clean up resources"]
    
    ActionSpace["action_space<br/>gym.spaces object defining valid actions"]
    ObsSpace["observation_space<br/>gym.spaces object defining observation format"]
    
    GymEnv --> CustomEnv
    CustomEnv --> StepMethod
    CustomEnv --> ResetMethod
    CustomEnv --> RenderMethod
    CustomEnv --> CloseMethod
    CustomEnv --> ActionSpace
    CustomEnv --> ObsSpace
```

**Sources:** [docs/guide/custom_env.rst:16-45](), [stable_baselines/common/env_checker.py:122-136]()

### Required Attributes and Methods

Every custom environment must define:

- **`action_space`**: A `gym.spaces` object that defines the format and constraints of valid actions
- **`observation_space`**: A `gym.spaces` object that defines the format and constraints of observations
- **`step(action)`**: Execute an action and return `(observation, reward, done, info)` tuple
- **`reset()`**: Reset the environment to initial state and return the initial observation
- **`render(mode='human')`**: Optionally visualize the current environment state
- **`close()`**: Clean up any resources when the environment is destroyed

The basic structure follows this pattern from the documentation:

```python
class CustomEnv(gym.Env):
    """Custom Environment that follows gym interface"""
    metadata = {'render.modes': ['human']}

    def __init__(self, arg1, arg2, ...):
        super(CustomEnv, self).__init__()
        # Define action and observation space
        self.action_space = spaces.Discrete(N_DISCRETE_ACTIONS)
        self.observation_space = spaces.Box(low=0, high=255,
                                            shape=(HEIGHT, WIDTH, N_CHANNELS), dtype=np.uint8)
```

**Sources:** [docs/guide/custom_env.rst:21-34]()

## Space Definitions

### Action and Observation Spaces

Stable-baselines supports various space types through the `gym.spaces` module:

| Space Type | Use Case | Example |
|------------|----------|---------|
| `Discrete(n)` | Discrete actions (0 to n-1) | Game moves, button presses |
| `Box(low, high, shape)` | Continuous actions/observations | Motor controls, sensor readings |
| `MultiDiscrete([n1, n2, ...])` | Multiple discrete choices | Multi-agent discrete actions |
| `MultiBinary(n)` | Binary choices | On/off switches, boolean features |

### Space Type Implementation Examples

The library includes several reference implementations showing different space types:

```mermaid
graph TB
    IdentityEnv["IdentityEnv<br/>Base implementation"]
    
    DiscreteEnv["IdentityEnv<br/>spaces.Discrete"]
    BoxEnv["IdentityEnvBox<br/>spaces.Box (continuous)"]
    MultiDiscreteEnv["IdentityEnvMultiDiscrete<br/>spaces.MultiDiscrete"]
    MultiBinaryEnv["IdentityEnvMultiBinary<br/>spaces.MultiBinary"]
    
    IdentityEnv --> DiscreteEnv
    IdentityEnv --> BoxEnv
    IdentityEnv --> MultiDiscreteEnv
    IdentityEnv --> MultiBinaryEnv
    
    DiscreteEnv --> DiscreteUsage["Discrete actions: LEFT, RIGHT, UP, DOWN"]
    BoxEnv --> BoxUsage["Continuous actions: speed, angle values"]
    MultiDiscreteEnv --> MultiDiscreteUsage["Multiple discrete: [weapon_choice, movement_choice]"]
    MultiBinaryEnv --> MultiBinaryUsage["Binary flags: [jump, crouch, fire]"]
```

**Sources:** [stable_baselines/common/identity_env.py:8-106]()

### Image Input Considerations

For environments using images as observations, special requirements apply:

- Input values must be in range [0, 255] as observations are normalized by dividing by 255
- Use `dtype=np.uint8` for image observations
- Minimum resolution of 36x36 pixels for default CNN policies
- Shape should be `(HEIGHT, WIDTH, N_CHANNELS)`

The environment checker validates these requirements and issues warnings for non-compliant image inputs.

**Sources:** [docs/guide/custom_env.rst:11-13](), [stable_baselines/common/env_checker.py:19-41]()

## Environment Validation

### The `check_env` Function

Stable-baselines provides a comprehensive validation tool to ensure custom environments follow the required interface:

```mermaid
graph TD
    CheckEnv["check_env(env)"]
    
    SpaceCheck["_check_spaces()<br/>Validate action_space and observation_space exist"]
    ReturnCheck["_check_returned_values()<br/>Validate step() and reset() return formats"]
    RenderCheck["_check_render()<br/>Test render modes and methods"]
    NaNCheck["_check_nan()<br/>Check for NaN/Inf values"]
    
    SpaceWarnings["_check_unsupported_obs_spaces()<br/>Warn about Dict/Tuple spaces"]
    ImageWarnings["_check_image_input()<br/>Validate image observation format"]
    ActionWarnings["Action space normalization warnings"]
    
    CheckEnv --> SpaceCheck
    CheckEnv --> ReturnCheck
    CheckEnv --> RenderCheck
    CheckEnv --> NaNCheck
    CheckEnv --> SpaceWarnings
    CheckEnv --> ImageWarnings
    CheckEnv --> ActionWarnings
```

**Sources:** [stable_baselines/common/env_checker.py:166-223]()

### Validation Categories

The checker performs several types of validation:

1. **Required Interface Compliance**: Ensures the environment has required methods and attributes
2. **Return Value Validation**: Verifies `step()` returns 4 values and `reset()` returns only observation
3. **Space Compatibility**: Checks that returned observations and accepted actions match declared spaces
4. **Stable-Baselines Compatibility**: Issues warnings for features not fully supported by the library

### Common Validation Failures

The test suite demonstrates common failure patterns that the checker catches:

- **Wrong observation shape**: Returning observations that don't match `observation_space`
- **Incorrect return format**: `step()` not returning exactly 4 values `(obs, reward, done, info)`
- **Type mismatches**: Reward not being float/int, done not being boolean, info not being dict
- **Space violations**: Observations or actions outside declared space bounds

**Sources:** [tests/test_envs.py:84-150]()

## Example Implementations

### Basic Identity Environment

The `IdentityEnv` class serves as a reference implementation and testing environment:

```mermaid
graph LR
    Reset["reset()<br/>Sample random state"]
    Step["step(action)<br/>Compare action to current state"]
    Reward["Reward Logic<br/>1 if action matches state, 0 otherwise"]
    NextState["Sample new random state"]
    
    Reset --> Step
    Step --> Reward
    Step --> NextState
    NextState --> Step
```

Key features of the identity environment implementation:

- **State**: Current target value the agent should match
- **Action**: Agent's guess at the current state
- **Reward**: 1 if action equals state, 0 otherwise
- **Episode Length**: Fixed number of timesteps before episode ends

**Sources:** [stable_baselines/common/identity_env.py:8-57]()

### Continuous Action Variant

The `IdentityEnvBox` extends the basic implementation for continuous action spaces:

- Uses `Box` space instead of `Discrete`
- Implements epsilon-tolerance reward: reward if `|state - action| <= epsilon`
- Demonstrates handling of continuous action spaces

**Sources:** [stable_baselines/common/identity_env.py:59-82]()

## Best Practices and Tips

### Observation and Action Space Normalization

Key recommendations for robust custom environments:

| Aspect | Recommendation | Rationale |
|--------|----------------|-----------|
| **Observation Space** | Normalize to known bounds when possible | Helps neural network training stability |
| **Action Space** | Use symmetric range [-1, 1] for continuous actions | Most RL algorithms assume Gaussian action distribution centered at 0 |
| **Reward Design** | Start with shaped rewards | Provides learning signal to guide agent behavior |
| **Environment Complexity** | Begin with simplified versions | Easier to debug and validate before adding complexity |

### Common Pitfalls

The documentation highlights several important considerations:

- **Action Space Symmetry**: Algorithms like PPO2 and SAC assume Gaussian action distributions. Asymmetric action spaces can harm learning
- **Image Input Format**: CNN policies expect images in [0, 255] range with specific dtype requirements
- **Space Validation**: Use `check_env()` early and often during development to catch interface violations

**Sources:** [docs/guide/rl_tips.rst:172-221]()

### Development Workflow

Recommended development process for custom environments:

```mermaid
graph TD
    Design["Define Environment Requirements<br/>State space, action space, reward structure"]
    Implement["Implement Basic Interface<br/>Inherit from gym.Env, define spaces and methods"]
    Validate["Run check_env()<br/>Ensure interface compliance"]
    TestRandom["Test with Random Agent<br/>Debug basic functionality"]
    TestAlgorithm["Test with RL Algorithm<br/>Verify learning occurs"]
    Optimize["Optimize and Tune<br/>Adjust rewards, normalization, hyperparameters"]
    
    Design --> Implement
    Implement --> Validate
    Validate --> TestRandom
    TestRandom --> TestAlgorithm
    TestAlgorithm --> Optimize
    Validate -.-> Implement
    TestRandom -.-> Implement
```

**Sources:** [docs/guide/rl_tips.rst:190-202](), [docs/guide/custom_env.rst:57-66]()

### Testing and Debugging

For quick testing of custom environments, use random actions to verify basic functionality:

```python
env = YourEnv()
obs = env.reset()
for _ in range(10):
    action = env.action_space.sample()  # Random action
    obs, reward, done, info = env.step(action)
    if done:
        obs = env.reset()
```

This pattern helps identify issues with the environment interface before attempting to train agents.

**Sources:** [docs/guide/rl_tips.rst:194-202]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [stable_baselines/common/buffers.py](stable_baselines/common/buffers.py)
- [stable_baselines/common/env_checker.py](stable_baselines/common/env_checker.py)
- [stable_baselines/common/identity_env.py](stable_baselines/common/identity_env.py)
- [stable_baselines/common/vec_env/__init__.py](stable_baselines/common/vec_env/__init__.py)
- [stable_baselines/common/vec_env/vec_frame_stack.py](stable_baselines/common/vec_env/vec_frame_stack.py)
- [stable_baselines/common/vec_env/vec_normalize.py](stable_baselines/common/vec_env/vec_normalize.py)
- [stable_baselines/results_plotter.py](stable_baselines/results_plotter.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_vec_normalize.py](tests/test_vec_normalize.py)

</details>



Environment wrappers in stable-baselines provide a standardized way to modify the behavior of vectorized environments without changing the underlying environment implementation. These wrappers apply transformations to observations, rewards, and other environment interactions in a composable manner.

For information about vectorized environments themselves, see [Vectorized Environments](#5.1). For custom environment creation, see [Custom Environments](#5.2).

## Wrapper Architecture

Environment wrappers in stable-baselines are built around the `VecEnvWrapper` base class, which provides a decorator pattern for vectorized environments. Wrappers can be chained together to apply multiple transformations sequentially.

```mermaid
graph TD
    VecEnv["VecEnv<br/>Base Interface"]
    VecEnvWrapper["VecEnvWrapper<br/>Abstract Wrapper Base"]
    
    VecNormalize["VecNormalize<br/>Observation/Reward Normalization"]
    VecFrameStack["VecFrameStack<br/>Frame Stacking"]
    VecCheckNan["VecCheckNan<br/>NaN Detection"]
    VecVideoRecorder["VecVideoRecorder<br/>Video Recording"]
    
    VecEnv --> VecEnvWrapper
    VecEnvWrapper --> VecNormalize
    VecEnvWrapper --> VecFrameStack
    VecEnvWrapper --> VecCheckNan
    VecEnvWrapper --> VecVideoRecorder
    
    classDef wrapper fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef base fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    
    class VecEnv,VecEnvWrapper base
    class VecNormalize,VecFrameStack,VecCheckNan,VecVideoRecorder wrapper
```

Sources: [stable_baselines/common/vec_env/__init__.py:7-14](), [stable_baselines/common/vec_env/base_vec_env.py]()

## Wrapper Composition

Multiple wrappers can be composed by nesting them. The order of composition matters as each wrapper processes the output of the previous layer.

```mermaid
graph LR
    RawEnv["Raw Environment<br/>DummyVecEnv"]
    Normalize["VecNormalize<br/>obs/reward normalization"]
    FrameStack["VecFrameStack<br/>frame stacking"]
    CheckNan["VecCheckNan<br/>NaN detection"]
    
    RawEnv --> Normalize
    Normalize --> FrameStack
    FrameStack --> CheckNan
    
    subgraph "Data Flow"
        ObsIn["Raw Observations"] --> NormObs["Normalized Obs"]
        NormObs --> StackedObs["Stacked Obs"]
        StackedObs --> ValidObs["Validated Obs"]
    end
```

Sources: [tests/test_vec_normalize.py:151-157](), [stable_baselines/common/vec_env/__init__.py:17-27]()

## VecNormalize

`VecNormalize` normalizes observations and rewards using running statistics. It maintains separate `RunningMeanStd` objects for observations and returns (discounted rewards).

### Key Features

| Feature | Description | Configuration |
|---------|-------------|---------------|
| Observation Normalization | Normalizes observations to zero mean, unit variance | `norm_obs=True` |
| Reward Normalization | Normalizes rewards using discounted returns | `norm_reward=True` |
| Clipping | Clips normalized values to prevent extreme outliers | `clip_obs=10.0`, `clip_reward=10.0` |
| Training Mode | Controls whether statistics are updated | `training=True/False` |
| Persistence | Save/load normalization statistics | `save()`, `load()` methods |

### Core Methods

```mermaid
graph TD
    step_wait["step_wait()<br/>Apply normalization to step results"]
    reset["reset()<br/>Apply normalization to reset"]
    normalize_obs["normalize_obs()<br/>Transform observations"]
    normalize_reward["normalize_reward()<br/>Transform rewards"]
    update_reward["_update_reward()<br/>Update return statistics"]
    
    step_wait --> normalize_obs
    step_wait --> normalize_reward
    step_wait --> update_reward
    reset --> normalize_obs
    
    subgraph "Statistics"
        obs_rms["obs_rms<br/>RunningMeanStd"]
        ret_rms["ret_rms<br/>RunningMeanStd"]
    end
    
    normalize_obs --> obs_rms
    normalize_reward --> ret_rms
    update_reward --> ret_rms
```

Sources: [stable_baselines/common/vec_env/vec_normalize.py:84-154]()

### Usage Example

```python
from stable_baselines.common.vec_env import DummyVecEnv, VecNormalize

# Create vectorized environment
env = DummyVecEnv([make_env])

# Apply normalization wrapper
env = VecNormalize(env, 
                   norm_obs=True, 
                   norm_reward=True, 
                   clip_obs=10.0, 
                   clip_reward=10.0,
                   gamma=0.99)
```

Sources: [tests/test_vec_normalize.py:66-67](), [stable_baselines/common/vec_env/vec_normalize.py:28-29]()

## VecFrameStack

`VecFrameStack` stacks consecutive frames along the last axis of observations. This is commonly used for environments where temporal information is important, such as Atari games.

### Implementation Details

- Maintains a `stackedobs` buffer of shape `(num_envs, ..., n_stack * frame_size)`
- Uses `np.roll` to shift frames and add new observations
- Handles episode termination by zeroing stacked frames
- Preserves `terminal_observation` in info dictionaries

```mermaid
graph TD
    step_wait["step_wait()<br/>Stack new frames"]
    reset["reset()<br/>Initialize stacked buffer"]
    
    subgraph "Frame Buffer Management"
        roll["np.roll()<br/>Shift existing frames"]
        append["Append new frame<br/>to last position"]
        zero["Zero buffer on<br/>episode termination"]
    end
    
    step_wait --> roll
    roll --> append
    step_wait --> zero
    reset --> zero
    
    subgraph "Buffer State"
        stackedobs["stackedobs<br/>shape: (num_envs, ..., n_stack * frame_size)"]
    end
    
    roll --> stackedobs
    append --> stackedobs
    zero --> stackedobs
```

Sources: [stable_baselines/common/vec_env/vec_frame_stack.py:27-52]()

## Utility Functions

The wrapper system includes utility functions for introspection and synchronization.

### unwrap_vec_normalize

Recursively searches through wrapper layers to find a `VecNormalize` instance.

```python
def unwrap_vec_normalize(env):
    env_tmp = env
    while isinstance(env_tmp, VecEnvWrapper):
        if isinstance(env_tmp, VecNormalize):
            return env_tmp
        env_tmp = env_tmp.venv
    return None
```

Sources: [stable_baselines/common/vec_env/__init__.py:17-27]()

### sync_envs_normalization

Synchronizes normalization statistics between training and evaluation environments by copying `obs_rms` and `ret_rms` states.

```python
def sync_envs_normalization(env, eval_env):
    # Synchronize VecNormalize statistics between environments
    env_tmp.obs_rms = deepcopy(training_env.obs_rms)
    env_tmp.ret_rms = deepcopy(training_env.ret_rms)
```

Sources: [stable_baselines/common/vec_env/__init__.py:31-52](), [tests/test_vec_normalize.py:170-174]()

## Integration with Algorithms

Environment wrappers are commonly used with off-policy algorithms that support `VecNormalize`. Algorithms provide a `get_vec_normalize_env()` method to access the wrapper.

| Algorithm | VecNormalize Support | Usage Pattern |
|-----------|---------------------|---------------|
| DDPG | ✓ | `model.get_vec_normalize_env()` |
| DQN | ✓ | `model.get_vec_normalize_env()` |
| SAC | ✓ | `model.get_vec_normalize_env()` |
| TD3 | ✓ | `model.get_vec_normalize_env()` |

Sources: [tests/test_vec_normalize.py:128-140]()

## Custom Wrapper Creation

Custom wrappers should inherit from `VecEnvWrapper` and implement the required methods:

- `step_wait()`: Process step results
- `reset()`: Process reset results  
- `close()`: Clean up resources (optional)

The wrapper pattern allows for modular composition of environment transformations while maintaining the vectorized environment interface.

Sources: [stable_baselines/common/vec_env/base_vec_env.py](), [stable_baselines/common/vec_env/vec_frame_stack.py:9-56]()

---

# Page: Training and Monitoring

# Training and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_tests.sh](scripts/run_tests.sh)
- [setup.cfg](setup.cfg)
- [stable_baselines/logger.py](stable_baselines/logger.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_logger.py](tests/test_logger.py)
- [tests/test_tensorboard.py](tests/test_tensorboard.py)

</details>



This document covers the comprehensive training and monitoring infrastructure in stable-baselines, including logging systems, progress tracking, performance monitoring, and result analysis capabilities. The system provides multiple output formats for training metrics, integrates seamlessly with all reinforcement learning algorithms, and offers tools for analyzing training progress and model performance.

For detailed information about the training loop mechanics and callbacks, see [Training Process](#6.1). For specific logging configuration and monitoring setup, see [Logging and Monitoring](#6.2). For model evaluation and results analysis, see [Evaluation and Results](#6.3).

## System Architecture

The training and monitoring system in stable-baselines is built around a flexible logging infrastructure that captures training metrics, algorithm performance data, and diagnostic information across multiple output formats.

### Training and Monitoring Overview

```mermaid
graph TB
    subgraph "RL Algorithms"
        ALG_A2C["A2C"]
        ALG_PPO2["PPO2"] 
        ALG_DQN["DQN"]
        ALG_DDPG["DDPG"]
        ALG_SAC["SAC"]
        ALG_OTHER["TRPO, TD3, ACER, etc."]
    end
    
    subgraph "Core Logger System"
        LOGGER_CORE["Logger"]
        LOGGER_API["Logger API<br/>logkv, logkv_mean, dumpkvs"]
        LOGGER_CONFIG["configure()<br/>reset()"]
    end
    
    subgraph "Output Writers"
        WRITER_HUMAN["HumanOutputFormat<br/>Terminal & Log Files"]
        WRITER_TB["TensorBoardOutputFormat<br/>TensorBoard Events"]
        WRITER_CSV["CSVOutputFormat<br/>progress.csv"]
        WRITER_JSON["JSONOutputFormat<br/>progress.json"]
    end
    
    subgraph "Data Readers"
        READER_TB["read_tb()<br/>TensorBoard Data"]
        READER_CSV["read_csv()<br/>CSV Analysis"]
        READER_JSON["read_json()<br/>JSON Analysis"]
    end
    
    subgraph "Monitoring Features"
        PROFILING["ProfileKV<br/>Performance Profiling"]
        CALLBACKS["Training Callbacks"]
        TENSORBOARD["TensorBoard Integration"]
    end
    
    ALG_A2C --> LOGGER_API
    ALG_PPO2 --> LOGGER_API
    ALG_DQN --> LOGGER_API
    ALG_DDPG --> LOGGER_API
    ALG_SAC --> LOGGER_API
    ALG_OTHER --> LOGGER_API
    
    LOGGER_API --> LOGGER_CORE
    LOGGER_CONFIG --> LOGGER_CORE
    
    LOGGER_CORE --> WRITER_HUMAN
    LOGGER_CORE --> WRITER_TB
    LOGGER_CORE --> WRITER_CSV
    LOGGER_CORE --> WRITER_JSON
    
    WRITER_TB --> READER_TB
    WRITER_CSV --> READER_CSV
    WRITER_JSON --> READER_JSON
    
    LOGGER_CORE --> PROFILING
    LOGGER_API --> CALLBACKS
    WRITER_TB --> TENSORBOARD
```

Sources: [stable_baselines/logger.py:1-746](), [tests/test_tensorboard.py:1-52]()

## Logger System Architecture

The logging system is built around a modular architecture with multiple output format writers that can operate simultaneously during training.

### Logger Components and Data Flow

```mermaid
graph LR
    subgraph "Training Code"
        TRAIN_LOOP["Training Loop"]
        METRICS["Metrics Collection<br/>episode_reward<br/>episode_length<br/>learning_rate"]
    end
    
    subgraph "Logger API Layer"
        API_LOGKV["logkv(key, val)"]
        API_LOGKV_MEAN["logkv_mean(key, val)"]
        API_DUMPKVS["dumpkvs()"]
        API_LOG["log(), info(), warn()"]
    end
    
    subgraph "Logger Core"
        LOGGER_CLASS["Logger"]
        NAME2VAL["name2val<br/>defaultdict(float)"]
        NAME2CNT["name2cnt<br/>defaultdict(int)"]
        OUTPUT_FORMATS["output_formats<br/>List[KVWriter]"]
    end
    
    subgraph "Output Format Writers"
        HUMAN["HumanOutputFormat<br/>writekvs()"]
        TB["TensorBoardOutputFormat<br/>writekvs()"]
        CSV["CSVOutputFormat<br/>writekvs()"]
        JSON["JSONOutputFormat<br/>writekvs()"]
    end
    
    subgraph "Output Destinations"
        STDOUT["sys.stdout"]
        LOG_FILE["log.txt"]
        TB_EVENTS["events.*"]
        CSV_FILE["progress.csv"]
        JSON_FILE["progress.json"]
    end
    
    TRAIN_LOOP --> METRICS
    METRICS --> API_LOGKV
    METRICS --> API_LOGKV_MEAN
    
    API_LOGKV --> LOGGER_CLASS
    API_LOGKV_MEAN --> LOGGER_CLASS
    API_DUMPKVS --> LOGGER_CLASS
    API_LOG --> LOGGER_CLASS
    
    LOGGER_CLASS --> NAME2VAL
    LOGGER_CLASS --> NAME2CNT
    LOGGER_CLASS --> OUTPUT_FORMATS
    
    OUTPUT_FORMATS --> HUMAN
    OUTPUT_FORMATS --> TB
    OUTPUT_FORMATS --> CSV
    OUTPUT_FORMATS --> JSON
    
    HUMAN --> STDOUT
    HUMAN --> LOG_FILE
    TB --> TB_EVENTS
    CSV --> CSV_FILE
    JSON --> JSON_FILE
```

Sources: [stable_baselines/logger.py:457-569](), [stable_baselines/logger.py:27-273]()

## Algorithm Integration

All stable-baselines algorithms integrate with the logging system through standardized API calls during training.

### Algorithm Logging Integration

| Algorithm | TensorBoard Support | Key Metrics Logged | Configuration |
|-----------|-------------------|---------------------|---------------|
| `A2C` | Yes | `episode_reward`, `episode_length`, `learning_rate`, `value_loss` | `tensorboard_log` parameter |
| `PPO2` | Yes | `episode_reward`, `episode_length`, `policy_loss`, `value_loss` | `tensorboard_log` parameter |
| `DQN` | Yes | `episode_reward`, `episode_length`, `mean_q_value`, `learning_rate` | `tensorboard_log` parameter |
| `DDPG` | Yes | `episode_reward`, `episode_length`, `actor_loss`, `critic_loss` | `tensorboard_log` parameter |
| `SAC` | Yes | `episode_reward`, `episode_length`, `actor_loss`, `critic_loss` | `tensorboard_log` parameter |
| `TD3` | Yes | `episode_reward`, `episode_length`, `actor_loss`, `critic_loss` | `tensorboard_log` parameter |
| `TRPO` | Yes | `episode_reward`, `episode_length`, `policy_loss`, `kl_divergence` | `tensorboard_log` parameter |

All algorithms automatically create incremental log directories (e.g., `PPO2_1`, `PPO2_2`) when using the same `tb_log_name` parameter across multiple training runs.

Sources: [tests/test_tensorboard.py:13-52]()

## Output Format Configuration

The logging system supports multiple simultaneous output formats configured through the `configure()` function or environment variables.

### Available Output Formats

```mermaid
graph TB
    subgraph "Configuration"
        CONFIG_FUNC["configure(folder, format_strs)"]
        ENV_LOGDIR["OPENAI_LOGDIR"]
        ENV_FORMAT["OPENAI_LOG_FORMAT"]
        ENV_FORMAT_MPI["OPENAI_LOG_FORMAT_MPI"]
    end
    
    subgraph "Format Types"
        FMT_STDOUT["'stdout'<br/>Terminal Output"]
        FMT_LOG["'log'<br/>Human Readable File"]
        FMT_JSON["'json'<br/>Machine Readable"]
        FMT_CSV["'csv'<br/>Spreadsheet Compatible"]
        FMT_TB["'tensorboard'<br/>TensorBoard Events"]
    end
    
    subgraph "Output Files"
        FILE_LOG["log.txt"]
        FILE_JSON["progress.json"]
        FILE_CSV["progress.csv"]
        DIR_TB["tb/"]
    end
    
    CONFIG_FUNC --> FMT_STDOUT
    CONFIG_FUNC --> FMT_LOG
    CONFIG_FUNC --> FMT_JSON
    CONFIG_FUNC --> FMT_CSV
    CONFIG_FUNC --> FMT_TB
    
    ENV_LOGDIR --> CONFIG_FUNC
    ENV_FORMAT --> CONFIG_FUNC
    ENV_FORMAT_MPI --> CONFIG_FUNC
    
    FMT_LOG --> FILE_LOG
    FMT_JSON --> FILE_JSON
    FMT_CSV --> FILE_CSV
    FMT_TB --> DIR_TB
```

**Default Configuration:** `['stdout', 'log', 'csv']` for rank 0 processes, `['log']` for MPI worker processes.

**Configuration Examples:**
- Single format: `configure(format_strs=['tensorboard'])`
- Multiple formats: `configure(format_strs=['stdout', 'csv', 'tensorboard'])`
- Environment variable: `export OPENAI_LOG_FORMAT="stdout,tensorboard,csv"`

Sources: [stable_baselines/logger.py:572-600](), [stable_baselines/logger.py:251-273]()

## Data Reading and Analysis

The system provides utilities for reading and analyzing logged training data across all supported formats.

### Data Reading Functions

```mermaid
graph LR
    subgraph "Log Files"
        TB_FILES["events.*<br/>TensorBoard Files"]
        CSV_FILES["progress.csv<br/>CSV Files"]
        JSON_FILES["progress.json<br/>JSON Files"]
    end
    
    subgraph "Reader Functions"
        READ_TB["read_tb(path)<br/>Returns pandas.DataFrame"]
        READ_CSV["read_csv(fname)<br/>Returns pandas.DataFrame"]
        READ_JSON["read_json(fname)<br/>Returns pandas.DataFrame"]
    end
    
    subgraph "Analysis"
        PANDAS_DF["pandas.DataFrame<br/>Unified Data Format"]
        ANALYSIS["Data Analysis<br/>Plotting, Statistics"]
    end
    
    TB_FILES --> READ_TB
    CSV_FILES --> READ_CSV
    JSON_FILES --> READ_JSON
    
    READ_TB --> PANDAS_DF
    READ_CSV --> PANDAS_DF
    READ_JSON --> PANDAS_DF
    
    PANDAS_DF --> ANALYSIS
```

**Key Reader Features:**
- `read_tb()` handles both individual TensorBoard files and directories containing multiple event files
- `read_csv()` and `read_json()` provide direct pandas DataFrame integration
- All readers return standardized pandas DataFrames for consistent analysis workflows

Sources: [stable_baselines/logger.py:681-742]()

## Performance Monitoring

The logging system includes built-in performance profiling capabilities for monitoring training efficiency and identifying bottlenecks.

### Profiling System

The `ProfileKV` context manager and `profile` decorator provide automatic timing measurement:

```python
# Context manager usage
with ProfileKV("training_step"):
    model.learn(1000)

# Decorator usage  
@profile("policy_update")
def update_policy():
    # policy update code
    pass
```

**Profiling Features:**
- Automatic timing accumulation across multiple calls
- Integration with standard logging output formats
- Support for nested profiling contexts
- Minimal performance overhead

Sources: [stable_baselines/logger.py:416-451]()

## MPI and Distributed Logging

The system handles multi-process training scenarios with MPI-aware logging configuration.

**MPI Features:**
- Rank-based log file naming (`log-rank001.txt`)
- Configurable per-rank output formats via `OPENAI_LOG_FORMAT_MPI`
- Automatic rank detection through `mpi_rank_or_zero()`
- Coordinated logging to prevent file conflicts

Sources: [stable_baselines/logger.py:586-595](), [stable_baselines/common/misc_util.py]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stable_baselines/a2c/a2c.py](stable_baselines/a2c/a2c.py)
- [stable_baselines/acer/acer_simple.py](stable_baselines/acer/acer_simple.py)
- [stable_baselines/acktr/acktr.py](stable_baselines/acktr/acktr.py)
- [stable_baselines/common/base_class.py](stable_baselines/common/base_class.py)
- [stable_baselines/ddpg/ddpg.py](stable_baselines/ddpg/ddpg.py)
- [stable_baselines/deepq/dqn.py](stable_baselines/deepq/dqn.py)
- [stable_baselines/ppo1/pposgd_simple.py](stable_baselines/ppo1/pposgd_simple.py)
- [stable_baselines/ppo2/ppo2.py](stable_baselines/ppo2/ppo2.py)
- [stable_baselines/sac/sac.py](stable_baselines/sac/sac.py)
- [stable_baselines/td3/td3.py](stable_baselines/td3/td3.py)
- [stable_baselines/trpo_mpi/trpo_mpi.py](stable_baselines/trpo_mpi/trpo_mpi.py)

</details>



This document explains the core training process used by stable-baselines algorithms, including the main training loop, data collection patterns, and optimization procedures. For information about specific policy networks and architectures, see [Built-in Policies](#4.1). For details about environment management and vectorization, see [Vectorized Environments](#5.1). For logging and monitoring capabilities, see [Logging and Monitoring](#6.2).

## Overview

The training process in stable-baselines follows a standardized pattern implemented across all algorithms through the `BaseRLModel` abstract class. Each algorithm inherits from either `ActorCriticRLModel` for on-policy methods or `OffPolicyRLModel` for off-policy methods, both of which extend `BaseRLModel`. The training process coordinates environment interaction, data collection, neural network updates, and progress monitoring.

## Main Training Loop Architecture

The training process centers around the `learn()` method, which implements algorithm-specific training logic while following a common structural pattern:

```mermaid
flowchart TD
    A["learn()"] --> B["_init_num_timesteps()"]
    B --> C["_init_callback()"]
    C --> D["_setup_learn()"]
    D --> E["Training Loop"]
    E --> F["Environment Interaction"]
    F --> G["Data Collection"]
    G --> H["Model Updates"]
    H --> I["Logging & Monitoring"]
    I --> J{"Continue Training?"}
    J -->|Yes| F
    J -->|No| K["on_training_end()"]
    
    F --> F1["Runner.run()"]
    F --> F2["env.step()"]
    
    G --> G1["ReplayBuffer.add()"]
    G --> G2["Direct Usage"]
    
    H --> H1["_train_step()"]
    H --> H2["Optimizer Updates"]
    
    I --> I1["TensorBoard Logging"]
    I --> I2["Console Output"]
    I --> I3["Callback Execution"]
```

Sources: [stable_baselines/common/base_class.py:377-395](), [stable_baselines/ppo2/ppo2.py:306-411](), [stable_baselines/ddpg/ddpg.py:802-920]()

## Training Patterns by Algorithm Type

The training process differs significantly between on-policy and off-policy algorithms:

### On-Policy Training Pattern

On-policy algorithms like PPO2, A2C, and TRPO collect experience using the current policy and immediately use it for updates:

```mermaid
flowchart LR
    subgraph "On-Policy Training Cycle"
        A["Current Policy"] --> B["Environment Rollout"]
        B --> C["Experience Collection"]
        C --> D["Advantage Computation"]
        D --> E["Policy Update"]
        E --> A
    end
    
    subgraph "Components"
        F["Runner"] --> G["n_steps Rollout"]
        G --> H["GAE/TD-Lambda"]
        H --> I["Minibatch Training"]
    end
    
    B -.-> F
    C -.-> G
    D -.-> H
    E -.-> I
```

Sources: [stable_baselines/ppo2/ppo2.py:325-411](), [stable_baselines/a2c/a2c.py:248-303](), [stable_baselines/common/runners.py]()

### Off-Policy Training Pattern

Off-policy algorithms like DDPG, SAC, TD3, and DQN use replay buffers to store and sample past experiences:

```mermaid
flowchart LR
    subgraph "Off-Policy Training Cycle"
        A["Any Policy"] --> B["Environment Step"]
        B --> C["Replay Buffer"]
        C --> D["Batch Sampling"]
        D --> E["Model Updates"]
        E --> F["Target Network Updates"]
        F --> A
    end
    
    subgraph "Components"
        G["ReplayBuffer"] --> H["Sample Transitions"]
        H --> I["Q-Learning Updates"]
        I --> J["Polyak Averaging"]
    end
    
    C -.-> G
    D -.-> H
    E -.-> I
    F -.-> J
```

Sources: [stable_baselines/ddpg/ddpg.py:802-920](), [stable_baselines/sac/sac.py:275-400](), [stable_baselines/deepq/dqn.py:152-325]()

## Core Training Components

### Environment Runners

Environment runners handle the collection of experience data from vectorized environments:

```mermaid
classDiagram
    class AbstractEnvRunner {
        +env: VecEnv
        +model: BaseRLModel
        +n_steps: int
        +run(callback) rollout_data
        +_run() rollout_data
    }
    
    class Runner {
        +gamma: float
        +lam: float
        +_run() mb_obs, mb_returns, mb_actions...
    }
    
    class A2CRunner {
        +gamma: float
        +_run() obs, states, rewards, masks...
    }
    
    AbstractEnvRunner <|-- Runner
    AbstractEnvRunner <|-- A2CRunner
```

The `Runner` class (PPO2) and `A2CRunner` class implement algorithm-specific data collection patterns. PPO2's runner computes Generalized Advantage Estimation (GAE), while A2C's runner uses simpler advantage computation.

Sources: [stable_baselines/common/runners.py](), [stable_baselines/ppo2/ppo2.py:442-529](), [stable_baselines/a2c/a2c.py:332-413]()

### Training Step Implementation

Each algorithm implements a `_train_step()` method that performs the core optimization:

#### PPO2 Training Step
The PPO2 training step processes minibatches with clipped surrogate objectives:

```mermaid
flowchart TD
    A["_train_step()"] --> B["Advantage Normalization"]
    B --> C["TensorFlow Feed Dict"]
    C --> D["Clipped Loss Computation"]
    D --> E["Gradient Application"]
    E --> F["Return Loss Values"]
    
    subgraph "Loss Components"
        G["Policy Loss (Clipped)"]
        H["Value Function Loss"]
        I["Entropy Loss"]
    end
    
    D --> G
    D --> H
    D --> I
```

Sources: [stable_baselines/ppo2/ppo2.py:244-300]()

#### DDPG Training Step
DDPG implements actor-critic updates with target networks:

```mermaid
flowchart TD
    A["_train_step()"] --> B["Replay Buffer Sample"]
    B --> C["Target Q Computation"]
    C --> D["Critic Loss"]
    D --> E["Actor Loss"]
    E --> F["Gradient Updates"]
    F --> G["Target Network Updates"]
    
    subgraph "Network Updates"
        H["Actor Optimizer"]
        I["Critic Optimizer"]
        J["Soft Target Updates"]
    end
    
    F --> H
    F --> I
    G --> J
```

Sources: [stable_baselines/ddpg/ddpg.py:644-711]()

## Optimization and Learning Schedules

### Learning Rate Scheduling

Many algorithms support learning rate scheduling through the `get_schedule_fn()` utility:

| Algorithm | Default Schedule | Configurable |
|-----------|------------------|--------------|
| PPO2 | Constant | Yes |
| A2C | Constant | Yes (lr_schedule) |
| DDPG | Constant | No |
| SAC | Constant | Yes (callable) |
| TRPO | N/A (Trust Region) | N/A |

Sources: [stable_baselines/common/schedules.py](), [stable_baselines/ppo2/ppo2.py:309-336]()

### Gradient Clipping

Most algorithms implement gradient clipping to stabilize training:

```python
# PPO2 gradient clipping
if self.max_grad_norm is not None:
    grads, _grad_norm = tf.clip_by_global_norm(grads, self.max_grad_norm)
```

Sources: [stable_baselines/ppo2/ppo2.py:203-204](), [stable_baselines/a2c/a2c.py:167-168]()

## Monitoring and Progress Tracking

### TensorBoard Integration

The training process integrates with TensorBoard through the `TensorboardWriter` context manager:

```mermaid
flowchart LR
    A["Training Loop"] --> B["TensorboardWriter"]
    B --> C["Summary Operations"]
    C --> D["Scalar Logging"]
    C --> E["Histogram Logging"]
    C --> F["Episode Rewards"]
    
    subgraph "Logged Metrics"
        G["Policy Loss"]
        H["Value Loss"]
        I["Entropy"]
        J["Learning Rate"]
        K["Advantages"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    E --> K
```

Sources: [stable_baselines/common/__init__.py](), [stable_baselines/ppo2/ppo2.py:316-317]()

### Callback System

The training process supports callbacks for custom monitoring and early stopping:

```python
callback = self._init_callback(callback)
callback.on_training_start(locals(), globals())
# Training loop
callback.on_rollout_start()
# ... environment interaction
callback.on_rollout_end()
# ... model updates
callback.on_training_end()
```

Sources: [stable_baselines/common/base_class.py:186-201](), [stable_baselines/ppo2/ppo2.py:323-344]()

## Algorithm-Specific Training Details

### Multi-Environment Processing

All algorithms support vectorized environments for parallel data collection:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `n_envs` | Number of parallel environments | Set during initialization |
| `n_batch` | Total batch size (n_envs × n_steps) | Computed property |
| Episode buffers | Track per-environment statistics | `deque` collections |

### Target Network Updates

Off-policy algorithms use target networks with different update strategies:

- **DDPG**: Soft updates every step with τ = 0.001
- **TD3**: Delayed policy updates with target smoothing
- **SAC**: Soft value function target updates
- **DQN**: Hard target network updates every N steps

Sources: [stable_baselines/ddpg/ddpg.py:725-729](), [stable_baselines/td3/td3.py:206-216](), [stable_baselines/deepq/dqn.py:305-308]()

## Training Termination and Checkpointing

The training process supports various termination conditions and model saving:

```mermaid
flowchart TD
    A["Training Loop"] --> B{"Termination Check"}
    B -->|Timesteps Reached| C["Normal Termination"]
    B -->|Callback Stop| D["Early Termination"]
    B -->|Continue| E["Next Iteration"]
    
    C --> F["Model Saving"]
    D --> F
    F --> G["Parameter Serialization"]
    F --> H["Metadata Storage"]
    
    subgraph "Save Components"
        I["Network Weights"]
        J["Hyperparameters"]
        K["Environment Specs"]
    end
    
    G --> I
    H --> J
    H --> K
```

Sources: [stable_baselines/common/base_class.py:504-511](), [stable_baselines/ppo2/ppo2.py:413-439]()

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_tests.sh](scripts/run_tests.sh)
- [setup.cfg](setup.cfg)
- [stable_baselines/logger.py](stable_baselines/logger.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_logger.py](tests/test_logger.py)
- [tests/test_tensorboard.py](tests/test_tensorboard.py)

</details>



This document covers the comprehensive logging and monitoring system in stable-baselines, including multiple output formats, TensorBoard integration, and the key-value logging API. The logging system captures training metrics, algorithm performance, and diagnostic information across all reinforcement learning algorithms.

For information about the training process itself, see [Training Process](#6.1). For evaluation and results analysis, see [Evaluation and Results](#6.3).

## Logging System Architecture

The stable-baselines logging system is built around a flexible multi-format architecture that allows simultaneous output to multiple destinations. The system supports real-time monitoring during training and post-training analysis.

```mermaid
graph TD
    subgraph "Logging API Layer"
        LOGKV["logkv()"]
        LOGKV_MEAN["logkv_mean()"]
        DUMPKVS["dumpkvs()"]
        LOG["log()"]
    end
    
    subgraph "Logger Core"
        LOGGER["Logger"]
        NAME2VAL["name2val (dict)"]
        NAME2CNT["name2cnt (dict)"]
        OUTPUT_FORMATS["output_formats (list)"]
    end
    
    subgraph "Output Format Writers"
        HUMAN["HumanOutputFormat"]
        JSON["JSONOutputFormat"]
        CSV["CSVOutputFormat"]
        TENSORBOARD["TensorBoardOutputFormat"]
    end
    
    subgraph "Output Destinations"
        STDOUT["Standard Output"]
        LOG_FILE["Log Files"]
        JSON_FILE["JSON Files"]
        CSV_FILE["CSV Files"]
        TB_EVENTS["TensorBoard Events"]
    end
    
    LOGKV --> LOGGER
    LOGKV_MEAN --> LOGGER
    DUMPKVS --> LOGGER
    LOG --> LOGGER
    
    LOGGER --> NAME2VAL
    LOGGER --> NAME2CNT
    LOGGER --> OUTPUT_FORMATS
    
    OUTPUT_FORMATS --> HUMAN
    OUTPUT_FORMATS --> JSON
    OUTPUT_FORMATS --> CSV
    OUTPUT_FORMATS --> TENSORBOARD
    
    HUMAN --> STDOUT
    HUMAN --> LOG_FILE
    JSON --> JSON_FILE
    CSV --> CSV_FILE
    TENSORBOARD --> TB_EVENTS
```

Sources: [stable_baselines/logger.py:457-598]()

## Output Format Writers

The logging system implements four primary output formats through specialized writer classes that implement the `KVWriter` interface for key-value data and `SeqWriter` interface for sequential data.

### Format Types and Implementation

| Format | Writer Class | Output File | Use Case |
|--------|-------------|-------------|----------|
| Human-readable | `HumanOutputFormat` | `log.txt` | Console output and readable logs |
| JSON | `JSONOutputFormat` | `progress.json` | Structured data for analysis |
| CSV | `CSVOutputFormat` | `progress.csv` | Spreadsheet-compatible format |
| TensorBoard | `TensorBoardOutputFormat` | `events.*` | Real-time monitoring and visualization |

### HumanOutputFormat

The `HumanOutputFormat` creates formatted tables for human-readable output, truncating long values and aligning columns for easy reading.

```mermaid
graph LR
    subgraph "HumanOutputFormat Process"
        WRITEKVS["writekvs()"]
        TRUNCATE["_truncate()"]
        FORMAT["Format Table"]
        OUTPUT["File/Stdout"]
    end
    
    WRITEKVS --> TRUNCATE
    TRUNCATE --> FORMAT
    FORMAT --> OUTPUT
    
    subgraph "Table Formatting"
        KEYWIDTH["Calculate keywidth"]
        VALWIDTH["Calculate valwidth"]
        DASHES["Add dashes border"]
        LINES["Format data lines"]
    end
    
    FORMAT --> KEYWIDTH
    FORMAT --> VALWIDTH
    FORMAT --> DASHES
    FORMAT --> LINES
```

Sources: [stable_baselines/logger.py:53-121]()

### TensorBoardOutputFormat

The TensorBoard integration uses TensorFlow's event writing system to create real-time visualizations. It converts key-value pairs to TensorFlow Summary format and writes events with incrementing step counters.

```mermaid
graph TD
    subgraph "TensorBoard Integration"
        WRITEKVS_TB["writekvs()"]
        VALIDATE["valid_float_value()"]
        SUMMARY_VAL["summary_val()"]
        EVENT_WRITER["pywrap_tensorflow.EventsWriter"]
    end
    
    subgraph "Event Creation"
        SUMMARY["tf.Summary"]
        EVENT["event_pb2.Event"]
        STEP["Step Counter"]
        WALL_TIME["Wall Time"]
    end
    
    WRITEKVS_TB --> VALIDATE
    VALIDATE --> SUMMARY_VAL
    SUMMARY_VAL --> SUMMARY
    SUMMARY --> EVENT
    EVENT --> STEP
    EVENT --> WALL_TIME
    EVENT --> EVENT_WRITER
```

Sources: [stable_baselines/logger.py:218-249]()

## Logger Configuration

The logging system is configured through the `configure()` function, which accepts directory paths and format specifications. Configuration can be controlled through environment variables or direct parameters.

### Configuration Parameters

| Parameter | Environment Variable | Default | Description |
|-----------|---------------------|---------|-------------|
| `folder` | `OPENAI_LOGDIR` | Temp directory | Log output directory |
| `format_strs` | `OPENAI_LOG_FORMAT` | `['stdout', 'log', 'csv']` | Output formats |
| MPI format | `OPENAI_LOG_FORMAT_MPI` | `['log']` | MPI worker formats |

The `make_output_format()` function creates appropriate writer instances based on format strings:

- `'stdout'`: Console output using `HumanOutputFormat`
- `'log'`: File output using `HumanOutputFormat`
- `'json'`: JSON output using `JSONOutputFormat`
- `'csv'`: CSV output using `CSVOutputFormat`
- `'tensorboard'`: TensorBoard output using `TensorBoardOutputFormat`

Sources: [stable_baselines/logger.py:572-600](), [stable_baselines/logger.py:251-273]()

## Key-Value Logging API

The logging API provides functions for recording metrics and diagnostic information during training. The system maintains internal dictionaries to track values and counts for averaging.

### Core API Functions

```mermaid
graph TD
    subgraph "API Functions"
        LOGKV_API["logkv(key, val)"]
        LOGKV_MEAN_API["logkv_mean(key, val)"]
        LOGKVS_API["logkvs(dict)"]
        DUMPKVS_API["dumpkvs()"]
    end
    
    subgraph "Logger Internal State"
        NAME2VAL_DICT["name2val: defaultdict(float)"]
        NAME2CNT_DICT["name2cnt: defaultdict(int)"]
    end
    
    subgraph "Value Processing"
        STORE_LAST["Store Last Value"]
        COMPUTE_MEAN["Compute Running Average"]
        CLEAR_STATE["Clear After Dump"]
    end
    
    LOGKV_API --> STORE_LAST
    LOGKV_MEAN_API --> COMPUTE_MEAN
    LOGKVS_API --> LOGKV_API
    
    STORE_LAST --> NAME2VAL_DICT
    COMPUTE_MEAN --> NAME2VAL_DICT
    COMPUTE_MEAN --> NAME2CNT_DICT
    
    DUMPKVS_API --> CLEAR_STATE
```

### Value Averaging Logic

The `logkv_mean()` function implements incremental averaging to handle multiple calls with the same key:

```
new_value = (old_value * count + new_value) / (count + 1)
```

This allows algorithms to call `logkv_mean()` multiple times per iteration and get the correct average when `dumpkvs()` is called.

Sources: [stable_baselines/logger.py:279-325](), [stable_baselines/logger.py:490-502]()

## Profiling and Performance Monitoring

The logger includes profiling utilities for measuring code execution time using context managers and decorators.

### ProfileKV Context Manager

The `ProfileKV` class measures execution time and logs it as a metric:

```python
with ProfileKV("training_step"):
    # code to profile
```

### Profile Decorator

The `profile()` decorator function automatically wraps functions for timing:

```python
@profile("policy_update")
def update_policy():
    # policy update code
```

Sources: [stable_baselines/logger.py:416-451]()

## TensorBoard Integration with Algorithms

All stable-baselines algorithms support TensorBoard logging through the `tensorboard_log` parameter. The integration automatically creates separate subdirectories for each algorithm run.

```mermaid
graph TD
    subgraph "Algorithm Integration"
        ALGORITHM["RL Algorithm"]
        TB_LOG_PARAM["tensorboard_log parameter"]
        TB_LOG_NAME["tb_log_name parameter"]
    end
    
    subgraph "Directory Structure"
        TB_DIR["TensorBoard Directory"]
        ALGO_DIR["Algorithm Subdirectory"]
        RUN_DIR["Run-specific Directory"]
    end
    
    subgraph "Event Files"
        EVENTS["events.* files"]
        SCALAR_DATA["Scalar Metrics"]
        STEP_DATA["Step Information"]
    end
    
    ALGORITHM --> TB_LOG_PARAM
    TB_LOG_PARAM --> TB_DIR
    TB_LOG_NAME --> ALGO_DIR
    ALGO_DIR --> RUN_DIR
    RUN_DIR --> EVENTS
    EVENTS --> SCALAR_DATA
    EVENTS --> STEP_DATA
```

### Automatic Directory Management

When `tensorboard_log` is specified, algorithms automatically create subdirectories with incrementing numbers (e.g., `PPO2_1`, `PPO2_2`) to separate different training runs.

Sources: [tests/test_tensorboard.py:29-51]()

## Data Reading and Analysis

The logger module provides functions to read back logged data for analysis and visualization. Each format has a corresponding reader function.

### Reader Functions

| Function | Input Format | Output Type | Use Case |
|----------|-------------|-------------|----------|
| `read_json()` | JSON files | pandas DataFrame | Structured analysis |
| `read_csv()` | CSV files | pandas DataFrame | Spreadsheet analysis |
| `read_tb()` | TensorBoard events | pandas DataFrame | TensorBoard data extraction |

### TensorBoard Data Reading

The `read_tb()` function can process either individual event files or entire directories containing multiple TensorBoard runs. It extracts scalar values and organizes them by tag name and step number.

```mermaid
graph LR
    subgraph "TensorBoard Reading Process"
        INPUT["Events Files/Directory"]
        ITERATOR["tf.train.summary_iterator"]
        EXTRACT["Extract Step/Value Pairs"]
        ORGANIZE["Organize by Tag"]
        DATAFRAME["pandas DataFrame"]
    end
    
    INPUT --> ITERATOR
    ITERATOR --> EXTRACT
    EXTRACT --> ORGANIZE
    ORGANIZE --> DATAFRAME
    
    subgraph "Data Structure"
        TAG2PAIRS["tag2pairs: defaultdict(list)"]
        STEP_COL["Step Column"]
        VALUE_COL["Value Columns (by tag)"]
    end
    
    ORGANIZE --> TAG2PAIRS
    DATAFRAME --> STEP_COL
    DATAFRAME --> VALUE_COL
```

Sources: [stable_baselines/logger.py:707-742](), [stable_baselines/logger.py:681-705]()

## MPI and Distributed Logging

The logging system handles MPI-based distributed training by creating separate log files for different ranks. Worker processes (rank > 0) use different default formats and add rank suffixes to log files.

### MPI Configuration Logic

- Rank 0 (master): Uses full logging format (`stdout,log,csv`)
- Worker ranks: Use minimal logging (`log` only) with rank suffix

The `mpi_rank_or_zero()` function from `stable_baselines.common.misc_util` determines the current process rank for proper log file naming.

Sources: [stable_baselines/logger.py:586-596]()

---

# Page: Evaluation and Results

# Evaluation and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [stable_baselines/common/env_checker.py](stable_baselines/common/env_checker.py)
- [stable_baselines/common/identity_env.py](stable_baselines/common/identity_env.py)
- [stable_baselines/deepq/__init__.py](stable_baselines/deepq/__init__.py)
- [stable_baselines/deepq/experiments/enjoy_cartpole.py](stable_baselines/deepq/experiments/enjoy_cartpole.py)
- [stable_baselines/deepq/experiments/enjoy_mountaincar.py](stable_baselines/deepq/experiments/enjoy_mountaincar.py)
- [stable_baselines/deepq/experiments/run_atari.py](stable_baselines/deepq/experiments/run_atari.py)
- [stable_baselines/deepq/experiments/train_cartpole.py](stable_baselines/deepq/experiments/train_cartpole.py)
- [stable_baselines/deepq/experiments/train_mountaincar.py](stable_baselines/deepq/experiments/train_mountaincar.py)
- [stable_baselines/results_plotter.py](stable_baselines/results_plotter.py)
- [tests/test_deepq.py](tests/test_deepq.py)
- [tests/test_envs.py](tests/test_envs.py)

</details>



This page covers methods for evaluating trained reinforcement learning models, analyzing performance results, and validating environments in stable-baselines. It focuses on the tools and frameworks available for measuring model performance, visualizing training progress, and ensuring environment compatibility.

For information about the training process itself, see [Training Process](#6.1). For details about logging during training, see [Logging and Monitoring](#6.2).

## Model Evaluation Methods

Stable-baselines provides several approaches for evaluating trained models, ranging from simple prediction testing to comprehensive performance analysis.

### Basic Model Evaluation

The most straightforward evaluation approach involves loading a trained model and running it in an environment to assess performance:

```python
# Load trained model
model = DQN.load("model_name.zip", env)

# Evaluate performance
obs = env.reset()
episode_reward = 0
while not done:
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, done, _ = env.step(action)
    episode_reward += reward
```

### Deterministic vs Stochastic Evaluation

Models can be evaluated in deterministic mode for consistent results or stochastic mode to assess policy robustness. The `predict()` method accepts a `deterministic` parameter to control this behavior.

### Performance Callbacks

Training scripts can include callback functions to monitor performance during training and implement early stopping based on performance criteria:

```mermaid
graph TD
    A["Training Loop"] --> B["Episode Completion"]
    B --> C["Callback Function"]
    C --> D["Performance Check"]
    D --> E{"Threshold Met?"}
    E -->|Yes| F["Stop Training"]
    E -->|No| G["Continue Training"]
    G --> A
    F --> H["Save Model"]
```

Sources: [stable_baselines/deepq/experiments/train_cartpole.py:9-24](), [stable_baselines/deepq/experiments/enjoy_cartpole.py:8-36](), [stable_baselines/deepq/experiments/enjoy_mountaincar.py:9-35]()

## Test Environments for Evaluation

Stable-baselines includes specialized test environments designed for algorithm validation and benchmarking.

### Identity Environments

The identity environment family provides controllable test cases where the optimal policy is known, making them ideal for algorithm validation:

```mermaid
graph LR
    A["IdentityEnv"] --> B["IdentityEnvBox"]
    A --> C["IdentityEnvMultiDiscrete"] 
    A --> D["IdentityEnvMultiBinary"]
    
    B --> E["Continuous Actions<br/>Box Space"]
    C --> F["Multi-Discrete Actions<br/>MultiDiscrete Space"]
    D --> G["Binary Actions<br/>MultiBinary Space"]
```

#### IdentityEnv Class Hierarchy

- **`IdentityEnv`**: Base class with discrete action/observation spaces
- **`IdentityEnvBox`**: Continuous action spaces with epsilon tolerance for reward calculation
- **`IdentityEnvMultiDiscrete`**: Multi-dimensional discrete action spaces
- **`IdentityEnvMultiBinary`**: Binary action spaces

Each environment implements a simple reward function where the agent receives reward 1 for matching the current state with its action, and 0 otherwise.

### Environment Configuration

```python
# Discrete identity environment
env = IdentityEnv(dim=5, ep_length=100)

# Continuous identity environment  
env = IdentityEnvBox(low=-1, high=1, eps=0.05, ep_length=100)

# Multi-discrete identity environment
env = IdentityEnvMultiDiscrete(dim=3, ep_length=100)
```

Sources: [stable_baselines/common/identity_env.py:8-106](), [tests/test_envs.py:35-39]()

## Results Visualization and Plotting

The `results_plotter` module provides comprehensive tools for visualizing training results and performance analysis.

### Core Plotting Functions

```mermaid
graph TD
    A["load_results()"] --> B["Monitor CSV Data"]
    B --> C["ts2xy()"]
    C --> D["X/Y Coordinate Extraction"]
    D --> E["plot_curves()"]
    E --> F["Performance Visualization"]
    
    G["plot_results()"] --> A
    G --> H["Multi-Directory Analysis"]
    H --> I["Comparative Plotting"]
```

### Supported Visualization Axes

The plotting system supports three different x-axis representations:

| Axis Type | Constant | Description |
|-----------|----------|-------------|
| Timesteps | `X_TIMESTEPS` | Cumulative environment steps |
| Episodes | `X_EPISODES` | Episode count |
| Wall Time | `X_WALLTIME` | Real-world time in hours |

### Rolling Window Analysis

The `window_func()` and `rolling_window()` functions provide smoothed performance curves using configurable window sizes (default: 100 episodes). This helps identify trends in noisy reward data.

### Usage Example

```python
from stable_baselines import results_plotter

# Plot results from multiple training runs
results_plotter.plot_results(
    dirs=["./log1", "./log2"], 
    num_timesteps=1000000,
    xaxis=results_plotter.X_TIMESTEPS,
    task_name="CartPole Training Comparison"
)
```

Sources: [stable_baselines/results_plotter.py:1-147]()

## Environment Validation

The `env_checker` module provides comprehensive validation to ensure environments are compatible with stable-baselines algorithms.

### Validation Pipeline

```mermaid
graph TD
    A["check_env()"] --> B["_check_spaces()"]
    A --> C["_check_returned_values()"]
    A --> D["_check_render()"]
    A --> E["_check_nan()"]
    
    B --> F["Action/Observation Space Validation"]
    C --> G["Reset/Step Method Validation"]
    D --> H["Render Method Validation"]
    E --> I["NaN/Inf Detection"]
    
    F --> J["Compatibility Warnings"]
    G --> J
    H --> J
    I --> J
```

### Key Validation Checks

#### Space Validation
- Verifies `action_space` and `observation_space` inherit from `gym.spaces.Space`
- Checks for unsupported space types (Dict, Tuple) with appropriate warnings
- Validates image input specifications (dtype, bounds, dimensions)

#### Method Validation  
- Confirms `reset()` returns valid observations matching the observation space
- Validates `step()` returns 4-tuple: `(observation, reward, done, info)`
- Ensures reward is numeric, done is boolean, info is dictionary

#### Compatibility Warnings
- Warns about non-standard action space bounds (recommends [-1, 1] normalization)
- Identifies potential issues with image observations
- Detects unsupported observation space types

### Environment Testing Framework

```python
from stable_baselines.common.env_checker import check_env

# Validate custom environment
check_env(custom_env, warn=True, skip_render_check=True)

# Test with identity environments
from stable_baselines.common.identity_env import IdentityEnv
test_env = IdentityEnv(dim=4)
check_env(test_env)
```

Sources: [stable_baselines/common/env_checker.py:1-223](), [tests/test_envs.py:1-150]()

## Experiment Evaluation Framework

Stable-baselines includes a structured approach to running and evaluating experiments across different environments and algorithms.

### Training Script Structure

```mermaid
graph LR
    A["Argument Parsing"] --> B["Environment Setup"]
    B --> C["Model Configuration"]  
    C --> D["Training Loop"]
    D --> E["Model Saving"]
    E --> F["Evaluation Script"]
    F --> G["Performance Analysis"]
```

### Standard Experiment Pattern

1. **Training Phase**:
   - Configure environment and algorithm parameters
   - Implement performance callbacks for monitoring
   - Save trained models with descriptive names

2. **Evaluation Phase**:
   - Load saved models
   - Run evaluation episodes with optional rendering
   - Collect performance statistics

3. **Analysis Phase**:
   - Use results plotter for visualization
   - Compare performance across different configurations
   - Generate performance reports

### Example Experiment Workflow

```python
# Training phase
model = DQN(env=env, policy=MlpPolicy, **params)
model.learn(total_timesteps=100000, callback=performance_callback)
model.save("experiment_model")

# Evaluation phase
model = DQN.load("experiment_model.zip", env)
evaluate_model(model, env, n_episodes=100)

# Analysis phase
plot_results(["./logs"], task_name="Experiment Results")
```

### Testing Integration

The test suite validates algorithm performance on standard environments, ensuring consistent behavior across different configurations and preventing regression:

- **Algorithm Tests**: Verify training and evaluation functionality
- **Environment Tests**: Validate custom environments using the checking framework  
- **Integration Tests**: Test complete training-evaluation pipelines

Sources: [stable_baselines/deepq/experiments/train_cartpole.py:1-52](), [stable_baselines/deepq/experiments/train_mountaincar.py:1-38](), [tests/test_deepq.py:1-27]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/guide/install.rst](docs/guide/install.rst)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/run_docker_cpu.sh](scripts/run_docker_cpu.sh)
- [scripts/run_docker_gpu.sh](scripts/run_docker_gpu.sh)
- [stable_baselines/gail/model.py](stable_baselines/gail/model.py)
- [stable_baselines/her/her.py](stable_baselines/her/her.py)
- [tests/test_atari.py](tests/test_atari.py)
- [tests/test_continuous.py](tests/test_continuous.py)
- [tests/test_identity.py](tests/test_identity.py)
- [tests/test_lstm_policy.py](tests/test_lstm_policy.py)
- [tests/test_save.py](tests/test_save.py)

</details>



This document covers the development workflow, testing infrastructure, and continuous integration system for stable-baselines. It explains how the project ensures code quality through comprehensive testing, automated validation, and containerized development environments.

For information about the actual algorithms being tested, see [Core Algorithms](#3). For details about policy networks used in tests, see [Policy Networks](#4). For environment management during testing, see [Environment Management](#5).

## Testing Architecture

The stable-baselines testing system is built around specialized test environments and comprehensive validation suites that verify algorithm implementations across different scenarios.

### Core Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Environments"
        IdentityEnv["IdentityEnv<br/>Discrete Actions"]
        IdentityEnvBox["IdentityEnvBox<br/>Continuous Actions"]
        CartPoleNoVelEnv["CartPoleNoVelEnv<br/>Memory Required"]
        AtariEnv["Atari Environments<br/>Complex Visual"]
    end
    
    subgraph "Test Categories"
        TestIdentity["test_identity.py<br/>Algorithm Learning"]
        TestContinuous["test_continuous.py<br/>Continuous Control"]
        TestSave["test_save.py<br/>Model Persistence"]
        TestLSTM["test_lstm_policy.py<br/>Recurrent Policies"]
        TestAtari["test_atari.py<br/>Visual Learning"]
    end
    
    subgraph "Algorithm Classes"
        OnPolicy["A2C, ACER, ACKTR<br/>PPO1, PPO2, TRPO"]
        OffPolicy["DQN, DDPG, SAC, TD3"]
        Extensions["GAIL, HER"]
    end
    
    IdentityEnv --> TestIdentity
    IdentityEnvBox --> TestContinuous
    CartPoleNoVelEnv --> TestLSTM
    AtariEnv --> TestAtari
    
    TestIdentity --> OnPolicy
    TestIdentity --> OffPolicy
    TestContinuous --> OffPolicy
    TestSave --> OnPolicy
    TestSave --> OffPolicy
    TestLSTM --> OnPolicy
    TestAtari --> OnPolicy
    TestAtari --> OffPolicy
    
    OnPolicy --> Extensions
    OffPolicy --> Extensions
```

The testing architecture uses purpose-built environments to validate different aspects of algorithm functionality. The `IdentityEnv` class provides a simple learning task where algorithms must learn to output the observation as the action, serving as a basic sanity check for all implementations.

Sources: [tests/test_identity.py:1-137](), [tests/test_continuous.py:1-173](), [stable_baselines/common/identity_env.py:6-12]()

### Algorithm Validation Pipeline

```mermaid
graph LR
    subgraph "Test Execution Flow"
        TestSetup["Test Setup<br/>Environment Creation"]
        ModelInit["Model Initialization<br/>LEARN_FUNC_DICT"]
        Training["Training Phase<br/>learn(total_timesteps)"]
        Evaluation["Evaluation Phase<br/>evaluate_policy()"]
        Validation["Validation Checks<br/>action_probability()"]
        Cleanup["Memory Cleanup<br/>del model, env"]
    end
    
    TestSetup --> ModelInit
    ModelInit --> Training
    Training --> Evaluation
    Evaluation --> Validation
    Validation --> Cleanup
    
    subgraph "Test Parameters"
        LEARN_FUNC_DICT["LEARN_FUNC_DICT<br/>Algorithm Hyperparameters"]
        RewardThreshold["reward_threshold=90<br/>Success Criteria"]
        NEvalEpisodes["n_eval_episodes=20<br/>Evaluation Rounds"]
    end
    
    LEARN_FUNC_DICT --> ModelInit
    RewardThreshold --> Evaluation
    NEvalEpisodes --> Evaluation
```

Each algorithm undergoes systematic validation through the `LEARN_FUNC_DICT` configuration, which defines algorithm-specific hyperparameters optimized for the identity learning task. The validation requires achieving a reward threshold of 90 across 20 evaluation episodes.

Sources: [tests/test_identity.py:12-71](), [tests/test_identity.py:85-88](), [tests/test_continuous.py:117-136]()

## Continuous Integration System

The project uses Travis CI with Docker-based testing to ensure consistent validation across different environments and algorithm combinations.

### CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Travis CI Stages"
        TestStage["Test Stage<br/>Parallel Test Execution"]
        DocStage["Documentation Stage<br/>Sphinx Build"]
        TypeStage["Type Checking Stage<br/>pytype Validation"]
        CoverageStage["Coverage Stage<br/>Codacy Integration"]
    end
    
    subgraph "Test Parallelization"
        TestAH["Unit Tests a-h<br/>TEST_GLOB=[a-h]*"]
        TestIL["Unit Tests i-l<br/>TEST_GLOB=[i-l]*"]
        TestMSA["Unit Tests m-sa<br/>TEST_GLOB={[m-r]*,sa*}"]
        TestSBZ["Unit Tests sb-z<br/>TEST_GLOB={s[b-z]*,[t-z]*}"]
        TestDet["Determinism Tests<br/>TEST_GLOB=0deterministic.py"]
    end
    
    subgraph "Docker Infrastructure"
        CPUImage["stablebaselines/stable-baselines-cpu<br/>v2.10.0"]
        GPUImage["stablebaselines/stable-baselines<br/>v2.10.0"]
        TestScript["run_tests_travis.sh<br/>Test Execution"]
    end
    
    TestStage --> TestAH
    TestStage --> TestIL
    TestStage --> TestMSA
    TestStage --> TestSBZ
    TestStage --> TestDet
    
    CPUImage --> TestScript
    TestScript --> TestAH
    TestScript --> TestIL
    TestScript --> TestMSA
    TestScript --> TestSBZ
    TestScript --> TestDet
    
    DocStage --> CPUImage
    TypeStage --> CPUImage
    CoverageStage --> CPUImage
```

The CI system splits tests into parallel jobs based on filename patterns to avoid memory issues and reduce wall-clock time. Each job runs in an isolated Docker container with pre-installed dependencies.

Sources: [.travis.yml:1-53](), [scripts/run_tests_travis.sh:19]()

### Docker Development Environment

| Component | CPU Image | GPU Image |
|-----------|-----------|-----------|
| Base Image | `ubuntu:16.04` | `nvidia/cuda:9.0-cudnn7-runtime-ubuntu16.04` |
| Tag | `stablebaselines/stable-baselines-cpu` | `stablebaselines/stable-baselines` |
| Dependencies | OpenMPI, CMake, Python 3.5+ | CUDA 9.0, cuDNN 7 + CPU deps |
| Installation | `pip install -e .[mpi,tests,docs]` | Same as CPU |
| Usage | `run_docker_cpu.sh` | `run_docker_gpu.sh` |

The Docker setup provides consistent development environments with all dependencies pre-installed. The images include development tools, testing frameworks, and documentation builders.

Sources: [Dockerfile:1-48](), [scripts/build_docker.sh:1-23](), [scripts/run_docker_cpu.sh:1-12](), [scripts/run_docker_gpu.sh:1-20]()

## Test Categories and Coverage

### Algorithm-Specific Test Suites

```mermaid
graph TD
    subgraph "Discrete Action Tests"
        DiscreteAlgos["A2C, ACER, ACKTR<br/>DQN, PPO1, PPO2, TRPO"]
        IdentityDisc["IdentityEnv(10)<br/>Discrete Action Space"]
        EvalPolicy["evaluate_policy()<br/>reward_threshold=90"]
    end
    
    subgraph "Continuous Action Tests"
        ContinuousAlgos["DDPG, TD3, SAC"]
        IdentityCont["IdentityEnvBox(eps=0.5)<br/>Continuous Action Space"]
        ActionNoise["NormalActionNoise<br/>DDPG/TD3 Exploration"]
    end
    
    subgraph "Persistence Tests"
        SaveFormats["ZIP, CloudPickle<br/>Serialization Formats"]
        StorageMethods["Path, BytesIO<br/>Storage Methods"]
        CustomObjects["CustomMlpPolicy<br/>Custom Object Loading"]
    end
    
    subgraph "Memory Tests"
        LSTMPolicies["MlpLstmPolicy<br/>CustomLSTMPolicy1-4"]
        MemoryEnv["CartPoleNoVelEnv<br/>Requires Memory"]
        LongTerm["100k timesteps<br/>reward >= 150"]
    end
    
    DiscreteAlgos --> IdentityDisc
    IdentityDisc --> EvalPolicy
    
    ContinuousAlgos --> IdentityCont
    ContinuousAlgos --> ActionNoise
    IdentityCont --> EvalPolicy
    
    SaveFormats --> StorageMethods
    StorageMethods --> CustomObjects
    
    LSTMPolicies --> MemoryEnv
    MemoryEnv --> LongTerm
```

Each test category targets specific algorithm capabilities:
- **Identity tests** verify basic learning on simple tasks
- **Continuous tests** validate action space handling and exploration
- **Save/load tests** ensure model persistence across formats
- **LSTM tests** confirm memory-dependent learning

Sources: [tests/test_identity.py:74-89](), [tests/test_continuous.py:109-136](), [tests/test_save.py:38-136](), [tests/test_lstm_policy.py:102-133]()

## Development Workflow

### Build and Test Commands

The project provides standardized commands through `Makefile` for common development tasks:

| Command | Script | Purpose |
|---------|--------|---------|
| `make pytest` | `./scripts/run_tests.sh` | Run test suite with coverage |
| `make type` | `pytype -j auto` | Type checking validation |
| `make doc` | `cd docs && make html` | Build documentation |
| `make docker-cpu` | `./scripts/build_docker.sh` | Build CPU Docker image |
| `make docker-gpu` | `USE_GPU=True ./scripts/build_docker.sh` | Build GPU Docker image |

### Test Execution Patterns

The testing system uses pytest markers to categorize and control test execution:

- `@pytest.mark.slow` - Long-running algorithm training tests
- `@pytest.mark.expensive` - Resource-intensive validation tests
- `@pytest.mark.parametrize` - Parameterized tests across algorithms/policies

Tests automatically handle resource cleanup through try/finally blocks and explicit memory management with `del model, env` statements to prevent memory leaks during continuous integration.

Sources: [Makefile:1-42](), [tests/test_identity.py:74](), [tests/test_lstm_policy.py:101](), [tests/test_continuous.py:34]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [stable_baselines/common/env_checker.py](stable_baselines/common/env_checker.py)
- [stable_baselines/common/identity_env.py](stable_baselines/common/identity_env.py)
- [stable_baselines/gail/model.py](stable_baselines/gail/model.py)
- [stable_baselines/her/her.py](stable_baselines/her/her.py)
- [stable_baselines/results_plotter.py](stable_baselines/results_plotter.py)
- [tests/test_atari.py](tests/test_atari.py)
- [tests/test_continuous.py](tests/test_continuous.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_identity.py](tests/test_identity.py)
- [tests/test_lstm_policy.py](tests/test_lstm_policy.py)
- [tests/test_save.py](tests/test_save.py)

</details>



This document describes the comprehensive testing framework used in stable-baselines to validate reinforcement learning algorithms, environments, and core functionality. The testing framework ensures algorithm correctness, model persistence, and environment compatibility through automated test suites using pytest.

For information about the CI/CD pipeline and automated testing infrastructure, see [CI/CD and Docker](#7.2). For details about custom environment creation and validation, see [Custom Environments](#5.2).

## Testing Architecture Overview

The stable-baselines testing framework is built around several core components that work together to validate different aspects of the reinforcement learning pipeline.

```mermaid
graph TD
    subgraph "Test Suite Structure"
        PYTEST["pytest Test Runner"]
        SLOW["@pytest.mark.slow Tests"]
        EXPENSIVE["@pytest.mark.expensive Tests"]
        PARAM["@pytest.mark.parametrize Tests"]
    end
    
    subgraph "Core Test Categories"
        IDENTITY["Identity Environment Tests"]
        MANIPULATION["Model Manipulation Tests"]
        ENVIRONMENT["Environment Validation Tests"]
        ALGORITHM["Algorithm-Specific Tests"]
    end
    
    subgraph "Test Environments"
        IDENTITYENV["IdentityEnv"]
        IDENTITYBOX["IdentityEnvBox"]
        CARTPOLE["CartPoleNoVelEnv"]
        ATARI["Atari Environments"]
    end
    
    subgraph "Validation Utilities"
        ENVCHECKER["check_env"]
        EVALUATE["evaluate_policy"]
        MONITOR["Monitor Wrapper"]
    end
    
    PYTEST --> IDENTITY
    PYTEST --> MANIPULATION
    PYTEST --> ENVIRONMENT
    PYTEST --> ALGORITHM
    
    IDENTITY --> IDENTITYENV
    IDENTITY --> IDENTITYBOX
    MANIPULATION --> IDENTITYENV
    ALGORITHM --> CARTPOLE
    ALGORITHM --> ATARI
    
    IDENTITY --> EVALUATE
    MANIPULATION --> EVALUATE
    ENVIRONMENT --> ENVCHECKER
    ALGORITHM --> MONITOR
    
    classDef test fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    classDef env fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef util fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    
    class PYTEST,SLOW,EXPENSIVE,PARAM test
    class IDENTITYENV,IDENTITYBOX,CARTPOLE,ATARI env
    class ENVCHECKER,EVALUATE,MONITOR util
```

Sources: [tests/test_identity.py:1-137](), [tests/test_continuous.py:1-173](), [tests/test_save.py:1-210](), [tests/test_atari.py:1-100]()

## Identity Environments for Algorithm Testing

Identity environments are specialized test environments designed to verify that algorithms can learn simple transformations. These environments provide controlled testing scenarios where the optimal policy is known.

### Identity Environment Types

```mermaid
graph LR
    subgraph "Identity Environment Hierarchy"
        BASE["IdentityEnv<br/>Base Class"]
        BOX["IdentityEnvBox<br/>Continuous Actions"]
        MULTI["IdentityEnvMultiDiscrete<br/>Multi-Discrete Actions"]
        BINARY["IdentityEnvMultiBinary<br/>Multi-Binary Actions"]
    end
    
    subgraph "Core Functionality"
        RESET["reset()<br/>Sample new state"]
        STEP["step(action)<br/>Reward if action == state"]
        REWARD["_get_reward()<br/>1 if correct, 0 otherwise"]
        SAMPLE["_choose_next_state()<br/>Random state sampling"]
    end
    
    subgraph "Algorithm Integration"
        DISCRETE["test_identity_discrete"]
        CONTINUOUS["test_identity_continuous"]
        LEARN["LEARN_FUNC_DICT"]
        EVAL["evaluate_policy"]
    end
    
    BASE --> BOX
    BASE --> MULTI
    BASE --> BINARY
    
    BASE --> RESET
    BASE --> STEP
    BASE --> REWARD
    BASE --> SAMPLE
    
    BASE --> DISCRETE
    BOX --> CONTINUOUS
    DISCRETE --> LEARN
    CONTINUOUS --> LEARN
    LEARN --> EVAL
```

The `IdentityEnv` class implements a simple task where the agent must output the current observation as the action to receive a reward of 1, otherwise 0.

Sources: [stable_baselines/common/identity_env.py:8-106](), [tests/test_identity.py:78-106](), [tests/test_identity.py:109-136]()

### Algorithm Validation Tests

The identity environment tests verify that each algorithm can learn the identity transformation within a reasonable number of timesteps.

```mermaid
graph TD
    subgraph "Discrete Action Testing"
        DISC_ALGOS["A2C, ACER, ACKTR<br/>DQN, PPO1, PPO2, TRPO"]
        DISC_ENV["IdentityEnv(10)<br/>10 discrete actions"]
        DISC_TEST["test_identity_discrete"]
        DISC_REWARD["reward_threshold=90"]
    end
    
    subgraph "Continuous Action Testing"
        CONT_ALGOS["DDPG, TD3, SAC"]
        CONT_ENV["IdentityEnvBox(eps=0.5)<br/>Continuous actions"]
        CONT_TEST["test_identity_continuous"]
        CONT_REWARD["reward_threshold=90"]
    end
    
    subgraph "Learning Configuration"
        LEARN_FUNC["LEARN_FUNC_DICT<br/>Algorithm-specific hyperparameters"]
        TIMESTEPS["total_timesteps<br/>3000-4000 steps"]
        EVALUATION["evaluate_policy<br/>n_eval_episodes=20"]
    end
    
    DISC_ALGOS --> DISC_ENV
    DISC_ENV --> DISC_TEST
    DISC_TEST --> LEARN_FUNC
    LEARN_FUNC --> TIMESTEPS
    TIMESTEPS --> EVALUATION
    EVALUATION --> DISC_REWARD
    
    CONT_ALGOS --> CONT_ENV
    CONT_ENV --> CONT_TEST
    CONT_TEST --> TIMESTEPS
```

The `LEARN_FUNC_DICT` contains algorithm-specific hyperparameters tuned for the identity task, ensuring reliable convergence within the test timeframe.

Sources: [tests/test_identity.py:11-71](), [tests/test_identity.py:74-88](), [tests/test_identity.py:108-136]()

## Model Manipulation and Persistence Tests

Model manipulation tests verify that trained models can be saved, loaded, and used across different environments while maintaining their learned behavior.

### Save/Load Test Architecture

```mermaid
graph TD
    subgraph "Model Lifecycle Testing"
        CREATE["model = Algorithm(policy, env)"]
        TRAIN["model.learn(timesteps)"]
        PREDICT1["initial_actions = model.predict(obs)"]
        SAVE["model.save(path)"]
        DELETE["del model"]
        LOAD["model = Algorithm.load(path)"]
        PREDICT2["new_actions = model.predict(obs)"]
        COMPARE["assert np.allclose(actions)"]
    end
    
    subgraph "Storage Methods"
        PATH["File Path Storage"]
        FILELIKE["BytesIO Buffer Storage"]
        ZIP["ZIP Format"]
        CLOUDPICKLE["CloudPickle Format"]
    end
    
    subgraph "Environment Switching"
        SETENV["model.set_env(new_env)"]
        GETENV["model.get_env()"]
        CONTINUE["model.learn(additional_steps)"]
    end
    
    CREATE --> TRAIN
    TRAIN --> PREDICT1
    PREDICT1 --> SAVE
    SAVE --> DELETE
    DELETE --> LOAD
    LOAD --> PREDICT2
    PREDICT2 --> COMPARE
    
    SAVE --> PATH
    SAVE --> FILELIKE
    PATH --> ZIP
    PATH --> CLOUDPICKLE
    
    LOAD --> SETENV
    SETENV --> GETENV
    GETENV --> CONTINUE
```

The test suite validates both file-based and memory-based storage methods, as well as different serialization formats.

Sources: [tests/test_save.py:38-136](), [tests/test_continuous.py:36-115]()

### Custom Objects and Error Handling

```mermaid
graph LR
    subgraph "Custom Policy Testing"
        CUSTOM["CustomMlpPolicy"]
        CORRUPT["Corrupted Serialization"]
        RUNTIME["RuntimeError Expected"]
        RECOVER["Load with custom_objects"]
    end
    
    subgraph "Action Probability Testing"
        PROBTEST["action_probability()"]
        DISCRETE["Discrete: Return probabilities"]
        CONTINUOUS["Continuous: Raise ValueError"]
        LOGPROB["logp=True for log probabilities"]
    end
    
    CUSTOM --> CORRUPT
    CORRUPT --> RUNTIME
    RUNTIME --> RECOVER
    
    PROBTEST --> DISCRETE
    PROBTEST --> CONTINUOUS
    DISCRETE --> LOGPROB
```

Sources: [tests/test_save.py:138-210](), [tests/test_continuous.py:73-101]()

## Environment Validation Framework

The environment validation framework ensures that custom environments follow the Gym API and are compatible with stable-baselines algorithms.

### Environment Checker Architecture

```mermaid
graph TD
    subgraph "Environment Validation Pipeline"
        CHECKENV["check_env(env)"]
        SPACES["_check_spaces()"]
        VALUES["_check_returned_values()"]
        RENDER["_check_render()"]
        NAN["_check_nan()"]
    end
    
    subgraph "Space Validation"
        OBSSPACE["observation_space"]
        ACTSPACE["action_space"]
        INHERIT["gym.spaces.Space inheritance"]
        UNSUPPORTED["_check_unsupported_obs_spaces()"]
    end
    
    subgraph "Value Validation"
        RESET["reset() return validation"]
        STEP["step() return validation"]
        OBSCHECK["_check_obs()"]
        REWARD["Reward type checking"]
        DONE["Done boolean checking"]
        INFO["Info dict checking"]
    end
    
    subgraph "Advanced Checks"
        IMAGE["_check_image_input()"]
        GOAL["GoalEnv compute_reward()"]
        VECNAN["VecCheckNan wrapper"]
    end
    
    CHECKENV --> SPACES
    CHECKENV --> VALUES
    CHECKENV --> RENDER
    CHECKENV --> NAN
    
    SPACES --> OBSSPACE
    SPACES --> ACTSPACE
    SPACES --> INHERIT
    SPACES --> UNSUPPORTED
    
    VALUES --> RESET
    VALUES --> STEP
    RESET --> OBSCHECK
    STEP --> OBSCHECK
    STEP --> REWARD
    STEP --> DONE
    STEP --> INFO
    
    VALUES --> IMAGE
    VALUES --> GOAL
    NAN --> VECNAN
```

The `check_env` function performs comprehensive validation of environment implementations, catching common implementation errors.

Sources: [stable_baselines/common/env_checker.py:166-223](), [tests/test_envs.py:15-82]()

## Test Organization and Execution

### Test Markers and Categorization

The testing framework uses pytest markers to categorize tests by execution time and resource requirements:

| Marker | Description | Usage |
|--------|-------------|-------|
| `@pytest.mark.slow` | Tests requiring longer execution time | Algorithm convergence tests |
| `@pytest.mark.expensive` | Resource-intensive tests | LSTM training validation |
| `@pytest.mark.parametrize` | Parameterized tests across algorithms/configurations | Cross-algorithm validation |

### Test Execution Flow

```mermaid
graph TD
    subgraph "Test Discovery"
        COLLECT["pytest collection"]
        MARKERS["Apply markers filtering"]
        PARAMS["Expand parametrized tests"]
    end
    
    subgraph "Test Execution"
        SETUP["Test setup/fixtures"]
        RUN["Test execution"]
        TEARDOWN["Cleanup/teardown"]
        ASSERT["Assertion validation"]
    end
    
    subgraph "Result Handling"
        PASS["Test passed"]
        FAIL["Test failed"]
        SKIP["Test skipped"]
        REPORT["Generate report"]
    end
    
    COLLECT --> MARKERS
    MARKERS --> PARAMS
    PARAMS --> SETUP
    SETUP --> RUN
    RUN --> TEARDOWN
    TEARDOWN --> ASSERT
    ASSERT --> PASS
    ASSERT --> FAIL
    ASSERT --> SKIP
    PASS --> REPORT
    FAIL --> REPORT
    SKIP --> REPORT
```

Sources: [tests/test_identity.py:74-77](), [tests/test_lstm_policy.py:101](), [tests/test_save.py:38-41]()

### Testing Utilities and Helpers

The framework provides several utility functions for common testing operations:

- `evaluate_policy()`: Evaluates trained models with specified reward thresholds
- `DummyVecEnv`: Wrapper for single environments in vectorized interface
- `Monitor`: Environment wrapper for episode statistics collection
- `_assert_eq()`: Custom assertion helper for subprocess return codes

Sources: [stable_baselines/common/evaluation.py](), [tests/test_common.py](), [tests/test_continuous.py:117-122]()

---

# Page: CI/CD and Docker

# CI/CD and Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/guide/install.rst](docs/guide/install.rst)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/run_docker_cpu.sh](scripts/run_docker_cpu.sh)
- [scripts/run_docker_gpu.sh](scripts/run_docker_gpu.sh)
- [scripts/run_tests.sh](scripts/run_tests.sh)
- [setup.cfg](setup.cfg)
- [tests/test_tensorboard.py](tests/test_tensorboard.py)

</details>



This document covers the continuous integration, continuous deployment (CI/CD), and Docker containerization infrastructure used in stable-baselines. This includes the Travis CI pipeline configuration, Docker image management, automated testing workflows, and development environment setup.

For information about the testing framework itself, see [Testing Framework](#7.1). For installation procedures including Docker usage, see [Installation](#2.1).

## CI/CD Pipeline Overview

The stable-baselines project uses Travis CI for continuous integration, with a multi-stage pipeline that runs tests, documentation builds, and code quality checks in parallel Docker containers.

### Travis CI Configuration

The CI pipeline is defined in `.travis.yml` and uses a Docker-based testing strategy with the following key characteristics:

- **Base Environment**: Python 3.5 with Docker service enabled
- **Docker Image**: `stablebaselines/stable-baselines-cpu:v2.10.0` for all CI jobs
- **Parallel Execution**: Tests are split into multiple parallel jobs to reduce wall-clock time and prevent out-of-memory errors

The pipeline includes these stages:

| Stage | Job Name | Purpose | Test Glob Pattern |
|-------|----------|---------|-------------------|
| Test | Unit Tests a-h | First test batch | `[a-h]*` |
| Test | Unit Tests i-l | Second test batch | `[i-l]*` |
| Test | Unit Tests m-sa | Third test batch | `{[m-r]*,sa*}` |
| Test | Unit Tests sb-z | Fourth test batch | `{s[b-z]*,[t-z]*}` |
| Test | Unit Tests determinism | Determinism tests | `0deterministic.py` |
| Test | Sphinx Documentation | Documentation build | N/A |
| Test | Type Checking | Static type analysis | N/A |
| Codacy Trigger | Coverage Analysis | Code coverage report | N/A |

```mermaid
graph TD
    subgraph "Travis CI Pipeline"
        START["CI Trigger<br/>(Push/PR)"]
        DOCKER_PULL["Docker Pull<br/>stablebaselines/stable-baselines-cpu:v2.10.0"]
        
        subgraph "Parallel Test Jobs"
            TEST1["Unit Tests a-h<br/>run_tests_travis.sh '[a-h]*'"]
            TEST2["Unit Tests i-l<br/>run_tests_travis.sh '[i-l]*'"]
            TEST3["Unit Tests m-sa<br/>run_tests_travis.sh '{[m-r]*,sa*}'"]
            TEST4["Unit Tests sb-z<br/>run_tests_travis.sh '{s[b-z]*,[t-z]*}'"]
            TEST5["Unit Tests determinism<br/>run_tests_travis.sh '0deterministic.py'"]
        end
        
        subgraph "Quality Checks"
            DOCS["Sphinx Documentation<br/>make clean && make html"]
            TYPE["Type Checking<br/>pytype --version && pytype"]
        end
        
        CODACY["Codacy Coverage<br/>codacy-coverage-reporter.jar final"]
    end
    
    START --> DOCKER_PULL
    DOCKER_PULL --> TEST1
    DOCKER_PULL --> TEST2
    DOCKER_PULL --> TEST3
    DOCKER_PULL --> TEST4
    DOCKER_PULL --> TEST5
    DOCKER_PULL --> DOCS
    DOCKER_PULL --> TYPE
    
    TEST1 --> CODACY
    TEST2 --> CODACY
    TEST3 --> CODACY
    TEST4 --> CODACY
    TEST5 --> CODACY
    DOCS --> CODACY
    TYPE --> CODACY
```

Sources: [.travis.yml:1-53]()

## Docker Infrastructure

### Image Architecture

The stable-baselines Docker infrastructure supports both CPU and GPU environments with a flexible build system that creates versioned images for development and testing.

```mermaid
graph TB
    subgraph "Base Images"
        UBUNTU["ubuntu:16.04<br/>(CPU Base)"]
        NVIDIA["nvidia/cuda:9.0-cudnn7-runtime-ubuntu16.04<br/>(GPU Base)"]
    end
    
    subgraph "Build Arguments"
        PARENT_IMAGE["PARENT_IMAGE<br/>(Build Arg)"]
        USE_GPU["USE_GPU<br/>(Build Arg)"]
    end
    
    subgraph "Built Images"
        CPU_IMAGE["stablebaselines/stable-baselines-cpu<br/>(CPU Image)"]
        GPU_IMAGE["stablebaselines/stable-baselines<br/>(GPU Image)"]
    end
    
    subgraph "Build Process"
        DOCKERFILE["Dockerfile<br/>System Dependencies<br/>Python Environment<br/>stable-baselines Installation"]
        BUILD_SCRIPT["build_docker.sh<br/>Image Building & Tagging"]
    end
    
    UBUNTU --> PARENT_IMAGE
    NVIDIA --> PARENT_IMAGE
    PARENT_IMAGE --> DOCKERFILE
    USE_GPU --> DOCKERFILE
    
    DOCKERFILE --> BUILD_SCRIPT
    BUILD_SCRIPT --> CPU_IMAGE
    BUILD_SCRIPT --> GPU_IMAGE
```

Sources: [Dockerfile:1-48](), [scripts/build_docker.sh:1-23]()

### Docker Image Contents

The Docker images contain a complete development environment with the following components:

**System Dependencies** (installed via apt-get):
- `cmake` - Build system
- `libopenmpi-dev` - MPI support for distributed algorithms
- `python3-dev` - Python development headers
- `zlib1g-dev` - Compression library
- `default-jre` - Java runtime for Codacy coverage reporter
- Various system libraries for GUI support

**Python Environment**:
- Virtual environment at `/root/venv`
- stable-baselines installed in development mode with `[mpi,tests,docs]` extras
- All testing and documentation dependencies

**Additional Tools**:
- Codacy coverage reporter JAR for code coverage analysis

Sources: [Dockerfile:5-46]()

### Build System

The Docker build system is controlled by the `build_docker.sh` script and integrated with the Makefile:

```mermaid
graph LR
    subgraph "Build Triggers"
        MAKEFILE_CPU["make docker-cpu"]
        MAKEFILE_GPU["make docker-gpu"]
        MAKEFILE_ALL["make docker"]
    end
    
    subgraph "Build Script"
        BUILD_SCRIPT["build_docker.sh"]
        VERSION_CHECK["Read version.txt<br/>v2.10.0"]
        PARENT_SELECT["Select Parent Image<br/>CPU: ubuntu:16.04<br/>GPU: nvidia/cuda:9.0-cudnn7-runtime-ubuntu16.04"]
        DOCKER_BUILD["docker build<br/>--build-arg PARENT_IMAGE<br/>--build-arg USE_GPU"]
        TAG_VERSION["Tag with version<br/>:v2.10.0"]
        TAG_LATEST["Tag as :latest"]
    end
    
    subgraph "Registry Push"
        PUSH_CHECK["if RELEASE=True"]
        PUSH_VERSION["docker push :version"]
        PUSH_LATEST["docker push :latest"]
    end
    
    MAKEFILE_CPU --> BUILD_SCRIPT
    MAKEFILE_GPU --> BUILD_SCRIPT
    MAKEFILE_ALL --> BUILD_SCRIPT
    
    BUILD_SCRIPT --> VERSION_CHECK
    VERSION_CHECK --> PARENT_SELECT
    PARENT_SELECT --> DOCKER_BUILD
    DOCKER_BUILD --> TAG_VERSION
    TAG_VERSION --> TAG_LATEST
    TAG_LATEST --> PUSH_CHECK
    PUSH_CHECK --> PUSH_VERSION
    PUSH_CHECK --> PUSH_LATEST
```

Sources: [scripts/build_docker.sh:1-23](), [Makefile:23-29]()

## Testing Integration

### Docker-Based Testing

The testing infrastructure uses Docker containers to ensure consistent test environments across different systems. Two shell scripts provide convenient interfaces for running tests:

**GPU Testing** (`run_docker_gpu.sh`):
- Detects nvidia-docker version (legacy vs. modern)
- Uses `--runtime=nvidia` for older nvidia-docker2
- Uses `--gpus all` for newer Docker with NVIDIA Container Toolkit
- Mounts source code and executes test commands

**CPU Testing** (`run_docker_cpu.sh`):
- Uses standard Docker runtime
- Same mounting and execution pattern as GPU version

```mermaid
graph TD
    subgraph "Test Execution Flow"
        CMD_INPUT["Command Input<br/>e.g., 'pytest tests/'"]
        
        subgraph "GPU Path"
            GPU_DETECT["Detect nvidia-docker<br/>which nvidia-docker"]
            GPU_OLD["Old Style<br/>--runtime=nvidia"]
            GPU_NEW["New Style<br/>--gpus all"]
            GPU_RUN["docker run stablebaselines/stable-baselines:v2.10.0"]
        end
        
        subgraph "CPU Path"
            CPU_RUN["docker run stablebaselines/stable-baselines-cpu:v2.10.0"]
        end
        
        subgraph "Common Options"
            MOUNT["--mount src=$(pwd),target=/root/code/stable-baselines,type=bind"]
            NETWORK["--network host --ipc=host"]
            INTERACTIVE["-it --rm"]
        end
        
        EXECUTE["bash -c 'cd /root/code/stable-baselines/ && $cmd_line'"]
    end
    
    CMD_INPUT --> GPU_DETECT
    CMD_INPUT --> CPU_RUN
    
    GPU_DETECT --> GPU_OLD
    GPU_DETECT --> GPU_NEW
    GPU_OLD --> GPU_RUN
    GPU_NEW --> GPU_RUN
    
    GPU_RUN --> MOUNT
    CPU_RUN --> MOUNT
    MOUNT --> NETWORK
    NETWORK --> INTERACTIVE
    INTERACTIVE --> EXECUTE
```

Sources: [scripts/run_docker_gpu.sh:1-20](), [scripts/run_docker_cpu.sh:1-12]()

### Test Configuration

The testing configuration is managed through `setup.cfg` with pytest-specific settings:

- **Deterministic Testing**: `PYTHONHASHSEED=0` for reproducible test ordering
- **Warning Filters**: Suppresses known warnings from TensorFlow and Gym
- **Coverage Integration**: Configured for code coverage reporting

Sources: [setup.cfg:5-19]()

## Development Workflow

### Local Development

Developers can use the Docker infrastructure for local development and testing:

```bash
# Build images locally
make docker-cpu          # Build CPU-only image
make docker-gpu          # Build GPU image
make docker              # Build both images

# Run tests
./scripts/run_docker_cpu.sh pytest tests/
./scripts/run_docker_gpu.sh pytest tests/

# Interactive development
./scripts/run_docker_cpu.sh bash
```

### Integration with CI

The Docker images used in CI are pre-built and hosted on Docker Hub. The CI pipeline:

1. Pulls the appropriate image (`stablebaselines/stable-baselines-cpu:v2.10.0`)
2. Mounts the source code into the container
3. Executes test commands within the containerized environment
4. Collects and reports coverage data

This approach ensures that:
- Tests run in identical environments locally and in CI
- Dependencies are pre-installed and cached
- Different Python/system configurations don't cause test failures
- GPU and CPU testing can use appropriate base images

Sources: [.travis.yml:15-19](), [.travis.yml:42-46]()

### Makefile Integration

The `Makefile` provides convenient targets for common development tasks:

| Target | Purpose | Command |
|--------|---------|---------|
| `pytest` | Run local tests | `./scripts/run_tests.sh` |
| `type` | Type checking | `pytype -j auto` |
| `doc` | Build documentation | `cd docs && make html` |
| `docker-cpu` | Build CPU Docker image | `./scripts/build_docker.sh` |
| `docker-gpu` | Build GPU Docker image | `USE_GPU=True ./scripts/build_docker.sh` |

Sources: [Makefile:1-42]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/guide/vec_envs.rst](docs/guide/vec_envs.rst)
- [stable_baselines/common/vec_env/base_vec_env.py](stable_baselines/common/vec_env/base_vec_env.py)
- [stable_baselines/common/vec_env/dummy_vec_env.py](stable_baselines/common/vec_env/dummy_vec_env.py)
- [stable_baselines/common/vec_env/subproc_vec_env.py](stable_baselines/common/vec_env/subproc_vec_env.py)
- [stable_baselines/gail/dataset/dataset.py](stable_baselines/gail/dataset/dataset.py)
- [stable_baselines/gail/dataset/record_expert.py](stable_baselines/gail/dataset/record_expert.py)
- [stable_baselines/version.txt](stable_baselines/version.txt)
- [tests/test_gail.py](tests/test_gail.py)
- [tests/test_vec_envs.py](tests/test_vec_envs.py)

</details>



This document covers advanced features and optimization techniques in stable-baselines, including expert demonstration handling, distributed training, and performance optimization strategies. These topics are intended for users who need to scale their reinforcement learning workflows, work with imitation learning, or optimize training performance.

For basic usage and core algorithms, see [Getting Started](#2) and [Core Algorithms](#3). For environment management fundamentals, see [Environment Management](#5).

## Expert Trajectory Generation and Management

The stable-baselines library provides comprehensive tools for generating, managing, and utilizing expert demonstrations for imitation learning and GAIL (Generative Adversarial Imitation Learning).

### Expert Trajectory Generation

The `generate_expert_traj` function creates expert demonstrations from trained models or callable policies. It supports both traditional RL environments and image-based environments with automatic image compression and storage.

```mermaid
graph TD
    subgraph "Expert Trajectory Generation System"
        Model["BaseRLModel or Callable"]
        GenTraj["generate_expert_traj()"]
        Env["Environment"]
        
        subgraph "Data Processing"
            RecordImages["Image Recording"]
            CompressImages["CV2 Image Compression"]
            NumpyArray["Numpy Array Storage"]
        end
        
        subgraph "Output Formats"
            NPZ["NPZ Archive"]
            ImageFolder["Image Folder"]
            Dict["Dictionary Structure"]
        end
    end
    
    Model --> GenTraj
    Env --> GenTraj
    GenTraj --> RecordImages
    GenTraj --> NumpyArray
    RecordImages --> CompressImages
    CompressImages --> ImageFolder
    NumpyArray --> NPZ
    GenTraj --> Dict
```

**Expert Trajectory Data Structure**

The expert dataset follows a standardized dictionary structure:

| Key | Description | Shape |
|-----|-------------|--------|
| `actions` | Actions taken by expert | `(n_timesteps, action_dim)` |
| `obs` | Observations or image paths | `(n_timesteps, obs_dim)` |
| `rewards` | Rewards received | `(n_timesteps,)` |
| `episode_returns` | Cumulative episode returns | `(n_episodes,)` |
| `episode_starts` | Episode boundary indicators | `(n_timesteps,)` |

Sources: [stable_baselines/gail/dataset/record_expert.py:14-183](), [stable_baselines/gail/dataset/dataset.py:16-21]()

### Expert Dataset Management

The `ExpertDataset` class provides sophisticated data loading and preprocessing capabilities with support for parallel processing and memory-efficient image handling.

```mermaid
graph LR
    subgraph "ExpertDataset Architecture"
        NPZFile["NPZ File"]
        TrajData["Trajectory Data"]
        
        subgraph "Dataset Processing"
            ExpertDataset["ExpertDataset"]
            TrainSplit["Train Split"]
            ValSplit["Validation Split"]
        end
        
        subgraph "Data Loading"
            DataLoader["DataLoader"]
            Parallel["Joblib Parallel"]
            Queue["Multiprocessing Queue"]
        end
        
        subgraph "Output"
            Batches["Preprocessed Batches"]
            Images["Loaded Images"]
        end
    end
    
    NPZFile --> ExpertDataset
    TrajData --> ExpertDataset
    ExpertDataset --> TrainSplit
    ExpertDataset --> ValSplit
    TrainSplit --> DataLoader
    ValSplit --> DataLoader
    DataLoader --> Parallel
    DataLoader --> Queue
    Parallel --> Batches
    Queue --> Images
```

**Key Features:**

- **Parallel Image Loading**: Uses `joblib.Parallel` with configurable backends (`threading`, `multiprocessing`, `loky`)
- **Memory Management**: Implements queue-based processing to control memory usage
- **Train/Validation Splits**: Automatic data splitting for behavior cloning
- **Sequential Mode**: Memory-efficient sequential processing for CI/testing environments

Sources: [stable_baselines/gail/dataset/dataset.py:12-192](), [stable_baselines/gail/dataset/dataset.py:194-372]()

## Distributed and Parallel Training

Stable-baselines supports multiple approaches to distributed and parallel training, ranging from vectorized environments to full MPI-based distributed training.

### Vectorized Environment Architecture

The vectorized environment system enables parallel execution of multiple environment instances, significantly improving sample collection efficiency.

```mermaid
graph TD
    subgraph "VecEnv Hierarchy"
        VecEnv["VecEnv (Abstract Base)"]
        VecEnvWrapper["VecEnvWrapper"]
        
        subgraph "Implementations"
            DummyVecEnv["DummyVecEnv<br/>Sequential Execution"]
            SubprocVecEnv["SubprocVecEnv<br/>Multi-process Execution"]
        end
        
        subgraph "Communication"
            Pipes["Multiprocessing Pipes"]
            Worker["_worker() Process"]
            Commands["Command Protocol"]
        end
    end
    
    VecEnv --> VecEnvWrapper
    VecEnv --> DummyVecEnv
    VecEnv --> SubprocVecEnv
    SubprocVecEnv --> Pipes
    Pipes --> Worker
    Worker --> Commands
```

**VecEnv Command Protocol:**

| Command | Purpose | Data |
|---------|---------|------|
| `'step'` | Execute environment step | Action |
| `'reset'` | Reset environment | None |
| `'seed'` | Set random seed | Seed value |
| `'render'` | Render environment | Render mode |
| `'get_spaces'` | Get observation/action spaces | None |
| `'env_method'` | Call environment method | Method name + args |
| `'get_attr'` | Get environment attribute | Attribute name |
| `'set_attr'` | Set environment attribute | Attribute name + value |

Sources: [stable_baselines/common/vec_env/base_vec_env.py:35-213](), [stable_baselines/common/vec_env/subproc_vec_env.py:12-49]()

### Multi-Process Environment Execution

`SubprocVecEnv` implements true parallel environment execution using Python's multiprocessing module with careful attention to thread safety and process management.

**Process Start Methods:**

| Method | Thread Safety | Memory Overhead | Compatibility |
|--------|---------------|-----------------|---------------|
| `fork` | ❌ | Low | Linux/macOS only |
| `spawn` | ✅ | High | Cross-platform |
| `forkserver` | ✅ | Medium | Linux/macOS only |

```python
# Default start method selection logic
if start_method is None:
    start_method = os.environ.get("DEFAULT_START_METHOD")
    
if start_method is None:
    forkserver_available = 'forkserver' in multiprocessing.get_all_start_methods()
    start_method = 'forkserver' if forkserver_available else 'spawn'
```

**Critical Threading Considerations:**

- TensorFlow sessions are not thread-safe with `fork` method
- `forkserver` and `spawn` require code wrapping in `if __name__ == "__main__":`
- Process daemon flag ensures cleanup on main process termination

Sources: [stable_baselines/common/vec_env/subproc_vec_env.py:76-110](), [stable_baselines/common/vec_env/subproc_vec_env.py:59-67]()

### MPI Distributed Training

For algorithms like PPO1 and TRPO, stable-baselines supports MPI (Message Passing Interface) based distributed training across multiple machines or processes.

```mermaid
graph TB
    subgraph "MPI Training Architecture"
        Master["Master Process<br/>Rank 0"]
        Worker1["Worker Process<br/>Rank 1"]
        Worker2["Worker Process<br/>Rank N"]
        
        subgraph "MPI Operations"
            AllReduce["MPI Allreduce<br/>Gradient Averaging"]
            Broadcast["MPI Broadcast<br/>Parameter Sync"]
            Gather["MPI Gather<br/>Experience Collection"]
        end
        
        subgraph "Training Components"
            MPIAdam["MPI Adam Optimizer"]
            RunningMeanStd["MPI Running Mean/Std"]
            Experience["Distributed Experience"]
        end
    end
    
    Master --> AllReduce
    Worker1 --> AllReduce
    Worker2 --> AllReduce
    AllReduce --> Broadcast
    Broadcast --> Master
    Broadcast --> Worker1
    Broadcast --> Worker2
    
    Master --> MPIAdam
    Worker1 --> MPIAdam
    Worker2 --> MPIAdam
    
    Experience --> Gather
    Gather --> RunningMeanStd
```

**MPI Training Execution:**

```bash
# Single machine, multiple processes
mpirun --allow-run-as-root -np 2 python -m stable_baselines.ppo1.experiments.train_cartpole

# MPI components testing
mpirun --allow-run-as-root -np 2 python -m stable_baselines.common.mpi_adam
mpirun --allow-run-as-root -np 2 python -m stable_baselines.common.mpi_running_mean_std
```

Sources: [.github/workflows/ci.yml:37-47](), [docs/guide/vec_envs.rst:32-37]()

## Performance Optimization Strategies

### Environment Vectorization Performance

The choice between `DummyVecEnv` and `SubprocVecEnv` significantly impacts performance based on environment computational complexity.

**Performance Guidelines:**

| Environment Type | Recommended VecEnv | Reasoning |
|------------------|-------------------|-----------|
| Simple (CartPole, etc.) | `DummyVecEnv` | Multiprocessing overhead > computation |
| Complex Physics | `SubprocVecEnv` | Parallel computation benefits |
| Image Processing | `SubprocVecEnv` | CPU-intensive preprocessing |
| I/O Bound | `SubprocVecEnv` | Non-blocking I/O operations |

```mermaid
graph LR
    subgraph "Performance Optimization Flow"
        EnvComplexity["Environment<br/>Complexity Analysis"]
        
        subgraph "Decision Logic"
            Simple["Simple Environment<br/>Low CPU Usage"]
            Complex["Complex Environment<br/>High CPU Usage"]
        end
        
        subgraph "VecEnv Selection"
            DummyChoice["DummyVecEnv<br/>Sequential"]
            SubprocChoice["SubprocVecEnv<br/>Parallel"]
        end
        
        subgraph "Performance Metrics"
            Throughput["Samples/Second"]
            MemoryUsage["Memory Usage"]
            CPUUtilization["CPU Utilization"]
        end
    end
    
    EnvComplexity --> Simple
    EnvComplexity --> Complex
    Simple --> DummyChoice
    Complex --> SubprocChoice
    DummyChoice --> Throughput
    SubprocChoice --> Throughput
    DummyChoice --> MemoryUsage
    SubprocChoice --> MemoryUsage
```

### Memory Management

**Expert Dataset Memory Optimization:**

- **Sequential Processing**: Use `sequential_preprocessing=True` for memory-constrained environments
- **Image Compression**: Automatic JPEG/PNG compression for image observations
- **Batch Size Tuning**: Balance memory usage with training efficiency
- **Queue Length Control**: Limit `max_queue_len` to prevent memory overflow

**Vectorized Environment Memory Management:**

- **Process Cleanup**: Automatic process termination on environment close
- **Terminal Observation Handling**: Efficient storage of episode-ending observations
- **Observation Buffer Management**: Pre-allocated buffers for observation storage

Sources: [stable_baselines/common/vec_env/dummy_vec_env.py:29-36](), [stable_baselines/gail/dataset/dataset.py:220-245](), [stable_baselines/common/vec_env/subproc_vec_env.py:133-143]()

### Parallel Data Loading

The `DataLoader` class implements sophisticated parallel data loading with configurable backends and worker processes.

**Backend Selection:**

| Backend | Use Case | Thread Safety | Performance |
|---------|----------|---------------|-------------|
| `threading` | I/O bound tasks | Good | Medium |
| `multiprocessing` | CPU bound tasks | Excellent | High |
| `loky` | Robust processing | Excellent | High |
| `sequential` | Debugging/CI | Perfect | Low |

**Configuration Parameters:**

```python
DataLoader(
    indices=indices,
    observations=observations,
    actions=actions,
    batch_size=64,
    n_workers=4,              # Parallel workers
    max_queue_len=10,         # Memory control
    backend='threading',      # Joblib backend
    sequential=False          # Disable for production
)
```

Sources: [stable_baselines/gail/dataset/dataset.py:220-245](), [stable_baselines/gail/dataset/dataset.py:287-320]()

---

# Page: Expert Trajectory Generation

# Expert Trajectory Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [stable_baselines/gail/dataset/dataset.py](stable_baselines/gail/dataset/dataset.py)
- [stable_baselines/gail/dataset/record_expert.py](stable_baselines/gail/dataset/record_expert.py)
- [stable_baselines/version.txt](stable_baselines/version.txt)
- [tests/test_gail.py](tests/test_gail.py)

</details>



## Purpose and Scope

Expert Trajectory Generation provides functionality for creating and managing expert demonstration datasets used in imitation learning, specifically with GAIL (Generative Adversarial Imitation Learning). This system allows you to record trajectories from trained RL agents or custom expert policies and store them in a standardized format for later use in behavior cloning and adversarial imitation learning.

For information about using these expert trajectories with GAIL training, see [Advanced Extensions](#3.3). For general environment management and vectorization concepts, see [Environment Management](#5).

## System Overview

The expert trajectory generation system consists of three main components: trajectory recording, dataset management, and data loading. The system can work with both traditional vector observations and image-based observations, handling the complexities of data storage and preprocessing automatically.

### Expert Trajectory Generation Architecture

```mermaid
graph TD
    subgraph "Trajectory Generation"
        GEN["generate_expert_traj()"]
        MODEL["RL Model or Callable"]
        ENV["Environment"]
    end
    
    subgraph "Data Storage"
        NPZ["NPZ Archive"]
        IMG["Image Folder"]
        DICT["NumPy Dictionary"]
    end
    
    subgraph "Dataset Management"
        DATASET["ExpertDataset"]
        LOADER["DataLoader"]
        BATCH["Batch Iterator"]
    end
    
    subgraph "Usage"
        GAIL["GAIL Training"]
        BC["Behavior Cloning"]
        PRETRAIN["Model Pretraining"]
    end
    
    MODEL --> GEN
    ENV --> GEN
    GEN --> NPZ
    GEN --> IMG
    GEN --> DICT
    
    NPZ --> DATASET
    IMG --> DATASET
    DATASET --> LOADER
    LOADER --> BATCH
    
    BATCH --> GAIL
    BATCH --> BC
    BATCH --> PRETRAIN
```

Sources: [stable_baselines/gail/dataset/record_expert.py:14-35](), [stable_baselines/gail/dataset/dataset.py:12-32](), [tests/test_gail.py:47-81]()

## Core Components

### Trajectory Recording

The `generate_expert_traj` function serves as the primary interface for recording expert demonstrations. It can work with trained RL models or custom callable functions as expert policies.

### Core Recording Components

```mermaid
graph TB
    subgraph "Expert Sources"
        RLMODEL["BaseRLModel"]
        CALLABLE["Callable Function"]
    end
    
    subgraph "generate_expert_traj Function"
        VALIDATE["Input Validation"]
        ENVCHECK["Environment Checks"]
        IMGDETECT["Image Detection"]
        RECORD["Recording Loop"]
        SAVE["Data Saving"]
    end
    
    subgraph "Output Data Structure"
        ACTIONS["actions array"]
        OBS["obs array"]
        REWARDS["rewards array"]
        RETURNS["episode_returns array"]
        STARTS["episode_starts array"]
    end
    
    RLMODEL --> VALIDATE
    CALLABLE --> VALIDATE
    VALIDATE --> ENVCHECK
    ENVCHECK --> IMGDETECT
    IMGDETECT --> RECORD
    RECORD --> SAVE
    
    SAVE --> ACTIONS
    SAVE --> OBS
    SAVE --> REWARDS
    SAVE --> RETURNS
    SAVE --> STARTS
```

Sources: [stable_baselines/gail/dataset/record_expert.py:14-183](), [tests/test_gail.py:54-81]()

The recording process handles several key aspects:

- **Environment Compatibility**: Supports both single environments and vectorized environments, with automatic detection
- **Observation Types**: Handles Box and Discrete observation spaces, with special handling for image observations
- **Action Types**: Supports both continuous (Box) and discrete action spaces
- **Data Storage**: Can save observations as numpy arrays or as image file paths for memory efficiency

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | BaseRLModel or callable | The expert policy to record from |
| `save_path` | str | Path where trajectory data will be saved (without extension) |
| `env` | gym.Env | Environment to record in (optional if model has environment) |
| `n_timesteps` | int | Training steps for model before recording |
| `n_episodes` | int | Number of episodes to record |
| `image_folder` | str | Folder name for storing image observations |

Sources: [stable_baselines/gail/dataset/record_expert.py:14-35]()

### Dataset Management

The `ExpertDataset` class manages loading and preprocessing of recorded expert trajectories for use in training algorithms.

### ExpertDataset Architecture

```mermaid
graph LR
    subgraph "Data Sources"
        NPZFILE["NPZ File"]
        TRAJDATA["Trajectory Dict"]
    end
    
    subgraph "ExpertDataset"
        INIT["__init__()"]
        SPLIT["Train/Val Split"]
        PREPROCESS["Data Preprocessing"]
        DATALOADERS["DataLoader Creation"]
    end
    
    subgraph "Data Access"
        TRAINLOADER["train_loader"]
        VALLOADER["val_loader"]
        GAILLOADER["dataloader"]
        BATCH["get_next_batch()"]
    end
    
    NPZFILE --> INIT
    TRAJDATA --> INIT
    INIT --> SPLIT
    SPLIT --> PREPROCESS
    PREPROCESS --> DATALOADERS
    
    DATALOADERS --> TRAINLOADER
    DATALOADERS --> VALLOADER
    DATALOADERS --> GAILLOADER
    
    TRAINLOADER --> BATCH
    VALLOADER --> BATCH
    GAILLOADER --> BATCH
```

Sources: [stable_baselines/gail/dataset/dataset.py:36-110](), [stable_baselines/gail/dataset/dataset.py:162-182]()

Key features of `ExpertDataset`:

- **Flexible Input**: Can load from NPZ files or accept trajectory data directly
- **Data Validation**: Ensures consistency between observations and actions
- **Memory Management**: Handles both in-memory data and image file references
- **Train/Validation Split**: Automatic splitting for behavior cloning applications

### Data Loading and Preprocessing

The `DataLoader` class handles efficient batch generation with support for multiprocessing and image loading.

## Usage Patterns

### Basic Expert Generation

The most common usage involves generating trajectories from a trained RL model:

```python
# Train a model first
model = PPO2('MlpPolicy', 'CartPole-v1')
model.learn(total_timesteps=10000)

# Generate expert trajectories
dataset = generate_expert_traj(model, 'expert_cartpole', n_episodes=100)
```

Sources: [tests/test_gail.py:54-65]()

### Using Callable Experts

For custom expert policies, you can use callable functions:

```python
def expert_policy(obs):
    # Custom expert logic
    return action

generate_expert_traj(expert_policy, 'custom_expert', env, n_episodes=50)
```

Sources: [tests/test_gail.py:88-92]()

### Image-Based Environments

For environments with image observations, the system automatically detects and handles image storage:

```python
env = make_atari_env('BreakoutNoFrameskip-v4', num_env=1)
model = A2C('CnnPolicy', env)
dataset = generate_expert_traj(model, 'expert_breakout', 
                             n_episodes=10, 
                             image_folder='breakout_images')
```

Sources: [tests/test_gail.py:52-53](), [stable_baselines/gail/dataset/record_expert.py:56-84]()

## Data Format and Storage

### NPZ Archive Structure

Expert trajectories are stored as compressed NumPy archives with the following structure:

| Key | Shape | Description |
|-----|-------|-------------|
| `actions` | `(N,) + action_shape` | Actions taken by the expert |
| `obs` | `(N,) + obs_shape` or `(N,)` | Observations or image file paths |
| `rewards` | `(N,)` | Rewards received |
| `episode_returns` | `(n_episodes,)` | Total returns for each episode |
| `episode_starts` | `(N,)` | Boolean array marking episode boundaries |

Where `N` is the total number of timesteps across all episodes.

Sources: [stable_baselines/gail/dataset/record_expert.py:166-172](), [stable_baselines/gail/dataset/dataset.py:16-21]()

### Image Handling

For image-based observations, the system:
- Detects image observations automatically based on shape and dtype
- Saves images as JPG or PNG files to reduce storage requirements  
- Stores file paths in the observations array instead of raw pixel data
- Handles color space conversions (RGB to BGR for OpenCV)

Sources: [stable_baselines/gail/dataset/record_expert.py:56-84](), [stable_baselines/gail/dataset/record_expert.py:108-118]()

## Advanced Features

### Vectorized Environment Support

The system handles vectorized environments with automatic detection and data extraction from the first environment:

```mermaid
graph TD
    VECENV["VecEnv Detection"]
    MULTIENV["Multi-Environment"]
    EXTRACT["Extract First Env Data"]
    WARN["Warning Message"]
    
    VECENV --> MULTIENV
    MULTIENV --> EXTRACT
    MULTIENV --> WARN
```

Sources: [stable_baselines/gail/dataset/record_expert.py:43-48](), [stable_baselines/gail/dataset/record_expert.py:126-132]()

### Memory Management

The `DataLoader` class provides sophisticated memory management:
- **Sequential Mode**: Lower memory usage for CI/testing environments
- **Multiprocessing**: Parallel image loading for better performance
- **Queue Management**: Controlled batch preprocessing to prevent memory overflow
- **Pickling Support**: Safe serialization excluding non-pickleable processes

Sources: [stable_baselines/gail/dataset/dataset.py:194-372](), [stable_baselines/gail/dataset/dataset.py:128-151]()

### Integration with Training Algorithms

Expert datasets integrate seamlessly with multiple training approaches:

- **GAIL Training**: Direct use with adversarial imitation learning
- **Behavior Cloning**: Pretraining with `model.pretrain(dataset)`
- **Custom Training**: Access to raw batch data for custom algorithms

Sources: [tests/test_gail.py:23-44](), [tests/test_gail.py:93-102](), [tests/test_gail.py:133-152]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/a2c.rst](docs/modules/a2c.rst)
- [docs/modules/acer.rst](docs/modules/acer.rst)
- [docs/modules/acktr.rst](docs/modules/acktr.rst)
- [docs/modules/gail.rst](docs/modules/gail.rst)
- [docs/modules/ppo1.rst](docs/modules/ppo1.rst)
- [docs/modules/ppo2.rst](docs/modules/ppo2.rst)
- [docs/modules/trpo.rst](docs/modules/trpo.rst)
- [stable_baselines/a2c/a2c.py](stable_baselines/a2c/a2c.py)
- [stable_baselines/acer/acer_simple.py](stable_baselines/acer/acer_simple.py)
- [stable_baselines/ppo1/pposgd_simple.py](stable_baselines/ppo1/pposgd_simple.py)
- [stable_baselines/ppo2/ppo2.py](stable_baselines/ppo2/ppo2.py)
- [stable_baselines/trpo_mpi/trpo_mpi.py](stable_baselines/trpo_mpi/trpo_mpi.py)

</details>



This page covers multi-process training strategies, MPI usage, and performance optimization techniques in stable-baselines. The library implements two primary approaches for distributed reinforcement learning: MPI-based distribution for algorithms like PPO1 and TRPO, and vectorized environment parallelization for algorithms like PPO2, A2C, and ACER.

For information about environment vectorization details, see [Environment Management](#5). For algorithm-specific implementations, see [Core Algorithms](#3).

## Distribution Strategies Overview

Stable-baselines provides two distinct approaches to distributed training, each with different trade-offs and use cases.

### Distribution Strategy Comparison

```mermaid
graph TB
    subgraph "MPI-Based Distribution"
        MPI_ALG["PPO1, TRPO"]
        MPI_PROC["Multiple Processes"]
        MPI_COMM["MPI Communication"]
        MPI_SYNC["Parameter Synchronization"]
        
        MPI_ALG --> MPI_PROC
        MPI_PROC --> MPI_COMM
        MPI_COMM --> MPI_SYNC
    end
    
    subgraph "Vectorized Environment Distribution"
        VEC_ALG["PPO2, A2C, ACER"]
        VEC_ENV["VecEnv Interface"]
        VEC_PROC["SubprocVecEnv / DummyVecEnv"]
        VEC_BATCH["Batch Processing"]
        
        VEC_ALG --> VEC_ENV
        VEC_ENV --> VEC_PROC
        VEC_PROC --> VEC_BATCH
    end
    
    subgraph "Performance Configuration"
        TF_SESS["n_cpu_tf_sess"]
        TF_THREADS["TensorFlow Threading"]
        
        TF_SESS --> TF_THREADS
    end
    
    MPI_SYNC --> TF_THREADS
    VEC_BATCH --> TF_THREADS
```

| Strategy | Algorithms | Parallelization | Communication | GPU Support |
|----------|------------|----------------|---------------|-------------|
| MPI-Based | PPO1, TRPO | Process-level | MPI primitives | Limited |
| Vectorized | PPO2, A2C, ACER | Environment-level | Shared memory | Optimized |

Sources: [stable_baselines/ppo1/pposgd_simple.py:1-371](), [stable_baselines/trpo_mpi/trpo_mpi.py:1-539](), [stable_baselines/ppo2/ppo2.py:1-542](), [stable_baselines/a2c/a2c.py:1-414]()

## MPI-Based Distribution

### Architecture and Communication Patterns

MPI-based algorithms use the Message Passing Interface for inter-process communication and synchronization. This approach distributes complete RL workers across multiple processes.

```mermaid
graph TD
    subgraph "MPI Worker 0 (Rank 0)"
        POLICY0["Policy Network"]
        ENV0["Environment"]
        BUFFER0["Experience Buffer"]
        ADAM0["MpiAdam Optimizer"]
    end
    
    subgraph "MPI Worker 1 (Rank 1)"
        POLICY1["Policy Network"]
        ENV1["Environment"]
        BUFFER1["Experience Buffer"]
        ADAM1["MpiAdam Optimizer"]
    end
    
    subgraph "MPI Worker N (Rank N)"
        POLICYN["Policy Network"]
        ENVN["Environment"]
        BUFFERN["Experience Buffer"]
        ADAMN["MpiAdam Optimizer"]
    end
    
    subgraph "MPI Communication"
        ALLREDUCE["MPI.COMM_WORLD.Allreduce"]
        BCAST["MPI.COMM_WORLD.Bcast"]
        ALLGATHER["MPI.COMM_WORLD.allgather"]
        SYNC["Parameter Synchronization"]
    end
    
    POLICY0 --> ALLREDUCE
    POLICY1 --> ALLREDUCE
    POLICYN --> ALLREDUCE
    
    ALLREDUCE --> SYNC
    SYNC --> BCAST
    
    BCAST --> POLICY0
    BCAST --> POLICY1
    BCAST --> POLICYN
    
    BUFFER0 --> ALLGATHER
    BUFFER1 --> ALLGATHER
    BUFFERN --> ALLGATHER
```

### MPI Implementation Details

The MPI-based algorithms implement several key communication patterns:

**Worker Initialization and Rank Assignment:**
- Each process gets a unique rank via `MPI.COMM_WORLD.Get_rank()`
- Total worker count obtained via `MPI.COMM_WORLD.Get_size()`
- Rank 0 typically handles logging and coordination

**Gradient Synchronization:**
- Gradients are averaged across all workers using `MPI.COMM_WORLD.Allreduce`
- The `allmean` function implements distributed averaging
- Parameter updates are synchronized before each training step

**Experience Aggregation:**
- Episode statistics are gathered using `MPI.COMM_WORLD.allgather`
- Trajectory segments are collected independently per worker
- Final statistics combine results from all processes

Sources: [stable_baselines/trpo_mpi/trpo_mpi.py:122-124](), [stable_baselines/trpo_mpi/trpo_mpi.py:219-225](), [stable_baselines/trpo_mpi/trpo_mpi.py:474-481](), [stable_baselines/ppo1/pposgd_simple.py:324-325]()

### TRPO MPI Workflow

```mermaid
sequenceDiagram
    participant R0 as "Rank 0"
    participant R1 as "Rank 1" 
    participant RN as "Rank N"
    participant MPI as "MPI Communication"
    
    Note over R0,RN: Initialize Workers
    R0->>MPI: Broadcast initial parameters
    MPI->>R1: th_init
    MPI->>RN: th_init
    
    Note over R0,RN: Collect Trajectories
    R0->>R0: traj_segment_generator
    R1->>R1: traj_segment_generator
    RN->>RN: traj_segment_generator
    
    Note over R0,RN: Synchronize Gradients
    R0->>MPI: Local gradient
    R1->>MPI: Local gradient
    RN->>MPI: Local gradient
    MPI->>MPI: Allreduce (average)
    MPI->>R0: Averaged gradient
    MPI->>R1: Averaged gradient
    MPI->>RN: Averaged gradient
    
    Note over R0,RN: Update Parameters
    R0->>R0: conjugate_gradient
    R1->>R1: conjugate_gradient
    RN->>RN: conjugate_gradient
    
    Note over R0,RN: Gather Statistics
    R0->>MPI: Episode stats
    R1->>MPI: Episode stats
    RN->>MPI: Episode stats
    MPI->>R0: All episode stats
```

Sources: [stable_baselines/trpo_mpi/trpo_mpi.py:228-230](), [stable_baselines/trpo_mpi/trpo_mpi.py:360-433](), [stable_baselines/trpo_mpi/trpo_mpi.py:474-481]()

## Vectorized Environment Distribution

### VecEnv Architecture

Vectorized environment algorithms achieve parallelization through the `VecEnv` interface, which batches multiple environment instances for efficient processing.

```mermaid
graph TB
    subgraph "Algorithm (PPO2/A2C/ACER)"
        MODEL["Model Instance"]
        POLICY["Policy Network"]
        RUNNER["Runner/AbstractEnvRunner"]
    end
    
    subgraph "VecEnv Interface"
        VECENV["VecEnv Base"]
        SUBPROC["SubprocVecEnv"]
        DUMMY["DummyVecEnv"]
    end
    
    subgraph "Environment Instances"
        ENV1["Environment 1"]
        ENV2["Environment 2"]
        ENV3["Environment 3"]
        ENVN["Environment N"]
    end
    
    subgraph "Batch Processing"
        BATCH_OBS["Batched Observations"]
        BATCH_ACT["Batched Actions"]
        BATCH_REW["Batched Rewards"]
    end
    
    MODEL --> RUNNER
    RUNNER --> VECENV
    VECENV --> SUBPROC
    VECENV --> DUMMY
    
    SUBPROC --> ENV1
    SUBPROC --> ENV2
    DUMMY --> ENV3
    DUMMY --> ENVN
    
    ENV1 --> BATCH_OBS
    ENV2 --> BATCH_OBS
    ENV3 --> BATCH_OBS
    ENVN --> BATCH_OBS
    
    BATCH_ACT --> ENV1
    BATCH_ACT --> ENV2
    BATCH_ACT --> ENV3
    BATCH_ACT --> ENVN
```

### Batch Size Calculations

The vectorized approach uses batch sizes calculated as `n_envs * n_steps`:

**PPO2 Configuration:**
- `self.n_batch = self.n_envs * self.n_steps`
- Minibatch size: `self.n_batch // self.nminibatches`
- Training iterations scale with batch size

**A2C Configuration:**
- `self.n_batch = self.n_envs * self.n_steps`
- Direct batch processing without minibatching
- Simpler synchronous updates

Sources: [stable_baselines/ppo2/ppo2.py:115](), [stable_baselines/ppo2/ppo2.py:331](), [stable_baselines/a2c/a2c.py:129](), [stable_baselines/a2c/a2c.py:246]()

## Performance Optimization

### TensorFlow Session Configuration

All algorithms support the `n_cpu_tf_sess` parameter for controlling TensorFlow threading:

```mermaid
graph LR
    subgraph "Algorithm Configuration"
        N_CPU["n_cpu_tf_sess parameter"]
        DEFAULT["Default: num_cpu of machine"]
        EXPLICIT["Explicit thread count"]
    end
    
    subgraph "TensorFlow Session"
        MAKE_SESS["tf_util.make_session"]
        CONFIG["ConfigProto"]
        INTER_THREADS["inter_op_parallelism_threads"]
        INTRA_THREADS["intra_op_parallelism_threads"]
    end
    
    subgraph "Performance Impact"
        CPU_UTIL["CPU Utilization"]
        MEMORY["Memory Usage"]
        DETERMINISM["Reproducibility"]
    end
    
    N_CPU --> MAKE_SESS
    DEFAULT --> MAKE_SESS
    EXPLICIT --> MAKE_SESS
    
    MAKE_SESS --> CONFIG
    CONFIG --> INTER_THREADS
    CONFIG --> INTRA_THREADS
    
    INTER_THREADS --> CPU_UTIL
    INTRA_THREADS --> CPU_UTIL
    INTER_THREADS --> MEMORY
    INTRA_THREADS --> DETERMINISM
```

### Algorithm-Specific Considerations

| Algorithm | Threading Strategy | Batch Processing | Memory Efficiency |
|-----------|-------------------|------------------|-------------------|
| PPO2 | Vectorized + TF threading | Minibatch shuffling | GPU-optimized |
| A2C | Vectorized + TF threading | Full batch | Memory efficient |
| ACER | Vectorized + Experience replay | Buffer management | High memory usage |
| PPO1 | MPI + TF threading | Dataset iteration | Process isolation |
| TRPO | MPI + TF threading | Trajectory batches | Conjugate gradients |

Sources: [stable_baselines/ppo2/ppo2.py:50-51](), [stable_baselines/a2c/a2c.py:62-63](), [stable_baselines/trpo_mpi/trpo_mpi.py:47-48]()

### Best Practices

**For MPI-based algorithms (PPO1, TRPO):**
- Set `n_cpu_tf_sess=1` for deterministic results
- Use `mpirun -np N` to control worker count
- Ensure OpenMPI is properly installed
- Monitor rank 0 for training logs

**For vectorized algorithms (PPO2, A2C, ACER):**
- Use `SubprocVecEnv` for CPU-bound environments
- Use `DummyVecEnv` for simple environments
- Adjust `n_envs` based on available CPU cores
- Balance `n_envs` and `n_steps` for optimal batch sizes

**General optimization:**
- Tune `n_cpu_tf_sess` based on hardware
- Profile memory usage with experience replay
- Consider GPU utilization for PPO2
- Monitor CPU utilization across all cores

Sources: [docs/modules/ppo1.rst:48-49](), [docs/modules/trpo.rst:29-30](), [docs/modules/ppo2.rst:40-41](), [docs/modules/a2c.rst:27-28]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/common/monitor.rst](docs/common/monitor.rst)
- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/misc/projects.rst](docs/misc/projects.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



This page provides a comprehensive reference to stable-baselines components, community projects, and documentation resources. It serves as the central hub for accessing API documentation, finding code examples, and discovering real-world applications of the library.

For detailed API documentation of individual classes and methods, see [API Documentation](#9.1). For hands-on examples and community projects, see [Examples and Projects](#9.2).

## Core Algorithm Classes

The stable-baselines library organizes reinforcement learning algorithms into distinct classes based on their learning approach and implementation requirements.

```mermaid
graph TB
    subgraph "stable_baselines Package"
        INIT["__init__.py<br/>Algorithm Imports"]
    end
    
    subgraph "On-Policy Algorithms"
        PPO2["PPO2<br/>stable_baselines.PPO2"]
        A2C["A2C<br/>stable_baselines.A2C"]
        TRPO["TRPO<br/>stable_baselines.TRPO"]
        ACER["ACER<br/>stable_baselines.ACER"]
        PPO1["PPO1<br/>stable_baselines.PPO1"]
        ACKTR["ACKTR<br/>stable_baselines.ACKTR"]
    end
    
    subgraph "Off-Policy Algorithms"
        DQN["DQN<br/>stable_baselines.DQN<br/>stable_baselines.deepq"]
        DDPG["DDPG<br/>stable_baselines.DDPG<br/>stable_baselines.ddpg"]
        SAC["SAC<br/>stable_baselines.SAC<br/>stable_baselines.sac"]
        TD3["TD3<br/>stable_baselines.TD3"]
    end
    
    subgraph "Meta-Learning Extensions"
        HER["HER<br/>stable_baselines.HER"]
        GAIL["GAIL<br/>stable_baselines.GAIL"]
    end
    
    INIT --> PPO2
    INIT --> A2C
    INIT --> TRPO
    INIT --> ACER
    INIT --> PPO1
    INIT --> ACKTR
    INIT --> DQN
    INIT --> DDPG
    INIT --> SAC
    INIT --> TD3
    INIT --> HER
    INIT --> GAIL
```

**Sources**: [docs/modules/dqn.rst:1-226](), [docs/modules/ddpg.rst:1-228](), [docs/modules/sac.rst:1-209](), [tests/test_custom_policy.py:54-64]()

## Policy Architecture Reference

Policy networks define the neural network architectures that map observations to actions. Each algorithm type requires specific policy interfaces.

```mermaid
graph LR
    subgraph "Common Policies (stable_baselines.common.policies)"
        FEEDFORWARD["FeedForwardPolicy<br/>Base class for MLP/CNN"]
        ACTORCRITIC["ActorCriticPolicy<br/>Full control implementation"]
        LSTM["LstmPolicy<br/>Recurrent networks"]
    end
    
    subgraph "Algorithm-Specific Policies"
        DQNPOL["DQNPolicy<br/>stable_baselines.deepq.policies.FeedForwardPolicy"]
        DDPGPOL["DDPGPolicy<br/>stable_baselines.ddpg.policies.FeedForwardPolicy"]
        SACPOL["SACPolicy<br/>stable_baselines.sac.policies.FeedForwardPolicy"]
    end
    
    subgraph "Built-in Policy Types"
        MLP["MlpPolicy<br/>Multi-layer perceptron"]
        CNN["CnnPolicy<br/>Convolutional networks"]
        LNMLP["LnMlpPolicy<br/>Layer-normalized MLP"]
        LNCNN["LnCnnPolicy<br/>Layer-normalized CNN"]
    end
    
    FEEDFORWARD --> MLP
    FEEDFORWARD --> CNN
    FEEDFORWARD --> LNMLP
    FEEDFORWARD --> LNCNN
    
    DQNPOL --> MLP
    DDPGPOL --> MLP  
    SACPOL --> MLP
    
    DQNPOL --> CNN
    DDPGPOL --> CNN
    SACPOL --> CNN
```

**Sources**: [docs/guide/custom_policy.rst:1-247](), [tests/test_custom_policy.py:17-51](), [docs/modules/dqn.rst:119-142](), [docs/modules/ddpg.rst:97-120](), [docs/modules/sac.rst:103-126]()

## Algorithm Support Matrix

| Algorithm | Class | Recurrent | Multi-process | Discrete Actions | Continuous Actions |
|-----------|--------|-----------|---------------|------------------|-------------------|
| **PPO2** | `stable_baselines.PPO2` | ✔️ | ✔️ | ✔️ | ✔️ |
| **A2C** | `stable_baselines.A2C` | ✔️ | ✔️ | ✔️ | ✔️ |
| **DQN** | `stable_baselines.DQN` | ❌ | ❌ | ✔️ | ❌ |
| **DDPG** | `stable_baselines.DDPG` | ❌ | ✔️ (MPI) | ❌ | ✔️ |
| **SAC** | `stable_baselines.SAC` | ❌ | ❌ | ❌ | ✔️ |
| **TRPO** | `stable_baselines.TRPO` | ❌ | ✔️ (MPI) | ✔️ | ✔️ |

**Sources**: [docs/modules/dqn.rst:42-57](), [docs/modules/ddpg.rst:39-54](), [docs/modules/sac.rst:51-66]()

## Core Utility Classes

Essential utility classes for environment management, monitoring, and training infrastructure:

### Environment Management
- **`DummyVecEnv`** - Single-process vectorized environment wrapper
- **`SubprocVecEnv`** - Multi-process vectorized environment wrapper  
- **`VecNormalize`** - Observation and reward normalization wrapper

### Monitoring and Logging
- **`Monitor`** - Episode statistics tracking wrapper at [stable_baselines.bench.monitor]()
- **`Logger`** - TensorBoard, CSV, and JSON logging system
- **`CallbackList`** - Training callback management

### Noise Classes (for DDPG/SAC)
- **`NormalActionNoise`** - Gaussian action noise
- **`OrnsteinUhlenbeckActionNoise`** - Correlated action noise
- **`AdaptiveParamNoiseSpec`** - Parameter space noise

**Sources**: [docs/modules/ddpg.rst:122-136](), [docs/common/monitor.rst:1-8]()

## Custom Policy Creation

The library supports extensive policy customization through inheritance and configuration:

### Using `policy_kwargs`
```python
policy_kwargs = dict(act_fun=tf.nn.tanh, net_arch=[32, 32])
model = PPO2("MlpPolicy", env, policy_kwargs=policy_kwargs)
```

### Custom Policy Classes
```python
class CustomPolicy(FeedForwardPolicy):
    def __init__(self, *args, **kwargs):
        super(CustomPolicy, self).__init__(*args, **kwargs,
                                         net_arch=[128, 128, 128],
                                         feature_extraction="mlp")
```

### Policy Registration
```python
from stable_baselines.common.policies import register_policy
register_policy('CustomPolicy', CustomPolicy)
model = A2C(policy='CustomPolicy', env='CartPole-v1')
```

**Sources**: [docs/guide/custom_policy.rst:9-33](), [docs/guide/custom_policy.rst:82-106](), [tests/test_custom_policy.py:67-101]()

## Community Projects

The stable-baselines ecosystem includes numerous real-world applications and research projects:

### Research Applications
- **Adversarial Policies** - Multi-agent attack policies using Ray and Sacred
- **Air Learning** - UAV research platform with DQN and PPO implementations  
- **QuaRL** - Quantization effects study framework
- **Fenics-DRL** - Fluid mechanics control using reinforcement learning

### Robotics Projects  
- **S-RL Toolbox** - Robotics state representation learning (original stable-baselines project)
- **Roboy** - Tendon-driven robot shoulder control with PPO/SAC
- **Mobile Robot Navigation** - ROS-integrated dynamic obstacle avoidance

### Game and Simulation Projects
- **Slime Volleyball** - Multi-agent self-play environment
- **Snake Game AI** - Browser-based RL with TensorFlow.js export
- **FZERO AI** - Self-driving car tutorial series

**Sources**: [docs/misc/projects.rst:1-217]()

## Algorithm-Specific Features

### DQN Extensions
- **Double Q-Learning** - Enabled by default, disable with constructor parameter
- **Dueling Networks** - Enabled by default, see Issue #406 for disabling
- **Prioritized Experience Replay** - Available through replay buffer configuration

### DDPG Requirements
- **OpenMPI** - Required for multi-processing support
- **Action Noise** - `OrnsteinUhlenbeckActionNoise` or `NormalActionNoise`
- **Parameter Noise** - `AdaptiveParamNoiseSpec` for exploration

### SAC Characteristics
- **Entropy Regularization** - Uses entropy coefficient (inverse of reward scale)
- **ReLU Activation** - Default policies use ReLU instead of tanh
- **Continuous Actions Only** - Does not support discrete action spaces

**Sources**: [docs/modules/dqn.rst:35-40](), [docs/modules/ddpg.rst:10-13](), [docs/modules/sac.rst:39-48]()

## Training Callback Variables

Each algorithm exposes different variables during training for monitoring and debugging:

### Common Variables (All Algorithms)
- `self.timestep` - Current training timestep
- `total_timesteps` - Total training steps
- `episode_rewards` - List of episode rewards
- `obs`, `new_obs` - Current and next observations
- `action`, `reward`, `done` - Step transition data

### Algorithm-Specific Variables
- **DQN**: `td_errors`, `batch_idxes`, `can_sample`
- **DDPG**: `actor_loss`, `critic_loss`, `epoch_episodes` 
- **SAC**: `grad_step`, `n_updates`, `current_lr`

**Sources**: [docs/modules/dqn.rst:175-226](), [docs/modules/ddpg.rst:165-228](), [docs/modules/sac.rst:160-209]()

## Documentation Structure

- **Algorithm Guides** - Detailed usage examples and parameter explanations
- **Policy Documentation** - Custom policy creation and built-in options  
- **Environment Wrappers** - VecEnv, Monitor, and normalization utilities
- **Community Examples** - Real-world projects and research applications

For comprehensive API documentation including all class methods and parameters, see [API Documentation](#9.1). For practical examples and community projects, see [Examples and Projects](#9.2).

---

# Page: API Documentation

# API Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/modules/a2c.rst](docs/modules/a2c.rst)
- [docs/modules/acer.rst](docs/modules/acer.rst)
- [docs/modules/acktr.rst](docs/modules/acktr.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/gail.rst](docs/modules/gail.rst)
- [docs/modules/ppo1.rst](docs/modules/ppo1.rst)
- [docs/modules/ppo2.rst](docs/modules/ppo2.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [docs/modules/trpo.rst](docs/modules/trpo.rst)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



This section provides a complete API reference for all algorithms, policies, and utility functions in stable-baselines. It covers the core interfaces that developers interact with when training, evaluating, and deploying reinforcement learning models.

For implementation details and examples of specific algorithms, see [Core Algorithms](#3). For guidance on creating custom policies, see [Custom Policy Creation](#4.2). For practical usage examples, see [Examples and Projects](#9.2).

## Algorithm Class Hierarchy

All reinforcement learning algorithms in stable-baselines inherit from a common base class structure that provides consistent interfaces for training, prediction, and model management.

### Base Class Structure

```mermaid
graph TD
    BaseRL["BaseRLModel<br/>stable_baselines.common.base_class"]
    
    ActorCritic["ActorCriticRLModel<br/>stable_baselines.common.base_class"]
    OffPolicy["OffPolicyRLModel<br/>stable_baselines.common.base_class"]
    
    PPO2["PPO2<br/>stable_baselines.ppo2"]
    PPO1["PPO1<br/>stable_baselines.ppo1"] 
    A2C["A2C<br/>stable_baselines.a2c"]
    TRPO["TRPO<br/>stable_baselines.trpo_mpi"]
    ACER["ACER<br/>stable_baselines.acer"]
    ACKTR["ACKTR<br/>stable_baselines.acktr"]
    
    DQN["DQN<br/>stable_baselines.deepq"]
    DDPG["DDPG<br/>stable_baselines.ddpg"]
    SAC["SAC<br/>stable_baselines.sac"]
    TD3["TD3<br/>stable_baselines.td3"]
    
    GAIL["GAIL<br/>stable_baselines.gail"]
    HER["HER<br/>stable_baselines.her"]
    
    BaseRL --> ActorCritic
    BaseRL --> OffPolicy
    
    ActorCritic --> PPO2
    ActorCritic --> PPO1
    ActorCritic --> A2C
    ActorCritic --> TRPO
    ActorCritic --> ACER
    ActorCritic --> ACKTR
    
    OffPolicy --> DQN
    OffPolicy --> DDPG
    OffPolicy --> SAC
    OffPolicy --> TD3
    
    BaseRL --> GAIL
    BaseRL --> HER
```

**Sources:** [docs/modules/dqn.rst:1-26](), [docs/modules/ddpg.rst:1-30](), [docs/modules/sac.rst:1-30](), [docs/modules/ppo2.rst:1-24](), [docs/modules/a2c.rst:1-12]()

## Core Algorithm Classes

The following table summarizes the main algorithm classes and their key characteristics:

| Algorithm | Class | Module | Action Spaces | Recurrent | Multi-processing |
|-----------|-------|--------|---------------|-----------|------------------|
| PPO2 | `PPO2` | `stable_baselines.ppo2` | Discrete, Box, MultiDiscrete, MultiBinary | ✅ | ✅ |
| PPO1 | `PPO1` | `stable_baselines.ppo1` | Discrete, Box, MultiDiscrete, MultiBinary | ❌ | ✅ (MPI) |
| A2C | `A2C` | `stable_baselines.a2c` | Discrete, Box, MultiDiscrete, MultiBinary | ✅ | ✅ |
| TRPO | `TRPO` | `stable_baselines.trpo_mpi` | Discrete, Box, MultiDiscrete, MultiBinary | ❌ | ✅ (MPI) |
| ACER | `ACER` | `stable_baselines.acer` | Discrete | ✅ | ✅ |
| ACKTR | `ACKTR` | `stable_baselines.acktr` | Discrete, Box | ✅ | ✅ |
| DQN | `DQN` | `stable_baselines.deepq` | Discrete | ❌ | ❌ |
| DDPG | `DDPG` | `stable_baselines.ddpg` | Box | ❌ | ✅ (MPI) |
| SAC | `SAC` | `stable_baselines.sac` | Box | ❌ | ❌ |
| GAIL | `GAIL` | `stable_baselines.gail` | Discrete, Box | ❌ | ✅ (MPI) |

**Sources:** [docs/modules/ppo2.rst:37-52](), [docs/modules/ppo1.rst:36-51](), [docs/modules/a2c.rst:24-39](), [docs/modules/dqn.rst:42-57](), [docs/modules/ddpg.rst:39-54](), [docs/modules/sac.rst:51-66]()

## Policy System Architecture

The policy system in stable-baselines provides neural network architectures that map observations to actions. Different algorithms use different policy interfaces.

### Policy Type Mapping

```mermaid
graph LR
    subgraph "Common Policies"
        CommonMLP["MlpPolicy<br/>stable_baselines.common.policies"]
        CommonCNN["CnnPolicy<br/>stable_baselines.common.policies"] 
        CommonLSTM["LstmPolicy<br/>stable_baselines.common.policies"]
        FeedForward["FeedForwardPolicy<br/>stable_baselines.common.policies"]
    end
    
    subgraph "Algorithm-Specific Policies"
        DQNMLP["MlpPolicy<br/>stable_baselines.deepq.policies"]
        DQNCNN["CnnPolicy<br/>stable_baselines.deepq.policies"]
        DDPGMLP["MlpPolicy<br/>stable_baselines.ddpg.policies"]
        DDPGCNN["CnnPolicy<br/>stable_baselines.ddpg.policies"]
        SACMLP["MlpPolicy<br/>stable_baselines.sac.policies"]
        SACCNN["CnnPolicy<br/>stable_baselines.sac.policies"]
    end
    
    subgraph "On-Policy Algorithms"
        PPO2["PPO2"]
        PPO1["PPO1"]
        A2C["A2C"]
        TRPO["TRPO"]
        ACER["ACER"]
        ACKTR["ACKTR"]
    end
    
    subgraph "Off-Policy Algorithms"
        DQN["DQN"]
        DDPG["DDPG"]
        SAC["SAC"]
    end
    
    CommonMLP --> PPO2
    CommonMLP --> PPO1
    CommonMLP --> A2C
    CommonMLP --> TRPO
    CommonMLP --> ACER
    CommonMLP --> ACKTR
    
    CommonCNN --> PPO2
    CommonCNN --> A2C
    CommonCNN --> ACER
    CommonCNN --> ACKTR
    
    CommonLSTM --> PPO2
    CommonLSTM --> A2C
    CommonLSTM --> ACER
    CommonLSTM --> ACKTR
    
    DQNMLP --> DQN
    DQNCNN --> DQN
    DDPGMLP --> DDPG
    DDPGCNN --> DDPG
    SACMLP --> SAC
    SACCNN --> SAC
    
    FeedForward --> CommonMLP
    FeedForward --> CommonCNN
```

**Sources:** [docs/modules/dqn.rst:12-26](), [docs/modules/ddpg.rst:15-30](), [docs/modules/sac.rst:15-30](), [docs/guide/custom_policy.rst:35-60]()

## Core API Methods

All algorithm classes implement a consistent set of core methods for training, prediction, and model persistence.

### Standard Method Interface

```mermaid
graph TD
    Model["Algorithm Instance<br/>(PPO2, DQN, SAC, etc.)"]
    
    Learn["learn(total_timesteps, callback, log_interval, ...)"]
    Predict["predict(observation, state, mask, deterministic)"]
    Save["save(save_path)"]
    Load["load(load_path, env, custom_objects, **kwargs)"]
    ActionProb["action_probability(observation, state, mask, actions)"]
    GetEnv["get_env()"]
    SetEnv["set_env(env)"]
    
    Model --> Learn
    Model --> Predict
    Model --> Save
    Model --> ActionProb
    Model --> GetEnv
    Model --> SetEnv
    
    Load --> Model
    
    Learn --> Callbacks["Callback System<br/>on_training_start()<br/>on_step()<br/>on_training_end()"]
    
    Predict --> Actions["actions, states"]
    ActionProb --> Probabilities["action_probabilities"]
```

**Sources:** [docs/modules/ppo2.rst:85-91](), [docs/modules/dqn.rst:112-118](), [docs/modules/sac.rst:96-102]()

### Method Signatures

#### `learn(total_timesteps, callback=None, log_interval=100, tb_log_name="run", reset_num_timesteps=True)`
Primary training method for all algorithms.

- **total_timesteps**: Total number of samples to train on
- **callback**: Optional callback function called during training  
- **log_interval**: Number of timesteps between logging
- **tb_log_name**: Name for tensorboard logging
- **reset_num_timesteps**: Whether to reset timestep counter

#### `predict(observation, state=None, mask=None, deterministic=False)`
Generate actions from trained policy.

- **observation**: Current environment observation
- **state**: Hidden state for recurrent policies
- **mask**: Action mask for invalid actions
- **deterministic**: Whether to use deterministic or stochastic policy
- **Returns**: `(actions, states)` tuple

#### `save(save_path)` / `load(load_path, env=None, custom_objects=None, **kwargs)`
Model persistence methods.

**Sources:** [docs/modules/ppo2.rst:59-84](), [docs/modules/dqn.rst:63-86](), [docs/modules/sac.rst:69-95]()

## Custom Policy Creation API

The stable-baselines policy system supports extensive customization through inheritance and registration patterns.

### Policy Creation Patterns

```mermaid
graph TD
    subgraph "Policy Base Classes"
        FeedForward["FeedForwardPolicy<br/>stable_baselines.common.policies"]
        ActorCritic["ActorCriticPolicy<br/>stable_baselines.common.policies"]
        LstmPolicy["LstmPolicy<br/>stable_baselines.common.policies"]
    end
    
    subgraph "Custom Implementation"
        CustomClass["CustomPolicy(FeedForwardPolicy)<br/>User-defined class"]
        NetArch["net_arch=[128, dict(pi=[64], vf=[64])]<br/>Architecture specification"]
        Registration["register_policy('CustomPolicy', CustomPolicy)<br/>Policy registration"]
    end
    
    subgraph "Usage Patterns"
        DirectUse["model = PPO2(CustomPolicy, env)"]
        StringUse["model = PPO2('CustomPolicy', env)"]
        PolicyKwargs["model = PPO2('MlpPolicy', env, policy_kwargs=dict(...))"]
    end
    
    FeedForward --> CustomClass
    CustomClass --> NetArch
    CustomClass --> Registration
    
    Registration --> StringUse
    CustomClass --> DirectUse
    FeedForward --> PolicyKwargs
```

**Sources:** [docs/guide/custom_policy.rst:44-106](), [tests/test_custom_policy.py:17-51]()

### Architecture Specification

The `net_arch` parameter controls neural network architecture:

- **Shared layers**: `[128, 128]` - two shared layers of 128 units each
- **Separate networks**: `[128, dict(vf=[256, 256], pi=[64, 64])]` - shared layer then separate value/policy networks
- **LSTM integration**: `[64, 'lstm', dict(vf=[32], pi=[32])]` - includes LSTM layer

**Sources:** [docs/guide/custom_policy.rst:113-182]()

## Callback System API

The callback system provides hooks into the training process for monitoring, logging, and custom training logic.

### Callback Variables by Algorithm

Each algorithm exposes different variables through the callback system during training. The following shows common patterns:

#### Universal Variables (Available in all algorithms)
- `self` - Algorithm instance
- `total_timesteps` - Total training timesteps
- `callback` - Callback instance  
- `log_interval` - Logging frequency
- `tb_log_name` - TensorBoard log name
- `writer` - TensorBoard writer

#### Training Loop Variables
- `obs` - Current observations
- `actions` - Selected actions
- `rewards` - Environment rewards
- `dones` - Episode termination flags
- `infos` - Environment info dictionaries

#### Algorithm-Specific Variables
- **On-policy** (PPO2, A2C): `mb_obs`, `mb_rewards`, `mb_actions`, `mb_values`, `mb_dones`
- **Off-policy** (DQN, SAC): `obses_t`, `obses_tp1`, `batch_idxes`, `td_errors`
- **Actor-Critic** (DDPG): `actor_loss`, `critic_loss`, `q_value`

**Sources:** [docs/modules/ppo2.rst:92-131](), [docs/modules/dqn.rst:175-226](), [docs/modules/sac.rst:160-209](), [docs/modules/ddpg.rst:165-228]()

## Algorithm-Specific API Details

### DQN-Specific Features

- **Replay Buffer**: Automatic experience replay with configurable buffer size
- **Double Q-Learning**: Enabled by default, controlled by constructor parameter
- **Dueling Networks**: Enabled by default for supported policies
- **Prioritized Experience Replay**: Available through constructor parameters

**Key Parameters:**
- `learning_rate`: Learning rate for optimizer
- `buffer_size`: Size of replay buffer  
- `learning_starts`: Steps before training begins
- `train_freq`: Frequency of training updates
- `target_network_update_freq`: Target network update frequency

**Sources:** [docs/modules/dqn.rst:28-40](), [docs/modules/dqn.rst:112-118]()

### DDPG-Specific Features

- **Action Noise**: Supports `OrnsteinUhlenbeckActionNoise` and `NormalActionNoise`
- **Parameter Noise**: Optional `AdaptiveParamNoiseSpec` for exploration
- **MPI Support**: Multi-process training via OpenMPI

**Key Parameters:**
- `action_noise`: Noise object for exploration
- `param_noise`: Parameter noise specification
- `nb_train_steps`: Training steps per rollout
- `nb_rollout_steps`: Environment steps per rollout

**Sources:** [docs/modules/ddpg.rst:60-89](), [docs/modules/ddpg.rst:122-136]()

### SAC-Specific Features

- **Entropy Regularization**: Automatic entropy coefficient tuning
- **Double Q-Learning**: Built-in double critic networks
- **Replay Buffer**: Off-policy learning with experience replay

**Key Parameters:**
- `learning_rate`: Learning rate for all networks
- `buffer_size`: Replay buffer capacity
- `tau`: Soft update coefficient for target networks
- `ent_coef`: Entropy coefficient (can be 'auto' for automatic tuning)

**Sources:** [docs/modules/sac.rst:32-48](), [docs/modules/sac.rst:96-102]()

### PPO2-Specific Features

- **Vectorized Environments**: Native support for parallel environment execution
- **Clipped Surrogate Objective**: PPO clipping mechanism
- **Value Function Clipping**: Optional value function clipping
- **Advantage Normalization**: Built-in advantage normalization

**Key Parameters:**
- `n_steps`: Steps per environment per update
- `n_epochs`: Optimization epochs per update
- `cliprange`: PPO clipping parameter
- `cliprange_vf`: Value function clipping parameter

**Sources:** [docs/modules/ppo2.rst:14-23](), [docs/modules/ppo2.rst:85-91]()

---

# Page: Examples and Projects

# Examples and Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/common/monitor.rst](docs/common/monitor.rst)
- [docs/misc/projects.rst](docs/misc/projects.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [stable_baselines/deepq/__init__.py](stable_baselines/deepq/__init__.py)
- [stable_baselines/deepq/experiments/enjoy_cartpole.py](stable_baselines/deepq/experiments/enjoy_cartpole.py)
- [stable_baselines/deepq/experiments/enjoy_mountaincar.py](stable_baselines/deepq/experiments/enjoy_mountaincar.py)
- [stable_baselines/deepq/experiments/run_atari.py](stable_baselines/deepq/experiments/run_atari.py)
- [stable_baselines/deepq/experiments/train_cartpole.py](stable_baselines/deepq/experiments/train_cartpole.py)
- [stable_baselines/deepq/experiments/train_mountaincar.py](stable_baselines/deepq/experiments/train_mountaincar.py)
- [tests/test_deepq.py](tests/test_deepq.py)

</details>



This document provides a comprehensive overview of examples and community projects that demonstrate practical applications of stable-baselines algorithms. It covers both built-in examples included in the repository and external projects developed by the community that showcase real-world use cases.

For basic usage patterns and getting started guides, see [Getting Started](#2). For algorithm-specific implementation details, see [Core Algorithms](#3).

## Purpose and Scope

The examples and projects documented here serve multiple purposes:
- **Learning Resource**: Demonstrate proper usage patterns for different algorithms and environments
- **Testing Framework**: Validate algorithm implementations across various scenarios  
- **Community Showcase**: Highlight real-world applications and research contributions
- **Integration Patterns**: Show how stable-baselines integrates with other frameworks and tools

## Built-in Examples Architecture

The repository contains several categories of examples that demonstrate algorithm usage patterns and serve as validation tests.

```mermaid
graph TB
    subgraph "Example Categories"
        TRAINING["Training Examples"]
        ENJOYMENT["Evaluation Examples"] 
        TESTING["Test Integration"]
    end
    
    subgraph "Algorithm Demonstrations"
        DQN_EXAMPLES["DQN Examples"]
        ATARI_EXAMPLE["Atari Example"]
        CLASSIC_CONTROL["Classic Control"]
    end
    
    subgraph "Code Entities"
        TRAIN_CARTPOLE["train_cartpole.py"]
        ENJOY_CARTPOLE["enjoy_cartpole.py"]
        TRAIN_MOUNTAINCAR["train_mountaincar.py"]
        ENJOY_MOUNTAINCAR["enjoy_mountaincar.py"]
        RUN_ATARI["run_atari.py"]
        TEST_DEEPQ["test_deepq.py"]
    end
    
    TRAINING --> DQN_EXAMPLES
    ENJOYMENT --> DQN_EXAMPLES
    TESTING --> DQN_EXAMPLES
    
    DQN_EXAMPLES --> TRAIN_CARTPOLE
    DQN_EXAMPLES --> ENJOY_CARTPOLE
    DQN_EXAMPLES --> TRAIN_MOUNTAINCAR
    DQN_EXAMPLES --> ENJOY_MOUNTAINCAR
    
    ATARI_EXAMPLE --> RUN_ATARI
    TESTING --> TEST_DEEPQ
    
    CLASSIC_CONTROL --> TRAIN_CARTPOLE
    CLASSIC_CONTROL --> TRAIN_MOUNTAINCAR
```

**Training-Evaluation Pattern**
- Training scripts demonstrate model creation, hyperparameter configuration, and learning loops
- Evaluation scripts show model loading, environment interaction, and performance assessment
- This pattern appears consistently across `train_cartpole.py`/`enjoy_cartpole.py` and `train_mountaincar.py`/`enjoy_mountaincar.py`

Sources: [stable_baselines/deepq/experiments/train_cartpole.py:1-52](), [stable_baselines/deepq/experiments/enjoy_cartpole.py:1-37](), [stable_baselines/deepq/experiments/train_mountaincar.py:1-38](), [stable_baselines/deepq/experiments/enjoy_mountaincar.py:1-42]()

## Core Example Implementations

### Classic Control Examples

The DQN algorithm demonstrations use standard OpenAI Gym environments to showcase fundamental reinforcement learning concepts.

| Example | Environment | Key Features | Model Configuration |
|---------|-------------|--------------|-------------------|
| CartPole | `CartPole-v0` | Early stopping callback, simple MLP policy | `MlpPolicy`, 50k buffer, 1e-3 learning rate |
| MountainCar | `MountainCar-v0` | Layer normalization, parameter noise | `LnMlpPolicy`, param noise, 64-unit layers |

**CartPole Training Pattern**
```python
# From train_cartpole.py
model = DQN(
    env=env,
    policy=MlpPolicy,
    learning_rate=1e-3,
    buffer_size=50000,
    exploration_fraction=0.1,
    exploration_final_eps=0.02,
)
model.learn(total_timesteps=args.max_timesteps, callback=callback)
```

The `callback` function in [stable_baselines/deepq/experiments/train_cartpole.py:9-24]() demonstrates performance-based early stopping when mean episode reward exceeds 199.

**MountainCar Advanced Configuration**
The MountainCar example showcases more advanced DQN features including parameter space noise and layer normalization policy, configured in [stable_baselines/deepq/experiments/train_mountaincar.py:17-26]().

Sources: [stable_baselines/deepq/experiments/train_cartpole.py:26-45](), [stable_baselines/deepq/experiments/train_mountaincar.py:8-31]()

### Atari Integration Example

The Atari example demonstrates integration with complex visual environments and advanced DQN variants.

```mermaid
graph TB
    subgraph "Atari Pipeline Components"
        ENV_CREATION["make_atari()"]
        MONITORING["bench.Monitor()"]
        WRAPPER["wrap_atari_dqn()"]
        POLICY_CONFIG["CnnPolicy with dueling"]
        DQN_CONFIG["DQN with prioritized replay"]
    end
    
    subgraph "Configuration Parameters"
        DUELING["dueling network"]
        PRIORITIZED["prioritized_replay"]
        ALPHA["prioritized_replay_alpha"]
    end
    
    subgraph "Atari Wrappers"
        WRAP_DEEPMIND["wrap_deepmind()"]
        FRAME_STACK["frame_stack=True"]
        SCALE["scale=False"]
    end
    
    ENV_CREATION --> MONITORING
    MONITORING --> WRAPPER
    WRAPPER --> WRAP_DEEPMIND
    WRAP_DEEPMIND --> FRAME_STACK
    WRAP_DEEPMIND --> SCALE
    
    POLICY_CONFIG --> DUELING
    DQN_CONFIG --> PRIORITIZED
    DQN_CONFIG --> ALPHA
```

The Atari example in [stable_baselines/deepq/experiments/run_atari.py:10-47]() shows integration with `make_atari`, `bench.Monitor`, and `wrap_atari_dqn` functions, demonstrating the complete pipeline for complex visual environments.

Sources: [stable_baselines/deepq/experiments/run_atari.py:1-51](), [stable_baselines/deepq/__init__.py:7-16]()

## Community Projects Classification

The stable-baselines ecosystem includes diverse community projects spanning research, robotics, gaming, and industrial applications.

```mermaid
graph TB
    subgraph "Research Applications"
        ACADEMIC["Academic Research"]
        IMITATION["Imitation Learning"]
        ADVERSARIAL["Adversarial Policies"]
        QUANTIZATION["Quantized RL"]
    end
    
    subgraph "Robotics Applications"
        AUTONOMOUS["Autonomous Vehicles"]
        MANIPULATION["Robot Manipulation"]
        NAVIGATION["Mobile Robot Navigation"]
        AERIAL["Aerial Robotics"]
    end
    
    subgraph "Gaming and Simulation"
        CLASSIC_GAMES["Classic Games"]
        PHYSICS_SIM["Physics Simulation"]
        MULTI_AGENT["Multi-Agent Games"]
    end
    
    subgraph "Industrial Applications"
        FLUID_DYNAMICS["Fluid Mechanics"]
        NETWORK_SECURITY["Network Security"]
        OPTIMIZATION["Control Optimization"]
    end
    
    subgraph "Platform Integrations"
        CLOUD_PLATFORMS["Cloud Platforms"]
        EMBEDDED["Embedded Systems"]
        WEB_DEPLOYMENT["Web Deployment"]
    end
    
    ACADEMIC --> ADVERSARIAL
    ACADEMIC --> QUANTIZATION
    IMITATION --> ACADEMIC
    
    AUTONOMOUS --> ROBOTICS
    MANIPULATION --> ROBOTICS
    NAVIGATION --> ROBOTICS
    AERIAL --> ROBOTICS
    
    CLASSIC_GAMES --> GAMING
    PHYSICS_SIM --> GAMING
    MULTI_AGENT --> GAMING
    
    FLUID_DYNAMICS --> INDUSTRIAL
    NETWORK_SECURITY --> INDUSTRIAL
    OPTIMIZATION --> INDUSTRIAL
    
    CLOUD_PLATFORMS --> PLATFORM
    EMBEDDED --> PLATFORM
    WEB_DEPLOYMENT --> PLATFORM
```

Sources: [docs/misc/projects.rst:1-217]()

## Notable Community Projects

### Robotics and Autonomous Systems

**Learning to Drive Applications**
- **learning-to-drive-in-a-day**: DDPG with VAE features for autonomous driving simulation
- **learning-to-drive-smoothly**: SAC with VAE features for smooth driving behavior
- **DRL Local Planner**: PPO-based mobile robot navigation with ROS integration

**Advanced Robotics**
- **Roboy Control**: PPO/SAC for tendon-driven robot control with real hardware validation
- **Motion Imitation**: PPO1/AWR for animal-inspired locomotion learning
- **Air Learning**: Cross-platform UAV research with DQN/PPO algorithms

Sources: [docs/misc/projects.rst:28-157]()

### Research and Academic Projects

**Imitation and Adversarial Learning**
- **Adversarial Policies**: Multi-agent adversarial policy training with Ray integration
- **GAIL Implementations**: Clean imitation learning algorithm implementations
- **S-RL Toolbox**: State representation learning for robotics (original stable-baselines development project)

**Algorithm Research**
- **QuaRL**: Quantization effects study across RL algorithms
- **PPO_CPP**: C++ implementation for performance optimization
- **Fenics-DRL**: Fluid mechanics control with Deep RL

Sources: [docs/misc/projects.rst:53-217]()

### Gaming and Interactive Applications

**Classic Games**
- **Snake Game AI**: PPO2 training with TensorFlow.js browser deployment
- **Slime Volleyball**: Multi-agent RL with self-play modifications
- **F-ZERO AI**: Video tutorial series using PPO2/A2C

**Network Security**
- **Pwnagotchi**: A2C-based WiFi security tool for Raspberry Pi deployment

Sources: [docs/misc/projects.rst:18-177]()

## Integration Patterns

### Cloud and Distributed Systems

Several projects demonstrate integration with distributed computing and cloud platforms:

| Project | Platform | Integration Method | Algorithms Used |
|---------|----------|-------------------|-----------------|
| Amazon SageMaker Examples | AWS SageMaker | Roboschool simulations | HalfCheetah training |
| Adversarial Policies | Ray + Sacred | Distributed experiments | Multi-agent training |
| MarathonEnvs | ML-Agents | Unity integration | OpenAI Baselines compatibility |

### Hardware Deployment

**Embedded Systems**
- **Pwnagotchi**: Raspberry Pi Zero W deployment with A2C
- **Air Learning**: Cross-platform hardware benchmarking for aerial robots

**Real Hardware Validation**
- **Roboy**: Simulation-to-real transfer for tendon-driven robots
- **DRL Local Planner**: Real mobile robot testing with ROS integration

Sources: [docs/misc/projects.rst:62-177]()

## Example Usage Patterns

### Training Script Template

The built-in examples follow consistent patterns that can serve as templates:

```python
# Standard training pattern from examples
def main(args):
    env = gym.make("Environment-v0")
    model = Algorithm(
        env=env,
        policy=PolicyType,
        # algorithm-specific parameters
    )
    model.learn(total_timesteps=args.max_timesteps)
    model.save("model_name")
```

### Evaluation Script Template

```python
# Standard evaluation pattern from examples  
def main(args):
    env = gym.make("Environment-v0")
    model = Algorithm.load("model_name.zip", env)
    
    while True:
        obs, done = env.reset(), False
        while not done:
            action, _ = model.predict(obs)
            obs, rew, done, _ = env.step(action)
```

These patterns appear consistently across [stable_baselines/deepq/experiments/train_cartpole.py:26-45]() and [stable_baselines/deepq/experiments/enjoy_cartpole.py:8-30]().

### Testing Integration

The test framework in [tests/test_deepq.py:1-27]() demonstrates how examples integrate with automated testing, using `DummyObject` for argument simulation and calling both training and evaluation functions.

Sources: [stable_baselines/deepq/experiments/train_cartpole.py:1-52](), [stable_baselines/deepq/experiments/enjoy_cartpole.py:1-37](), [tests/test_deepq.py:1-27]()