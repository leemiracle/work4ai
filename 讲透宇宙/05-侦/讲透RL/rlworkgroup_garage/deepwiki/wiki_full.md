# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/ci-release-2021.03.yml](.github/workflows/ci-release-2021.03.yml)
- [.mdlrc](.mdlrc)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/user/algo_bc.md](docs/user/algo_bc.md)
- [docs/user/algo_cem.md](docs/user/algo_cem.md)
- [docs/user/algo_ddpg.md](docs/user/algo_ddpg.md)
- [docs/user/algo_dqn.md](docs/user/algo_dqn.md)
- [docs/user/algo_erwr.md](docs/user/algo_erwr.md)
- [docs/user/algo_maml.md](docs/user/algo_maml.md)
- [docs/user/algo_mtppo.md](docs/user/algo_mtppo.md)
- [docs/user/algo_mttrpo.md](docs/user/algo_mttrpo.md)
- [docs/user/algo_pearl.md](docs/user/algo_pearl.md)
- [docs/user/algo_ppo.md](docs/user/algo_ppo.md)
- [docs/user/algo_rl2.md](docs/user/algo_rl2.md)
- [docs/user/algo_sac.md](docs/user/algo_sac.md)
- [docs/user/algo_td3.md](docs/user/algo_td3.md)
- [docs/user/algo_trpo.md](docs/user/algo_trpo.md)
- [docs/user/algo_vpg.md](docs/user/algo_vpg.md)
- [docs/user/images/dqn_plots.png](docs/user/images/dqn_plots.png)
- [docs/user/images/numpy.png](docs/user/images/numpy.png)
- [docs/user/references.bib](docs/user/references.bib)

</details>



Garage is a toolkit for developing and evaluating reinforcement learning algorithms, accompanied by a comprehensive library of state-of-the-art implementations built using that toolkit. It provides a modular, flexible framework for RL research with support for multiple deep learning frameworks and a wide range of algorithms.

This document provides a high-level overview of the garage framework, its architecture, components, and capabilities. For installation instructions, see [Installation](#1.1). For getting started with experiments, see [Quick Start Guide](#1.2).

## Key Features

Garage offers a variety of features that make it a powerful tool for RL research:

- Modular design for composable neural network models, policies, and value functions
- High-performance samplers for efficient data collection
- Support for multiple frameworks (PyTorch, TensorFlow, and NumPy)
- Comprehensive experiment management with logging and reproducibility tools
- Extensive algorithm library covering various RL paradigms
- Built-in support for popular environment suites (OpenAI Gym, MuJoCo, etc.)
- Reproducible experiment snapshots and resuming

Sources: [README.md:9-26](), [docs/index.md:3-8]()

## System Architecture

Garage is designed with modularity and extensibility in mind. Here's a high-level view of the system architecture:

```mermaid
graph TD
    subgraph "Core Components"
        Trainer["Trainer/TFTrainer"] --> Experiment["Experiment System"]
        Trainer --> Algo["RL Algorithms"]
        Trainer --> Sampler["Samplers"]
        Experiment --> wrap_experiment["@wrap_experiment"]
        Experiment --> Snapshotter["Snapshotter"]
        
        Algo --> ValueFunc["Value Functions"]
        Algo --> Policy["Policies"]
        Algo --> ReplayBuffer["Replay Buffers"]
        
        Sampler --> LocalSampler["LocalSampler"]
        Sampler --> RaySampler["RaySampler"]
        Sampler --> Worker["Worker Interface"]
    end
    
    subgraph "Environments"
        Env["Environment Interface"] --> GymEnv["GymEnv"]
        Env --> BulletEnv["BulletEnv"]
        Env --> MetaWorldEnv["MetaWorldEnv"]
    end
    
    subgraph "Data Structures"
        TimeStep["TimeStep"]
        EpisodeBatch["EpisodeBatch"]
        TimeStepBatch["TimeStepBatch"]
    end
    
    Trainer --> EpisodeBatch
    Sampler --> EpisodeBatch
    Worker --> Env
    Policy --> Env
```

Sources: [README.md:13-26]()

The core architecture consists of several key systems:

1. **Experiment System**: Manages experiment execution, logging, and reproducibility
2. **Trainer**: Coordinates the training process between algorithms and samplers
3. **Samplers**: Collect experience from environments
4. **Algorithms**: Implement RL methods using experiences to update policies
5. **Environments**: Interface with reinforcement learning environments
6. **Policies & Value Functions**: Represent agent behaviors and value estimations

For more details about specific components, see [Core Architecture](#2).

## Framework Support

Garage supports multiple frameworks for implementing RL algorithms:

```mermaid
graph LR
    subgraph "Framework Support"
        garage["garage"] --> np["garage.np"]
        garage --> tf["garage.tf"]
        garage --> torch["garage.torch"]
        
        np --> np_algos["NumPy Algorithms<br>CEM, CMAES"]
        tf --> tf_algos["TensorFlow Algorithms<br>VPG, PPO, TRPO, DDPG, etc."]
        torch --> torch_algos["PyTorch Algorithms<br>VPG, PPO, TRPO, SAC, etc."]
    end
```

Sources: [README.md:90-108]()

- **PyTorch** (`garage.torch`): Modern implementation supporting most algorithms
- **TensorFlow** (`garage.tf`): Implementation of various algorithms
- **NumPy** (`garage.np`): Framework-independent algorithms that don't require deep learning

## Supported Algorithms

Garage implements a wide range of reinforcement learning algorithms across different categories:

| Category | Algorithms | Frameworks |
|----------|------------|------------|
| **On-Policy** | REINFORCE (VPG), TRPO, PPO, TNPG, NPO, REPS | PyTorch, TensorFlow |
| **Off-Policy** | DQN, DDPG, TD3, SAC | PyTorch, TensorFlow |
| **Meta-RL** | MAML, RL², PEARL | PyTorch, TensorFlow |
| **Multi-Task** | MT-PPO, MT-TRPO, MT-SAC | PyTorch, TensorFlow |
| **Evolutionary** | CEM, CMA-ES | NumPy |
| **Imitation Learning** | Behavioral Cloning | PyTorch |

Sources: [README.md:61-88]()

## Algorithm Hierarchy

Algorithms in garage are organized in a hierarchical structure:

```mermaid
graph TD
    RLAlgorithm["RLAlgorithm"] --> OnPolicy["On-Policy Algorithms"]
    RLAlgorithm --> OffPolicy["Off-Policy Algorithms"]
    RLAlgorithm --> MetaRL["Meta-RL Algorithms"]
    RLAlgorithm --> Evolutionary["Evolutionary Algorithms"]
    
    OnPolicy --> VPG["VPG/REINFORCE"]
    OnPolicy --> PPO["PPO"]
    OnPolicy --> TRPO["TRPO"]
    
    OffPolicy --> DQN["DQN"]
    OffPolicy --> DDPG["DDPG"]
    OffPolicy --> TD3["TD3"]
    OffPolicy --> SAC["SAC"]
    
    MetaRL --> MAML["MAML"]
    MetaRL --> RL2["RL²"]
    MetaRL --> PEARL["PEARL"]
    
    Evolutionary --> CEM["CEM"]
    Evolutionary --> CMAES["CMA-ES"]
```

Sources: [README.md:61-88](), [docs/user/algo_ppo.md](), [docs/user/algo_trpo.md](), [docs/user/algo_vpg.md](), [docs/user/algo_sac.md]()

## Experiment Workflow

A typical garage experiment follows this workflow:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Exp as "Experiment System"
    participant Trainer as "Trainer"
    participant Algo as "Algorithm"
    participant Sampler as "Sampler"
    participant Env as "Environment"
    
    User->>Exp: @wrap_experiment
    Exp->>Trainer: create
    User->>Trainer: setup(algo, env)
    User->>Trainer: train(n_epochs)
    
    loop For each epoch
        Trainer->>Sampler: obtain_samples()
        Sampler->>Env: rollout policies
        Env-->>Sampler: experiences
        Sampler-->>Trainer: EpisodeBatch
        Trainer->>Algo: train_once(episodes)
        Algo->>Algo: update policy/value
        Trainer->>Trainer: log metrics
    end
    
    Trainer-->>User: Results
```

Sources: [README.md:37-48]()

The framework simplifies the experiment workflow through:

1. **Experiment definition**: Using the `@wrap_experiment` decorator to set up the experiment environment
2. **Trainer setup**: Configuring the trainer with an algorithm and environment
3. **Training execution**: Running the training loop, which handles:
   - Sample collection from environments
   - Policy/value function updates via the algorithm
   - Logging and metrics tracking
   - Periodic snapshots for experiment resumption

## Core Components

### Trainers

Trainers manage the main training loop, coordinating between algorithms, samplers, and logging:

- `Trainer`: Base trainer class for PyTorch algorithms
- `TFTrainer`: Trainer for TensorFlow algorithms

These handle the orchestration of training iterations, evaluation, and experiment state management.

### Samplers

Samplers are responsible for collecting experiences from environments:

- `LocalSampler`: Collects samples serially on a single process
- `RaySampler`: Distributes sampling across multiple processes using Ray
- `MultiprocessingSampler`: Parallel sampling using Python's multiprocessing

### Algorithms

Algorithms implement specific RL methods that update policies based on collected experiences:

- **Policy Gradient**: VPG, TRPO, PPO
- **Q-Learning**: DQN, DDQN
- **Actor-Critic**: DDPG, TD3, SAC
- **Meta-Learning**: MAML, RL², PEARL
- **Evolutionary**: CEM, CMA-ES

### Policies

Policies represent the agent's decision-making mechanism:

- `Policy`: Base class for all policies
- `StochasticPolicy`: Policies that output probability distributions
- `DeterministicPolicy`: Policies that output deterministic actions
- Various specialized policies for different frameworks and algorithms

### Value Functions

Value functions estimate expected returns or advantages:

- `ValueFunction`: Base class for value functions
- `QFunction`: Estimates action-value (Q-value)
- Various implementations for different algorithms and frameworks

## Reproducibility

Garage emphasizes reproducible research through:

- Global random seed management
- Comprehensive experiment logging
- Environment state snapshotting
- Experiment resumption capabilities
- Standardized benchmarking tools

For details on ensuring experiment reproducibility, see [Ensure Your Experiments Are Reproducible](#user/ensure_your_experiments_are_reproducible).

Sources: [README.md:116-134]()

## Getting Started

To install garage:

```
pip install --user garage
```

You can run the included examples to get familiar with the framework:

```
garage examples
```

For more detailed instructions, see the [Installation](#1.1) and [Quick Start Guide](#1.2) pages.

Sources: [README.md:31-48]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/entrypoint-headless.sh](docker/entrypoint-headless.sh)
- [docker/entrypoint-runtime.sh](docker/entrypoint-runtime.sh)
- [docker/hooks/build](docker/hooks/build)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/user/custom_worker.md](docs/user/custom_worker.md)
- [docs/user/docker.md](docs/user/docker.md)
- [docs/user/docker_dev.md](docs/user/docker_dev.md)
- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/implement_algo.md](docs/user/implement_algo.md)
- [docs/user/implement_env.md](docs/user/implement_env.md)
- [docs/user/implement_env.rst](docs/user/implement_env.rst)
- [docs/user/implement_worker.md](docs/user/implement_worker.md)
- [docs/user/installation.rst](docs/user/installation.rst)
- [docs/user/setting_up_your_development_environment.md](docs/user/setting_up_your_development_environment.md)
- [docs/user/testing.md](docs/user/testing.md)
- [docs/user/training_a_policy.md](docs/user/training_a_policy.md)
- [readthedocs.yml](readthedocs.yml)
- [scripts/setup_colab.sh](scripts/setup_colab.sh)
- [scripts/setup_linux.sh](scripts/setup_linux.sh)
- [scripts/setup_macos.sh](scripts/setup_macos.sh)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/garage/torch/algos/test_sac.py](tests/garage/torch/algos/test_sac.py)

</details>



This document provides detailed instructions for installing the garage reinforcement learning framework. It covers various installation methods including Python package installation, environment dependencies setup, Docker-based installation, and development environment configuration.

## Purpose and Scope

This installation guide explains how to:
- Install garage as a Python package
- Set up necessary environment dependencies (MuJoCo, Gym, etc.)
- Use Docker-based installations
- Configure a development environment

For information about using garage after installation, see [Quick Start Guide](#1.2).

## Installation Options Overview

```mermaid
graph TD
    subgraph "Installation Methods"
        PythonEnv["Python Environment"]
        Docker["Docker Container"]
        DevSetup["Development Setup"]
    end
    
    PythonEnv --> PipMethod["pip install garage"]
    PythonEnv --> PipenvMethod["pipenv install"]
    PythonEnv --> CondaMethod["conda + pip"]
    PythonEnv --> VenvMethod["virtualenv"]
    
    Docker --> BasicImage["rlworkgroup/garage<br/>(CPU only)"]
    Docker --> NvidiaImage["rlworkgroup/garage-nvidia<br/>(GPU + visualization)"]
    
    DevSetup --> CloneRepo["Clone Repository"]
    DevSetup --> EditableInstall["Editable Installation<br/>pip install -e .[all,dev]"]
    
    subgraph "Environment Dependencies"
        MuJoCo["MuJoCo Setup"]
        Gym["OpenAI Gym"]
        DM["DeepMind Control"]
        Bullet["PyBullet"]
    end
    
    PythonEnv -.-> MuJoCo
    PythonEnv -.-> Gym
    PythonEnv -.-> DM
    PythonEnv -.-> Bullet
    
    DevSetup -.-> MuJoCo
    DevSetup -.-> Gym
    DevSetup -.-> DM
    DevSetup -.-> Bullet
    
    Docker --> "Dependencies Pre-installed"
```

Sources: [docs/user/installation.rst:1-23](), [setup.py:9-100]()

## Python Package Installation

Garage is a Python package that can be installed in standard Python 3.6+ environments using pip or other package managers. It's recommended to use a Python environment manager like pipenv, conda, or virtualenv.

### Basic Installation

The simplest installation method:

```bash
pip install --user garage
```

### Environment Manager Installation

#### Using pipenv

```bash
pipenv --three  # garage only supports Python 3.6+
pipenv install --pre garage  # --pre required for dependencies with version numbers <1.0
```

#### Using conda

```bash
conda activate myenv
pip install garage
```

Alternatively, add garage to your `environment.yml`:

```yaml
name: myenv
channels:
  - conda-forge
dependencies:
- python>=3.6
- pip
- pip:
  - garage
```

#### Using virtualenv

```bash
source myenv/bin/activate
pip install garage
```

Sources: [docs/user/installation.rst:8-58](). [setup.py:11-27]()

## Dependencies

Garage has both core dependencies and optional dependencies for specific environments.

```mermaid
graph TD
    subgraph "garage dependencies"
        CoreDeps["Core Dependencies"]
        OptDeps["Optional Dependencies"]
    end
    
    CoreDeps --> Python["Python >= 3.6"]
    CoreDeps --> Base["Base Libraries<br/>numpy, torch, etc."]
    
    OptDeps --> TF["TensorFlow<br/>tensorflow, tensorflow-probability"]
    OptDeps --> EnvLibs["Environment Libraries"]
    
    EnvLibs --> GymPkg["Gym<br/>(gym, atari-py)"]
    EnvLibs --> MuJoCoPkg["MuJoCo<br/>(mujoco-py, mjkey.txt)"]
    EnvLibs --> DMControlPkg["dm_control"]
    EnvLibs --> BulletPkg["PyBullet<br/>(pybullet, mpi4py)"]
    
    DevDeps["Development Dependencies"] --> TestTools["Testing<br/>(pytest, etc.)"]
    DevDeps --> LintTools["Linting<br/>(flake8, etc.)"]
    DevDeps --> DocTools["Documentation<br/>(sphinx, etc.)"]
```

Sources: [setup.py:10-100](). [docs/requirements.txt:1-20]()

### Core Dependencies

The core dependencies are installed automatically with the package:

```
akro>=0.0.8, click>=2.0, cloudpickle, cma==2.7.0, dowel==0.0.3, 
numpy>=1.14.5, psutil, python-dateutil, ray, scikit-image, 
scipy, setproctitle>=1.0, torch>=1.0.0,!=1.5.0,<1.8.0, 
torchvision>=0.2.1,<=0.8.2
```

### Optional Dependencies

You can install additional dependencies for specific functionalities:

```bash
# TensorFlow support
pip install 'garage[tensorflow]'

# Gym environments
pip install 'garage[gym]'

# MuJoCo environments
pip install 'garage[mujoco]'

# DeepMind Control Suite
pip install 'garage[dm_control]'

# PyBullet environments
pip install 'garage[bullet]'

# Install all optional dependencies
pip install 'garage[all]'
```

Sources: [setup.py:32-68]()

## Environment Dependencies Setup

While the Python packages can be installed with pip, many environments require system dependencies and special setup. Garage provides setup scripts to handle this process.

```mermaid
sequenceDiagram
    participant User
    participant Script as Setup Script
    participant System as System Packages
    participant MuJoCo as MuJoCo Setup
    
    User->>Script: Run setup script with MuJoCo key
    Script->>System: Install system dependencies
    Note over System: cmake, xorg-dev, glfw,<br/>libglew-dev, etc.
    Script->>MuJoCo: Download MuJoCo binaries
    Script->>MuJoCo: Install MuJoCo to ~/.mujoco
    Script->>MuJoCo: Configure MuJoCo key
    Script->>User: Set environment variables
    User->>User: Install garage with environment extras
```

### Prerequisites

To use the environment setup scripts, you need:

1. A MuJoCo license key (obtain from https://www.roboti.us/license.html)
2. Git clone of the garage repository

### Setup on Linux

```bash
git clone https://github.com/rlworkgroup/garage
cd garage
./scripts/setup_linux.sh --mjkey path-to-your-mjkey.txt
```

This script:
- Installs required system packages
- Builds GLFW (for environments with visualization)
- Sets up MuJoCo in `~/.mujoco`
- Configures environment variables

### Setup on macOS

```bash
git clone https://github.com/rlworkgroup/garage
cd garage
./scripts/setup_macos.sh --mjkey path-to-your-mjkey.txt
```

The macOS script performs similar steps as the Linux script, with macOS-specific adjustments.

### After Setup

After running the setup script, install garage with environment support:

```bash
pip install 'garage[mujoco,dm_control]'
```

Sources: [scripts/setup_linux.sh:1-208](), [scripts/setup_macos.sh:1-244](), [docs/user/installation.rst:60-104]()

## Docker Installation

Garage provides pre-built Docker images for a containerized experience without installing dependencies directly on your system.

```mermaid
graph TD
    subgraph "Garage Docker Images"
        BaseImage["rlworkgroup/garage<br/>(Base Image)"]
        NvidiaImage["rlworkgroup/garage-nvidia<br/>(NVIDIA GPU Support)"]
    end
    
    BaseImage --> Run["Run Examples<br/>docker run -it --rm rlworkgroup/garage<br/>python examples/tf/trpo_cartpole.py"]
    BaseImage --> Mount["Mount Volumes<br/>-v /host/path:/container/path"]
    BaseImage --> MuJoCoKey["Provide MuJoCo Key<br/>-e MJKEY=$(cat ~/.mujoco/mjkey.txt)"]
    
    NvidiaImage --> GPUAccess["GPU Access<br/>--gpus all"]
    NvidiaImage --> Visualization["X11 Visualization<br/>-v /tmp/.X11-unix:/tmp/.X11-unix<br/>-e DISPLAY=$DISPLAY"]
    NvidiaImage --> NVRun["Run with GPU<br/>docker run -it --rm --gpus all<br/>rlworkgroup/garage-nvidia ..."]
```

### Available Docker Images

Two types of garage images are available on Docker Hub:

1. **`rlworkgroup/garage`**: Base image without environment visualization
2. **`rlworkgroup/garage-nvidia`**: Image with GPU support (CUDA 11.0 and cuDNN 8.0) and visualization capabilities

### Prerequisites

- Docker CE version 19.03 or higher
- For NVIDIA image:
  - NVIDIA driver (version 450.36.06 or higher for CUDA 11.0)
  - nvidia-container-runtime

### Running the Base Docker Image

```bash
# Run an example
docker run -it --rm rlworkgroup/garage python examples/tf/trpo_cartpole.py

# With data volume for saving results
docker run -it --rm -v /home/user/data:/home/garage-user/data rlworkgroup/garage python examples/tf/trpo_cartpole.py

# With MuJoCo key for MuJoCo environments
docker run -it --rm -e MJKEY="$(cat ~/.mujoco/mjkey.txt)" rlworkgroup/garage python examples/tf/trpo_swimmer.py
```

### Running the NVIDIA Docker Image

```bash
# Basic run with GPU support
docker run -it --rm --gpus all rlworkgroup/garage-nvidia python examples/tf/trpo_cartpole.py

# With environment visualization
docker run -it --rm --gpus all \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -e DISPLAY=$DISPLAY \
  -e QT_X11_NO_MITSHM=1 \
  rlworkgroup/garage-nvidia python examples/tf/trpo_swimmer.py
```

Sources: [docs/user/docker.md:1-196](), [docker/Dockerfile:1-219](), [docker/hooks/build:1-30]()

## Development Installation

If you want to contribute to garage or need to modify the code, you should install it in development mode.

### Prerequisites

1. Clone the garage repository
2. Install environment dependencies using the setup scripts (see section above)

### Installing garage as an Editable Package

#### Using pipenv

```bash
cd path/to/garage/repo
pipenv --three
pipenv install --pre -e '.[all,dev]'
```

#### Using conda

```bash
conda activate myenv
pip uninstall garage  # To ensure no existing install gets in the way
cd path/to/garage/repo
pip install -e '.[all,dev]'
```

#### Using virtualenv

```bash
source myenv/bin/activate
pip uninstall garage  # To ensure no existing install gets in the way
cd path/to/garage/repo
pip install -e '.[all,dev]'
```

### Verifying the Installation

To verify your development installation:

```bash
# Build documentation
cd path/to/garage/repo
make docs

# Run a simple test
pytest tests/garage/np
```

Sources: [docs/user/setting_up_your_development_environment.md:1-64](), [docs/user/testing.md:1-250]()

## Garage Framework Architecture

The following diagram illustrates where installation components fit within the overall garage framework:

```mermaid
graph TD
    subgraph "Garage Framework"
        Core["Core Components"]
        Trainers["Trainers<br/>Trainer/TFTrainer"]
        Samplers["Samplers<br/>LocalSampler, RaySampler"]
        Algorithms["RL Algorithms<br/>TRPO, PPO, SAC, etc."]
    end
    
    subgraph "Environment Interfaces"
        EnvWrappers["Environment Wrappers"]
        EnvWrappers --> GymEnv["GymEnv"]
        EnvWrappers --> MujocoEnv["MuJoCo"]
        EnvWrappers --> BulletEnv["PyBullet"]
        EnvWrappers --> DMControlEnv["dm_control"]
    end
    
    subgraph "Installation Components"
        PythonPackage["Python Package<br/>pip, pipenv, conda"]
        DockerContainers["Docker Containers<br/>garage, garage-nvidia"]
        EnvDependencies["Environment Dependencies<br/>setup_linux.sh, setup_macos.sh"]
        DevSetup["Development Setup<br/>-e .[all,dev]"]
    end
    
    PythonPackage --> Core
    PythonPackage --> Trainers
    PythonPackage --> Samplers
    PythonPackage --> Algorithms
    
    EnvDependencies --> EnvWrappers
    
    DockerContainers --> Core
    DockerContainers --> Trainers
    DockerContainers --> Samplers
    DockerContainers --> Algorithms
    DockerContainers --> EnvWrappers
    
    DevSetup --> Core
    DevSetup --> Trainers
    DevSetup --> Samplers
    DevSetup --> Algorithms
    DevSetup --> EnvWrappers
```

Sources: All provided files, especially [setup.py:1-139]()

## Troubleshooting

### MuJoCo Issues

- Ensure your MuJoCo key is placed in `~/.mujoco/mjkey.txt`
- Check environment variables: `LD_LIBRARY_PATH` should include `~/.mujoco/mujoco200/bin`
- For visualization issues, set `MUJOCO_GL=glfw`

### Docker Issues

- For permission issues with mounted volumes, ensure proper permissions:
  ```bash
  setfacl -m u:999:rwx /home/user/data
  # OR
  chmod 777 /home/user/data
  ```
- If visualization doesn't work with NVIDIA image, run `xhost +local:docker` before starting the container

### Python Package Conflicts

- Use a clean environment manager (conda, pipenv, virtualenv)
- If upgrading from an older garage version, uninstall the old version first
- For TensorFlow issues, specific versions may be required:
  ```bash
  pip uninstall tensorflow tensorflow-probability
  pip install 'garage[tensorflow]'
  ```

Sources: [docs/user/docker.md:55-71](), [scripts/setup_linux.sh:190-203](), [scripts/setup_macos.sh:235-241]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/user/algo_bc.md](docs/user/algo_bc.md)
- [docs/user/algo_cem.md](docs/user/algo_cem.md)
- [docs/user/algo_ddpg.md](docs/user/algo_ddpg.md)
- [docs/user/algo_dqn.md](docs/user/algo_dqn.md)
- [docs/user/algo_erwr.md](docs/user/algo_erwr.md)
- [docs/user/algo_maml.md](docs/user/algo_maml.md)
- [docs/user/algo_mtppo.md](docs/user/algo_mtppo.md)
- [docs/user/algo_mttrpo.md](docs/user/algo_mttrpo.md)
- [docs/user/algo_pearl.md](docs/user/algo_pearl.md)
- [docs/user/algo_ppo.md](docs/user/algo_ppo.md)
- [docs/user/algo_rl2.md](docs/user/algo_rl2.md)
- [docs/user/algo_sac.md](docs/user/algo_sac.md)
- [docs/user/algo_td3.md](docs/user/algo_td3.md)
- [docs/user/algo_trpo.md](docs/user/algo_trpo.md)
- [docs/user/algo_vpg.md](docs/user/algo_vpg.md)
- [docs/user/images/dqn_plots.png](docs/user/images/dqn_plots.png)
- [docs/user/images/numpy.png](docs/user/images/numpy.png)
- [docs/user/references.bib](docs/user/references.bib)
- [scripts/garage](scripts/garage)
- [src/garage/experiment/experiment.py](src/garage/experiment/experiment.py)
- [src/garage/trainer.py](src/garage/trainer.py)
- [tests/fixtures/envs/dummy/dummy_multitask_box_env.py](tests/fixtures/envs/dummy/dummy_multitask_box_env.py)
- [tests/garage/experiment/test_experiment.py](tests/garage/experiment/test_experiment.py)
- [tests/garage/experiment/test_task_sampler.py](tests/garage/experiment/test_task_sampler.py)
- [tests/garage/torch/algos/test_pearl.py](tests/garage/torch/algos/test_pearl.py)
- [tests/integration_tests/test_examples.py](tests/integration_tests/test_examples.py)
- [tests/integration_tests/test_sigint.py](tests/integration_tests/test_sigint.py)

</details>



This guide provides a practical introduction to using the Garage reinforcement learning framework. It covers the basics of setting up experiments, training policies with different algorithms, and evaluating trained models. If you're looking for installation instructions, see [Installation](#1.1).

## Key Concepts in Garage

Garage is organized around several core components that work together:

```mermaid
graph TD
    User["User Script"] --> Experiment["@wrap_experiment"]
    Experiment --> Trainer["Trainer/TFTrainer"]
    Trainer --> Algorithm["RL Algorithm"]
    Trainer --> Sampler["Sampler"]
    Algorithm --> Policy["Policy"]
    Algorithm --> ValueFunction["Value Function"]
    Sampler --> Worker["Worker"]
    Worker --> Environment["Environment"]
    Worker --- Policy
```

- **Environment**: Where your agent interacts (gym environments, robotics simulators, etc.)
- **Policy**: The agent's decision-making strategy that maps observations to actions
- **Algorithm**: Implementation of RL methods (PPO, TRPO, SAC, etc.)
- **Trainer**: Manages the training process, data collection, and logging
- **Experiment**: Handles experiment configuration, logging, and snapshots

Sources: [docs/index.md:1-129](), [src/garage/experiment/experiment.py:97-137]()

## Setting Up an Experiment

Garage uses the `@wrap_experiment` decorator to set up experiments:

```python
from garage import wrap_experiment

@wrap_experiment
def my_experiment(ctxt=None):
    """Example experiment function."""
    # Your experiment code here
    pass

# Run the experiment
my_experiment()
```

The `ctxt` parameter provides access to the experiment context, including directory paths for saving snapshots and logs.

### Experiment Options

You can customize experiment behavior by passing options to `@wrap_experiment`:

```python
@wrap_experiment(
    snapshot_mode='last',  # Options: 'last', 'all', 'gap', 'none'
    snapshot_gap=1,        # Save every snapshot_gap epochs
    prefix='experiment',   # Directory name prefix
    name=None,             # Custom experiment name
    archive_launch_repo=True  # Save copy of code
)
def my_experiment(ctxt=None):
    # Your experiment code here
    pass
```

Sources: [src/garage/experiment/experiment.py:376-448](), [tests/garage/experiment/test_experiment.py:25-50]()

## Creating a Basic RL Experiment

Here's the workflow for running a basic experiment:

```mermaid
sequenceDiagram
    participant User as User Script
    participant Exp as Experiment
    participant Trainer as Trainer
    participant Algo as Algorithm
    participant Sampler as Sampler
    participant Env as Environment
    
    User->>Exp: @wrap_experiment
    Exp->>Trainer: create
    User->>Trainer: setup(algo, env)
    User->>Trainer: train(n_epochs)
    
    loop For each epoch
        Trainer->>Sampler: obtain_samples()
        Sampler->>Env: step(action)
        Env-->>Sampler: next_state, reward, done, info
        Sampler-->>Trainer: EpisodeBatch
        Trainer->>Algo: train_once(episodes)
        Algo->>Algo: update policy
        Trainer->>Trainer: log performance
    end
```

Sources: [src/garage/trainer.py:116-137](), [src/garage/trainer.py:355-378]()

### PyTorch Example (PPO)

```python
import torch
from garage import wrap_experiment
from garage.envs import GymEnv
from garage.experiment.deterministic import set_seed
from garage.torch.algos import PPO
from garage.torch.policies import GaussianMLPPolicy
from garage.torch.value_functions import GaussianMLPValueFunction
from garage.trainer import Trainer

@wrap_experiment
def train_ppo(ctxt=None, seed=1):
    """Train PPO on CartPole-v1."""
    set_seed(seed)
    
    # Create environment
    env = GymEnv('CartPole-v1')
    
    # Create policy
    policy = GaussianMLPPolicy(
        env_spec=env.spec,
        hidden_sizes=(32, 32),
        hidden_nonlinearity=torch.tanh,
        output_nonlinearity=None
    )
    
    # Create value function
    value_function = GaussianMLPValueFunction(
        env_spec=env.spec,
        hidden_sizes=(32, 32),
        hidden_nonlinearity=torch.tanh,
        output_nonlinearity=None
    )
    
    # Create algorithm
    algo = PPO(
        env_spec=env.spec,
        policy=policy,
        value_function=value_function,
        max_episode_length=100,
        discount=0.99,
        gae_lambda=0.95,
        lr_clip_range=0.2,
        optimizer_args=dict(max_epochs=10)
    )
    
    # Create trainer and start training
    trainer = Trainer(snapshot_config=ctxt)
    trainer.setup(algo, env)
    trainer.train(n_epochs=100, batch_size=4000)

# Run the experiment
train_ppo()
```

Sources: [docs/user/algo_ppo.md:38-48](), [tests/integration_tests/test_examples.py:18-30]()

### TensorFlow Example (TRPO)

```python
from garage import wrap_experiment
from garage.envs import GymEnv
from garage.experiment.deterministic import set_seed
from garage.np.baselines import LinearFeatureBaseline
from garage.tf.algos import TRPO
from garage.tf.policies import CategoricalMLPPolicy
from garage.trainer import TFTrainer

@wrap_experiment
def train_trpo(ctxt=None, seed=1):
    """Train TRPO on CartPole-v1."""
    set_seed(seed)
    
    with TFTrainer(snapshot_config=ctxt) as trainer:
        # Create environment
        env = GymEnv('CartPole-v1')
        
        # Create policy
        policy = CategoricalMLPPolicy(
            name='policy',
            env_spec=env.spec,
            hidden_sizes=(32, 32)
        )
        
        # Create baseline
        baseline = LinearFeatureBaseline(env_spec=env.spec)
        
        # Create algorithm
        algo = TRPO(
            env=env,
            policy=policy,
            baseline=baseline,
            max_episode_length=100,
            discount=0.99,
            max_kl_step=0.01
        )
        
        # Set up and start training
        trainer.setup(algo, env)
        trainer.train(n_epochs=100, batch_size=4000)

# Run the experiment
train_trpo()
```

Sources: [docs/user/algo_trpo.md:27-31](), [src/garage/trainer.py:533-584]()

## Available Algorithms

Garage provides implementations of many popular RL algorithms:

```mermaid
graph TD
    RLAlgo["RL Algorithms"] --> OnPolicy["On-Policy"]
    RLAlgo --> OffPolicy["Off-Policy"]
    RLAlgo --> MetaRL["Meta-RL"]
    RLAlgo --> Other["Other"]
    
    OnPolicy --> TRPO["TRPO"]
    OnPolicy --> PPO["PPO"]
    OnPolicy --> VPG["VPG/REINFORCE"]
    OnPolicy --> ERWR["ERWR"]
    
    OffPolicy --> SAC["SAC"]
    OffPolicy --> TD3["TD3"]
    OffPolicy --> DDPG["DDPG"]
    OffPolicy --> DQN["DQN"]
    
    MetaRL --> MAML["MAML"]
    MetaRL --> PEARL["PEARL"]
    MetaRL --> RL2["RL2"]
    
    Other --> BC["Behavioral Cloning"]
    Other --> CEM["Cross-Entropy Method"]
```

Sources: [docs/user/algo_trpo.md](), [docs/user/algo_ppo.md](), [docs/user/algo_sac.md](), [docs/user/algo_ddpg.md](), [docs/user/algo_td3.md](), [docs/user/algo_dqn.md](), [docs/user/algo_maml.md](), [docs/user/algo_pearl.md](), [docs/user/algo_rl2.md](), [docs/user/algo_vpg.md](), [docs/user/algo_erwr.md](), [docs/user/algo_cem.md](), [docs/user/algo_bc.md]()

## Common Tasks

### Running Built-in Examples

Garage comes with many example scripts you can run directly:

```bash
# Run a PPO example with PyTorch
python -m garage.examples.torch.ppo_pendulum

# Run a TRPO example with TensorFlow
python -m garage.examples.tf.trpo_cartpole

# List all available examples
garage examples
```

Sources: [scripts/garage:47-90](), [tests/integration_tests/test_examples.py:7-56]()

### Resuming Training from a Snapshot

```python
from garage import wrap_experiment
from garage.trainer import TFTrainer

@wrap_experiment
def resume_training(ctxt=None):
    """Resume training from snapshot."""
    with TFTrainer(snapshot_config=ctxt) as trainer:
        trainer.restore(from_dir='/path/to/snapshot_dir')
        trainer.resume(n_epochs=50)  # Continue for 50 more epochs

# Resume training
resume_training()
```

Alternatively, use the command-line tool:

```bash
garage resume /path/to/snapshot_dir
```

Sources: [src/garage/trainer.py:451-496](), [scripts/garage:18-44]()

### Using a Trained Policy

```python
from garage.experiment import Snapshotter
import numpy as np

# Load snapshot
snapshotter = Snapshotter()
data = snapshotter.load('/path/to/snapshot_dir')
policy = data['algo'].policy

# Use policy for evaluation
env = data['env']
obs = env.reset()
done = False
episode_reward = 0

while not done:
    action, _ = policy.get_action(obs)
    obs, reward, done, info = env.step(action)
    episode_reward += reward
    env.render()  # Optional visualization

print(f"Episode reward: {episode_reward}")
```

You can also use the simulation script:

```bash
python -m garage.examples.sim_policy /path/to/snapshot_dir
```

Sources: [tests/integration_tests/test_examples.py:13-15]()

### Using Custom Samplers

Garage provides different samplers for collecting experience:

```python
from garage.sampler import LocalSampler, RaySampler

# Local sampling (single process)
local_sampler = LocalSampler(
    agents=policy,
    envs=env,
    max_episode_length=env.spec.max_episode_length
)

# Ray-based parallel sampling
ray_sampler = RaySampler(
    agents=policy,
    envs=env,
    max_episode_length=env.spec.max_episode_length,
    n_workers=4  # Number of parallel workers
)

# Use the sampler in your algorithm
algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    sampler=ray_sampler,  # Use your custom sampler
    # Other parameters...
)
```

Sources: [src/garage/trainer.py:173-223]()

## Monitoring Training

Garage automatically logs metrics during training. You can monitor progress using TensorBoard:

```bash
tensorboard --logdir=/path/to/experiment/log/dir
```

The logs include metrics like average return, episode length, and algorithm-specific values.

Sources: [src/garage/experiment/experiment.py:326-337]()

## Next Steps

After getting started with Garage, you might want to explore:

1. [Environment Integration](#4) - Learn how to use different environments
2. [RL Algorithms](#3) - In-depth guides to the algorithms implemented in Garage
3. [Experiment System](#2.2) - Details on the experiment management framework
4. [Samplers](#2.4) - More about efficiently collecting experiences

Sources: [docs/index.md:29-33]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/ci-release-2021.03.yml](.github/workflows/ci-release-2021.03.yml)
- [.mdlrc](.mdlrc)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/user/algo_bc.md](docs/user/algo_bc.md)
- [docs/user/algo_cem.md](docs/user/algo_cem.md)
- [docs/user/algo_ddpg.md](docs/user/algo_ddpg.md)
- [docs/user/algo_dqn.md](docs/user/algo_dqn.md)
- [docs/user/algo_erwr.md](docs/user/algo_erwr.md)
- [docs/user/algo_maml.md](docs/user/algo_maml.md)
- [docs/user/algo_mtppo.md](docs/user/algo_mtppo.md)
- [docs/user/algo_mttrpo.md](docs/user/algo_mttrpo.md)
- [docs/user/algo_pearl.md](docs/user/algo_pearl.md)
- [docs/user/algo_ppo.md](docs/user/algo_ppo.md)
- [docs/user/algo_rl2.md](docs/user/algo_rl2.md)
- [docs/user/algo_sac.md](docs/user/algo_sac.md)
- [docs/user/algo_td3.md](docs/user/algo_td3.md)
- [docs/user/algo_trpo.md](docs/user/algo_trpo.md)
- [docs/user/algo_vpg.md](docs/user/algo_vpg.md)
- [docs/user/images/dqn_plots.png](docs/user/images/dqn_plots.png)
- [docs/user/images/numpy.png](docs/user/images/numpy.png)
- [docs/user/references.bib](docs/user/references.bib)
- [scripts/garage](scripts/garage)
- [src/garage/experiment/experiment.py](src/garage/experiment/experiment.py)
- [src/garage/trainer.py](src/garage/trainer.py)
- [tests/fixtures/envs/dummy/dummy_multitask_box_env.py](tests/fixtures/envs/dummy/dummy_multitask_box_env.py)
- [tests/garage/experiment/test_experiment.py](tests/garage/experiment/test_experiment.py)
- [tests/garage/experiment/test_task_sampler.py](tests/garage/experiment/test_task_sampler.py)
- [tests/integration_tests/test_sigint.py](tests/integration_tests/test_sigint.py)

</details>



The garage reinforcement learning framework is organized around a modular design that separates concerns like experiment management, algorithm implementation, environment interaction, and model training. This page provides an overview of the major components and their relationships in the garage framework. It explains how these components fit together to create a flexible and extensible system for reinforcement learning research.

For information about specific data structures used throughout the framework, see [Data Structures](#2.1). For details on the experiment system including the wrap_experiment decorator, see [Experiment System](#2.2). For information about the Trainer system, see [Trainer](#2.3). For details on how samplers collect experiences, see [Samplers](#2.4).

## System Overview

At a high level, garage is organized around several key components that work together to implement and evaluate reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Core Components"
        Experiment["Experiment System"]
        Trainer
        Algorithms["RL Algorithms"]
        Samplers
        Env["Environment Interface"]
        DataStructures["Data Structures"]
    end
    
    Experiment -->|"configures"| Trainer
    Trainer -->|"runs"| Algorithms
    Algorithms -->|"interact with"| Samplers
    Samplers -->|"collect experiences from"| Env
    Samplers -->|"return"| DataStructures
    Algorithms -->|"consume"| DataStructures
    
    subgraph "Framework Implementations"
        TF["TensorFlow Implementation"]
        PyTorch["PyTorch Implementation"]
        NP["NumPy Implementation"]
    end
    
    Algorithms --> TF
    Algorithms --> PyTorch
    Algorithms --> NP
```

The framework provides a layered architecture where:
1. Experiments define the overall execution context
2. Trainers manage the training process
3. Algorithms implement specific RL techniques
4. Samplers collect experiences from environments
5. Data structures organize and store experiences

Sources: [src/garage/experiment/experiment.py:1-696](), [src/garage/trainer.py:1-666](), [README.md:1-176]()

## Core Components

### Experiment System

The experiment system provides a standardized way to configure, run, and log reinforcement learning experiments. The central component is the `wrap_experiment` decorator, which creates an experiment context that manages directories, logging, and snapshots.

```mermaid
graph TD
    subgraph "Experiment System"
        wrap_experiment["@wrap_experiment\ndecorator"]
        ExperimentTemplate["ExperimentTemplate"]
        ExperimentContext["ExperimentContext"]
        Snapshotter["Snapshotter"]
    end
    
    wrap_experiment -->|"returns"| ExperimentTemplate
    ExperimentTemplate -->|"creates"| ExperimentContext
    ExperimentContext -->|"configures"| Snapshotter
    
    subgraph "Experiment Execution"
        UserScript["User Script"]
        Logger["Logger"]
        LogDir["Log Directory"]
        SnapshotDir["Snapshot Directory"]
    end
    
    UserScript -->|"uses"| wrap_experiment
    ExperimentContext -->|"configures"| Logger
    ExperimentContext -->|"creates"| LogDir
    ExperimentContext -->|"manages"| SnapshotDir
```

A typical experiment workflow:
1. User defines an experiment function and decorates it with `@wrap_experiment`
2. When called, the decorator creates an `ExperimentContext` which sets up logging and snapshotting
3. The experiment function receives this context as its first parameter (`ctxt`)
4. The context configures where logs and snapshots are stored

Sources: [src/garage/experiment/experiment.py:75-448](), [docs/user/index.md:15-38]()

### Trainer

The Trainer class manages the training process for reinforcement learning algorithms. It provides a standardized interface for setting up algorithms and environments, running training loops, and handling logging and snapshots.

```mermaid
graph TD
    subgraph "Trainer System"
        Trainer["Trainer"]
        TFTrainer["TFTrainer"]
        ExperimentStats["ExperimentStats"]
        TrainArgs["TrainArgs"]
        Snapshotter
    end
    
    Trainer -->|"configures"| Snapshotter
    Trainer -->|"tracks"| ExperimentStats
    Trainer -->|"uses"| TrainArgs
    TFTrainer -->|"extends"| Trainer
    
    subgraph "Training Workflow"
        Setup["setup(algo, env)"]
        Train["train()"]
        StepEpochs["step_epochs()"]
        ObtainEpisodes["obtain_episodes()"]
        Save["save()"]
    end
    
    Trainer -->|"provides"| Setup
    Trainer -->|"provides"| Train
    Trainer -->|"provides"| StepEpochs
    Trainer -->|"provides"| ObtainEpisodes
    Trainer -->|"provides"| Save
    
    subgraph "Components Used"
        Algorithm["RL Algorithm"]
        Sampler["Sampler"]
        Environment["Environment"]
    end
    
    Setup -->|"configures"| Algorithm
    Setup -->|"configures"| Environment
    Train -->|"calls"| Algorithm
    ObtainEpisodes -->|"uses"| Sampler
    Sampler -->|"interacts with"| Environment
```

Key aspects of the Trainer:
1. The `setup(algo, env)` method configures the algorithm and environment
2. The `train()` method starts the training process, delegating to the algorithm's `train` method
3. The `step_epochs()` generator manages the training loop, yielding each epoch
4. The `obtain_episodes()` method collects experiences from the environment using a sampler
5. The `save()` method snapshots the current state of training

The `TFTrainer` extends the base `Trainer` with TensorFlow-specific functionality, such as session management.

Sources: [src/garage/trainer.py:60-529](), [src/garage/trainer.py:533-665]()

### Algorithms

Garage provides implementations of many reinforcement learning algorithms across different frameworks (TensorFlow, PyTorch, NumPy). Algorithms are organized into a hierarchy based on their characteristics (on-policy vs. off-policy, policy gradient vs. Q-learning, etc.).

```mermaid
graph TD
    subgraph "Algorithm Hierarchy"
        RLAlgo["RLAlgorithm base class"]
        
        OnPolicy["On-Policy Algorithms"]
        OffPolicy["Off-Policy Algorithms"]
        MetaRL["Meta-RL Algorithms"]
        
        VPG["VPG/REINFORCE"] --> OnPolicy
        TRPO["TRPO"] --> OnPolicy
        PPO["PPO"] --> OnPolicy
        
        DQN["DQN"] --> OffPolicy
        DDPG["DDPG"] --> OffPolicy
        TD3["TD3"] --> OffPolicy
        SAC["SAC"] --> OffPolicy
        
        MAML["MAML"] --> MetaRL
        RL2["RL²"] --> MetaRL
        PEARL["PEARL"] --> MetaRL
        
        RLAlgo --> OnPolicy
        RLAlgo --> OffPolicy
        RLAlgo --> MetaRL
        
        subgraph "Framework Implementations"
            TF_Impl["TensorFlow Implementation"]
            PyTorch_Impl["PyTorch Implementation"]
            NP_Impl["NumPy Implementation"]
        end
        
        VPG --> TF_Impl
        VPG --> PyTorch_Impl
        TRPO --> TF_Impl
        TRPO --> PyTorch_Impl
        PPO --> TF_Impl
        PPO --> PyTorch_Impl
        
        DQN --> TF_Impl
        DQN --> PyTorch_Impl
        DDPG --> TF_Impl
        DDPG --> PyTorch_Impl
        TD3 --> TF_Impl
        TD3 --> PyTorch_Impl
        SAC --> PyTorch_Impl
        
        MAML --> PyTorch_Impl
        RL2 --> TF_Impl
        PEARL --> PyTorch_Impl
    end
```

Each algorithm implements a common interface that includes methods like:
- `train(trainer)`: The main training method called by the Trainer
- `train_once(episodes)`: Performs a single update step using collected episodes
- Policy handling methods for updating policy parameters

The framework-specific implementations (TensorFlow, PyTorch, NumPy) provide optimized versions that leverage the specific capabilities of each framework.

Sources: [README.md:61-89](), [docs/user/algo_trpo.md:1-51](), [docs/user/algo_ppo.md:1-61](), [docs/user/algo_sac.md:1-65](), [docs/user/algo_td3.md:1-95]()

### Samplers

Samplers are responsible for collecting experiences from environments. They coordinate workers that interact with environments and collect the resulting transitions into standardized data structures like `EpisodeBatch`.

```mermaid
graph TD
    subgraph "Sampler System"
        Sampler["Sampler (base class)"]
        LocalSampler["LocalSampler"]
        RaySampler["RaySampler"]
        Worker["Worker (base class)"]
        DefaultWorker["DefaultWorker"]
        VectorWorker["VectorWorker"]
    end
    
    Sampler --> LocalSampler
    Sampler --> RaySampler
    Worker --> DefaultWorker
    Worker --> VectorWorker
    
    subgraph "Sampling Workflow"
        ObtainSamples["obtain_samples()"]
        Rollout["rollout()"]
        Step["step()"]
        GetAction["get_action()"]
    end
    
    Sampler -->|"provides"| ObtainSamples
    Worker -->|"provides"| Rollout
    Worker -->|"calls"| Step
    Worker -->|"calls"| GetAction
    
    subgraph "Components Used"
        Policy["Policy"]
        Environment["Environment"]
        EpisodeBatch["EpisodeBatch"]
    end
    
    LocalSampler -->|"creates"| Worker
    RaySampler -->|"creates remote"| Worker
    Worker -->|"uses"| Policy
    Worker -->|"interacts with"| Environment
    Worker -->|"produces"| EpisodeBatch
    ObtainSamples -->|"returns"| EpisodeBatch
    GetAction -->|"calls"| Policy
    Step -->|"calls"| Environment
```

Key aspects of the Sampler system:
1. Samplers coordinate workers to collect experiences
2. Workers interact with environments using policies
3. The `LocalSampler` runs workers in the local process
4. The `RaySampler` distributes workers across multiple processes using Ray
5. The collected experiences are organized into standardized data structures like `EpisodeBatch`

Sources: [README.md:13-26]()

### Data Structures

Garage uses several core data structures to represent and manage reinforcement learning experiences:

```mermaid
graph TD
    subgraph "Core Data Structures"
        TimeStep["TimeStep\n(Single transition)"]
        TimeStepBatch["TimeStepBatch\n(Batch of transitions)"]
        Episode["Episode\n(Sequence of transitions)"]
        EpisodeBatch["EpisodeBatch\n(Batch of episodes)"]
        ReplayBuffer["ReplayBuffer\n(Store experiences)"]
        PathBuffer["PathBuffer\n(Store trajectories)"]
    end
    
    TimeStep -->|"batched into"| TimeStepBatch
    TimeStep -->|"sequenced into"| Episode
    Episode -->|"batched into"| EpisodeBatch
    ReplayBuffer -->|"stores"| TimeStepBatch
    PathBuffer -->|"stores"| Episode
    
    subgraph "Structure Fields"
        Observation["observation"]
        Action["action"]
        Reward["reward"]
        Next_Observation["next_observation"]
        Terminal["terminal"]
        EnvInfo["env_info"]
        AgentInfo["agent_info"]
    end
    
    TimeStep -->|"contains"| Observation
    TimeStep -->|"contains"| Action
    TimeStep -->|"contains"| Reward
    TimeStep -->|"contains"| Next_Observation
    TimeStep -->|"contains"| Terminal
    TimeStep -->|"contains"| EnvInfo
    TimeStep -->|"contains"| AgentInfo
```

These data structures provide a standardized way to represent and manipulate reinforcement learning experiences throughout the framework:
- `TimeStep`: Represents a single transition (observation, action, reward, next observation, terminal)
- `TimeStepBatch`: A batch of transitions
- `Episode`: A sequence of transitions representing a complete episode
- `EpisodeBatch`: A batch of episodes, often collected from multiple environments
- `ReplayBuffer`: Stores experiences for off-policy learning algorithms
- `PathBuffer`: A specialized replay buffer for storing trajectories

Sources: [README.md:13-26]()

## Framework Implementations

Garage provides implementations of its components across multiple frameworks to support different research needs and preferences.

```mermaid
graph TD
    subgraph "Framework Organization"
        garage["garage (core)"]
        garage_tf["garage.tf\n(TensorFlow)"]
        garage_torch["garage.torch\n(PyTorch)"]
        garage_np["garage.np\n(NumPy)"]
    end
    
    garage -->|"extends with"| garage_tf
    garage -->|"extends with"| garage_torch
    garage -->|"extends with"| garage_np
    
    subgraph "Components Per Framework"
        Algos_TF["TF Algorithms\n(TRPO, PPO, DDPG, etc.)"]
        Policies_TF["TF Policies\n(Gaussian, Categorical, etc.)"]
        QFunctions_TF["TF Q-Functions"]
        
        Algos_Torch["PyTorch Algorithms\n(TRPO, PPO, SAC, etc.)"]
        Policies_Torch["PyTorch Policies"]
        QFunctions_Torch["PyTorch Q-Functions"]
        
        Algos_NP["NumPy Algorithms\n(CEM, CMA-ES)"]
        Policies_NP["NumPy Policies"]
    end
    
    garage_tf --> Algos_TF
    garage_tf --> Policies_TF
    garage_tf --> QFunctions_TF
    
    garage_torch --> Algos_Torch
    garage_torch --> Policies_Torch
    garage_torch --> QFunctions_Torch
    
    garage_np --> Algos_NP
    garage_np --> Policies_NP
```

Each framework implementation provides:
1. Algorithm implementations optimized for that framework
2. Policy implementations (neural network models)
3. Value function and Q-function implementations
4. Framework-specific utilities and helpers

Many algorithms are implemented across multiple frameworks, allowing users to choose the framework that best fits their needs or to compare implementations between frameworks.

Sources: [README.md:90-108]()

## Experiment Workflow

The following diagram illustrates the typical workflow of an experiment in garage, showing how the different components interact during the training process:

```mermaid
sequenceDiagram
    participant User as User Script
    participant Exp as Experiment System
    participant Trainer as Trainer
    participant Algo as Algorithm
    participant Sampler as Sampler
    participant Worker as Worker
    participant Env as Environment
    
    User->>Exp: @wrap_experiment
    Exp->>Exp: Setup ExperimentContext
    Exp->>Trainer: Create Trainer
    User->>Trainer: setup(algo, env)
    User->>Trainer: train(n_epochs, batch_size)
    
    loop For each epoch
        Trainer->>Trainer: step_epochs()
        Trainer->>Sampler: obtain_episodes(batch_size)
        Sampler->>Worker: rollout()
        Worker->>Env: step(action)
        Env-->>Worker: observation, reward, done, info
        Worker-->>Sampler: Episode
        Sampler-->>Trainer: EpisodeBatch
        Trainer->>Algo: train_once(episodes)
        Algo->>Algo: Update policy and value functions
        Trainer->>Trainer: Log metrics
        Trainer->>Trainer: Save snapshot (periodic)
    end
    
    Trainer-->>User: Training complete
```

A typical experiment in garage follows these steps:
1. User defines an experiment function decorated with `@wrap_experiment`
2. The experiment function sets up the algorithm and environment
3. The trainer is configured and training is started
4. During each epoch, the trainer:
   - Collects experiences using the sampler
   - Passes experiences to the algorithm for updating
   - Logs metrics and saves snapshots
5. After training completes, the final model and metrics are available for evaluation

Sources: [src/garage/trainer.py:355-399](), [src/garage/experiment/experiment.py:317-373]()

## Code Example

Here's a simplified example of how these components work together in a garage experiment:

```python
import garage
from garage.experiment import wrap_experiment
from garage.sampler import RaySampler
from garage.torch.algos import PPO
from garage.torch.policies import GaussianMLPPolicy
from garage.torch.value_functions import GaussianMLPValueFunction
import gym

@wrap_experiment
def ppo_experiment(ctxt=None):
    # Create environment
    env = gym.make('Pendulum-v1')
    
    # Create policy and value function
    policy = GaussianMLPPolicy(env.observation_space, env.action_space, hidden_sizes=[64, 64])
    value_function = GaussianMLPValueFunction(env.observation_space, hidden_sizes=[64, 64])
    
    # Create sampler
    sampler = RaySampler(agents=policy, 
                         envs=env,
                         max_episode_length=env.spec.max_episode_length)
    
    # Create algorithm
    algo = PPO(env_spec=env.spec,
               policy=policy,
               value_function=value_function,
               sampler=sampler,
               discount=0.99,
               gae_lambda=0.95,
               lr_clip_range=0.2)
    
    # Create trainer
    trainer = garage.Trainer(ctxt)
    trainer.setup(algo, env)
    trainer.train(n_epochs=100, batch_size=4000)

# Run the experiment
ppo_experiment()
```

This example demonstrates how the components fit together:
1. The experiment is wrapped with `@wrap_experiment` to set up logging and snapshotting
2. The environment, policy, and value function are created
3. A sampler is created to collect experiences
4. The algorithm is initialized with the policy, value function, and sampler
5. The trainer is set up with the algorithm and environment
6. Training is started, and the trainer manages the training loop

Sources: [docs/user/algo_ppo.md:32-48]()

## Conclusion

The core architecture of garage provides a flexible and modular framework for reinforcement learning research. By separating concerns like experiment management, training, sampling, and algorithm implementation, garage enables researchers to focus on the components they want to modify while reusing the rest.

The framework's support for multiple implementations (TensorFlow, PyTorch, NumPy) allows users to choose the tools that best fit their needs, and the standardized interfaces make it easy to compare different algorithms and approaches.

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user/logging_plotting.md](docs/user/logging_plotting.md)
- [src/garage/__init__.py](src/garage/__init__.py)
- [src/garage/_dtypes.py](src/garage/_dtypes.py)
- [src/garage/_functions.py](src/garage/_functions.py)
- [src/garage/envs/point_env.py](src/garage/envs/point_env.py)
- [src/garage/np/policies/fixed_policy.py](src/garage/np/policies/fixed_policy.py)
- [src/garage/replay_buffer/path_buffer.py](src/garage/replay_buffer/path_buffer.py)
- [src/garage/sampler/_dtypes.py](src/garage/sampler/_dtypes.py)
- [src/garage/sampler/default_worker.py](src/garage/sampler/default_worker.py)
- [src/garage/sampler/fragment_worker.py](src/garage/sampler/fragment_worker.py)
- [src/garage/sampler/vec_worker.py](src/garage/sampler/vec_worker.py)
- [src/garage/tf/algos/te.py](src/garage/tf/algos/te.py)
- [tests/garage/replay_buffer/test_path_buffer.py](tests/garage/replay_buffer/test_path_buffer.py)
- [tests/garage/sampler/test_fragment_worker.py](tests/garage/sampler/test_fragment_worker.py)
- [tests/garage/test_dtypes.py](tests/garage/test_dtypes.py)
- [tests/garage/test_functions.py](tests/garage/test_functions.py)

