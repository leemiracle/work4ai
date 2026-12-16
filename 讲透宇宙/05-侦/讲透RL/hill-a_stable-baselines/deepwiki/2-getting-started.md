<!-- source: DeepWiki mcp.deepwiki.com · repo hill-a/stable-baselines · page 2 Getting Started · fetched 2026-11-13 -->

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