</details>



This page documents the core data structures in the Garage reinforcement learning framework. These data structures are essential for representing and manipulating the flow of information between environments, agents, and algorithms during reinforcement learning processes.

## Core Data Structures Overview

The Garage framework uses several fundamental data structures to represent different aspects of the reinforcement learning process:

```mermaid
graph TD
    subgraph "Core Data Types"
        StepType["StepType"] -->|status of| TimeStep["TimeStep"]
        TimeStep -->|batched into| TimeStepBatch["TimeStepBatch"]
        TimeStepBatch -->|extended by| EpisodeBatch["EpisodeBatch"]
    end
    
    subgraph "Supporting Structures"
        TimeStep -->|collected into| InProgressEpisode["InProgressEpisode"]
        InProgressEpisode -->|converted to| EpisodeBatch
        EpisodeBatch -->|stored in| PathBuffer["PathBuffer"]
    end
    
    subgraph "Usage"
        TimeStepBatch -->|off-policy algorithms| Algorithm["RL Algorithm"]
        EpisodeBatch -->|on-policy algorithms| Algorithm
        PathBuffer -->|experience replay| Algorithm
    end
```

Sources: [src/garage/_dtypes.py:1-14](), [src/garage/__init__.py:1-34]()

## StepType Enum

The `StepType` enum represents the status of a time step within an episode sequence, which is crucial for correctly handling episode boundaries in reinforcement learning algorithms.

```mermaid
classDiagram
    class StepType {
        <<enum>>
        FIRST = 0
        MID = 1
        TERMINAL = 2
        TIMEOUT = 3
        +get_step_type(step_cnt, max_episode_length, done)
    }
```

The enum has four possible values:

- `FIRST (0)`: Denotes the first step in an episode
- `MID (1)`: Denotes any step in the middle of an episode (not the first or last)
- `TERMINAL (2)`: Denotes the last step in an episode that terminates successfully
- `TIMEOUT (3)`: Denotes the last step in an episode truncated by time limit

For example, in an episode with max_episode_length = 5:
- A successful sequence terminating at step 4: FIRST, MID, MID, TERMINAL
- A sequence truncated by time limit: FIRST, MID, MID, MID, TIMEOUT

The `get_step_type` class method determines the appropriate step type based on the current step count, maximum episode length, and done signal from the environment.

Sources: [src/garage/_dtypes.py:15-68](), [tests/garage/test_dtypes.py:290-318]()

## TimeStep

The `TimeStep` class represents a single transition in an environment, corresponding to a SARS (State-Action-Reward-State) tuple. It captures all information for one agent-environment interaction.

```mermaid
classDiagram
    class TimeStep {
        <<dataclass>>
        +env_spec: EnvSpec
        +episode_info: Dict[str, np.ndarray]
        +observation: np.ndarray
        +action: np.ndarray
        +reward: float
        +next_observation: np.ndarray
        +env_info: Dict[str, np.ndarray]
        +agent_info: Dict[str, np.ndarray]
        +step_type: StepType
        +first: bool
        +mid: bool
        +terminal: bool
        +timeout: bool
        +last: bool
        +from_env_step()
    }
```

Key features of `TimeStep`:
- Implemented as a frozen dataclass (immutable)
- Contains both the observation before an action (`observation`) and after an action (`next_observation`)
- Contains agent information (`agent_info`) and environment information (`env_info`)
- Has properties to easily check the status of a step (first, mid, terminal, timeout, last)
- Can be created from an `EnvStep` using the `from_env_step` class method

Sources: [src/garage/_dtypes.py:71-181](), [tests/garage/test_dtypes.py:360-425]()

## TimeStepBatch

The `TimeStepBatch` class represents a batch of time steps, primarily used for off-policy algorithms, imitation learning, and batch reinforcement learning.

```mermaid
classDiagram
    class TimeStepBatch {
        <<dataclass>>
        +env_spec: EnvSpec
        +episode_infos: Dict[str, np.ndarray]
        +observations: np.ndarray
        +actions: np.ndarray
        +rewards: np.ndarray
        +next_observations: np.ndarray
        +env_infos: Dict[str, np.ndarray]
        +agent_infos: Dict[str, np.ndarray]
        +step_types: np.ndarray
        +terminals: np.ndarray
        +concatenate(*batches)
        +split()
        +to_time_step_list()
        +from_time_step_list()
    }
```

Key features of `TimeStepBatch`:
- Contains numpy arrays instead of single values
- Provides utility methods for batch manipulation:
  - `concatenate`: Combines multiple batches
  - `split`: Splits a batch into individual time steps
  - `to_time_step_list`: Converts to a list of dictionaries
  - `from_time_step_list`: Creates a batch from a list of time step dictionaries
- Has a `terminals` property for easy access to termination information

Sources: [src/garage/_dtypes.py:184-451](), [tests/garage/test_dtypes.py:429-795]()

## EpisodeBatch

The `EpisodeBatch` class extends `TimeStepBatch` and represents a batch of complete episodes, used primarily for on-policy algorithms.

```mermaid
classDiagram
    TimeStepBatch <|-- EpisodeBatch
    class EpisodeBatch {
        +episode_infos_by_episode: Dict[str, np.ndarray]
        +last_observations: np.ndarray
        +lengths: np.ndarray
        +next_observations: np.ndarray
        +episode_infos: Dict[str, np.ndarray]
        +padded_observations: np.ndarray
        +padded_actions: np.ndarray
        +padded_rewards: np.ndarray
        +valids: np.ndarray
        +padded_agent_infos: Dict[str, np.ndarray]
        +actions_list: List[np.ndarray]
        +observations_list: List[np.ndarray]
        +concatenate(*batches)
        +split()
        +to_list()
        +from_list()
    }
```

Key features of `EpisodeBatch`:
- Inherits all attributes and methods from `TimeStepBatch`
- Adds episode-specific functionality:
  - `last_observations`: Final observations for each episode
  - `lengths`: Lengths of each episode
  - Episode padding methods for fixed-length batch processing (`padded_observations`, `padded_actions`, etc.)
  - `actions_list` and `observations_list` for easy access to actions and observations by episode
- Methods tailored for episode-based data:
  - `to_list`: Converts to a list of episode dictionaries
  - `from_list`: Creates a batch from a list of episode dictionaries

Sources: [src/garage/_dtypes.py:454-838](), [tests/garage/test_dtypes.py:66-288]()

## Data Flow in the Garage Framework

The following diagram illustrates how data flows through these structures during the reinforcement learning process:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Worker as Worker
    participant Agent as Policy
    participant Sampler as Sampler
    participant Buffer as Replay Buffer
    participant Algo as RL Algorithm
    
    Env->>Worker: observation from reset()
    Worker->>Agent: get_action(observation)
    Agent->>Worker: action, agent_info
    Worker->>Env: step(action)
    Env->>Worker: EnvStep(next_observation, reward, step_type, etc.)
    Worker->>Worker: Create TimeStep
    Worker->>Worker: Collect TimeSteps into episodes
    Worker->>Sampler: Return completed EpisodeBatch
    
    alt Off-policy algorithm
        Sampler->>Buffer: Store experience
        Algo->>Buffer: Request samples
        Buffer->>Algo: TimeStepBatch
    else On-policy algorithm
        Sampler->>Algo: EpisodeBatch
    end
    
    Algo->>Agent: Update policy
```

Sources: [src/garage/_functions.py:67-144](), [src/garage/sampler/default_worker.py:1-191](), [src/garage/sampler/vec_worker.py:1-224]()

## PathBuffer (Replay Buffer)

The `PathBuffer` class implements a replay buffer that efficiently stores and samples complete episodes or transitions, primarily used for off-policy algorithms.

```mermaid
classDiagram
    class PathBuffer {
        -_capacity: int
        -_env_spec: EnvSpec
        -_transitions_stored: int
        -_first_idx_of_next_path: int
        -_path_segments: collections.deque
        -_buffer: dict
        +add_episode_batch(episodes)
        +add_path(path)
        +sample_path()
        +sample_transitions(batch_size)
        +sample_timesteps(batch_size)
        +clear()
        +n_transitions_stored: int
    }
```

Key features of `PathBuffer`:
- Efficiently stores complete episodes in a fixed-size buffer
- Handles circular buffer management with wraparound semantics
- Provides methods to:
  - Add episodes (`add_episode_batch`) or individual paths (`add_path`)
  - Sample complete paths (`sample_path`) or individual transitions (`sample_transitions`)
  - Sample transitions as a `TimeStepBatch` (`sample_timesteps`)
- Intelligently manages the buffer to maximize memory utilization

Sources: [src/garage/replay_buffer/path_buffer.py:1-258](), [tests/garage/replay_buffer/test_path_buffer.py:1-125]()

## InProgressEpisode

The `InProgressEpisode` class represents an episode currently being collected by a worker, before it's converted to an `EpisodeBatch`.

```mermaid
classDiagram
    class InProgressEpisode {
        +env: Environment
        +episode_info: dict
        +observations: list
        +actions: list
        +rewards: list
        +step_types: list
        +agent_infos: dict
        +env_infos: dict
        +step(action, agent_info)
        +to_batch()
        +last_obs: np.ndarray
    }
```

Key features of `InProgressEpisode`:
- Lightweight, using lists instead of numpy arrays for faster append operations
- Maintains the current state of an episode being collected
- Provides a `step` method to record a single environment step
- Converts to an `EpisodeBatch` when completed using `to_batch()`
- Provides access to the last observation through the `last_obs` property

Sources: [src/garage/sampler/_dtypes.py:1-109](), [src/garage/sampler/fragment_worker.py:1-157]()

## Data Structure Relationships

The following table summarizes the key data structures and their primary uses:

| Data Structure | Primary Use | Algorithm Type | Implementation |
|----------------|-------------|---------------|----------------|
| `StepType` | Representing step status | All | Enum |
| `TimeStep` | Single agent-environment interaction | All | Frozen dataclass |
| `TimeStepBatch` | Batch of transitions | Off-policy | Frozen dataclass |
| `EpisodeBatch` | Batch of complete episodes | On-policy | Frozen dataclass extending TimeStepBatch |
| `InProgressEpisode` | Episode being collected | Sampling | Class |
| `PathBuffer` | Storing experience for replay | Off-policy | Class |

Sources: [src/garage/_dtypes.py:1-1574](), [src/garage/replay_buffer/path_buffer.py:1-258](), [src/garage/sampler/_dtypes.py:1-109]()

## Usage Examples

Most users won't directly interact with these data structures, as they're primarily used internally by the Garage framework. However, when implementing custom algorithms or evaluating policies, you may encounter them:

```python
# Evaluating a policy (returns an EpisodeBatch)
episodes = obtain_evaluation_episodes(policy, env, max_episode_length=1000)

# Logging performance (takes an EpisodeBatch)
log_performance(epoch, episodes, discount)
```

Sources: [src/garage/_functions.py:143-275](), [tests/garage/test_functions.py:49-199]()

## Data Structure in Environment Implementations

When implementing custom environments for Garage, you'll need to use `EnvStep` and `StepType` properly:

```python
def step(self, action):
    # Environment logic...
    
    # Determine step type
    step_type = StepType.get_step_type(
        step_cnt=self._step_cnt,
        max_episode_length=self._max_episode_length,
        done=done)
    
    return EnvStep(
        env_spec=self.spec,
        action=action,
        reward=reward,
        observation=obs,
        env_info=env_info,
        step_type=step_type)
```

Sources: [src/garage/envs/point_env.py:100-162]()

---

# Page: Experiment System

# Experiment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/garage](scripts/garage)
- [src/garage/experiment/experiment.py](src/garage/experiment/experiment.py)
- [src/garage/np/algos/__init__.py](src/garage/np/algos/__init__.py)
- [src/garage/trainer.py](src/garage/trainer.py)
- [tests/fixtures/algos/dummy_algo.py](tests/fixtures/algos/dummy_algo.py)
- [tests/fixtures/envs/dummy/dummy_multitask_box_env.py](tests/fixtures/envs/dummy/dummy_multitask_box_env.py)
- [tests/garage/experiment/test_experiment.py](tests/garage/experiment/test_experiment.py)
- [tests/garage/experiment/test_task_sampler.py](tests/garage/experiment/test_task_sampler.py)
- [tests/integration_tests/test_sigint.py](tests/integration_tests/test_sigint.py)

</details>



The Experiment System in Garage provides a structured way to define, run, track, and resume reinforcement learning experiments. It handles experiment organization, logging, snapshotting, and reproducibility. This document explains how to use the experiment system, understand its internal components, and work with its lifecycle.

For information about the Trainer that uses this system to manage training loops, see [Trainer](#2.3).

## Purpose and Core Components

The Experiment System's primary purpose is to make the research workflow easier by:

1. Organizing experiment files in a consistent directory structure
2. Logging experiment progress and metadata
3. Capturing code snapshots for reproducibility
4. Providing mechanisms to resume experiments
5. Managing TensorBoard output

```mermaid
graph TD
    subgraph "Experiment System"
        WrapExperiment["@wrap_experiment"] --> |creates| ExpTemplate["ExperimentTemplate"]
        ExpTemplate --> |creates on call| ExpContext["ExperimentContext"]
        ExpTemplate --> |saves| Metadata["Experiment Metadata"]
        ExpTemplate --> |provides context to| UserFunc["User's Experiment Function"]
        ExpContext --> |provides to| UserFunc
        UserFunc --> |typically creates| Trainer
        Trainer --> |uses| Snapshotter
    end

    subgraph "Outputs"
        ExpTemplate --> |creates| LogDir["Log Directory"]
        LogDir --> ProgressCSV["progress.csv"]
        LogDir --> DebugLog["debug.log"]
        LogDir --> VariantJSON["variant.json"]
        LogDir --> MetadataJSON["metadata.json"]
        LogDir --> TensorBoard["TensorBoard Files"]
        LogDir --> GitArchive["launch_archive.tar.xz"]
        LogDir --> Snapshots["Experiment Snapshots"]
    end
```

Sources: [src/garage/experiment/experiment.py:1-375](), [src/garage/trainer.py:1-116]()

## The wrap_experiment Decorator

The `wrap_experiment` decorator is the primary entry point for defining experiments in Garage. It transforms a function into an experiment template that handles directory creation, logging, and snapshots.

### Basic Usage

```python
from garage import wrap_experiment

@wrap_experiment
def my_experiment(ctxt, seed, learning_rate=0.5):
    # ctxt.snapshot_dir contains the experiment directory
    # Create trainer, algorithm, etc.
    # Run experiment
```

When called, `my_experiment(seed=1)` will:
1. Create a unique experiment directory
2. Set up logging to that directory
3. Call your function with an ExperimentContext instance
4. Capture metadata for reproducibility

### Configuration Options

The `wrap_experiment` decorator accepts several optional parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `log_dir` | str | The full log directory path. Computed from `name` if omitted. |
| `name` | str | Name of the experiment. Defaults to the function name. |
| `prefix` | str | Directory under data/local for experiment data. Default: "experiment" |
| `snapshot_mode` | str | "all", "last", "gap", or "none". Determines which iterations to save. |
| `snapshot_gap` | int | How many iterations between snapshots when mode is "gap". |
| `archive_launch_repo` | bool | Whether to save an archive of the git repo. |
| `name_parameters` | str | Parameters to include in experiment name: "all", "passed", or None. |
| `use_existing_dir` | bool | If true, reuse an existing directory. |
| `x_axis` | str | Key for the x-axis in plots. Default: "TotalEnvSteps" |

```python
@wrap_experiment(
    snapshot_mode='all',
    snapshot_gap=1,
    archive_launch_repo=True,
    name_parameters='passed'
)
def my_experiment(ctxt, seed, learning_rate=0.5):
    # Experiment code
```

Sources: [src/garage/experiment/experiment.py:376-448]()

## How wrap_experiment Works

The `wrap_experiment` decorator creates an `ExperimentTemplate` instance that captures the experiment configuration and the original function.

```mermaid
sequenceDiagram
    participant User as User Code
    participant WrapExp as wrap_experiment
    participant ExpTemplate as ExperimentTemplate
    participant ExpContext as ExperimentContext
    participant Logger as Dowel Logger
    participant Files as File System

    User->>WrapExp: @wrap_experiment<br>def my_experiment(ctxt, ...)
    WrapExp->>ExpTemplate: Create ExperimentTemplate
    User->>ExpTemplate: my_experiment(seed=1)
    ExpTemplate->>Files: Create log directory
    ExpTemplate->>Files: Save variant.json with experiment params
    ExpTemplate->>Files: Save metadata.json and code archive
    ExpTemplate->>Logger: Set up loggers (text, csv, tensorboard)
    ExpTemplate->>ExpContext: Create ExperimentContext
    ExpTemplate->>User: Call original function with context
    User->>Logger: Log metrics during experiment
```

Sources: [src/garage/experiment/experiment.py:123-173](), [src/garage/experiment/experiment.py:339-373]()

### Experiment Directory Structure

When an experiment is run, the following directory structure is created:

```
data/local/<prefix>/<name>/
├── debug.log           # Text logs
├── progress.csv        # Tabular data for metrics 
├── variant.json        # Experiment parameters
├── metadata.json       # Git info and other metadata
├── launch_archive.tar.xz  # Archive of the git repo
└── snapshots/          # Snapshots for resuming experiments
```

The experiment name can optionally include parameter values by setting `name_parameters`:

```python
# With name_parameters='passed'
my_experiment(seed=1, learning_rate=0.1)
# Creates directory: data/local/experiment/my_experiment_seed=1_learning_rate=0.1/
```

Sources: [src/garage/experiment/experiment.py:284-314](), [src/garage/experiment/experiment.py:451-470]()

## Experiment Context

The `ExperimentContext` is passed as the first argument to your experiment function. It provides the following properties:

| Property | Description |
|----------|-------------|
| `snapshot_dir` | The full directory path for experiment output |
| `snapshot_mode` | The snapshot mode for this experiment |
| `snapshot_gap` | The gap between snapshots (if mode is "gap") |

Example usage within an experiment:

```python
@wrap_experiment
def my_experiment(ctxt):
    # Set up environment and algorithm
    algo = MyAlgo(...)
    env = MyEnv(...)
    
    # Create trainer with context for snapshotting
    trainer = Trainer(snapshot_config=ctxt)
    trainer.setup(algo, env)
    trainer.train(n_epochs=100)
```

Sources: [src/garage/experiment/experiment.py:98-121]()

## Reproducibility Features

The experiment system includes several features to ensure reproducibility:

1. **Seed handling**: Random seeds are captured and can be restored.
2. **Parameter logging**: All experiment parameters are saved in variant.json.
3. **Git information**: The git commit hash is saved in metadata.json.
4. **Code archiving**: An archive of the experiment's code can be saved.

```mermaid
graph TD
    subgraph "Reproducibility Features"
        Seeds["Random Seeds"] --> RepExp["Reproducible Experiment"]
        Params["Parameter Logging"] --> RepExp
        Git["Git Commit Info"] --> RepExp
        Code["Code Archive"] --> RepExp
        
        Seeds --> |"stored in"| VariantJSON["variant.json"]
        Params --> |"stored in"| VariantJSON
        Git --> |"stored in"| MetadataJSON["metadata.json"]
        Code --> |"stored as"| Archive["launch_archive.tar.xz"]
    end
```

Sources: [src/garage/experiment/experiment.py:451-525](), [src/garage/experiment/experiment.py:528-559]()

## Snapshots and Resuming Experiments

The experiment system integrates with the Snapshotter to save and load experiment states. This allows experiments to be resumed either programmatically or from the command line.

### Programmatic Resuming

```python
@wrap_experiment
def resume_experiment(ctxt):
    trainer = Trainer(snapshot_config=ctxt)
    trainer.restore(from_dir='path/to/experiment')
    trainer.resume()  # Continue with original parameters
    # Or modify parameters
    trainer.resume(n_epochs=20, batch_size=5000)
```

### Command-Line Resuming

```bash
# Resume from the last snapshot
garage resume path/to/experiment

# Resume from a specific epoch
garage resume path/to/experiment --from_epoch=10
```

Sources: [src/garage/trainer.py:257-287](), [src/garage/trainer.py:451-494](), [scripts/garage:32-44]()

## Integration with Trainer

Experiments typically use the `Trainer` class to manage the training process. The ExperimentContext is passed to the Trainer as a snapshot_config:

```mermaid
sequenceDiagram
    participant User as User Code
    participant ExpContext as ExperimentContext
    participant Trainer as Trainer
    participant Algorithm as Algorithm
    participant Snapshotter as Snapshotter

    User->>ExpContext: Get context from wrap_experiment
    User->>Trainer: Create Trainer(snapshot_config=ctxt)
    Trainer->>Snapshotter: Create Snapshotter
    User->>Trainer: setup(algo, env)
    User->>Trainer: train(n_epochs=100)
    loop For each epoch
        Trainer->>Algorithm: train_once()
        Trainer->>Snapshotter: save_itr_params()
    end
```

The `Trainer` class uses the `ExperimentContext` to:
1. Set up the Snapshotter with the correct snapshot directory and parameters
2. Save experiment snapshots at the specified intervals
3. Properly resume training from snapshots

Sources: [src/garage/trainer.py:60-116](), [src/garage/trainer.py:257-287]()

## Using the Experiment System

### Complete Example

```python
from garage import wrap_experiment
from garage.trainer import Trainer
from garage.envs import GymEnv
from garage.np.algos import TRPO
from garage.np.policies import GaussianMLPPolicy

@wrap_experiment(snapshot_mode='all', snapshot_gap=1)
def my_trpo_experiment(ctxt=None, seed=1):
    # Create environment
    env = GymEnv('HalfCheetah-v3')
    
    # Create policy
    policy = GaussianMLPPolicy(
        env_spec=env.spec,
        hidden_sizes=(32, 32),
    )
    
    # Create algorithm
    algo = TRPO(
        env=env,
        policy=policy,
        discount=0.99,
        max_kl_step=0.01,
    )
    
    # Create trainer
    trainer = Trainer(snapshot_config=ctxt)
    trainer.setup(algo, env)
    
    # Start training
    trainer.train(n_epochs=100, batch_size=4000)

# Run the experiment
my_trpo_experiment(seed=42)
```

### Advanced Use Cases

#### Dynamic Configuration

You can modify wrap_experiment parameters dynamically by passing a dictionary as the first argument:

```python
@wrap_experiment
def dynamic_experiment(ctxt=None, seed=1):
    # Experiment code
    
# Pass dynamic configuration
dynamic_experiment(dict(snapshot_mode='last', prefix='custom_prefix'), seed=42)
```

#### Using Existing Directories

For hyperparameter search or continuing experiments in the same directory:

```python
@wrap_experiment
def continued_experiment(ctxt=None, seed=1):
    # Experiment code

# First run creates the directory
continued_experiment()

# Second run reuses the directory
continued_experiment(dict(use_existing_dir=True))
```

Sources: [src/garage/experiment/experiment.py:242-282](), [tests/garage/experiment/test_experiment.py:456-487]()

## Common Pitfalls and Solutions

| Issue | Solution |
|-------|----------|
| Missing experiment logs | Check if the correct `log_dir` was specified |
| Snapshots not being saved | Verify `snapshot_mode` is not set to "none" |
| Cannot resume experiment | Ensure snapshots were saved during training |
| Experiment names colliding | Use `name_parameters` to distinguish between runs |
| Large repo causing slow archiving | Set `archive_launch_repo=False` for large repos |

Sources: [src/garage/experiment/experiment.py:550-559](), [tests/garage/experiment/test_experiment.py:153-193]()

---

# Page: Trainer

# Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/user/custom_worker.md](docs/user/custom_worker.md)
- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/implement_algo.md](docs/user/implement_algo.md)
- [docs/user/implement_env.md](docs/user/implement_env.md)
- [docs/user/implement_env.rst](docs/user/implement_env.rst)
- [docs/user/implement_worker.md](docs/user/implement_worker.md)
- [docs/user/installation.rst](docs/user/installation.rst)
- [docs/user/setting_up_your_development_environment.md](docs/user/setting_up_your_development_environment.md)
- [docs/user/testing.md](docs/user/testing.md)
- [docs/user/training_a_policy.md](docs/user/training_a_policy.md)
- [readthedocs.yml](readthedocs.yml)
- [scripts/garage](scripts/garage)
- [src/garage/experiment/experiment.py](src/garage/experiment/experiment.py)
- [src/garage/trainer.py](src/garage/trainer.py)
- [tests/fixtures/envs/dummy/dummy_multitask_box_env.py](tests/fixtures/envs/dummy/dummy_multitask_box_env.py)
- [tests/garage/experiment/test_experiment.py](tests/garage/experiment/test_experiment.py)
- [tests/garage/experiment/test_task_sampler.py](tests/garage/experiment/test_task_sampler.py)
- [tests/integration_tests/test_sigint.py](tests/integration_tests/test_sigint.py)

</details>



The Trainer is a core component of the Garage reinforcement learning framework that orchestrates the training process. It manages the lifecycle of experiments, coordinates interactions between algorithms and environments, and provides utilities for tracking metrics, logging, and saving snapshots for experiment resumption.

For information about specific experiment setup and decorators, see [Experiment System](#2.2).

## Purpose and Core Functionality

The Trainer acts as the central coordinator for reinforcement learning experiments in Garage. Its primary responsibilities include:

1. Setting up algorithms and environments
2. Managing the training loop and epoch iterations
3. Collecting samples from environments using samplers
4. Tracking metrics and logging experiment progress
5. Handling experiment snapshots for saving and resuming training

```mermaid
graph TD
    subgraph "Trainer Responsibilities"
        Setup["Setup Algorithms & Environments"]
        TrainLoop["Manage Training Loop"]
        Sampling["Coordinate Sampling"]
        Logging["Track Metrics & Logging"]
        Snapshots["Handle Experiment Snapshots"]
    end
    
    Setup --> TrainLoop
    TrainLoop --> Sampling
    TrainLoop --> Logging
    TrainLoop --> Snapshots
```

Sources: [src/garage/trainer.py:60-530]()

## Trainer Architecture

The Trainer class sits at the center of the training process, connecting algorithms, environments, samplers, and policies. It provides an abstraction layer that allows these components to interact without tight coupling.

```mermaid
graph TD
    subgraph "Core Training Loop"
        Trainer["Trainer/TFTrainer"]
        Algorithm["RLAlgorithm"]
        Env["Environment"]
        Sampler["Sampler"]
        Policy["Policy"]
    end
    
    Trainer --> |"setup(algo, env)"| Algorithm
    Trainer --> |"setup(algo, env)"| Env
    Trainer --> |"obtain_samples()"| Sampler
    Sampler --> |"rollout()"| Env
    Sampler --> |"get_action()"| Policy
    Algorithm --> |"train_once(samples)"| Policy
    Trainer --> |"train(n_epochs)"| Algorithm
```

Sources: [src/garage/trainer.py:131-146](), [src/garage/trainer.py:355-397]()

## Class Structure

The Garage framework provides two main trainer implementations:

1. **Trainer**: The base trainer class that works with non-TensorFlow algorithms
2. **TFTrainer**: A specialized trainer that handles TensorFlow-specific operations

```mermaid
classDiagram
    class Trainer {
        +setup(algo, env)
        +train(n_epochs, batch_size, plot, store_episodes, pause_for_plot)
        +resume(n_epochs, batch_size, plot, store_episodes, pause_for_plot)
        +obtain_samples(itr, batch_size, agent_update, env_update)
        +obtain_episodes(itr, batch_size, agent_update, env_update)
        +save(epoch)
        +restore(from_dir, from_epoch)
        +log_diagnostics(pause_for_plot)
        -_start_worker()
        -_shutdown_worker()
        +step_epochs()
    }
    
    class TFTrainer {
        +__enter__()
        +__exit__(exc_type, exc_val, exc_tb)
        +setup(algo, env)
        +initialize_tf_vars()
        -_start_worker()
    }
    
    class ExperimentStats {
        +total_epoch
        +total_itr
        +total_env_steps
        +last_episode
    }
    
    class TrainArgs {
        +n_epochs
        +batch_size
        +plot
        +store_episodes
        +pause_for_plot
        +start_epoch
    }
    
    Trainer --> ExperimentStats : contains
    Trainer --> TrainArgs : contains
    TFTrainer --|> Trainer : extends
```

Sources: [src/garage/trainer.py:17-34](), [src/garage/trainer.py:36-58](), [src/garage/trainer.py:60-117](), [src/garage/trainer.py:534-666]()

## Training Process

The training process managed by the Trainer follows a specific sequence of operations:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Trainer as "Trainer"
    participant Algo as "Algorithm"
    participant Sampler as "Sampler"
    participant Env as "Environment"
    
    User->>Trainer: setup(algo, env)
    User->>Trainer: train(n_epochs)
    
    activate Trainer
    Trainer->>Trainer: _start_worker()
    
    loop For each epoch
        Trainer->>Trainer: step_epochs()
        activate Algo
        Trainer->>Sampler: obtain_samples(epoch)
        activate Sampler
        Sampler->>Env: Step through environment
        Env-->>Sampler: Return experiences
        Sampler-->>Trainer: Return episodes
        deactivate Sampler
        
        Trainer->>Algo: train_once(episodes)
        Algo->>Algo: Update policy
        
        Trainer->>Trainer: save(epoch)
        Trainer->>Trainer: log_diagnostics()
        deactivate Algo
    end
    
    Trainer->>Trainer: _shutdown_worker()
    Trainer-->>User: Return average return
    deactivate Trainer
```

Sources: [src/garage/trainer.py:355-397](), [src/garage/trainer.py:401-450]()

## Core Methods

### Setup

The `setup` method initializes the trainer with an algorithm and environment:

```python
def setup(self, algo, env):
    """Set up trainer for algorithm and environment.
    
    This method saves algo and env within trainer and creates a sampler.
    
    Args:
        algo: An algorithm instance. If this algo want to use
            samplers, it should have a `_sampler` field.
        env: An environment instance.
    """
```

This method is responsible for setting internal references to the algorithm, environment, and sampler components.

Sources: [src/garage/trainer.py:131-146]()

### Train

The `train` method initiates the training process:

```python
def train(self, n_epochs, batch_size=None, plot=False,
          store_episodes=False, pause_for_plot=False):
    """Start training.
    
    Args:
        n_epochs: Number of epochs.
        batch_size: Number of environment steps in one batch.
        plot: Visualize an episode from the policy after each epoch.
        store_episodes: Save episodes in snapshot.
        pause_for_plot: Pause for plot.
        
    Returns:
        float: The average return in last epoch cycle.
    """
```

This method handles the main training loop, coordinating with the algorithm and managing epoch iterations.

Sources: [src/garage/trainer.py:355-397]()

### Step Epochs

The `step_epochs` method provides a generator that handles epoch iterations:

```python
def step_epochs(self):
    """Step through each epoch.
    
    This function returns a magic generator. When iterated through, this
    generator automatically performs services such as snapshotting and log
    management. It is used inside train() in each algorithm.
    
    Yields:
        int: The next training epoch.
    """
```

This generator is a key component that manages the epoch-by-epoch execution of the training process, including logging and snapshotting operations.

Sources: [src/garage/trainer.py:401-450]()

### Obtain Samples

The `obtain_samples` and `obtain_episodes` methods collect experience from the environment:

```python
def obtain_samples(self, itr, batch_size=None, agent_update=None, env_update=None):
    """Obtain one batch of samples.
    
    Args:
        itr: Index of iteration (epoch).
        batch_size: Number of steps in batch.
        agent_update: Value passed to agent_update_fn before sampling episodes.
        env_update: Value passed to env_update_fn before sampling episodes.
        
    Returns:
        list[dict]: One batch of samples.
    """
```

These methods interface with the sampler to collect experiences from the environment, which are then used for algorithm updates.

Sources: [src/garage/trainer.py:173-256]()

### Save and Restore

The `save` and `restore` methods handle experiment snapshots:

```python
def save(self, epoch):
    """Save snapshot of current batch.
    
    Args:
        epoch: Epoch.
    """
    
def restore(self, from_dir, from_epoch='last'):
    """Restore experiment from snapshot.
    
    Args:
        from_dir: Directory of the pickle file to resume experiment from.
        from_epoch: The epoch to restore from.
            Can be 'first', 'last' or a number.
            
    Returns:
        TrainArgs: Arguments for train().
    """
```

These methods are crucial for experiment reproducibility and resumption, allowing training to be paused and continued later.

Sources: [src/garage/trainer.py:257-287](), [src/garage/trainer.py:289-335]()

## TFTrainer Specifics

The `TFTrainer` extends the base `Trainer` class with TensorFlow-specific functionality:

```python
class TFTrainer(Trainer):
    """This class implements a trainer for TensorFlow algorithms.
    
    A trainer provides a default TensorFlow session using python context.
    This is useful for those experiment components (e.g. policy) that require a
    TensorFlow session during construction.
    """
```

The `TFTrainer` handles TensorFlow sessions and initialization of variables, enabling proper integration with TensorFlow-based algorithms.

Sources: [src/garage/trainer.py:534-666]()

## Common Usage Patterns

### Basic Training Loop

The standard pattern for using the Trainer involves:

1. Setting up the trainer with an algorithm and environment
2. Starting the training process with desired parameters

```python
trainer = Trainer(ctxt)
env = GymEnv('CartPole-v1')
policy = CategoricalMLPPolicy(env.spec)
algo = TRPO(
    env_spec=env.spec,
    policy=policy,
    baseline=baseline,
    sampler=sampler,
    discount=0.99,
    max_kl_step=0.01)
trainer.setup(algo, env)
trainer.train(n_epochs=100, batch_size=4000)
```

Sources: [docs/user/experiments.rst:28-29](), [docs/user/training_a_policy.md:85-90]()

### Resuming Training

The Trainer supports resuming training from a previously saved snapshot:

```python
trainer = Trainer(ctxt)
trainer.restore(resume_from_dir)
trainer.resume(n_epochs=20)
```

This is particularly useful for long-running experiments or when making adjustments to the training process.

Sources: [src/garage/trainer.py:451-494](), [scripts/garage:37-44]()

## Integration with Other Components

The Trainer integrates with several other components of the Garage framework:

1. **Experiment System**: The `wrap_experiment` decorator creates an experiment context that the Trainer uses to manage snapshots and logging.
2. **Samplers**: The Trainer uses samplers to collect experiences from the environment.
3. **Algorithms**: The Trainer coordinates the training of RL algorithms.
4. **Environments**: The Trainer manages interactions with the environment.

```mermaid
graph TD
    subgraph "Garage Framework Components"
        Trainer["Trainer"]
        ExperimentSystem["Experiment System"]
        Snapshotter["Snapshotter"]
        Logger["Logger"]
        Sampler["Sampler"]
        Algo["RL Algorithm"]
        Env["Environment"]
        Policy["Policy"]
    end
    
    ExperimentSystem --> |"Creates context"| Trainer
    Trainer --> |"Uses"| Snapshotter
    Trainer --> |"Uses"| Logger
    Trainer --> |"Coordinates"| Sampler
    Trainer --> |"Trains"| Algo
    Trainer --> |"Interacts with"| Env
    Algo --> |"Updates"| Policy
    Sampler --> |"Collects from"| Env
    Sampler --> |"Uses"| Policy
```

Sources: [src/garage/experiment/experiment.py:97-372](), [src/garage/trainer.py:131-146](), [src/garage/trainer.py:355-397]()

## Error Handling

The Trainer class includes a custom exception `NotSetupError` to handle cases where training methods are called before proper setup:

```python
class NotSetupError(Exception):
    """Raise when an experiment is about to run without setup."""
```

This helps prevent common usage errors and provides clear error messages.

Sources: [src/garage/trainer.py:529-530]()

## Summary

The Trainer is a pivotal component in the Garage framework that orchestrates the reinforcement learning training process. It abstracts away the complexity of coordinating algorithms, environments, samplers, and policies, allowing users to focus on their experiment design rather than implementation details. With features like snapshotting and resumption, it facilitates the development and refinement of reinforcement learning agents.

---

# Page: Samplers

# Samplers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/garage/experiment/meta_evaluator.py](src/garage/experiment/meta_evaluator.py)
- [src/garage/sampler/__init__.py](src/garage/sampler/__init__.py)
- [src/garage/sampler/local_sampler.py](src/garage/sampler/local_sampler.py)
- [src/garage/sampler/multiprocessing_sampler.py](src/garage/sampler/multiprocessing_sampler.py)
- [src/garage/sampler/ray_sampler.py](src/garage/sampler/ray_sampler.py)
- [src/garage/sampler/sampler.py](src/garage/sampler/sampler.py)
- [src/garage/sampler/worker.py](src/garage/sampler/worker.py)
- [src/garage/sampler/worker_factory.py](src/garage/sampler/worker_factory.py)
- [src/garage/tf/samplers/__init__.py](src/garage/tf/samplers/__init__.py)
- [tests/fixtures/sampler/ray_fixtures.py](tests/fixtures/sampler/ray_fixtures.py)
- [tests/garage/experiment/test_meta_evaluator.py](tests/garage/experiment/test_meta_evaluator.py)
- [tests/garage/sampler/test_local_sampler.py](tests/garage/sampler/test_local_sampler.py)
- [tests/garage/sampler/test_multiprocessing_sampler.py](tests/garage/sampler/test_multiprocessing_sampler.py)
- [tests/garage/sampler/test_ray_batched_sampler.py](tests/garage/sampler/test_ray_batched_sampler.py)
- [tests/garage/tf/samplers/test_ray_batched_sampler_tf.py](tests/garage/tf/samplers/test_ray_batched_sampler_tf.py)

</details>



Samplers are a core component of the Garage reinforcement learning framework that collect experiences from environments by executing policies (agents). They form a critical link in the RL training loop by providing the data that algorithms use for learning. This document explains the sampler subsystem in Garage, including the base architecture, different implementations, and their usage patterns.

## Overview

In reinforcement learning, collecting experience through interactions with environments is often computationally intensive. The sampler subsystem in Garage provides different implementations to efficiently collect these experiences, including options for multi-processing and distributed data collection.

### Sampler Class Hierarchy

```mermaid
graph TD
    A["Sampler<br/>(Abstract Base Class)"] --> B["LocalSampler"]
    A --> C["RaySampler"]
    A --> D["MultiprocessingSampler"]
    
    E["WorkerFactory"] --> |"creates"| F["Worker<br/>(Abstract)"]
    F --> G["DefaultWorker"]
    F --> H["FragmentWorker"]
    F --> I["VecWorker"]
    
    B --> |"uses"| G
    C --> |"uses"| J["SamplerWorker"]
    D --> |"uses"| G
    
    J --> |"contains"| G
```

Sources: [src/garage/sampler/__init__.py:11-17](), [src/garage/sampler/sampler.py:7-101]()

## Core Components

### Base Sampler Class

The `Sampler` abstract base class defines the interface that all sampler implementations must follow. It specifies methods for collecting samples and managing workers but does not implement the actual sampling logic.

Key methods in the interface include:

- `obtain_samples()`: Collects at least a specified number of transitions
- `obtain_exact_episodes()`: Collects exactly n episodes per worker
- `shutdown_worker()`: Properly terminates workers

Sources: [src/garage/sampler/sampler.py:7-101]()

### Worker and WorkerFactory

Workers are responsible for the actual interaction with environments and policies. The `Worker` abstract class defines the interface:

```mermaid
classDiagram
    class Worker {
        <<abstract>>
        +_seed: int
        +_max_episode_length: int
        +_worker_number: int
        +update_agent(agent_update)
        +update_env(env_update)
        +rollout()
        +start_episode()
        +step_episode()
        +collect_episode()
        +shutdown()
    }
    
    class DefaultWorker {
        +update_agent(agent_update)
        +update_env(env_update)
        +rollout()
    }
    
    Worker <|-- DefaultWorker
```

The `WorkerFactory` creates worker instances with the appropriate configuration:

```mermaid
classDiagram
    class WorkerFactory {
        +n_workers: int
        -_seed: int
        -_max_episode_length: int
        -_worker_class: type
        -_worker_args: dict
        +prepare_worker_messages()
        +__call__(worker_number)
    }
    
    WorkerFactory ..> Worker : creates
```

The `prepare_worker_messages()` method is particularly important as it handles the distribution of agents and environments to workers, supporting both single instances (replicated across workers) and lists (one per worker).

Sources: [src/garage/sampler/worker.py:5-87](), [src/garage/sampler/worker_factory.py:23-118]()

## Sampler Implementations

### LocalSampler

`LocalSampler` is the simplest implementation that runs workers in the main process. Key characteristics:

- Creates workers directly in the main process
- Synchronous operation - one worker completes before the next begins
- Simplest to debug but lacks parallelism

```python
def obtain_samples(self, itr, num_samples, agent_update, env_update=None):
    # Updates all workers with new agent and env parameters
    self._update_workers(agent_update, env_update)
    batches = []
    completed_samples = 0
    
    # Collect samples in a simple loop until we have enough
    while True:
        for worker in self._workers:
            batch = worker.rollout()
            completed_samples += len(batch.actions)
            batches.append(batch)
            if completed_samples >= num_samples:
                return EpisodeBatch.concatenate(*batches)
```

Sources: [src/garage/sampler/local_sampler.py:13-233]()

### RaySampler

`RaySampler` uses Ray to distribute data collection across multiple processes or even machines:

```mermaid
graph TD
    subgraph "Main Process"
        A["RaySampler"] --> |"agent_update"| B["_update_workers()"]
        A --> |"obtain_samples()"| C["EpisodeBatch"]
    end
    
    subgraph "Ray Workers"
        D["SamplerWorker 1"] --> |"rollout()"| E["episodes"]
        F["SamplerWorker 2"] --> |"rollout()"| G["episodes"]
        H["SamplerWorker N"] --> |"rollout()"| I["episodes"]
    end
    
    B --> |"ray.put()"| D
    B --> |"ray.put()"| F
    B --> |"ray.put()"| H
    
    E --> |"ray.get()"| C
    G --> |"ray.get()"| C
    I --> |"ray.get()"| C
```

Key characteristics:
- Uses Ray for parallelism and distribution
- Creates remote `SamplerWorker` instances with Ray
- Asynchronous operation - workers run in parallel
- Efficient for multi-core and multi-machine setups

Sources: [src/garage/sampler/ray_sampler.py:24-322]()

### MultiprocessingSampler

`MultiprocessingSampler` uses Python's multiprocessing to run workers in separate processes:

```mermaid
graph TD
    subgraph "Main Process"
        A["MultiprocessingSampler"] --> |"agent_update"| B["_push_updates()"]
        A --> C["obtain_samples()"]
        D["_to_sampler queue"] --> |"episodes"| C
    end
    
    subgraph "Worker Processes"
        E["Worker Process 1"] --> |"rollout()"| F["episodes"]
        G["Worker Process 2"] --> |"rollout()"| H["episodes"]
        I["Worker Process N"] --> |"rollout()"| J["episodes"]
    end
    
    B --> |"_to_worker queues"| E
    B --> |"_to_worker queues"| G
    B --> |"_to_worker queues"| I
    
    F --> |"put in queue"| D
    H --> |"put in queue"| D
    J --> |"put in queue"| D
```

Key characteristics:
- Uses Python's multiprocessing for parallelism
- Communication via multiprocessing queues
- Worker processes run a state machine controlled by messages
- Provides parallelism without requiring Ray

Sources: [src/garage/sampler/multiprocessing_sampler.py:19-450]()

## Sampler Operation

### Data Collection Process

All samplers follow this general process for collecting experiences:

```mermaid
sequenceDiagram
    participant Algo as RL Algorithm
    participant Sampler as Sampler
    participant Worker as Worker(s)
    participant Env as Environment
    participant Policy as Policy
    
    Algo->>Sampler: obtain_samples(agent_update)
    Sampler->>Worker: update_agent(agent_update)
    Worker->>Policy: update parameters
    
    loop Until enough samples
        Worker->>Policy: get_action(observation)
        Policy-->>Worker: action
        Worker->>Env: step(action)
        Env-->>Worker: next_observation, reward, done, info
        Worker->>Worker: store transition
    end
    
    Worker-->>Sampler: EpisodeBatch
    Sampler-->>Algo: EpisodeBatch
```

Sources: [src/garage/sampler/local_sampler.py:134-167](), [src/garage/sampler/ray_sampler.py:150-215](), [src/garage/sampler/multiprocessing_sampler.py:165-232]()

### Key Methods

#### obtain_samples

This method collects a specified number of transitions, regardless of episode boundaries:

```python
def obtain_samples(self, itr, num_samples, agent_update, env_update=None):
    # Update workers
    # Collect experiences until we have at least num_samples
    # Return concatenated experiences as EpisodeBatch
```

Sources: [src/garage/sampler/local_sampler.py:134-167](), [src/garage/sampler/ray_sampler.py:150-215](), [src/garage/sampler/multiprocessing_sampler.py:165-232]()

#### obtain_exact_episodes

This method collects exactly n episodes per worker:

```python
def obtain_exact_episodes(self, n_eps_per_worker, agent_update, env_update=None):
    # Update workers
    # Collect exactly n_eps_per_worker episodes from each worker
    # Return concatenated episodes in worker order
```

This is useful when you need a specific number of complete episodes rather than a minimum number of transitions.

Sources: [src/garage/sampler/local_sampler.py:168-200](), [src/garage/sampler/ray_sampler.py:217-294](), [src/garage/sampler/multiprocessing_sampler.py:234-307]()

## Worker Updates and Communication

### Agent and Environment Updates

Samplers handle updating agents and environments through:

1. `WorkerFactory.prepare_worker_messages()`: Handles distribution of updates to workers
2. Sampler-specific update methods:
   - `LocalSampler._update_workers()`
   - `RaySampler._update_workers()`
   - `MultiprocessingSampler._push_updates()`

This enables:
- Updating all workers with the same policy parameters
- Using different policies for different workers
- Changing environment parameters during training

Sources: [src/garage/sampler/worker_factory.py:70-97](), [src/garage/sampler/local_sampler.py:112-133](), [src/garage/sampler/ray_sampler.py:122-148](), [src/garage/sampler/multiprocessing_sampler.py:133-164]()

### Parallel Execution Patterns

The different samplers use different patterns for parallel execution:

1. **LocalSampler**: Simple sequential execution
2. **RaySampler**: 
   - Uses Ray's remote function calls
   - Monitors completion with `ray.wait()`
   - Retrieves results with `ray.get()`
3. **MultiprocessingSampler**:
   - Uses queues for communication
   - Workers run a state machine with states like 'start', 'continue', 'stop', 'exit'
   - Parent process monitors queue for completed episodes

Sources: [src/garage/sampler/ray_sampler.py:150-215](), [src/garage/sampler/multiprocessing_sampler.py:357-450]()

## Usage Guidelines

### Choosing a Sampler

Select the appropriate sampler based on your needs:

| Sampler | Best For | Advantages | Limitations |
|---------|----------|------------|-------------|
| LocalSampler | Debugging, simple use cases | Simplest to understand, no parallel overhead | Sequential execution is slow |
| RaySampler | Distributed setups, large-scale training | Highly scalable, can use multiple machines | Requires Ray setup |
| MultiprocessingSampler | Mid-scale training on single machine | Parallel without Ray dependency | Limited to one machine |

### Creating and Using a Sampler

```python
# Create a WorkerFactory
worker_factory = WorkerFactory(
    seed=seed,
    max_episode_length=max_episode_length,
    n_workers=n_workers
)

# Create a sampler
sampler = RaySampler.from_worker_factory(
    worker_factory=worker_factory,
    agents=policy,
    envs=env
)

# Collect samples
samples = sampler.obtain_samples(
    itr=iteration,
    num_samples=batch_size,
    agent_update=policy.get_param_values()
)

# Process samples and update policy
algo.train_once(samples)

# When finished
sampler.shutdown_worker()
```

Sources: [tests/garage/sampler/test_ray_batched_sampler.py:17-54](), [tests/garage/sampler/test_local_sampler.py:10-46]()

## Advanced Features

### Environment Updates

Samplers support dynamically updating environments for tasks like:
- Meta-learning with different tasks per worker
- Curriculum learning with progressively harder environments
- Parallel exploration of different environment parameters

```python
# Create environment tasks
tasks = SetTaskSampler(PointEnv)

# Collect samples with environment updates
samples = sampler.obtain_samples(
    itr=0,
    num_samples=1000,
    agent_update=policy_params,
    env_update=tasks.sample(n_workers)
)
```

Sources: [tests/garage/sampler/test_multiprocessing_sampler.py:53-86](), [tests/garage/sampler/test_ray_batched_sampler.py:57-88]()

### Integration with Meta-Learning

The `MetaEvaluator` uses samplers to evaluate meta-learning algorithms:

```mermaid
graph TD
    A["MetaEvaluator"] --> |"creates"| B["LocalSampler"]
    A --> |"samples tasks"| C["TaskSampler"]
    A --> |"evaluate(algo)"| D["MetaRLAlgorithm"]
    
    B --> |"obtain_samples"| E["Exploration Episodes"]
    E --> |"adapt_policy"| F["Adapted Policy"]
    B --> |"obtain_samples with adapted policy"| G["Test Episodes"]
    G --> |"log performance"| H["Evaluation Results"]
```

Sources: [src/garage/experiment/meta_evaluator.py:38-117]()

## Conclusion

The sampler subsystem in Garage provides flexible and efficient ways to collect experiences from environments. By choosing the appropriate sampler implementation and configuration, users can balance simplicity, parallelism, and distributed capabilities to meet their specific requirements.

For more information on how samplers integrate with the training process, see [Trainer](#2.3).

Sources: [src/garage/sampler/__init__.py:1-37]()

---

# Page: RL Algorithms

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/user/algo_bc.md](docs/user/algo_bc.md)
- [docs/user/algo_cem.md](docs/user/algo_cem.md)
- [docs/user/algo_ddpg.md](docs/user/algo_ddpg.md)
- [docs/user/algo_dqn.md](docs/user/algo_dqn.md)
- [docs/user/algo_erwr.md](docs/user/algo_erwr.md)
- [docs/user/algo_maml.md](docs/user/algo_maml.md)
- [docs/user/algo_mtppo.md](docs/user/algo_mtppo.md)
- [docs/user/algo_mttrpo.md](docs/user/algo_mttrpo.md)
- [docs/user/algo_pearl.md](docs/user/algo_pearl.md)
- [docs/user/algo_ppo.md](docs/user/algo_ppo.md)
- [docs/user/algo_rl2.md](docs/user/algo_rl2.md)
- [docs/user/algo_sac.md](docs/user/algo_sac.md)
- [docs/user/algo_td3.md](docs/user/algo_td3.md)
- [docs/user/algo_trpo.md](docs/user/algo_trpo.md)
- [docs/user/algo_vpg.md](docs/user/algo_vpg.md)
- [docs/user/images/dqn_plots.png](docs/user/images/dqn_plots.png)
- [docs/user/images/numpy.png](docs/user/images/numpy.png)
- [docs/user/references.bib](docs/user/references.bib)
- [src/garage/np/algos/cem.py](src/garage/np/algos/cem.py)
- [src/garage/np/algos/cma_es.py](src/garage/np/algos/cma_es.py)
- [src/garage/tf/algos/ddpg.py](src/garage/tf/algos/ddpg.py)
- [src/garage/tf/algos/dqn.py](src/garage/tf/algos/dqn.py)
- [src/garage/tf/algos/npo.py](src/garage/tf/algos/npo.py)
- [src/garage/tf/algos/reps.py](src/garage/tf/algos/reps.py)
- [src/garage/tf/algos/td3.py](src/garage/tf/algos/td3.py)
- [src/garage/tf/algos/te_npo.py](src/garage/tf/algos/te_npo.py)
- [src/garage/torch/__init__.py](src/garage/torch/__init__.py)
- [src/garage/torch/_functions.py](src/garage/torch/_functions.py)
- [src/garage/torch/algos/bc.py](src/garage/torch/algos/bc.py)
- [src/garage/torch/algos/ddpg.py](src/garage/torch/algos/ddpg.py)
- [src/garage/torch/algos/dqn.py](src/garage/torch/algos/dqn.py)
- [src/garage/torch/algos/sac.py](src/garage/torch/algos/sac.py)
- [src/garage/torch/algos/td3.py](src/garage/torch/algos/td3.py)
- [src/garage/torch/modules/cnn_module.py](src/garage/torch/modules/cnn_module.py)
- [src/garage/torch/policies/discrete_qf_argmax_policy.py](src/garage/torch/policies/discrete_qf_argmax_policy.py)
- [src/garage/torch/policies/stochastic_policy.py](src/garage/torch/policies/stochastic_policy.py)
- [tests/garage/torch/algos/test_dqn.py](tests/garage/torch/algos/test_dqn.py)
- [tests/garage/torch/test_functions.py](tests/garage/torch/test_functions.py)

</details>



This page provides an overview of the reinforcement learning algorithms implemented in garage. It covers the hierarchical organization of different algorithm families, their implementations across different frameworks (PyTorch, TensorFlow, and NumPy), and how they relate to one another. For information about the broader architecture and how algorithms integrate with other components, see [Core Architecture](#2).

## RL Algorithm Base Class

All reinforcement learning algorithms in garage inherit from the `RLAlgorithm` abstract base class, which defines the common interface that all algorithm implementations must follow. This allows for a consistent training process regardless of the specific algorithm used.

```mermaid
classDiagram
    class RLAlgorithm {
        <<abstract>>
        +train(trainer): float
        +train_once(itr, episodes): float
    }
    
    RLAlgorithm <|-- OnPolicyAlgorithms
    RLAlgorithm <|-- OffPolicyAlgorithms
    RLAlgorithm <|-- MetaRLAlgorithms
    RLAlgorithm <|-- EvolutionaryAlgorithms
    
    class OnPolicyAlgorithms {
        VPG, TRPO, PPO, NPO, ERWR, TNPG, REPS
    }
    
    class OffPolicyAlgorithms {
        DQN, DDPG, TD3, SAC
    }
    
    class MetaRLAlgorithms {
        MAML, RL2, PEARL
    }
    
    class EvolutionaryAlgorithms {
        CEM, CMAES
    }
```

Sources: [src/garage/np/algos/rl_algorithm.py](), [src/garage/tf/algos/npo.py](), [src/garage/torch/algos/sac.py](), [src/garage/np/algos/cem.py]()

The `RLAlgorithm` base class requires implementations to provide:
- A `train()` method that controls the overall training loop, working with the `Trainer` object
- A `train_once()` method that performs a single training iteration using collected episode data

## Algorithm Taxonomy

Garage implements a wide range of RL algorithms across multiple frameworks. The algorithms can be categorized in several ways:

### By Learning Type

```mermaid
graph TD
    RL["RL Algorithms"] --> OnPolicy["On-Policy Algorithms"]
    RL --> OffPolicy["Off-Policy Algorithms"]
    RL --> Meta["Meta-RL Algorithms"]
    RL --> Evolutionary["Evolutionary Algorithms"]
    
    OnPolicy --> VPG["VPG (REINFORCE)"]
    OnPolicy --> NPO["NPO"]
    OnPolicy --> TRPO["TRPO"]
    OnPolicy --> PPO["PPO"]
    OnPolicy --> ERWR["ERWR"]
    OnPolicy --> TNPG["TNPG"]
    OnPolicy --> REPS["REPS"]
    
    OffPolicy --> DQN["DQN"]
    OffPolicy --> DDPG["DDPG"]
    OffPolicy --> TD3["TD3"]
    OffPolicy --> SAC["SAC"]
    
    Meta --> MAML["MAML"]
    Meta --> RL2["RL2"]
    Meta --> PEARL["PEARL"]
    Meta --> MultiTask["Multi-Task"]
    
    MultiTask --> MTPPO["MT-PPO"]
    MultiTask --> MTTRPO["MT-TRPO"] 
    MultiTask --> MTSAC["MT-SAC"]
    
    Evolutionary --> CEM["CEM"]
    Evolutionary --> CMAES["CMA-ES"]
```

Sources: [docs/index.md](), [src/garage/torch/algos/sac.py](), [src/garage/tf/algos/ddpg.py](), [src/garage/np/algos/cma_es.py](), [src/garage/np/algos/cem.py]()

### By Framework Implementation

```mermaid
graph TD
    ALG["RL Algorithms"] --> PyTorch
    ALG --> TensorFlow
    ALG --> NumPy
    
    PyTorch --> torchVPG["VPG"]
    PyTorch --> torchPPO["PPO"]
    PyTorch --> torchTRPO["TRPO"]
    PyTorch --> torchSAC["SAC"]
    PyTorch --> torchDDPG["DDPG"]
    PyTorch --> torchTD3["TD3"]
    PyTorch --> torchDQN["DQN"]
    PyTorch --> torchBC["BC"]
    PyTorch --> torchPEARL["PEARL"]
    
    TensorFlow --> tfVPG["VPG"]
    TensorFlow --> tfPPO["PPO"] 
    TensorFlow --> tfTRPO["TRPO"]
    TensorFlow --> tfDDPG["DDPG"]
    TensorFlow --> tfTD3["TD3"]
    TensorFlow --> tfDQN["DQN"]
    TensorFlow --> tfRL2["RL2"]
    TensorFlow --> tfREPS["REPS"]
    TensorFlow --> tfNPO["NPO"]
    TensorFlow --> tfTENPO["TE-NPO"]
    
    NumPy --> npCEM["CEM"]
    NumPy --> npCMAES["CMA-ES"]
```

Sources: [docs/user/algo_sac.md](), [docs/user/algo_ppo.md](), [docs/user/algo_trpo.md](), [docs/user/algo_dqn.md](), [docs/user/algo_td3.md](), [docs/user/algo_bc.md]()

## On-Policy Algorithms

On-policy methods learn a policy by directly interacting with the environment and using only the data collected from the current policy. They typically discard older samples after each policy update.

### Policy Gradient Methods

Policy gradient methods directly optimize the policy by updating it in the direction that increases expected return:

```mermaid
flowchart TD
    subgraph "Policy Gradient Methods"
        VPG["VPG (REINFORCE)"]
        NPO["Natural Policy Optimization"]
        TRPO["Trust Region Policy Optimization"]
        PPO["Proximal Policy Optimization"]
    end
    
    VPG --> NPO
    NPO --> TRPO
    NPO --> PPO
    
    VPG["VPG (REINFORCE)"]:::base
    
    classDef base fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/garage/tf/algos/npo.py](), [docs/user/algo_ppo.md](), [docs/user/algo_trpo.md](), [docs/user/algo_vpg.md]()

#### VPG (REINFORCE)

Vanilla Policy Gradient (also known as REINFORCE) is the most basic policy gradient algorithm. It updates the policy parameters directly in the direction of the gradient of the expected return.

#### NPO and TRPO

Natural Policy Optimization (NPO) and Trust Region Policy Optimization (TRPO) use a trust region constraint to ensure stable policy updates. TRPO uses the natural gradient and a constraint on the KL divergence between the old and new policies to prevent large policy changes.

#### PPO

Proximal Policy Optimization (PPO) is a simpler alternative to TRPO that also constrains policy updates but uses a clipped objective function. This makes it more computationally efficient while still offering good performance.

### Other On-Policy Methods

```mermaid
flowchart TD
    subgraph "Other On-Policy Methods"
        ERWR["Episodic Reward Weighted Regression"]
        REPS["Relative Entropy Policy Search"]
    end
```

Sources: [src/garage/tf/algos/reps.py](), [docs/user/algo_erwr.md]()

## Off-Policy Algorithms

Off-policy methods can learn from data collected by different policies, typically using a replay buffer to store and reuse past experiences.

```mermaid
flowchart TD
    subgraph "Off-Policy Algorithms"
        subgraph "Q-Learning Based"
            DQN["Deep Q-Network (DQN)"]
        end
        
        subgraph "Actor-Critic Methods"
            DDPG["Deep Deterministic Policy Gradient"]
            TD3["Twin Delayed DDPG"]
            SAC["Soft Actor-Critic"]
        end
    end
    
    DDPG --> TD3
```

Sources: [src/garage/torch/algos/sac.py](), [src/garage/torch/algos/ddpg.py](), [src/garage/tf/algos/td3.py](), [src/garage/torch/algos/dqn.py]()

### Q-Learning Based Methods

#### DQN

Deep Q-Network (DQN) is a value-based method that learns a Q-function network to estimate the value of state-action pairs. DQN uses techniques like experience replay and target networks to stabilize training.

### Actor-Critic Methods

Actor-critic methods maintain both a policy (actor) and a value or Q-function (critic):

#### DDPG and TD3

Deep Deterministic Policy Gradient (DDPG) is an actor-critic algorithm for continuous action spaces that combines ideas from DQN and deterministic policy gradients. TD3 (Twin Delayed DDPG) improves upon DDPG with several modifications:
- Uses two Q-functions to reduce overestimation bias
- Adds noise to target actions
- Updates the policy less frequently than the Q-functions

#### SAC

Soft Actor-Critic (SAC) is an actor-critic algorithm that incorporates entropy regularization to encourage exploration. It learns a policy, a value function, and a Q-function, and often includes automatic tuning of the temperature parameter that controls the entropy regularization.

Example SAC implementation structure:

```python
class SAC(RLAlgorithm):
    def __init__(self,
                 env_spec,
                 policy,  # Actor
                 qf1, qf2,  # Critics
                 replay_buffer,
                 sampler,
                 *,
                 discount=0.99,
                 fixed_alpha=None,  # Temperature parameter
                 target_entropy=None,
                 # other parameters...
                ):
        # Initialize components
        
    def train(self, trainer):
        # Main training loop
        
    def train_once(self, itr=None, paths=None):
        # Single training iteration
        
    def optimize_policy(self, samples_data):
        # Optimize actor and critics
```

Sources: [src/garage/torch/algos/sac.py:19-196](), [src/garage/torch/algos/sac.py:449-505]()

## Meta-RL Algorithms

Meta-RL algorithms aim to learn policies that can quickly adapt to new tasks with minimal additional training.

```mermaid
flowchart TD
    subgraph "Meta-RL Algorithms"
        MAML["Model-Agnostic Meta-Learning"]
        RL2["RL²"]
        PEARL["Probabilistic Embeddings for Actor-Critic RL"]
    end
    
    subgraph "Multi-Task RL"
        MT["Multi-Task Variants"]
        MT --> MTPPO["MT-PPO"]
        MT --> MTTRPO["MT-TRPO"]
        MT --> MTSAC["MT-SAC"]
    end
```

Sources: [docs/user/algo_maml.md](), [docs/user/algo_rl2.md](), [docs/user/algo_pearl.md](), [docs/user/algo_mtppo.md](), [docs/user/algo_mttrpo.md]()

### MAML

Model-Agnostic Meta-Learning (MAML) optimizes for fast adaptation by explicitly training the model to be easily fine-tuned on new tasks.

### RL²

RL² (RL-squared) treats the entire meta-RL problem as a single RL problem where the policy is implemented as a recurrent neural network that has memory of past episodes, allowing it to adapt based on experience.

### PEARL

Probabilistic Embeddings for Actor-Critic RL (PEARL) is an off-policy meta-RL algorithm that learns a latent context variable to encode task information, enabling rapid adaptation to new tasks.

### Multi-Task Variants

Multi-task variants of algorithms (MT-PPO, MT-TRPO, MT-SAC) are designed to simultaneously learn policies for multiple related tasks, sharing knowledge across tasks.

## Evolutionary Algorithms

Evolutionary algorithms approach RL through population-based optimization rather than gradient-based learning.

```mermaid
flowchart TD
    subgraph "Evolutionary Algorithms"
        CEM["Cross-Entropy Method"]
        CMAES["Covariance Matrix Adaptation Evolution Strategy"]
    end
```

Sources: [src/garage/np/algos/cem.py](), [src/garage/np/algos/cma_es.py]()

### CEM

The Cross-Entropy Method (CEM) iteratively optimizes a policy by:
1. Sampling policies from a Gaussian distribution
2. Evaluating the policies on the environment
3. Updating the distribution parameters based on the top-performing policies

### CMA-ES

Covariance Matrix Adaptation Evolution Strategy (CMA-ES) is a more sophisticated evolutionary algorithm that adapts the full covariance matrix of the sampling distribution, enabling more effective exploration in the policy space.

## Framework Implementations

Garage provides implementations of algorithms across three frameworks: PyTorch, TensorFlow, and NumPy, allowing users to choose based on their familiarity and preferences.

### Common Implementation Patterns

Despite the different frameworks, algorithms in garage follow common patterns:

```python
class Algorithm(RLAlgorithm):
    def __init__(self, env_spec, policy, ...):
        # Initialize components and hyperparameters
    
    def train(self, trainer):
        # Overall training loop, often following this pattern:
        for _ in trainer.step_epochs():
            # Collect samples
            episodes = trainer.obtain_episodes(...)
            # Train using the collected data
            self.train_once(trainer.step_itr, episodes)
            # Evaluate policy
            perform_evaluation(...)
            
    def train_once(self, itr, episodes):
        # Process a batch of data and update the policy
        
    def _optimize_policy(self, data):
        # Algorithm-specific optimization logic
```

Sources: [src/garage/torch/algos/sac.py:188-233](), [src/garage/tf/algos/ddpg.py:269-302](), [src/garage/np/algos/cem.py:121-172]()

### PyTorch-Specific Features

PyTorch implementations typically use the following patterns:

```python
# Initialize optimizers
self._optimizer = make_optimizer(optimizer, module=self.policy, lr=policy_lr)

# Update networks
zero_optim_grads(self._optimizer)
loss.backward()
self._optimizer.step()

# Update target networks
soft_update_model(self._target_qf, self._qf, self._tau)
```

Sources: [src/garage/torch/_functions.py:25-43](), [src/garage/torch/_functions.py:284-302]()

### TensorFlow-Specific Features

TensorFlow implementations typically use:

```python
# Build computational graph
self._init_opt()

# Compile functions
f_train_policy = compile_function(inputs=[obs], outputs=[policy_train_op, action_loss])

# Use the compiled functions during training
qf_loss, y_s, qval = self._f_train_qf(ys, inputs, actions)
```

Sources: [src/garage/tf/algos/ddpg.py:133-178]()

### NumPy-Only Implementations

Simpler algorithms like CEM and CMA-ES are implemented using NumPy without requiring deep learning frameworks:

```python
# Calculate statistics over the episode batch
self._cur_mean = best_params.mean(axis=0)
self._cur_std = best_params.std(axis=0)
```

Sources: [src/garage/np/algos/cem.py:156-158]()

## Algorithm Selection Guide

When choosing an algorithm for your RL task, consider:

| Algorithm Type | Use Case | Example Algorithms |
|---------------|----------|-------------------|
| On-policy | When recent experience is most relevant, when exploration is a key factor | PPO, TRPO, VPG |
| Off-policy | When sample efficiency is important, when learning from demonstrations | SAC, TD3, DQN |
| Meta-RL | When fast adaptation to new tasks is required | MAML, PEARL, RL² |
| Evolutionary | When gradient information is unavailable, or objective is non-differentiable | CEM, CMA-ES |

For specific action space considerations:

| Action Space | Recommended Algorithms |
|--------------|------------------------|
| Discrete | DQN, PPO, TRPO |
| Continuous | SAC, TD3, DDPG, PPO, TRPO |

For balancing exploration and exploitation:

| Emphasis | Recommended Algorithms |
|----------|------------------------|
| Exploration | SAC (with automatic entropy tuning), CEM |
| Exploitation | TD3, DDPG |
| Balanced | PPO, TRPO |

## Common Usage Pattern

A typical usage pattern for instantiating and training an algorithm in garage:

```python
# 1. Create environment
env = GymEnv('CartPole-v1')

# 2. Create policy and other components
policy = CategoricalMLPPolicy(env.spec)
baseline = LinearFeatureBaseline(env.spec)
sampler = LocalSampler(agents=policy, envs=env)

# 3. Instantiate the algorithm
algo = PPO(
    env_spec=env.spec,
    policy=policy,
    baseline=baseline,
    sampler=sampler,
    discount=0.99,
    gae_lambda=0.95,
    lr_clip_range=0.2,
    optimizer_args=dict(learning_rate=2.5e-4),
)

# 4. Set up trainer
trainer = Trainer(ctxt)

# 5. Train the algorithm
trainer.setup(algo, env)
trainer.train(n_epochs=100, batch_size=4000)
```

Sources: [docs/user/algo_ppo.md:38-48](), [docs/user/algo_sac.md:25-64]()

---

# Page: On-Policy Algorithms

# On-Policy Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/garage_benchmarks/run_benchmarks.py](benchmarks/src/garage_benchmarks/run_benchmarks.py)
- [src/garage/np/algos/cem.py](src/garage/np/algos/cem.py)
- [src/garage/np/algos/cma_es.py](src/garage/np/algos/cma_es.py)
- [src/garage/tf/algos/ddpg.py](src/garage/tf/algos/ddpg.py)
- [src/garage/tf/algos/dqn.py](src/garage/tf/algos/dqn.py)
- [src/garage/tf/algos/npo.py](src/garage/tf/algos/npo.py)
- [src/garage/tf/algos/reps.py](src/garage/tf/algos/reps.py)
- [src/garage/tf/algos/td3.py](src/garage/tf/algos/td3.py)
- [src/garage/tf/algos/te_npo.py](src/garage/tf/algos/te_npo.py)
- [src/garage/torch/algos/__init__.py](src/garage/torch/algos/__init__.py)
- [src/garage/torch/algos/ddpg.py](src/garage/torch/algos/ddpg.py)
- [src/garage/torch/algos/maml.py](src/garage/torch/algos/maml.py)
- [src/garage/torch/algos/pearl.py](src/garage/torch/algos/pearl.py)
- [src/garage/torch/algos/ppo.py](src/garage/torch/algos/ppo.py)
- [src/garage/torch/algos/trpo.py](src/garage/torch/algos/trpo.py)
- [src/garage/torch/algos/vpg.py](src/garage/torch/algos/vpg.py)
- [src/garage/torch/optimizers/differentiable_sgd.py](src/garage/torch/optimizers/differentiable_sgd.py)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/fixtures/fixtures.py](tests/fixtures/fixtures.py)
- [tests/garage/envs/dm_control/test_dm_control_tf_policy.py](tests/garage/envs/dm_control/test_dm_control_tf_policy.py)
- [tests/garage/tf/algos/test_ddpg.py](tests/garage/tf/algos/test_ddpg.py)
- [tests/garage/tf/algos/test_erwr.py](tests/garage/tf/algos/test_erwr.py)
- [tests/garage/tf/algos/test_npo.py](tests/garage/tf/algos/test_npo.py)
- [tests/garage/tf/algos/test_ppo.py](tests/garage/tf/algos/test_ppo.py)
- [tests/garage/tf/algos/test_reps.py](tests/garage/tf/algos/test_reps.py)
- [tests/garage/tf/algos/test_tnpg.py](tests/garage/tf/algos/test_tnpg.py)
- [tests/garage/tf/algos/test_trpo.py](tests/garage/tf/algos/test_trpo.py)
- [tests/garage/tf/algos/test_vpg.py](tests/garage/tf/algos/test_vpg.py)
- [tests/garage/tf/baselines/test_baselines.py](tests/garage/tf/baselines/test_baselines.py)
- [tests/garage/tf/policies/test_categorical_policies.py](tests/garage/tf/policies/test_categorical_policies.py)
- [tests/garage/tf/policies/test_gaussian_policies.py](tests/garage/tf/policies/test_gaussian_policies.py)
- [tests/garage/tf/policies/test_policies.py](tests/garage/tf/policies/test_policies.py)
- [tests/garage/torch/algos/test_ddpg.py](tests/garage/torch/algos/test_ddpg.py)
- [tests/garage/torch/algos/test_ppo.py](tests/garage/torch/algos/test_ppo.py)
- [tests/garage/torch/algos/test_trpo.py](tests/garage/torch/algos/test_trpo.py)
- [tests/garage/torch/algos/test_vpg.py](tests/garage/torch/algos/test_vpg.py)

</details>



This document provides an in-depth explanation of on-policy reinforcement learning algorithms implemented in the garage framework. On-policy algorithms learn by collecting data using the current policy and then updating that same policy. This is in contrast to off-policy algorithms (covered in [Off-Policy Algorithms](#3.2)), which can learn from data collected by different policies.

## What are On-Policy Algorithms?

On-policy reinforcement learning algorithms follow a specific pattern:

1. Collect experience (states, actions, rewards) by running the current policy in the environment
2. Use this experience to update the policy
3. Discard the collected data (since it's no longer "on-policy" after the update)
4. Repeat

The key characteristic of on-policy methods is that they only use data collected from the current policy for updates, making them conceptually simple but potentially sample-inefficient compared to off-policy methods.

```mermaid
flowchart TD
    Start["Start Training"] --> Init["Initialize Policy Parameters"]
    Init --> Collect["Collect Experience Using Current Policy"]
    Collect --> Compute["Compute Advantages/Returns"]
    Compute --> Update["Update Policy Parameters"]
    Update --> Discard["Discard Collected Data"]
    Discard --> Collect
    Update --> End["End Training (after N epochs)"]
```

Sources:
- [src/garage/torch/algos/vpg.py:142-147](src/garage/torch/algos/vpg.py:142-147)
- [src/garage/tf/algos/npo.py:163-182](src/garage/tf/algos/npo.py:163-182)

## Common Characteristics

On-policy algorithms in garage share several key components:

### Base Algorithm Structure

All on-policy algorithms in garage inherit from the `RLAlgorithm` base class and follow a similar pattern of `train` and `_train_once` methods:

```mermaid
classDiagram
    class RLAlgorithm {
        +train(trainer)
        +_train_once(itr, episodes)
    }
    
    RLAlgorithm <|-- VPG
    RLAlgorithm <|-- NPO
    RLAlgorithm <|-- REPS
    
    NPO <|-- TRPO
    NPO <|-- PPO
    
    VPG <|-- TRPO_Torch
    
    note for RLAlgorithm "Base class for all RL algorithms"
    note for NPO "Natural Policy Optimization"
    note for VPG "Vanilla Policy Gradient"
```

Sources:
- [src/garage/np/algos/rl_algorithm.py](src/garage/np/algos/rl_algorithm.py)
- [src/garage/torch/algos/vpg.py:18](src/garage/torch/algos/vpg.py:18)
- [src/garage/tf/algos/npo.py:21](src/garage/tf/algos/npo.py:21)

### Policy Optimization Flow

All on-policy algorithms follow a similar execution flow:

1. **Collection Phase**: Gather trajectories using the current policy
2. **Computation Phase**: Calculate returns and advantages
3. **Optimization Phase**: Update policy parameters 
4. **Evaluation Phase**: Assess policy performance

Sources:
- [src/garage/tf/algos/npo.py:163-182](src/garage/tf/algos/npo.py:163-182)
- [src/garage/torch/algos/vpg.py:209-229](src/garage/torch/algos/vpg.py:209-229)

## On-Policy Algorithm Implementations

Garage implements several on-policy algorithms with variations in both TensorFlow and PyTorch.

### VPG (Vanilla Policy Gradient)

Vanilla Policy Gradient, also known as REINFORCE, is the simplest form of policy gradient methods. It directly optimizes the policy by calculating gradients of the expected return with respect to policy parameters.

Key characteristics:
- Simple gradient ascent on policy parameters
- No constraints on policy updates
- Often has high variance in gradient estimates

```python
# Core policy loss calculation in VPG
def _compute_objective(self, advantages, obs, actions, rewards):
    log_likelihoods = self.policy(obs)[0].log_prob(actions)
    return log_likelihoods * advantages
```

Sources:
- [src/garage/torch/algos/vpg.py:437-458](src/garage/torch/algos/vpg.py:437-458)
- [tests/garage/torch/algos/test_vpg.py:15-46](tests/garage/torch/algos/test_vpg.py:15-46)

### NPO (Natural Policy Optimization)

Natural Policy Optimization is a framework that uses natural gradient for policy updates. It considers the curvature of the policy distribution to make more efficient updates.

Key characteristics:
- Uses Fisher Information Matrix to compute natural gradients
- Enforces constraints on policy updates
- Serves as the foundation for TRPO and other algorithms

NPO offers several policy loss options:
- `vanilla`: Standard policy gradient
- `surrogate`: Importance-weighted surrogate objective
- `surrogate_clip`: Clipped surrogate objective (used in PPO)

Sources:
- [src/garage/tf/algos/npo.py:80-102](src/garage/tf/algos/npo.py:80-102)
- [src/garage/tf/algos/npo.py:323-414](src/garage/tf/algos/npo.py:323-414)

### TRPO (Trust Region Policy Optimization)

TRPO is a special case of NPO that enforces a trust region constraint using KL divergence between the old and new policies.

Key characteristics:
- Uses a max KL divergence constraint to limit policy updates
- Often uses Conjugate Gradient and line search for optimization
- Generally more stable than VPG

```python
# TRPO in PyTorch (inherits from VPG)
def _train_policy(self, obs, actions, rewards, advantages):
    zero_optim_grads(self._policy_optimizer._optimizer)
    loss = self._compute_loss_with_adv(obs, actions, rewards, advantages)
    loss.backward()
    self._policy_optimizer.step(
        f_loss=lambda: self._compute_loss_with_adv(obs, actions, rewards,
                                                   advantages),
        f_constraint=lambda: self._compute_kl_constraint(obs))
    return loss
```

Sources:
- [src/garage/torch/algos/trpo.py:120-146](src/garage/torch/algos/trpo.py:120-146)
- [tests/garage/tf/algos/test_trpo.py:26-62](tests/garage/tf/algos/test_trpo.py:26-62)

### PPO (Proximal Policy Optimization)

PPO is another variant of NPO that uses a clipped surrogate objective to constrain policy updates. It's simpler to implement than TRPO while achieving similar performance.

Key characteristics:
- Uses a clipped surrogate objective
- Can be optimized with standard gradient descent methods
- Often more sample-efficient than TRPO

Sources:
- [tests/garage/tf/algos/test_ppo.py:51-64](tests/garage/tf/algos/test_ppo.py:51-64)
- [src/garage/torch/algos/ppo.py:1-207](src/garage/torch/algos/ppo.py:1-207)

### TNPG (Truncated Natural Policy Gradient)

TNPG is a variant of natural policy gradient that uses a truncated approach to compute the natural gradient.

Key characteristics:
- Uses Conjugate Gradient to approximate the natural gradient
- Often more computationally efficient than full NPO

Sources:
- [tests/garage/tf/algos/test_tnpg.py:15-46](tests/garage/tf/algos/test_tnpg.py:15-46)

### REPS (Relative Entropy Policy Search)

REPS is an on-policy method that frames policy optimization as a relative entropy minimization problem.

Key characteristics:
- Optimizes policy while minimizing KL divergence to the previous policy
- Uses a dual optimization procedure
- Incorporates explicit constraints on policy updates

Sources:
- [src/garage/tf/algos/reps.py:22-550](src/garage/tf/algos/reps.py:22-550)
- [tests/garage/tf/algos/test_reps.py:18-36](tests/garage/tf/algos/test_reps.py:18-36)

### ERWR (Episodic Reward Weighted Regression)

ERWR is an on-policy algorithm that treats policy learning as a weighted regression problem, where the weights are derived from the returns.

Key characteristics:
- Formulates policy learning as a weighted maximum likelihood problem
- Weights examples by their returns
- Often simpler to implement than other methods

Sources:
- [tests/garage/tf/algos/test_erwr.py:16-46](tests/garage/tf/algos/test_erwr.py:16-46)

## Algorithm Comparison

The following table summarizes the key differences between on-policy algorithms in garage:

| Algorithm | Policy Update Mechanism | Constraint Type | Optimization Method |
|-----------|-------------------------|-----------------|---------------------|
| VPG       | Direct gradient ascent  | None            | First-order gradient descent |
| NPO       | Natural gradient        | Variable (framework) | Depends on variant |
| TRPO      | Natural gradient        | Hard KL constraint | Conjugate gradient + line search |
| PPO       | Surrogate objective     | Clipped objective | First-order gradient descent |
| TNPG      | Truncated natural gradient | Approximate KL | Conjugate gradient |
| REPS      | Relative entropy        | KL divergence   | Dual optimization |
| ERWR      | Weighted regression     | Implicit via weights | Weighted maximum likelihood |

## Framework Support

Garage implements on-policy algorithms in both TensorFlow and PyTorch.

```mermaid
graph TD
    subgraph "On-Policy Algorithms"
        subgraph "TensorFlow Implementations"
            TF_VPG["VPG"]
            TF_TRPO["TRPO"]
            TF_PPO["PPO"]
            TF_TNPG["TNPG"]
            TF_REPS["REPS"]
            TF_ERWR["ERWR"]
        end
        
        subgraph "PyTorch Implementations"
            PT_VPG["VPG"]
            PT_TRPO["TRPO"]
            PT_PPO["PPO"]
            PT_MAML["MAML"]
        end
    end
    
    PT_VPG --> PT_TRPO
    PT_MAML --> PT_MAMLVPG["MAMLVPG"]
    PT_MAML --> PT_MAMLTRPO["MAMLTRPO"]
    PT_MAML --> PT_MAMLPPO["MAMLPPO"]
```

Sources:
- [src/garage/torch/algos/__init__.py:1-24](src/garage/torch/algos/__init__.py:1-24)

### Implementation Differences

While the algorithmic principles remain the same, there are some implementation differences between TensorFlow and PyTorch versions:

1. **Interface**: PyTorch implementations often have a more object-oriented interface
2. **Optimization**: TensorFlow implementations typically use symbolic computation, while PyTorch uses dynamic computation
3. **Meta-Learning**: Meta-learning algorithms like MAML are primarily implemented in PyTorch

Sources:
- [src/garage/torch/algos/maml.py:45-78](src/garage/torch/algos/maml.py:45-78)
- [src/garage/tf/algos/npo.py:80-102](src/garage/tf/algos/npo.py:80-102)

## Usage Examples

Here's a typical usage pattern for an on-policy algorithm in garage:

```python
# Setup environment
env = normalize(GymEnv('InvertedDoublePendulum-v2'))

# Create policy
policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(64, 64),
    hidden_nonlinearity=tf.nn.tanh,
)

# Create baseline/value function
baseline = GaussianMLPBaseline(env_spec=env.spec)

# Create sampler
sampler = LocalSampler(
    agents=policy,
    envs=env,
    max_episode_length=env.spec.max_episode_length,
    is_tf_worker=True
)

# Create algorithm
algo = TRPO(
    env_spec=env.spec,
    policy=policy,
    baseline=baseline,
    sampler=sampler,
    discount=0.99,
    max_kl_step=0.01
)

# Train
trainer.setup(algo, env)
trainer.train(n_epochs=100, batch_size=4000)
```

Sources:
- [tests/garage/tf/algos/test_trpo.py:48-61](tests/garage/tf/algos/test_trpo.py:48-61)
- [tests/garage/torch/algos/test_ppo.py:36-62](tests/garage/torch/algos/test_ppo.py:36-62)

## Common Parameters 

On-policy algorithms share many common parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `discount` | Discount factor for future rewards | 0.99 |
| `gae_lambda` | GAE lambda for advantage estimation | 0.95-0.98 |
| `center_adv` | Whether to normalize advantages | True |
| `positive_adv` | Whether to shift advantages to be positive | False |
| `policy_ent_coeff` | Entropy coefficient for exploration | 0.0-0.1 |
| `max_kl_step` | Maximum KL divergence for TRPO | 0.01 |
| `lr_clip_range` | Likelihood ratio clipping range for PPO | 0.2 |

Sources:
- [src/garage/tf/algos/npo.py:80-102](src/garage/tf/algos/npo.py:80-102)
- [src/garage/torch/algos/vpg.py:56-87](src/garage/torch/algos/vpg.py:56-87)

## Advanced Configurations

On-policy algorithms in garage offer several advanced configuration options:

### Entropy Regularization Methods

```python
# Entropy methods available in NPO
entropy_method = 'max'  # Adds dense entropy to reward
entropy_method = 'regularized'  # Adds mean entropy to surrogate objective
entropy_method = 'no_entropy'  # No entropy regularization
```

Sources:
- [src/garage/tf/algos/npo.py:519-568](src/garage/tf/algos/npo.py:519-568)

### Advantage Estimation

Garage supports various forms of advantage estimation including Generalized Advantage Estimation (GAE):

```python
# GAE in NPO
adv = compute_advantages(self._discount,
                         self._gae_lambda,
                         self.max_episode_length,
                         i.baseline_var,
                         rewards,
                         name='adv')
```

Sources:
- [src/garage/tf/algos/npo.py:343-348](src/garage/tf/algos/npo.py:343-348)
- [src/garage/torch/algos/vpg.py:352-381](src/garage/torch/algos/vpg.py:352-381)

## Conclusion

On-policy algorithms in garage provide a comprehensive suite of policy optimization methods with different trade-offs in terms of sample efficiency, stability, and complexity. The framework's implementations across both TensorFlow and PyTorch allow for flexible experimentation while maintaining a consistent interface.

When selecting an on-policy algorithm, consider:
- TRPO or PPO for general-purpose policy optimization with good stability
- VPG for simplicity and when sample efficiency is less critical
- REPS or ERWR for problems where explicit constraints may be beneficial
- TNPG when computational efficiency is important

For more details about off-policy algorithms, see the [Off-Policy Algorithms](#3.2) page.

---

# Page: Off-Policy Algorithms

# Off-Policy Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/garage/np/algos/cem.py](src/garage/np/algos/cem.py)
- [src/garage/np/algos/cma_es.py](src/garage/np/algos/cma_es.py)
- [src/garage/tf/algos/ddpg.py](src/garage/tf/algos/ddpg.py)
- [src/garage/tf/algos/dqn.py](src/garage/tf/algos/dqn.py)
- [src/garage/tf/algos/npo.py](src/garage/tf/algos/npo.py)
- [src/garage/tf/algos/reps.py](src/garage/tf/algos/reps.py)
- [src/garage/tf/algos/td3.py](src/garage/tf/algos/td3.py)
- [src/garage/tf/algos/te_npo.py](src/garage/tf/algos/te_npo.py)
- [src/garage/torch/__init__.py](src/garage/torch/__init__.py)
- [src/garage/torch/_functions.py](src/garage/torch/_functions.py)
- [src/garage/torch/algos/bc.py](src/garage/torch/algos/bc.py)
- [src/garage/torch/algos/ddpg.py](src/garage/torch/algos/ddpg.py)
- [src/garage/torch/algos/dqn.py](src/garage/torch/algos/dqn.py)
- [src/garage/torch/algos/sac.py](src/garage/torch/algos/sac.py)
- [src/garage/torch/algos/td3.py](src/garage/torch/algos/td3.py)
- [src/garage/torch/modules/cnn_module.py](src/garage/torch/modules/cnn_module.py)
- [src/garage/torch/policies/discrete_qf_argmax_policy.py](src/garage/torch/policies/discrete_qf_argmax_policy.py)
- [src/garage/torch/policies/stochastic_policy.py](src/garage/torch/policies/stochastic_policy.py)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/fixtures/fixtures.py](tests/fixtures/fixtures.py)
- [tests/garage/envs/dm_control/test_dm_control_tf_policy.py](tests/garage/envs/dm_control/test_dm_control_tf_policy.py)
- [tests/garage/tf/algos/test_ddpg.py](tests/garage/tf/algos/test_ddpg.py)
- [tests/garage/tf/algos/test_erwr.py](tests/garage/tf/algos/test_erwr.py)
- [tests/garage/tf/algos/test_npo.py](tests/garage/tf/algos/test_npo.py)
- [tests/garage/tf/algos/test_ppo.py](tests/garage/tf/algos/test_ppo.py)
- [tests/garage/tf/algos/test_reps.py](tests/garage/tf/algos/test_reps.py)
- [tests/garage/tf/algos/test_tnpg.py](tests/garage/tf/algos/test_tnpg.py)
- [tests/garage/tf/algos/test_trpo.py](tests/garage/tf/algos/test_trpo.py)
- [tests/garage/tf/algos/test_vpg.py](tests/garage/tf/algos/test_vpg.py)
- [tests/garage/tf/baselines/test_baselines.py](tests/garage/tf/baselines/test_baselines.py)
- [tests/garage/tf/policies/test_categorical_policies.py](tests/garage/tf/policies/test_categorical_policies.py)
- [tests/garage/tf/policies/test_gaussian_policies.py](tests/garage/tf/policies/test_gaussian_policies.py)
- [tests/garage/tf/policies/test_policies.py](tests/garage/tf/policies/test_policies.py)
- [tests/garage/torch/algos/test_ddpg.py](tests/garage/torch/algos/test_ddpg.py)
- [tests/garage/torch/algos/test_dqn.py](tests/garage/torch/algos/test_dqn.py)
- [tests/garage/torch/test_functions.py](tests/garage/torch/test_functions.py)

</details>



This document details the off-policy reinforcement learning algorithms implemented in the Garage framework. Off-policy algorithms can learn from data collected using a different policy than the one being optimized, enabling reuse of past experiences. This contrasts with on-policy algorithms (covered in [On-Policy Algorithms](#3.1)), which require fresh samples from the current policy for each update.

## Overview of Off-Policy Learning

Off-policy algorithms in Garage share several core components:

1. **Replay Buffer**: Stores transitions (state, action, reward, next state) from past experiences
2. **Exploration Policy**: Strategy to encourage exploration of the environment
3. **Target Networks**: Separate networks providing stable learning targets
4. **Value Function Approximators**: Networks that estimate action values (Q-functions)

Sources:
- [src/garage/torch/algos/sac.py:19-65]()
- [src/garage/tf/algos/ddpg.py:15-62]()
- [src/garage/torch/algos/ddpg.py:18-66]()
- [src/garage/tf/algos/td3.py:19-66]()
- [src/garage/tf/algos/dqn.py:15-49]()

## Off-Policy Algorithm Architecture

The following diagram illustrates the general architecture of off-policy algorithms in Garage:

```mermaid
graph TD
    subgraph "Algorithm Components"
        policy["Policy Network"]
        qf["Q-Function Network(s)"]
        target_policy["Target Policy Network"]
        target_qf["Target Q-Function Network(s)"]
        replay_buffer["ReplayBuffer"]
        explorer["ExplorationPolicy"]
    end
    
    subgraph "Training Process"
        sampler["Sampler"]
        env["Environment"]
        optimization["Policy/Q-Function Optimization"]
        target_update["Target Network Updates"]
    end
    
    explorer -->|"uses"| policy
    sampler -->|"collects experiences with"| explorer
    sampler -->|"interacts with"| env
    sampler -->|"adds transitions to"| replay_buffer
    replay_buffer -->|"provides mini-batches for"| optimization
    optimization -->|"updates"| policy
    optimization -->|"updates"| qf
    policy -->|"soft update"| target_policy
    qf -->|"soft update"| target_qf
    target_policy -->|"provides stable targets for"| optimization
    target_qf -->|"provides stable targets for"| optimization
```

Sources:
- [src/garage/torch/algos/sac.py:188-233]()
- [src/garage/tf/algos/ddpg.py:135-241]()
- [src/garage/torch/algos/ddpg.py:131-177]()

## Off-Policy Training Flow

All off-policy algorithms in Garage follow a similar training process:

```mermaid
sequenceDiagram
    participant Trainer
    participant Algorithm
    participant Sampler
    participant ReplayBuffer
    participant Environment
    
    Trainer->>Algorithm: train(trainer)
    loop For each epoch
        Algorithm->>Sampler: obtain_episodes(batch_size)
        Sampler->>Environment: step(action)
        Environment-->>Sampler: next_observation, reward, done, info
        Sampler-->>Algorithm: episodes
        Algorithm->>ReplayBuffer: add_episode_batch(episodes)
        
        loop For n_train_steps
            Algorithm->>ReplayBuffer: sample_transitions(buffer_batch_size)
            ReplayBuffer-->>Algorithm: batch of transitions
            Algorithm->>Algorithm: optimize_policy(transitions)
        end
        
        Algorithm->>Algorithm: update_target_networks()
        Algorithm->>Trainer: report_performance_metrics()
    end
```

Sources:
- [src/garage/torch/algos/sac.py:188-233]()
- [src/garage/tf/algos/ddpg.py:269-302]()
- [src/garage/torch/algos/ddpg.py:142-174]()
- [src/garage/tf/algos/td3.py:286-319]()

## Core Algorithms

### DQN (Deep Q-Network)

DQN is a value-based method that approximates the Q-function with a neural network. It's used for environments with discrete action spaces.

**Key Features:**
- Experience replay to break correlations in the data
- Target network for stable learning targets
- Optional double Q-learning to reduce overestimation bias

```mermaid
classDiagram
    class DQN {
        +env_spec
        +policy
        +qf
        +replay_buffer
        +_target_qf
        +train(trainer)
        -_train_once(itr, episodes)
        -_optimize_policy()
    }
    
    class DiscreteQFArgmaxPolicy {
        +forward(observations)
        +get_action(observation)
    }
    
    class DiscreteMLPQFunction {
        +forward(observations)
    }
    
    DQN --> DiscreteQFArgmaxPolicy : uses
    DQN --> DiscreteMLPQFunction : trains
    DQN --> "copy of" DiscreteMLPQFunction : as target network
```

Sources:
- [src/garage/tf/algos/dqn.py:15-305]()
- [src/garage/torch/algos/dqn.py:17-362]()
- [src/garage/torch/policies/discrete_qf_argmax_policy.py:1-67]()

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an actor-critic algorithm for continuous action spaces that learns a deterministic policy.

**Key Features:**
- Deterministic policy (actor) that selects actions
- Q-function (critic) that evaluates state-action pairs
- Target networks for both actor and critic
- Exploration through added noise (typically Ornstein-Uhlenbeck)

```mermaid
classDiagram
    class DDPG {
        +env_spec
        +policy
        +qf
        +replay_buffer
        +_target_policy
        +_target_qf
        +train(trainer)
        -train_once(itr, episodes)
        -optimize_policy(samples_data)
        -update_target()
    }
    
    class DeterministicMLPPolicy {
        +forward(observations)
        +get_action(observation)
    }
    
    class ContinuousMLPQFunction {
        +forward(observations, actions)
    }
    
    class AddOrnsteinUhlenbeckNoise {
        +get_action(observation)
    }
    
    DDPG --> DeterministicMLPPolicy : trains
    DDPG --> ContinuousMLPQFunction : trains
    DDPG --> "copy of" DeterministicMLPPolicy : as target_policy 
    DDPG --> "copy of" ContinuousMLPQFunction : as target_qf
    AddOrnsteinUhlenbeckNoise -->|"wraps"| DeterministicMLPPolicy
```

Sources:
- [src/garage/tf/algos/ddpg.py:15-384]()
- [src/garage/torch/algos/ddpg.py:18-285]()
- [tests/garage/tf/algos/test_ddpg.py:1-161]()

### TD3 (Twin Delayed Deep Deterministic Policy Gradient)

TD3 improves upon DDPG with three key modifications to address function approximation errors.

**Key Features:**
- Twin Q-networks to reduce overestimation bias
- Delayed policy updates to reduce variance
- Target policy smoothing by adding noise to target actions
- Same actor-critic architecture as DDPG

```mermaid
classDiagram
    class TD3 {
        +env_spec
        +policy
        +qf1
        +qf2
        +replay_buffer
        +_target_policy
        +_target_qf1
        +_target_qf2
        +train(trainer)
        -_train_once(itr, episodes)
        -_optimize_policy(itr)
    }
    
    class DeterministicMLPPolicy {
        +forward(observations)
    }
    
    class ContinuousMLPQFunction {
        +forward(observations, actions)
    }
    
    TD3 --> DeterministicMLPPolicy : trains
    TD3 --> "QF1" ContinuousMLPQFunction : trains
    TD3 --> "QF2" ContinuousMLPQFunction : trains
    TD3 --> "copy of" DeterministicMLPPolicy : as target_policy
    TD3 --> "copy of QF1" ContinuousMLPQFunction : as target_qf1
    TD3 --> "copy of QF2" ContinuousMLPQFunction : as target_qf2
```

Sources:
- [src/garage/tf/algos/td3.py:1-417]()
- [src/garage/torch/algos/td3.py:1-398]()

### SAC (Soft Actor-Critic)

SAC is an entropy-regularized algorithm that optimizes a stochastic policy to maximize both expected return and entropy.

**Key Features:**
- Stochastic policy with entropy regularization
- Automatic temperature tuning to balance exploration and exploitation
- Twin Q-networks to mitigate overestimation bias
- Off-policy learning from replay buffer experiences

```mermaid
classDiagram
    class SAC {
        +env_spec
        +policy
        +_qf1
        +_qf2
        +replay_buffer
        +_target_qf1
        +_target_qf2
        +_log_alpha
        +train(trainer)
        -train_once(itr, episodes)
        -optimize_policy(samples_data)
        -_actor_objective()
        -_critic_objective()
        -_update_targets()
    }
    
    class GaussianMLPPolicy {
        +forward(observations)
        +get_action(observation)
    }
    
    class ContinuousMLPQFunction {
        +forward(observations, actions)
    }
    
    SAC --> GaussianMLPPolicy : trains
    SAC --> "QF1" ContinuousMLPQFunction : trains
    SAC --> "QF2" ContinuousMLPQFunction : trains
    SAC --> "copy of QF1" ContinuousMLPQFunction : as target_qf1
    SAC --> "copy of QF2" ContinuousMLPQFunction : as target_qf2
```

Sources:
- [src/garage/torch/algos/sac.py:19-592]()

## Implementation Details

### Replay Buffer

All off-policy algorithms use a replay buffer to store and sample transitions.

```mermaid
graph TD
    subgraph "ReplayBuffer"
        add["add_episode_batch(episodes)"]
        sample["sample_transitions(batch_size)"]
        storage["Transition Storage"]
    end
    
    episodes["EpisodeBatch"] -->|"processed into transitions"| add
    add -->|"stores"| storage
    storage -->|"provides random samples"| sample
    sample -->|"returns"| batch["Batch of transitions"]
```

Sources:
- [src/garage/torch/algos/sac.py:214-222]()
- [src/garage/torch/algos/ddpg.py:184-185]()
- [src/garage/tf/algos/td3.py:375-376]()
- [src/garage/tf/algos/dqn.py:243-248]()

### Target Network Updates

Off-policy algorithms use target networks that are slowly updated from the main networks using a soft update rule:

```python
# Common pattern for target network updates (pseudocode)
target_param = (1 - tau) * target_param + tau * param
```

The implementation in Garage:

```mermaid
graph TD
    subgraph "Target Network Update"
        tau["Target Update Rate (tau)"]
        current["Current Network Parameters"]
        target["Target Network Parameters"]
        update["target_param = (1-tau)*target_param + tau*current_param"]
    end
    
    tau -->|"controls update speed"| update
    current -->|"source weights"| update
    update -->|"updates"| target
```

Sources:
- [src/garage/torch/algos/sac.py:446-447]()
- [src/garage/torch/algos/ddpg.py:278-284]()
- [src/garage/torch/_functions.py:284-302]()

### Policy Optimization

Each algorithm has its unique optimization objective:

**DQN**: Minimize the squared TD error
```
loss = (Q(s,a) - (r + γ * max_a' Q_target(s',a')))²
```

**DDPG/TD3**: Maximize expected Q-values for the policy
```
policy_loss = -mean(Q(s, π(s)))
```

**SAC**: Maximize expected Q-values and entropy
```
policy_loss = -mean(Q(s, a) - α * log_prob(a|s))  where a ~ π(·|s)
```

Sources:
- [src/garage/torch/algos/sac.py:344-351]()
- [src/garage/torch/algos/ddpg.py:264-267]()
- [src/garage/tf/algos/td3.py:212-214]()
- [src/garage/tf/algos/dqn.py:167-170]()

## Algorithm Comparison

| Algorithm | Action Space | Policy Type | Key Innovations |
|-----------|--------------|-------------|----------------|
| DQN | Discrete | Implicit/Argmax | Experience replay, target networks, double Q-learning |
| DDPG | Continuous | Deterministic | Actor-critic architecture, target policy networks |
| TD3 | Continuous | Deterministic | Twin Q-networks, delayed policy updates, target smoothing |
| SAC | Continuous | Stochastic (Gaussian) | Entropy maximization, automatic temperature tuning |

Sources:
- [src/garage/torch/algos/sac.py:19-35]()
- [src/garage/tf/algos/ddpg.py:15-23]()
- [src/garage/tf/algos/td3.py:19-24]()
- [src/garage/tf/algos/dqn.py:15-23]()

## Performance Considerations

Several factors affect the performance of off-policy algorithms:

1. **Minimum Buffer Size**: Algorithms typically start policy optimization only after collecting a minimum number of samples
   ```python
   # Pattern seen in implementation
   if replay_buffer.n_transitions_stored >= min_buffer_size:
       # Start training
   ```

2. **Batch Size**: The number of transitions sampled from the replay buffer for each optimization step
   ```python
   # Pattern seen in implementation
   samples = replay_buffer.sample_transitions(buffer_batch_size)
   ```

3. **Target Update Rate**: Controls how quickly target networks track the main networks
   ```python
   # Pattern seen in implementation
   target_update_tau = 0.005  # Typical value for SAC
   ```

4. **Exploration Strategy**: Crucial for gathering diverse experiences
   ```python
   # Pattern seen in implementation
   exploration_policy = AddOrnsteinUhlenbeckNoise(env.spec, policy, sigma=0.2)  # For DDPG/TD3
   ```

Sources:
- [src/garage/torch/algos/sac.py:205-209]()
- [src/garage/torch/algos/ddpg.py:164-166]()
- [src/garage/tf/algos/td3.py:309-317]()
- [src/garage/tf/algos/dqn.py:245-247]()
- [tests/garage/torch/algos/test_dqn.py:39-44]()

## Learning From Experience

Off-policy algorithms excel at sample efficiency by learning from stored experiences. The diagram below illustrates this process:

```mermaid
graph TD
    subgraph "Experience Collection"
        explore["Exploration Policy"]
        env["Environment"]
        buffer["Replay Buffer"]
    end

    subgraph "Learning Process"
        sample["Sample Mini-batch"]
        compute["Compute TD Targets"]
        optimize["Optimize Networks"]
        update["Update Target Networks"]
    end

    explore -->|"interact with"| env
    env -->|"provide transitions"| buffer
    buffer -->|"provide random samples"| sample
    sample -->|"feed into"| compute
    compute -->|"provide learning targets"| optimize
    optimize -->|"improve"| explore
    optimize -->|"periodically"| update
```

Sources:
- [src/garage/torch/algos/sac.py:188-233]()
- [src/garage/tf/algos/ddpg.py:269-302]()
- [src/garage/torch/algos/ddpg.py:142-174]()
- [src/garage/tf/algos/td3.py:286-319]()
- [src/garage/tf/algos/dqn.py:193-230]()

Off-policy algorithms provide powerful tools for solving complex reinforcement learning problems, especially when sample efficiency is important. By selecting the appropriate algorithm for your task and tuning its hyperparameters, you can achieve strong performance across a wide range of environments.

---

# Page: Meta-RL Algorithms

# Meta-RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/garage_benchmarks/run_benchmarks.py](benchmarks/src/garage_benchmarks/run_benchmarks.py)
- [src/garage/torch/algos/__init__.py](src/garage/torch/algos/__init__.py)
- [src/garage/torch/algos/maml.py](src/garage/torch/algos/maml.py)
- [src/garage/torch/algos/pearl.py](src/garage/torch/algos/pearl.py)
- [src/garage/torch/algos/ppo.py](src/garage/torch/algos/ppo.py)
- [src/garage/torch/algos/trpo.py](src/garage/torch/algos/trpo.py)
- [src/garage/torch/algos/vpg.py](src/garage/torch/algos/vpg.py)
- [src/garage/torch/optimizers/differentiable_sgd.py](src/garage/torch/optimizers/differentiable_sgd.py)
- [tests/garage/torch/algos/test_pearl.py](tests/garage/torch/algos/test_pearl.py)
- [tests/garage/torch/algos/test_ppo.py](tests/garage/torch/algos/test_ppo.py)
- [tests/garage/torch/algos/test_trpo.py](tests/garage/torch/algos/test_trpo.py)
- [tests/garage/torch/algos/test_vpg.py](tests/garage/torch/algos/test_vpg.py)
- [tests/integration_tests/test_examples.py](tests/integration_tests/test_examples.py)

</details>



## Purpose and Scope

This document provides an overview of the Meta-Reinforcement Learning (Meta-RL) algorithms implemented in the Garage framework. Meta-RL algorithms are designed to learn policies that can quickly adapt to new tasks with minimal additional training. The page covers the key Meta-RL algorithms in Garage, their architecture, components, and usage patterns. For standard RL algorithms, see [On-Policy Algorithms](#3.1) and [Off-Policy Algorithms](#3.2).

## Introduction to Meta-RL

Meta-RL addresses the challenge of sample efficiency in reinforcement learning by enabling an agent to leverage experience across multiple tasks to quickly adapt to new, unseen tasks. Unlike standard RL algorithms that train a policy for a single task, Meta-RL algorithms learn a meta-policy that encodes knowledge across a distribution of tasks.

```mermaid
graph TD
    subgraph "Meta-RL Approach"
        A["Meta-Training Phase"] --> |"Learning to learn"| B["Meta-Policy"]
        B --> |"Quick adaptation"| C["Task-Specific Policy"]
        D["Task Distribution"] --> A
    end
```

Sources: `src/garage/torch/algos/maml.py`, `src/garage/torch/algos/pearl.py`

## Meta-RL Algorithms in Garage

Garage implements several state-of-the-art Meta-RL algorithms:

| Algorithm | Description | Framework | Path |
|-----------|-------------|-----------|------|
| MAML | Model-Agnostic Meta-Learning | PyTorch | `src/garage/torch/algos/maml.py` |
| PEARL | Probabilistic Embeddings for Actor-Critic RL | PyTorch | `src/garage/torch/algos/pearl.py` |
| RL² | Recurrent Meta-Learning | TensorFlow | Not in provided files |
| MT-PPO | Multi-Task Proximal Policy Optimization | PyTorch | Referenced in tests |
| MT-TRPO | Multi-Task Trust Region Policy Optimization | PyTorch | Referenced in tests |
| MT-SAC | Multi-Task Soft Actor-Critic | PyTorch | Referenced in tests |

The meta-RL algorithms integrate with the core Garage framework as shown below:

```mermaid
graph LR
    subgraph "Core Framework"
        Trainer["Trainer/TFTrainer"]
        Experiment["Experiment System"]
        Sampler["Samplers"]
    end
    
    subgraph "Meta-RL Algorithms"
        MetaAlgo["Meta-RL Algorithm"] --> TaskSampler["Task Sampler"]
        MetaAlgo --> MetaEvaluator["Meta Evaluator"]
        MetaAlgo --> InnerAlgo["Inner RL Algorithm"]
        
        MAML --> |"inherits"| MetaAlgo
        PEARL --> |"inherits"| MetaAlgo
        RL2 --> |"inherits"| MetaAlgo
        MT["Multi-Task Algorithms"] --> |"inherits"| MetaAlgo
    end
    
    Trainer --> MetaAlgo
    MetaAlgo --> Sampler
    Experiment --> MetaAlgo
```

Sources: `src/garage/torch/algos/__init__.py`, `tests/integration_tests/test_examples.py`

## MAML (Model-Agnostic Meta-Learning)

MAML is a meta-learning technique that allows for rapid adaptation to new tasks through gradient-based optimization. The key insight is to find parameters that can be quickly adapted to new tasks with just a few gradient steps.

### Architecture and Components

```mermaid
graph TD
    subgraph "MAML Framework"
        M["MAML"] --> IA["Inner Algorithm (VPG/PPO/TRPO)"]
        M --> TS["Task Sampler"]
        M --> ME["Meta Evaluator"]
        M --> IO["Inner Optimizer"]
        M --> MO["Meta Optimizer"]
    end
    
    subgraph "Training Process"
        S1["Sample Tasks"] --> S2["Inner Loop Adaptation"]
        S2 --> S3["Evaluate Adapted Policies"]
        S3 --> S4["Meta-Update"]
        S4 --> S1
    end
```

MAML in Garage is implemented as a class that wraps around an inner RL algorithm (typically VPG, PPO, or TRPO). It performs:

1. **Inner Loop Adaptation**: Adapts policy parameters to specific tasks using gradient descent
2. **Meta Optimization**: Updates the initial policy parameters to optimize performance across tasks after adaptation

Key components:

- **Inner Algorithm**: Base RL algorithm (VPG, PPO, TRPO) used for task adaptation
- **Task Sampler**: Provides tasks for meta-training
- **Inner Optimizer**: Typically a differentiable SGD for the inner loop updates
- **Meta Optimizer**: Optimizes the initial policy parameters

### Implementation Details

The MAML class is implemented in [src/garage/torch/algos/maml.py:21-531](). The core methods include:

- `train()`: Manages the meta-training process
- `_train_once()`: Performs one meta-update iteration
- `_adapt()`: Performs the inner loop adaptation for a single task
- `_meta_optimize()`: Updates the initial policy parameters
- `adapt_policy()`: Public method to adapt a policy to a new task during meta-testing

MAML uses `DifferentiableSGD` from [src/garage/torch/optimizers/differentiable_sgd.py:9-69]() for the inner loop optimization, which allows gradients to flow through the adaptation process.

### Usage Example

Garage provides examples of MAML with different inner algorithms:

- MAML with TRPO: `src/garage/examples/torch/maml_trpo_half_cheetah_dir.py`
- MAML with PPO: `src/garage/examples/torch/maml_ppo_half_cheetah_dir.py`
- MAML with VPG: `src/garage/examples/torch/maml_vpg_half_cheetah_dir.py`

Sources: `src/garage/torch/algos/maml.py`, `src/garage/torch/optimizers/differentiable_sgd.py`, `tests/integration_tests/test_examples.py`

## PEARL (Probabilistic Embeddings for Actor-Critic RL)

PEARL is an off-policy meta-RL algorithm that uses a latent context variable to encode task information. It combines off-policy RL with probabilistic encoder networks for efficient meta-learning.

### Architecture and Components

```mermaid
graph TD
    subgraph "PEARL Framework"
        P["PEARL"] --> CC["Context Conditioning"]
        P --> EC["Encoder"]
        P --> SAC["SAC Components (QF1, QF2, VF)"]
        P --> RB["Replay Buffers"]
        
        EC --> Z["Latent Context z"]
        Z --> PI["Policy"]
        Z --> Q["Q-Functions"]
        Z --> V["Value Function"]
    end
    
    subgraph "Context Encoder"
        Obs["Observations"] --> Enc["Encoder Network"]
        Acts["Actions"] --> Enc
        Rews["Rewards"] --> Enc
        Enc --> Post["Posterior q(z|c)"]
    end
```

PEARL leverages a probabilistic encoder to extract task-specific information from experience and condition a policy on this information, allowing for rapid adaptation to new tasks.

Key components:

- **Context Encoder**: Encodes task-relevant information into a latent variable z
- **Context-Conditioned Policy**: Policy conditioned on the latent context
- **Off-Policy Learning**: Uses SAC-style components (dual Q-functions, value function)
- **Replay Buffers**: Task-specific replay buffers for experience storage

### Implementation Details

The PEARL class is implemented in [src/garage/torch/algos/pearl.py:24-691](). The core methods include:

- `train()`: Manages the meta-training process
- `_train_once()`: Performs one training iteration
- `_optimize_policy()`: Updates policy and value function parameters
- `_sample_context()`: Samples context from replay buffers for tasks
- `adapt_policy()`: Adapts a policy to a new task during meta-testing

PEARL also includes a custom worker class `PEARLWorker` for sampling with context accumulation.

### Usage Example

Garage provides examples of PEARL:

- `src/garage/examples/torch/pearl_half_cheetah_vel.py`
- `src/garage/examples/torch/pearl_metaworld_ml1_push.py`

Sources: `src/garage/torch/algos/pearl.py`, `tests/garage/torch/algos/test_pearl.py`

## Multi-Task RL Algorithms

Garage implements multi-task variants of standard RL algorithms, which can be considered a form of meta-RL where tasks are known in advance.

```mermaid
graph TD
    subgraph "Multi-Task RL Framework"
        MT["Multi-Task Algorithm"] --> TSP["Task-Specific Policies"]
        MT --> SRP["Shared Representation"]
        MT --> T["Task Identifiers"]
    end
    
    subgraph "Variants"
        MT --> MTPPO["MT-PPO"]
        MT --> MTTRPO["MT-TRPO"]
        MT --> MTSAC["MT-SAC"]
    end
```

Multi-task RL algorithms in Garage include:

1. **MT-PPO**: Multi-task variant of Proximal Policy Optimization
2. **MT-TRPO**: Multi-task variant of Trust Region Policy Optimization
3. **MT-SAC**: Multi-task variant of Soft Actor-Critic

These algorithms train a policy that can perform well across multiple tasks, typically using a task identifier or embedding as additional input.

Sources: `tests/integration_tests/test_examples.py`

## Meta-RL Training and Evaluation Workflow

The following diagram illustrates the general workflow for training and evaluating Meta-RL algorithms in Garage:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Trainer as "Trainer"
    participant MetaAlgo as "Meta-RL Algorithm"
    participant TaskSampler as "Task Sampler"
    participant MetaEval as "Meta Evaluator"
    participant Sampler as "Sampler"
    
    User->>MetaAlgo: Initialize(policy, inner_algo, task_sampler)
    User->>Trainer: Setup(meta_algo)
    User->>Trainer: Train(n_epochs)
    
    loop For each epoch
        Trainer->>MetaAlgo: Train step
        MetaAlgo->>TaskSampler: Sample tasks
        
        loop For each task
            MetaAlgo->>MetaAlgo: Initialize policy
            MetaAlgo->>Sampler: Collect samples
            MetaAlgo->>MetaAlgo: Adapt policy (inner update)
            MetaAlgo->>Sampler: Collect samples with adapted policy
        end
        
        MetaAlgo->>MetaAlgo: Compute meta-objective
        MetaAlgo->>MetaAlgo: Update meta-parameters
        MetaAlgo->>MetaEval: Evaluate
        
        MetaEval->>TaskSampler: Sample test tasks
        
        loop For each test task
            MetaEval->>MetaAlgo: get_exploration_policy()
            MetaEval->>Sampler: Collect exploration episodes
            MetaEval->>MetaAlgo: adapt_policy(exploration_policy, episodes)
            MetaEval->>Sampler: Evaluate adapted policy
        end
        
        MetaEval->>MetaAlgo: Return metrics
    end
    
    Trainer->>User: Return results
```

Sources: `src/garage/torch/algos/maml.py`, `src/garage/torch/algos/pearl.py`

## Key Interfaces for Meta-RL

Meta-RL algorithms in Garage implement several key interfaces:

### Meta-Learning Interface

```python
# Key methods in meta-learning interface
get_exploration_policy()  # Returns a policy for exploration before adaptation
adapt_policy(exploration_policy, exploration_episodes)  # Adapts policy to a task
```

These methods enable meta-testing and are implemented by all Meta-RL algorithms in Garage.

### Algorithm Training

```python
# Training methods
train(trainer)  # Main training loop
_train_once(trainer, ...)  # Single training iteration
```

### Task Sampling and Adaptation

```python
# Task sampling and adaptation
_obtain_samples(trainer, ...)  # Collect samples from tasks
_adapt(batch_samples, ...)  # Adapt policy to specific task (MAML)
_sample_context(indices)  # Sample context from task replay buffers (PEARL)
```

Sources: `src/garage/torch/algos/maml.py`, `src/garage/torch/algos/pearl.py`

## Implementing Custom Meta-RL Algorithms

To implement a custom Meta-RL algorithm in Garage, you should:

1. Extend the appropriate base class (typically `MetaRLAlgorithm` for PEARL or implement a similar pattern to MAML)
2. Implement the meta-learning interface methods (`get_exploration_policy`, `adapt_policy`)
3. Implement the training loop that handles task sampling, adaptation, and meta-updates
4. Ensure compatibility with Garage's `Trainer` and `MetaEvaluator`

The key challenge in implementing Meta-RL algorithms is correctly handling the dual optimization: the inner loop for task adaptation and the outer loop for meta-optimization.

Sources: `src/garage/torch/algos/maml.py`, `src/garage/torch/algos/pearl.py`

---

# Page: Environment Integration

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/user/custom_worker.md](docs/user/custom_worker.md)
- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/implement_algo.md](docs/user/implement_algo.md)
- [docs/user/implement_env.md](docs/user/implement_env.md)
- [docs/user/implement_env.rst](docs/user/implement_env.rst)
- [docs/user/implement_worker.md](docs/user/implement_worker.md)
- [docs/user/installation.rst](docs/user/installation.rst)
- [docs/user/setting_up_your_development_environment.md](docs/user/setting_up_your_development_environment.md)
- [docs/user/testing.md](docs/user/testing.md)
- [docs/user/training_a_policy.md](docs/user/training_a_policy.md)
- [readthedocs.yml](readthedocs.yml)
- [src/garage/envs/bullet/__init__.py](src/garage/envs/bullet/__init__.py)
- [src/garage/envs/bullet/bullet_env.py](src/garage/envs/bullet/bullet_env.py)
- [src/garage/envs/gym_env.py](src/garage/envs/gym_env.py)
- [tests/garage/envs/bullet/__init__.py](tests/garage/envs/bullet/__init__.py)
- [tests/garage/envs/bullet/test_bullet_env.py](tests/garage/envs/bullet/test_bullet_env.py)
- [tests/garage/envs/test_gym_env.py](tests/garage/envs/test_gym_env.py)
- [tests/garage/tf/envs/test_gym_base.py](tests/garage/tf/envs/test_gym_base.py)
- [tests/helpers.py](tests/helpers.py)

</details>



This page explains how Garage integrates with external reinforcement learning environments and how to use different environment types within the framework. Environment integration is a critical component of Garage, as it provides the interface between reinforcement learning algorithms and the simulation environments they interact with.

Garage abstracts environment interfaces using the `Environment` class, which provides a uniform API for all supported environment types. This allows algorithms to work consistently regardless of the underlying environment implementation.

For information about creating custom environments, see [Custom Environments](#4.2). For details on environment wrappers, see [Environment Wrappers](#4.1).

## Environment Interface

At the core of Garage's environment integration is the `Environment` interface, which standardizes how algorithms interact with environments.

```mermaid
classDiagram
    class Environment {
        +observation_space
        +action_space
        +spec
        +render_modes
        +reset() Observation, Dict
        +step(action) EnvStep
        +render(mode) Object
        +visualize() None
        +close() None
    }
```

All environment implementations in Garage must adhere to this interface, which consists of:

- **Properties**:
  - `observation_space`: Defines the structure and bounds of observations
  - `action_space`: Defines the structure and bounds of actions
  - `spec`: Environment specifications (combining the spaces and max episode length)
  - `render_modes`: Supported visualization modes

- **Methods**:
  - `reset()`: Resets the environment to an initial state, returning the first observation and episode info
  - `step(action)`: Takes an action and returns an `EnvStep` (observation, reward, done, info)
  - `render(mode)`: Renders the environment in the specified mode
  - `visualize()`: Creates a visualization of the environment
  - `close()`: Closes the environment and releases resources

Sources: [src/garage/envs/gym_env.py:62-394]()

## Supported Environment Types

Garage integrates with several popular environment libraries through environment wrapper classes.

```mermaid
graph TD
    subgraph "Environment Interface"
        Environment["garage.Environment"]
    end
    
    subgraph "Environment Wrappers"
        GymEnv["garage.envs.GymEnv"]
        BulletEnv["garage.envs.bullet.BulletEnv"]
        DmControlEnv["garage.envs.DmControlEnv"]
        MetaWorldEnv["garage.envs.MetaWorldEnv"]
    end
    
    subgraph "External Environments"
        Gym["OpenAI Gym"]
        Bullet["PyBullet"]
        DmControl["DeepMind Control"]
        MetaWorld["Meta-World"]
    end
    
    Environment --> GymEnv
    Environment --> DmControlEnv
    Environment --> MetaWorldEnv
    GymEnv --> BulletEnv
    
    GymEnv -.-> Gym
    BulletEnv -.-> Bullet
    DmControlEnv -.-> DmControl
    MetaWorldEnv -.-> MetaWorld
```

### Gym Environments

The most common environment type is the OpenAI Gym environment, which is wrapped using the `GymEnv` class. This wrapper provides compatibility with the vast ecosystem of Gym-based environments.

```python
from garage.envs import GymEnv

# Create from environment name
env = GymEnv('CartPole-v1')

# Or directly from a gym.Env instance
import gym
gym_env = gym.make('CartPole-v1')
env = GymEnv(gym_env)
```

Sources: [src/garage/envs/gym_env.py:62-394](), [docs/user/implement_env.rst:10-21]()

### PyBullet Environments

PyBullet environments, which are physics-based simulation environments, are supported through the `BulletEnv` class, which extends `GymEnv` with PyBullet-specific functionality.

```python
from garage.envs import GymEnv

# GymEnv automatically detects Bullet environments and returns a BulletEnv
env = GymEnv('HalfCheetahBulletEnv-v0')
```

When you create a `GymEnv` with a PyBullet environment, the `GymEnv` class automatically detects it and returns a `BulletEnv` instance instead.

Sources: [src/garage/envs/gym_env.py:83-113](), [src/garage/envs/bullet/bullet_env.py:22-147]()

### DeepMind Control Environments

DeepMind Control Suite environments are supported through the `DmControlEnv` wrapper.

```python
from garage.envs.dm_control import DmControlEnv

env = DmControlEnv(domain_name='cartpole', task_name='balance')
```

### MetaWorld Environments

Garage also supports MetaWorld environments for meta-reinforcement learning research.

## Environment Integration Flow

The following diagram illustrates how environments are integrated into the reinforcement learning training loop in Garage:

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant Algorithm as "RL Algorithm"
    participant Sampler as "Sampler"
    participant Worker as "Worker"
    participant Policy as "Policy"
    participant Environment as "Environment"
    
    Trainer->>Algorithm: train_once()
    Algorithm->>Sampler: obtain_samples()
    Sampler->>Worker: rollout()
    Worker->>Environment: reset()
    Environment-->>Worker: initial_observation, episode_info
    
    loop Each Step in Episode
        Worker->>Policy: get_action(observation)
        Policy-->>Worker: action
        Worker->>Environment: step(action)
        Environment-->>Worker: EnvStep(observation, reward, step_type, env_info)
        alt if step_type is TERMINAL or TIMEOUT
            Worker->>Sampler: Return EpisodeBatch
            Sampler->>Algorithm: Return samples
            break
        end
    end
    
    Algorithm->>Policy: Update policy using samples
    Algorithm->>Trainer: Return training metrics
```

Sources: [docs/user/experiments.rst:20-28]()

## Environment Spaces and Specs

Garage uses a library called `akro` to represent action and observation spaces, which is an extension of OpenAI Gym's space API. When you wrap an environment, the Gym spaces are automatically converted to `akro` spaces.

```mermaid
graph TD
    subgraph "Garage Specs"
        EnvSpec["EnvSpec"]
    end
    
    subgraph "Akro Spaces"
        AkroBox["akro.Box"]
        AkroDiscrete["akro.Discrete"]
        AkroTuple["akro.Tuple"]
        AkroDictSpace["akro.Dict"]
        AkroImage["akro.Image"]
    end
    
    subgraph "Gym Spaces"
        GymBox["gym.spaces.Box"]
        GymDiscrete["gym.spaces.Discrete"]
        GymTuple["gym.spaces.Tuple"]
        GymDict["gym.spaces.Dict"]
    end
    
    EnvSpec --> AkroBox
    EnvSpec --> AkroDiscrete
    EnvSpec --> AkroTuple
    EnvSpec --> AkroDictSpace
    
    GymBox -.->|converted to| AkroBox
    GymDiscrete -.->|converted to| AkroDiscrete
    GymTuple -.->|converted to| AkroTuple
    GymDict -.->|converted to| AkroDictSpace
    GymBox -.->|with is_image=True| AkroImage
```

The `EnvSpec` class combines the action and observation spaces with other environment specifications, such as the maximum episode length.

Key points about environment spaces:
- `akro.Box`: Represents continuous spaces with lower and upper bounds
- `akro.Discrete`: Represents discrete spaces with a finite number of possible values
- `akro.Image`: Represents image observations (normalized pixel values)
- Spaces define the structure of both observations and actions

Sources: [src/garage/envs/gym_env.py:155-160]()

## Using Environments in Experiments

Here's a typical pattern for using environments in Garage experiments:

```python
from garage import wrap_experiment
from garage.envs import GymEnv
from garage.experiment import Trainer
from garage.sampler import LocalSampler

@wrap_experiment
def my_experiment(ctxt=None):
    trainer = Trainer(ctxt)
    env = GymEnv('CartPole-v1')
    
    # Create policy, algorithm, etc.
    policy = ...
    sampler = LocalSampler(
        agents=policy,
        envs=env,
        max_episode_length=env.spec.max_episode_length
    )
    algo = ...
    
    trainer.setup(algo, env)
    trainer.train(n_epochs=100, batch_size=4000)
```

When using TensorFlow, you would use `TFTrainer` instead:

```python
with TFTrainer(ctxt) as trainer:
    # Same as above
```

Sources: [docs/user/experiments.rst:30-90](), [docs/user/training_a_policy.md:37-41]()

## Environment Serialization

Garage implements serialization (pickling) support for environments to enable experiment snapshots and resuming training. This requires special handling for environments with non-serializable components (like rendering viewers or physics server connections).

The `GymEnv` and `BulletEnv` classes implement custom `__getstate__` and `__setstate__` methods to handle serialization and deserialization properly.

For `GymEnv`:
- When serialized, rendering viewers are temporarily removed
- When deserialized, the environment is recreated from its parameters

For `BulletEnv`:
- Serialization stores constructor arguments
- Deserialization creates a new connection to the PyBullet physics server

Sources: [src/garage/envs/gym_env.py:337-371](), [src/garage/envs/bullet/bullet_env.py:81-147]()

## Time Limits and Episode Termination

Garage enhances the environment interface with standardized handling of episode termination, including:

- Natural termination (the environment reaches a terminal state)
- Time limit termination (the maximum episode length is reached)

The `StepType` enum is used to indicate the type of step:
- `FIRST`: First step after reset
- `MID`: Middle step of an episode
- `TERMINAL`: Terminal step (environment termination)
- `TIMEOUT`: Time limit reached

This information is included in the `EnvStep` returned by the `step()` method, allowing algorithms to distinguish between natural termination and timeout.

Sources: [src/garage/envs/gym_env.py:204-274]()

## Creating Custom Environment Wrappers

If you need to integrate a new environment type with Garage, you can create a custom environment wrapper. The most common approach is to:

1. Inherit from `garage.Environment` or `garage.envs.GymEnv`
2. Implement the required properties and methods
3. Handle serialization if needed

Key points for implementation:
- Convert native spaces to `akro` spaces
- Implement the `reset()` and `step()` methods
- Manage environment resources properly in `close()`
- Implement `__getstate__` and `__setstate__` if needed for serialization

Sources: [docs/user/implement_env.rst:21-48](), [docs/user/implement_env.md:48-94]()

## Implementing a New Environment from Scratch

You can also implement a completely new environment for Garage from scratch:

1. Create a class that inherits from `garage.Environment`
2. Define observation and action spaces using `akro`
3. Implement the required methods and properties
4. Implement the environment dynamics in `step()`

```python
import akro
import numpy as np
from garage import Environment, EnvSpec, EnvStep, StepType

class MyCustomEnv(Environment):
    def __init__(self, max_episode_length=100):
        self._step_cnt = None
        self._state = None
        self._max_episode_length = max_episode_length
        
    @property
    def observation_space(self):
        return akro.Box(low=-np.inf, high=np.inf, shape=(4,))
        
    @property
    def action_space(self):
        return akro.Discrete(2)
        
    @property
    def spec(self):
        return EnvSpec(
            action_space=self.action_space,
            observation_space=self.observation_space,
            max_episode_length=self._max_episode_length
        )
        
    @property
    def render_modes(self):
        return ['human', 'rgb_array']
        
    def reset(self):
        self._step_cnt = 0
        self._state = np.random.uniform(-0.1, 0.1, size=(4,))
        return np.copy(self._state), {}
        
    def step(self, action):
        # Implement environment dynamics
        # ...
        
        reward = ...
        done = ...
        
        self._step_cnt += 1
        
        if done:
            step_type = StepType.TERMINAL
        elif self._step_cnt >= self._max_episode_length:
            step_type = StepType.TIMEOUT
        else:
            step_type = StepType.MID
            
        return EnvStep(
            env_spec=self.spec,
            action=action,
            reward=reward,
            observation=np.copy(self._state),
            env_info={},
            step_type=step_type
        )
        
    def render(self, mode):
        if mode == 'human':
            # Render to screen
            pass
        elif mode == 'rgb_array':
            # Return RGB array
            pass
            
    def visualize(self):
        # Enable visualization
        pass
        
    def close(self):
        # Clean up resources
        pass
```

Sources: [docs/user/implement_env.rst:51-159](), [docs/user/implement_env.md:96-276]()

## Testing Environments

When developing custom environments or environment wrappers, it's important to test them thoroughly. Garage provides helper functions for testing environments:

- `step_env`: Simulates stepping through an environment
- `step_env_with_gym_quirks`: Handles gym-specific testing behaviors

Example test:

```python
from tests.helpers import step_env

def test_my_environment():
    env = MyCustomEnv()
    step_env(env, n=10, visualize=True)
    env.close()
```

For integrating with the testing system, environment tests should be placed in the `tests/garage/envs/` directory.

Sources: [tests/helpers.py:11-63](), [tests/garage/envs/test_gym_env.py:1-161](), [docs/user/testing.md:1-250]()

## Common Issues and Solutions

### 1. Environment Rendering and Visualization

Some environments have issues with rendering, especially when used in headless environments or when multiple environments are rendered simultaneously:

- Gym environments from certain packages don't close their viewer windows properly
- PyBullet environments allow only one GUI connection at a time
- Some environments don't implement all render modes

Garage includes workarounds for these issues in the environment wrappers.

Sources: [src/garage/envs/gym_env.py:275-335](), [src/garage/envs/bullet/bullet_env.py:57-79]()

### 2. Time Limit Handling

Environments wrapped with `TimeLimit` in Gym have specific behaviors for episode termination:

- `done=True` can indicate either natural termination or time limit reached
- Garage adds `GymEnv.TimeLimitTerminated` to `info` to distinguish these cases

Sources: [src/garage/envs/gym_env.py:236-250]()

### 3. Environment Observation Space Compatibility

Ensure that your environment's observations match its declared observation space:

- Discrete observations can be either in the space directly or one-hot encoded
- Image observations may need normalization
- Garage checks that observations conform to the observation space

Sources: [src/garage/envs/gym_env.py:258-267]()

## Conclusion

Garage's environment integration system provides a flexible and extensible way to work with various environment types. By standardizing the environment interface and handling common issues, it allows algorithms to work seamlessly with different environments.

Whether you're using built-in environment wrappers, adapting existing environments, or creating new ones from scratch, understanding these integration patterns will help you effectively use environments in your reinforcement learning experiments with Garage.

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/garage/envs/bullet/__init__.py](src/garage/envs/bullet/__init__.py)
- [src/garage/envs/bullet/bullet_env.py](src/garage/envs/bullet/bullet_env.py)
- [src/garage/envs/gym_env.py](src/garage/envs/gym_env.py)
- [tests/garage/envs/bullet/__init__.py](tests/garage/envs/bullet/__init__.py)
- [tests/garage/envs/bullet/test_bullet_env.py](tests/garage/envs/bullet/test_bullet_env.py)
- [tests/garage/envs/test_gym_env.py](tests/garage/envs/test_gym_env.py)
- [tests/garage/tf/envs/test_gym_base.py](tests/garage/tf/envs/test_gym_base.py)
- [tests/helpers.py](tests/helpers.py)

</details>



Environment wrappers in Garage serve as standardized interfaces between the reinforcement learning algorithms and various environment implementations. They ensure compatibility with Garage's data structures, serialization mechanisms, and training loops while providing a consistent API regardless of the underlying environment framework.

## Overview

The environment wrappers in Garage transform external environment implementations (like those from OpenAI Gym or PyBullet) into Garage's `Environment` interface. This standardization enables:

1. Seamless integration with Garage's samplers and trainers
2. Consistent serialization/deserialization for checkpointing
3. Unified space conversion between different frameworks
4. Proper handling of episode limits and termination conditions
5. Standardized visualization capabilities

```mermaid
graph TD
    subgraph "Garage Environment System"
        Environment["garage.Environment Interface"]
        GymEnv["garage.envs.GymEnv"]
        BulletEnv["garage.envs.bullet.BulletEnv"]
        
        Environment <|-- GymEnv
        GymEnv <|-- BulletEnv
    end
    
    subgraph "External Environments"
        GymBase["gym.Env"]
        BulletBase["PyBullet Environments"]
    end
    
    GymEnv --> GymBase["gym.Env"]
    BulletEnv --> BulletBase["PyBullet Environments"]
    
    subgraph "Garage Components"
        Sampler["garage.sampler.Sampler"]
        Algo["garage.Algorithms"]
        Trainer["garage.Trainer"]
    end
    
    Sampler --> Environment
    Algo --> Environment
    Trainer --> Environment
```

Sources: [src/garage/envs/gym_env.py:62-394](), [src/garage/envs/bullet/bullet_env.py:22-148]()

## Base Environment Wrapper: GymEnv

`GymEnv` is the primary environment wrapper in Garage. It converts `gym.Env` instances into Garage's `Environment` interface, handling space conversion, step counting, episode termination, and serialization.

### Key Features

- **Space Conversion**: Converts gym spaces to akro spaces
- **Time Limit Handling**: Properly handles environment timeouts
- **Serialization Support**: Enables saving and loading of environment states
- **Visualization Management**: Handles rendering and viewer management
- **Dynamic Env Selection**: Returns specialized wrappers for specific environment types

```mermaid
classDiagram
    class Environment {
        <<interface>>
        +action_space
        +observation_space
        +spec
        +reset()
        +step(action)
        +render(mode)
        +close()
        +visualize()
    }
    
    class GymEnv {
        -_env : gym.Env
        -_max_episode_length : int
        -_step_cnt : int
        -_visualize : bool
        -_action_space : akro.Space
        -_observation_space : akro.Space
        -_spec : EnvSpec
        -_env_info : dict
        +reset()
        +step(action)
        +render(mode)
        +close()
        +visualize()
        -_close_viewer_window()
    }
    
    Environment <|-- GymEnv
```

Sources: [src/garage/envs/gym_env.py:62-394]()

### Initialization and Configuration

The `GymEnv` constructor accepts either a `gym.Env` instance or a string identifying an environment to create using `gym.make()`. It also accepts parameters for configuring image observations and maximum episode length.

```python
def __init__(self, env, is_image=False, max_episode_length=None):
    """
    Args:
        env: A gym.Env or environment name
        is_image: True if observations contain pixel values
        max_episode_length: The maximum steps allowed for an episode
    """
```

Sources: [src/garage/envs/gym_env.py:115-163]()

### Environment Step Lifecycle

The `step()` method in `GymEnv` enhances the regular gym step with additional functionality:

1. Tracks step count for proper episode termination
2. Handles time limit terminations separately from environment terminations
3. Validates observation and environment info consistency
4. Returns a standardized `EnvStep` object with additional metadata

```mermaid
sequenceDiagram
    participant A as "Algorithm/Sampler"
    participant G as "GymEnv"
    participant E as "gym.Env"
    
    A->>G: reset()
    G->>E: reset()
    E-->>G: initial_observation
    G-->>A: initial_observation, info_dict
    
    loop Until done or timeout
        A->>G: step(action)
        G->>E: step(action)
        E-->>G: obs, reward, done, info
        G->>G: Track step_cnt
        G->>G: Determine step_type
        G->>G: Handle timeout vs termination
        G->>G: Validate observation
        G-->>A: EnvStep(action, reward, obs, info, step_type)
    end
```

Sources: [src/garage/envs/gym_env.py:204-273]()

### Serialization Support

`GymEnv` implements custom serialization through `__getstate__` and `__setstate__` methods, enabling proper pickling and unpickling:

- Handles the non-pickleable viewer object
- Properly restores the environment state after unpickling
- Works with environment wrappers

Sources: [src/garage/envs/gym_env.py:337-372]()

## Specialized Environment Wrapper: BulletEnv

`BulletEnv` extends `GymEnv` to handle PyBullet-specific requirements and quirks. It's returned automatically by `GymEnv` when a PyBullet environment is detected.

### Special Handling for PyBullet

- Manages PyBullet's single GUI connection limitation
- Properly disconnects from the physics server when closed
- Handles serialization of the physics server connection

```mermaid
classDiagram
    class GymEnv {
        <<parent class>>
        -_env : gym.Env
        +__new__(cls, env, *args, **kwargs)
        +reset()
        +step(action)
        +close()
    }
    
    class BulletEnv {
        +__new__(cls, *args, **kwargs)
        +__init__(env, is_image, max_episode_length)
        +close()
        +__getstate__()
        +__setstate__(state)
    }
    
    GymEnv <|-- BulletEnv
```

Sources: [src/garage/envs/bullet/bullet_env.py:22-148]()

### Serialization Specialization

`BulletEnv` implements specialized serialization logic to handle PyBullet environments:

1. Extracts constructor parameters from the environment instance
2. Handles inconsistent parameter naming across different PyBullet environments
3. Ensures GUI connections are properly managed during serialization
4. Recreates a new PyBullet client/server connection after deserialization

Sources: [src/garage/envs/bullet/bullet_env.py:81-148]()

## Environment Selection Flow

The `GymEnv` class acts as a factory that can return specialized environment wrapper instances based on the environment type.

```mermaid
flowchart TD
    Start["GymEnv.__new__(env)"] --> CheckType{"Is env string or gym.Env?"}
    CheckType -->|"gym.Env"| CheckBullet{"Is PyBullet env?"}
    CheckType -->|"string"| CheckBulletString{"Contains 'Bullet'?"}
    
    CheckBullet -->|"Yes"| CreateBullet["Return BulletEnv instance"]
    CheckBullet -->|"No"| CreateGymEnv["Return GymEnv instance"]
    
    CheckBulletString -->|"Yes"| CreateBullet
    CheckBulletString -->|"No"| CreateGymEnv
```

Sources: [src/garage/envs/gym_env.py:83-113]()

## Time Limit Handling

Garage's environment wrappers provide special handling for time limits to distinguish between environment termination (the agent failed) and timeout (the maximum steps were reached).

When an episode ends due to a time limit, the following happens:

1. `step_type` is set to `StepType.TIMEOUT` instead of `StepType.TERMINAL`
2. `env_info` includes `'GymEnv.TimeLimitTerminated': True` and `'TimeLimit.truncated': True`

This distinction is important for algorithms that need to treat timeouts differently from true environment terminations.

Sources: [src/garage/envs/gym_env.py:244-247](), [tests/garage/envs/test_gym_env.py:41-48]()

## Usage Examples

### Basic Usage

```python
# Create a GymEnv by name
env = GymEnv('CartPole-v1')

# Create a GymEnv from an existing gym instance
gym_env = gym.make('CartPole-v1')
env = GymEnv(gym_env)

# Use with custom episode length
env = GymEnv('CartPole-v1', max_episode_length=100)

# Use with image observations
env = GymEnv('CarRacing-v0', is_image=True)
```

### Using BulletEnv

BulletEnv is normally created automatically through GymEnv when a PyBullet environment is detected:

```python
# This will return a BulletEnv instance
env = GymEnv('CartPoleBulletEnv-v1')

# Direct creation is also possible
from garage.envs.bullet import BulletEnv
env = BulletEnv('HalfCheetahBulletEnv-v0')
```

Sources: [tests/garage/envs/test_gym_env.py:65-73]()

## Integration with Garage Components

Environment wrappers integrate with the rest of Garage through the standardized `Environment` interface. They are used primarily by:

1. **Trainers**: To manage training loops
2. **Samplers**: To collect experience
3. **Algorithms**: To evaluate policies
4. **Experiment system**: For serialization and logging

```mermaid
graph TD
    subgraph "Garage Core Components"
        Trainer["garage.Trainer"]
        Sampler["garage.sampler.Sampler"]
        Algorithm["garage.Algorithm"]
        Experiment["garage.experiment.Experiment"]
    end
    
    subgraph "Environment Interface"
        EnvWrapper["Environment Wrappers<br>(GymEnv, BulletEnv, etc.)"]
        EnvSpec["garage.EnvSpec"]
        EnvStep["garage.EnvStep"]
    end
    
    subgraph "External Environment"
        GymEnv["gym.Env"]
        PyBullet["PyBullet Environments"]
    end
    
    Trainer --> EnvWrapper
    Sampler --> EnvWrapper
    Algorithm --> EnvSpec
    EnvWrapper --> EnvSpec
    EnvWrapper --> EnvStep
    EnvWrapper --> GymEnv
    EnvWrapper --> PyBullet
    Experiment --> EnvWrapper
```

Sources: [src/garage/envs/gym_env.py:62-81](), [tests/helpers.py:11-28]()

## Advanced Features

### Environment Space Conversion

Environment wrappers automatically convert spaces between gym's format and Garage's akro format:

- `gym.spaces.Box` → `akro.Box`
- `gym.spaces.Discrete` → `akro.Discrete`
- `gym.spaces.MultiDiscrete` → `akro.MultiDiscrete`
- Image observations can be converted to `akro.Image` when `is_image=True`

Sources: [src/garage/envs/gym_env.py:155-157]()

### Handling Environment Quirks

The wrappers include special handling for various environment quirks:

- Proper closing of viewers for environments that don't handle it correctly
- Special handling for MuJoCo-based environments
- Handling of inconsistent environment info keys

Sources: [src/garage/envs/gym_env.py:299-336]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Environment doesn't close properly | Use `env.close()` explicitly, which invokes specialized cleanup |
| Pickle/serialization errors | Check if the environment has custom state that needs special handling |
| Inconsistent environment info | Ensure environment info keys are consistent across steps |
| Timeout vs termination confusion | Check `env_info['GymEnv.TimeLimitTerminated']` to distinguish |
| Visualization issues | Some environments require special handling for rendering; use `env.visualize()` |

Sources: [src/garage/envs/gym_env.py:274-298](), [tests/garage/envs/test_gym_env.py:127-152]()

## Summary

Garage's environment wrappers provide a standardized interface to various external environment implementations. They handle the conversion between different space formats, manage serialization, track episode limits, and provide consistent behavior across different environment types. 

The `GymEnv` class serves as the base wrapper for most environments, while specialized wrappers like `BulletEnv` handle specific requirements of particular environment frameworks. Together, they ensure that Garage's algorithms, samplers, and trainers can work with a wide variety of environments in a consistent manner.

---

# Page: Custom Environments

# Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/user/custom_worker.md](docs/user/custom_worker.md)
- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/implement_algo.md](docs/user/implement_algo.md)
- [docs/user/implement_env.md](docs/user/implement_env.md)
- [docs/user/implement_env.rst](docs/user/implement_env.rst)
- [docs/user/implement_worker.md](docs/user/implement_worker.md)
- [docs/user/installation.rst](docs/user/installation.rst)
- [docs/user/setting_up_your_development_environment.md](docs/user/setting_up_your_development_environment.md)
- [docs/user/testing.md](docs/user/testing.md)
- [docs/user/training_a_policy.md](docs/user/training_a_policy.md)
- [readthedocs.yml](readthedocs.yml)
- [src/garage/envs/bullet/__init__.py](src/garage/envs/bullet/__init__.py)
- [src/garage/envs/bullet/bullet_env.py](src/garage/envs/bullet/bullet_env.py)
- [src/garage/envs/gym_env.py](src/garage/envs/gym_env.py)
- [tests/garage/envs/bullet/__init__.py](tests/garage/envs/bullet/__init__.py)
- [tests/garage/envs/bullet/test_bullet_env.py](tests/garage/envs/bullet/test_bullet_env.py)
- [tests/garage/envs/test_gym_env.py](tests/garage/envs/test_gym_env.py)
- [tests/garage/tf/envs/test_gym_base.py](tests/garage/tf/envs/test_gym_base.py)
- [tests/helpers.py](tests/helpers.py)

</details>



This page provides guidance on creating and integrating custom environments with garage. We'll cover how to create new environments from scratch as well as how to wrap existing environment libraries to make them compatible with garage's interface. For information about the environment wrappers already included in garage (like GymEnv, BulletEnv, etc.), see [Environment Wrappers](#4.1).

## Understanding the Environment Interface

All environments in garage implement the `Environment` interface, which provides a standardized way for algorithms to interact with environments. Before creating a custom environment, it's important to understand this interface.

```mermaid
classDiagram
    class Environment {
        <<interface>>
        +observation_space
        +action_space
        +spec
        +render_modes
        +reset()
        +step(action)
        +render(mode)
        +visualize()
        +close()
    }
    
    class GymEnv {
        +__init__(env, is_image, max_episode_length)
        +reset()
        +step(action)
        +render(mode)
        +visualize()
        +close()
        +__getstate__()
        +__setstate__()
    }
    
    class BulletEnv {
        +__init__(env, is_image, max_episode_length)
        +close()
        +__getstate__()
        +__setstate__()
    }
    
    class CustomEnvironment {
        +observation_space
        +action_space
        +spec
        +render_modes
        +reset()
        +step(action)
        +render(mode)
        +visualize()
        +close()
    }
    
    Environment <|-- GymEnv
    Environment <|-- CustomEnvironment
    GymEnv <|-- BulletEnv
```

Sources: [src/garage/envs/gym_env.py](). [src/garage/envs/bullet/bullet_env.py]().

## Environment Lifecycle

The lifecycle of an environment in garage follows a specific pattern from initialization to termination:

```mermaid
sequenceDiagram
    participant Agent as "Agent/Algorithm"
    participant Env as "Environment"
    
    Agent->>Env: __init__(params)
    Agent->>Env: reset()
    Env-->>Agent: first_observation, episode_info
    
    loop Until episode ends
        Agent->>Env: step(action)
        Env-->>Agent: EnvStep(observation, reward, step_type, env_info)
        
        opt If visualization enabled
            Agent->>Env: visualize()
            Env-->>Agent: render visual output
        end
        
        alt If StepType.TERMINAL or StepType.TIMEOUT
            Agent->>Env: reset()
            Env-->>Agent: first_observation, episode_info
        end
    end
    
    Agent->>Env: close()
```

Sources: [src/garage/envs/gym_env.py:184-203](), [src/garage/envs/gym_env.py:204-274]().

## Approaches to Creating Custom Environments

There are two main approaches to creating custom environments in garage:

1. **Wrapping existing environments**: This is the simplest approach if your environment is already implemented in a library like Gym.
2. **Creating environments from scratch**: This gives you full control over the environment dynamics.

### Option 1: Wrapping Existing Environments

If your environment is already implemented in a supported library (like Gym), you can use one of garage's environment wrappers:

```python
from garage.envs import GymEnv

# Option 1: Using a string identifier
env = GymEnv('CartPole-v1')

# Option 2: Passing a gym.Env instance
import gym
gym_env = gym.make('CartPole-v1')
env = GymEnv(gym_env)
```

For other environment libraries, similar wrappers are available:

| Environment Library | Garage Wrapper |
|---------------------|-----------------|
| Gym                 | GymEnv         |
| PyBullet            | BulletEnv      |
| DeepMind Control    | DmControlEnv   |

Sources: [docs/user/implement_env.rst:7-19]().

### Option 2: Creating an Environment from Scratch

To create a new environment from scratch, you'll need to implement the `Environment` interface. Let's examine what's required:

```mermaid
graph TD
    subgraph "Custom Environment Implementation Steps"
        A["1. Create class inheriting from Environment"] --> B["2. Define observation_space and action_space"]
        B --> C["3. Implement spec and render_modes properties"]
        C --> D["4. Implement reset() method"]
        D --> E["5. Implement step() method"]
        E --> F["6. Implement render() and visualize() methods"]
        F --> G["7. Implement close() method"]
        G --> H["8. Implement serialization methods (optional)"]
    end
```

Sources: [docs/user/implement_env.rst:52-155]().

#### Key Components

1. **Spaces**: Define your observation and action spaces using `akro` spaces (which extend Gym spaces).
2. **EnvSpec**: Combines the action and observation spaces with the maximum episode length.
3. **Reset method**: Initializes the environment and returns the first observation and episode info.
4. **Step method**: Takes an action, applies it to the environment, and returns an `EnvStep` object.
5. **Step Types**: Indicates if a step is the first, a middle step, terminal, or a timeout.

Let's look at the key methods in more detail:

#### Defining Spaces and Spec

```python
@property
def observation_space(self):
    return akro.Box(low=-np.inf, high=np.inf, shape=(2,))

@property
def action_space(self):
    return akro.Box(low=-0.1, high=0.1, shape=(2,))

@property
def spec(self):
    return EnvSpec(
        action_space=self.action_space,
        observation_space=self.observation_space,
        max_episode_length=self._max_episode_length
    )
```

Sources: [docs/user/implement_env.rst:92-97](), [docs/user/implement_env.md:142-155]().

#### Implementing Reset and Step

```python
def reset(self):
    # Initialize state
    self._state = np.random.uniform(-1, 1, size=(2,))
    observation = np.copy(self._state)
    # Return first observation and episode info
    return observation, dict()

def step(self, action):
    # Update state
    self._state = self._state + action
    
    # Calculate reward and termination condition
    x, y = self._state
    reward = -(x**2 + y**2)**0.5
    done = abs(x) < 0.01 and abs(y) < 0.01
    
    # Prepare next observation
    next_observation = np.copy(self._state)
    
    # Update step counter
    self._step_cnt += 1
    
    # Determine step type
    if done:
        step_type = StepType.TERMINAL
    elif self._step_cnt >= self._max_episode_length:
        step_type = StepType.TIMEOUT
    else:
        step_type = StepType.MID
    
    # Return EnvStep
    return EnvStep(
        env_spec=self.spec,
        action=action,
        reward=reward,
        observation=next_observation,
        env_info=dict(),
        step_type=step_type
    )
```

Sources: [docs/user/implement_env.rst:117-142](), [docs/user/implement_env.md:207-257]().

## Serialization Support

Garage pickles environments for snapshotting experiments. Some environments may contain attributes that aren't pickle-able (like connections to external services). In these cases, you need to implement `__getstate__` and `__setstate__` methods:

```python
def __getstate__(self):
    # Return a pickle-able state
    state = self.__dict__.copy()
    # Remove non-pickle-able attributes
    if 'viewer' in state:
        del state['viewer']
    return state

def __setstate__(self, state):
    # Restore from pickled state
    self.__dict__ = state
    # Reinitialize non-pickle-able attributes
    self.viewer = None
```

Sources: [src/garage/envs/gym_env.py:337-371](), [src/garage/envs/bullet/bullet_env.py:81-147]().

## Integration with Garage Components

Custom environments integrate with other garage components such as algorithms, policies, and samplers. Here's how the integration works:

```mermaid
graph TD
    subgraph "Garage Framework Integration"
        Env["Custom Environment"] -->|"provides spaces"| Policy["Policy"]
        Env -->|"provides spec"| Algo["Algorithm"]
        Env -->|"used by"| Sampler["Sampler"]
        Env -->|"passes via EnvStep"| ObsX["Observations"]
        Env -->|"passes via EnvStep"| Reward["Rewards"]
        Env -->|"passes via EnvStep"| EnvInfo["Environment Info"]
        
        Sampler -->|"collects samples via"| Worker["Worker"]
        Worker -->|"interacts with"| Env
        Worker -->|"generates"| Episodes["EpisodeBatch"]
        
        Trainer["Trainer"] -->|"setup with"| Env
        Trainer -->|"manages"| Algo
        Algo -->|"updates"| Policy
        Policy -->|"used by"| Worker
    end
```

Sources: [docs/user/experiments.rst:19-27](), [docs/user/training_a_policy.md:44-51]().

## Testing Custom Environments

Testing your custom environment is essential to ensure it works properly with garage algorithms:

1. **Basic Functionality**: Test reset, step, and close methods.
2. **Space Compatibility**: Ensure observation and action spaces are correctly defined.
3. **Serialization**: Test pickle/unpickle functionality.
4. **Integration**: Test with a basic algorithm.

```python
# Example of basic testing
env = MyCustomEnv()
obs, _ = env.reset()
assert env.observation_space.contains(obs)

action = env.action_space.sample()
assert env.action_space.contains(action)

step = env.step(action)
assert env.observation_space.contains(step.observation)
assert isinstance(step.reward, float)
```

Sources: [tests/garage/envs/test_gym_env.py:19-49](), [tests/garage/envs/bullet/test_bullet_env.py:12-37]().

## Example: Creating a Point Environment

Let's put everything together by implementing a simple "Point" environment where a 2D point agent needs to move to the origin:

```python
import akro
import numpy as np
from garage import Environment, EnvSpec, EnvStep, StepType

class PointEnv(Environment):
    """A simple 2D point environment."""
    
    def __init__(self, max_episode_length=100):
        self._state = None
        self._step_cnt = None
        self._max_episode_length = max_episode_length
        self._visualize = False
    
    @property
    def observation_space(self):
        return akro.Box(low=-np.inf, high=np.inf, shape=(2,))
    
    @property
    def action_space(self):
        return akro.Box(low=-0.1, high=0.1, shape=(2,))
    
    @property
    def spec(self):
        return EnvSpec(
            action_space=self.action_space,
            observation_space=self.observation_space,
            max_episode_length=self._max_episode_length
        )
    
    @property
    def render_modes(self):
        return ['ascii']
    
    def reset(self):
        self._state = np.random.uniform(-1, 1, size=(2,))
        self._step_cnt = 0
        observation = np.copy(self._state)
        return observation, {}
    
    def step(self, action):
        self._state = self._state + action
        x, y = self._state
        reward = -(x**2 + y**2)**0.5
        done = abs(x) < 0.01 and abs(y) < 0.01
        
        self._step_cnt += 1
        
        if self._visualize:
            self.render()
        
        if done:
            step_type = StepType.TERMINAL
        elif self._step_cnt >= self._max_episode_length:
            step_type = StepType.TIMEOUT
        else:
            step_type = StepType.MID
        
        return EnvStep(
            env_spec=self.spec,
            action=action,
            reward=reward,
            observation=np.copy(self._state),
            env_info={},
            step_type=step_type
        )
    
    def render(self, mode='ascii'):
        if mode == 'ascii':
            print(f'Point position: {self._state}')
    
    def visualize(self):
        self._visualize = True
    
    def close(self):
        self._visualize = False
```

Sources: [docs/user/implement_env.rst:67-155](), [docs/user/implement_env.md:116-260]().

## Using Your Custom Environment in an Experiment

Once you've created your custom environment, you can use it in a garage experiment:

```python
from garage import wrap_experiment
from garage.experiment import Trainer
from garage.experiment.deterministic import set_seed
from garage.torch.policies import GaussianMLPPolicy
from garage.torch.algos import PPO
from garage.sampler import LocalSampler

@wrap_experiment
def my_experiment(ctxt=None, seed=1):
    set_seed(seed)
    trainer = Trainer(ctxt)
    
    # Use your custom environment
    env = MyCustomEnv()
    
    policy = GaussianMLPPolicy(env.spec)
    
    sampler = LocalSampler(
        agents=policy,
        envs=env,
        max_episode_length=env.spec.max_episode_length
    )
    
    algo = PPO(
        env_spec=env.spec,
        policy=policy,
        sampler=sampler,
        discount=0.99,
        # other algorithm parameters
    )
    
    trainer.setup(algo, env)
    trainer.train(n_epochs=100, batch_size=1000)
```

Sources: [docs/user/training_a_policy.md:12-91](), [docs/user/experiments.rst:31-93]().

## Common Pitfalls and Solutions

Here are some common issues when creating custom environments and how to address them:

| Issue | Solution |
|-------|----------|
| Inconsistent observation/action spaces | Ensure spaces are consistently defined throughout the environment |
| Non-serializable attributes | Implement custom `__getstate__` and `__setstate__` methods |
| Step type handling | Be sure to properly determine and return step types (FIRST, MID, TERMINAL, TIMEOUT) |
| Resource cleanup | Implement `close()` method properly to release all resources |
| Environment info keys | Maintain consistent environment info keys in `step()` |

Sources: [src/garage/envs/gym_env.py:252-266](), [tests/garage/envs/test_gym_env.py:145-153]().

## Conclusion

Creating custom environments in garage gives you the flexibility to define your own reinforcement learning problems. Whether you're wrapping an existing environment or building one from scratch, follow the `Environment` interface and best practices outlined in this guide to ensure your environment works well with garage's algorithms and tools.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/hooks/build](docker/hooks/build)
- [docs/bibtex.json](docs/bibtex.json)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/user/docker.md](docs/user/docker.md)
- [docs/user/docker_dev.md](docs/user/docker_dev.md)
- [scripts/check_commit_message](scripts/check_commit_message)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/garage/.pylintrc](tests/garage/.pylintrc)
- [tests/garage/torch/algos/test_sac.py](tests/garage/torch/algos/test_sac.py)

</details>



The Development Guide provides comprehensive instructions for contributors looking to develop and extend the garage reinforcement learning framework. This document covers setting up a development environment, code style guidelines, development workflow, testing, and continuous integration. For information on using garage as an end-user, see [Overview](#1) and [Quick Start Guide](#1.2).

## Setting Up a Development Environment

This section explains how to set up a development environment for contributing to garage. You can either set up a local development environment or use Docker.

### Local Development Setup

To set up a local development environment:

1. Clone the repository:
   ```bash
   git clone git@github.com:rlworkgroup/garage.git
   cd garage
   ```

2. Install the development dependencies:
   ```bash
   pip install -e .[dev]
   ```

3. Install pre-commit hooks:
   ```bash
   pre-commit install -t pre-commit
   pre-commit install -t pre-push
   pre-commit install -t commit-msg
   ```

The development dependencies include:
- Testing tools (pytest, pytest-cov, etc.)
- Linting tools (flake8, pylint, etc.)
- Documentation tools (sphinx, etc.)
- Pre-commit hooks for code style enforcement

Sources: [setup.py:77-100](), [CONTRIBUTING.md:21-35]()

### Docker-based Development

For a containerized development environment, garage provides Docker configurations:

1. **Basic development environment**: Use `make run-dev` to build and run a Docker container with your local garage code mounted.
2. **NVIDIA GPU support**: Use `make run-dev-nvidia` for development with GPU support.
3. **Headless NVIDIA support**: Use `make run-dev-nvidia-headless` for servers without displays.

Example usage:
```bash
make run-dev RUN_CMD="python examples/tf/trpo_cartpole.py"
```

You can specify additional options:
- `CONTAINER_NAME="my-container"` to name your container
- `MJKEY_PATH="/path/to/mjkey.txt"` for MuJoCo
- `GPUS="device=0,2"` to specify which GPUs to use (for NVIDIA images)

Sources: [Makefile:47-120](), [docker/Dockerfile:147-214](), [docs/user/docker_dev.md:1-141]()

## Development Workflow Diagram

```mermaid
flowchart TD
    subgraph "Local Development"
        Clone["Clone Repository"]
        SetupEnv["Setup Environment\n- pip install -e .[dev]\n- pre-commit install"]
        CreateBranch["Create Feature Branch"]
        MakeChanges["Make Code Changes"]
        RunTests["Run Tests\npytest"]
        PreCommit["Pre-Commit Hooks\n- yapf\n- flake8\n- pylint\n- isort"]
        CommitMsg["Commit Message Check\nscripts/check_commit_message"]
        CreatePR["Create Pull Request"]
    end
    
    subgraph "CI Pipeline"
        CITests["Run Tests"]
        CILint["Lint Code"]
        CIReview["Code Review"]
        CIMerge["Merge to Master"]
    end

    Clone --> SetupEnv
    SetupEnv --> CreateBranch
    CreateBranch --> MakeChanges
    MakeChanges --> RunTests
    RunTests --> PreCommit
    PreCommit --> CommitMsg
    CommitMsg --> CreatePR
    CreatePR --> CITests
    CITests --> CILint
    CILint --> CIReview
    CIReview --> CIMerge
```

Sources: [CONTRIBUTING.md:251-316](), [.pre-commit-config.yaml:1-89](), [Makefile:28-40]()

## Code Style Guidelines

Garage enforces a consistent code style through various linting tools and pre-commit hooks.

### Python Style Guidelines

- Follow [PEP8](https://www.python.org/dev/peps/pep-0008/) for Python code
- Import sorting: Use isort with custom configuration in [setup.cfg:24-62]()
- Code formatting: Use yapf with configuration in [setup.cfg:77-80]()
- Linting: Use flake8 and pylint with configurations in [.pylintrc:1-54]() and [setup.cfg:1-19]()

### Garage-specific Style Rules

1. **Imports**:
   - Sort imports alphabetically within PEP8 groupings
   - Use absolute imports within the same package
   - Only import whole modules from external dependencies

2. **String formatting**:
   - Prefer single-quoted strings (`'foo'`) over double-quoted strings
   - Use f-strings for string interpolation

3. **Class design**:
   - Use `abc` package for abstract classes
   - Abstract methods should use `pass`, not `raise NotImplementedError`

4. **Documentation**:
   - Follow Google docstring format
   - Document types for all arguments, returns, exceptions
   - Include detailed shape information for tensor arguments

Sources: [CONTRIBUTING.md:36-196](), [setup.cfg:1-62](), [.pylintrc:1-54]()

## Documentation Guidelines

All public methods should include docstrings following the Google format. Example:

```python
def concatenate_time(paths):
    """Concatenate a list of variable-length tensors along the time dimemsion.

    Concatenates a list `paths` of `N` variable-length time-series tensors
    along their time dimension, producing a single time-series tensor with the
    component tensors arranged along a single batch dimension.

    Args:
        paths (list[numpy.ndarray]): A list of :math:`N` tensors to combine
            into a single batch of tensors, with elements of shape
            :math:`([T], S^*)`

    Returns:
        numpy.ndarray: Time-flattened version of `paths`, with shape
            :math:`(N \bullet [T], S^*)`
    """
```

Special conventions for tensor shapes:
- Use `:math:` directive for shapes
- `N` - Batch dimension
- `T` - Time dimension
- `[.]` - Variable-length dimensions
- `\bullet` - Flattening operator

Sources: [CONTRIBUTING.md:186-227](), [docs/requirements.txt:1-21]()

## Development Tools Diagram

```mermaid
flowchart TB
    subgraph "Development Tools"
        Pre["Pre-commit\n.pre-commit-config.yaml"]
        Lint["Linting Tools"]
        Format["Formatting Tools"]
        Test["Testing Tools"]
        DocGen["Documentation\nGeneration"]
    end
    
    subgraph "Linting Tools"
        Pylint["pylint\n.pylintrc"]
        Flake8["flake8\nsetup.cfg"]
        IsSort["isort\nsetup.cfg"]
        Markdown["markdownlint"]
    end
    
    subgraph "Formatting Tools"
        YAPF["yapf\nsetup.cfg"]
        EOL["end-of-file-fixer"]
        Trailing["trailing-whitespace"]
    end
    
    subgraph "Testing Tools"
        PyTest["pytest\nsetup.cfg"]
        Coverage["pytest-cov"]
        Markers["Test Markers\n- nightly\n- huge\n- flaky\n- gpu\n- mujoco"]
    end
    
    subgraph "Documentation"
        Sphinx["sphinx\ndocs/requirements.txt"]
        API["sphinx-autoapi"]
        BibTeX["sphinxcontrib-bibtex"]
    end
    
    Pre --> Lint
    Pre --> Format
    Lint --> Pylint
    Lint --> Flake8
    Lint --> IsSort
    Lint --> Markdown
    Format --> YAPF
    Format --> EOL
    Format --> Trailing
    Test --> PyTest
    Test --> Coverage
    PyTest --> Markers
    DocGen --> Sphinx
    Sphinx --> API
    Sphinx --> BibTeX
```

Sources: [.pre-commit-config.yaml:1-89](), [setup.cfg:64-76](), [docs/requirements.txt:1-21]()

## Git Workflow

Garage uses a linear commit history with rebase-only merging. This means:

1. No merge commits in the project history
2. All pull requests are squashed to a single atomic commit when merged

### Git Best Practices

- **Do**:
  - Fetch upstream frequently and keep your `master` branch up-to-date
  - Rebase your feature branch on `master` frequently
  - Keep only one or a few commits in your feature branch
  - Use `git commit --amend` to update changes

- **Don't**:
  - Use GitHub's "Update branch" button
  - Use `git merge` or `git pull` (unless your branch can be fast-forwarded)
  - Make commits directly to the `master` branch

### Commit Message Format

Commit messages must follow these guidelines:
- Informative subject line of 50 characters or less
- Capitalized subject line that doesn't end with a period
- Blank line between subject and body
- Body wrapped to 72 characters

Example valid commit message:
```
Add logging system for training metrics

This adds a structured logging system that captures training
metrics in JSON format and writes them to disk. The metrics
can be loaded later for visualization or analysis.
```

Sources: [CONTRIBUTING.md:250-316](), [scripts/check_commit_message:1-71]()

## Testing System

Garage uses pytest for testing. The test configuration is in [setup.cfg:64-76]().

### Running Tests

To run the test suite:

```bash
pytest -v
```

To run specific test types using markers:
```bash
# Skip slow tests
pytest -v -m "not huge and not flaky"

# Only run GPU tests
pytest -v -m "gpu"

# Only run MuJoCo tests
pytest -v -m "mujoco"
```

### Writing Tests

When adding new functionality:
1. Add a test file in `tests/garage/` directory
2. Name the file with a `test_` prefix
3. Use appropriate markers for special tests

Test markers available:
- `@pytest.mark.nightly` - Long-running tests for nightly builds
- `@pytest.mark.huge` - Very resource-intensive tests
- `@pytest.mark.flaky` - Tests that occasionally fail
- `@pytest.mark.gpu` - Tests requiring GPU
- `@pytest.mark.mujoco` - Tests requiring MuJoCo

Sources: [setup.cfg:64-76](), [tests/garage/torch/algos/test_sac.py:1-343](), [tests/garage/.pylintrc:1-57]()

## Docker Environment Structure

```mermaid
graph TD
    subgraph "Base Images"
        Base["garage-base\nUbuntu 18.04 + Python 3.6"]
        GarageImg["garage\nLatest PyPI Release"]
        NvidiaImg["garage-nvidia\nCUDA 11.0 + cuDNN 8.0"]
    end
    
    subgraph "Development Images"
        DevImg["garage-dev\nLocal Code Mounted"]
        DevNvidiaImg["garage-dev-nvidia\nGPU Support + Local Code"]
        TestImg["garage-test\nFor CI Testing"]
    end
    
    Base --> GarageImg
    Base --> DevImg
    GarageImg --> NvidiaImg
    DevImg --> TestImg
    DevImg --> DevNvidiaImg
    
    subgraph "Features"
        MuJoCo["MuJoCo 2.0"]
        PythonDeps["Python Dependencies"]
        GLFW["GLFW 3.3"]
        PreCommit["Pre-commit Tools"]
        DevPkgs["Development Packages"]
    end
    
    Base --> MuJoCo
    Base --> GLFW
    Base --> PythonDeps
    DevImg --> PreCommit
    DevImg --> DevPkgs
```

Sources: [docker/Dockerfile:1-219](), [docker/hooks/build:1-30](), [Makefile:47-120]()

## Continuous Integration

Garage uses Travis CI for continuous integration. The CI pipeline runs the following checks:

1. **Code style checks**:
   - Flake8: Checks for PEP8 compliance and docstrings
   - Pylint: Checks for code quality and potential bugs
   - isort: Checks for proper import ordering

2. **Tests**:
   - Unit tests: Run with pytest
   - Integration tests: Run with appropriate markers
   - Test coverage: Generated with pytest-cov

3. **Documentation**:
   - Builds documentation with Sphinx
   - Checks for broken links
   - Validates docstring completeness

### Docker in CI

The CI pipeline uses Docker to ensure consistent test environments. The `garage-test` image is built and used to run the test suite:

```bash
docker run -it --rm rlworkgroup/garage-test
```

This will run the default command in the test image:
```
nice -n 11 pytest -v -n auto -m 'not huge and not flaky' --durations=20
```

Sources: [docker/Dockerfile:216-219](), [Makefile:28-40](), [.pre-commit-config.yaml:1-89]()

## Project Structure and Dependencies

The garage project is organized with the following key dependencies:

| Dependency Type | Packages |
| --------------- | -------- |
| Core | akro, cloudpickle, numpy, torch, dowel |
| Algorithms | cma |
| Visualization | scikit-image |
| Environment | gym, mujoco-py, dm_control, pybullet |
| Distributed | ray, psutil, setproctitle |
| Development | flake8, pylint, pytest, sphinx |
| Optional | tensorflow, tensorflow-probability |

The main code structure follows a modular design with frameworks for TensorFlow, PyTorch, and NumPy implementations.

Sources: [setup.py:10-100](), [setup.cfg:1-62]()

## Release Process

When preparing a release:

1. Update [CHANGELOG.md]() with the most relevant changes since the last release
2. Follow the format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
3. Adhere to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

The version number is maintained in the `VERSION` file at the repository root and is automatically used during the build process.

Sources: [CONTRIBUTING.md:318-322](), [setup.py:105-108]()

## Common Development Tasks

### Building Documentation

To build and view the HTML documentation:

```bash
make docs
```

This will build the documentation using Sphinx and open it in your default web browser.

Sources: [Makefile:42-45](), [docs/requirements.txt:1-21]()

### Running Examples

Example usage of garage algorithms can be found in the `examples/` directory. These provide working demonstrations of different algorithms and can serve as templates for your own experiments.

To run an example inside the development Docker container:

```bash
make run-dev RUN_CMD="python examples/tf/trpo_cartpole.py"
```

Sources: [docs/user/docker.md:26-36](), [Makefile:73-84]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/entrypoint-headless.sh](docker/entrypoint-headless.sh)
- [docker/entrypoint-runtime.sh](docker/entrypoint-runtime.sh)
- [docker/hooks/build](docker/hooks/build)
- [docs/bibtex.json](docs/bibtex.json)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/user/docker.md](docs/user/docker.md)
- [docs/user/docker_dev.md](docs/user/docker_dev.md)
- [scripts/check_commit_message](scripts/check_commit_message)
- [scripts/setup_colab.sh](scripts/setup_colab.sh)
- [scripts/setup_linux.sh](scripts/setup_linux.sh)
- [scripts/setup_macos.sh](scripts/setup_macos.sh)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/garage/.pylintrc](tests/garage/.pylintrc)
- [tests/garage/torch/algos/test_sac.py](tests/garage/torch/algos/test_sac.py)

</details>



This page provides comprehensive guidance on setting up a development environment for contributing to the garage reinforcement learning framework. It covers local installation, Docker-based development, development tools, and workflow recommendations. For information about installing garage for normal usage (not development), see [Installation](#1.1).

## Overview

Garage supports development on Linux and macOS platforms, with multiple setup options depending on your needs. This page covers:

1. Local development environment setup
2. Docker-based development
3. Development tools configuration
4. Code quality and testing

## System Requirements

### Supported Platforms

Garage development is officially supported on:

- **Linux**: Ubuntu 16.04, 18.04, and 20.04 are fully tested
- **macOS**: 10.12 through 10.15.2 are known to work

### Hardware Requirements

- **CPU**: Any modern multi-core CPU
- **RAM**: 8GB+ recommended 
- **GPU**: Optional, NVIDIA GPU with driver version 450.36.06+ for CUDA 11.0 support
- **Disk**: At least 5GB free space

## Local Development Environment Setup

### Prerequisites Installation

Before setting up garage, you need to install several system dependencies and MuJoCo.

#### Linux Setup

The `setup_linux.sh` script installs all necessary system dependencies:

```bash
# Clone the repository
git clone https://github.com/rlworkgroup/garage.git
cd garage

# Run the setup script
bash scripts/setup_linux.sh --mjkey /path/to/mjkey.txt --modify-bashrc
```

#### macOS Setup

The `setup_macos.sh` script installs all necessary system dependencies:

```bash
# Clone the repository
git clone https://github.com/rlworkgroup/garage.git
cd garage

# Run the setup script
bash scripts/setup_macos.sh --mjkey /path/to/mjkey.txt --modify-shellrc
```

Sources: [scripts/setup_linux.sh](), [scripts/setup_macos.sh]()

### Python Environment Setup

It's recommended to use a virtual environment for garage development:

```bash
# Create a virtual environment
python -m venv venv
source venv/bin/activate

# Install development dependencies
pip install -e .[dev]
```

The main Python dependencies include:

|Category|Dependencies|
|--------|------------|
|Core|akro, numpy, pytorch, cloudpickle, scipy, dowel|
|RL Environment|gym, mujoco-py, dm_control|
|Development|pylint, pytest, flake8, pre-commit|
|Optional|tensorflow, metaworld, bullet|

Sources: [setup.py:10-100]()

### MuJoCo Setup

MuJoCo is required for many environments. The setup scripts handle this, but manually:

1. Download MuJoCo 2.0 from the official website
2. Place it in `~/.mujoco/mujoco200`
3. Place your MuJoCo license key at `~/.mujoco/mjkey.txt`
4. Set required environment variables:
   ```bash
   export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/.mujoco/mujoco200/bin
   export MUJOCO_GL="glfw"
   ```

Sources: [scripts/setup_linux.sh:174-197](), [scripts/setup_macos.sh:207-232]()

## Development Tool Configuration

### Pre-commit Hooks

Garage uses pre-commit hooks to maintain code quality. Set them up with:

```bash
# Install pre-commit hooks
pre-commit install -t pre-commit
pre-commit install -t pre-push
pre-commit install -t commit-msg
```

These hooks check:
- Code style (flake8, yapf, isort)
- Docstring format
- Commit message format
- And other quality checks

Sources: [.pre-commit-config.yaml](), [CONTRIBUTING.md:19-35]()

### Development Workflow Diagram

```mermaid
flowchart TD
    A["Clone Garage Repository"] --> B["Install Dependencies"]
    B --> C["Setup Pre-commit Hooks"]
    C --> D["Create Feature Branch"]
    D --> E["Make Code Changes"]
    E --> F["Run Tests Locally"]
    F -->|Tests Pass| G["Commit Changes"]
    F -->|Tests Fail| E
    G --> H["Push to GitHub Fork"]
    H --> I["Create Pull Request"]
    I --> J["CI Pipeline Runs"]
    J -->|Tests Pass| K["Code Review"]
    J -->|Tests Fail| E
    K -->|Approved| L["Merge to Master"]
    K -->|Changes Requested| E
```

Sources: [CONTRIBUTING.md:241-316]()

## Docker-based Development Environment

For a more isolated and reproducible development environment, garage provides Docker configurations.

### Available Docker Images

The project maintains several Docker images:

|Image|Description|
|-----|-----------|
|`garage-dev`|Development image with your source code mounted|
|`garage-dev-nvidia`|Development image with NVIDIA GPU support|
|`garage-dev-nvidia-headless`|NVIDIA-enabled image without visualization|
|`garage-test`|Image for running the test suite|

### Building and Running Docker Images

The Makefile provides convenient commands for working with Docker:

```bash
# Build and run the development image
make run-dev RUN_CMD="python examples/tf/trpo_cartpole.py"

# Build and run with GPU support
make run-dev-nvidia RUN_CMD="python examples/tf/trpo_cartpole.py"

# Build and run in headless mode with GPU support
make run-dev-nvidia-headless RUN_CMD="python examples/tf/trpo_cartpole.py"
```

Sources: [Makefile:73-120](), [docker/Dockerfile:147-210]()

### Docker Development Workflow

```mermaid
flowchart TD
    subgraph "Host Machine"
        A["Local garage repo"]
        E["Data Directory"]
    end
    
    subgraph "Docker Container"
        B["Mounted Source Code"]
        C["Development Environment"]
        D["Experiment Runner"]
    end
    
    A -->|"Mount (-v)"| B
    B --> C
    C --> D
    D -->|"Save results"| E
```

Sources: [Makefile:17-25](), [docker/Dockerfile:176-206]()

## Code Organization

```mermaid
classDiagram
    class "Garage Project" {
        src/garage/ : Main source code
        tests/ : Test suite
        examples/ : Example scripts
        docker/ : Docker configuration
        scripts/ : Setup and utility scripts
        docs/ : Documentation
    }
    
    class "garage Directory" {
        __init__.py
        experiment/ : Experiment tools
        envs/ : Environment wrappers
        samplers/ : Sample collection
        torch/ : PyTorch implementations
        tf/ : TensorFlow implementations
        np/ : NumPy implementations  
    }
    
    "Garage Project" --> "garage Directory"
```

Sources: [setup.py:109-140]()

## Testing

### Running Tests

The standard way to run tests is:

```bash
# Run all tests except huge and flaky
pytest -xvs -m "not huge and not flaky"

# Run tests in parallel
pytest -xvs -n 4 -m "not huge and not flaky"

# Run specific test file
pytest -xvs tests/garage/path/to/test_file.py
```

### Testing with Docker

You can also run tests using the `garage-test` Docker image:

```bash
make test
```

Sources: [Makefile:28-40](), [setup.cfg:64-76]()

## GPU Support

For development with GPU acceleration:

### Prerequisites

- NVIDIA GPU with compute capability 3.5+
- NVIDIA driver 450.36.06+
- CUDA 11.0 and cuDNN 8.0 (for the default Docker image)

### Docker with GPU Support

```bash
# Run with specific GPUs
make run-dev-nvidia GPUS="device=0,2" RUN_CMD="python examples/torch/sac_pendulum.py"

# Run in headless mode
make run-dev-nvidia-headless RUN_CMD="python examples/torch/sac_pendulum.py"
```

Sources: [docker/Dockerfile:141-143](), [Makefile:86-120]()

## Development Best Practices

### Code Style

Garage follows a strict code style guided by:
- PEP 8 for general Python style
- Google style for docstrings
- Custom rules for imports and other garage-specific conventions

Here are some key style points:
- Use single quotes for strings
- Sort imports alphabetically
- Use absolute imports within packages
- Prefer f-strings for string interpolation

Sources: [CONTRIBUTING.md:36-177](), [.pylintrc](), [setup.cfg:1-83]()

### Commit Message Format

Commit messages should follow these guidelines:
- Informative subject line of 50 characters or less
- Newline between subject and body
- Body wrapped to 72 characters if present

The pre-commit hooks enforce this format automatically.

Sources: [CONTRIBUTING.md:268-275](), [scripts/check_commit_message]()

### Git Workflow

Garage uses a linear commit history with rebase-only merging:
- Create feature branches from master
- Rebase your branch before submitting PRs
- Don't use merge commits
- Keep your master branch up-to-date with upstream

```mermaid
gitGraph
   commit id: "Initial state"
   branch feature-branch
   checkout feature-branch
   commit id: "Feature work 1"
   commit id: "Feature work 2"
   checkout main
   commit id: "Other work merged"
   checkout feature-branch
   commit id: "Feature work 3"
   checkout main
   merge feature-branch id: "Squashed feature merge"
```

Sources: [CONTRIBUTING.md:252-267](), [CONTRIBUTING.md:276-316]()

## Common Issues and Troubleshooting

### MuJoCo Problems

If you encounter issues with MuJoCo:
- Verify your key is correctly placed at `~/.mujoco/mjkey.txt`
- Ensure environment variables are set correctly
- Try reinstalling mujoco-py

### Docker Issues

For Docker-related problems:
- Ensure Docker version 19.03+ is installed
- For GPU images, verify NVIDIA driver compatibility
- Check Docker BuildKit is enabled (`DOCKER_BUILDKIT=1`)

Sources: [docker/Dockerfile:104-108](), [Makefile:132-133]()

### Pre-commit Hook Issues

If pre-commit hooks are failing:
- Update pre-commit with `pre-commit autoupdate`
- Make sure you're using Python 3.6+
- Run `pre-commit run --all-files` to test all hooks

Sources: [.pre-commit-config.yaml:1-88]()

---

# Page: Code Style Guidelines

# Code Style Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/bibtex.json](docs/bibtex.json)
- [scripts/check_commit_message](scripts/check_commit_message)
- [tests/garage/.pylintrc](tests/garage/.pylintrc)

</details>



This document outlines the code style standards and linting practices used in the Garage reinforcement learning framework. Following these guidelines ensures code consistency, readability, and maintainability across the entire codebase.

For information about setting up your development environment, see [Development Environment](#5.1). For details on how to write and run tests, see [Testing System](#5.3).

## Pre-commit Setup

Garage uses pre-commit hooks to automatically check code style before commits are created. This catches style issues early in the development process.

To set up pre-commit in your local repository:

```bash
# Make sure your Python environment is activated
pre-commit install -t pre-commit
pre-commit install -t pre-push
pre-commit install -t commit-msg
```

Once installed, pre-commit will automatically run every time you execute `git commit`.

**Pre-commit Workflow**

```mermaid
graph TD
    A["Developer Makes Changes"] --> B["git add files"]
    B --> C["git commit"]
    C --> D["pre-commit Hooks Run"]
    D -->|"All Hooks Pass"| E["Commit Created"]
    D -->|"Hook Failures"| F["Commit Aborted"]
    F --> G["Developer Fixes Issues"]
    G --> B
```

Sources: [CONTRIBUTING.md:20-35](), [.pre-commit-config.yaml:1-88]()

## Python Code Style

### PEP8 Compliance

All Python code in Garage must conform to the [PEP8](https://www.python.org/dev/peps/pep-0008/) standard. Please read and understand it in detail.

### Garage-specific Python Style Rules

Beyond standard PEP8, Garage enforces several project-specific style rules:

#### Import Sorting
Python package imports should be sorted alphabetically within their PEP8 groupings. The sorting is alphabetical from left to right, ignoring case and Python keywords (`import`, `from`, `as`).

#### String Quotation
Prefer single-quoted strings (`'foo'`) over double-quoted strings (`"foo"`). Use double quotes only when there's a compelling reason (e.g., a single quote appears inside the string).

#### String Interpolation
Prefer [f-strings](https://www.python.org/dev/peps/pep-0498) for string interpolation:

```python
# Preferred
name = "World"
greeting = f'Hello, {name}!'
```

#### Convenience Imports
Add convenience imports in `__init__.py` of a package for shallow first-level repetitive imports, but not for subpackages.

#### Import Paths
Imports within the same package should be absolute to avoid circular dependencies:

```python
# Do this
from garage.foo.baz import Baz

# Not this - could lead to circular imports
from garage.foo import Baz
```

#### Abstract Classes
Base and interface classes should use the `abc` package to declare themselves as abstract:

```python
import abc

class Robot(abc.ABC):
    """Interface for robots."""

    @abc.abstractmethod
    def beep(self):
        pass
```

#### External Dependencies
When using external dependencies, import whole modules rather than individual classes or functions:

```python
# Do this
import collections

# Not this
from collections import deque
```

For common packages, follow these community consensus imports:

```python
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
import tensorflow_probability as tfp
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
import dowel.logger as logger
import dowel.tabular as tabular
```

Sources: [CONTRIBUTING.md:36-174]()

## Documentation Standards

### Docstrings

Python files should provide docstrings for all public methods following [PEP257](https://www.python.org/dev/peps/pep-0257/) conventions and [Google](http://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings) docstring formatting.

Key docstring requirements:
- Docstrings for `__init__` should be included in the class docstring
- Provide full type information for all arguments, return values, and exceptions
- When documenting fields that are numpy arrays or tensor types, document the expected input shape
- Use the Sphinx `:math:` directive for shapes and equations

**Docstring Structure**

```mermaid
graph TD
    A["Docstring"] --> B["One-line Summary"]
    A --> C["Detailed Description"]
    A --> D["Args Section"]
    D --> D1["arg_name (type): description"]
    A --> E["Returns Section"]
    E --> E1["return_type: description"]
    A --> F["Raises Section (if applicable)"]
    F --> F1["exception_type: when raised"]
```

### Tensor Shape Documentation

When documenting tensor shapes, follow these conventions:

| Symbol    | Description                                                       |
|-----------|-------------------------------------------------------------------|
| `(...)`   | Tensor shapes are enclosed in parentheses                         |
| `N`       | Batch dimension                                                   |
| `T`       | Time dimension                                                    |
| `.^*`     | Variadic parts of a tensor shape                                  |
| `[.]`     | Variable-length dimensions are enclosed in square brackets         |
| `\bullet` | Flattening operator                                               |

Example:

```python
def concatenate_time(paths):
    """Concatenate variable-length tensors along the time dimension.

    Args:
        paths (list[numpy.ndarray]): A list of :math:`N` tensors with shape
            :math:`([T], S^*)`

    Returns:
        numpy.ndarray: Time-flattened tensor with shape :math:`(N \bullet [T], S^*)`
    """
```

Sources: [CONTRIBUTING.md:186-240]()

## Linting and Formatting Tools

**Code Style Tool Chain**

```mermaid
graph TD
    A["Python File"] --> B["isort - Sort Imports"]
    B --> C["yapf - Format Code"]
    C --> D["pylint - Code Quality"]
    D --> E["flake8 - Style Checking"]
    E -->|"All Checks Pass"| F["File Ready for Commit"]
    E -->|"Checks Fail"| G["Fix Issues"]
    G --> A
```

### pylint

Garage uses pylint to enforce code quality and documentation standards. The project has two pylint configurations:
- Main code uses [.pylintrc:1-54]()
- Tests use a relaxed configuration in [tests/garage/.pylintrc:1-57]()

### isort

isort automatically sorts imports according to PEP8 and Garage's alphabetical ordering rules.

### yapf

yapf (Yet Another Python Formatter) ensures consistent code formatting across the codebase.

### flake8

flake8 checks code for PEP8 compliance and includes additional plugins for docstring checking:
- flake8-docstrings
- pycodestyle
- pydocstyle

Sources: [.pre-commit-config.yaml:5-78](), [.pylintrc:1-54]()

## Style for Other Languages

Non-Python files should follow the [Google Style Guide](https://github.com/google/styleguide) for that language:
- XML, HTML, CSS, JavaScript, and Shell Scripts

YAML files should use 2 spaces for indentation.

## Whitespace Conventions

All files must follow these whitespace conventions:
1. Use Unix-style line endings (`\n`)
2. Trim trailing whitespace from all lines
3. All files should end in a single newline

These rules are enforced by pre-commit hooks.

Sources: [CONTRIBUTING.md:181-185](), [.pre-commit-config.yaml:47-68]()

## Commit Message Format

Garage follows strict git commit message guidelines to maintain a clean and informative commit history.

**Commit Message Structure**

```mermaid
graph TD
    A["Subject Line"] --> B["Must be ≤ 50 chars"]
    A --> C["Must be capitalized"]
    A --> D["No period at end"]
    E["Blank Line"] --> F["Separates subject from body"]
    G["Body Paragraphs"] --> H["Each line ≤ 72 chars"]
    G --> I["Explains 'why' not just 'what'"]
```

The commit message checker enforces:
- Subject line is capitalized
- Subject line is 50 characters or less
- No period at the end of the subject line
- Blank line between subject and body
- Body paragraphs wrapped to 72 characters

The commit message format is verified by the `check_commit_message` script that runs as a pre-commit hook.

Sources: [CONTRIBUTING.md:268-275](), [scripts/check_commit_message:1-71]()

## Integration with Development Workflow

**Full Development Cycle with Style Enforcement**

```mermaid
flowchart TD
    A["Developer Makes Changes"] --> B["Run pre-commit"]
    B -->|"Style Issues"| C["Fix Style Issues"]
    C --> A
    B -->|"No Issues"| D["Commit Changes"]
    D --> E["Push to GitHub"]
    E --> F["CI Pipeline Tests Code"]
    F --> G["Code Review"]
    G -->|"Style Issues"| H["Address Review Comments"]
    H --> A
    G -->|"No Issues"| I["PR Merged"]
```

This diagram shows how code style is enforced throughout the entire development process, from local development to code review and merging.

Sources: [CONTRIBUTING.md:6-17](), [CONTRIBUTING.md:241-267]()

## Summary of Code Style Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| pylint | Code quality and docstring checking | .pylintrc |
| isort | Import sorting | .pre-commit-config.yaml |
| yapf | Code formatting | .pre-commit-config.yaml |
| flake8 | PEP8 compliance | .pre-commit-config.yaml |
| markdownlint | Markdown style checking | .pre-commit-config.yaml |
| check_commit_message | Commit message format | scripts/check_commit_message |

Sources: [.pre-commit-config.yaml:1-88]()

---

# Page: Testing System

# Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/bibtex.json](docs/bibtex.json)
- [scripts/check_commit_message](scripts/check_commit_message)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/fixtures/fixtures.py](tests/fixtures/fixtures.py)
- [tests/garage/.pylintrc](tests/garage/.pylintrc)
- [tests/garage/envs/dm_control/test_dm_control_tf_policy.py](tests/garage/envs/dm_control/test_dm_control_tf_policy.py)
- [tests/garage/tf/algos/test_ddpg.py](tests/garage/tf/algos/test_ddpg.py)
- [tests/garage/tf/algos/test_erwr.py](tests/garage/tf/algos/test_erwr.py)
- [tests/garage/tf/algos/test_npo.py](tests/garage/tf/algos/test_npo.py)
- [tests/garage/tf/algos/test_ppo.py](tests/garage/tf/algos/test_ppo.py)
- [tests/garage/tf/algos/test_reps.py](tests/garage/tf/algos/test_reps.py)
- [tests/garage/tf/algos/test_tnpg.py](tests/garage/tf/algos/test_tnpg.py)
- [tests/garage/tf/algos/test_trpo.py](tests/garage/tf/algos/test_trpo.py)
- [tests/garage/tf/algos/test_vpg.py](tests/garage/tf/algos/test_vpg.py)
- [tests/garage/tf/baselines/test_baselines.py](tests/garage/tf/baselines/test_baselines.py)
- [tests/garage/tf/policies/test_categorical_policies.py](tests/garage/tf/policies/test_categorical_policies.py)
- [tests/garage/tf/policies/test_gaussian_policies.py](tests/garage/tf/policies/test_gaussian_policies.py)
- [tests/garage/tf/policies/test_policies.py](tests/garage/tf/policies/test_policies.py)
- [tests/garage/torch/algos/test_ddpg.py](tests/garage/torch/algos/test_ddpg.py)
- [tests/garage/torch/algos/test_pearl.py](tests/garage/torch/algos/test_pearl.py)
- [tests/integration_tests/test_examples.py](tests/integration_tests/test_examples.py)

</details>



## Purpose and Scope

This document outlines the testing infrastructure in the garage framework, explaining how to write, run, and understand the test suite. The testing system helps ensure that new code additions maintain compatibility and performance standards. For information about continuous integration pipelines, see [CI Pipeline](#5.4).

## Testing Architecture Overview

The garage testing framework uses pytest as its primary testing tool and includes specialized fixtures, custom test classes, and performance benchmarks. Tests are organized to mirror the structure of the main codebase, with specific tests for each algorithm, policy, environment integration, and other components.

### Testing System Architecture

```mermaid
graph TD
    subgraph "Test Infrastructure"
        pytest["pytest Framework"] --> Fixtures["Test Fixtures"]
        pytest --> Markers["Test Markers"]
        pytest --> TestClasses["Test Classes"]
        Fixtures --> SnapshotConfig["snapshot_config"]
        Fixtures --> TfTestCase["TfTestCase"]
        Fixtures --> TfGraphTestCase["TfGraphTestCase"]
        Markers --> EnvironmentMarkers["Environment Markers<br>(mujoco, large, etc)"]
        Markers --> PerformanceMarkers["Performance Markers<br>(flaky, no_cover, etc)"]
    end

    subgraph "Test Types"
        UnitTests["Unit Tests"] --> AlgorithmTests["Algorithm Tests"]
        UnitTests --> PolicyTests["Policy Tests"]
        UnitTests --> EnvTests["Environment Tests"]
        IntegrationTests["Integration Tests"] --> ExampleTests["Example Tests"]
        PerformanceTests["Performance Tests"]
    end

    subgraph "CI Integration"
        PreCommit["Pre-commit Hooks"] --> Linting["Code Linting"]
        PreCommit --> CommitCheck["Commit Message Check"]
        CI["CI Pipeline"] --> RunTests["Test Runner"]
    end

    TestClasses --> UnitTests
    TestClasses --> IntegrationTests
    pytest --> RunTests
```

Sources: [tests/fixtures/fixtures.py](), [tests/integration_tests/test_examples.py](), [.pre-commit-config.yaml]()

## Test Structure

Tests in garage are organized to mirror the main codebase structure. This organization makes it easy to locate tests for specific components and understand the test coverage.

### Test Directory Structure

```mermaid
graph TD
    tests["tests/"] --> garage["garage/"]
    tests --> integration["integration_tests/"]
    tests --> fixtures["fixtures/"]
    
    garage --> tf["tf/"]
    garage --> torch["torch/"]
    garage --> core["core components"]
    
    tf --> tf_algos["algos/"]
    tf --> tf_policies["policies/"]
    tf --> tf_baselines["baselines/"]
    
    torch --> torch_algos["algos/"]
    torch --> torch_policies["policies/"]
    torch --> torch_baselines["baselines/"]
    
    integration --> test_examples["test_examples.py"]
    
    fixtures --> fixture_modules["Fixture Modules"]
```

Sources: [tests/garage/tf/algos/test_trpo.py](), [tests/garage/torch/algos/test_ddpg.py](), [tests/fixtures/fixtures.py]()

## Test Fixtures

Test fixtures provide reusable test components and setup/teardown functionality. Garage includes several custom fixtures designed specifically for testing reinforcement learning algorithms.

### Key Test Fixtures

1. **TfTestCase**: Base class for tests requiring a TensorFlow session
   - Sets up and tears down a TensorFlow session for each test
   - Handles proper cleanup of TensorFlow resources

2. **TfGraphTestCase**: Extends TfTestCase with additional graph management
   - Creates a new TensorFlow graph for each test
   - Ensures proper isolation between tests
   - Handles deterministic seeding for reproducibility

3. **snapshot_config**: Configuration for snapshots during tests
   - Used by trainers to save and restore experiment state
   - Configured to use a test-specific directory

```mermaid
classDiagram
    class TfTestCase {
        +setup_method()
        +teardown_method()
        -sess
    }
    
    class TfGraphTestCase {
        +setup_method()
        +teardown_method()
        -graph
        -graph_manager
        -sess
        -sess_manager
    }
    
    TfGraphTestCase --|> TfTestCase
```

Sources: [tests/fixtures/fixtures.py:19-66]()

## Types of Tests

Garage includes several types of tests to ensure comprehensive test coverage across the framework.

### Unit Tests

Unit tests verify individual components like policies, baselines, and algorithms. They ensure that each component functions correctly in isolation.

Example unit test pattern:
```python
def test_component_function():
    # 1. Set up component with test parameters
    # 2. Call specific functions
    # 3. Assert expected behavior
```

### Integration Tests

Integration tests verify that different components work together correctly. They often test example scripts and end-to-end workflows.

Example in [tests/integration_tests/test_examples.py]() which tests all example scripts to ensure they execute correctly.

### Performance Tests

Performance tests verify that algorithms achieve expected performance levels. These tests ensure that code changes don't degrade algorithm performance.

Example from TRPO test:
```python
last_avg_ret = trainer.train(n_epochs=10, batch_size=2048)
assert last_avg_ret > 40  # Ensures performance meets minimum threshold
```

### Test Classification by Test Markers

| Marker | Purpose | Example Usage |
|--------|---------|--------------|
| `@pytest.mark.mujoco` | Tests requiring MuJoCo | Algorithm tests with MuJoCo environments |
| `@pytest.mark.mujoco_long` | Long-running MuJoCo tests | Complex algorithm training |
| `@pytest.mark.large` | Tests that need significant resources | Tests with large networks |
| `@pytest.mark.flaky` | Tests with occasional non-deterministic failures | `test_npo_pendulum` |
| `@pytest.mark.no_cover` | Tests excluded from coverage reports | Example tests |
| `@pytest.mark.skip` | Tests to skip (with reason) | Tests that take too long |

Sources: [tests/garage/tf/algos/test_trpo.py](), [tests/garage/tf/algos/test_ppo.py](), [tests/integration_tests/test_examples.py]()

## Writing Tests

### Guidelines for Writing Tests

1. Create a new test file in the appropriate test directory
2. Use the naming convention `test_<component_name>.py`
3. Extend the appropriate test base class if needed (e.g., `TfGraphTestCase`)
4. Use pytest fixtures and markers appropriately
5. For algorithm tests, verify performance meets minimum thresholds

### Algorithm Test Example

Algorithm tests typically:
1. Create an environment
2. Initialize a policy and other required components
3. Create and configure the algorithm
4. Train for a small number of epochs
5. Assert that performance exceeds a minimum threshold

```mermaid
sequenceDiagram
    participant Test as Test Class
    participant Trainer as TFTrainer/Trainer
    participant Env as Environment
    participant Algo as Algorithm
    participant Policy as Policy
    
    Test->>Test: setup_method() (create env, policy, etc)
    Test->>Trainer: initialize
    Test->>Algo: configure algorithm
    Trainer->>Algo: setup(algo, env)
    Test->>Trainer: train(n_epochs, batch_size)
    Trainer->>Algo: train
    Algo->>Policy: update
    Trainer-->>Test: return average return
    Test->>Test: assert average return > threshold
    Test->>Test: teardown_method()
```

Example from [tests/garage/tf/algos/test_trpo.py:48-61]():
```python
@pytest.mark.mujoco_long
def test_trpo_pendulum(self):
    """Test TRPO with Pendulum environment."""
    with TFTrainer(snapshot_config, sess=self.sess) as trainer:
        algo = TRPO(env_spec=self.env.spec,
                    policy=self.policy,
                    baseline=self.baseline,
                    sampler=self.sampler,
                    discount=0.99,
                    gae_lambda=0.98,
                    policy_ent_coeff=0.0)
        trainer.setup(algo, self.env)
        last_avg_ret = trainer.train(n_epochs=10, batch_size=2048)
        assert last_avg_ret > 40
```

Sources: [tests/garage/tf/algos/test_trpo.py](), [tests/garage/torch/algos/test_ddpg.py]()

## Running Tests

### Running All Tests

```bash
pytest
```

### Running Specific Tests

Running tests in a specific file:
```bash
pytest tests/garage/tf/algos/test_trpo.py
```

Running tests with a specific marker:
```bash
pytest -m "mujoco"  # Run all tests with mujoco marker
```

Excluding certain tests:
```bash
pytest -m "not mujoco"  # Skip all mujoco tests
```

### Environmental Variables for Tests

Some tests use environmental variables to configure test execution:

```bash
GARAGE_EXAMPLE_TEST_N_EPOCHS=1 pytest tests/integration_tests/test_examples.py
```

This sets the number of epochs to 1 for example tests, making them faster.

Sources: [tests/integration_tests/test_examples.py:84-86]()

## Integration with Pre-commit

Garage uses pre-commit hooks to run certain tests and checks before code is committed, ensuring basic code quality.

### Pre-commit Configuration

The pre-commit configuration includes:
- Pylint for code quality checking
- YAPF for code formatting
- isort for import sorting
- Various code quality checks

### Installing Pre-commit Hooks

```bash
pre-commit install -t pre-commit
pre-commit install -t pre-push
pre-commit install -t commit-msg
```

### Pre-commit Test Flow

```mermaid
flowchart TD
    A["git commit"] --> B["pre-commit hooks run"]
    B --> C{"Do all checks pass?"}
    C -->|Yes| D["Commit succeeds"]
    C -->|No| E["Commit fails"]
    E --> F["Fix issues"]
    F --> A
```

Sources: [.pre-commit-config.yaml](), [CONTRIBUTING.md:19-35]()

## Custom Test Classes

Garage provides custom test classes to handle common test setup and teardown operations, particularly for TensorFlow-based tests.

### TfTestCase

Base class for tests requiring a TensorFlow session, handling:
- Session creation and cleanup
- Memory management for TensorFlow resources

### TfGraphTestCase

Extended test class that:
- Creates a new TensorFlow graph for each test
- Sets up a deterministic seed for reproducibility
- Configures the logger with a null output for clean test logs
- Handles proper cleanup to prevent memory leaks

Example usage:
```python
class TestAlgorithm(TfGraphTestCase):
    def setup_method(self):
        super().setup_method()
        # Additional test setup
        
    def test_algorithm(self):
        # Test implementation
        
    def teardown_method(self):
        # Additional cleanup
        super().teardown_method()
```

Sources: [tests/fixtures/fixtures.py:19-66](), [tests/garage/tf/algos/test_trpo.py:26-158]()

## Testing Integration Examples

The integration tests verify that example scripts work correctly, ensuring that changes don't break user-facing examples.

### Example Script Testing

The test suite includes tests for all example scripts, with a few exceptions for scripts that take too long to run.

Example scripts are categorized as:
- Regular algorithm examples
- Non-algorithm examples (e.g., utilities, visualization)
- Long-running examples (tested separately)

The test framework automatically discovers and tests all example scripts, verifying that they execute without errors:

```python
def enumerate_algo_examples():
    """Return a list of paths for all algo examples."""
    exclude = NON_ALGO_EXAMPLES + LONG_RUNNING_EXAMPLES
    all_examples = EXAMPLES_ROOT_DIR.glob('**/*.py')
    return [str(e) for e in all_examples if e not in exclude]
```

Sources: [tests/integration_tests/test_examples.py:9-70]()

## Test Coverage and Requirements

### Test Coverage Goals

New code should include tests for:
- New functionality (unit tests)
- Integration with existing components
- Performance verification for algorithms

### Test Requirements for Pull Requests

As stated in [CONTRIBUTING.md:241-246]():

1. New functionality should always include unit tests and integration tests
2. Bug fixes should include tests that replicate the fixed bug
3. All tests must pass before a PR can be merged

Sources: [CONTRIBUTING.md:241-246]()

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.mergify.yml](.mergify.yml)
- [docs/_static/resl_logo.png](docs/_static/resl_logo.png)
- [docs/_static/viterbi_logo.png](docs/_static/viterbi_logo.png)
- [docs/_templates/footer.html](docs/_templates/footer.html)
- [scripts/ci/check_docs_only.sh](scripts/ci/check_docs_only.sh)
- [scripts/ci/check_no_deps_changed.sh](scripts/ci/check_no_deps_changed.sh)
- [scripts/ci/check_precommit.sh](scripts/ci/check_precommit.sh)

</details>



This document provides a detailed explanation of Garage's Continuous Integration (CI) pipeline, which automates testing, validation, and deployment processes. The CI pipeline ensures code quality, compatibility, and functionality across the codebase. For information about the testing system itself, see [Testing System](#5.3).

## Overview

The Garage CI pipeline is built using GitHub Actions and is responsible for validating all contributions to the codebase. It runs a series of automated checks and tests whenever code changes are pushed, ensuring that new contributions maintain the project's quality standards before being merged.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        Push["Push to master"]
        PR["Pull request to master"]
        Schedule["Daily scheduled run (9:00 UTC)"]
        ReleaseTag["Release candidate tag"]
        ForkPR["Fork PR with 'ok-to-test' command"]
    end

    subgraph "Pipeline Steps"
        BuildDocker["Build Docker Container"]
        PreCommit["Pre-commit Checks"]
        Tests["Test Suites"]
        Deploy["Deploy to PyPI (on release tags)"]
    end

    subgraph "Test Suites"
        DocTests["Documentation Tests"]
        NormalTests["Normal Tests"]
        LargeTests["Large Tests"]
        MujocoTests["MuJoCo Tests"]
        MujocoLongTests["Large MuJoCo Tests"]
        NightlyTests["Nightly Tests (scheduled only)"]
    end

    Push --> BuildDocker
    PR --> BuildDocker
    Schedule --> BuildDocker
    ReleaseTag --> BuildDocker
    ForkPR --> BuildDocker
    
    BuildDocker --> PreCommit
    PreCommit --> Tests
    Tests --> Deploy
    
    Tests --> DocTests
    Tests --> NormalTests
    Tests --> LargeTests
    Tests --> MujocoTests
    Tests --> MujocoLongTests
    Tests --> NightlyTests
```

Sources: [.github/workflows/ci.yml:1-482]()

## Workflow Triggers

The CI pipeline can be triggered by several events:

1. **Push to master branch**: Runs when code is pushed directly to master
2. **Pull requests to master**: Runs when a PR is opened or updated
3. **Daily scheduled run**: Automatic daily execution at 9:00 UTC
4. **Release candidate tags**: Runs for tags matching `v20[2-9][0-9].[0-9][0-9].[0-9]+rc[0-9]`
5. **Repository dispatch events**: For fork PRs with the "ok-to-test-command"

Special handling is implemented for pull requests from forks due to security constraints with GitHub Actions.

Sources: [.github/workflows/ci.yml:14-27]()

## Docker-Based Execution Environment

The Garage CI pipeline uses Docker to create a consistent environment for all tests, ensuring reproducibility across different environments.

```mermaid
flowchart LR
    subgraph "Docker Container Build Process"
        BuildImage["Build garage-dev image"]
        CacheImage["Cache image in GitHub Package Registry"]
        PullImage["Pull image for test jobs"]
    end

    subgraph "Docker Image Contents"
        GarageCode["Garage source code"]
        Dependencies["Dependencies & dev tools"]
        PythonEnv["Python environment"]
        MuJoCo["MuJoCo (when needed)"]
    end

    BuildImage --> CacheImage
    CacheImage --> PullImage
    
    PullImage --> GarageCode
    PullImage --> Dependencies
    PullImage --> PythonEnv
    PullImage --> MuJoCo
```

The Docker container:
- Is built from the `garage-dev` target in `docker/Dockerfile`
- Is cached in GitHub Package Registry to speed up subsequent runs
- Contains all dependencies needed for testing
- Is used consistently across all test jobs

Sources: [.github/workflows/ci.yml:55-93](), [.github/workflows/ci.yml:73-81]()

## CI Pipeline Jobs

### Pre-commit Checks

Pre-commit checks run a series of code quality tools before testing:

- Code style checks (flake8, yapf, etc.)
- Import sorting (isort)
- Type checking (mypy)
- Commit message verification

```mermaid
flowchart TD
    PR["Pull Request"] --> FetchCommits["Fetch commit range"]
    FetchCommits --> RunPreCommit["Run pre-commit hooks"]
    FetchCommits --> CheckCommitMsg["Check commit messages"]
    
    RunPreCommit --> Pass["Pass ✓"] & Fail["Fail ✗"]
    CheckCommitMsg --> Pass & Fail
```

Sources: [.github/workflows/ci.yml:95-130](), [scripts/ci/check_precommit.sh:1-28]()

### Test Suite Jobs

The CI pipeline includes several test suite jobs, each focusing on different aspects of the codebase:

| Test Job | Description | Test Selection |
|----------|-------------|----------------|
| Normal Tests | Basic functionality tests | Not GPU, nightly, huge, flaky, large, mujoco, or mujoco_long |
| Large Tests | Larger, more time-consuming tests | Tests marked as "large" |
| MuJoCo Tests | Tests requiring MuJoCo simulator | Tests marked as "mujoco" |
| Large MuJoCo Tests | Longer tests requiring MuJoCo | Tests marked as "mujoco_long" |
| Doctest | Validates code examples in documentation | Runs through Sphinx doctest |
| Nightly Tests | Long-running tests (scheduled only) | Tests marked as "nightly" |

All test jobs:
- Use the same Docker container
- Report code coverage to Codecov
- Run with pytest and have automatic retry for flaky tests

Sources: [.github/workflows/ci.yml:133-161](), [.github/workflows/ci.yml:164-205](), [.github/workflows/ci.yml:208-250](), [.github/workflows/ci.yml:253-294](), [.github/workflows/ci.yml:297-338](), [.github/workflows/ci.yml:341-361]()

### Environment Verification Jobs

These jobs verify that Garage can be properly installed in different environments:

1. **Conda Environment**: Verifies installation in a fresh Conda environment
2. **Pipenv Environment**: Verifies installation using Pipenv (currently disabled due to performance issues)

These tests run only during scheduled builds to avoid slowing down regular PR checks.

Sources: [.github/workflows/ci.yml:363-409](), [.github/workflows/ci.yml:402-439]()

### PyPI Deployment

When a release tag is pushed, the CI pipeline automatically deploys the package to PyPI:

```mermaid
flowchart LR
    Tag["Release Tag"] --> TestSuites["All Test Suites Pass"]
    TestSuites --> UpdateVersion["Update Version Number"]
    UpdateVersion --> BuildDist["Build Distribution"]
    BuildDist --> DeployPyPI["Deploy to PyPI"]
```

The deployment process:
1. Runs only for tags matching the release pattern
2. Updates the version number based on the tag
3. Builds a source distribution package
4. Uses PyPI's official GitHub Action to publish

Sources: [.github/workflows/ci.yml:442-466]()

## Integration with Mergify

The CI pipeline integrates with Mergify to automate PR merging when all checks pass and approval requirements are met.

```mermaid
flowchart TD
    PR["Pull Request"] --> CIChecks["CI Checks"]
    CIChecks --> CodeCov["Codecov Coverage"]
    CIChecks --> Tests["All Test Suites"]
    CIChecks --> PreCommit["Pre-commit Checks"]
    CIChecks --> Docs["Documentation Build"]
    
    CodeCov & Tests & PreCommit & Docs --> Approval["PR Approvals"]
    Approval --> ReadyLabel["'ready-to-merge' Label"]
    ReadyLabel --> Mergify["Mergify Automation"]
    Mergify --> Merge["Squash & Merge"]
    Merge --> DeleteBranch["Delete Branch"]
```

Mergify has different merge rules:
- Regular contributors need 2 approvals including one from a maintainer
- Maintainers need only 1 approval
- Documentation-only changes have simplified requirements
- Special rules for backports to release branches

Sources: [.mergify.yml:1-153]()

## Special Handling for Fork PRs

Pull requests from forks require special handling due to GitHub Actions security restrictions:

1. Fork PRs don't have access to repository secrets
2. A repository dispatch event with "ok-to-test-command" is needed to run CI
3. A comment with a link to CI output is posted on the fork PR
4. Check results are updated on the original PR using GitHub Checks API

This ensures security while still providing CI feedback for external contributors.

Sources: [.github/workflows/ci.yml:30-53](), [.github/workflows/ci.yml:86-92](), [.github/workflows/ci.yml:123-130]()

## Code Coverage Reporting

Each test job reports code coverage information to Codecov:

```mermaid
flowchart LR
    TestJob["Test Job"] --> RunTests["Run Tests with Coverage"]
    RunTests --> GenerateReport["Generate Coverage XML"]
    GenerateReport --> UploadCoverage["Upload to Codecov"]
    UploadCoverage --> CoverageReport["Coverage Report on PR"]
```

The pipeline:
- Uses pytest's coverage plugin to generate coverage data
- Uploads reports to Codecov with automatic retries
- Produces both overall and diff coverage reports
- Integrates with GitHub PR checks via Codecov

Sources: [.github/workflows/ci.yml:177-198](), [.github/workflows/ci.yml:223-242](), [.github/workflows/ci.yml:267-286](), [.github/workflows/ci.yml:310-330]()

## Scheduled Maintenance Tasks

The daily scheduled CI run includes additional maintenance tasks:

1. **Nightly Tests**: Runs longer tests marked as "nightly"
2. **Environment Verification**: Tests installation in fresh environments
3. **Dependency Compatibility Checks**: Verifies compatibility with latest dependencies

These tasks help catch issues that might not be apparent during regular PR testing.

Sources: [.github/workflows/ci.yml:341-361](), [.github/workflows/ci.yml:363-400]()

## CI Pipeline Management

The CI pipeline is configured through the following key files:

| File | Purpose |
|------|---------|
| `.github/workflows/ci.yml` | Main CI workflow configuration |
| `.mergify.yml` | Automated merge rules |
| `scripts/ci/check_precommit.sh` | Pre-commit validation script |
| `scripts/ci/check_docs_only.sh` | Documentation-only change detection |
| `scripts/ci/check_no_deps_changed.sh` | Dependency change detection |

To modify the CI pipeline, contributors should update these files and test changes on a fork before submitting a PR.

Sources: [.github/workflows/ci.yml:1-482](), [.mergify.yml:1-153](), [scripts/ci/check_precommit.sh:1-28](), [scripts/ci/check_docs_only.sh:1-29](), [scripts/ci/check_no_deps_changed.sh:1-39]()