# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/04-experiments/slurm-details.md](docs/04-experiments/slurm-details.md)
- [docs/06-architecture/message-passing.md](docs/06-architecture/message-passing.md)
- [docs/06-architecture/overview.md](docs/06-architecture/overview.md)
- [docs/07-advanced-topics/batched-non-batched.md](docs/07-advanced-topics/batched-non-batched.md)
- [docs/07-advanced-topics/double-buffered.md](docs/07-advanced-topics/double-buffered.md)
- [docs/07-advanced-topics/sync-async.md](docs/07-advanced-topics/sync-async.md)
- [docs/09-environment-integrations/atari.md](docs/09-environment-integrations/atari.md)
- [docs/09-environment-integrations/mujoco.md](docs/09-environment-integrations/mujoco.md)
- [docs/09-environment-integrations/vizdoom.md](docs/09-environment-integrations/vizdoom.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)

</details>



This document provides a comprehensive introduction to Sample Factory, covering its purpose as a high-throughput reinforcement learning framework, core architectural principles, and key components. For detailed information about installation and setup, see [Installation and Setup](#2.1). For specific environment integrations, see [Built-in Environments](#5.2).

## What is Sample Factory

Sample Factory is a high-throughput reinforcement learning codebase focused on very efficient synchronous and asynchronous implementations of policy gradients, specifically Proximal Policy Optimization (PPO) and its asynchronous variant APPO. The framework is designed to maximize learning throughput while minimizing training time and hardware requirements across a wide range of domains.

The system is built around a distributed, modular architecture that separates RL training into independent components that can be accelerated and parallelized independently. This enables optimal performance across different environment types, from CPU-based simulations to GPU-accelerated physics engines.

**Sources:** [README.md:32-37](), [docs/index.md:26-31](), [setup.py:44-51]()

## Key Features

Sample Factory provides several distinguishing capabilities:

| Feature Category | Capabilities |
|-----------------|-------------|
| **Architecture** | Highly optimized distributed algorithm architecture, synchronous and asynchronous training modes |
| **Environments** | CPU-based and GPU-accelerated environment support, vectorized and non-vectorized environments |
| **Training Modes** | Single-agent, multi-agent, self-play, population-based training (PBT) |
| **Action/Observation Spaces** | Discrete, continuous, hybrid action spaces; vector-based, image-based, dictionary observations |
| **Development** | Serial single-process mode for debugging, automatic model architecture creation |
| **Integration** | HuggingFace Hub integration, WandB and Tensorboard monitoring, custom environment support |

The framework automatically creates model architectures by parsing action and observation space specifications, while supporting custom model architectures for specialized use cases.

**Sources:** [README.md:51-66](), [docs/index.md:45-59](), [setup.py:56-73]()

## High-Level System Architecture

The following diagram shows the main system components and their relationships, using the actual code entity names:

```mermaid
graph TB
    subgraph "Main Process"
        Runner["Runner<br/>(run_rl.py)"]
        EventLoop["EventLoop<br/>(signal-slot-mp)"]
    end
    
    subgraph "Sampling Subsystem"
        Sampler["Sampler<br/>(sampler.py)"]
        RolloutWorkers["RolloutWorker[]<br/>(rollout_worker.py)"]
        InferenceWorkers["InferenceWorker[]<br/>(inference_worker.py)"]
        VectorEnvRunner["VectorEnvRunner<br/>(vector_env_runner.py)"]
    end
    
    subgraph "Learning Subsystem"
        Batcher["Batcher<br/>(batcher.py)"]
        Learner["Learner<br/>(learner.py)"]
        PolicyWorker["PolicyWorker<br/>(policy_worker.py)"]
    end
    
    subgraph "Shared Resources"
        BufferMgr["BufferMgr<br/>(shared_buffers.py)"]
        ParamServer["ParameterServer<br/>(param_server.py)"]
        InferenceQueues["inference_queues<br/>(multiprocessing.Queue)"]
    end
    
    Runner --> EventLoop
    Runner --> Sampler
    Runner --> Batcher
    Runner --> Learner
    
    EventLoop -.->|"signals/slots"| Sampler
    EventLoop -.->|"signals/slots"| Batcher
    EventLoop -.->|"signals/slots"| Learner
    
    Sampler --> RolloutWorkers
    Sampler --> InferenceWorkers
    RolloutWorkers --> VectorEnvRunner
    
    RolloutWorkers --> InferenceQueues
    InferenceWorkers --> InferenceQueues
    
    RolloutWorkers --> BufferMgr
    InferenceWorkers --> BufferMgr
    Batcher --> BufferMgr
    
    InferenceWorkers --> ParamServer
    Learner --> ParamServer
    PolicyWorker --> ParamServer
    
    Batcher --> Learner
```

The architecture implements asynchronous message passing between components using a signal-slot mechanism, while data flows through shared memory buffers to minimize overhead. The `Runner` class serves as the central orchestrator that bootstraps and coordinates all system components.

**Sources:** [docs/06-architecture/overview.md:6-45](), [docs/06-architecture/message-passing.md:7-16]()

## Core Component Responsibilities

### Training Pipeline Components

```mermaid
graph LR
    subgraph "Data Collection"
        RolloutWorker["RolloutWorker<br/>env.step()"]
        VectorEnvRunner["VectorEnvRunner<br/>trajectory collection"]
    end
    
    subgraph "Policy Inference"
        InferenceWorker["InferenceWorker<br/>policy.forward()"]
        PolicyWorker["PolicyWorker<br/>neural network"]
    end
    
    subgraph "Learning Pipeline"
        Batcher["Batcher<br/>trajectory batching"]
        Learner["Learner<br/>SGD optimization"]
    end
    
    subgraph "Coordination"
        Runner["Runner<br/>system orchestration"]
        Sampler["Sampler<br/>worker coordination"]
    end
    
    RolloutWorker --> VectorEnvRunner
    VectorEnvRunner -.->|"observations"| InferenceWorker
    InferenceWorker --> PolicyWorker
    PolicyWorker -.->|"actions"| VectorEnvRunner
    VectorEnvRunner -.->|"trajectories"| Batcher
    Batcher --> Learner
    Learner -.->|"updated weights"| PolicyWorker
    
    Runner --> Sampler
    Sampler --> RolloutWorker
    Sampler --> InferenceWorker
```

Each component has specific responsibilities in the training pipeline:

- **RolloutWorker**: Manages environment simulation by calling `env.step()` and collecting observations, actions, and rewards
- **InferenceWorker**: Performs policy inference by running neural network forward passes to generate actions
- **Batcher**: Aggregates trajectories from multiple rollout workers into training datasets
- **Learner**: Executes SGD optimization on batched trajectory data to update policy parameters
- **Runner**: Orchestrates the entire system lifecycle, handles configuration, and manages component communication

The number of each component type is configurable via command-line parameters such as `--num_workers`, `--policy_workers_per_policy`, and `--num_batches_per_epoch`.

**Sources:** [docs/06-architecture/overview.md:32-76]()

## Communication and Data Flow

Sample Factory uses two primary mechanisms for inter-component communication:

### Signal-Slot Message Passing

The system implements an asynchronous message passing protocol inspired by Qt's signals and slots, enabling components to communicate across process boundaries:

```mermaid
graph TD
    subgraph "Signal Examples"
        TrajectorySignal["'p{policy_id}_trajectories'<br/>(rollout → batcher)"]
        AdvanceSignal["'advance{worker_idx}'<br/>(inference → rollout)"]
        WeightSignal["'updated_weights'<br/>(learner → inference)"]
    end
    
    subgraph "EventLoop Processing"
        EventLoop["EventLoop.process_signals()"]
        SignalQueue["signal_queue<br/>(faster-fifo)"]
        SlotDispatch["slot_dispatch()"]
    end
    
    TrajectorySignal --> SignalQueue
    AdvanceSignal --> SignalQueue  
    WeightSignal --> SignalQueue
    SignalQueue --> EventLoop
    EventLoop --> SlotDispatch
```

### Shared Memory Buffers

Data-intensive communication uses shared memory buffers managed by `BufferMgr` to avoid serialization overhead:

- Trajectory data flows from `RolloutWorker` to `Batcher` via shared tensors
- Neural network weights are distributed from `Learner` to `InferenceWorker` instances via `ParameterServer`
- Observations and actions are passed through shared memory between rollout and inference components

**Sources:** [docs/06-architecture/message-passing.md:17-39](), [docs/06-architecture/overview.md:20-24]()

## Environment Integration

Sample Factory provides a unified interface for diverse environment types through the `make_env` system and environment wrappers. The framework supports both synchronous and asynchronous execution modes, with automatic adaptation for CPU-based and GPU-accelerated environments.

For detailed information about specific environment integrations, see [Environment System](#5.1) and [Built-in Environments](#5.2). For creating custom environments, see [Custom Environments](#5.3).

For comprehensive architectural details, see [Core Architecture](#3). For training system specifics, see [Training System](#4). For configuration options, see [Configuration System](#7.1).

**Sources:** [README.md:110-111](), [docs/index.md:61-66]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)

</details>



This document provides an overview of Sample Factory and guides you through the essential steps to begin training reinforcement learning agents. It covers the basic workflow, system requirements, and fundamental usage patterns to get you productive quickly.

For detailed installation instructions, see [Installation and Setup](#2.1). For a comprehensive step-by-step tutorial, see [Quick Start Tutorial](#2.2). For understanding the underlying architecture, see [Core Architecture](#3).

## What is Sample Factory?

Sample Factory is a high-throughput reinforcement learning framework designed for efficient training of policy gradient agents, particularly PPO (Proximal Policy Optimization). It achieves exceptional performance through its distributed architecture that separates environment sampling, policy inference, and learning into parallel processes.

**Core Workflow: User Commands to Training Pipeline**

```mermaid
graph TD
    User["👤 User"] --> CMD["🖥️ Command Line Interface"]
    CMD --> TrainScript["📄 train_*.py scripts"]
    CMD --> EnjoyScript["📄 enjoy_*.py scripts"] 
    CMD --> EvalScript["📄 fast_eval_*.py scripts"]
    
    TrainScript --> ParseArgs["🔧 arguments.py"]
    ParseArgs --> RunRL["⚙️ run_rl()"]
    RunRL --> Runner["🎯 Runner"]
    
    Runner --> Sampler["🎲 sampling workers"]
    Runner --> Learner["🧠 learner workers"] 
    Runner --> Batcher["📦 batcher workers"]
    
    Sampler --> Envs["🎮 Environments"]
    Learner --> Models["🤖 Neural Networks"]
    
    EnjoyScript --> EvalAPI["📊 EvalSamplingAPI"]
    EvalScript --> EvalAPI
    EvalAPI --> Envs
    
    subgraph "Core Framework"
        RunRL
        Runner  
        Sampler
        Learner
        Batcher
    end
    
    subgraph "User Interface"
        TrainScript
        EnjoyScript
        EvalScript
    end
```

Sources: [README.md:79-111](), [setup.py:41-95]()

## System Requirements

Sample Factory supports Linux and macOS environments. Windows is not currently supported. The framework requires Python 3.8 or later and has been tested across various hardware configurations from single CPU machines to multi-GPU clusters.

**Dependencies and Installation Options**

| Component | Installation Command | Purpose |
|-----------|---------------------|---------|
| Core Framework | `pip install sample-factory` | Basic RL training capabilities |
| Atari Environments | `pip install sample-factory[atari]` | Classic arcade game environments |
| Mujoco Environments | `pip install sample-factory[mujoco]` | Physics simulation environments |
| VizDoom Environments | `pip install sample-factory[vizdoom]` | 3D FPS game environments |
| NetHack Environment | `pip install sample-factory[nethack]` | Text-based dungeon crawler |
| Development Tools | `pip install sample-factory[dev]` | Testing, formatting, documentation |

Sources: [setup.py:56-95](), [README.md:70-78]()

## Basic Usage Pattern

Sample Factory follows a consistent command-line interface pattern across all supported environments. The framework uses a modular approach where environment-specific scripts handle setup while the core framework manages training.

**Command Structure Mapping**

```mermaid
graph LR
    subgraph "User Commands"
        TrainCmd["python -m sf_examples.ENV.train_ENV"]
        EnjoyCmd["python -m sf_examples.ENV.enjoy_ENV"] 
        EvalCmd["python -m sf_examples.ENV.fast_eval_ENV"]
    end
    
    subgraph "Script Modules"
        TrainModule["sf_examples/ENV/train_ENV.py"]
        EnjoyModule["sf_examples/ENV/enjoy_ENV.py"]
        EvalModule["sf_examples/ENV/fast_eval_ENV.py"]
    end
    
    subgraph "Core Functions"
        RunRL["sample_factory.train()"]
        EvalAPI["sample_factory.enjoy()"]
        FastEval["sample_factory.evaluate()"]
    end
    
    subgraph "Configuration"
        ArgParser["add_extra_params_func()"]
        EnvRegistry["register_env()"]
        ModelRegistry["register_model()"]
    end
    
    TrainCmd --> TrainModule
    EnjoyCmd --> EnjoyModule
    EvalCmd --> EvalModule
    
    TrainModule --> RunRL
    EnjoyModule --> EvalAPI
    EvalModule --> FastEval
    
    TrainModule --> ArgParser
    TrainModule --> EnvRegistry
    TrainModule --> ModelRegistry
```

Sources: [README.md:81-101](), [sf_examples structure referenced in setup.py:92]()

## Essential Training Workflow

The typical Sample Factory workflow involves three main phases: training, evaluation, and monitoring. Each phase uses specific command patterns and produces distinct outputs.

**Training Session Lifecycle**

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "train_*.py"
    participant Runner
    participant Workers as "Sampling/Learning Workers"
    participant Storage as "Checkpoints & Logs"
    
    User->>TrainScript: "python -m sf_examples.ENV.train_ENV --env=ENV_NAME --experiment=EXP_NAME"
    TrainScript->>Runner: "Initialize training components"
    Runner->>Workers: "Start parallel processes"
    
    loop Training Loop
        Workers->>Workers: "Environment interaction & learning"
        Workers->>Storage: "Save periodic checkpoints"
        Workers->>Storage: "Log training metrics"
    end
    
    User->>TrainScript: "Ctrl+C (stop training)"
    TrainScript->>Storage: "Save final checkpoint"
    
    User->>TrainScript: "python -m sf_examples.ENV.enjoy_ENV --experiment=EXP_NAME"
    TrainScript->>Storage: "Load trained model"
    TrainScript->>User: "Visualize agent performance"
```

Sources: [README.md:81-94](), [README.md:103-108]()

## Common Parameters and Configuration

Sample Factory uses a hierarchical configuration system where command-line arguments override default values. Key parameters control training behavior, resource allocation, and experiment organization.

**Essential Configuration Parameters**

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--env` | Environment identifier | `mujoco_ant`, `doom_basic` |
| `--experiment` | Experiment name for organization | `Ant_v1`, `DoomBasic_test` |
| `--train_dir` | Directory for checkpoints and logs | `./train_dir`, `./experiments` |
| `--num_workers` | Number of sampling processes | `16`, `32` |
| `--num_envs_per_worker` | Environments per worker process | `2`, `10` |
| `--train_for_env_steps` | Total environment interactions | `1000000`, `10000000` |

Sources: [README.md:84-100]()

## Monitoring and Evaluation

Sample Factory provides built-in monitoring through Tensorboard and optional WandB integration. The framework automatically logs training metrics and supports custom metric collection.

```bash
# Monitor training progress
tensorboard --logdir=./train_dir

# Evaluate trained agent with visualization  
python -m sf_examples.mujoco.enjoy_mujoco --env=mujoco_ant --experiment=Ant --train_dir=./train_dir

# Fast evaluation without rendering
python -m sf_examples.mujoco.fast_eval_mujoco --env=mujoco_ant --experiment=Ant --train_dir=./train_dir
```

Sources: [README.md:103-108]()

## Next Steps

Once you have Sample Factory installed, proceed to:

- [Installation and Setup](#2.1) for detailed installation instructions and environment-specific setup
- [Quick Start Tutorial](#2.2) for a hands-on walkthrough of training your first agent
- [Environment Integration](#5) to learn about supported environments and how to add custom ones
- [Configuration](#7) for comprehensive parameter tuning and advanced configuration options

The framework is designed to be extensible, allowing you to integrate custom environments, models, and training algorithms while leveraging the high-performance distributed training infrastructure.

Sources: [README.md:110-111](), [mkdocs.yml:120-184]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cover-ci.yml](.github/workflows/cover-ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/07-advanced-topics/profiling.md](docs/07-advanced-topics/profiling.md)
- [docs/09-environment-integrations/isaacgym.md](docs/09-environment-integrations/isaacgym.md)
- [docs/cfg-params.sh](docs/cfg-params.sh)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)
- [sf_examples/isaacgym_examples/train_isaacgym.py](sf_examples/isaacgym_examples/train_isaacgym.py)
- [tests/envs/pettingzoo/test_pettingzoo.py](tests/envs/pettingzoo/test_pettingzoo.py)

</details>



This document covers the installation process, system requirements, and initial setup for Sample Factory. It includes basic installation, optional dependencies for specific environments, and verification procedures. For information about running your first training experiment, see [Quick Start Tutorial](#2.2).

## System Requirements

Sample Factory supports **Linux** and **macOS** operating systems. Windows is not currently supported. The framework requires **Python 3.8 or higher**, with testing performed on Python 3.9, 3.10, and 3.11.

### Hardware Requirements

- **CPU**: Multi-core processor recommended for parallel sampling
- **Memory**: Minimum 8GB RAM, 16GB+ recommended for large-scale experiments  
- **GPU**: Optional but recommended for neural network training and GPU-accelerated environments
- **Storage**: Sufficient space for experiment logs, checkpoints, and trained models

*Sources: [README.md:76](), [setup.py:94](), [.github/workflows/test-ci.yml:18]()*

## Basic Installation

### Standard Installation

Install Sample Factory from PyPI using pip:

```bash
pip install sample-factory
```

This installs the core framework with essential dependencies including `torch`, `gymnasium`, `tensorboard`, `psutil`, and other required packages.

### Installation Dependency Structure

```mermaid
graph TD
    SF["sample-factory"] --> CORE["Core Dependencies"]
    SF --> EXTRAS["Optional Extras"]
    
    CORE --> numpy["numpy>=1.18.1,<2.0"]
    CORE --> torch["torch>=1.9,<3.0"]
    CORE --> gymnasium["gymnasium>=0.27,<1.0"]
    CORE --> tensorboard["tensorboard>=1.15.0"]
    CORE --> psutil["psutil>=5.7.0"]
    CORE --> wandb["wandb>=0.12.9"]
    CORE --> huggingface["huggingface-hub>=0.10.0"]
    CORE --> signal_slot["signal-slot-mp>=1.0.3"]
    
    EXTRAS --> atari["atari extras"]
    EXTRAS --> mujoco["mujoco extras"]
    EXTRAS --> vizdoom["vizdoom extras"]
    EXTRAS --> nethack["nethack extras"]
    EXTRAS --> envpool["envpool extras"]
    EXTRAS --> pettingzoo["pettingzoo extras"]
    EXTRAS --> onnx["onnx extras"]
    
    atari --> atari_gym["gymnasium[atari, accept-rom-license]"]
    mujoco --> mujoco_gym["gymnasium[mujoco]"]
    mujoco --> mujoco_lib["mujoco<2.5"]
    vizdoom --> vizdoom_lib["vizdoom<2.0"]
    nethack --> nle["nle ~= 1.0"]
```

*Sources: [setup.py:56-73](), [setup.py:17-26]()*

## Environment-Specific Installation

Sample Factory supports various RL environments through optional dependencies. Install specific environment support using pip extras:

### Atari Environments

```bash
pip install sample-factory[atari]
```

Installs support for Atari games through Gymnasium's Atari integration with ROM license acceptance.

### MuJoCo Environments

```bash
pip install sample-factory[mujoco]
```

Includes Gymnasium's MuJoCo integration and the MuJoCo physics engine (version <2.5).

### VizDoom Environments

```bash
pip install sample-factory[vizdoom]
```

Adds support for VizDoom first-person shooter environments.

### Multiple Environments

Install support for multiple environment types simultaneously:

```bash
pip install sample-factory[atari,mujoco,vizdoom]
```

### Complete Environment Support

For comprehensive environment support including all optional dependencies:

```bash
pip install sample-factory[atari,mujoco,vizdoom,nethack,envpool,pettingzoo,onnx]
```

*Sources: [setup.py:74-90](), [.github/workflows/test-ci.yml:34](), [README.md:81-96]()*

## Specialized Environment Setup

### IsaacGym Integration

IsaacGym requires special installation procedures as it's not available through PyPI:

1. **Install IsaacGym**: Download from NVIDIA at https://developer.nvidia.com/isaac-gym
2. **Install IsaacGymEnvs**: Install from https://github.com/NVIDIA-Omniverse/IsaacGymEnvs
3. **GPU Requirements**: NVIDIA GPU with CUDA support required
4. **Python Compatibility**: Python 3.8 is compatible with both IsaacGym and Sample Factory

### NetHack Learning Environment

```bash
pip install sample-factory[nethack]
```

Installs NetHack Learning Environment (nle) for roguelike game environments with specific Gymnasium version constraints.

*Sources: [docs/09-environment-integrations/isaacgym.md:3-7](), [setup.py:19-22]()*

## Development Installation

For contributors or users wanting to modify Sample Factory:

### Development Dependencies

```bash
pip install sample-factory[dev]
```

This installs additional tools including:
- **Code formatting**: `black`, `isort`
- **Testing**: `pytest`, `flake8`
- **Documentation**: `mkdocs-material` and related plugins
- **Distribution**: `twine`, `pre-commit`

### Editable Installation

Clone the repository and install in development mode:

```bash
git clone https://github.com/alex-petrenko/sample-factory.git
cd sample-factory
pip install -e .[dev]
```

*Sources: [setup.py:76-81](), [Makefile:28-42]()*

## Installation Verification

### Environment Verification Process

```mermaid
graph TD
    START["Installation Complete"] --> IMPORT["Import Test"]
    IMPORT --> CHECK_ENVS["Check Environment Support"]
    CHECK_ENVS --> RUN_BASIC["Run Basic Test"]
    RUN_BASIC --> SUCCESS["Verification Complete"]
    
    IMPORT --> IMPORT_FAIL["Import Failed"]
    CHECK_ENVS --> ENV_MISSING["Environment Missing"]
    RUN_BASIC --> TEST_FAIL["Test Failed"]
    
    IMPORT_FAIL --> DEPS["Check Dependencies"]
    ENV_MISSING --> INSTALL_EXTRA["Install Environment Extras"]
    TEST_FAIL --> LOGS["Check Error Logs"]
    
    DEPS --> RETRY["Retry Installation"]
    INSTALL_EXTRA --> RETRY
    LOGS --> DEBUG["Debug Configuration"]
```

### Basic Verification

Verify the installation by importing the library:

```python
import sample_factory
print(f"Sample Factory version: {sample_factory.__version__}")
```

### Environment-Specific Verification

Test specific environment integrations:

```bash
# Test Atari environments
python -c "from sf_examples.atari.train_atari import register_atari_components; print('Atari: OK')"

# Test MuJoCo environments  
python -c "from sf_examples.mujoco.train_mujoco import register_mujoco_components; print('MuJoCo: OK')"

# Test basic Gymnasium environments
python -c "from sf_examples.train_gym_env import register_gym_custom_components; print('Gym: OK')"
```

### Running Test Suite

Execute the automated test suite to verify installation:

```bash
pytest -s tests/test_precheck.py
```

This runs pre-installation checks and basic functionality tests.

*Sources: [tests/envs/pettingzoo/test_pettingzoo.py:28-29](), [.github/workflows/test-ci.yml:39-48]()*

## Configuration and File Structure

### Sample Factory Package Structure

After installation, Sample Factory provides the following key modules:

| Module | Purpose |
|--------|---------|
| `sample_factory.train` | Main training entry point |
| `sample_factory.cfg` | Configuration system |
| `sample_factory.algo` | Core RL algorithms |
| `sample_factory.envs` | Environment utilities |
| `sf_examples` | Example integrations |

### Initialization Verification

```mermaid
graph LR
    INSTALL["pip install sample-factory"] --> IMPORT["import sample_factory"]
    IMPORT --> CFG["sample_factory.cfg"]
    IMPORT --> TRAIN["sample_factory.train.run_rl"]
    IMPORT --> EXAMPLES["sf_examples.*"]
    
    CFG --> PARSE["parse_full_cfg()"]
    TRAIN --> RUN["run_rl(cfg)"]
    EXAMPLES --> ENV_SCRIPTS["train_*.py scripts"]
```

### Environment Registration

Verify that environment registration works correctly:

```python
from sample_factory.envs.env_utils import register_env
from sample_factory.envs.gymnasium.gymnasium_utils import make_gymnasium_env

# This should work without errors
register_env("CartPole-v1", make_gymnasium_env)
```

*Sources: [setup.py:91-93](), [sample_factory/train.py](), [sample_factory/cfg/arguments.py]()*

## Common Installation Issues

### Dependency Conflicts

- **PyTorch version conflicts**: Sample Factory requires `torch>=1.9,<3.0,!=1.13.0`
- **Gymnasium version**: Ensure `gymnasium>=0.27,<1.0` for compatibility
- **NumPy compatibility**: Use `numpy>=1.18.1,<2.0` to avoid breaking changes

### Platform-Specific Issues

- **macOS**: May require Xcode command line tools for some dependencies
- **Linux**: Ensure proper CUDA installation for GPU support
- **Conda environments**: Use conda for complex dependency management

### GPU Setup Verification

Verify GPU availability for PyTorch:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA devices: {torch.cuda.device_count()}")
```

*Sources: [setup.py:57-58](), [.github/workflows/test-ci.yml:31-35](), [sf_examples/isaacgym_examples/train_isaacgym.py:178]()*

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [setup.py](setup.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This page provides a hands-on tutorial for training your first agent with Sample Factory. It covers the essential steps from running a training command to evaluating your trained policy. For detailed installation instructions, see [Installation and Setup](#2.1). For comprehensive configuration options, see [Configuration System](#7.1).

## Training Your First Agent

### Basic Training Command

The simplest way to start training is using one of the built-in environment integrations. Let's train an agent on a Mujoco environment:

```bash
python -m sf_examples.mujoco.train_mujoco --env=mujoco_ant --experiment=Ant --train_dir=./train_dir
```

This command structure follows the pattern used throughout Sample Factory:
- `python -m sf_examples.<environment>.train_<environment>` - The training script for a specific environment family
- `--env=<environment_name>` - Specific environment within that family
- `--experiment=<experiment_name>` - Name for organizing your results
- `--train_dir=<directory>` - Where to save models, logs, and metrics

### Training Flow Overview

The following diagram shows what happens when you execute a training command:

```mermaid
graph TD
    CMD["python -m sf_examples.mujoco.train_mujoco"] --> PARSE["parse_sf_args()"]
    PARSE --> REG["register_env()"]
    REG --> CFG["parse_full_cfg()"]
    CFG --> RUN["run_rl()"]
    
    RUN --> RUNNER["Runner.init()"]
    RUNNER --> COMPONENTS["Initialize Components"]
    COMPONENTS --> SAMPLING["Start Sampling Workers"]
    COMPONENTS --> LEARNING["Start Learner Workers"]
    COMPONENTS --> BATCHER["Start Batcher"]
    
    SAMPLING --> ENV_STEPS["Environment Steps"]
    ENV_STEPS --> BUFFERS["Shared Memory Buffers"]
    BUFFERS --> BATCHER
    BATCHER --> LEARNING
    LEARNING --> PARAM_SERVER["Parameter Server"]
    PARAM_SERVER --> SAMPLING
    
    LEARNING --> SAVE["Save Checkpoints"]
    LEARNING --> MONITOR["TensorBoard Logging"]
```

Sources: [README.md:84-85](), [sf_examples/train_custom_env_custom_model.py:148-157]()

### Key Training Arguments

During training, you can control the process with these essential parameters:

| Argument | Default | Description |
|----------|---------|-------------|
| `--train_for_env_steps` | 10000000 | Total environment steps to train |
| `--num_workers` | Number of CPU cores | Number of parallel rollout workers |
| `--num_envs_per_worker` | 1 | Environments per worker process |
| `--batch_size` | 1024 | Batch size for learning |
| `--save_every_sec` | 120 | Checkpoint saving frequency |

Example with custom parameters:
```bash
python -m sf_examples.mujoco.train_mujoco \
    --env=mujoco_ant \
    --experiment=Ant_Custom \
    --train_dir=./experiments \
    --train_for_env_steps=5000000 \
    --num_workers=8 \
    --save_every_sec=60
```

Sources: [README.md:82-85](), [sf_examples/train_custom_env_custom_model.py:82-85]()

## Training Process Components

The following diagram shows the key code components involved in training:

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["main()"]
        REGISTER["register_custom_components()"]
        PARSE_ARGS["parse_custom_args()"]
        RUN_RL["run_rl(cfg)"]
    end
    
    subgraph "Configuration System"
        PARSE_SF["parse_sf_args()"]
        ADD_PARAMS["add_extra_params()"]
        PARSE_FULL["parse_full_cfg()"]
    end
    
    subgraph "Environment Registration"
        REG_ENV["register_env()"]
        MAKE_ENV["make_custom_env_func()"]
        ENV_CLASS["CustomEnv"]
    end
    
    subgraph "Training Loop"
        RUNNER["Runner"]
        SAMPLER["Sampler"]
        LEARNER["Learner"]
        BATCHER["Batcher"]
    end
    
    MAIN --> REGISTER
    MAIN --> PARSE_ARGS
    MAIN --> RUN_RL
    
    REGISTER --> REG_ENV
    REG_ENV --> MAKE_ENV
    MAKE_ENV --> ENV_CLASS
    
    PARSE_ARGS --> PARSE_SF
    PARSE_ARGS --> ADD_PARAMS
    PARSE_ARGS --> PARSE_FULL
    
    RUN_RL --> RUNNER
    RUNNER --> SAMPLER
    RUNNER --> LEARNER
    RUNNER --> BATCHER
```

Sources: [sf_examples/train_custom_env_custom_model.py:148-157](), [sf_examples/train_custom_env_custom_model.py:134-137](), [sf_examples/train_custom_env_custom_model.py:139-146]()

## Monitoring Training Progress

### TensorBoard Integration

Monitor your training in real-time using TensorBoard:

```bash
tensorboard --logdir=./train_dir
```

Key metrics to watch:
- `train/policy_loss` - Policy gradient loss
- `train/value_loss` - Value function loss  
- `train/episode_reward` - Episode rewards over time
- `train/fps` - Training throughput (frames per second)
- `policy_stats/lr` - Current learning rate

### Training Output

Sample Factory provides detailed console output during training:

```
[INFO] Fps stats: fps_avg:4327.5, fps_policy_inference:8234.2, fps_sampling:5128.7
[INFO] Policy 0 training iteration 150, env steps 3840000, lr 0.0003
[INFO] Train stats: reward=5.23, len=982.1, policy_lag=0.05
```

The training automatically saves checkpoints to your `train_dir` with the structure:
```
train_dir/
├── <experiment_name>/
│   ├── checkpoint_*.pth
│   ├── config.json
│   └── summaries/
```

Sources: [README.md:103-107]()

## Evaluating Your Trained Agent

### Basic Evaluation

Once training is complete (or while it's running), evaluate your agent:

```bash
python -m sf_examples.mujoco.enjoy_mujoco --env=mujoco_ant --experiment=Ant --train_dir=./train_dir
```

This loads the latest checkpoint and runs the policy in the environment with rendering enabled.

### Fast Evaluation

For quick performance assessment without rendering:

```bash
python -m sf_examples.mujoco.fast_eval_mujoco \
    --env=mujoco_ant \
    --experiment=Ant \
    --train_dir=./train_dir \
    --sample_env_episodes=128 \
    --num_workers=16 \
    --num_envs_per_worker=2
```

This runs parallel evaluation across multiple workers for faster statistical assessment.

Sources: [README.md:87-94]()

## Different Environment Examples

### Visual Environment (VizDoom)

For pixel-based environments like VizDoom:

```bash
# Training
python -m sf_examples.vizdoom.train_vizdoom \
    --env=doom_basic \
    --experiment=DoomBasic \
    --train_dir=./train_dir \
    --num_workers=16 \
    --num_envs_per_worker=10 \
    --train_for_env_steps=1000000

# Evaluation
python -m sf_examples.vizdoom.enjoy_vizdoom \
    --env=doom_basic \
    --experiment=DoomBasic \
    --train_dir=./train_dir
```

### Custom Environment

You can also create and train on custom environments. Here's the basic structure:

```bash
python -m sf_examples.train_custom_env_custom_model \
    --algo=APPO \
    --env=my_custom_env_v1 \
    --experiment=example \
    --save_every_sec=5 \
    --experiment_summaries_interval=10
```

Sources: [README.md:96-101](), [sf_examples/train_custom_env_custom_model.py:1-7]()

## Training Lifecycle

The complete training workflow follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant CLI["Command Line"]
    participant Config["Configuration System"]
    participant Runner
    participant Sampler
    participant Learner
    participant Env["Environment"]
    
    User->>CLI: "python -m sf_examples.*.train_*"
    CLI->>Config: "parse_sf_args()"
    Config->>CLI: "parsed configuration"
    CLI->>Runner: "run_rl(cfg)"
    
    Runner->>Sampler: "start sampling workers"
    Runner->>Learner: "start learner workers"
    
    loop Training Loop
        Sampler->>Env: "reset(), step(action)"
        Env->>Sampler: "observations, rewards"
        Sampler->>Learner: "trajectory data"
        Learner->>Learner: "policy optimization"
        Learner->>Sampler: "updated policy weights"
        
        Learner->>Runner: "training metrics"
        Runner->>User: "console logging"
    end
    
    User->>CLI: "Ctrl+C (stop training)"
    Runner->>Runner: "save final checkpoint"
```

Sources: [README.md:79-85](), [sample_factory/algo/utils/model_sharing.py:37-44]()

## Next Steps

After completing this tutorial, you can:

1. **Explore Advanced Features**: See [Advanced Topics](#8) for Population-Based Training, multi-agent scenarios, and custom models
2. **Customize Your Environment**: Learn about [Custom Environments](#5.3) to create your own training scenarios  
3. **Optimize Performance**: Check [Configuration](#7.2) for hyperparameter tuning
4. **Monitor Training**: Set up [WandB Integration](#6.2) for advanced experiment tracking
5. **Share Your Models**: Use [HuggingFace Integration](#6.3) to share trained agents

Sources: [README.md:110-111]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/04-experiments/slurm-details.md](docs/04-experiments/slurm-details.md)
- [docs/06-architecture/message-passing.md](docs/06-architecture/message-passing.md)
- [docs/06-architecture/overview.md](docs/06-architecture/overview.md)
- [docs/07-advanced-topics/batched-non-batched.md](docs/07-advanced-topics/batched-non-batched.md)
- [docs/07-advanced-topics/double-buffered.md](docs/07-advanced-topics/double-buffered.md)
- [docs/07-advanced-topics/sync-async.md](docs/07-advanced-topics/sync-async.md)
- [docs/09-environment-integrations/atari.md](docs/09-environment-integrations/atari.md)
- [docs/09-environment-integrations/mujoco.md](docs/09-environment-integrations/mujoco.md)
- [docs/09-environment-integrations/vizdoom.md](docs/09-environment-integrations/vizdoom.md)
- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)

</details>



This document describes Sample Factory's distributed reinforcement learning architecture, focusing on the core components, their relationships, and the design principles that enable high-throughput training. For information about specific training parameters and configuration options, see [Configuration](#7). For details about environment integration, see [Environment Integration](#5).

## Design Principles

Sample Factory achieves high throughput through a modular, distributed architecture built on three key principles:

1. **Component Separation**: Training is split into independent, specialized components that can be parallelized separately
2. **Asynchronous Communication**: Components interact through signals and shared memory buffers rather than blocking synchronous calls  
3. **Flexible Deployment**: Components can run in separate processes for parallelization or in a single process for debugging

The system operates by decomposing the traditional RL training loop into discrete stages, each handled by dedicated components that communicate asynchronously.

Sources: [docs/06-architecture/overview.md:10-25](), [sample_factory/algo/runners/runner.py:80-87]()

## Core Component Overview

```mermaid
graph TB
    subgraph "Central Orchestration"
        Runner["Runner<br/>(EventLoopObject)"]
        EventLoop["EventLoop<br/>(Message Hub)"]
    end
    
    subgraph "Data Collection"
        Sampler["AbstractSampler<br/>(Interface)"]
        RolloutWorkers["RolloutWorker[]<br/>(Environment Simulation)"]
        InferenceWorkers["InferenceWorker[]<br/>(Policy Forward Pass)"]
    end
    
    subgraph "Learning Pipeline"
        Batcher["Batcher<br/>(Trajectory Aggregation)"]
        LearnerWorker["LearnerWorker<br/>(Policy Optimization)"]
        Learner["Learner<br/>(SGD Implementation)"]
    end
    
    subgraph "Shared Resources"
        BufferMgr["BufferMgr<br/>(Memory Management)"]
        ParameterServer["ParameterServer<br/>(Weight Sharing)"]
        PolicyVersions["policy_versions_tensor<br/>(Version Tracking)"]
    end
    
    Runner --> EventLoop
    Runner --> Sampler
    Runner --> Batcher
    Runner --> LearnerWorker
    
    Sampler --> RolloutWorkers
    Sampler --> InferenceWorkers
    
    LearnerWorker --> Learner
    Learner --> ParameterServer
    
    BufferMgr --> RolloutWorkers
    BufferMgr --> Batcher
    ParameterServer --> InferenceWorkers
    PolicyVersions --> Learner
    PolicyVersions --> InferenceWorkers
```

Sources: [sample_factory/algo/runners/runner.py:98-100](), [sample_factory/algo/learning/learner.py:125-177](), [sample_factory/algo/utils/shared_buffers.py:152-154]()

## Component Responsibilities

### Runner System

The `Runner` class serves as the central orchestrator, managing the lifecycle of all components and coordinating the training process.

| Component | File Location | Primary Responsibilities |
|-----------|---------------|--------------------------|
| `Runner` | [sample_factory/algo/runners/runner.py:80]() | System initialization, component coordination, statistics collection |
| `EventLoop` | signal_slot library | Message routing, event processing |
| `AlgoObserver` | [sample_factory/algo/runners/runner.py:52]() | Training lifecycle hooks, custom metrics |

The `Runner` creates and connects all system components, manages periodic tasks like checkpointing, and aggregates statistics from distributed workers.

```mermaid
graph LR
    subgraph "Runner Lifecycle"
        Init["init()<br/>Component Creation"]
        Connect["connect_components()<br/>Signal-Slot Wiring"]
        Start["_on_start()<br/>Process Spawning"]
        Monitor["Periodic Tasks<br/>Stats, Checkpoints"]
        Stop["_stop_training()<br/>Graceful Shutdown"]
    end
    
    Init --> Connect
    Connect --> Start
    Start --> Monitor
    Monitor --> Stop
```

Sources: [sample_factory/algo/runners/runner.py:521-542](), [sample_factory/algo/runners/runner.py:626-678]()

### Data Collection Pipeline

```mermaid
graph TB
    subgraph "Sampling Architecture"
        AbstractSampler["AbstractSampler<br/>(sampler.py)"]
        VectorEnvRunner["VectorEnvRunner<br/>(Environment Interface)"]
        RolloutWorker["RolloutWorker<br/>(worker_process.py)"]
        InferenceWorker["InferenceWorker<br/>(policy_worker.py)"]
    end
    
    subgraph "Data Flow"
        Observations["observations<br/>(TensorDict)"]
        Actions["actions<br/>(policy_output_tensors)"]
        Trajectories["trajectories<br/>(traj_buffer_queues)"]
    end
    
    RolloutWorker --> Observations
    Observations --> InferenceWorker
    InferenceWorker --> Actions
    Actions --> RolloutWorker
    RolloutWorker --> Trajectories
```

The sampling system handles environment interaction through specialized workers:

- **Rollout Workers**: Execute environment steps, collect observations and rewards
- **Inference Workers**: Generate actions using the current policy
- **Sampler**: Coordinates workers and manages data flow between them

Sources: [sample_factory/algo/utils/shared_buffers.py:120-149](), [docs/06-architecture/overview.md:47-61]()

### Learning Pipeline

The learning pipeline transforms collected trajectories into policy updates:

```mermaid
graph LR
    subgraph "Learning Components"
        BufferMgr["BufferMgr<br/>(shared_buffers.py)"]
        Batcher["Batcher<br/>(batcher.py)"]
        LearnerWorker["LearnerWorker<br/>(learner_worker.py)"]
        Learner["Learner<br/>(learner.py)"]
    end
    
    subgraph "Data Transformation"
        TrajBuffers["traj_buffer_queues<br/>(Individual Trajectories)"]
        TrainingBatch["training_batch<br/>(Aggregated Dataset)"]
        Minibatches["minibatches<br/>(SGD-ready)"]
        Updates["parameter_updates<br/>(Weight Deltas)"]
    end
    
    BufferMgr --> TrajBuffers
    TrajBuffers --> Batcher
    Batcher --> TrainingBatch
    TrainingBatch --> LearnerWorker
    LearnerWorker --> Learner
    Learner --> Minibatches
    Minibatches --> Updates
```

Sources: [sample_factory/algo/learning/learner.py:671-841](), [sample_factory/algo/learning/batcher.py]()

## Communication Architecture

Sample Factory uses a signal-slot mechanism for asynchronous communication between components:

```mermaid
graph TB
    subgraph "Message Passing System"
        Signal["@signal<br/>(Decorator)"]
        Slot["slot_function<br/>(Handler)"]
        EventLoop["EventLoop<br/>(Message Router)"]
        Queue["faster_fifo.Queue<br/>(IPC Transport)"]
    end
    
    subgraph "Example Signal Flow"
        RolloutWorker["RolloutWorker"]
        BatcherSlot["Batcher.on_new_trajectories()"]
        LearnerSignal["Learner.finished_training_iteration"]
        RunnerSlot["Runner._after_training_iteration()"]
    end
    
    Signal --> EventLoop
    EventLoop --> Queue
    Queue --> Slot
    
    RolloutWorker --> |"p{policy_id}_trajectories"| BatcherSlot
    LearnerSignal --> |"finished_training_iteration"| RunnerSlot
```

Key signal-slot pairs include:

| Signal | Emitter | Slot | Receiver | Purpose |
|--------|---------|------|----------|---------|
| `p{policy_id}_trajectories` | RolloutWorker | `on_new_trajectories` | Batcher | Trajectory delivery |
| `training_batches_available` | Batcher | `on_new_training_batch` | LearnerWorker | Batch delivery |
| `finished_training_iteration` | LearnerWorker | `_after_training_iteration` | Runner | Progress tracking |

Sources: [docs/06-architecture/message-passing.md:17-23](), [sample_factory/algo/runners/runner.py:638-658]()

## Memory Management

The `BufferMgr` handles shared memory allocation for high-throughput data transfer:

```mermaid
graph TB
    subgraph "Buffer Management"
        BufferMgr["BufferMgr<br/>(Configurable)"]
        TrajTensors["traj_tensors_torch<br/>(Dict[Device, TensorDict])"]
        PolicyOutputs["policy_output_tensors_torch<br/>(Dict[Device, Tensor])"]
        Queues["traj_buffer_queues<br/>(Dict[Device, MpQueue])"]
    end
    
    subgraph "Buffer Allocation"
        ObsBuffers["obs: [num_traj, rollout+1, ...]"]
        ActionBuffers["actions: [num_traj, rollout, ...]"]
        RewardBuffers["rewards: [num_traj, rollout]"]
        ValueBuffers["values: [num_traj, rollout+1]"]
    end
    
    BufferMgr --> TrajTensors
    BufferMgr --> PolicyOutputs
    BufferMgr --> Queues
    
    TrajTensors --> ObsBuffers
    TrajTensors --> ActionBuffers
    TrajTensors --> RewardBuffers
    TrajTensors --> ValueBuffers
```

Buffer allocation strategy:
- **Device-specific**: Separate buffer pools for CPU and GPU devices
- **Pre-allocated**: All tensors allocated during initialization with `share_memory_()`
- **Queue-managed**: Buffer indices distributed through queues to coordinate access

Sources: [sample_factory/algo/utils/shared_buffers.py:79-117](), [sample_factory/algo/utils/shared_buffers.py:201-236]()

## Execution Modes

Sample Factory supports multiple execution configurations:

### Serial vs Parallel Mode

```mermaid
graph LR
    subgraph "Serial Mode (--serial_mode=True)"
        SingleProcess["Single Process<br/>All Components"]
        SharedMemory["Direct Memory<br/>Access"]
    end
    
    subgraph "Parallel Mode (--serial_mode=False)"
        MultiProcess["Multiple Processes<br/>Component Distribution"]
        IPCQueues["IPC Queues<br/>faster_fifo"]
    end
    
    SingleProcess --> SharedMemory
    MultiProcess --> IPCQueues
```

### Batched vs Non-Batched Sampling

| Mode | Configuration | Use Case | Tensor Shape |
|------|---------------|----------|--------------|
| Non-batched | `--batched_sampling=False` | Flexible agent control, multi-policy | Individual observations |
| Batched | `--batched_sampling=True` | Vectorized environments, maximum throughput | Batched tensor observations |

Sources: [docs/07-advanced-topics/batched-non-batched.md:6-35](), [sample_factory/algo/utils/shared_buffers.py:173-180]()

### Synchronous vs Asynchronous Training

```mermaid
graph TB
    subgraph "Async Mode (--async_rl=True)"
        AsyncCollect["Continuous Collection"]
        AsyncTrain["Background Training"]
        AsyncBuffer["Buffer Accumulation<br/>(num_batches_to_accumulate)"]
    end
    
    subgraph "Sync Mode (--async_rl=False)"
        SyncCollect["Collect Exact Batch"]
        SyncTrain["Train on Batch"]
        SyncWait["Wait for Completion"]
    end
    
    AsyncCollect --> AsyncBuffer
    AsyncBuffer --> AsyncTrain
    AsyncTrain --> AsyncCollect
    
    SyncCollect --> SyncTrain
    SyncTrain --> SyncWait
    SyncWait --> SyncCollect
```

Sources: [docs/07-advanced-topics/sync-async.md:6-35](), [sample_factory/algo/utils/shared_buffers.py:184-199]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/batcher.py](sample_factory/algo/learning/batcher.py)
- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/learning/learner_worker.py](sample_factory/algo/learning/learner_worker.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/sampling/inference_worker.py](sample_factory/algo/sampling/inference_worker.py)
- [sample_factory/algo/sampling/rollout_worker.py](sample_factory/algo/sampling/rollout_worker.py)
- [sample_factory/algo/sampling/sampler.py](sample_factory/algo/sampling/sampler.py)
- [sample_factory/algo/utils/heartbeat.py](sample_factory/algo/utils/heartbeat.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)

</details>



This document describes the core system components in Sample Factory's distributed reinforcement learning architecture. These components work together to enable high-throughput training through parallel data collection, asynchronous policy inference, and distributed learning.

For information about the communication mechanisms between these components, see [Message Passing and Communication](#3.2). For details on how these components are configured and orchestrated in distributed training, see [Distributed Training](#3.3).

## Component Architecture Overview

Sample Factory's architecture is built around several key components that operate in different processes and communicate through shared memory and signal-slot messaging. The system follows a producer-consumer pattern where sampling components generate experience data that flows through processing pipelines to learning components.

### Primary Components Diagram

```mermaid
graph TB
    subgraph "Central Orchestration"
        Runner["Runner<br/>sample_factory/algo/runners/runner.py<br/>EventLoopObject + Configurable"]
    end
    
    subgraph "Sampling System"
        Sampler["AbstractSampler<br/>sample_factory/algo/sampling/sampler.py<br/>EventLoopObject + Configurable"]
        RolloutWorker["RolloutWorker<br/>sample_factory/algo/sampling/rollout_worker.py<br/>HeartbeatStoppableEventLoopObject"]
        InferenceWorker["InferenceWorker<br/>sample_factory/algo/sampling/inference_worker.py<br/>HeartbeatStoppableEventLoopObject"]
    end
    
    subgraph "Learning System"
        LearnerWorker["LearnerWorker<br/>sample_factory/algo/learning/learner_worker.py<br/>HeartbeatStoppableEventLoopObject"]
        Learner["Learner<br/>sample_factory/algo/learning/learner.py<br/>Configurable"]
        Batcher["Batcher<br/>sample_factory/algo/learning/batcher.py<br/>HeartbeatStoppableEventLoopObject"]
    end
    
    subgraph "Shared Resources"
        BufferMgr["BufferMgr<br/>sample_factory/algo/utils/shared_buffers.py<br/>Configurable"]
        ParameterServer["ParameterServer<br/>sample_factory/algo/utils/model_sharing.py"]
    end
    
    Runner --> Sampler
    Runner --> LearnerWorker
    Runner --> Batcher
    Runner --> BufferMgr
    
    Sampler --> RolloutWorker
    Sampler --> InferenceWorker
    
    LearnerWorker --> Learner
    LearnerWorker --> ParameterServer
    
    RolloutWorker --> BufferMgr
    InferenceWorker --> BufferMgr
    InferenceWorker --> ParameterServer
    Batcher --> BufferMgr
```

Sources: [sample_factory/algo/runners/runner.py:80-183](), [sample_factory/algo/sampling/sampler.py:21-77](), [sample_factory/algo/learning/learner_worker.py:50-70]()

## Runner - Central Orchestrator

The `Runner` class serves as the central orchestrator that coordinates all system components, handles configuration, manages training lifecycle, and collects performance statistics.

### Runner Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| Component Initialization | Creates and initializes all workers and buffers |
| Signal-Slot Coordination | Connects message passing between components |
| Training Orchestration | Manages training lifecycle and stopping conditions |
| Statistics Collection | Aggregates and reports performance metrics |
| Checkpoint Management | Coordinates model saving and loading |

### Runner Data Flow

```mermaid
graph LR
    subgraph "Runner Process"
        EventLoop["event_loop<br/>EventLoop"]
        StatsCollection["Statistics Collection<br/>_update_stats_and_print_report()"]
        TimerMgmt["Timer Management<br/>periodic callbacks"]
    end
    
    subgraph "Component Management"
        ComponentInit["Component Initialization<br/>init()"]
        SignalConnection["Signal Connection<br/>connect_components()"]
        Heartbeat["Heartbeat Monitoring<br/>_check_heartbeat()"]
    end
    
    subgraph "External Signals"
        SaveSignals["save_periodic<br/>save_best<br/>save_milestone"]
        UpdateSignals["update_training_info"]
        StopSignals["stop<br/>all_components_stopped"]
    end
    
    EventLoop --> StatsCollection
    EventLoop --> TimerMgmt
    ComponentInit --> SignalConnection
    SignalConnection --> Heartbeat
    TimerMgmt --> SaveSignals
    TimerMgmt --> UpdateSignals
    Heartbeat --> StopSignals
```

Sources: [sample_factory/algo/runners/runner.py:80-183](), [sample_factory/algo/runners/runner.py:544-678]()

## Sampling Components

### Sampler - Sampling Coordinator

The `Sampler` manages rollout and inference workers, coordinating their creation and inter-component communication. Sample Factory provides both `SerialSampler` and `ParallelSampler` implementations.

#### Sampler Component Coordination

```mermaid
graph TB
    subgraph "Sampler Hierarchy"
        AbstractSampler["AbstractSampler<br/>Base interface"]
        SerialSampler["SerialSampler<br/>Single process mode"]
        ParallelSampler["ParallelSampler<br/>Multi-process mode"]
    end
    
    subgraph "Worker Management"
        InferenceWorkers["inference_workers<br/>Dict[PolicyID, List[InferenceWorker]]"]
        RolloutWorkers["rollout_workers<br/>List[RolloutWorker]"]
        InferenceQueues["inference_queues<br/>Dict[PolicyID, MpQueue]"]
    end
    
    subgraph "Signal Connections"
        ModelInit["connect_model_initialized()"]
        TrajBuffers["connect_trajectory_buffers_available()"]
        StopResume["connect_stop/resume_experience_collection()"]
    end
    
    AbstractSampler --> SerialSampler
    AbstractSampler --> ParallelSampler
    SerialSampler --> InferenceWorkers
    SerialSampler --> RolloutWorkers
    ParallelSampler --> InferenceWorkers
    ParallelSampler --> RolloutWorkers
    InferenceWorkers --> InferenceQueues
    RolloutWorkers --> InferenceQueues
    ModelInit --> TrajBuffers
    TrajBuffers --> StopResume
```

Sources: [sample_factory/algo/sampling/sampler.py:79-236](), [sample_factory/algo/sampling/sampler.py:238-297]()

### RolloutWorker - Environment Simulation

The `RolloutWorker` handles environment simulation, collecting experience data by stepping through environments and recording observations, actions, and rewards.

#### RolloutWorker Process Flow

```mermaid
graph TB
    subgraph "Worker Initialization"
        Init["init()<br/>Create VectorEnvRunners"]
        EnvRunners["env_runners<br/>List[VectorEnvRunner]"]
        BatchedRunner["BatchedVectorEnvRunner"]
        NonBatchedRunner["NonBatchedVectorEnvRunner"]
    end
    
    subgraph "Experience Collection Loop"
        PolicyRequest["_maybe_send_policy_request()<br/>Generate policy inputs"]
        EnqueueRequest["_enqueue_policy_request()<br/>Send to inference queue"]
        AdvanceRollouts["advance_rollouts()<br/>Process policy outputs"]
        CompleteRollouts["_enqueue_complete_rollouts()<br/>Send finished trajectories"]
    end
    
    subgraph "Buffer Management"
        UpdateBuffers["update_trajectory_buffers()<br/>Get free buffer slots"]
        SyncDevices["synchronize_devices()<br/>Commit shared memory writes"]
    end
    
    Init --> EnvRunners
    EnvRunners --> BatchedRunner
    EnvRunners --> NonBatchedRunner
    PolicyRequest --> UpdateBuffers
    UpdateBuffers --> SyncDevices
    SyncDevices --> EnqueueRequest
    EnqueueRequest --> AdvanceRollouts
    AdvanceRollouts --> CompleteRollouts
    CompleteRollouts --> PolicyRequest
```

Sources: [sample_factory/algo/sampling/rollout_worker.py:79-308](), [sample_factory/algo/sampling/rollout_worker.py:176-259]()

### InferenceWorker - Policy Inference

The `InferenceWorker` processes batches of observations through neural network policies to generate actions for rollout workers.

#### InferenceWorker Data Processing

```mermaid
graph LR
    subgraph "Request Processing"
        GetRequests["_get_inference_requests()<br/>Collect policy requests"]
        BatchRequests["_batch_slices() or<br/>_batch_individual_steps()"]
        HandleSteps["_handle_policy_steps()<br/>Neural network forward pass"]
    end
    
    subgraph "Model Operations"
        EnsureWeights["ensure_weights_updated()<br/>Sync with ParameterServer"]
        ForwardPass["actor_critic(obs, rnn_states)<br/>Policy inference"]
        PrepareOutputs["_prepare_policy_outputs()<br/>Format results"]
    end
    
    subgraph "Output Distribution"
        SendSignals["emit_many(advance_rollouts_signal)<br/>Signal rollout workers"]
        UpdateTensors["Update policy_output_tensors<br/>in shared memory"]
    end
    
    GetRequests --> BatchRequests
    BatchRequests --> EnsureWeights
    EnsureWeights --> ForwardPass
    ForwardPass --> PrepareOutputs
    PrepareOutputs --> UpdateTensors
    UpdateTensors --> SendSignals
    SendSignals --> GetRequests
```

Sources: [sample_factory/algo/sampling/inference_worker.py:66-409](), [sample_factory/algo/sampling/inference_worker.py:313-341]()

## Learning Components

### Batcher - Training Data Preparation

The `Batcher` aggregates experience trajectories from sampling into training batches and manages buffer allocation for learners.

#### Batcher Memory Management

```mermaid
graph TB
    subgraph "Trajectory Management"
        SliceMerger["SliceMerger<br/>Merge adjacent trajectory slices"]
        TrainingSlices["slices_for_training<br/>Ready for learning"]
        SamplingSlices["slices_for_sampling<br/>Available for collection"]
    end
    
    subgraph "Batch Processing"
        NewTrajectories["on_new_trajectories()<br/>Receive completed rollouts"]
        MaybeEnqueue["_maybe_enqueue_new_training_batches()<br/>Check if batch ready"]
        CopyData["Copy trajectories to training_batches<br/>Prepare for learner"]
    end
    
    subgraph "Buffer Lifecycle"
        TrainingBatch["training_batches_available.emit()<br/>Signal learner"]
        BatchReleased["on_training_batch_released()<br/>Learner finished"]
        ReleaseTensors["_release_traj_tensors()<br/>Return to sampling pool"]
    end
    
    NewTrajectories --> SliceMerger
    SliceMerger --> TrainingSlices
    TrainingSlices --> MaybeEnqueue
    MaybeEnqueue --> CopyData
    CopyData --> TrainingBatch
    TrainingBatch --> BatchReleased
    BatchReleased --> ReleaseTensors
    ReleaseTensors --> SamplingSlices
```

Sources: [sample_factory/algo/learning/batcher.py:89-271](), [sample_factory/algo/learning/batcher.py:170-234]()

### LearnerWorker and Learner - Policy Optimization

The `LearnerWorker` wraps the core `Learner` class, handling process management and threading while the `Learner` performs the actual policy optimization.

#### Learning Pipeline

```mermaid
graph LR
    subgraph "LearnerWorker Management"
        BatcherThread["batcher_thread<br/>Thread for batcher execution"]
        NewBatch["on_new_training_batch()<br/>Receive training data"]
        ParamServer["param_server<br/>ParameterServer instance"]
    end
    
    subgraph "Learner Core"
        TrainCall["learner.train()<br/>Main training entry point"]
        CalcLosses["_calculate_losses()<br/>PPO policy + value losses"]
        OptimStep["optimizer.step()<br/>SGD weight update"]
        SaveModel["save() / save_best()<br/>Checkpoint management"]
    end
    
    subgraph "Training Loop Details"
        GetMinibatches["_get_minibatches()<br/>Split batch for epochs"]
        ForwardPass["actor_critic.forward_*()<br/>RNN + policy head"]
        BackwardPass["loss.backward()<br/>Gradient computation"]
        LRSchedule["lr_scheduler.update()<br/>Learning rate adaptation"]
    end
    
    NewBatch --> TrainCall
    TrainCall --> GetMinibatches
    GetMinibatches --> ForwardPass
    ForwardPass --> CalcLosses
    CalcLosses --> BackwardPass
    BackwardPass --> OptimStep
    OptimStep --> LRSchedule
    LRSchedule --> SaveModel
    ParamServer --> OptimStep
```

Sources: [sample_factory/algo/learning/learner_worker.py:50-165](), [sample_factory/algo/learning/learner.py:125-841]()

## Shared Resource Management

### BufferMgr - Shared Memory Coordination

The `BufferMgr` allocates and manages shared memory tensors used for inter-process communication of trajectory data and policy outputs.

#### Buffer Allocation Strategy

| Buffer Type | Purpose | Allocation Location |
|-------------|---------|-------------------|
| `traj_tensors_torch` | Store trajectory data (obs, actions, rewards) | [sample_factory/algo/utils/shared_buffers.py:215-222]() |
| `policy_output_tensors_torch` | Store policy outputs from inference | [sample_factory/algo/utils/shared_buffers.py:223-225]() |
| `traj_buffer_queues` | Manage buffer availability | [sample_factory/algo/utils/shared_buffers.py:213]() |

### Component Lifecycle and Dependencies

```mermaid
graph TB
    subgraph "Initialization Order"
        RunnerInit["Runner.init()<br/>Environment info + config"]
        BufferAlloc["BufferMgr allocation<br/>Shared tensors created"]
        LearnerInit["LearnerWorker.init()<br/>Model + optimizer setup"]
        ModelReady["model_initialized signal<br/>Policy weights available"]
        InferenceInit["InferenceWorker.init()<br/>Connect to ParameterServer"]
        SamplerReady["Sampler.initialized<br/>All workers ready"]
        RolloutInit["RolloutWorker.init()<br/>Environment reset"]
    end
    
    subgraph "Runtime Dependencies"
        TrajFlow["Trajectory Data Flow<br/>RolloutWorker → Batcher → LearnerWorker"]
        ParamFlow["Parameter Flow<br/>LearnerWorker → ParameterServer → InferenceWorker"]
        BufferFlow["Buffer Flow<br/>BufferMgr ↔ All Workers"]
    end
    
    RunnerInit --> BufferAlloc
    BufferAlloc --> LearnerInit
    LearnerInit --> ModelReady
    ModelReady --> InferenceInit
    InferenceInit --> SamplerReady
    SamplerReady --> RolloutInit
    
    RolloutInit --> TrajFlow
    ModelReady --> ParamFlow
    BufferAlloc --> BufferFlow
```

Sources: [sample_factory/algo/runners/runner.py:521-542](), [sample_factory/algo/utils/shared_buffers.py:152-240]()

## Communication and Heartbeat Infrastructure

All worker components inherit from `HeartbeatStoppableEventLoopObject`, providing standardized lifecycle management and health monitoring.

### Component Health Monitoring

```mermaid
graph LR
    subgraph "Heartbeat System"
        HeartbeatTimer["heartbeat_timer<br/>Timer(interval_sec)"]
        ReportHeartbeat["_report_heartbeat()<br/>Emit component status"]
        HeartbeatSignal["heartbeat.emit()<br/>type, object_id, process_name, queue_size"]
    end
    
    subgraph "Runner Monitoring"
        ReceiveHeartbeat["_receive_heartbeat()<br/>Record component health"]
        CheckHeartbeat["_check_heartbeat()<br/>Detect failed components"]
        StopTraining["_stop_training()<br/>Terminate on failures"]
    end
    
    HeartbeatTimer --> ReportHeartbeat
    ReportHeartbeat --> HeartbeatSignal
    HeartbeatSignal --> ReceiveHeartbeat
    ReceiveHeartbeat --> CheckHeartbeat
    CheckHeartbeat --> StopTraining
```

Sources: [sample_factory/algo/utils/heartbeat.py:6-36](), [sample_factory/algo/runners/runner.py:566-620]()

This component architecture enables Sample Factory to achieve high-throughput distributed training by separating concerns across specialized workers that communicate through efficient shared memory and asynchronous messaging patterns.

---

# Page: Message Passing and Communication

# Message Passing and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/04-experiments/slurm-details.md](docs/04-experiments/slurm-details.md)
- [docs/06-architecture/message-passing.md](docs/06-architecture/message-passing.md)
- [docs/06-architecture/overview.md](docs/06-architecture/overview.md)
- [docs/07-advanced-topics/batched-non-batched.md](docs/07-advanced-topics/batched-non-batched.md)
- [docs/07-advanced-topics/double-buffered.md](docs/07-advanced-topics/double-buffered.md)
- [docs/07-advanced-topics/sync-async.md](docs/07-advanced-topics/sync-async.md)
- [docs/09-environment-integrations/atari.md](docs/09-environment-integrations/atari.md)
- [docs/09-environment-integrations/mujoco.md](docs/09-environment-integrations/mujoco.md)
- [docs/09-environment-integrations/vizdoom.md](docs/09-environment-integrations/vizdoom.md)
- [sample_factory/algo/runners/runner_parallel.py](sample_factory/algo/runners/runner_parallel.py)
- [sample_factory/algo/utils/multiprocessing_utils.py](sample_factory/algo/utils/multiprocessing_utils.py)
- [sample_factory/benchmarking/benchmarking.txt](sample_factory/benchmarking/benchmarking.txt)

</details>



This document covers Sample Factory's distributed communication system, including the signal-slot mechanism, shared memory buffers, and inter-process coordination. This system enables asynchronous, high-throughput communication between the various components in Sample Factory's distributed architecture.

For information about the overall system components and their relationships, see [System Components](#3.1). For details on how distributed training is orchestrated, see [Distributed Training](#3.3).

## Overview

Sample Factory uses a custom message passing architecture inspired by Qt's signals and slots to enable asynchronous communication between distributed components. Rather than explicitly serializing and sending data between processes, the system writes data to shared memory buffers and sends lightweight signals containing buffer IDs (essentially pointers to data). This design massively reduces the overhead of inter-process communication.

**Key Communication Mechanisms:**
- **Signal-Slot System**: Asynchronous message passing for coordination
- **Shared Memory Buffers**: High-performance data sharing using PyTorch tensors
- **EventLoops**: Message processing loops that handle component coordination
- **Multiprocessing Queues**: Direct queue-based communication for specific use cases

Sources: [docs/06-architecture/overview.md:16-24](), [docs/06-architecture/message-passing.md:1-49]()

## Signal-Slot Communication System

### Architecture Overview

```mermaid
graph TB
    subgraph "Process A"
        EventLoopA["EventLoop A"]
        ComponentA1["EventLoopObject A1"]
        ComponentA2["EventLoopObject A2"]
    end
    
    subgraph "Process B"
        EventLoopB["EventLoop B"]
        ComponentB1["EventLoopObject B1"]
        ComponentB2["EventLoopObject B2"]
    end
    
    subgraph "Shared Memory"
        SharedBuffers["PyTorch Tensors<br/>share_memory_()"]
    end
    
    ComponentA1 -->|"emit('signal_name', payload)"| EventLoopA
    EventLoopA -->|"inter-process queue"| EventLoopB
    EventLoopB -->|"call slot function"| ComponentB1
    
    ComponentA1 -->|"write data"| SharedBuffers
    ComponentB1 -->|"read data"| SharedBuffers
    
    ComponentA2 -.->|"connect('signal_name', slot_func)"| EventLoopA
    ComponentB2 -.->|"connect('signal_name', slot_func)"| EventLoopB
```

The signal-slot system consists of:

- **EventLoop**: Infinite loops that process messages and occupy threads or processes
- **EventLoopObject**: Components that live on EventLoops and implement system logic
- **Signals**: Named messages with arbitrary payloads emitted by components
- **Slots**: Functions called when connected signals are received

Sources: [docs/06-architecture/message-passing.md:7-16]()

### Communication Patterns

```mermaid
graph LR
    subgraph "Rollout Workers"
        RolloutWorker["RolloutWorker"]
    end
    
    subgraph "Batcher"
        BatcherComponent["Batcher"]
        OnNewTrajectories["on_new_trajectories()"]
    end
    
    subgraph "Inference Workers"
        InferenceWorker["InferenceWorker"]
    end
    
    subgraph "Rollout Worker Process"
        AdvanceRollouts["advance_rollouts()"]
    end
    
    RolloutWorker -->|"emit('p{policy_id}_trajectories')"| BatcherComponent
    BatcherComponent -->|"slot connection"| OnNewTrajectories
    
    InferenceWorker -->|"emit('advance{rollout_worker_idx}')"| AdvanceRollouts
```

**Common Signal Examples:**
- `"p{policy_id}_trajectories"`: Emitted when new trajectory data is available
- `"advance{rollout_worker_idx}"`: Emitted when actions are ready for next rollout step

Sources: [docs/06-architecture/message-passing.md:17-22]()

## Shared Memory Communication

### Buffer Management

Sample Factory uses PyTorch tensors with `share_memory_()` to create shared memory buffers that can be accessed across processes without serialization overhead. When a component needs to send data:

1. **Write**: Data is written to a shared memory buffer
2. **Signal**: A signal is emitted containing the buffer ID
3. **Read**: Receiving component uses buffer ID to access shared data

```mermaid
graph TD
    subgraph "Data Flow"
        WriteData["Component writes data<br/>to shared tensor buffer"]
        EmitSignal["Component emits signal<br/>with buffer_id"]
        ReceiveSignal["Target component<br/>receives signal"]
        ReadData["Target component reads<br/>data using buffer_id"]
    end
    
    WriteData --> EmitSignal
    EmitSignal --> ReceiveSignal
    ReceiveSignal --> ReadData
    
    subgraph "Shared Memory Space"
        TensorBuffer["PyTorch Tensor<br/>tensor.share_memory_()"]
    end
    
    WriteData -.->|"pointer"| TensorBuffer
    ReadData -.->|"pointer"| TensorBuffer
```

This approach eliminates the need to serialize observations and send them across processes, which would be a significant bottleneck for high-throughput RL training.

Sources: [docs/06-architecture/overview.md:20-23](), [docs/06-architecture/overview.md:90]()

## EventLoop and Process Management

### EventLoop Architecture

```mermaid
graph TB
    subgraph "Main Process"
        MainEventLoop["EventLoop<br/>'main_evt_loop'"]
        Runner["Runner<br/>(EventLoopObject)"]
    end
    
    subgraph "Learner Process"
        LearnerEventLoop["EventLoop<br/>'learner_evt_loop'"]
        LearnerWorker["LearnerWorker<br/>(EventLoopObject)"]
    end
    
    subgraph "Batcher Process"
        BatcherEventLoop["EventLoop<br/>'batcher_evt_loop'"]
        BatcherWorker["Batcher<br/>(EventLoopObject)"]
    end
    
    subgraph "Process Management"
        EventLoopProcess1["EventLoopProcess<br/>'learner_proc{policy_id}'"]
        EventLoopProcess2["EventLoopProcess<br/>'batcher_proc{policy_id}'"]
    end
    
    MainEventLoop --> Runner
    LearnerEventLoop --> LearnerWorker
    BatcherEventLoop --> BatcherWorker
    
    EventLoopProcess1 --> LearnerEventLoop
    EventLoopProcess2 --> BatcherEventLoop
    
    Runner -.->|"signals"| LearnerWorker
    Runner -.->|"signals"| BatcherWorker
```

### Process Initialization

The `ParallelRunner` creates and manages EventLoopProcess instances for distributed components:

```mermaid
graph TD
    ParallelRunnerInit["ParallelRunner.init()"]
    CreateBatcherLoop["Create EventLoop<br/>'batcher_evt_loop'"]
    CreateLearnerProc["Create EventLoopProcess<br/>'learner_proc{policy_id}'"]
    SetInitFunc["Set init_func=init_learner_process"]
    ConnectComponents["connect_components()"]
    StartProcesses["_start_processes()"]
    
    ParallelRunnerInit --> CreateBatcherLoop
    CreateBatcherLoop --> CreateLearnerProc
    CreateLearnerProc --> SetInitFunc
    SetInitFunc --> ConnectComponents
    ConnectComponents --> StartProcesses
```

Key implementation details from [sample_factory/algo/runners/runner_parallel.py:26-46]():

- Each policy gets its own `EventLoop` for the batcher
- Each learner runs in an `EventLoopProcess` with `init_learner_process` 
- Process initialization uses `sf_global_context()` for shared configuration
- Component connections are established before processes start

Sources: [sample_factory/algo/runners/runner_parallel.py:1-66]()

## Multiprocessing Context and Queues

### Context Management

```mermaid
graph LR
    SerialMode["serial_mode=True"]
    ParallelMode["serial_mode=False"] 
    
    SerialMode --> NoContext["return None"]
    ParallelMode --> SpawnContext["multiprocessing.get_context('spawn')"]
    
    NoContext --> SingleProcess["Single process execution"]
    SpawnContext --> MultiProcess["Multi-process execution"]
```

The `get_mp_ctx()` function in [sample_factory/algo/utils/multiprocessing_utils.py:8-15]() manages the multiprocessing context:

- **Serial mode**: Returns `None`, enables single-process debugging
- **Parallel mode**: Uses `"spawn"` context for process isolation
- Context is cached as a static variable for reuse

### Queue Implementation

Sample Factory uses optimized C++ queues instead of Python's default `multiprocessing.Queue` for better performance:

- **Default**: Python `multiprocessing.Queue` (slower)
- **Optimized**: `faster-fifo` C++ implementation using POSIX API
- **Use case**: Direct queue communication when signal-slot broadcasting isn't appropriate

```mermaid
graph TB
    subgraph "Queue Types"
        PythonQueue["multiprocessing.Queue<br/>(default Python)"]
        FastQueue["faster-fifo Queue<br/>(C++ POSIX API)"]
    end
    
    subgraph "Use Cases"
        BroadcastSignals["Signal-Slot<br/>(broadcast to all)"]
        DirectCommunication["Direct Queue<br/>(single receiver)"]
    end
    
    subgraph "Example: Inference Requests"
        RolloutWorkers["RolloutWorkers"]
        InferenceQueues["inference_queues[policy_id]"]
        InferenceWorkers["InferenceWorkers"]
    end
    
    FastQueue -.->|"performance optimization"| DirectCommunication
    RolloutWorkers -->|"queue.put(policy_request)"| InferenceQueues
    InferenceQueues --> InferenceWorkers
```

Sources: [docs/06-architecture/message-passing.md:43-49](), [docs/06-architecture/message-passing.md:34-39](), [sample_factory/algo/utils/multiprocessing_utils.py:1-42]()

## Implementation Constraints and Considerations

### Signal-Slot Limitations

1. **No Runtime Validation**: Signal-slot connections have no argument validation; mismatched signatures fail at runtime
2. **Initialization Only**: Signals can only be connected to slots during system initialization, before processes spawn
3. **Broadcast Only**: All connected slots receive signals; use queues for single-receiver patterns
4. **Cross-Process Limitation**: Cannot connect slots to signals after processes are already running in different processes

### Connection Timing

```mermaid
graph TD
    SystemInit["System Initialization"]
    ConnectSignalsSlots["Runner.connect_components()"]
    SpawnProcesses["Spawn EventLoopProcesses"]
    RunSystem["System Running"]
    
    SystemInit --> ConnectSignalsSlots
    ConnectSignalsSlots --> SpawnProcesses
    SpawnProcesses --> RunSystem
    
    ConnectSignalsSlots -.->|"✓ Allowed"| SignalSlotConnection["Signal-Slot Connections"]
    RunSystem -.->|"✗ Not Allowed"| SignalSlotConnection
```

### Memory and Performance

- **Shared Memory**: PyTorch tensors use `share_memory_()` for zero-copy data sharing
- **Queue Performance**: Custom C++ queues provide significant speedup over Python defaults
- **Buffer Management**: Buffer IDs act as lightweight pointers, avoiding data serialization

Sources: [docs/06-architecture/message-passing.md:24-41]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/batcher.py](sample_factory/algo/learning/batcher.py)
- [sample_factory/algo/learning/learner_worker.py](sample_factory/algo/learning/learner_worker.py)
- [sample_factory/algo/runners/runner_parallel.py](sample_factory/algo/runners/runner_parallel.py)
- [sample_factory/algo/sampling/inference_worker.py](sample_factory/algo/sampling/inference_worker.py)
- [sample_factory/algo/sampling/rollout_worker.py](sample_factory/algo/sampling/rollout_worker.py)
- [sample_factory/algo/sampling/sampler.py](sample_factory/algo/sampling/sampler.py)
- [sample_factory/algo/utils/heartbeat.py](sample_factory/algo/utils/heartbeat.py)
- [sample_factory/algo/utils/multiprocessing_utils.py](sample_factory/algo/utils/multiprocessing_utils.py)
- [sample_factory/benchmarking/benchmarking.txt](sample_factory/benchmarking/benchmarking.txt)

</details>



This document explains how Sample Factory achieves high throughput reinforcement learning through distributed, parallel processing. It covers the architecture of worker processes, inter-process communication mechanisms, and how the system scales across multiple CPU cores and GPUs.

For information about the training algorithms themselves, see [Training System](#4). For environment integration details, see [Environment Integration](#5).

## Overview of Distributed Architecture

Sample Factory's distributed training system separates data collection, policy inference, and learning into independent, parallelizable processes. This design enables high sample throughput by allowing environment simulation, neural network inference, and gradient computation to run concurrently across multiple CPU cores and GPUs.

The system supports two execution modes:
- **Serial Mode**: All components run in the same process with threading, useful for debugging
- **Parallel Mode**: Components run in separate processes, maximizing throughput on multi-core systems

### High-Level Process Architecture

```mermaid
graph TD
    Runner["Runner<br/>(Main Process)"] --> Sampler["Sampler<br/>(Orchestrates Sampling)"]
    Runner --> LearnerWorker["LearnerWorker<br/>(Learning Process)"]
    
    Sampler --> RolloutWorker1["RolloutWorker<br/>(Environment Interaction)"]
    Sampler --> RolloutWorker2["RolloutWorker<br/>(Environment Interaction)"]
    Sampler --> RolloutWorkerN["RolloutWorker<br/>(Environment Interaction)"]
    
    Sampler --> InferenceWorker1["InferenceWorker<br/>(Policy Inference)"]
    Sampler --> InferenceWorker2["InferenceWorker<br/>(Policy Inference)"]
    Sampler --> InferenceWorkerM["InferenceWorker<br/>(Policy Inference)"]
    
    LearnerWorker --> Batcher["Batcher<br/>(Data Aggregation)"]
    
    SharedMemory["BufferMgr<br/>(Shared Memory Buffers)"]
    
    RolloutWorker1 -.-> SharedMemory
    RolloutWorker2 -.-> SharedMemory
    RolloutWorkerN -.-> SharedMemory
    InferenceWorker1 -.-> SharedMemory
    InferenceWorker2 -.-> SharedMemory
    InferenceWorkerM -.-> SharedMemory
    Batcher -.-> SharedMemory
```

Sources: [sample_factory/algo/runners/runner_parallel.py:15-66](), [sample_factory/algo/sampling/sampler.py:238-297]()

## Worker Types and Responsibilities

### RolloutWorker

The `RolloutWorker` manages environment interaction and trajectory collection. Each worker controls multiple environment instances and coordinates with inference workers to obtain actions.

Key responsibilities:
- Environment stepping and reset operations
- Trajectory buffer management  
- Coordination with `InferenceWorker` for action requests
- Experience decorrelation to improve sample diversity

```mermaid
graph LR
    RolloutWorker["RolloutWorker"] --> EnvRunner1["BatchedVectorEnvRunner<br/>or<br/>NonBatchedVectorEnvRunner"]
    RolloutWorker --> EnvRunner2["BatchedVectorEnvRunner<br/>or<br/>NonBatchedVectorEnvRunner"]
    
    EnvRunner1 --> Envs1["Multiple<br/>Environment<br/>Instances"]
    EnvRunner2 --> Envs2["Multiple<br/>Environment<br/>Instances"]
    
    RolloutWorker --> InferenceQueue["inference_queues<br/>(Policy Requests)"]
    InferenceQueue --> InferenceWorker["InferenceWorker"]
    
    RolloutWorker --> BufferMgr["BufferMgr<br/>(Shared Trajectory Buffers)"]
```

Sources: [sample_factory/algo/sampling/rollout_worker.py:79-309]()

### InferenceWorker

The `InferenceWorker` handles neural network forward passes to generate actions. These workers operate independently from environment stepping to maximize GPU utilization.

Key features:
- Batched policy inference for efficiency
- Dynamic request batching with minimum thresholds
- Device management for GPU acceleration
- Parameter synchronization with learner

```mermaid
graph TD
    InferenceWorker["InferenceWorker"] --> PolicyRequests["Policy Requests<br/>from RolloutWorkers"]
    InferenceWorker --> ParamClient["ParameterClient<br/>(Model Weights)"]
    InferenceWorker --> BatchFunc["_batch_slices() or<br/>_batch_individual_steps()"]
    
    BatchFunc --> ActorCritic["actor_critic<br/>(Neural Network)"]
    ActorCritic --> PolicyOutputs["Policy Outputs<br/>(Actions, Values, etc.)"]
    
    PolicyOutputs --> SharedBuffers["policy_output_tensors<br/>(Shared Memory)"]
    PolicyOutputs --> AdvanceSignals["advance_rollouts_signal<br/>(Signal Emission)"]
```

Sources: [sample_factory/algo/sampling/inference_worker.py:66-410]()

### LearnerWorker and Batcher

The `LearnerWorker` manages policy optimization, while the `Batcher` aggregates trajectory data into training batches.

The `Batcher` uses a sophisticated slice merging system to efficiently organize trajectory data:

```mermaid
graph TD
    Batcher["Batcher"] --> SliceMerger["SliceMerger<br/>(Trajectory Organization)"]
    Batcher --> TrainingBatches["training_batches<br/>(Pre-allocated Tensors)"]
    
    SliceMerger --> TrajectorySlices["Trajectory Slices<br/>from RolloutWorkers"]
    TrajectorySlices --> MergedSlices["Merged Contiguous Slices"]
    MergedSlices --> TrainingBatch["Training Batch<br/>(Fixed Size)"]
    
    TrainingBatch --> LearnerWorker["LearnerWorker"]
    LearnerWorker --> Learner["Learner<br/>(Policy Updates)"]
    Learner --> ParameterServer["ParameterServer<br/>(Weight Distribution)"]
```

Sources: [sample_factory/algo/learning/batcher.py:89-272](), [sample_factory/algo/learning/learner_worker.py:50-165]()

## Parallel vs Serial Execution Modes

### ParallelSampler vs SerialSampler

The system provides two sampler implementations that create and manage worker components differently:

| Component | SerialSampler | ParallelSampler |
|-----------|---------------|-----------------|
| Process Creation | Same process, different event loops | Separate `EventLoopProcess` for each worker |
| Communication | Direct method calls | Signal-slot across process boundaries |
| Debugging | Easier to debug | Better performance, harder to debug |
| Resource Usage | Lower memory overhead | Higher throughput on multi-core systems |

```mermaid
graph TD
    subgraph "Serial Mode"
        SerialSampler["SerialSampler"] --> SerialEventLoop["Single EventLoop"]
        SerialEventLoop --> SerialInference["InferenceWorker<br/>(Same Process)"]
        SerialEventLoop --> SerialRollout["RolloutWorker<br/>(Same Process)"]
    end
    
    subgraph "Parallel Mode"
        ParallelSampler["ParallelSampler"] --> ProcessList["List[EventLoopProcess]"]
        ProcessList --> InferenceProc["EventLoopProcess<br/>(inference_proc)"]
        ProcessList --> RolloutProc["EventLoopProcess<br/>(rollout_proc)"]
        InferenceProc --> ParallelInference["InferenceWorker<br/>(Separate Process)"]
        RolloutProc --> ParallelRollout["RolloutWorker<br/>(Separate Process)"]
    end
```

Sources: [sample_factory/algo/sampling/sampler.py:207-236](), [sample_factory/algo/sampling/sampler.py:238-297]()

### Process Initialization

In parallel mode, each worker process undergoes initialization to set up the runtime environment:

- CPU affinity assignment for performance
- GPU device allocation 
- Process niceness adjustment
- Signal handling configuration
- Torch multiprocessing setup

Sources: [sample_factory/algo/sampling/rollout_worker.py:33-78](), [sample_factory/algo/sampling/inference_worker.py:43-64](), [sample_factory/algo/learning/learner_worker.py:27-48]()

## Inter-Process Communication

### Signal-Slot System

Sample Factory uses an event-driven signal-slot communication system that works both within processes and across process boundaries. Key signals include:

- `advance_rollouts_signal(worker_idx)`: Triggers environment stepping
- `new_trajectories_signal(policy_id)`: Notifies of completed trajectories  
- `trajectory_buffers_available`: Signals free buffer availability
- `training_batches_available`: Notifies of ready training data

```mermaid
graph LR
    InferenceWorker["InferenceWorker"] --> Signal1["advance_rollouts_signal<br/>(worker_idx)"]
    Signal1 --> RolloutWorker["RolloutWorker.advance_rollouts()"]
    
    RolloutWorker --> Signal2["new_trajectories_signal<br/>(policy_id)"]
    Signal2 --> Batcher["Batcher.on_new_trajectories()"]
    
    Batcher --> Signal3["trajectory_buffers_available"]
    Signal3 --> BufferNotification["RolloutWorker.on_trajectory_buffers_available()"]
```

Sources: [sample_factory/algo/utils/misc.py:17-18](), [sample_factory/algo/sampling/sampler.py:132-152]()

### Shared Memory Buffers

The `BufferMgr` manages shared memory tensors that enable efficient data transfer between processes without serialization overhead:

- `traj_tensors_torch`: Trajectory data (observations, actions, rewards)
- `policy_output_tensors_torch`: Neural network outputs
- `traj_buffer_queues`: Available buffer indices

This design minimizes data copying and enables high-throughput operation even with large observation spaces.

Sources: [sample_factory/algo/utils/shared_buffers.py]()

## Process Management and Lifecycle

### Heartbeat Monitoring

All worker components extend `HeartbeatStoppableEventLoopObject`, which provides:
- Periodic heartbeat signals for health monitoring
- Graceful shutdown capabilities  
- Event loop queue size reporting

```mermaid
graph TD
    HeartbeatTimer["Timer<br/>(heartbeat_interval)"] --> HeartbeatSignal["heartbeat.emit()"]
    HeartbeatSignal --> Runner["Runner<br/>(Health Monitoring)"]
    
    StopSignal["stop signal"] --> OnStop["worker.on_stop()"]
    OnStop --> Cleanup["Resource Cleanup"]
    OnStop --> EventLoopStop["event_loop.stop()"]
```

Sources: [sample_factory/algo/utils/heartbeat.py:6-36]()

### Process Startup Sequence

In parallel mode, process creation follows a coordinated startup sequence:

1. `ParallelRunner` creates `EventLoopProcess` instances
2. Each process initializes its runtime environment  
3. Workers signal readiness via `initialized.emit()`
4. Runner waits for all components before starting training
5. Signal-slot connections are established across process boundaries

Sources: [sample_factory/algo/runners/runner_parallel.py:48-58](), [sample_factory/algo/sampling/sampler.py:278-292]()

## Configuration and Scaling

### Key Configuration Parameters

| Parameter | Description | Impact on Distribution |
|-----------|-------------|----------------------|
| `num_workers` | Number of rollout worker processes | Environment parallelism |
| `policy_workers_per_policy` | Inference workers per policy | GPU utilization |
| `num_envs_per_worker` | Environments per rollout worker | Memory vs parallelism trade-off |
| `worker_num_splits` | Sub-workers per rollout worker | Fine-grained parallelism |
| `serial_mode` | Enable single-process mode | Development vs production |

### Multiprocessing Context

The system uses the "spawn" multiprocessing context for reliable cross-platform operation:

```python
mp_ctx = multiprocessing.get_context("spawn")
```

This ensures clean process isolation but requires careful management of shared resources and picklable objects.

Sources: [sample_factory/algo/utils/multiprocessing_utils.py:8-16]()

The distributed architecture enables Sample Factory to achieve high sample throughput by efficiently utilizing available hardware resources while maintaining a clean separation of concerns between data collection, inference, and learning.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)
- [sample_factory/algo/utils/torch_utils.py](sample_factory/algo/utils/torch_utils.py)
- [sample_factory/benchmarking/benchmarking_isaacgym_ant.txt](sample_factory/benchmarking/benchmarking_isaacgym_ant.txt)
- [sample_factory/train.py](sample_factory/train.py)

</details>



The Training System encompasses the core orchestration and execution of reinforcement learning experiments in Sample Factory. It coordinates the entire training pipeline from environment sampling to policy optimization, managing the flow of data between distributed components and ensuring efficient resource utilization.

For information about specific components within the training system, see [Runner and Orchestration](#4.1), [Sampling and Data Collection](#4.2), and [Learning and Optimization](#4.3). For environment setup and integration, see [Environment System](#5.1). For configuration management, see [Configuration System](#7.1).

## Training Architecture Overview

The training system is built around a distributed, message-passing architecture that separates concerns between data collection, learning, and orchestration:

```mermaid
graph TB
    subgraph "Training System Core"
        RUNNER["Runner<br/>(EventLoopObject)"]
        EVENTLOOP["EventLoop<br/>(Message Hub)"]
        BUFFERS["BufferMgr<br/>(Shared Memory)"]
    end
    
    subgraph "Learning Components"
        LEARNER["LearnerWorker<br/>(Policy Training)"]
        BATCHER["Batcher<br/>(Data Preparation)"]
        PARAM_SERVER["ParameterServer<br/>(Weight Sharing)"]
    end
    
    subgraph "Sampling Components"
        SAMPLER["AbstractSampler<br/>(Coordinator)"]
        ROLLOUT["RolloutWorker<br/>(Environment Steps)"]
        INFERENCE["InferenceWorker<br/>(Policy Forward)"]
    end
    
    subgraph "Configuration & Monitoring"
        CFG["Config<br/>(Parameters)"]
        SUMMARIES["SummaryWriter<br/>(TensorBoard)"]
        CHECKPOINTS["Checkpoint System<br/>(Model Persistence)"]
    end
    
    RUNNER --> EVENTLOOP
    RUNNER --> BUFFERS
    RUNNER --> CFG
    
    EVENTLOOP -.->|"signals/slots"| LEARNER
    EVENTLOOP -.->|"signals/slots"| BATCHER
    EVENTLOOP -.->|"signals/slots"| SAMPLER
    
    LEARNER --> PARAM_SERVER
    LEARNER --> CHECKPOINTS
    BATCHER --> BUFFERS
    
    SAMPLER --> ROLLOUT
    SAMPLER --> INFERENCE
    ROLLOUT --> BUFFERS
    INFERENCE --> PARAM_SERVER
    
    RUNNER --> SUMMARIES
    LEARNER --> SUMMARIES
```

Sources: [sample_factory/algo/runners/runner.py:80-184](), [sample_factory/train.py:12-29](), [sample_factory/algo/utils/shared_buffers.py:152-240]()

## Training Pipeline Flow

The training system operates through a coordinated pipeline that continuously cycles between data collection and learning:

```mermaid
flowchart TD
    START["run_rl()"] --> MAKE_RUNNER["make_runner()<br/>SerialRunner | ParallelRunner"]
    MAKE_RUNNER --> INIT["runner.init()<br/>Environment Info & Buffer Setup"]
    
    INIT --> CONNECT["connect_components()<br/>Signal-Slot Connections"]
    CONNECT --> RUN_START["runner.run()<br/>Start Event Loop"]
    
    RUN_START --> INIT_WORKERS["Initialize Components<br/>Learner → Batcher → Sampler"]
    
    INIT_WORKERS --> SAMPLING_LOOP["Sampling Loop"]
    SAMPLING_LOOP --> COLLECT["collect_trajectories()<br/>RolloutWorker.env_step()"]
    COLLECT --> INFERENCE["generate_actions()<br/>InferenceWorker.forward()"]
    INFERENCE --> BUFFER_WRITE["Write to Trajectory Buffers<br/>BufferMgr.traj_tensors_torch"]
    
    BUFFER_WRITE --> BATCH_CHECK{"Enough Data<br/>for Training?"}
    BATCH_CHECK -->|"No"| SAMPLING_LOOP
    BATCH_CHECK -->|"Yes"| PREPARE_BATCH["Batcher.on_new_trajectories()<br/>Prepare Training Data"]
    
    PREPARE_BATCH --> LEARN["LearnerWorker.on_new_training_batch()<br/>Policy Optimization"]
    LEARN --> UPDATE_PARAMS["ParameterServer.update()<br/>Share New Weights"]
    UPDATE_PARAMS --> CHECK_DONE{"Training<br/>Complete?"}
    
    CHECK_DONE -->|"No"| SAMPLING_LOOP
    CHECK_DONE -->|"Yes"| SAVE_FINAL["Save Final Checkpoint"]
    SAVE_FINAL --> END["Experiment Complete"]
    
    LEARN --> SUMMARIES["Write Summaries<br/>TensorBoard/WandB"]
    LEARN --> CHECKPOINTS["Save Checkpoints<br/>Periodic & Best"]
```

Sources: [sample_factory/train.py:31-41](), [sample_factory/algo/runners/runner.py:626-679](), [sample_factory/algo/learning/learner.py:671-841]()

## Core Training Components

### Runner System

The `Runner` class serves as the central orchestrator, managing the lifecycle of all training components:

| Component | Class | Responsibility |
|-----------|-------|----------------|
| **Serial Runner** | `SerialRunner` | Single-process training execution |
| **Parallel Runner** | `ParallelRunner` | Multi-process distributed training |
| **Event Loop** | `EventLoop` | Message passing and component coordination |
| **Timer System** | `Timer` | Periodic tasks (checkpointing, summaries) |

The Runner manages several critical responsibilities:
- **Component Lifecycle**: Initializing and connecting learners, batchers, and samplers
- **Message Routing**: Processing messages from workers via signal-slot system
- **Performance Monitoring**: Tracking FPS, throughput, and training statistics
- **Resource Management**: Memory monitoring and component heartbeat checking

Sources: [sample_factory/algo/runners/runner.py:80-184](), [sample_factory/train.py:12-29]()

### Buffer Management

The `BufferMgr` handles shared memory allocation and trajectory data management:

```mermaid
graph LR
    subgraph "Buffer Allocation"
        TRAJ_BUFFERS["Trajectory Buffers<br/>alloc_trajectory_tensors()"]
        POLICY_OUTPUTS["Policy Output Buffers<br/>alloc_policy_output_tensors()"]
        DEVICE_MAPPING["Per-Device Allocation<br/>buffers_per_device"]
    end
    
    subgraph "Data Flow"
        SAMPLING["Sampling Workers"] --> WRITE["Write Trajectories"]
        WRITE --> TRAJ_BUFFERS
        POLICY_OUTPUTS --> READ["Read Policy Outputs"] 
        READ --> SAMPLING
    end
    
    subgraph "Memory Management"
        QUEUES["Buffer Queues<br/>traj_buffer_queues"]
        SHARING["Shared Memory<br/>share_memory_()"]
        VERSIONS["Policy Versions<br/>policy_versions"]
    end
    
    TRAJ_BUFFERS --> QUEUES
    POLICY_OUTPUTS --> SHARING
    DEVICE_MAPPING --> VERSIONS
```

Key buffer characteristics:
- **Device-aware**: Separate buffers for CPU/GPU devices based on worker allocation
- **Shared Memory**: Zero-copy data sharing between processes using `share_memory_()`
- **Queue Management**: FIFO queues for available buffer slots
- **Trajectory Storage**: Observations, actions, rewards, and policy outputs

Sources: [sample_factory/algo/utils/shared_buffers.py:79-240]()

### Learning Orchestration

The learning process is managed through a coordinated flow between `Batcher` and `LearnerWorker`:

```mermaid
sequenceDiagram
    participant S as Sampler
    participant B as Batcher
    participant L as LearnerWorker
    participant P as ParameterServer
    
    S->>B: new_trajectories signal
    B->>B: Accumulate trajectories
    B->>B: Check batch size threshold
    B->>L: training_batches_available signal
    L->>L: _train() - SGD optimization
    L->>P: Update policy weights
    L->>B: training_batch_released signal
    B->>S: resume_experience_collection signal
    L->>Runner: finished_training_iteration signal
```

The `Learner` class implements the core optimization loop:
- **Loss Calculation**: Policy loss, value loss, exploration loss via `_calculate_losses()`
- **Optimizer Step**: Gradient computation and parameter updates
- **Learning Rate Scheduling**: Multiple scheduling strategies (`LearningRateScheduler`)
- **Checkpointing**: Periodic and best-model saving

Sources: [sample_factory/algo/learning/learner.py:125-255](), [sample_factory/algo/runners/runner.py:626-679]()

## Configuration and Lifecycle Management

The training system supports flexible configuration and experiment management:

### Training Modes

| Mode | Implementation | Use Case |
|------|---------------|----------|
| **Serial** | `SerialRunner` | Debugging, small experiments |
| **Parallel** | `ParallelRunner` | High-throughput training |
| **Async RL** | `cfg.async_rl=True` | Continuous learning during sampling |
| **Sync RL** | `cfg.async_rl=False` | Synchronized batch learning |

### Experiment Lifecycle

The training system manages experiment state through several mechanisms:
- **Restart Behavior**: Resume, restart, or overwrite existing experiments
- **Checkpoint Loading**: Automatic recovery from latest or best checkpoints
- **Configuration Persistence**: Saving and loading experiment parameters
- **Git Integration**: Tracking code changes for reproducibility

Sources: [sample_factory/algo/runners/runner.py:207-231](), [sample_factory/algo/learning/learner.py:300-311]()

## Performance Monitoring and Statistics

The training system provides comprehensive monitoring through multiple channels:

### Statistics Collection

```mermaid
graph TB
    subgraph "Stats Sources"
        LEARNER_STATS["Learner Stats<br/>loss, lr, grad_norm"]
        SAMPLING_STATS["Sampling Stats<br/>fps, episodes, rewards"]
        SYSTEM_STATS["System Stats<br/>memory, heartbeats"]
    end
    
    subgraph "Aggregation"
        MSG_HANDLERS["Message Handlers<br/>_process_msg()"]
        AVG_STATS["Averaged Stats<br/>policy_avg_stats"]
        TIMING_STATS["Timing Stats<br/>Timing.timeit()"]
    end
    
    subgraph "Output"
        CONSOLE["Console Logging<br/>print_stats()"]
        TENSORBOARD["TensorBoard<br/>SummaryWriter"]
        WANDB["Weights & Biases<br/>wandb integration"]
    end
    
    LEARNER_STATS --> MSG_HANDLERS
    SAMPLING_STATS --> MSG_HANDLERS
    SYSTEM_STATS --> MSG_HANDLERS
    
    MSG_HANDLERS --> AVG_STATS
    MSG_HANDLERS --> TIMING_STATS
    
    AVG_STATS --> CONSOLE
    AVG_STATS --> TENSORBOARD
    TIMING_STATS --> WANDB
```

Key metrics tracked include:
- **Performance**: FPS, sample throughput, policy lag
- **Training Progress**: Loss values, learning rate, gradient norms
- **Episode Statistics**: Rewards, episode length, success rates
- **System Health**: Memory usage, component heartbeats, queue sizes

Sources: [sample_factory/algo/runners/runner.py:291-424](), [sample_factory/algo/learning/learner.py:843-925]()

---

# Page: Runner and Orchestration

# Runner and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/runners/runner_parallel.py](sample_factory/algo/runners/runner_parallel.py)
- [sample_factory/algo/utils/multiprocessing_utils.py](sample_factory/algo/utils/multiprocessing_utils.py)
- [sample_factory/algo/utils/torch_utils.py](sample_factory/algo/utils/torch_utils.py)
- [sample_factory/benchmarking/benchmarking.txt](sample_factory/benchmarking/benchmarking.txt)
- [sample_factory/benchmarking/benchmarking_isaacgym_ant.txt](sample_factory/benchmarking/benchmarking_isaacgym_ant.txt)
- [sample_factory/train.py](sample_factory/train.py)

</details>



The Runner system serves as the central orchestrator for Sample Factory's distributed training architecture. It is responsible for creating, configuring, and managing the lifecycle of all training components including samplers, learners, and batchers. The Runner coordinates the execution flow between these components and handles both serial and parallel execution modes.

For information about the individual components that the Runner orchestrates, see [System Components](#3.1). For details about the communication mechanisms between components, see [Message Passing and Communication](#3.2).

## Purpose and Architecture

The Runner acts as the main controller that transforms configuration parameters into a fully operational training system. It abstracts away the complexity of component initialization, process management, and inter-component communication, providing a unified interface for starting and stopping distributed training.

## Runner Types and Execution Modes

Sample Factory provides two distinct Runner implementations that handle different execution paradigms:

### SerialRunner vs ParallelRunner

The choice between execution modes is determined by the `cfg.serial_mode` configuration parameter in the `make_runner` function:

```mermaid
graph TD
    A["make_runner(cfg)"] --> B["Check cfg.serial_mode"]
    B -->|True| C["SerialRunner"]
    B -->|False| D["ParallelRunner"]
    C --> E["Single Process Execution"]
    D --> F["Multi-Process Execution"]
    E --> G["Shared Memory Components"]
    F --> H["EventLoopProcess Management"]
```

**Serial Mode Characteristics:**
- All components run in the same process
- Direct memory sharing between components
- Simplified debugging and profiling
- Lower overhead for small-scale experiments

**Parallel Mode Characteristics:**
- Components run in separate processes
- EventLoop-based message passing
- Better resource utilization and scalability
- Process isolation for stability

Sources: [sample_factory/train.py:12-28](), [sample_factory/algo/runners/runner_parallel.py:15-66]()

## Component Orchestration Flow

### Runner Initialization and Component Creation

The Runner follows a structured initialization pattern that creates and configures all necessary components:

```mermaid
flowchart TD
    A["Runner.__init__(cfg)"] --> B["super().init()"]
    B --> C["Create Batchers"]
    C --> D["Create Learners"]
    D --> E["Create Sampler"]
    E --> F["Connect Components"]
    F --> G["Return StatusCode"]
    
    C --> C1["_make_batcher(event_loop, policy_id)"]
    D --> D1["_make_learner(event_loop, policy_id, batcher)"]
    E --> E1["_make_sampler(sampler_cls, event_loop)"]
    F --> F1["Signal-Slot Connections"]
```

**Parallel Runner Process Management:**

In parallel mode, the Runner creates and manages separate processes for learners using `EventLoopProcess`:

```mermaid
graph TB
    subgraph "Main Process"
        A["ParallelRunner"]
        B["EventLoop"]
        C["Batchers[]"]
        D["ParallelSampler"]
    end
    
    subgraph "Learner Processes"
        E["EventLoopProcess[0]"]
        F["EventLoopProcess[1]"]
        G["EventLoopProcess[N]"]
        E1["Learner[0]"]
        F1["Learner[1]"] 
        G1["Learner[N]"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    E --> E1
    F --> F1
    G --> G1
    
    B -.->|"Signal-Slot"| E
    B -.->|"Signal-Slot"| F
    B -.->|"Signal-Slot"| G
```

Sources: [sample_factory/algo/runners/runner_parallel.py:20-46]()

## Training Execution Flow

### Main Training Loop Orchestration

The primary training execution is handled by the `run_rl` function, which creates a Runner and manages its lifecycle:

```mermaid
sequenceDiagram
    participant U as "User/CLI"
    participant TR as "train.py"
    participant R as "Runner"
    participant S as "Sampler"
    participant L as "Learner"
    participant B as "Batcher"

    U->>TR: run_rl(cfg)
    TR->>TR: make_runner(cfg)
    TR->>R: runner.init()
    R->>B: Create Batchers
    R->>L: Create Learners
    R->>S: Create Sampler
    R->>R: connect_components()
    TR->>R: runner.run()
    
    loop Training Loop
        S->>B: Experience Data
        B->>L: Training Batches
        L->>S: Updated Weights
    end
    
    R->>R: Handle Stop Signals
    TR->>U: Return Status
```

Sources: [sample_factory/train.py:31-41]()

## Process Lifecycle Management

### Starting and Stopping Components

The ParallelRunner manages the complete lifecycle of worker processes:

**Process Startup Sequence:**
1. `_start_processes()` initiates all EventLoopProcess instances
2. Each process is started individually with proper initialization
3. Event loop processing ensures proper startup synchronization

**Process Shutdown Sequence:**
1. `_on_everything_stopped()` coordinates graceful shutdown
2. Each process is joined to ensure clean termination
3. Sampler processes are explicitly joined after learner processes

```mermaid
stateDiagram-v2
    [*] --> Created: Runner.__init__()
    Created --> Initialized: init()
    Initialized --> Starting: _on_start()
    Starting --> Running: _start_processes()
    Running --> Stopping: Stop Signal
    Stopping --> Stopped: _on_everything_stopped()
    Stopped --> [*]
    
    note right of Starting: Start EventLoopProcess instances
    note right of Stopping: Join all processes
```

Sources: [sample_factory/algo/runners/runner_parallel.py:48-65]()

## Population-Based Training Integration

The Runner system supports Population-Based Training (PBT) through an observer pattern:

```mermaid
graph LR
    A["make_runner(cfg)"] --> B["Check cfg.with_pbt"]
    B -->|True| C["Create PBT Observer"]
    C --> D["runner.register_observer(pbt)"]
    D --> E["PBT Monitors Training"]
    B -->|False| F["Standard Training"]
```

When PBT is enabled, the Runner registers a `PopulationBasedTraining` observer that monitors and modifies training parameters across multiple policies during execution.

Sources: [sample_factory/train.py:25-27]()

## Configuration and Context Management

### Checkpoint Resumption

The Runner system handles experiment resumption through the `maybe_load_from_checkpoint` mechanism:

- When `cfg.restart_behavior == "resume"`, configuration parameters are loaded from existing checkpoints
- Command-line parameters take precedence over checkpoint configuration
- This ensures consistent experiment continuation across training sessions

### Global Context Integration

The parallel Runner leverages `sf_global_context()` to share configuration and state across processes, ensuring consistent behavior between the main process and worker processes.

Sources: [sample_factory/train.py:13-16](), [sample_factory/algo/runners/runner_parallel.py:41]()

---

# Page: Sampling and Data Collection

# Sampling and Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/batcher.py](sample_factory/algo/learning/batcher.py)
- [sample_factory/algo/learning/learner_worker.py](sample_factory/algo/learning/learner_worker.py)
- [sample_factory/algo/sampling/batched_sampling.py](sample_factory/algo/sampling/batched_sampling.py)
- [sample_factory/algo/sampling/inference_worker.py](sample_factory/algo/sampling/inference_worker.py)
- [sample_factory/algo/sampling/non_batched_sampling.py](sample_factory/algo/sampling/non_batched_sampling.py)
- [sample_factory/algo/sampling/rollout_worker.py](sample_factory/algo/sampling/rollout_worker.py)
- [sample_factory/algo/sampling/sampler.py](sample_factory/algo/sampling/sampler.py)
- [sample_factory/algo/sampling/sampling_utils.py](sample_factory/algo/sampling/sampling_utils.py)
- [sample_factory/algo/utils/env_info.py](sample_factory/algo/utils/env_info.py)
- [sample_factory/algo/utils/heartbeat.py](sample_factory/algo/utils/heartbeat.py)

</details>



This document describes Sample Factory's sampling and data collection system, which is responsible for gathering experience from environments that will be used for training. The sampling system coordinates environment simulation, action inference, and trajectory collection using a distributed, high-throughput architecture.

For information about the overall training orchestration, see [Runner and Orchestration](#4.1). For details about how collected data is processed for learning, see [Learning and Optimization](#4.3).

## Architecture Overview

Sample Factory uses a multi-process sampling architecture where `RolloutWorker` processes coordinate environment simulation while `InferenceWorker` processes generate actions. The system supports both batched and non-batched sampling modes depending on environment characteristics.

### High-Level Sampling Components

```mermaid
graph TB
    Sampler["Sampler<br/>(SerialSampler/ParallelSampler)"]
    
    subgraph "Rollout Processes"
        RW1["RolloutWorker 0"]
        RW2["RolloutWorker 1"] 
        RWN["RolloutWorker N"]
    end
    
    subgraph "Inference Processes"
        IW1["InferenceWorker 0"]
        IW2["InferenceWorker 1"]
        IWN["InferenceWorker N"]
    end
    
    subgraph "Environment Runners"
        BVR["BatchedVectorEnvRunner"]
        NBVR["NonBatchedVectorEnvRunner"]
    end
    
    subgraph "Shared Memory"
        TrajBuffers["Trajectory Buffers<br/>(traj_tensors)"]
        PolicyOutputs["Policy Output Buffers<br/>(policy_output_tensors)"]
        InferenceQueues["Inference Queues<br/>(MpQueue)"]
    end
    
    Sampler --> RW1
    Sampler --> RW2
    Sampler --> RWN
    Sampler --> IW1
    Sampler --> IW2
    Sampler --> IWN
    
    RW1 --> BVR
    RW1 --> NBVR
    RW2 --> BVR
    RW2 --> NBVR
    
    RW1 -.->|"policy requests"| InferenceQueues
    RW2 -.->|"policy requests"| InferenceQueues
    RWN -.->|"policy requests"| InferenceQueues
    
    IW1 -.->|"actions"| PolicyOutputs
    IW2 -.->|"actions"| PolicyOutputs
    IWN -.->|"actions"| PolicyOutputs
    
    BVR --> TrajBuffers
    NBVR --> TrajBuffers
    BVR --> PolicyOutputs
    NBVR --> PolicyOutputs
```

Sources: [sample_factory/algo/sampling/sampler.py:79-297](), [sample_factory/algo/sampling/rollout_worker.py:79-309]()

## Rollout Workers

`RolloutWorker` serves as the main coordinator for environment sampling within each worker process. Each rollout worker manages multiple `VectorEnvRunner` instances and coordinates with inference workers to collect experience.

### RolloutWorker Structure

```mermaid
graph TB
    subgraph "RolloutWorker Process"
        RW["RolloutWorker<br/>worker_idx, cfg"]
        
        subgraph "Environment Runners (Splits)"
            ER1["VectorEnvRunner<br/>split_idx=0"]
            ER2["VectorEnvRunner<br/>split_idx=1"]
        end
        
        subgraph "Configuration"
            VS["vector_size<br/>(num_envs_per_worker)"]
            NS["num_splits<br/>(worker_num_splits)"]
            RPI["rollouts_per_iteration"]
            TI["training_info<br/>(List[Dict])"]
        end
    end
    
    subgraph "External Coordination"
        IQ["inference_queues<br/>Dict[PolicyID, MpQueue]"]
        BM["buffer_mgr<br/>(BufferMgr)"]
        Timing["timing<br/>(Timing)"]
    end
    
    RW --> ER1
    RW --> ER2
    RW --> VS
    RW --> NS
    RW --> RPI
    RW --> TI
    
    RW -.->|"policy requests"| IQ
    ER1 -.->|"trajectory data"| BM
    ER2 -.->|"trajectory data"| BM
    RW --> Timing
```

The worker uses double buffering through `num_splits` to overlap environment simulation with inference. While one set of environments waits for actions, another set continues simulation.

Sources: [sample_factory/algo/sampling/rollout_worker.py:79-309](), [sample_factory/algo/sampling/rollout_worker.py:134-163]()

### Rollout Worker Coordination

The `RolloutWorker.advance_rollouts()` method implements the core sampling loop:

1. **Process Policy Outputs**: Receive actions from inference workers and store them in shared buffers
2. **Environment Step**: Execute environment steps using the received actions  
3. **Record Results**: Store observations, rewards, and episode statistics
4. **Generate Policy Requests**: Request new actions for the next step
5. **Handle Complete Rollouts**: Finalize and emit complete trajectory buffers

```mermaid
sequenceDiagram
    participant RW as "RolloutWorker"
    participant ER as "VectorEnvRunner" 
    participant IW as "InferenceWorker"
    participant BM as "BufferMgr"
    
    RW->>ER: advance_rollouts(policy_id)
    ER->>ER: _process_policy_outputs()
    ER->>ER: env.step(actions)
    ER->>ER: _process_env_step()
    
    alt Rollout Complete
        ER->>ER: _finalize_trajectories()
        ER->>RW: complete_rollouts
        RW->>BM: emit new_trajectories_signal
    end
    
    ER->>ER: generate_policy_request()
    RW->>IW: policy_request via queue
    IW->>RW: advance_rollouts signal
```

Sources: [sample_factory/algo/sampling/rollout_worker.py:229-260](), [sample_factory/algo/sampling/rollout_worker.py:176-197]()

## Vector Environment Runners

Sample Factory provides two environment runner implementations to handle different environment characteristics: `BatchedVectorEnvRunner` for environments that can be efficiently batched, and `NonBatchedVectorEnvRunner` for individual environment management.

### VectorEnvRunner Base Class

The base `VectorEnvRunner` class defines the interface that both implementations follow:

```mermaid
classDiagram
    class VectorEnvRunner {
        +env_info: EnvInfo
        +worker_idx: int
        +split_idx: int
        +rollout_step: int
        +env_step_ready: bool
        +buffer_mgr: BufferMgr
        +traj_buffer_queue: MpQueue
        +traj_tensors: TensorDict
        +policy_output_tensors: TensorDict
        
        +init(timing)*
        +advance_rollouts(policy_id, timing)*
        +update_trajectory_buffers(timing)*
        +generate_policy_request()*
        +synchronize_devices()*
        +close()*
    }
    
    class BatchedVectorEnvRunner {
        +vec_env: BatchedVecEnv
        +last_obs: Tensor
        +last_rnn_state: Tensor
        +curr_traj: TensorDict
        +curr_step: TensorDict
        +policy_id: int
        
        +preprocess_actions()
        +_process_rewards()
        +_process_env_step()
        +_finalize_trajectories()
    }
    
    class NonBatchedVectorEnvRunner {
        +envs: List[Env]
        +actor_states: List[List[ActorState]]
        +policy_mgr: AgentPolicyMapping
        +num_envs: int
        +num_agents: int
        
        +_process_policy_outputs()
        +_process_rewards()
        +_process_env_step()
        +_finalize_trajectories()
    }
    
    VectorEnvRunner <|-- BatchedVectorEnvRunner
    VectorEnvRunner <|-- NonBatchedVectorEnvRunner
```

Sources: [sample_factory/algo/sampling/sampling_utils.py:15-48](), [sample_factory/algo/sampling/batched_sampling.py:85-103](), [sample_factory/algo/sampling/non_batched_sampling.py:313-330]()

## Batched Sampling

`BatchedVectorEnvRunner` is designed for environments that can efficiently process multiple agents simultaneously, typically vectorized environments or single-agent environments that benefit from batching.

### Batched Sampling Architecture

```mermaid
graph TB
    subgraph "BatchedVectorEnvRunner"
        BVR["BatchedVectorEnvRunner<br/>worker_idx, split_idx"]
        VE["vec_env<br/>(BatchedVecEnv)"]
        
        subgraph "State Management"
            LO["last_obs<br/>(observations)"]
            LRS["last_rnn_state<br/>(hidden states)"]
            CT["curr_traj<br/>(trajectory buffer)"]
            CS["curr_step<br/>(current step data)"]
        end
        
        subgraph "Processing"
            PA["preprocess_actions()"]
            PR["_process_rewards()"]
            PES["_process_env_step()"]
            FT["_finalize_trajectories()"]
        end
    end
    
    subgraph "Environment Interface"
        BVE["BatchedVecEnv<br/>or SequentialVectorizeWrapper"]
        AGENTS["Multiple Agents<br/>(num_agents)"]
    end
    
    BVR --> VE
    BVR --> LO
    BVR --> LRS
    BVR --> CT
    BVR --> CS
    
    BVR --> PA
    BVR --> PR
    BVR --> PES
    BVR --> FT
    
    VE --> BVE
    BVE --> AGENTS
```

The batched approach treats all agents as a single batch, with observations and actions processed as tensors with shape `[num_agents, ...]`. This enables efficient GPU processing and vectorized operations.

Sources: [sample_factory/algo/sampling/batched_sampling.py:85-396](), [sample_factory/algo/sampling/batched_sampling.py:104-153]()

### Action Preprocessing in Batched Mode

The `preprocess_actions()` function handles the conversion from policy outputs to environment-compatible actions:

```mermaid
graph TB
    subgraph "Action Processing Pipeline"
        PO["Policy Outputs<br/>[num_envs, num_actions]"]
        
        subgraph "Action Space Handling"
            Discrete["Discrete Actions<br/>process_action_space(is_discrete=True)"]
            Box["Box Actions<br/>process_action_space(is_discrete=False)"]
            Tuple["Tuple Actions<br/>Split and process each"]
        end
        
        subgraph "Device/Format Conversion"
            GPU["GPU Actions<br/>(env_info.gpu_actions)"]
            CPU["CPU Actions<br/>(to_numpy=True)"]
            SQUEEZE["Squeeze if single action<br/>(discrete only)"]
        end
        
        EnvActions["Environment Actions<br/>(final format)"]
    end
    
    PO --> Discrete
    PO --> Box  
    PO --> Tuple
    
    Discrete --> GPU
    Discrete --> CPU
    Box --> GPU
    Box --> CPU
    Tuple --> GPU
    Tuple --> CPU
    
    GPU --> SQUEEZE
    CPU --> SQUEEZE
    
    SQUEEZE --> EnvActions
```

Sources: [sample_factory/algo/sampling/batched_sampling.py:30-83](), [sample_factory/algo/sampling/batched_sampling.py:62-83]()

## Non-Batched Sampling

`NonBatchedVectorEnvRunner` manages individual environments and agents separately, providing fine-grained control over multi-agent scenarios and environments that don't support batching.

### ActorState Management

Each individual agent is represented by an `ActorState` object that tracks its trajectory data, policy assignment, and environment state:

```mermaid
classDiagram
    class ActorState {
        +cfg: Config
        +env: Env
        +env_info: EnvInfo
        +worker_idx: int
        +split_idx: int
        +env_idx: int
        +agent_idx: int
        +global_env_idx: int
        +curr_policy_id: PolicyID
        +curr_traj_buffer: TensorDict
        +last_obs: observation
        +last_rnn_state: Tensor
        +last_actions: actions
        +is_active: bool
        +ready: bool
        +needs_buffer: bool
        
        +curr_actions()
        +record_env_step()
        +finalize_trajectory()
        +update_rnn_state()
        +set_trajectory_data()
        +_episodic_stats()
    }
    
    class NonBatchedVectorEnvRunner {
        +envs: List[Env]
        +actor_states: List[List[ActorState]]
        +policy_mgr: AgentPolicyMapping
        
        +_process_policy_outputs()
        +_format_policy_request()
        +_prepare_next_step()
    }
    
    NonBatchedVectorEnvRunner "1" *-- "*" ActorState : manages
```

Sources: [sample_factory/algo/sampling/non_batched_sampling.py:25-311](), [sample_factory/algo/sampling/non_batched_sampling.py:313-704]()

### Non-Batched Data Flow

```mermaid
sequenceDiagram
    participant NBVR as "NonBatchedVectorEnvRunner"
    participant AS as "ActorState" 
    participant ENV as "Environment"
    participant PM as "PolicyMgr"
    
    NBVR->>AS: _process_policy_outputs(policy_id)
    AS->>AS: set_trajectory_data(policy_outputs)
    AS->>AS: ready = True
    
    loop For each environment
        NBVR->>AS: curr_actions()
        AS->>AS: _process_action_space()
        NBVR->>ENV: step(actions)
        ENV->>NBVR: new_obs, rewards, terminated, truncated, infos
        NBVR->>AS: record_env_step(reward, terminated, truncated, info)
        AS->>AS: update episode stats
        
        alt Episode finished
            AS->>PM: get_policy_for_agent()
            AS->>AS: _update_training_info()
            AS->>AS: reset episode counters
        end
    end
    
    alt Rollout complete
        NBVR->>AS: finalize_trajectory()
        AS->>AS: Copy final obs/rnn_states
        AS->>NBVR: trajectory_dicts
    end
```

Sources: [sample_factory/algo/sampling/non_batched_sampling.py:449-501](), [sample_factory/algo/sampling/non_batched_sampling.py:175-217](), [sample_factory/algo/sampling/non_batched_sampling.py:614-647]()

## Trajectory Buffer Management

Both sampling modes use shared memory buffers to efficiently transfer trajectory data between processes. The buffer management system handles allocation, release, and synchronization of these shared resources.

### Buffer Allocation and Release

```mermaid
graph TB
    subgraph "Buffer Lifecycle"
        ALLOC["Buffer Allocation<br/>traj_buffer_queue.get()"]
        USE["Buffer Usage<br/>Store trajectory data"]
        COMPLETE["Trajectory Complete<br/>Send to learner"]
        RELEASE["Buffer Release<br/>Back to queue"]
    end
    
    subgraph "Buffer Types"
        TRAJ["Trajectory Buffers<br/>(obs, actions, rewards, etc.)"]
        POLICY["Policy Output Buffers<br/>(actions, values, log_probs)"]
    end
    
    subgraph "Synchronization"
        QUEUE["traj_buffer_queue<br/>(MpQueue)"]
        SLICES["Buffer Slices<br/>(slice objects)"]
        DEVICE["Device Synchronization<br/>synchronize(device)"]
    end
    
    ALLOC --> USE
    USE --> COMPLETE
    COMPLETE --> RELEASE
    RELEASE --> ALLOC
    
    USE --> TRAJ
    USE --> POLICY
    
    ALLOC -.-> QUEUE
    RELEASE -.-> QUEUE
    USE --> SLICES
    COMPLETE --> DEVICE
```

Sources: [sample_factory/algo/sampling/batched_sampling.py:359-372](), [sample_factory/algo/sampling/non_batched_sampling.py:649-676]()

### Trajectory Finalization

When a rollout is complete (reaches `cfg.rollout` steps), the trajectory must be finalized before being sent to the learner:

```mermaid
graph TB
    subgraph "Trajectory Finalization Process"
        START["Rollout Complete<br/>(rollout_step == cfg.rollout)"]
        
        subgraph "Data Completion"
            LAST_OBS["Store Last Observations<br/>curr_traj['obs'][:, cfg.rollout]"]
            LAST_RNN["Store Last RNN States<br/>curr_traj['rnn_states'][:, cfg.rollout]"]
        end
        
        subgraph "Policy Handling"
            POLICY_CHECK["Check Policy Changes<br/>Multiple policies in buffer?"]
            COPY_BUFFER["Copy Buffer for Multiple Policies<br/>(if needed)"]
        end
        
        subgraph "Completion"
            TRAJ_DICT["Create Trajectory Dict<br/>{policy_id, traj_buffer_idx, length}"]
            EMIT["Emit to Learner<br/>new_trajectories_signal"]
            RESET["Reset for Next Rollout<br/>rollout_step = 0"]
        end
    end
    
    START --> LAST_OBS
    START --> LAST_RNN
    LAST_OBS --> POLICY_CHECK
    LAST_RNN --> POLICY_CHECK
    POLICY_CHECK --> COPY_BUFFER
    COPY_BUFFER --> TRAJ_DICT
    TRAJ_DICT --> EMIT
    EMIT --> RESET
```

Sources: [sample_factory/algo/sampling/batched_sampling.py:289-296](), [sample_factory/algo/sampling/non_batched_sampling.py:219-286]()

## Device and Memory Considerations

The sampling system supports both CPU and GPU-based environments with careful device management:

- **Sampling Device**: Determined by `rollout_worker_device()` based on environment GPU requirements
- **Action Processing**: Handles conversion between GPU tensors and CPU numpy arrays based on environment needs  
- **Buffer Synchronization**: Uses `synchronize_devices()` to ensure shared memory writes are completed
- **Memory Layout**: Shared tensors use specific indexing schemes for efficient access patterns

Sources: [sample_factory/algo/sampling/sampling_utils.py:50-61](), [sample_factory/algo/sampling/batched_sampling.py:390-393](), [sample_factory/algo/sampling/batched_sampling.py:62-83]()

---

# Page: Learning and Optimization

# Learning and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/batcher.py](sample_factory/algo/learning/batcher.py)
- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/learning/learner_worker.py](sample_factory/algo/learning/learner_worker.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/sampling/inference_worker.py](sample_factory/algo/sampling/inference_worker.py)
- [sample_factory/algo/sampling/rollout_worker.py](sample_factory/algo/sampling/rollout_worker.py)
- [sample_factory/algo/sampling/sampler.py](sample_factory/algo/sampling/sampler.py)
- [sample_factory/algo/utils/heartbeat.py](sample_factory/algo/utils/heartbeat.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)

</details>



This document covers the learning and optimization components of Sample Factory's training system. It focuses on how collected trajectories are processed into training batches, how policy optimization is performed using PPO (Proximal Policy Optimization), and how the learning process is managed and coordinated.

For information about data collection and environment sampling, see [Sampling and Data Collection](#4.2). For details about the overall training orchestration, see [Runner and Orchestration](#4.1).

## Overview

The learning and optimization system in Sample Factory consists of three main components working together to transform collected trajectories into policy updates:

1. **Batcher** - Aggregates trajectories into training batches
2. **Learner** - Performs policy optimization using PPO
3. **LearnerWorker** - Orchestrates the learning process and manages communication

## Learning Pipeline Architecture

The following diagram shows how trajectories flow through the learning pipeline:

```mermaid
graph TD
    RolloutWorkers["RolloutWorker"] --> TrajBuffers["Trajectory Buffers\n(SharedMemory)"]
    TrajBuffers --> Batcher["Batcher\n(SliceMerger)"]
    Batcher --> TrainingBatch["Training Batch\n(TensorDict)"]
    TrainingBatch --> LearnerWorker["LearnerWorker"]
    LearnerWorker --> Learner["Learner"]
    
    Learner --> PolicyLoss["Policy Loss\n(_policy_loss)"]
    Learner --> ValueLoss["Value Loss\n(_value_loss)"]
    Learner --> ExplorationLoss["Exploration Loss\n(_entropy_exploration_loss)"]
    Learner --> KLLoss["KL Loss\n(_kl_loss)"]
    
    PolicyLoss --> TotalLoss["Total Loss"]
    ValueLoss --> TotalLoss
    ExplorationLoss --> TotalLoss
    KLLoss --> TotalLoss
    
    TotalLoss --> Optimizer["Optimizer.step()"]
    Optimizer --> ParamServer["ParameterServer"]
    ParamServer --> InferenceWorkers["InferenceWorker"]
    
    LearnerWorker --> BatchRelease["training_batch_released"]
    BatchRelease --> Batcher
```

Sources: [sample_factory/algo/learning/batcher.py:89-271](), [sample_factory/algo/learning/learner.py:125-176](), [sample_factory/algo/learning/learner_worker.py:50-165]()

## Batcher Component

The `Batcher` class manages the aggregation of individual trajectories into training batches suitable for learning.

### Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Slice Management** | Efficiently merges trajectory slices using `SliceMerger` | [sample_factory/algo/learning/batcher.py:22-87]() |
| **Memory Management** | Manages shared memory buffers for trajectories | [sample_factory/algo/learning/batcher.py:115-123]() |
| **Batch Coordination** | Coordinates with learner for batch availability | [sample_factory/algo/learning/batcher.py:170-235]() |
| **Device Handling** | Manages trajectories across multiple devices (CPU/GPU) | [sample_factory/algo/learning/batcher.py:158-168]() |

### Trajectory Batching Process

```mermaid
graph LR
    IncomingTraj["Incoming Trajectories\n(trajectory_dicts)"] --> SliceMerger["SliceMerger\n.merge_slices()"]
    SliceMerger --> CheckBatch["Check Batch Size\n(trajectories_per_iteration)"]
    CheckBatch --> ExtractSlice["Extract Batch Slice\n.get_at_most()"]
    ExtractSlice --> CopyData["Copy to Training Buffer\ntraining_batches[batch_idx]"]
    CopyData --> SignalLearner["Signal Learner\ntraining_batches_available"]
    SignalLearner --> ReleaseBatch["Wait for Batch Release\non_training_batch_released"]
    ReleaseBatch --> ReleaseBuffers["Release Trajectory Buffers\n_release_traj_tensors()"]
```

Sources: [sample_factory/algo/learning/batcher.py:158-268](), [sample_factory/algo/learning/batcher.py:38-86]()

## Learner Component

The `Learner` class implements the core PPO optimization algorithm with various enhancements and configurations.

### Optimization Algorithm Configuration

| Parameter | Description | Default Handling |
|-----------|-------------|------------------|
| **Learning Rate** | Base learning rate for optimization | Configurable with scheduling |
| **Optimizer** | Choice between Adam and Lamb | [sample_factory/algo/learning/learner.py:228-243]() |
| **Clipping** | PPO clip ratio and value clipping | [sample_factory/algo/learning/learner.py:544-547]() |
| **Epochs** | Number of training epochs per batch | Configurable via `num_epochs` |

### PPO Loss Components

The learner implements four main loss components that are combined for the total loss:

```mermaid
graph TD
    MiniBatch["Mini-batch Data\n(observations, actions, advantages)"] --> ForwardPass["Actor-Critic Forward Pass\nactor_critic()"]
    
    ForwardPass --> PolicyOutputs["Policy Outputs\n(action_logits, values)"]
    PolicyOutputs --> ActionDist["Action Distribution\nget_action_distribution()"]
    
    ActionDist --> PolicyLoss["Policy Loss\nPPO Clipped Loss"]
    PolicyOutputs --> ValueLoss["Value Loss\nClipped Value Loss"]
    ActionDist --> ExplorationLoss["Exploration Loss\nEntropy or Symmetric KL"]
    ActionDist --> KLLoss["KL Divergence Loss\nFixed KL Penalty"]
    
    PolicyLoss --> CombineLoss["actor_loss = policy + exploration + kl"]
    ExplorationLoss --> CombineLoss
    KLLoss --> CombineLoss
    
    ValueLoss --> TotalLoss["total_loss = actor_loss + critic_loss"]
    CombineLoss --> TotalLoss
    
    TotalLoss --> BackwardPass["loss.backward()"]
    BackwardPass --> GradClip["Gradient Clipping\n(optional)"]
    GradClip --> OptimizerStep["optimizer.step()"]
```

Sources: [sample_factory/algo/learning/learner.py:537-669](), [sample_factory/algo/learning/learner.py:725-741]()

### Loss Function Implementations

#### Policy Loss (PPO Clipped)
The policy loss uses PPO's clipped objective to prevent large policy updates:

```python
# Implemented in _policy_loss()
ratio = torch.exp(log_prob_actions - old_log_prob_actions)  # π/π_old
clipped_ratio = torch.clamp(ratio, clip_ratio_low, clip_ratio_high)
loss = torch.min(ratio * advantages, clipped_ratio * advantages)
```

Sources: [sample_factory/algo/learning/learner.py:430-439]()

#### Value Loss (Clipped)
The value loss prevents large changes in value function estimates:

```python
# Implemented in _value_loss()
value_clipped = old_values + torch.clamp(new_values - old_values, -clip_value, clip_value)
value_loss = torch.max((new_values - targets)^2, (value_clipped - targets)^2)
```

Sources: [sample_factory/algo/learning/learner.py:441-459]()

## Learning Rate Scheduling

Sample Factory supports multiple learning rate scheduling strategies:

| Scheduler Type | Trigger | Behavior |
|----------------|---------|----------|
| **Constant** | Never | Maintains fixed learning rate |
| **Linear Decay** | Per minibatch | Linear decay to zero over training |
| **KL Adaptive (Minibatch)** | Per minibatch | Adjusts based on recent KL divergence |
| **KL Adaptive (Epoch)** | Per epoch | Adjusts based on epoch-average KL divergence |

### KL-Adaptive Scheduling
The KL-adaptive schedulers monitor policy change magnitude and adjust learning rate accordingly:

```mermaid
graph TD
    KLDivergence["KL Divergence\nkl_old.mean()"] --> CheckThreshold["Compare to Threshold\nlr_schedule_kl_threshold"]
    CheckThreshold --> HighKL["KL > 2.0 * threshold"]
    CheckThreshold --> LowKL["KL < 0.5 * threshold"]
    CheckThreshold --> NormalKL["Normal KL Range"]
    
    HighKL --> DecreaseLR["lr = max(lr/1.5, min_lr)"]
    LowKL --> IncreaseLR["lr = min(lr*1.5, max_lr)"]
    NormalKL --> KeepLR["lr = unchanged"]
    
    DecreaseLR --> UpdateOptimizer["Update Optimizer\n_apply_lr()"]
    IncreaseLR --> UpdateOptimizer
    KeepLR --> UpdateOptimizer
```

Sources: [sample_factory/algo/learning/learner.py:46-113](), [sample_factory/algo/learning/learner.py:56-65]()

## Advantage Estimation

The learner supports two methods for advantage estimation:

### Generalized Advantage Estimation (GAE)
Standard GAE implementation for computing advantages:
- Used when `with_vtrace=False`
- Computes advantages using GAE formula with configurable λ parameter

### V-trace
Alternative advantage estimation for off-policy corrections:
- Used when `with_vtrace=True`
- Implements importance sampling corrections for off-policy data
- Requires `recurrence == rollout` for proper trajectory handling

Sources: [sample_factory/algo/learning/learner.py:600-645](), [sample_factory/algo/learning/learner.py:684-687]()

## Model Management

### Checkpointing System

| Checkpoint Type | Trigger | Purpose |
|-----------------|---------|---------|
| **Regular** | Periodic save timer | Standard model persistence |
| **Best** | Performance improvement | Save best-performing models |
| **Milestone** | Time-based intervals | Long-term model archival |

The learner automatically manages model versioning and cleanup:

```mermaid
graph TD
    SaveTrigger["Save Trigger\n(periodic/best/milestone)"] --> CreateCheckpoint["Create Checkpoint Dict\n_get_checkpoint_dict()"]
    CreateCheckpoint --> TempSave["Save to Temp File\ntorch.save()"]
    TempSave --> AtomicRename["Atomic Rename\nos.rename()"]
    AtomicRename --> CleanupOld["Cleanup Old Checkpoints\nkeep_checkpoints limit"]
    
    LoadTrigger["Load Trigger\n(resume/PBT)"] --> FindCheckpoints["Find Checkpoints\nget_checkpoints()"]
    FindCheckpoints --> LoadLatest["Load Latest\nload_checkpoint()"]
    LoadLatest --> RestoreState["Restore State\n_load_state()"]
```

Sources: [sample_factory/algo/learning/learner.py:322-386](), [sample_factory/algo/learning/learner.py:257-310]()

### Parameter Server Integration

The learner communicates model updates through the `ParameterServer`:

- **Weight Sharing**: Updates shared model weights for inference workers
- **Version Tracking**: Maintains policy version numbers for experience validation
- **Thread Safety**: Uses locks to ensure safe concurrent access

Sources: [sample_factory/algo/learning/learner.py:170-171](), [sample_factory/algo/learning/learner.py:246-247](), [sample_factory/algo/learning/learner.py:796-821]()

---

# Page: Environment Integration

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/utils/make_env.py](sample_factory/algo/utils/make_env.py)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/isaacgym_examples/experiments/isaacgym_runs.py](sf_examples/isaacgym_examples/experiments/isaacgym_runs.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/envs/dmlab/test_dmlab.py](tests/envs/dmlab/test_dmlab.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This page provides an overview of how Sample Factory integrates with reinforcement learning environments, including the standardization system, wrapper architecture, and multi-agent support. For detailed information about the core environment system components, see [Environment System](#5.1). For guides on using specific built-in environments, see [Built-in Environments](#5.2). For creating custom environments, see [Custom Environments](#5.3).

## Environment Creation System

Sample Factory uses a centralized environment creation system built around the `make_env` function pattern. This system ensures all environments are properly configured and wrapped before being used by the training pipeline.

```mermaid
graph TB
    subgraph "Environment Registration"
        REG["register_env()"]
        FACTORY["Environment Factory Function"]
    end
    
    subgraph "Environment Creation"
        CREATE_ENV["create_env()"]
        MAKE_ENV_BATCHED["make_env_func_batched()"]
        MAKE_ENV_NON_BATCHED["make_env_func_non_batched()"]
    end
    
    subgraph "Wrapper Pipeline"
        DICT_WRAPPER["BatchedDictObservationsWrapper"]
        MULTIAGENT_WRAPPER["BatchedMultiAgentWrapper"]
        VECENV_WRAPPER["BatchedVecEnv"]
        TENSOR_CONVERSION["Tensor Conversion"]
    end
    
    subgraph "Final Environment"
        STANDARDIZED_ENV["Standardized Environment<br/>Dict[str, Tensor] observations<br/>Tensor rewards/dones"]
    end
    
    REG --> FACTORY
    FACTORY --> CREATE_ENV
    CREATE_ENV --> MAKE_ENV_BATCHED
    CREATE_ENV --> MAKE_ENV_NON_BATCHED
    
    MAKE_ENV_BATCHED --> DICT_WRAPPER
    DICT_WRAPPER --> MULTIAGENT_WRAPPER
    MULTIAGENT_WRAPPER --> VECENV_WRAPPER
    VECENV_WRAPPER --> TENSOR_CONVERSION
    TENSOR_CONVERSION --> STANDARDIZED_ENV
```

**Environment Creation Flow**

Sources: [sample_factory/algo/utils/make_env.py:338-351](), [sample_factory/envs/create_env.py]()

The environment creation process follows a standardized pipeline:

1. **Registration**: Environments are registered using `register_env()` with a factory function
2. **Creation**: The `create_env()` function calls the appropriate factory
3. **Wrapper Application**: A series of wrappers standardize the environment interface
4. **Vectorization**: Environments are wrapped for either batched or non-batched sampling

## Environment Wrappers and Standardization

Sample Factory applies a comprehensive wrapper system to ensure all environments conform to a standard interface, regardless of their original implementation.

```mermaid
graph LR
    subgraph "Raw Environment"
        RAW_ENV["Any Gymnasium Environment<br/>- Various obs formats<br/>- Single/Multi-agent<br/>- Different return types"]
    end
    
    subgraph "Observation Standardization"
        DICT_OBS["_DictObservationsWrapper<br/>Ensures dict observations"]
        CHW["PixelFormatChwWrapper<br/>HWC → CHW for images"]
        RESIZE["ResizeWrapper<br/>Image resizing"]
    end
    
    subgraph "Multi-Agent Handling"
        MA_CHECK{"is_multiagent_env()"}
        MA_WRAPPER["BatchedMultiAgentWrapper<br/>Single → Multi-agent"]
        LIST_TO_DICT["BatchedListToDictWrapper<br/>List → Dict conversion"]
    end
    
    subgraph "Vectorization"
        VEC_ENV["BatchedVecEnv<br/>Tensor conversion<br/>Batch handling"]
        SEQ_VEC["SequentialVectorizeWrapper<br/>Multiple env instances"]
    end
    
    RAW_ENV --> DICT_OBS
    DICT_OBS --> CHW
    CHW --> RESIZE
    RESIZE --> MA_CHECK
    
    MA_CHECK -->|"Single Agent"| MA_WRAPPER
    MA_CHECK -->|"Multi Agent"| LIST_TO_DICT
    
    MA_WRAPPER --> VEC_ENV
    LIST_TO_DICT --> VEC_ENV
    VEC_ENV --> SEQ_VEC
```

**Key Wrapper Classes**

Sources: [sample_factory/algo/utils/make_env.py:48-237](), [sample_factory/envs/env_wrappers.py:25-458]()

- **`BatchedDictObservationsWrapper`**: Converts observations to dictionary format with `obs` key
- **`BatchedMultiAgentWrapper`**: Wraps single-agent environments to appear as multi-agent with 1 agent
- **`BatchedVecEnv`**: Ensures tensor-based observations and rewards for efficient computation
- **`SequentialVectorizeWrapper`**: Combines multiple environment instances for increased throughput

## Multi-Agent Support

Sample Factory provides comprehensive multi-agent support through automatic detection and standardization.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `get_multiagent_info()` | Detects if environment is multi-agent | Returns `(is_multiagent, num_agents)` |
| `BatchedMultiAgentWrapper` | Converts single-agent to multi-agent | Wraps actions/observations in lists |
| `NonBatchedMultiAgentWrapper` | Non-batched multi-agent handling | For policy-specific agent handling |

**Multi-Agent Detection Logic**

Sources: [sample_factory/algo/utils/make_env.py:36-45]()

```python
def get_multiagent_info(env: Any) -> Tuple[bool, int]:
    num_agents = env.num_agents if hasattr(env, "num_agents") else 1
    is_multiagent = env.is_multiagent if hasattr(env, "is_multiagent") else num_agents > 1
    return is_multiagent, num_agents
```

Environments can specify multi-agent behavior through:
- `num_agents` attribute: Number of agents in the environment
- `is_multiagent` attribute: Explicit multi-agent flag

## Vectorization Systems

Sample Factory supports two vectorization approaches depending on sampling strategy:

```mermaid
graph TB
    subgraph "Batched Sampling"
        BATCHED_INPUT["Tensor Actions<br/>[batch_size, action_dim]"]
        BATCHED_VEC["BatchedVecEnv"]
        BATCHED_OUTPUT["Dict[str, Tensor]<br/>observations, rewards, dones"]
    end
    
    subgraph "Non-Batched Sampling"
        NON_BATCHED_INPUT["List[Actions]<br/>Per-agent actions"]
        NON_BATCHED_VEC["NonBatchedVecEnv"]
        NON_BATCHED_OUTPUT["List[Dict]<br/>Per-agent observations"]
    end
    
    subgraph "Sequential Vectorization"
        SEQ_VEC["SequentialVectorizeWrapper<br/>Multiple env instances"]
        TRAINING_INFO["TrainingInfoInterface<br/>Shared training state"]
        REWARD_SHAPING["RewardShapingInterface<br/>Dynamic reward modification"]
    end
    
    BATCHED_INPUT --> BATCHED_VEC
    BATCHED_VEC --> BATCHED_OUTPUT
    
    NON_BATCHED_INPUT --> NON_BATCHED_VEC
    NON_BATCHED_VEC --> NON_BATCHED_OUTPUT
    
    BATCHED_VEC --> SEQ_VEC
    NON_BATCHED_VEC --> SEQ_VEC
    SEQ_VEC --> TRAINING_INFO
    SEQ_VEC --> REWARD_SHAPING
```

**Vectorization Comparison**

Sources: [sample_factory/algo/utils/make_env.py:147-382]()

| Approach | Use Case | Data Format | Performance |
|----------|----------|-------------|-------------|
| **Batched** | Homogeneous agents, GPU acceleration | Tensors | Higher throughput |
| **Non-Batched** | Heterogeneous agents, different policies | Lists of dicts | More flexible |

## Environment Registration

Environments are registered through a factory function pattern that enables lazy loading and configuration.

**Registration Example**

Sources: [sf_examples/train_custom_env_custom_model.py:134-136](), [sf_examples/train_custom_multi_env.py:138-140]()

```python
def make_custom_env_func(full_env_name, cfg=None, _env_config=None, render_mode=None):
    return CustomEnv(full_env_name, cfg, render_mode=render_mode)

def register_custom_components():
    register_env("my_custom_env_v1", make_custom_env_func)
    global_model_factory().register_encoder_factory(make_custom_encoder)
```

**Factory Function Requirements**:
- `full_env_name`: String identifier for the environment
- `cfg`: Configuration object with environment parameters  
- `_env_config`: Optional additional configuration
- `render_mode`: Optional rendering mode specification

## Integration Examples

### Single-Agent Environment

Sources: [sf_examples/train_custom_env_custom_model.py:30-72]()

```python
class CustomEnv(gym.Env, TrainingInfoInterface, RewardShapingInterface):
    def __init__(self, full_env_name, cfg, render_mode=None):
        self.observation_space = gym.spaces.Box(0, 1, (self.channels, self.res, self.res))
        self.action_space = gym.spaces.Discrete(cfg.custom_env_num_actions)
        
    def reset(self, **kwargs):
        return self._obs(), {}
        
    def step(self, action):
        return self._obs(), reward, terminated, truncated, {}
```

### Multi-Agent Environment

Sources: [sf_examples/train_custom_multi_env.py:26-124]()

```python
class CustomMultiEnv(gym.Env, TrainingInfoInterface, RewardShapingInterface):
    def __init__(self, full_env_name, cfg, render_mode=None):
        self.num_agents = 2
        self.is_multiagent = True
        
    def reset(self, **kwargs):
        return self._obs(), [dict() for _ in range(self.num_agents)]
        
    def step(self, actions):
        return obs, rewards, terminated, truncated, infos
```

### External Environment Integration

Sources: [sf_examples/brax/train_brax.py:44-125]()

The Brax integration demonstrates wrapping external physics simulators:

```python
class BraxEnv(gym.Env):
    def __init__(self, brax_env, num_actors, render_mode, render_res, clamp_actions, clamp_rew_obs):
        self.env = brax_env
        self.num_agents = num_actors
        
    def step(self, action):
        action_clipped = torch_to_jax(action_clipped)
        next_obs, reward, terminated, info = self.env.step(action_clipped)
        return jax_to_torch(next_obs), jax_to_torch(reward), terminated, truncated, info
```

This integration shows how to handle:
- **Tensor Format Conversion**: JAX ↔ PyTorch tensor conversion
- **Action Clamping**: Ensuring actions stay within valid ranges  
- **Vectorized Environments**: Managing multiple parallel environment instances
- **Custom Rendering**: Implementing environment-specific visualization

Sources: [sample_factory/algo/utils/make_env.py](), [sf_examples/train_custom_env_custom_model.py](), [sf_examples/train_custom_multi_env.py](), [sf_examples/brax/train_brax.py](), [sample_factory/envs/env_wrappers.py]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/sampling/batched_sampling.py](sample_factory/algo/sampling/batched_sampling.py)
- [sample_factory/algo/sampling/non_batched_sampling.py](sample_factory/algo/sampling/non_batched_sampling.py)
- [sample_factory/algo/sampling/sampling_utils.py](sample_factory/algo/sampling/sampling_utils.py)
- [sample_factory/algo/utils/env_info.py](sample_factory/algo/utils/env_info.py)
- [sample_factory/algo/utils/make_env.py](sample_factory/algo/utils/make_env.py)
- [sf_examples/isaacgym_examples/experiments/isaacgym_runs.py](sf_examples/isaacgym_examples/experiments/isaacgym_runs.py)
- [tests/envs/dmlab/test_dmlab.py](tests/envs/dmlab/test_dmlab.py)

</details>



This document covers the environment abstraction layer in Sample Factory, including environment wrappers, vectorization, and the `make_env` system. The environment system standardizes interfaces across different environment types, handles both single and multi-agent scenarios, and provides efficient vectorization for high-throughput sampling.

For information about specific environment integrations like NetHack or IsaacGym, see [Built-in Environments](#5.2). For creating custom environments, see [Custom Environments](#5.3).

## Core Architecture Overview

The environment system transforms raw environments through a series of wrappers to create standardized interfaces compatible with Sample Factory's sampling modes.

```mermaid
graph TD
    subgraph "Raw Environment"
        RAW["Raw Gym Environment<br/>Any obs/action format"]
    end
    
    subgraph "Wrapper Pipeline"
        DICT["DictObservationsWrapper<br/>Ensures dict observations"]
        MULTI["MultiAgentWrapper<br/>Handles single→multi agent"]
        LIST["ListToDictWrapper<br/>Converts list→dict format"]
    end
    
    subgraph "Vectorized Environments"
        BATCHED["BatchedVecEnv<br/>Dict[str, Tensor] outputs"]
        NONBATCHED["NonBatchedVecEnv<br/>List[Dict] outputs"]
        SEQUENTIAL["SequentialVectorizeWrapper<br/>Multiple envs sequentially"]
    end
    
    subgraph "Sampling Integration"
        BATCHED_RUNNER["BatchedVectorEnvRunner<br/>For batched sampling"]
        NONBATCHED_RUNNER["NonBatchedVectorEnvRunner<br/>For non-batched sampling"]
    end
    
    RAW --> DICT
    DICT --> MULTI
    MULTI --> LIST
    
    LIST --> BATCHED
    LIST --> NONBATCHED
    
    BATCHED --> SEQUENTIAL
    BATCHED --> BATCHED_RUNNER
    NONBATCHED --> NONBATCHED_RUNNER
    
    SEQUENTIAL --> BATCHED_RUNNER
```

Sources: [sample_factory/algo/utils/make_env.py:1-383](), [sample_factory/algo/sampling/batched_sampling.py:1-396](), [sample_factory/algo/sampling/non_batched_sampling.py:1-704]()

## Environment Wrapper Hierarchy

The environment system uses a layered wrapper approach to normalize different environment formats into consistent interfaces.

### Observation Standardization Wrappers

| Wrapper | Purpose | Output Format |
|---------|---------|---------------|
| `BatchedDictObservationsWrapper` | Ensures dict observations for batched envs | `Dict[str, Tensor]` |
| `NonBatchedDictObservationsWrapper` | Ensures dict observations for non-batched envs | `List[Dict[str, Any]]` |
| `BatchedListToDictWrapper` | Converts list observations to dict format | `Dict[str, List]` |

```mermaid
graph LR
    subgraph "Observation Formats"
        ANY["Any Format<br/>Tensor, Array, etc."]
        DICT_OBS["Dict Observations<br/>{obs: data}"]
        LIST_DICT["List of Dicts<br/>[{obs: data}, ...]"]
        DICT_LIST["Dict of Lists<br/>{obs: [data, ...]}"]
    end
    
    ANY -->|"BatchedDictObservationsWrapper"| DICT_OBS
    LIST_DICT -->|"BatchedListToDictWrapper"| DICT_LIST
    ANY -->|"NonBatchedDictObservationsWrapper"| LIST_DICT
```

Sources: [sample_factory/algo/utils/make_env.py:48-131]()

### Multi-Agent Standardization Wrappers

Sample Factory treats all environments as multi-agent, converting single-agent environments through wrappers.

| Wrapper | Purpose | Input | Output |
|---------|---------|-------|--------|
| `BatchedMultiAgentWrapper` | Single→multi agent for batched mode | Single agent env | `num_agents=1`, `is_multiagent=True` |
| `NonBatchedMultiAgentWrapper` | Single→multi agent for non-batched mode | Single agent env | List format with 1 agent |

```mermaid
graph TD
    SINGLE["Single Agent Environment<br/>obs, reward, done"]
    
    BATCHED_MA["BatchedMultiAgentWrapper<br/>dict(obs=[obs]), [reward], [done]"]
    NONBATCHED_MA["NonBatchedMultiAgentWrapper<br/>[obs], [reward], [done]"]
    
    SINGLE -->|"is_multiagent_env() == False"| BATCHED_MA
    SINGLE -->|"is_multiagent_env() == False"| NONBATCHED_MA
    
    BATCHED_MA --> BATCHED_OUT["Batched Multi-Agent Format"]
    NONBATCHED_MA --> NONBATCHED_OUT["Non-Batched Multi-Agent Format"]
```

Sources: [sample_factory/algo/utils/make_env.py:69-119]()

## Vectorized Environment Types

### BatchedVecEnv

The `BatchedVecEnv` wrapper ensures environments return PyTorch tensors in dictionary format, enabling efficient batched processing.

Key features:
- Automatic tensor conversion from numpy arrays, lists, or existing tensors
- Dynamic conversion function determination based on data types
- Consistent `Dict[str, Tensor]` output format for observations
- Tensor outputs for rewards, dones, and truncated flags

```mermaid
graph LR
    subgraph "BatchedVecEnv Pipeline"
        INPUT["Environment Output<br/>Any format"]
        DETECT["_get_convert_func()<br/>Detect data type"]
        CONVERT["Convert to Tensor<br/>torch.from_numpy(), etc."]
        OUTPUT["Dict[str, Tensor]<br/>Standardized output"]
    end
    
    INPUT --> DETECT
    DETECT --> CONVERT
    CONVERT --> OUTPUT
    
    subgraph "Conversion Functions"
        NUMPY["np.ndarray → torch.from_numpy()"]
        LIST["List → torch.tensor(np.array())"]
        TENSOR["Tensor → identity"]
    end
    
    DETECT -.-> NUMPY
    DETECT -.-> LIST
    DETECT -.-> TENSOR
```

Sources: [sample_factory/algo/utils/make_env.py:147-238]()

### SequentialVectorizeWrapper

Manages multiple environments simulated sequentially on a single worker, with support for training info and reward shaping interfaces.

Key responsibilities:
- Aggregates observations, rewards, and dones across multiple environments
- Manages training info propagation to individual environments
- Handles reward shaping for multi-environment setups
- Maps agent indices to environment and local agent indices

Sources: [sample_factory/algo/utils/make_env.py:240-336]()

## Environment Factory Functions

The system provides two main factory functions for creating environments based on sampling mode requirements.

### Batched Environment Factory

```python
def make_env_func_batched(cfg, env_config, render_mode=None) -> BatchedVecEnv
```

Creates environments optimized for batched sampling with tensor outputs:

```mermaid
graph TD
    CREATE["create_env(cfg.env, cfg, env_config)"]
    WRAP["BatchedVecEnv wrapper"]
    OUTPUT["Dict[str, Tensor] observations<br/>Tensor rewards/dones"]
    
    CREATE --> WRAP
    WRAP --> OUTPUT
    
    subgraph "Internal Wrapping"
        DICT_CHECK{"Dict obs space?"}
        MULTI_CHECK{"Multi-agent?"}
        DICT_WRAP["BatchedDictObservationsWrapper"]
        MULTI_WRAP["BatchedMultiAgentWrapper"]
        LIST_WRAP["BatchedListToDictWrapper"]
    end
    
    WRAP --> DICT_CHECK
    DICT_CHECK -->|No| DICT_WRAP
    DICT_WRAP --> MULTI_CHECK
    DICT_CHECK -->|Yes| MULTI_CHECK
    MULTI_CHECK -->|No| MULTI_WRAP
    MULTI_CHECK -->|Yes| LIST_WRAP
```

Sources: [sample_factory/algo/utils/make_env.py:338-351]()

### Non-Batched Environment Factory

```python
def make_env_func_non_batched(cfg, env_config, render_mode=None) -> NonBatchedVecEnv
```

Creates environments for non-batched sampling with list outputs, enabling per-agent policy control.

Sources: [sample_factory/algo/utils/make_env.py:372-382]()

## Environment Information System

The `EnvInfo` system extracts and caches metadata about environments to avoid repeated initialization costs.

### EnvInfo Structure

```python
@dataclass
class EnvInfo:
    obs_space: gym.Space
    action_space: gym.Space  
    num_agents: int
    gpu_actions: bool
    gpu_observations: bool
    action_splits: List[int]  # for Tuple action spaces
    all_discrete: bool
    frameskip: int
    reward_shaping_scheme: Optional[Dict[str, float]]
```

### Information Extraction Pipeline

```mermaid
graph TD
    REQUEST["obtain_env_info_in_a_separate_process()"]
    CACHE_CHECK{"Cache exists?"}
    LOAD_CACHE["Load from cache"]
    SPAWN_PROCESS["spawn_tmp_env_and_get_info()<br/>Separate process"]
    CREATE_ENV["make_env_func_batched()"]
    EXTRACT["extract_env_info()"]
    CACHE_SAVE["Save to cache"]
    
    REQUEST --> CACHE_CHECK
    CACHE_CHECK -->|Yes| LOAD_CACHE
    CACHE_CHECK -->|No| SPAWN_PROCESS
    SPAWN_PROCESS --> CREATE_ENV
    CREATE_ENV --> EXTRACT
    EXTRACT --> CACHE_SAVE
    
    subgraph "Cache Location"
        CACHE_FILE["project_tmp_dir()/env_info_{cfg.env}"]
    end
    
    CACHE_SAVE --> CACHE_FILE
    LOAD_CACHE --> CACHE_FILE
```

Key features:
- Separate process isolation to avoid environment side effects
- Pickle-based caching with version control
- Automatic cache invalidation on environment changes
- Support for both batched and non-batched environment inspection

Sources: [sample_factory/algo/utils/env_info.py:1-135]()

## Integration with Sampling Modes

The environment system integrates with Sample Factory's two sampling modes through specialized runner classes.

### Batched Sampling Integration

`BatchedVectorEnvRunner` uses `BatchedVecEnv` for high-throughput sampling:
- All environments step in unison
- Efficient tensor operations
- Shared policy for all agents in the runner
- Optimized for GPU-based environments

### Non-Batched Sampling Integration  

`NonBatchedVectorEnvRunner` uses `NonBatchedVecEnv` for flexible multi-agent scenarios:
- Individual agent state management through `ActorState` objects
- Per-agent policy assignment via `AgentPolicyMapping`
- Support for different policies controlling different agents
- Fine-grained episode boundary handling

```mermaid
graph LR
    subgraph "Sampling Modes"
        BATCHED_SAMPLING["Batched Sampling<br/>High throughput"]
        NONBATCHED_SAMPLING["Non-Batched Sampling<br/>Multi-policy flexibility"]
    end
    
    subgraph "Environment Integration"
        BATCHED_ENV["BatchedVecEnv<br/>Tensor outputs"]
        NONBATCHED_ENV["NonBatchedVecEnv<br/>List outputs"]
    end
    
    subgraph "Runner Classes"
        BATCHED_RUNNER["BatchedVectorEnvRunner"]
        NONBATCHED_RUNNER["NonBatchedVectorEnvRunner"]
    end
    
    BATCHED_SAMPLING --> BATCHED_ENV
    NONBATCHED_SAMPLING --> NONBATCHED_ENV
    
    BATCHED_ENV --> BATCHED_RUNNER
    NONBATCHED_ENV --> NONBATCHED_RUNNER
```

Sources: [sample_factory/algo/sampling/batched_sampling.py:85-396](), [sample_factory/algo/sampling/non_batched_sampling.py:313-704]()

---

# Page: Built-in Environments

# Built-in Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cover-ci.yml](.github/workflows/cover-ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [docs/07-advanced-topics/profiling.md](docs/07-advanced-topics/profiling.md)
- [docs/09-environment-integrations/isaacgym.md](docs/09-environment-integrations/isaacgym.md)
- [docs/09-environment-integrations/nethack.md](docs/09-environment-integrations/nethack.md)
- [docs/cfg-params.sh](docs/cfg-params.sh)
- [sf_examples/isaacgym_examples/train_isaacgym.py](sf_examples/isaacgym_examples/train_isaacgym.py)
- [sf_examples/nethack/models/chaotic_dwarf.py](sf_examples/nethack/models/chaotic_dwarf.py)
- [sf_examples/nethack/nethack_env.py](sf_examples/nethack/nethack_env.py)
- [sf_examples/nethack/train_nethack.py](sf_examples/nethack/train_nethack.py)
- [sf_examples/nethack/utils/task_rewards.py](sf_examples/nethack/utils/task_rewards.py)
- [sf_examples/nethack/utils/wrappers/__init__.py](sf_examples/nethack/utils/wrappers/__init__.py)
- [tests/envs/pettingzoo/test_pettingzoo.py](tests/envs/pettingzoo/test_pettingzoo.py)

</details>



This page covers the environments that come pre-integrated with Sample Factory and are ready to use out-of-the-box. These environments demonstrate various capabilities of the framework and serve as reference implementations for different types of RL tasks.

For information about integrating custom environments, see [Custom Environments](#5.3). For details about the core environment system and wrappers, see [Environment System](#5.1).

## Overview

Sample Factory provides built-in support for several popular RL environments, each showcasing different aspects of the framework's capabilities:

- **NetHack**: Complex symbolic reasoning and exploration tasks
- **IsaacGym**: GPU-accelerated robotics and physics simulation
- **Atari**: Classic arcade games for benchmarking
- **MuJoCo**: Continuous control tasks
- **PettingZoo**: Multi-agent environments
- **VizDoom**: First-person shooter environments

Each environment integration includes:
- Environment factory functions
- Default configuration parameters
- Custom models and encoders (where applicable)
- Training and evaluation scripts
- Performance benchmarks and pre-trained models

## Environment Registration Architecture

```mermaid
graph TB
    subgraph "Registration Flow"
        TRAIN_SCRIPT["Training Scripts<br/>train_*.py"]
        REG_FUNC["register_*_components()"]
        ENV_FACTORY["Environment Factory<br/>make_*_env()"]
        GLOBAL_REG["Global Environment Registry<br/>register_env()"]
    end
    
    subgraph "Sample Factory Core"
        MAKE_ENV["make_env System"]
        WRAPPERS["Environment Wrappers"]
        RUNNER["Runner System"]
    end
    
    subgraph "Environment Libraries"
        NLE["NetHack Learning Env<br/>nle"]
        IGE["IsaacGym Envs<br/>isaacgymenvs"]
        GYM["Gymnasium<br/>Atari/MuJoCo"]
        PZ["PettingZoo<br/>Multi-agent"]
    end
    
    TRAIN_SCRIPT --> REG_FUNC
    REG_FUNC --> ENV_FACTORY
    REG_FUNC --> GLOBAL_REG
    
    GLOBAL_REG --> MAKE_ENV
    MAKE_ENV --> WRAPPERS
    WRAPPERS --> RUNNER
    
    ENV_FACTORY --> NLE
    ENV_FACTORY --> IGE
    ENV_FACTORY --> GYM
    ENV_FACTORY --> PZ
```

Sources: [sf_examples/nethack/train_nethack.py:19-22](), [sf_examples/isaacgym_examples/train_isaacgym.py:378-381](), [sf_examples/train_pettingzoo_env.py:10]()

## NetHack Integration

NetHack is a complex roguelike game that provides challenging symbolic reasoning and exploration tasks. Sample Factory's integration uses the NetHack Learning Environment (NLE) and includes a sophisticated neural architecture designed for the game's unique observation space.

### Supported NetHack Environments

| Environment Name | NLE Environment ID | Description |
|------------------|-------------------|-------------|
| `nethack_staircase` | `NetHackStaircase-v0` | Find and reach staircases |
| `nethack_score` | `NetHackScore-v0` | Maximize game score |
| `nethack_pet` | `NetHackStaircasePet-v0` | Reach stairs with pet nearby |
| `nethack_oracle` | `NetHackOracle-v0` | Find the Oracle at Delphi |
| `nethack_gold` | `NetHackGold-v0` | Collect gold |
| `nethack_eat` | `NetHackEat-v0` | Eat food items |
| `nethack_scout` | `NetHackScout-v0` | Explore dungeon levels |
| `nethack_challenge` | `NetHackChallenge-v0` | Full NetHack game |

### NetHack Architecture

```mermaid
graph TD
    subgraph "NetHack Observation Processing"
        OBS_DICT["Raw NetHack Observations<br/>message, blstats, tty_chars, etc."]
        MSG_ENC["MessageEncoder<br/>Process game messages"]
        BL_ENC["BLStatsEncoder<br/>Process game statistics"]
        SCREEN_ENC["ScreenEncoder<br/>Process visual screen"]
        TTY_ENC["TopLineEncoder + BottomLinesEncoder<br/>Process TTY interface"]
    end
    
    subgraph "ChaoticDwarvenGPT5 Model"
        CHAOS_MODEL["ChaoticDwarvenGPT5<br/>Main encoder model"]
        PREV_ACT["PrevActionsWrapper<br/>Action history"]
        CONCAT["Feature Concatenation"]
    end
    
    subgraph "Environment Wrappers"
        NO_PROG["NoProgressTimeout<br/>Timeout after no progress"]
        TILE_TTY["TileTTY<br/>Add visual observations"]
        REWARDS_WRAP["TaskRewardsInfoWrapper<br/>Custom reward tracking"]
        BLSTATS_WRAP["BlstatsInfoWrapper<br/>Statistics in info dict"]
    end
    
    OBS_DICT --> MSG_ENC
    OBS_DICT --> BL_ENC
    OBS_DICT --> SCREEN_ENC
    OBS_DICT --> TTY_ENC
    
    MSG_ENC --> CHAOS_MODEL
    BL_ENC --> CHAOS_MODEL
    SCREEN_ENC --> CHAOS_MODEL
    TTY_ENC --> CHAOS_MODEL
    PREV_ACT --> CHAOS_MODEL
    
    CHAOS_MODEL --> CONCAT
    
    NO_PROG --> TILE_TTY
    TILE_TTY --> REWARDS_WRAP
    REWARDS_WRAP --> BLSTATS_WRAP
```

Sources: [sf_examples/nethack/nethack_env.py:27-36](), [sf_examples/nethack/models/chaotic_dwarf.py:236-299](), [sf_examples/nethack/utils/wrappers/__init__.py:1-13]()

### NetHack Configuration

The NetHack environment factory function `make_nethack_env()` accepts numerous configuration parameters:

```python
# Key observation components
observation_keys = (
    "message",      # Game messages
    "blstats",      # Character statistics  
    "tty_chars",    # Terminal characters
    "tty_colors",   # Terminal colors
    "tty_cursor",   # Cursor position
)
```

Training example:
```bash
python -m sf_examples.nethack.train_nethack \
    --env=nethack_challenge \
    --character=mon-hum-neu-mal \
    --model=ChaoticDwarvenGPT5 \
    --experiment=nethack_monk
```

Sources: [sf_examples/nethack/nethack_env.py:46-104](), [docs/09-environment-integrations/nethack.md:16-30]()

## IsaacGym Integration

IsaacGym provides GPU-accelerated physics simulation for robotics tasks. Sample Factory's integration supports both preview3 and preview4 APIs and includes optimized configurations for various robotic environments.

### Supported IsaacGym Environments

| Environment | Description | Default Configuration |
|-------------|-------------|----------------------|
| `Ant` | Quadruped locomotion | 4-layer MLP encoder |
| `Humanoid` | Humanoid locomotion | 3-layer encoder, higher value loss coeff |
| `Anymal` | Quadruped robot | Long training (1.3B steps) |
| `AnymalTerrain` | Terrain navigation | Exploration loss enabled |
| `ShadowHand` | Dexterous manipulation | 4-layer encoder, higher learning rate |
| `AllegroHand` | Hand manipulation | LSTM variants available |
| `BallBalance` | Ball balancing task | Smaller encoder |
| `Cartpole` | Classic control | Smaller encoder |

### IsaacGym Architecture

```mermaid
graph TD
    subgraph "IsaacGym Integration"
        IGE_TASK["IsaacGym Task<br/>from isaacgym_task_map"]
        IGE_VEC["IsaacGymVecEnv<br/>Vectorized wrapper"]
        OBS_PROC["Observation Processing<br/>obs vs states keys"]
        ACT_CONV["Action Space Conversion<br/>convert_space()"]
    end
    
    subgraph "Hydra Configuration"
        HYDRA_CFG["Hydra Config System<br/>cfg/config.yaml"]
        TASK_CFG["Task-specific Config<br/>cfg/task/*.yaml"]
        OVERRIDES["Config Overrides<br/>ige_task_cfg_overrides()"]
    end
    
    subgraph "Device Management"
        SIM_DEV["sim_device<br/>Physics simulation"]
        RL_DEV["rl_device<br/>RL computation"]
        GRAPHICS_DEV["graphics_device_id<br/>Rendering"]
    end
    
    subgraph "Sample Factory Integration"
        MAKE_IGE["make_isaacgym_env()"]
        REG_COMP["register_isaacgym_custom_components()"]
        PARSE_CFG["parse_isaacgym_cfg()"]
    end
    
    HYDRA_CFG --> TASK_CFG
    TASK_CFG --> OVERRIDES
    OVERRIDES --> IGE_TASK
    
    IGE_TASK --> IGE_VEC
    IGE_VEC --> OBS_PROC
    IGE_VEC --> ACT_CONV
    
    SIM_DEV --> IGE_TASK
    RL_DEV --> IGE_TASK
    GRAPHICS_DEV --> IGE_TASK
    
    MAKE_IGE --> IGE_VEC
    REG_COMP --> MAKE_IGE
    PARSE_CFG --> MAKE_IGE
```

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:70-125](), [sf_examples/isaacgym_examples/train_isaacgym.py:356-375](), [sf_examples/isaacgym_examples/train_isaacgym.py:216-351]()

### IsaacGym Observation Handling

The `IsaacGymVecEnv` wrapper handles the conversion between IsaacGym's tensor-based observations and Sample Factory's expected format:

```python
# Observation key options
obs_key == "obs"     # Limited observations (real-world deployment)
obs_key == "states"  # Full state information (training with full info)
```

Training example:
```bash
python -m sf_examples.isaacgym_examples.train_isaacgym \
    --actor_worker_gpus 0 \
    --env=Ant \
    --train_for_env_steps=100000000 \
    --experiment=isaacgym_ant
```

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:27-68](), [sf_examples/isaacgym_examples/train_isaacgym.py:140-147](), [docs/09-environment-integrations/isaacgym.md:13-16]()

## Other Supported Environments

### Atari and MuJoCo

Classic RL benchmarking environments are supported through Gymnasium integration:

```bash
# Atari installation
pip install sample-factory[atari]

# MuJoCo installation  
pip install sample-factory[mujoco]
```

### PettingZoo Multi-Agent

Multi-agent environments are supported through the PettingZoo library:

```python
# Example from test suite
def make_pettingzoo_env(env_name, cfg):
    # PettingZoo environment factory
    return make_pettingzoo_env("tictactoe_v3", cfg)
```

### EnvPool

High-performance vectorized environments through EnvPool:

```bash
pip install sample-factory[envpool]
```

Sources: [.github/workflows/test-ci.yml:34](), [.github/workflows/test-ci.yml:78](), [tests/envs/pettingzoo/test_pettingzoo.py:25-26]()

## Installation Patterns

### Environment-Specific Installation

Each environment family has its own optional dependency group:

```bash
# Individual environments
pip install sample-factory[nethack]
pip install sample-factory[atari]  
pip install sample-factory[mujoco]
pip install sample-factory[pettingzoo]
pip install sample-factory[envpool]

# Multiple environments
pip install sample-factory[atari,mujoco,pettingzoo]
```

### External Dependencies

Some environments require external installation:

- **IsaacGym**: Download from NVIDIA, install IsaacGymEnvs separately
- **VizDoom**: Requires ViZDoom library installation
- **NetHack**: Requires NLE (NetHack Learning Environment)

Sources: [docs/09-environment-integrations/nethack.md:5-9](), [docs/09-environment-integrations/isaacgym.md:4-7](), [.github/workflows/test-ci.yml:34]()

## Common Usage Patterns

### Training Scripts

Each environment family provides dedicated training scripts:

```bash
# NetHack
python -m sf_examples.nethack.train_nethack --env=nethack_challenge

# IsaacGym  
python -m sf_examples.isaacgym_examples.train_isaacgym --env=Ant

# Generic Gym environments
python -m sf_examples.train_gym_env --env=CartPole-v1
```

### Evaluation Scripts

Corresponding evaluation scripts for testing trained models:

```bash
# NetHack evaluation
python -m sf_examples.nethack.enjoy_nethack --experiment=my_experiment

# Fast evaluation variant
python -m sf_examples.nethack.fast_eval_nethack --sample_env_episodes=128
```

Sources: [docs/09-environment-integrations/nethack.md:32-42](), [docs/09-environment-integrations/isaacgym.md:13-16]()

---

# Page: Custom Environments

# Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/utils/make_env.py](sample_factory/algo/utils/make_env.py)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/isaacgym_examples/experiments/isaacgym_runs.py](sf_examples/isaacgym_examples/experiments/isaacgym_runs.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/envs/dmlab/test_dmlab.py](tests/envs/dmlab/test_dmlab.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This page covers how to create and integrate custom environments with Sample Factory. It focuses on implementing the required interfaces, registering environments, and understanding how the wrapper system standardizes environment data flow.

For information about using built-in environments like NetHack or IsaacGym, see [Built-in Environments](#5.2). For the underlying environment system architecture, see [Environment System](#5.1).

## Basic Custom Environment Creation

Custom environments in Sample Factory inherit from `gymnasium.Env` and follow standard Gymnasium conventions while supporting additional Sample Factory-specific features.

### Core Environment Structure

A minimal custom environment implements the standard Gymnasium interface:

```python
class CustomEnv(gym.Env):
    def __init__(self, full_env_name, cfg, render_mode=None):
        self.observation_space = gym.spaces.Box(...)  
        self.action_space = gym.spaces.Discrete(...)
        
    def reset(self, **kwargs):
        return observation, info_dict
        
    def step(self, action):
        return observation, reward, terminated, truncated, info_dict
```

The environment constructor receives three parameters: `full_env_name` (the registered environment name), `cfg` (the full configuration object), and optional `render_mode`.

**Environment Factory Function**

Environments are created through factory functions that match this signature:

```python
def make_custom_env_func(full_env_name, cfg=None, _env_config=None, render_mode=None):
    return CustomEnv(full_env_name, cfg, render_mode=render_mode)
```

Sources: [sf_examples/train_custom_env_custom_model.py:30-75](), [sf_examples/train_custom_multi_env.py:26-127]()

### Environment Registration and Configuration

Environments must be registered with the system and can include custom command-line parameters:

```mermaid
graph TB
    subgraph "Registration Process"
        REG_FUNC["register_custom_components()"]
        ENV_REG["register_env(name, factory_func)"]
        MODEL_REG["global_model_factory().register_encoder_factory()"]
    end
    
    subgraph "Configuration System"
        PARSER["add_extra_params_func(parser)"]
        DEFAULTS["override_default_params(parser)"]
        PARSE["parse_custom_args()"]
    end
    
    subgraph "Main Entry Point"
        MAIN["main()"]
        RUN_RL["run_rl(cfg)"]
    end
    
    REG_FUNC --> ENV_REG
    REG_FUNC --> MODEL_REG
    
    PARSER --> PARSE
    DEFAULTS --> PARSE
    
    MAIN --> REG_FUNC
    MAIN --> PARSE
    MAIN --> RUN_RL
```

The registration follows this pattern:

```python
def register_custom_components():
    register_env("my_custom_env_v1", make_custom_env_func)
    global_model_factory().register_encoder_factory(make_custom_encoder)

def add_extra_params_func(parser):
    parser.add_argument("--custom_env_episode_len", default=1000, type=int)
    parser.add_argument("--custom_env_num_actions", default=10, type=int)
```

Sources: [sf_examples/train_custom_env_custom_model.py:134-157](), [sf_examples/train_custom_multi_env.py:138-161]()

## Multi-Agent Environment Support

Multi-agent environments require specific attributes and return formats to work with Sample Factory's batched sampling system.

### Multi-Agent Environment Structure

Multi-agent environments set two required attributes and return data as lists or arrays:

```python
class CustomMultiEnv(gym.Env):
    def __init__(self, full_env_name, cfg, render_mode=None):
        self.num_agents = 2  # Required: number of agents
        self.is_multiagent = True  # Required: multi-agent flag
        
    def reset(self, **kwargs):
        observations = [obs_agent_0, obs_agent_1]  # List of observations
        infos = [info_agent_0, info_agent_1]      # List of info dicts
        return observations, infos
        
    def step(self, actions):
        observations = [obs_agent_0, obs_agent_1]
        rewards = [reward_agent_0, reward_agent_1] 
        terminated = [term_agent_0, term_agent_1]
        truncated = [trunc_agent_0, trunc_agent_1]
        infos = [info_agent_0, info_agent_1]
        return observations, rewards, terminated, truncated, infos
```

### Agent Activity and Auto-Reset

Multi-agent environments support inactive agents through the `is_active` field in info dictionaries and must auto-reset when episodes end:

```python
def step(self, actions):
    # Handle inactive agents
    for agent_idx in range(self.num_agents):
        infos[agent_idx]["is_active"] = self.inactive_steps[agent_idx] <= 0
        if not infos[agent_idx]["is_active"]:
            rewards[agent_idx] = 0
    
    # Auto-reset on episode end
    if time_out:
        obs, infos = self.reset()  # Multi-agent environments must auto-reset
    
    return obs, rewards, terminated, truncated, infos
```

Sources: [sf_examples/train_custom_multi_env.py:26-127]()

## Environment Wrapper System

Sample Factory automatically wraps environments to standardize data formats and enable batched processing. Understanding this system helps when debugging custom environments.

### Wrapper Detection and Application

The wrapper system detects environment characteristics and applies appropriate wrappers:

```mermaid
graph TB
    RAW_ENV["Raw Custom Environment"]
    
    subgraph "Multi-Agent Detection"
        IS_MULTI["is_multiagent_env()"]
        GET_INFO["get_multiagent_info()"]
    end
    
    subgraph "Batched Wrappers"
        DICT_OBS["BatchedDictObservationsWrapper"]
        MULTI_WRAP["BatchedMultiAgentWrapper"] 
        LIST_DICT["BatchedListToDictWrapper"]
        VEC_ENV["BatchedVecEnv"]
    end
    
    subgraph "Non-Batched Wrappers"
        NON_DICT["NonBatchedDictObservationsWrapper"]
        NON_MULTI["NonBatchedMultiAgentWrapper"]
        NON_VEC["NonBatchedVecEnv"]
    end
    
    RAW_ENV --> IS_MULTI
    IS_MULTI --> GET_INFO
    
    GET_INFO --> DICT_OBS
    DICT_OBS --> MULTI_WRAP
    MULTI_WRAP --> LIST_DICT
    LIST_DICT --> VEC_ENV
    
    GET_INFO --> NON_DICT
    NON_DICT --> NON_MULTI
    NON_MULTI --> NON_VEC
```

### Data Format Transformation

The wrapper system transforms data through several stages:

| Wrapper Class | Input Format | Output Format | Purpose |
|---------------|--------------|---------------|---------|
| `BatchedDictObservationsWrapper` | Any observation | `dict(obs=observation)` | Standardize to dict format |
| `BatchedMultiAgentWrapper` | Single-agent dict obs | Dict of lists | Convert to multi-agent format |
| `BatchedListToDictWrapper` | List of dicts | Dict of lists | Reorganize multi-agent data |
| `BatchedVecEnv` | Dict of lists/arrays | Dict of tensors | Convert to PyTorch tensors |

The transformation process handles type detection automatically:

```python
def _get_convert_func(x):
    if isinstance(x, Tensor):
        return lambda x_: x_  # No conversion needed
    elif isinstance(x, np.ndarray):
        return lambda x_: torch.from_numpy(x_)
    elif isinstance(x, (list, tuple)):
        return lambda x_: torch.tensor(np.array(x_))
```

Sources: [sample_factory/algo/utils/make_env.py:36-383]()

## Advanced Environment Interfaces

Sample Factory provides optional interfaces for advanced environment features like reward shaping and training information sharing.

### RewardShapingInterface

Environments can implement `RewardShapingInterface` to support dynamic reward modification:

```python
class CustomEnv(gym.Env, RewardShapingInterface):
    def __init__(self, full_env_name, cfg, render_mode=None):
        self.reward_shaping = dict(action_rew_coeff=0.01)
    
    def get_default_reward_shaping(self):
        return self.reward_shaping
        
    def set_reward_shaping(self, reward_shaping, agent_idx):
        if isinstance(agent_idx, int):
            agent_idx = slice(agent_idx, agent_idx + 1)
        for idx in range(agent_idx.start, agent_idx.stop):
            self.reward_shaping[idx] = reward_shaping
```

### TrainingInfoInterface

The `TrainingInfoInterface` allows environments to receive training progress information:

```python
class CustomEnv(gym.Env, TrainingInfoInterface):
    def __init__(self, full_env_name, cfg, render_mode=None):
        TrainingInfoInterface.__init__(self)
        
    def set_training_info(self, training_info):
        # Use training info to adapt environment difficulty, etc.
        pass
```

Sources: [sf_examples/train_custom_env_custom_model.py:29-72](), [sf_examples/train_custom_multi_env.py:26-121]()

## Environment Factory Functions

The system uses factory functions to create environments with proper configuration and initialization:

```mermaid
graph LR
    subgraph "Factory Function Flow"
        MAKE_BATCHED["make_env_func_batched()"]
        MAKE_NON_BATCHED["make_env_func_non_batched()"]
        CREATE_ENV["create_env()"]
        USER_FACTORY["Custom Factory Function"]
    end
    
    subgraph "Configuration"
        CFG["cfg"]
        ENV_CONFIG["env_config"]
        RENDER_MODE["render_mode"]
    end
    
    subgraph "Wrapper Application"
        BATCHED_VEC["BatchedVecEnv"]
        NON_BATCHED_VEC["NonBatchedVecEnv"]
    end
    
    CFG --> MAKE_BATCHED
    ENV_CONFIG --> MAKE_BATCHED
    RENDER_MODE --> MAKE_BATCHED
    
    CFG --> MAKE_NON_BATCHED
    ENV_CONFIG --> MAKE_NON_BATCHED  
    RENDER_MODE --> MAKE_NON_BATCHED
    
    MAKE_BATCHED --> CREATE_ENV
    MAKE_NON_BATCHED --> CREATE_ENV
    CREATE_ENV --> USER_FACTORY
    
    USER_FACTORY --> BATCHED_VEC
    USER_FACTORY --> NON_BATCHED_VEC
```

Factory functions receive standardized parameters and return wrapped environments:

- `cfg`: Complete configuration object with all parameters
- `env_config`: Environment-specific configuration (usually None for custom envs)  
- `render_mode`: Optional rendering mode for visualization

Sources: [sample_factory/algo/utils/make_env.py:338-383]()

## Testing Custom Environments

Sample Factory includes testing utilities for validating custom environments:

### Test Structure Example

```python
def default_multi_cfg(env_name="my_custom_multi_env_v1", parse_args_func=parse_custom_args):
    cfg, eval_cfg = default_test_cfg(env_name, parse_args_func)
    cfg.num_policies = 2  # Multi-agent specific
    return cfg, eval_cfg

def run_test_env_multi(cfg, eval_cfg, **kwargs):
    return run_test_env(
        cfg, eval_cfg,
        register_custom_components_func=register_custom_components,
        env_name="my_custom_multi_env_v1",
        **kwargs
    )

@pytest.mark.parametrize("async_rl", [False, True])
@pytest.mark.parametrize("batched_sampling", [False, True]) 
def test_sanity(self, async_rl, train_steps, batched_sampling):
    cfg, eval_cfg = default_multi_cfg()
    cfg.async_rl = async_rl
    cfg.batched_sampling = batched_sampling
    run_test_env_multi(cfg, eval_cfg, expected_reward_at_least=-6)
```

Tests validate environments work with different sampling modes (`batched_sampling`) and training modes (`async_rl`).

Sources: [tests/examples/test_example_multi.py:1-61]()

---

# Page: Evaluation and Monitoring

# Evaluation and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [sample_factory/algo/sampling/evaluation_sampling_api.py](sample_factory/algo/sampling/evaluation_sampling_api.py)
- [sample_factory/algo/sampling/stats.py](sample_factory/algo/sampling/stats.py)
- [sample_factory/algo/sampling/sync_sampling_api.py](sample_factory/algo/sampling/sync_sampling_api.py)
- [sample_factory/cfg/arguments.py](sample_factory/cfg/arguments.py)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/eval.py](sample_factory/eval.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)
- [sf_examples/sampler/use_simplified_sampling_api.py](sf_examples/sampler/use_simplified_sampling_api.py)
- [tests/algo/test_learner.py](tests/algo/test_learner.py)

</details>



This page covers Sample Factory's comprehensive evaluation and monitoring capabilities, including model evaluation APIs, performance visualization, and model sharing functionality. The evaluation system enables testing trained policies, collecting performance metrics, generating videos, and sharing results through various channels.

For information about the training system that produces models to evaluate, see [Training System](#4). For details about configuration parameters, see [Configuration](#7).

## Overview

Sample Factory provides multiple pathways for evaluating trained models and monitoring their performance. The evaluation system is built around several key components that work together to provide comprehensive analysis capabilities.

```mermaid
graph TB
    subgraph "Evaluation Entry Points"
        ENJOY["enjoy.py<br/>Interactive Evaluation"]
        EVAL_PY["eval.py<br/>Batch Evaluation"] 
        CUSTOM["Custom Scripts<br/>Using APIs"]
    end
    
    subgraph "Core Evaluation APIs"
        EVAL_API["EvalSamplingAPI<br/>Asynchronous Sampling"]
        SYNC_API["SyncSamplingAPI<br/>Synchronous Sampling"]
        SAMPLING_LOOP["SamplingLoop<br/>Event-Driven Collection"]
    end
    
    subgraph "Model Loading & Execution"
        LOAD_STATE["load_state_dict()<br/>Checkpoint Loading"]
        ACTOR_CRITIC["ActorCritic<br/>Policy Execution"]
        ENV_MAKE["make_env()<br/>Environment Setup"]
    end
    
    subgraph "Output Generation"
        STATS["Statistics Collection<br/>Rewards, Episode Length"]
        VIDEO["Video Generation<br/>MP4 Recording"]
        METRICS["Performance Metrics<br/>FPS, Throughput"]
    end
    
    subgraph "Sharing & Export"
        HF_UTILS["HuggingFace Utils<br/>Model Cards, Upload"]
        CSV_EXPORT["CSV Export<br/>Detailed Results"]
        TENSORBOARD["TensorBoard<br/>Real-time Monitoring"]
    end
    
    ENJOY --> EVAL_API
    EVAL_PY --> EVAL_API
    CUSTOM --> SYNC_API
    CUSTOM --> EVAL_API
    
    EVAL_API --> SAMPLING_LOOP
    SYNC_API --> SAMPLING_LOOP
    
    SAMPLING_LOOP --> LOAD_STATE
    SAMPLING_LOOP --> ACTOR_CRITIC
    SAMPLING_LOOP --> ENV_MAKE
    
    ACTOR_CRITIC --> STATS
    ACTOR_CRITIC --> VIDEO
    SAMPLING_LOOP --> METRICS
    
    STATS --> HF_UTILS
    VIDEO --> HF_UTILS
    STATS --> CSV_EXPORT
    METRICS --> TENSORBOARD
    
    style ENJOY fill:#e1f5fe
    style EVAL_API fill:#f3e5f5
    style STATS fill:#e8f5e8
    style HF_UTILS fill:#fff3e0
```

Sources: [sample_factory/enjoy.py:1-293](), [sample_factory/eval.py:1-120](), [sample_factory/algo/sampling/evaluation_sampling_api.py:1-316]()

## Core Components

### Evaluation APIs

The evaluation system provides two primary APIs for different use cases:

**EvalSamplingAPI** - The main asynchronous evaluation interface that supports complex evaluation scenarios with full statistics collection. This API is used by both `enjoy.py` and `eval.py` for comprehensive model testing.

**SyncSamplingAPI** - A simplified synchronous interface for basic trajectory collection, primarily used in custom scripts and testing scenarios.

```mermaid
graph LR
    subgraph "EvalSamplingAPI Architecture"
        EVAL_API["EvalSamplingAPI<br/>Main Controller"]
        SAMPLING_LOOP["SamplingLoop<br/>Event Loop Manager"]
        BUFFER_MGR["BufferMgr<br/>Shared Memory"]
        PARAM_SERVERS["ParameterServer<br/>Model Weights"]
        LEARNERS["Learner<br/>Model Loading"]
    end
    
    subgraph "Sampling Components"
        SAMPLER["AbstractSampler<br/>Parallel/Serial"]
        ROLLOUT_WORKERS["Rollout Workers<br/>Environment Steps"]
        INFERENCE_WORKERS["Inference Workers<br/>Policy Forward Pass"]
    end
    
    EVAL_API --> SAMPLING_LOOP
    EVAL_API --> BUFFER_MGR
    EVAL_API --> PARAM_SERVERS
    EVAL_API --> LEARNERS
    
    SAMPLING_LOOP --> SAMPLER
    SAMPLER --> ROLLOUT_WORKERS
    SAMPLER --> INFERENCE_WORKERS
    
    BUFFER_MGR --> SAMPLER
    PARAM_SERVERS --> INFERENCE_WORKERS
```

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:234-316](), [sample_factory/algo/sampling/sync_sampling_api.py:16-66]()

### Statistics Collection

The evaluation system collects comprehensive statistics through a message-passing architecture:

| Statistic Type | Handler Function | Description |
|----------------|------------------|-------------|
| Episode Stats | `_episodic_stats_handler()` | Rewards, episode length, custom metrics |
| Timing Stats | `timing_msg_handler()` | FPS, throughput measurements |
| Sample Stats | `samples_stats_handler()` | Sample collection counts |

The statistics are aggregated in `policy_avg_stats` dictionaries, organized by policy ID for multi-policy scenarios.

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:144-165](), [sample_factory/algo/sampling/stats.py:14-32]()

## Evaluation Workflows

### Interactive Evaluation with enjoy.py

The `enjoy()` function provides the primary interface for interactive model evaluation:

```mermaid
graph TD
    START["enjoy() Entry Point"] --> LOAD_CFG["load_from_checkpoint()<br/>Configuration Loading"]
    LOAD_CFG --> ENV_SETUP["make_env()<br/>Environment Creation"]
    ENV_SETUP --> MODEL_SETUP["create_actor_critic()<br/>Model Instantiation"]
    MODEL_SETUP --> LOAD_WEIGHTS["load_state_dict()<br/>Checkpoint Loading"]
    
    LOAD_WEIGHTS --> EVAL_LOOP["Evaluation Loop"]
    EVAL_LOOP --> POLICY_FORWARD["actor_critic()<br/>Policy Forward Pass"]
    POLICY_FORWARD --> ENV_STEP["env.step()<br/>Environment Interaction"]
    ENV_STEP --> RENDER["render_frame()<br/>Visual Output"]
    RENDER --> STATS_COLLECT["Statistics Collection"]
    
    STATS_COLLECT --> EPISODE_CHECK{"Episode Complete?"}
    EPISODE_CHECK -->|No| POLICY_FORWARD
    EPISODE_CHECK -->|Yes| EPISODE_STATS["Episode Statistics<br/>Reward, Length"]
    
    EPISODE_STATS --> MAX_CHECK{"Max Episodes<br/>Reached?"}
    MAX_CHECK -->|No| POLICY_FORWARD
    MAX_CHECK -->|Yes| VIDEO_GEN["generate_replay_video()<br/>Optional Video Creation"]
    
    VIDEO_GEN --> HF_UPLOAD["HuggingFace Upload<br/>Optional Model Sharing"]
    HF_UPLOAD --> END["Return Results"]
```

Sources: [sample_factory/enjoy.py:103-293]()

### Batch Evaluation with eval.py

The `generate_trajectories()` function provides automated batch evaluation for collecting large datasets:

```mermaid
graph LR
    subgraph "Batch Evaluation Flow"
        GEN_TRAJ["generate_trajectories()"] --> INIT_SAMPLER["EvalSamplingAPI.init()"]
        INIT_SAMPLER --> START_SAMPLING["sampler.start()"]
        START_SAMPLING --> COLLECT_LOOP["Collection Loop"]
        
        COLLECT_LOOP --> EPISODE_COUNT{"Episodes <br/> Target?"}
        EPISODE_COUNT -->|No| COLLECT_LOOP
        EPISODE_COUNT -->|Yes| STOP_SAMPLER["sampler.stop()"]
        
        STOP_SAMPLER --> PRINT_STATS["_print_eval_summaries()"]
        PRINT_STATS --> SAVE_CSV["_save_eval_results()"]
    end
    
    subgraph "Monitoring"
        FPS_STATS["_print_fps_stats()<br/>Throughput Monitoring"]
        PROGRESS["Progress Reporting<br/>Episodes/Target"]
    end
    
    COLLECT_LOOP --> FPS_STATS
    COLLECT_LOOP --> PROGRESS
```

Sources: [sample_factory/eval.py:77-120]()

## Configuration Parameters

### Evaluation-Specific Parameters

The evaluation system supports extensive configuration through command-line parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--fps` | 0 | Rendering FPS (0 = unlimited) |
| `--eval_env_frameskip` | None | Frameskip for evaluation (overrides training frameskip) |
| `--no_render` | False | Disable visual rendering |
| `--save_video` | False | Record video during evaluation |
| `--video_frames` | 1e9 | Number of frames to record |
| `--max_num_episodes` | 1e9 | Maximum episodes to evaluate |
| `--eval_deterministic` | False | Use deterministic actions (argmax) |
| `--sample_env_episodes` | 256 | Episodes for batch evaluation |

Sources: [sample_factory/cfg/cfg.py:647-721]()

### HuggingFace Integration Parameters

| Parameter | Description |
|-----------|-------------|
| `--push_to_hub` | Enable HuggingFace Hub upload |
| `--hf_repository` | Repository ID (username/repo_name) |
| `--train_script` | Module name for training script |
| `--enjoy_script` | Module name for evaluation script |

Sources: [sample_factory/cfg/cfg.py:678-708]()

## Monitoring and Visualization

### Real-time Performance Monitoring

The evaluation system provides comprehensive performance monitoring through FPS statistics and throughput measurements:

```python
# FPS calculation in _print_fps_stats()
fps = delta_sampled / delta_time
fps_frameskip = fps * cfg.env_frameskip
```

### Video Generation

The `generate_replay_video()` function creates MP4 recordings of agent performance with automatic frame scaling and format conversion:

```mermaid
graph LR
    FRAMES["Video Frames<br/>RGB Arrays"] --> RESIZE_CHECK{"Frame Size <br/> >= 180px?"}
    RESIZE_CHECK -->|No| SCALE["cv2.resize()<br/>Scale to Minimum"]
    RESIZE_CHECK -->|Yes| FORMAT["Format Conversion"]
    SCALE --> FORMAT
    
    FORMAT --> CV2_WRITER["cv2.VideoWriter<br/>Temporary MP4"]
    CV2_WRITER --> FFMPEG["ffmpeg Conversion<br/>Final MP4"]
    FFMPEG --> OUTPUT["replay.mp4<br/>Final Video"]
```

Sources: [sample_factory/huggingface/huggingface_utils.py:13-41]()

## Model Sharing

### HuggingFace Hub Integration

Sample Factory provides comprehensive HuggingFace Hub integration for sharing trained models:

**Model Card Generation** - The `generate_model_card()` function creates detailed README.md files with:
- Model training information
- Usage instructions for downloaded models
- Performance metrics and evaluation results
- Training continuation instructions

**Repository Management** - The `push_to_hf()` function handles:
- Repository creation on HuggingFace Hub
- File upload with proper metadata
- Model versioning and updates

Sources: [sample_factory/huggingface/huggingface_utils.py:43-147](), [sample_factory/huggingface/push_to_hub.py:10-61]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [sample_factory/algo/sampling/evaluation_sampling_api.py](sample_factory/algo/sampling/evaluation_sampling_api.py)
- [sample_factory/algo/sampling/stats.py](sample_factory/algo/sampling/stats.py)
- [sample_factory/algo/sampling/sync_sampling_api.py](sample_factory/algo/sampling/sync_sampling_api.py)
- [sample_factory/cfg/arguments.py](sample_factory/cfg/arguments.py)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/eval.py](sample_factory/eval.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)
- [sf_examples/sampler/use_simplified_sampling_api.py](sf_examples/sampler/use_simplified_sampling_api.py)
- [tests/algo/test_learner.py](tests/algo/test_learner.py)

</details>



This page covers the system for evaluating trained Sample Factory models. Model evaluation in Sample Factory allows you to test trained policies, collect performance statistics, generate videos, and share results. For information about training models, see [Training System](#4). For monitoring during training, see [Monitoring and Logging](#6.2).

## Evaluation Methods

Sample Factory provides multiple approaches for model evaluation, each suited for different use cases:

### Direct Evaluation with enjoy.py

The `enjoy.py` script provides the primary interface for evaluating trained models with visual rendering and interactive features.

### Programmatic Evaluation APIs

The `eval.py` module and `EvalSamplingAPI` provide programmatic interfaces for automated evaluation, batch processing, and integration into larger workflows.

### HuggingFace Integration

Models can be evaluated and automatically uploaded to HuggingFace Hub with performance metrics and demonstration videos.

## System Architecture

```mermaid
graph TB
    subgraph "Evaluation Entry Points"
        ENJOY["enjoy.py<br/>Interactive Evaluation"]
        EVAL_PY["eval.py<br/>Programmatic Evaluation"] 
        HF_SCRIPTS["HuggingFace Scripts<br/>Model Sharing"]
    end
    
    subgraph "Core Evaluation Components"
        EVAL_API["EvalSamplingAPI<br/>Trajectory Collection"]
        SAMPLING_LOOP["SamplingLoop<br/>Episode Management"]
        LOAD_STATE["load_state_dict()<br/>Model Loading"]
    end
    
    subgraph "Environment & Execution"
        MAKE_ENV["make_env()<br/>Environment Creation"]
        ACTOR_CRITIC["ActorCritic<br/>Policy Model"]
        ENV_LOOP["Episode Execution Loop<br/>Action Generation"]
    end
    
    subgraph "Output & Analysis"
        STATS["Statistics Collection<br/>Rewards & Metrics"]
        VIDEO["Video Recording<br/>render_frame()"]
        HF_UPLOAD["HuggingFace Upload<br/>Model Cards & Videos"]
        CSV_OUTPUT["CSV Export<br/>Performance Data"]
    end
    
    ENJOY --> LOAD_STATE
    ENJOY --> MAKE_ENV
    ENJOY --> ENV_LOOP
    ENJOY --> VIDEO
    ENJOY --> HF_UPLOAD
    
    EVAL_PY --> EVAL_API
    EVAL_API --> SAMPLING_LOOP
    SAMPLING_LOOP --> MAKE_ENV
    SAMPLING_LOOP --> STATS
    
    LOAD_STATE --> ACTOR_CRITIC
    MAKE_ENV --> ENV_LOOP
    ACTOR_CRITIC --> ENV_LOOP
    ENV_LOOP --> STATS
    ENV_LOOP --> VIDEO
    
    STATS --> CSV_OUTPUT
    VIDEO --> HF_UPLOAD
    
    style ENJOY fill:#e1f5fe
    style EVAL_API fill:#f3e5f5
    style STATS fill:#e8f5e8
    style HF_UPLOAD fill:#fff3e0
```

Sources: [sample_factory/enjoy.py:1-293](), [sample_factory/eval.py:1-120](), [sample_factory/algo/sampling/evaluation_sampling_api.py:234-316]()

## Evaluation Configuration

Evaluation behavior is controlled through command-line parameters and configuration objects. Key evaluation parameters are defined in the configuration system.

### Core Evaluation Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--fps` | 0 | Target rendering FPS (0 = unlimited) |
| `--eval_env_frameskip` | None | Frameskip for evaluation (overrides training frameskip) |
| `--no_render` | False | Disable environment rendering |
| `--eval_deterministic` | False | Use deterministic actions (argmax) vs sampling |
| `--max_num_frames` | 1e9 | Maximum frames to evaluate |
| `--max_num_episodes` | 1e9 | Maximum episodes to evaluate |
| `--policy_index` | 0 | Which policy to evaluate (multi-policy training) |

### Video and Recording Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--save_video` | False | Save video instead of rendering |
| `--video_frames` | 1e9 | Number of frames to record |
| `--video_name` | None | Custom video filename |

### HuggingFace Integration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--push_to_hub` | False | Upload to HuggingFace Hub |
| `--hf_repository` | None | HuggingFace repository ID |
| `--train_script` | None | Training script module name |
| `--enjoy_script` | None | Evaluation script module name |

Sources: [sample_factory/cfg/cfg.py:647-722]()

## Model Loading Process

```mermaid
graph TD
    START["Evaluation Start"] --> LOAD_CFG["load_from_checkpoint()<br/>Load Configuration"]
    LOAD_CFG --> CREATE_ENV["make_env()<br/>Create Environment"]
    CREATE_ENV --> CREATE_AC["create_actor_critic()<br/>Initialize Model"]
    CREATE_AC --> LOAD_WEIGHTS["load_state_dict()<br/>Load Model Weights"]
    
    LOAD_WEIGHTS --> GET_CHECKPOINTS["Learner.get_checkpoints()<br/>Find Checkpoint Files"]
    GET_CHECKPOINTS --> LOAD_CHECKPOINT["Learner.load_checkpoint()<br/>Load State Dict"]
    LOAD_CHECKPOINT --> SET_EVAL["actor_critic.eval()<br/>Set Evaluation Mode"]
    
    SET_EVAL --> DEVICE["model_to_device()<br/>Move to GPU/CPU"]
    DEVICE --> READY["Model Ready for Evaluation"]
    
    style LOAD_CFG fill:#e1f5fe
    style CREATE_AC fill:#f3e5f5
    style LOAD_WEIGHTS fill:#e8f5e8
    style READY fill:#fff3e0
```

The model loading process retrieves saved checkpoints and initializes the policy for evaluation. The `load_state_dict()` function handles checkpoint discovery and loading.

Sources: [sample_factory/enjoy.py:92-101](), [sample_factory/cfg/arguments.py:227-261]()

## Episode Execution Loop

The core evaluation loop executes episodes and collects performance data. The main execution happens in the `enjoy()` function's main loop.

```mermaid
graph TD
    RESET["env.reset()<br/>Initialize Episode"] --> PREP_OBS["prepare_and_normalize_obs()<br/>Process Observations"]
    PREP_OBS --> POLICY_FORWARD["actor_critic()<br/>Forward Pass"]
    POLICY_FORWARD --> ACTION_SELECT["Action Selection<br/>Sample or Deterministic"]
    
    ACTION_SELECT --> RENDER["render_frame()<br/>Visualization"]
    RENDER --> ENV_STEP["env.step()<br/>Execute Action"]
    ENV_STEP --> UPDATE_STATS["Update Episode Stats<br/>Rewards & Length"]
    
    UPDATE_STATS --> CHECK_DONE["Check Episode Done"]
    CHECK_DONE -->|Continue| PREP_OBS
    CHECK_DONE -->|Done| EPISODE_END["Episode Complete<br/>Log Statistics"]
    
    EPISODE_END --> CHECK_MAX["Check Max Episodes/Frames"]
    CHECK_MAX -->|Continue| RESET
    CHECK_MAX -->|Complete| FINISH["Evaluation Complete"]
    
    subgraph "Action Selection Modes"
        SAMPLE["Stochastic Sampling<br/>policy_outputs['actions']"]
        DETERMINISTIC["Deterministic<br/>argmax_actions()"]
    end
    
    ACTION_SELECT --> SAMPLE
    ACTION_SELECT --> DETERMINISTIC
    
    style RESET fill:#e1f5fe
    style POLICY_FORWARD fill:#f3e5f5
    style ENV_STEP fill:#e8f5e8
    style FINISH fill:#fff3e0
```

The loop supports both stochastic and deterministic action selection, configurable rendering, and comprehensive statistics collection.

Sources: [sample_factory/enjoy.py:159-267](), [sample_factory/algo/utils/action_distributions.py:12]()

## Statistics and Metrics Collection

Sample Factory collects comprehensive evaluation statistics during episode execution.

### Episode-Level Statistics

- **Episode Rewards**: Total reward per episode
- **True Objectives**: Environment-specific objective values
- **Episode Length**: Number of steps per episode
- **Custom Statistics**: Environment-specific metrics from `info` dicts

### Aggregated Statistics

- **Running Averages**: Mean rewards over last N episodes
- **Min/Max Values**: Extreme performance values
- **Standard Deviations**: Performance variability measures

```mermaid
graph LR
    subgraph "Statistics Collection Flow"
        EPISODE["Episode Completion"] --> EXTRACT["Extract Metrics<br/>Reward, Length, Info"]
        EXTRACT --> DEQUE["episode_rewards deque<br/>true_objectives deque"]
        DEQUE --> AGGREGATE["Calculate Averages<br/>np.mean()"]
        AGGREGATE --> LOG["Log Statistics<br/>Console Output"]
    end
    
    subgraph "Output Formats"
        CONSOLE["Console Logging<br/>Real-time Display"]
        CSV["CSV Export<br/>Structured Data"]
        HF_METRICS["HuggingFace Metrics<br/>Model Cards"]
    end
    
    LOG --> CONSOLE
    AGGREGATE --> CSV
    AGGREGATE --> HF_METRICS
    
    style EXTRACT fill:#e1f5fe
    style AGGREGATE fill:#f3e5f5
    style CSV fill:#e8f5e8
```

Sources: [sample_factory/enjoy.py:138-258](), [sample_factory/eval.py:30-75]()

## EvalSamplingAPI for Programmatic Evaluation

The `EvalSamplingAPI` provides a programmatic interface for evaluation without rendering or user interaction.

### API Components

```mermaid
graph TB
    subgraph "EvalSamplingAPI Structure"
        API["EvalSamplingAPI<br/>Main Interface"]
        LOOP["SamplingLoop<br/>Event Loop Management"]
        SAMPLER["Sampler Components<br/>Data Collection"]
    end
    
    subgraph "Supporting Infrastructure"
        BUFFER_MGR["BufferMgr<br/>Memory Management"]
        PARAM_SERVER["ParameterServer<br/>Model Weights"]
        LEARNERS["Learner Objects<br/>Model Loading"]
    end
    
    subgraph "Data Collection"
        TRAJECTORIES["Trajectory Collection<br/>Episode Data"]
        CALLBACKS["Callback System<br/>_on_new_trajectories()"]
        STATS_AGG["Statistics Aggregation<br/>policy_avg_stats"]
    end
    
    API --> LOOP
    API --> BUFFER_MGR
    API --> PARAM_SERVER
    API --> LEARNERS
    
    LOOP --> SAMPLER
    SAMPLER --> TRAJECTORIES
    TRAJECTORIES --> CALLBACKS
    CALLBACKS --> STATS_AGG
    
    style API fill:#e1f5fe
    style LOOP fill:#f3e5f5
    style STATS_AGG fill:#e8f5e8
```

### Key API Methods

| Method | Purpose |
|--------|---------|
| `init()` | Initialize buffers, models, and sampling infrastructure |
| `start()` | Begin trajectory collection |
| `stop()` | Stop collection and return status |
| `eval_stats` | Access collected statistics |
| `eval_episodes` | Access episode-level data |

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:234-316](), [sample_factory/eval.py:77-119]()

## Video Recording and Visualization

Sample Factory supports recording demonstration videos during evaluation for analysis and sharing.

### Video Generation Process

```mermaid
graph TD
    SETUP["Video Setup<br/>render_mode='rgb_array'"] --> COLLECT["Frame Collection<br/>env.render()"]
    COLLECT --> STORE["video_frames.append()<br/>Frame Storage"]
    STORE --> CHECK["Check Frame Limit<br/>cfg.video_frames"]
    
    CHECK -->|Continue| COLLECT
    CHECK -->|Complete| GENERATE["generate_replay_video()<br/>Video Creation"]
    
    GENERATE --> RESIZE["Frame Resizing<br/>MIN_FRAME_SIZE check"]
    RESIZE --> ENCODE["Video Encoding<br/>cv2.VideoWriter + ffmpeg"]
    ENCODE --> SAVE["Save to Experiment Dir<br/>replay.mp4"]
    
    subgraph "Video Configuration"
        FPS_CONFIG["cfg.fps<br/>Frame Rate"]
        SIZE_CONFIG["cfg.video_name<br/>Filename"]
        FRAMES_CONFIG["cfg.video_frames<br/>Duration Limit"]
    end
    
    SETUP --> FPS_CONFIG
    SETUP --> SIZE_CONFIG
    SETUP --> FRAMES_CONFIG
    
    style SETUP fill:#e1f5fe
    style GENERATE fill:#f3e5f5
    style SAVE fill:#e8f5e8
```

Video recording automatically handles frame resizing, encoding, and optimization for sharing platforms.

Sources: [sample_factory/enjoy.py:58-82](), [sample_factory/huggingface/huggingface_utils.py:13-41]()

## HuggingFace Integration

Model evaluation can automatically generate and upload results to HuggingFace Hub for sharing and documentation.

### Model Card Generation

The system generates comprehensive model cards with evaluation metrics and usage instructions:

- **Performance Metrics**: Mean and standard deviation of rewards
- **Training Information**: Algorithm and environment details
- **Usage Instructions**: Commands for running and continuing training
- **Metadata**: Library tags and evaluation results

### Upload Process

```mermaid
graph TD
    EVAL_COMPLETE["Evaluation Complete"] --> GENERATE_CARD["generate_model_card()<br/>Create README.md"]
    GENERATE_CARD --> COLLECT_METRICS["Collect Reward Statistics<br/>np.mean(), np.std()"]
    COLLECT_METRICS --> CREATE_METADATA["Create HF Metadata<br/>repocard.metadata_eval_result()"]
    
    CREATE_METADATA --> UPLOAD_START["push_to_hf()<br/>Upload Process"]
    UPLOAD_START --> CREATE_REPO["HfApi().create_repo()<br/>Repository Creation"]
    CREATE_REPO --> UPLOAD_FILES["upload_folder()<br/>Files Transfer"]
    UPLOAD_FILES --> COMPLETE["Upload Complete<br/>Model Available"]
    
    style GENERATE_CARD fill:#e1f5fe
    style COLLECT_METRICS fill:#f3e5f5
    style UPLOAD_FILES fill:#e8f5e8
    style COMPLETE fill:#fff3e0
```

Sources: [sample_factory/huggingface/huggingface_utils.py:43-138](), [sample_factory/enjoy.py:278-288]()

## Usage Examples

### Basic Model Evaluation

```bash
python -m sample_factory.enjoy --env=CartPole-v1 --experiment=my_experiment --max_num_episodes=100
```

### Video Recording with HuggingFace Upload

```bash
python -m sample_factory.enjoy --env=CartPole-v1 --experiment=my_experiment \
    --save_video --no_render --max_num_episodes=10 \
    --push_to_hub --hf_repository=username/model_name
```

### Programmatic Evaluation

```python
from sample_factory.eval import do_eval
from sample_factory.cfg.arguments import parse_sf_args

parser, cfg = parse_sf_args(evaluation=True)
cfg.sample_env_episodes = 1000
status = do_eval(cfg)
```

Sources: [sample_factory/enjoy.py:103-292](), [sample_factory/eval.py:113-119]()

---

# Page: Monitoring and Logging

# Monitoring and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)
- [setup.py](setup.py)

</details>



This document covers Sample Factory's comprehensive monitoring and logging system, including Tensorboard and Weights & Biases (WandB) integration, performance tracking, and metrics collection. This system provides real-time visibility into training progress, system performance, and experiment management.

For information about model evaluation and testing, see [Model Evaluation](#6.1). For sharing models and results via HuggingFace Hub, see [Model Sharing](#6.3).

## Overview

Sample Factory provides a multi-layered monitoring approach that captures training metrics, system performance, and experiment metadata. The system integrates with popular ML experiment tracking platforms and provides configurable logging for both development and production scenarios.

## Core Monitoring Systems

### Tensorboard Integration

Sample Factory includes built-in Tensorboard support for visualizing training metrics, loss curves, and system performance data.

```mermaid
graph TB
    subgraph "Training Process"
        LEARNER["Learner<br/>Policy Updates"]
        SAMPLER["Sampler<br/>Data Collection"]
        RUNNER["Runner<br/>Orchestration"]
    end
    
    subgraph "Monitoring Infrastructure"
        TB_WRITER["tensorboard.SummaryWriter<br/>Metrics Collection"]
        TB_LOGS["Tensorboard Logs<br/>.summary directory"]
        TB_SERVER["Tensorboard Server<br/>Web Interface"]
    end
    
    subgraph "Configuration"
        CFG_ARGS["cfg.experiment_summaries_interval<br/>cfg.flush_summaries_interval<br/>cfg.summaries_use_frameskip"]
        SUMMARY_DIR["summaries_dir()<br/>experiment_dir()/.summary"]
    end
    
    LEARNER --> TB_WRITER
    SAMPLER --> TB_WRITER
    RUNNER --> TB_WRITER
    
    TB_WRITER --> TB_LOGS
    TB_LOGS --> TB_SERVER
    
    CFG_ARGS --> TB_WRITER
    SUMMARY_DIR --> TB_LOGS
    
    style TB_WRITER fill:#e8f5e8
    style TB_LOGS fill:#f3e5f5
    style TB_SERVER fill:#e1f5fe
```

**Tensorboard Monitoring Flow**

Sources: [sample_factory/cfg/cfg.py:410-432](), [sample_factory/utils/utils.py:415-416](), [setup.py:61-62]()

### WandB Integration

Weights & Biases integration provides cloud-based experiment tracking with advanced visualization and collaboration features.

```mermaid
graph LR
    subgraph "WandB Configuration"
        WANDB_ARGS["add_wandb_args()<br/>--with_wandb<br/>--wandb_user<br/>--wandb_project<br/>--wandb_group"]
        WANDB_DIR["wandb_dir()<br/>cfg.wandb_dir"]
    end
    
    subgraph "Training Components"
        TRAINING["Training Loop<br/>Metrics Generation"]
        EVAL["Evaluation<br/>Performance Metrics"]
    end
    
    subgraph "WandB Platform"
        WANDB_API["WandB API<br/>Cloud Upload"]
        WANDB_UI["WandB Web UI<br/>Visualization"]
    end
    
    WANDB_ARGS --> TRAINING
    WANDB_DIR --> WANDB_API
    TRAINING --> WANDB_API
    EVAL --> WANDB_API
    WANDB_API --> WANDB_UI
    
    style WANDB_ARGS fill:#e8f5e8
    style WANDB_API fill:#f3e5f5
    style WANDB_UI fill:#e1f5fe
```

**WandB Integration Architecture**

Sources: [sample_factory/cfg/cfg.py:723-749](), [sample_factory/utils/utils.py:405-406](), [setup.py:69]()

## Logging Configuration

### File and Console Logging

Sample Factory provides flexible logging configuration supporting both file-based and console output with structured formatting.

```mermaid
graph TB
    subgraph "Logging Configuration"
        LOG_SETUP["log = logging.getLogger('rl')<br/>ColoredFormatter<br/>StreamHandler"]
        FILE_LOGGER["init_file_logger()<br/>FileHandler<br/>sf_log.txt"]
    end
    
    subgraph "Configuration Parameters"
        LOG_ARGS["--log_to_file<br/>--experiment_summaries_interval<br/>--heartbeat_interval"]
        EXP_DIR["experiment_dir()<br/>cfg.train_dir/experiment"]
    end
    
    subgraph "Logging Utilities"
        LOG_UTILS["log_every_n()<br/>debug_log_every_n()<br/>static_vars()"]
        LOG_OUTPUT["Console Output<br/>File Output<br/>sf_log.txt"]
    end
    
    LOG_ARGS --> LOG_SETUP
    LOG_ARGS --> FILE_LOGGER
    EXP_DIR --> FILE_LOGGER
    
    LOG_SETUP --> LOG_OUTPUT
    FILE_LOGGER --> LOG_OUTPUT
    LOG_UTILS --> LOG_OUTPUT
    
    style LOG_SETUP fill:#e8f5e8
    style FILE_LOGGER fill:#f3e5f5
    style LOG_OUTPUT fill:#e1f5fe
```

**Logging System Architecture**

Sources: [sample_factory/utils/utils.py:24-77](), [sample_factory/cfg/cfg.py:402-407](), [sample_factory/utils/utils.py:479-497]()

### Heartbeat and Health Monitoring

The system includes heartbeat monitoring to detect stuck processes and ensure system health during distributed training.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `heartbeat_interval` | 20 | Seconds between heartbeat signals |
| `heartbeat_reporting_interval` | 180 | Seconds between heartbeat checks |
| `experiment_summaries_interval` | 10 | Seconds between summary writes |
| `flush_summaries_interval` | 30 | Seconds between summary flushes |

Sources: [sample_factory/cfg/cfg.py:434-445]()

## Performance Monitoring

### System Resource Tracking

Sample Factory monitors system resources including memory consumption, disk space, and process health.

```mermaid
graph LR
    subgraph "System Monitoring"
        MEM_MON["memory_consumption_mb()<br/>psutil.Process()"]
        DISK_MON["get_free_disk_space_mb()<br/>os.statvfs()"]
        PROC_MON["list_child_processes()<br/>kill_processes()"]
    end
    
    subgraph "Process Management"
        CPU_AFF["set_process_cpu_affinity()<br/>cores_for_worker_process()"]
        GPU_UTILS["set_gpus_for_process()<br/>gpus_for_process()"]
    end
    
    subgraph "Configuration"
        SYS_ARGS["--set_workers_cpu_affinity<br/>--actor_worker_gpus<br/>--default_niceness"]
    end
    
    SYS_ARGS --> CPU_AFF
    SYS_ARGS --> GPU_UTILS
    MEM_MON --> PROC_MON
    DISK_MON --> PROC_MON
    
    style MEM_MON fill:#e8f5e8
    style CPU_AFF fill:#f3e5f5
    style SYS_ARGS fill:#e1f5fe
```

**System Resource Monitoring Components**

Sources: [sample_factory/utils/utils.py:249-356](), [sample_factory/utils/gpu_utils.py:31-85](), [sample_factory/cfg/cfg.py:370-399]()

## Metrics and Summaries

### Training Metrics Collection

The system automatically collects and reports comprehensive training metrics including rewards, policy performance, and learning statistics.

```mermaid
graph TB
    subgraph "Metrics Sources"
        REWARD["Episode Rewards<br/>episode_rewards[]<br/>true_objectives[]"]
        POLICY["Policy Metrics<br/>Loss Values<br/>Learning Rate"]
        SYSTEM["System Metrics<br/>FPS<br/>Throughput"]
    end
    
    subgraph "Metrics Processing"
        STATS_AVG["--stats_avg<br/>Average over episodes"]
        FRAMESKIP["--summaries_use_frameskip<br/>Frame adjustment"]
        INTERVALS["--experiment_summaries_interval<br/>Reporting frequency"]
    end
    
    subgraph "Output Destinations"
        TB_SUMMARY["Tensorboard<br/>Summary Writer"]
        WANDB_LOG["WandB<br/>Cloud Logging"]
        CONSOLE["Console<br/>Log Output"]
    end
    
    REWARD --> STATS_AVG
    POLICY --> STATS_AVG
    SYSTEM --> STATS_AVG
    
    STATS_AVG --> FRAMESKIP
    FRAMESKIP --> INTERVALS
    
    INTERVALS --> TB_SUMMARY
    INTERVALS --> WANDB_LOG
    INTERVALS --> CONSOLE
    
    style REWARD fill:#e8f5e8
    style STATS_AVG fill:#f3e5f5
    style TB_SUMMARY fill:#e1f5fe
```

**Metrics Collection and Reporting Pipeline**

Sources: [sample_factory/cfg/cfg.py:421-432](), [sample_factory/enjoy.py:139-258]()

### Video and Visual Monitoring

Sample Factory supports video recording and visual monitoring for evaluation and debugging purposes.

| Feature | Function | Configuration |
|---------|----------|---------------|
| Video Recording | `generate_replay_video()` | `--save_video`, `--video_frames` |
| Frame Rendering | `render_frame()` | `--fps`, `--no_render` |
| Policy Visualization | `visualize_policy_inputs()` | Debug visualization |

Sources: [sample_factory/enjoy.py:58-82](), [sample_factory/huggingface/huggingface_utils.py:13-41](), [sample_factory/enjoy.py:27-56]()

## Integration with Model Sharing

### HuggingFace Hub Metrics

The monitoring system integrates with HuggingFace Hub for sharing models with evaluation metrics and performance data.

```mermaid
graph LR
    subgraph "Evaluation Metrics"
        EVAL_REWARDS["reward_list<br/>Episode Rewards"]
        EVAL_STATS["mean_reward<br/>std_reward"]
    end
    
    subgraph "Model Card Generation"
        CARD_GEN["generate_model_card()<br/>repocard.metadata_eval_result()"]
        METRICS_META["metrics_pretty_name<br/>metrics_value<br/>dataset_id"]
    end
    
    subgraph "Hub Upload"
        HF_PUSH["push_to_hf()<br/>upload_folder()"]
        REPO_CREATE["HfApi().create_repo()"]
    end
    
    EVAL_REWARDS --> EVAL_STATS
    EVAL_STATS --> CARD_GEN
    CARD_GEN --> METRICS_META
    METRICS_META --> HF_PUSH
    HF_PUSH --> REPO_CREATE
    
    style EVAL_REWARDS fill:#e8f5e8
    style CARD_GEN fill:#f3e5f5
    style HF_PUSH fill:#e1f5fe
```

**HuggingFace Integration for Metrics Sharing**

Sources: [sample_factory/huggingface/huggingface_utils.py:103-120](), [sample_factory/enjoy.py:278-288](), [sample_factory/huggingface/huggingface_utils.py:123-137]()

## Configuration Reference

### Key Monitoring Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `with_wandb` | bool | False | Enable WandB integration |
| `wandb_user` | str | None | WandB username (entity) |
| `wandb_project` | str | "sample_factory" | WandB project name |
| `log_to_file` | bool | True | Enable file logging |
| `stats_avg` | int | 100 | Episodes to average for performance |
| `experiment_summaries_interval` | int | 10 | Summary write frequency (seconds) |
| `flush_summaries_interval` | int | 30 | Summary flush frequency (seconds) |

Sources: [sample_factory/cfg/cfg.py:723-749](), [sample_factory/cfg/cfg.py:402-432]()

### Directory Structure

The monitoring system creates and manages several directories for organizing logs and summaries:

- `experiment_dir()`: Main experiment directory containing all files
- `summaries_dir()`: Tensorboard summary files (`.summary` subdirectory)
- `wandb_dir()`: WandB local cache and logs
- `sf_log.txt`: Main log file in experiment directory

Sources: [sample_factory/utils/utils.py:409-425]()

---

# Page: Model Sharing

# Model Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)

</details>



This document covers Sample Factory's integration with HuggingFace Hub for sharing trained models, evaluation videos, and model metadata. The model sharing system enables researchers to publish their trained agents with accompanying performance videos and standardized model cards, making it easy to reproduce results and share research artifacts.

For information about model evaluation and performance monitoring, see [Model Evaluation](#6.1) and [Monitoring and Logging](#6.2).

## Overview

Sample Factory provides comprehensive HuggingFace Hub integration that allows users to upload and download trained models along with evaluation videos and metadata. The system automatically generates model cards with training information, evaluation metrics, and usage instructions.

```mermaid
graph TD
    subgraph "Model Sharing Workflow"
        TRAIN["Trained Model<br/>experiment_dir/"] --> EVAL["Evaluation Process<br/>enjoy.py"]
        EVAL --> VIDEO["Video Generation<br/>generate_replay_video()"]
        EVAL --> METRICS["Performance Metrics<br/>reward statistics"]
        VIDEO --> CARD["Model Card Generation<br/>generate_model_card()"]
        METRICS --> CARD
        CARD --> UPLOAD["Hub Upload<br/>push_to_hf()"]
        UPLOAD --> HF["HuggingFace Hub<br/>username/repo_name"]
    end
    
    subgraph "Download Workflow"
        HF --> DOWNLOAD["Download Model<br/>load_from_hub.py"]
        DOWNLOAD --> LOCAL["Local Experiment<br/>train_dir/repo_name/"]
        LOCAL --> ENJOY["Run Model<br/>enjoy scripts"]
    end
```

**Sources:** [sample_factory/enjoy.py:276-288](), [sample_factory/huggingface/huggingface_utils.py:43-147](), [docs/10-huggingface/huggingface.md:1-106]()

## Video Generation System

The video generation system captures environment frames during evaluation and converts them to MP4 videos suitable for sharing. Videos are automatically resized and encoded with proper codecs for web playback.

```mermaid
graph LR
    subgraph "Video Generation Pipeline"
        FRAMES["Environment Frames<br/>video_frames[]"] --> RESIZE["Frame Resizing<br/>MIN_FRAME_SIZE check"]
        RESIZE --> OPENCV["OpenCV VideoWriter<br/>cv2.VideoWriter"]
        OPENCV --> TEMP["Temporary Video<br/>project_tmp_dir()"]
        TEMP --> FFMPEG["FFmpeg Encoding<br/>libx264 codec"]
        FFMPEG --> FINAL["Final Video<br/>experiment_dir/replay.mp4"]
    end
```

The video generation process is triggered during evaluation when `--save_video` flag is set:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--save_video` | Enable video recording during evaluation | `False` |
| `--video_frames` | Number of frames to record | `1e9` |
| `--video_name` | Output video filename | `"replay.mp4"` |
| `--fps` | Video playback framerate | `30` |

**Sources:** [sample_factory/enjoy.py:58-82](), [sample_factory/huggingface/huggingface_utils.py:13-41](), [sample_factory/cfg/cfg.py:667-674]()

## Model Card Generation

Model cards provide standardized documentation for shared models, including training details, usage instructions, and evaluation metrics. The system automatically generates README.md files with HuggingFace Hub metadata.

```mermaid
graph TD
    subgraph "Model Card Components"
        CONFIG["Experiment Config<br/>config.json"] --> CARD["generate_model_card()"]
        REWARDS["Evaluation Rewards<br/>reward_list"] --> CARD
        SCRIPTS["Script References<br/>train_script, enjoy_script"] --> CARD
        CARD --> README["README.md<br/>Model description"]
        CARD --> METADATA["HF Metadata<br/>library_name, tags"]
        README --> EVAL_SECTION["Evaluation Results<br/>mean_reward +/- std"]
        README --> USAGE_SECTION["Usage Instructions<br/>download & run commands"]
    end
```

The model card includes:

- **Model Description**: Algorithm and environment information
- **Download Instructions**: Commands to download with `load_from_hub`
- **Usage Instructions**: Commands to run the model with enjoy scripts
- **Training Instructions**: Commands to continue training
- **Evaluation Metrics**: Mean and standard deviation of rewards
- **HuggingFace Metadata**: Tags and library information for discoverability

**Sources:** [sample_factory/huggingface/huggingface_utils.py:43-121](), [sample_factory/huggingface/push_to_hub.py:49-56]()

## Hub Upload Process

The upload process supports two main workflows: through evaluation scripts or standalone upload scripts. Both methods handle experiment directory preparation and HuggingFace API interactions.

### Upload via Evaluation

```mermaid
graph TD
    subgraph "enjoy.py Upload Flow"
        ENJOY["enjoy() function"] --> CHECK["--push_to_hub check"]
        CHECK --> VIDEO_GEN["generate_replay_video()"]
        CHECK --> CARD_GEN["generate_model_card()"]
        VIDEO_GEN --> UPLOAD["push_to_hf()"]
        CARD_GEN --> UPLOAD
        UPLOAD --> HF_API["HfApi.create_repo()"]
        HF_API --> FOLDER_UPLOAD["upload_folder()"]
    end
```

### Standalone Upload

```mermaid
graph TD
    subgraph "push_to_hub.py Flow"
        SCRIPT["push_to_hub script"] --> CONFIG_LOAD["Load config.json"]
        CONFIG_LOAD --> BACKWARD_COMPAT["Handle cfg.json rename"]
        BACKWARD_COMPAT --> CARD_ONLY["generate_model_card()"]
        CARD_ONLY --> UPLOAD_ONLY["push_to_hf()"]
    end
```

Key upload parameters:

| Parameter | Description | Required |
|-----------|-------------|----------|
| `--push_to_hub` | Enable upload after evaluation | No |
| `--hf_repository` | Repository ID (username/repo_name) | Yes |
| `--train_script` | Training script module path | No |
| `--enjoy_script` | Evaluation script module path | No |

**Sources:** [sample_factory/enjoy.py:278-288](), [sample_factory/huggingface/push_to_hub.py:10-57](), [sample_factory/huggingface/huggingface_utils.py:123-138]()

## Model Download Process

The download system retrieves models from HuggingFace Hub and sets up local experiment directories for immediate use with Sample Factory evaluation scripts.

```mermaid
graph LR
    subgraph "Download Process"
        HUB["HuggingFace Hub<br/>username/repo_name"] --> CLONE["Repository.clone()"]
        CLONE --> LOCAL_DIR["Local Directory<br/>train_dir/repo_name/"]
        LOCAL_DIR --> CONFIG["config.json"]
        LOCAL_DIR --> CHECKPOINT["Model Checkpoints"]
        LOCAL_DIR --> VIDEO["replay.mp4"]
        LOCAL_DIR --> README["README.md"]
    end
```

Download command structure:
```bash
python -m sample_factory.huggingface.load_from_hub -r <username>/<repo_name> -d <train_dir>
```

The downloaded model can then be used with enjoy scripts:
```bash
python -m sf_examples.mujoco.enjoy_mujoco --algo=APPO --env=mujoco_ant --experiment=<repo_name> --train_dir=./train_dir
```

**Sources:** [sample_factory/huggingface/huggingface_utils.py:140-147](), [docs/10-huggingface/huggingface.md:24-55]()

## Configuration Parameters

Model sharing functionality is configured through evaluation parameters defined in the configuration system:

### Core Upload Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `push_to_hub` | `bool` | `False` | Enable HuggingFace Hub upload |
| `hf_repository` | `str` | `None` | Repository ID (username/repo_name) |
| `train_script` | `str` | `None` | Training script module path |
| `enjoy_script` | `str` | `None` | Evaluation script module path |

### Video Recording Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `save_video` | `bool` | `False` | Record evaluation video |
| `video_frames` | `int` | `1e9` | Number of frames to record |
| `video_name` | `str` | `None` | Video filename |
| `fps` | `int` | `0` | Video framerate |
| `no_render` | `bool` | `False` | Disable visual rendering |

### Evaluation Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_num_episodes` | `int` | `1e9` | Maximum episodes for evaluation |
| `max_num_frames` | `int` | `1e9` | Maximum frames for evaluation |
| `eval_deterministic` | `bool` | `False` | Use deterministic policy |

**Sources:** [sample_factory/cfg/cfg.py:647-721]()

## Integration with Evaluation System

Model sharing is tightly integrated with the evaluation system, allowing seamless upload of models with performance metrics and videos generated during the same evaluation run.

```mermaid
graph TD
    subgraph "Evaluation Integration"
        LOAD["load_state_dict()<br/>Load trained model"] --> EVAL_LOOP["Evaluation Loop<br/>Environment interaction"]
        EVAL_LOOP --> REWARDS["Collect Rewards<br/>reward_list.append()"]
        EVAL_LOOP --> FRAMES["Record Frames<br/>video_frames.append()"]
        REWARDS --> STATS["Calculate Statistics<br/>mean, std rewards"]
        FRAMES --> VIDEO_CHECK["--save_video check"]
        VIDEO_CHECK --> VIDEO_GEN["generate_replay_video()"]
        STATS --> HUB_CHECK["--push_to_hub check"]
        VIDEO_GEN --> HUB_CHECK
        HUB_CHECK --> UPLOAD_FLOW["Model sharing workflow"]
    end
```

The integration ensures that:

1. **Evaluation metrics** are automatically captured during model runs
2. **Video recordings** use the same model state as metric collection
3. **Model cards** include accurate performance statistics
4. **Upload process** happens immediately after evaluation completion

**Sources:** [sample_factory/enjoy.py:148-292](), [sample_factory/enjoy.py:276-288]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/09-environment-integrations/nethack.md](docs/09-environment-integrations/nethack.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)
- [sf_examples/nethack/models/chaotic_dwarf.py](sf_examples/nethack/models/chaotic_dwarf.py)
- [sf_examples/nethack/nethack_env.py](sf_examples/nethack/nethack_env.py)
- [sf_examples/nethack/train_nethack.py](sf_examples/nethack/train_nethack.py)
- [sf_examples/nethack/utils/task_rewards.py](sf_examples/nethack/utils/task_rewards.py)
- [sf_examples/nethack/utils/wrappers/__init__.py](sf_examples/nethack/utils/wrappers/__init__.py)

</details>



Sample Factory's configuration system provides a comprehensive framework for defining, parsing, and managing experiment parameters through command line arguments. This system supports hierarchical parameter organization, environment-specific extensions, and persistent configuration storage for experiment reproducibility and resumption.

For information about training parameters and their effects, see [Training Parameters](#7.2). For details about the argument parsing implementation, see [Configuration System](#7.1).

## Configuration Architecture

Sample Factory organizes configuration parameters into logical groups, each handled by dedicated functions that extend the argument parser with specific parameter sets.

```mermaid
graph TB
    subgraph "Parameter Definition Layer"
        BASIC["add_basic_cli_args()"]
        RL["add_rl_args()"]
        MODEL["add_model_args()"]
        ENV["add_default_env_args()"]
        EVAL["add_eval_args()"]
        WANDB["add_wandb_args()"]
        PBT["add_pbt_args()"]
    end
    
    subgraph "Environment Extensions"
        NETHACK["add_extra_params_nethack_env()"]
        CUSTOM["Environment-specific params"]
    end
    
    subgraph "Parsing & Validation"
        PARSER["ArgumentParser"]
        PARSE_SF["parse_sf_args()"]
        PARSE_FULL["parse_full_cfg()"]
    end
    
    subgraph "Configuration Objects"
        PARTIAL["partial_cfg"]
        FINAL["final_cfg (Config)"]
        JSON["config.json"]
    end
    
    BASIC --> PARSER
    RL --> PARSER
    MODEL --> PARSER
    ENV --> PARSER
    EVAL --> PARSER
    WANDB --> PARSER
    PBT --> PARSER
    
    NETHACK --> PARSER
    CUSTOM --> PARSER
    
    PARSER --> PARSE_SF
    PARSE_SF --> PARTIAL
    PARTIAL --> PARSE_FULL
    PARSE_FULL --> FINAL
    FINAL --> JSON
```

Sources: [sample_factory/cfg/cfg.py:9-755](), [sf_examples/nethack/train_nethack.py:39-46]()

## Parameter Categories

The configuration system groups parameters into well-defined categories, each serving specific aspects of the training and evaluation pipeline.

| Category | Function | Purpose | Key Parameters |
|----------|----------|---------|----------------|
| **Basic CLI** | `add_basic_cli_args` | Core experiment settings | `--algo`, `--env`, `--experiment`, `--train_dir` |
| **RL Training** | `add_rl_args` | Reinforcement learning parameters | `--num_workers`, `--batch_size`, `--rollout`, `--gamma` |
| **Model Architecture** | `add_model_args` | Neural network configuration | `--encoder_mlp_layers`, `--use_rnn`, `--rnn_size` |
| **Environment** | `add_default_env_args` | Environment interaction settings | `--env_frameskip`, `--env_framestack`, `--pixel_format` |
| **Evaluation** | `add_eval_args` | Testing and visualization | `--fps`, `--save_video`, `--max_num_episodes` |
| **Monitoring** | `add_wandb_args` | Experiment tracking | `--with_wandb`, `--wandb_project`, `--wandb_tags` |
| **PBT** | `add_pbt_args` | Population-based training | `--with_pbt`, `--pbt_period_env_steps` |

Sources: [sample_factory/cfg/cfg.py:9-42](), [sample_factory/cfg/cfg.py:43-491](), [sample_factory/cfg/cfg.py:493-596]()

## Configuration Lifecycle

The configuration system follows a structured lifecycle from command line parsing to persistent storage and loading for experiment resumption.

```mermaid
graph TD
    subgraph "1. Definition Phase"
        DEF_BASIC["Basic Parameters<br/>add_basic_cli_args()"]
        DEF_RL["RL Parameters<br/>add_rl_args()"]
        DEF_MODEL["Model Parameters<br/>add_model_args()"]
        DEF_ENV["Environment Parameters<br/>Environment-specific functions"]
    end
    
    subgraph "2. Parsing Phase"
        CMD["Command Line Args<br/>argv"]
        PARSE["parse_sf_args()<br/>parse_full_cfg()"]
        VALIDATE["Parameter Validation<br/>Override Defaults"]
    end
    
    subgraph "3. Storage Phase"
        CONFIG_OBJ["Config Object<br/>(AttrDict/Namespace)"]
        JSON_FILE["config.json<br/>Experiment Directory"]
        CHECKPOINT["Checkpoint Metadata"]
    end
    
    subgraph "4. Loading Phase"
        RESUME["Experiment Resume<br/>load_from_checkpoint()"]
        ENJOY["Evaluation Scripts<br/>enjoy.py"]
        OVERRIDE["CLI Override<br/>Merged Configuration"]
    end
    
    DEF_BASIC --> PARSE
    DEF_RL --> PARSE
    DEF_MODEL --> PARSE
    DEF_ENV --> PARSE
    
    CMD --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> CONFIG_OBJ
    
    CONFIG_OBJ --> JSON_FILE
    CONFIG_OBJ --> CHECKPOINT
    
    JSON_FILE --> RESUME
    JSON_FILE --> ENJOY
    CHECKPOINT --> RESUME
    
    RESUME --> OVERRIDE
    ENJOY --> OVERRIDE
```

Sources: [sample_factory/cfg/arguments.py](), [sample_factory/enjoy.py:106](), [sample_factory/utils/utils.py:419-425]()

## Environment-Specific Configuration

Sample Factory allows environments to extend the base configuration with custom parameters through dedicated parameter definition functions.

```mermaid
graph LR
    subgraph "NetHack Example"
        NETHACK_TRAIN["train_nethack.py"]
        NETHACK_PARAMS["nethack_params.py"]
        NETHACK_ARGS["add_extra_params_nethack_env()<br/>add_extra_params_model()<br/>add_extra_params_general()"]
    end
    
    subgraph "Core Configuration"
        BASE_PARSER["ArgumentParser<br/>Base Parameters"]
        PARSE_SF["parse_sf_args()"]
        PARSE_FULL["parse_full_cfg()"]
    end
    
    subgraph "Environment Parameters"
        ENV_SPECIFIC["--character<br/>--penalty_step<br/>--crop_dim<br/>--use_tty_only"]
        MODEL_SPECIFIC["--model<br/>ChaoticDwarvenGPT5"]
        OVERRIDES["nethack_override_defaults()"]
    end
    
    NETHACK_TRAIN --> PARSE_SF
    PARSE_SF --> BASE_PARSER
    NETHACK_PARAMS --> NETHACK_ARGS
    NETHACK_ARGS --> BASE_PARSER
    BASE_PARSER --> ENV_SPECIFIC
    BASE_PARSER --> MODEL_SPECIFIC
    BASE_PARSER --> OVERRIDES
    OVERRIDES --> PARSE_FULL
```

Sources: [sf_examples/nethack/train_nethack.py:39-46](), [sf_examples/nethack/nethack_params.py]()

## Configuration Loading and Checkpoints

Sample Factory provides robust configuration loading mechanisms for experiment resumption and evaluation, with automatic parameter merging and validation.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command Line Arguments"]
        CHECKPOINT_CFG["Checkpoint Config"]
        JSON_CFG["config.json File"]
        DEFAULTS["Default Values"]
    end
    
    subgraph "Loading Functions"
        LOAD_CHECKPOINT["load_from_checkpoint()"]
        LOAD_JSON["JSON.load()"]
        MERGE["Parameter Merging"]
    end
    
    subgraph "Resolution Order"
        ORDER1["1. CLI Arguments (Highest Priority)"]
        ORDER2["2. Checkpoint/JSON Config"]
        ORDER3["3. Default Values (Lowest Priority)"]
    end
    
    subgraph "Output"
        FINAL_CFG["Final Configuration"]
        OVERRIDE_WARN["Override Warnings"]
    end
    
    CLI --> MERGE
    CHECKPOINT_CFG --> LOAD_CHECKPOINT
    JSON_CFG --> LOAD_JSON
    LOAD_CHECKPOINT --> MERGE
    LOAD_JSON --> MERGE
    DEFAULTS --> MERGE
    
    MERGE --> ORDER1
    ORDER1 --> ORDER2
    ORDER2 --> ORDER3
    ORDER3 --> FINAL_CFG
    
    MERGE --> OVERRIDE_WARN
```

Sources: [sample_factory/cfg/arguments.py](), [sample_factory/enjoy.py:106]()

## Key Configuration Files

The configuration system relies on several key files that define parameters, handle parsing, and manage configuration persistence.

| File | Purpose | Key Functions/Classes |
|------|---------|----------------------|
| `sample_factory/cfg/cfg.py` | Core parameter definitions | `add_basic_cli_args()`, `add_rl_args()`, `add_model_args()` |
| `sample_factory/cfg/arguments.py` | Argument parsing logic | `parse_sf_args()`, `parse_full_cfg()`, `load_from_checkpoint()` |
| `sample_factory/utils/utils.py` | Configuration utilities | `cfg_file()`, `experiment_dir()`, `str2bool()` |
| `sf_examples/*/train_*.py` | Environment training scripts | `parse_*_args()`, parameter registration |
| `config.json` | Persisted experiment configuration | All resolved parameter values |

Sources: [sample_factory/cfg/cfg.py:1-810](), [sample_factory/utils/utils.py:419-425]()

## Configuration Usage Patterns

### Training Script Configuration

Training scripts follow a standard pattern for configuration setup:

```python
# From sf_examples/nethack/train_nethack.py
def parse_nethack_args(argv=None, evaluation=False):
    parser, partial_cfg = parse_sf_args(argv=argv, evaluation=evaluation)
    add_extra_params_nethack_env(parser)  # Environment-specific params
    add_extra_params_model(parser)        # Model-specific params 
    add_extra_params_general(parser)      # Additional params
    nethack_override_defaults(partial_cfg.env, parser)  # Override defaults
    final_cfg = parse_full_cfg(parser, argv)
    return final_cfg
```

### Evaluation Script Configuration

Evaluation scripts reuse training configuration with additional evaluation parameters:

```python
# From sample_factory/enjoy.py
def enjoy(cfg: Config) -> Tuple[StatusCode, float]:
    cfg = load_from_checkpoint(cfg)  # Load saved configuration
    # Override specific parameters for evaluation
    cfg.num_envs = 1
    render_mode = "human" if not cfg.no_render else None
    # ... rest of evaluation logic
```

Sources: [sf_examples/nethack/train_nethack.py:39-46](), [sample_factory/enjoy.py:103-124]()

## Configuration Parameter Categories

### Critical Training Parameters

| Parameter | Default | Purpose | Impact |
|-----------|---------|---------|---------|
| `--num_workers` | `cpu_count()` | Parallel environment workers | Throughput, resource usage |
| `--num_envs_per_worker` | `2` | Environments per worker process | Memory, policy lag |
| `--batch_size` | `1024` | SGD minibatch size | Training stability, convergence |
| `--rollout` | `32` | Trajectory length per worker | Bias-variance tradeoff |
| `--learning_rate` | `1e-4` | Optimizer learning rate | Convergence speed, stability |

### Environment Configuration

| Parameter | Default | Purpose | Usage |
|-----------|---------|---------|-------|
| `--env_frameskip` | `1` | Action repeat count | Performance optimization |
| `--env_framestack` | `1` | Frame history length | Temporal information |
| `--pixel_format` | `"CHW"` | Image dimension order | PyTorch/TensorFlow compatibility |

Sources: [sample_factory/cfg/cfg.py:114-171](), [sample_factory/cfg/cfg.py:615-644]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [sample_factory/algo/sampling/evaluation_sampling_api.py](sample_factory/algo/sampling/evaluation_sampling_api.py)
- [sample_factory/algo/sampling/stats.py](sample_factory/algo/sampling/stats.py)
- [sample_factory/algo/sampling/sync_sampling_api.py](sample_factory/algo/sampling/sync_sampling_api.py)
- [sample_factory/cfg/arguments.py](sample_factory/cfg/arguments.py)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/eval.py](sample_factory/eval.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)
- [sf_examples/sampler/use_simplified_sampling_api.py](sf_examples/sampler/use_simplified_sampling_api.py)
- [tests/algo/test_learner.py](tests/algo/test_learner.py)

</details>



This document covers Sample Factory's configuration system, including how command line arguments are parsed, configuration precedence rules, and parameter management. The configuration system handles experiment setup, parameter validation, and configuration persistence across training sessions.

For information about specific training parameters and their effects, see [Training Parameters](#7.2). For details about environment-specific configuration, see [Environment System](#5.1).

## Configuration Architecture

Sample Factory uses a centralized configuration system built on Python's `argparse` module. The system manages parameters through a hierarchical approach where command line arguments can override saved configuration files, enabling experiment resumption and parameter adjustment.

### Configuration Flow Diagram

```mermaid
graph TD
    CLI["Command Line Args<br/>sys.argv"] --> PARSE["parse_sf_args()<br/>sample_factory.cfg.arguments"]
    PARSE --> PARTIAL["Partial Config<br/>ArgumentParser + Namespace"]
    
    PARTIAL --> ENV_REG["Environment Registration<br/>register_*_components()"]
    ENV_REG --> EXTEND["Extended Parser<br/>Environment-specific args"]
    
    EXTEND --> FULL_PARSE["parse_full_cfg()<br/>Final argument parsing"]
    FULL_PARSE --> POSTPROCESS["postprocess_args()<br/>CLI args detection"]
    
    POSTPROCESS --> CHECKPOINT_CHECK{"Checkpoint exists?<br/>config.json"}
    CHECKPOINT_CHECK -->|Yes| LOAD_CHECKPOINT["load_from_checkpoint()<br/>Merge with CLI overrides"]
    CHECKPOINT_CHECK -->|No| NEW_CONFIG["New Configuration<br/>AttrDict from args"]
    
    LOAD_CHECKPOINT --> FINAL_CONFIG["Final Config<br/>AttrDict"]
    NEW_CONFIG --> FINAL_CONFIG
    
    FINAL_CONFIG --> SAVE_CONFIG["Save config.json<br/>experiment_dir()"]
```

Sources: [sample_factory/cfg/arguments.py:24-53](), [sample_factory/cfg/arguments.py:227-261](), [sample_factory/utils/utils.py:409-421]()

## Argument Parsing Pipeline

The configuration parsing follows a multi-stage pipeline that allows for flexible parameter management and environment-specific extensions.

### Core Parsing Functions

```mermaid
graph LR
    subgraph "Parser Creation"
        ADD_BASIC["add_basic_cli_args()<br/>--env, --experiment, --algo"]
        ADD_RL["add_rl_args()<br/>--num_workers, --batch_size"]
        ADD_MODEL["add_model_args()<br/>--use_rnn, --encoder_*"]
        ADD_ENV["add_default_env_args()<br/>--env_frameskip"]
        ADD_WANDB["add_wandb_args()<br/>--with_wandb"]
        ADD_PBT["add_pbt_args()<br/>--with_pbt"]
        ADD_EVAL["add_eval_args()<br/>--fps, --save_video"]
    end
    
    subgraph "Processing Pipeline"
        KNOWN_ARGS["parse_known_args()<br/>Partial parsing"]
        FULL_ARGS["parse_args()<br/>Complete parsing"]
        POSTPROCESS["postprocess_args()<br/>CLI detection"]
    end
    
    ADD_BASIC --> KNOWN_ARGS
    ADD_RL --> KNOWN_ARGS
    ADD_MODEL --> KNOWN_ARGS
    ADD_ENV --> KNOWN_ARGS
    ADD_WANDB --> KNOWN_ARGS
    ADD_PBT --> KNOWN_ARGS
    ADD_EVAL --> FULL_ARGS
    
    KNOWN_ARGS --> FULL_ARGS
    FULL_ARGS --> POSTPROCESS
```

Sources: [sample_factory/cfg/cfg.py:9-41](), [sample_factory/cfg/cfg.py:43-491](), [sample_factory/cfg/arguments.py:65-94]()

## Configuration Precedence

Sample Factory implements a clear precedence hierarchy for configuration values, ensuring predictable behavior when resuming experiments or overriding parameters.

### Precedence Rules

| Priority | Source | Description |
|----------|--------|-------------|
| 1 (Highest) | Command Line Arguments | Values explicitly passed via CLI |
| 2 | Existing config.json | Saved experiment configuration |
| 3 (Lowest) | Default Values | Built-in parameter defaults |

### Configuration Override Logic

```mermaid
graph TD
    START["Configuration Loading"] --> PARSE_CLI["Parse CLI Arguments<br/>no_defaults_parser"]
    PARSE_CLI --> EXTRACT_CLI["Extract CLI-only Args<br/>cli_args dict"]
    
    EXTRACT_CLI --> CHECK_EXPERIMENT{"Experiment directory<br/>exists?"}
    CHECK_EXPERIMENT -->|No| USE_DEFAULTS["Use Default Values<br/>AttrDict(vars(args))"]
    CHECK_EXPERIMENT -->|Yes| LOAD_JSON["Load config.json<br/>json.load()"]
    
    LOAD_JSON --> MERGE_CLI["Merge CLI Overrides<br/>for key, value in cli_args"]
    MERGE_CLI --> ADD_NEW["Add New CLI Args<br/>not in saved config"]
    
    USE_DEFAULTS --> FINAL["Final Configuration"]
    ADD_NEW --> FINAL
```

Sources: [sample_factory/cfg/arguments.py:78-94](), [sample_factory/cfg/arguments.py:248-258]()

## Configuration File Management

Sample Factory manages configuration persistence through JSON files stored in experiment directories, supporting experiment resumption and configuration tracking.

### File Structure

```mermaid
graph TD
    TRAIN_DIR["train_dir<br/>--train_dir parameter"] --> EXPERIMENT["experiment/<br/>--experiment parameter"]
    
    EXPERIMENT --> CONFIG_JSON["config.json<br/>All parameters"]
    EXPERIMENT --> SF_LOG["sf_log.txt<br/>Execution logs"]
    EXPERIMENT --> CHECKPOINTS["checkpoints/<br/>Model weights"]
    EXPERIMENT --> SUMMARY["summary/<br/>Tensorboard logs"]
    
    CONFIG_JSON --> LEGACY["Legacy: cfg.json<br/>Auto-renamed on load"]
```

Sources: [sample_factory/utils/utils.py:409-425](), [sample_factory/cfg/arguments.py:227-235]()

### Configuration Loading Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `load_from_checkpoint()` | Load existing config with CLI overrides | Resume training |
| `maybe_load_from_checkpoint()` | Load if exists, otherwise create new | Flexible startup |
| `checkpoint_override_defaults()` | Set parser defaults from checkpoint | Evaluation scripts |

Sources: [sample_factory/cfg/arguments.py:227-295]()

## Parameter Categories

Sample Factory organizes configuration parameters into logical categories, each handled by dedicated functions in the argument parser.

### Core Parameter Groups

```mermaid
graph LR
    subgraph "Basic Parameters"
        BASIC["add_basic_cli_args<br/>--algo, --env<br/>--experiment, --device"]
    end
    
    subgraph "RL Algorithm"
        RL["add_rl_args<br/>--num_workers, --rollout<br/>--batch_size, --gamma"]
    end
    
    subgraph "Neural Network"
        MODEL["add_model_args<br/>--use_rnn, --rnn_size<br/>--encoder_conv_architecture"]
    end
    
    subgraph "Environment"
        ENV["add_default_env_args<br/>--env_frameskip<br/>--env_gpu_observations"]
    end
    
    subgraph "Evaluation"
        EVAL["add_eval_args<br/>--fps, --save_video<br/>--push_to_hub"]
    end
    
    subgraph "Extensions"
        WANDB["add_wandb_args<br/>--with_wandb<br/>--wandb_project"]
        PBT["add_pbt_args<br/>--with_pbt<br/>--pbt_period_env_steps"]
    end
```

Sources: [sample_factory/cfg/cfg.py:9-491](), [sample_factory/cfg/cfg.py:647-721](), [sample_factory/cfg/cfg.py:723-753]()

## Configuration Validation

The system includes comprehensive validation to ensure parameter combinations are viable before training begins.

### Validation Pipeline

```mermaid
graph TD
    CONFIG["Final Configuration"] --> PREPROCESS["preprocess_cfg()<br/>Auto-set derived values"]
    PREPROCESS --> VERIFY["verify_cfg()<br/>Compatibility checks"]
    
    VERIFY --> CHECK_WORKERS["Worker/Environment<br/>Split Validation"]
    VERIFY --> CHECK_SYNC["Sync Mode<br/>Batch Size Checks"]
    VERIFY --> CHECK_RNN["RNN Configuration<br/>Recurrence Validation"]
    
    CHECK_WORKERS --> VALID{"All checks<br/>passed?"}
    CHECK_SYNC --> VALID
    CHECK_RNN --> VALID
    
    VALID -->|Yes| PROCEED["Proceed with Training"]
    VALID -->|No| ERROR["Log Errors<br/>Exit with failure"]
```

Sources: [sample_factory/cfg/arguments.py:97-201]()

## Configuration Usage Patterns

### Training Script Configuration

```python
# Parse configuration for training
parser, partial_args = parse_sf_args()
# Add environment-specific arguments
add_custom_args(parser, partial_args)
# Get final configuration
cfg = parse_full_cfg(parser)
```

### Evaluation Script Configuration

```python
# Parse with evaluation arguments
parser, partial_args = parse_sf_args(evaluation=True)
cfg = parse_full_cfg(parser)
# Load from checkpoint with overrides
cfg = load_from_checkpoint(cfg)
```

Sources: [sample_factory/enjoy.py:106](), [sample_factory/cfg/arguments.py:24-62]()

The configuration system provides a robust foundation for experiment management, ensuring reproducible results while maintaining flexibility for parameter exploration and experiment resumption.

---

# Page: Training Parameters

# Training Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cover-ci.yml](.github/workflows/cover-ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [docs/07-advanced-topics/profiling.md](docs/07-advanced-topics/profiling.md)
- [docs/09-environment-integrations/isaacgym.md](docs/09-environment-integrations/isaacgym.md)
- [docs/09-environment-integrations/nethack.md](docs/09-environment-integrations/nethack.md)
- [docs/cfg-params.sh](docs/cfg-params.sh)
- [sf_examples/isaacgym_examples/train_isaacgym.py](sf_examples/isaacgym_examples/train_isaacgym.py)
- [sf_examples/nethack/models/chaotic_dwarf.py](sf_examples/nethack/models/chaotic_dwarf.py)
- [sf_examples/nethack/nethack_env.py](sf_examples/nethack/nethack_env.py)
- [sf_examples/nethack/train_nethack.py](sf_examples/nethack/train_nethack.py)
- [sf_examples/nethack/utils/task_rewards.py](sf_examples/nethack/utils/task_rewards.py)
- [sf_examples/nethack/utils/wrappers/__init__.py](sf_examples/nethack/utils/wrappers/__init__.py)
- [tests/envs/pettingzoo/test_pettingzoo.py](tests/envs/pettingzoo/test_pettingzoo.py)

</details>



This document covers the key training parameters and hyperparameters used in Sample Factory, their effects on training behavior, and how they can be configured for different environments and use cases. For information about the configuration system mechanics and parameter parsing, see [Configuration System](#7.1).

Sample Factory provides a comprehensive set of training parameters that control every aspect of the reinforcement learning process, from environment interaction to policy optimization. These parameters can be set via command line arguments, configuration files, or programmatic overrides.

## Parameter Configuration Flow

The following diagram shows how training parameters flow from user input through the configuration system to the core training components:

```mermaid
graph TD
    CLI["Command Line Arguments<br/>--batch_size=2048<br/>--learning_rate=3e-4"] --> PARSER["Argument Parser<br/>parse_sf_args()"]
    ENV_OVERRIDE["Environment Overrides<br/>override_default_params_func()"] --> PARSER
    CONFIG_FILE["Config Files<br/>.yaml/.json"] --> PARSER
    
    PARSER --> FULL_CFG["Full Configuration<br/>parse_full_cfg()"]
    
    FULL_CFG --> RUNNER["Runner<br/>cfg.serial_mode<br/>cfg.async_rl"]
    FULL_CFG --> SAMPLER["Sampling Components<br/>cfg.num_workers<br/>cfg.num_envs_per_worker<br/>cfg.rollout"]
    FULL_CFG --> LEARNER["Learning Components<br/>cfg.batch_size<br/>cfg.learning_rate<br/>cfg.num_epochs"]
    FULL_CFG --> ENV_FACTORY["Environment Factory<br/>cfg.env<br/>cfg.train_for_env_steps"]
    FULL_CFG --> MODEL_FACTORY["Model Factory<br/>cfg.encoder_mlp_layers<br/>cfg.use_rnn<br/>cfg.rnn_size"]
    
    ENV_FACTORY --> ENV_INSTANCES["Environment Instances"]
    MODEL_FACTORY --> POLICY_MODEL["Policy Model"]
    
    SAMPLER --> ENV_INSTANCES
    LEARNER --> POLICY_MODEL
```

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:383-388](), [sample_factory/cfg/arguments.py](), [sf_examples/nethack/train_nethack.py:39-46]()

## Core Parameter Categories

Training parameters in Sample Factory can be organized into several logical categories:

| Category | Description | Key Parameters |
|----------|-------------|----------------|
| **Training Objectives** | Control training duration and success criteria | `train_for_env_steps`, `save_best_after`, `experiment` |
| **Environment Interaction** | Configure environment sampling and parallelization | `num_workers`, `num_envs_per_worker`, `rollout`, `batched_sampling` |
| **Neural Network Architecture** | Define model structure and components | `encoder_mlp_layers`, `use_rnn`, `rnn_size`, `nonlinearity` |
| **Policy Optimization** | Control PPO algorithm behavior | `batch_size`, `num_epochs`, `ppo_clip_ratio`, `learning_rate` |
| **Learning Schedule** | Manage learning rate and curriculum | `lr_schedule`, `lr_schedule_kl_threshold`, `gamma`, `gae_lambda` |
| **System Performance** | Optimize computational efficiency | `serial_mode`, `async_rl`, `actor_worker_gpus`, `env_gpu_actions` |

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:169-213]()

## Training Objective Parameters

These parameters define the overall training goals and experiment management:

```mermaid
graph LR
    TRAIN_STEPS["train_for_env_steps<br/>Total environment steps"] --> EXPERIMENT_LENGTH["Experiment Duration"]
    SAVE_BEST["save_best_after<br/>Steps before saving best"] --> MODEL_SAVING["Model Persistence"]
    EXPERIMENT["experiment<br/>Experiment name"] --> LOGGING["Logging & Tracking"]
    
    EXPERIMENT_LENGTH --> TERMINATION["Training Termination"]
    MODEL_SAVING --> CHECKPOINTS["Checkpoint Management"]
    LOGGING --> TENSORBOARD["TensorBoard/WandB"]
```

**Key Parameters:**
- `train_for_env_steps`: Total number of environment steps to train for (default varies by environment)
- `save_best_after`: Number of steps to wait before starting to save best models
- `save_every_sec`: Frequency of regular checkpoint saves in seconds
- `experiment`: Name of the experiment for logging and model saving
- `experiment_summaries_interval`: How often to save training summaries

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:179](), [sf_examples/isaacgym_examples/train_isaacgym.py:204]()

## Environment Interaction Parameters

These parameters control how the agent interacts with environments and how sampling is parallelized:

**Parallelization Parameters:**
- `num_workers`: Number of parallel rollout worker processes
- `num_envs_per_worker`: Number of environment instances per worker
- `worker_num_splits`: Number of splits within each worker for better GPU utilization
- `batched_sampling`: Whether to use batched or non-batched sampling

**Sampling Configuration:**
- `rollout`: Length of rollout sequences (number of steps before policy update)
- `decorrelate_envs_on_one_worker`: Whether to use different random seeds per environment

**GPU Configuration:**
- `actor_worker_gpus`: List of GPU indices for actor workers
- `env_gpu_actions`: Whether environment accepts GPU tensors for actions

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:174-178](), [sf_examples/isaacgym_examples/train_isaacgym.py:183](), [sf_examples/isaacgym_examples/train_isaacgym.py:206-207]()

## Neural Network and Model Parameters

Control the architecture and behavior of the policy and value networks:

**Architecture Parameters:**
- `encoder_mlp_layers`: Hidden layer sizes for the encoder network (e.g., `[256, 128, 64]`)
- `decoder_mlp_layers`: Hidden layer sizes for the decoder network
- `nonlinearity`: Activation function (`"elu"`, `"relu"`, `"tanh"`)
- `policy_initialization`: Weight initialization scheme

**Recurrent Network Parameters:**
- `use_rnn`: Whether to use recurrent neural networks
- `rnn_type`: Type of RNN (`"lstm"`, `"gru"`)
- `rnn_size`: Hidden size of the RNN
- `recurrence`: Sequence length for backpropagation through time

**Normalization:**
- `normalize_input`: Whether to normalize environment observations
- `normalize_returns`: Whether to normalize value function targets
- `adaptive_stddev`: Whether to use adaptive standard deviation for exploration

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:180-182](), [sf_examples/isaacgym_examples/train_isaacgym.py:193](), [sf_examples/isaacgym_examples/train_isaacgym.py:315-316]()

## Policy Optimization Parameters

Configure the PPO algorithm and learning process:

**Batch Configuration:**
- `batch_size`: Total batch size for training (e.g., `32768`)
- `num_batches_per_epoch`: Number of minibatches per training epoch
- `num_epochs`: Number of training epochs per rollout
- `shuffle_minibatches`: Whether to shuffle minibatches

**PPO Algorithm:**
- `ppo_clip_ratio`: Clipping ratio for PPO objective (typically `0.2`)
- `value_loss_coeff`: Coefficient for value function loss
- `exploration_loss_coeff`: Coefficient for exploration bonus

**Optimization:**
- `learning_rate`: Base learning rate (e.g., `3e-4`)
- `max_grad_norm`: Maximum gradient norm for clipping
- `reward_scale`: Scaling factor for rewards

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:185-194](), [sf_examples/isaacgym_examples/train_isaacgym.py:187-192]()

## Learning Schedule Parameters

Manage learning rate adaptation and temporal discount parameters:

**Learning Rate Scheduling:**
- `lr_schedule`: Learning rate schedule type (`"kl_adaptive_epoch"`, `"linear_decay"`)
- `lr_schedule_kl_threshold`: KL divergence threshold for adaptive learning rate

**Temporal Discount:**
- `gamma`: Discount factor for future rewards (typically `0.99`)
- `gae_lambda`: Lambda parameter for Generalized Advantage Estimation (typically `0.95`)

**Advanced Options:**
- `with_vtrace`: Whether to use V-trace for off-policy correction
- `value_bootstrap`: Whether to bootstrap value estimates from final state

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:195-201]()

## System and Performance Parameters

Optimize computational efficiency and system resource usage:

**Execution Mode:**
- `serial_mode`: Run everything in single process (useful for GPU environments)
- `async_rl`: Enable asynchronous RL for better throughput
- `batched_sampling`: Use vectorized environment sampling

**Caching and Optimization:**
- `use_env_info_cache`: Cache environment information to speed up startup
- `benchmark`: Enable benchmarking mode for performance testing

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:205-208]()

## Environment-Specific Parameter Overrides

Sample Factory allows environment-specific parameter configurations through the `env_configs` dictionary:

```mermaid
graph TD
    ENV_NAME["Environment Name<br/>'Ant', 'Humanoid', etc."] --> LOOKUP["env_configs Lookup"]
    LOOKUP --> ENV_SPECIFIC["Environment-Specific Config<br/>Custom parameters"]
    
    ENV_SPECIFIC --> ANT_CONFIG["Ant Configuration<br/>encoder_mlp_layers=[256,128,64]<br/>normalize_returns=False"]
    ENV_SPECIFIC --> HUMANOID_CONFIG["Humanoid Configuration<br/>encoder_mlp_layers=[400,200,100]<br/>value_loss_coeff=4.0"]
    ENV_SPECIFIC --> SHADOW_HAND["ShadowHand Configuration<br/>encoder_mlp_layers=[512,512,256,128]<br/>learning_rate=5e-4"]
    
    ANT_CONFIG --> PARSER_OVERRIDE["parser.set_defaults()"]
    HUMANOID_CONFIG --> PARSER_OVERRIDE
    SHADOW_HAND --> PARSER_OVERRIDE
```

**Example Environment Configurations:**

**Ant Environment:**
```python
Ant=dict(
    encoder_mlp_layers=[256, 128, 64],
    experiment_summaries_interval=3,
    save_every_sec=15,
)
```

**Humanoid Environment:**
```python
Humanoid=dict(
    train_for_env_steps=1310000000,
    encoder_mlp_layers=[400, 200, 100],
    rollout=32,
    num_epochs=5,
    value_loss_coeff=4.0,
    max_grad_norm=1.0,
)
```

**AllegroHand Environment:**
```python
AllegroHand=dict(
    train_for_env_steps=10_000_000_000,
    encoder_mlp_layers=[512, 256, 128],
    learning_rate=5e-3,
    lr_schedule_kl_threshold=0.02,
    reward_scale=0.01,
)
```

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:217-351]()

## Custom Environment Parameters

Beyond the core Sample Factory parameters, environments can define their own custom parameters through the `add_extra_params_func`:

**IsaacGym Custom Parameters:**
- `env_agents`: Number of agents per environment instance
- `obs_key`: Which observation key to use (`"obs"` or `"states"`)
- `subtask`: Subtask specification for multi-task environments
- `ige_api_version`: IsaacGym API version (`"preview3"` or `"preview4"`)

**NetHack Custom Parameters:**
- `character`: Character class (e.g., `"mon-hum-neu-mal"`)
- `add_image_observation`: Whether to add visual observations
- `use_prev_action`: Include previous action in observation
- `crop_dim`: Image cropping dimensions
- `model`: Model architecture (`"ChaoticDwarvenGPT5"`)

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:128-167](), [sf_examples/nethack/nethack_params.py]()

## Parameter Validation and Defaults

The configuration system includes validation and default value management:

```mermaid
graph TD
    USER_INPUT["User Parameters<br/>CLI args, config files"] --> VALIDATION["Parameter Validation<br/>Type checking<br/>Range validation"]
    
    ENV_DEFAULTS["Environment Defaults<br/>override_default_params_func()"] --> MERGE["Parameter Merging"]
    CORE_DEFAULTS["Core SF Defaults<br/>Built into argument parser"] --> MERGE
    USER_INPUT --> MERGE
    
    VALIDATION --> FINAL_CONFIG["Final Configuration<br/>Validated parameter set"]
    MERGE --> FINAL_CONFIG
    
    FINAL_CONFIG --> TRAINING["Training Execution"]
```

**Default Parameter Sources:**
1. **Core Sample Factory defaults**: Built into the argument parser
2. **Environment-specific defaults**: Set by `override_default_params_func`
3. **User overrides**: Command line arguments and config files

**Parameter Precedence** (highest to lowest):
1. Command line arguments
2. Configuration files
3. Environment-specific defaults
4. Core Sample Factory defaults

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:169-213](), [sample_factory/cfg/arguments.py]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This page covers advanced features and specialized use cases in Sample Factory that go beyond basic training scenarios. These include Population-Based Training for hyperparameter optimization, creating custom neural network architectures, multi-agent environments, and specialized training techniques.

For basic environment integration, see [Environment Integration](#5). For standard training procedures, see [Training System](#4). For configuration of standard parameters, see [Configuration](#7).

## Population-Based Training (PBT)

Population-Based Training enables automatic hyperparameter optimization by maintaining multiple policies that compete and evolve during training. Sample Factory implements PBT through policy replacement, mutation, and performance-based selection.

### PBT Architecture

```mermaid
graph TB
    subgraph "Population of Policies"
        P0["Policy 0<br/>(Reference)"]
        P1["Policy 1"]
        P2["Policy 2"]
        P3["Policy 3"]
    end
    
    subgraph "PBT Controller"
        PBT["PopulationBasedTraining"]
        EVAL["Performance Evaluation"]
        SELECT["Selection & Replacement"]
        MUTATE["Parameter Mutation"]
    end
    
    subgraph "Policy Management"
        CFG_FILES["policy_XX_cfg.json"]
        REWARD_FILES["policy_XX_reward_shaping.json"]
        PARAM_SERVER["ParameterServer"]
    end
    
    subgraph "Hyperparameters"
        HP_TUNE["HYPERPARAMS_TO_TUNE<br/>learning_rate<br/>exploration_loss_coeff<br/>value_loss_coeff<br/>max_grad_norm<br/>ppo_clip_ratio"]
        SPECIAL["SPECIAL_PERTURBATION<br/>gamma<br/>batch_size<br/>vtrace_rho"]
    end
    
    P0 --> EVAL
    P1 --> EVAL
    P2 --> EVAL
    P3 --> EVAL
    
    EVAL --> SELECT
    SELECT --> MUTATE
    MUTATE --> CFG_FILES
    MUTATE --> REWARD_FILES
    
    PBT --> SELECT
    PBT --> MUTATE
    PBT --> PARAM_SERVER
    
    HP_TUNE --> MUTATE
    SPECIAL --> MUTATE
```

Sources: [sample_factory/pbt/population_based_training.py:107-416]()

### PBT Implementation Details

The `PopulationBasedTraining` class orchestrates the evolutionary process:

**Core Components:**
- **Policy Evaluation**: Tracks performance using `pbt_target_objective` (typically reward)
- **Selection**: Identifies best and worst performing policies using `pbt_replace_fraction`
- **Mutation**: Perturbs hyperparameters using configurable mutation rates
- **Replacement**: Copies successful policies and mutates their parameters

**Key Configuration Parameters:**
- `with_pbt=True`: Enables PBT
- `pbt_period_env_steps`: How often to evaluate and potentially replace policies
- `pbt_replace_fraction`: Fraction of population to replace each period
- `pbt_mutation_rate`: Probability of mutating each hyperparameter
- `pbt_perturb_min`/`pbt_perturb_max`: Mutation strength bounds

**Mutation Strategies:**
```mermaid
graph LR
    PARAM["Parameter Value"] --> CHECK{"Mutation Rate<br/>Probability"}
    CHECK -->|Skip| PARAM
    CHECK -->|Mutate| TYPE{"Parameter Type"}
    
    TYPE -->|Float| PERTURB["perturb_float()"]
    TYPE -->|Bool| FLIP["Toggle Value"]
    TYPE -->|Special| SPECIAL["Custom Function"]
    
    SPECIAL --> GAMMA["perturb_exponential_decay()"]
    SPECIAL --> BATCH["perturb_batch_size()"]
    SPECIAL --> VTRACE["perturb_vtrace()"]
    
    PERTURB --> NEW["New Value"]
    FLIP --> NEW
    GAMMA --> NEW
    BATCH --> NEW
    VTRACE --> NEW
```

Sources: [sample_factory/pbt/population_based_training.py:24-84](), [sample_factory/pbt/population_based_training.py:209-271]()

### Signal-Based Communication

PBT uses Sample Factory's signal-slot system for coordination:

**Signal Types:**
- `update_cfg_signal(policy_id)`: Updates learner configuration
- `save_model_signal(policy_id)`: Triggers model checkpoint save
- `load_model_signal(policy_id)`: Loads model from another policy

The system ensures atomic operations during policy replacement by using saved model callbacks.

Sources: [sample_factory/pbt/population_based_training.py:95-105](), [sample_factory/pbt/population_based_training.py:184-196]()

## Custom Neural Network Architectures

Sample Factory provides a flexible system for implementing custom neural network components through the model factory pattern.

### Custom Encoder Architecture

```mermaid
graph TB
    subgraph "Model Factory System"
        FACTORY["global_model_factory()"]
        REG["register_encoder_factory()"]
        CREATE["make_custom_encoder()"]
    end
    
    subgraph "Custom Encoder Implementation"
        BASE["Encoder (Base Class)"]
        CUSTOM["CustomEncoder"]
        CONV["Conv2d Layers"]
        NONLIN["nonlinearity(cfg)"]
        OUT_SIZE["get_out_size()"]
    end
    
    subgraph "Integration Points"
        ENV_REG["register_env()"]
        COMP_REG["register_custom_components()"]
        PARSE["parse_custom_args()"]
    end
    
    FACTORY --> REG
    REG --> CREATE
    CREATE --> CUSTOM
    
    BASE --> CUSTOM
    CUSTOM --> CONV
    CUSTOM --> NONLIN
    CUSTOM --> OUT_SIZE
    
    COMP_REG --> ENV_REG
    COMP_REG --> REG
    COMP_REG --> PARSE
```

Sources: [sf_examples/train_custom_env_custom_model.py:99-137]()

### Custom Model Implementation

The `CustomEncoder` demonstrates the key patterns for custom architectures:

**Required Methods:**
- `__init__(self, cfg, obs_space)`: Initialize with configuration and observation space
- `forward(self, obs_dict)`: Process observations and return features
- `get_out_size(self)`: Return the dimensionality of output features

**Architecture Design:**
```python
# Key components from CustomEncoder
conv_layers = [
    nn.Conv2d(1, 8, 3, stride=2),
    nonlinearity(cfg),  # Respects cfg.nonlinearity setting
    nn.Conv2d(8, 16, 2, stride=1),
    nonlinearity(cfg),
]

self.conv_head = nn.Sequential(*conv_layers)
self.conv_head_out_size = calc_num_elements(self.conv_head, obs_shape)
```

**Integration Pattern:**
1. Create encoder factory function: `make_custom_encoder(cfg, obs_space)`
2. Register with global factory: `global_model_factory().register_encoder_factory(make_custom_encoder)`
3. Call registration in script setup: `register_custom_components()`

Sources: [sf_examples/train_custom_env_custom_model.py:99-136]()

### Observation Normalization

Advanced normalization techniques are implemented through PyTorch modules that integrate with the training pipeline.

```mermaid
graph LR
    subgraph "Normalization Pipeline"
        OBS["Raw Observations"] --> NORM["ObservationNormalizer"]
        NORM --> CLONE["_clone_tensordict()"]
        CLONE --> MEAN["Subtract Mean"]
        MEAN --> SCALE["Apply Scaling"]
        SCALE --> RMS["RunningMeanStdDictInPlace"]
        RMS --> FINAL["Normalized Observations"]
    end
    
    subgraph "Running Statistics"
        RMS_MODULE["RunningMeanStdInPlace"]
        RUNNING_MEAN["running_mean buffer"]
        RUNNING_VAR["running_var buffer"]
        COUNT["count buffer"]
        
        RMS_MODULE --> RUNNING_MEAN
        RMS_MODULE --> RUNNING_VAR
        RMS_MODULE --> COUNT
    end
```

Sources: [sample_factory/utils/normalize.py:24-76](), [sample_factory/algo/utils/running_mean_std.py:22-111]()

## Multi-Agent Training

Sample Factory supports multi-agent environments through specialized environment interfaces and policy management.

### Multi-Agent Environment Structure

```mermaid
graph TB
    subgraph "Multi-Agent Environment"
        MULTI_ENV["CustomMultiEnv"]
        AGENTS["num_agents = 2"]
        ACTIVE["inactive_steps[]"]
        REWARDS["episode_rewards[]"]
        SHAPING["reward_shaping[]"]
    end
    
    subgraph "Environment Interface"
        GYM["gym.Env"]
        TRAINING["TrainingInfoInterface"]
        REWARD_IF["RewardShapingInterface"]
        
        MULTI_ENV --> GYM
        MULTI_ENV --> TRAINING
        MULTI_ENV --> REWARD_IF
    end
    
    subgraph "Agent Management"
        OBS["_obs() -> List[np.ndarray]"]
        STEP["step(actions) -> obs, rewards, terminated, truncated, infos"]
        RESET["reset() -> obs, infos"]
        INACTIVE["Agent Deactivation Logic"]
    end
    
    subgraph "Configuration"
        IS_MULTI["is_multiagent = True"]
        NUM_POLICIES["num_policies = 2"]
        POLICY_MAP["Policy Assignment"]
    end
    
    MULTI_ENV --> OBS
    MULTI_ENV --> STEP
    MULTI_ENV --> RESET
    MULTI_ENV --> INACTIVE
    
    AGENTS --> IS_MULTI
    IS_MULTI --> NUM_POLICIES
    NUM_POLICIES --> POLICY_MAP
```

Sources: [sf_examples/train_custom_multi_env.py:26-127]()

### Multi-Agent Implementation Details

**Key Requirements:**
- Set `is_multiagent = True` and `num_agents = N`
- Return lists of observations, rewards, terminated, truncated, and info dicts
- Implement agent activity management through `is_active` info field
- Support per-agent reward shaping via `set_reward_shaping(reward_shaping, agent_idx)`

**Agent Activity Management:**
```python
# Deactivate agents randomly for testing
for agent_idx in range(self.num_agents):
    if self.inactive_steps[agent_idx] > 0:
        self.inactive_steps[agent_idx] -= 1
    else:
        if random.random() < 0.005:
            self.inactive_steps[agent_idx] = random.randint(1, 48)
    
    infos[agent_idx]["is_active"] = self.inactive_steps[agent_idx] <= 0
```

**Auto-Reset Behavior:**
Multi-agent environments must auto-reset when episodes terminate:
```python
if time_out:
    # multi-agent environments should auto-reset!
    obs, infos = self.reset()
else:
    obs = self._obs()
```

Sources: [sf_examples/train_custom_multi_env.py:69-111]()

## Advanced Environment Wrappers

Sample Factory provides sophisticated environment wrappers for specialized training scenarios.

### Wrapper Hierarchy

```mermaid
graph TB
    subgraph "Observation Wrappers"
        RESIZE["ResizeWrapper<br/>Frame resizing + grayscale"]
        CHW["PixelFormatChwWrapper<br/>HWC to CHW conversion"]
        NUMPY["NumpyObsWrapper<br/>LazyFrames to numpy"]
    end
    
    subgraph "Training Wrappers"
        REWARD_SCALE["RewardScalingWrapper<br/>Scale reward values"]
        TIME_LIMIT["TimeLimitWrapper<br/>Episode length limits"]
        CLIP_REWARD["ClipRewardEnv<br/>Reward clipping {-1,0,1}"]
    end
    
    subgraph "Atari-Specific Wrappers"
        NOOP["NoopResetEnv<br/>Random no-op starts"]
        FIRE["FireResetEnv<br/>Fire button reset"]
        EPISODIC["EpisodicLifeEnv<br/>Life loss = episode end"]
        MAXSKIP["MaxAndSkipEnv<br/>Frame skipping + pooling"]
    end
    
    subgraph "Utility Wrappers"
        RECORDING["RecordingWrapper<br/>Episode video capture"]
        EPISODE_COUNTER["EpisodeCounterWrapper<br/>Episode numbering"]
    end
```

Sources: [sample_factory/envs/env_wrappers.py:25-458]()

### Parameter Sharing Architecture

Advanced distributed training uses parameter servers for weight sharing between components.

```mermaid
graph TB
    subgraph "Parameter Sharing System"
        SERVER["ParameterServer"]
        SERIAL_CLIENT["ParameterClientSerial"]
        ASYNC_CLIENT["ParameterClientAsync"]
        VERSIONS["policy_versions tensor"]
    end
    
    subgraph "Synchronization"
        LOCK["_policy_lock"]
        UPDATE["update_weights()"]
        ENSURE["ensure_weights_updated()"]
        STATE_DICT["_shared_model_weights"]
    end
    
    subgraph "Model Management"
        ACTOR_CRITIC["actor_critic model"]
        INIT["on_weights_initialized()"]
        LOCAL_COPY["_init_local_copy()"]
        CLEANUP["cleanup()"]
    end
    
    SERVER --> SERIAL_CLIENT
    SERVER --> ASYNC_CLIENT
    SERVER --> VERSIONS
    
    SERIAL_CLIENT --> LOCK
    ASYNC_CLIENT --> LOCK
    LOCK --> UPDATE
    UPDATE --> ENSURE
    ENSURE --> STATE_DICT
    
    ACTOR_CRITIC --> INIT
    INIT --> LOCAL_COPY
    LOCAL_COPY --> CLEANUP
```

Sources: [sample_factory/algo/utils/model_sharing.py:17-163]()

## Advanced Training Configurations

### Brax Integration

Sample Factory supports high-throughput physics simulation through Brax integration with GPU acceleration.

**Key Features:**
- JAX-PyTorch tensor conversion via DLPack
- Vectorized environments with thousands of parallel agents
- GPU-accelerated action processing
- Custom rendering pipeline for visualization

**Configuration Pattern:**
```python
# Brax-specific parameters
env_agents=2048,           # High parallelization
batched_sampling=True,     # Single vectorized env
env_gpu_actions=True,      # GPU action processing
reward_scale=0.01,         # Reward normalization
```

Sources: [sf_examples/brax/train_brax.py:44-125](), [sf_examples/brax/train_brax.py:160-204]()

### SLURM Integration

For large-scale experiments, Sample Factory provides SLURM cluster integration.

**Launcher Features:**
- Automatic sbatch script generation
- GPU and CPU resource allocation
- Job monitoring and cancellation utilities
- Template-based customization

**Usage Pattern:**
```bash
# SLURM parameters
--slurm_gpus_per_job=1
--slurm_cpus_per_gpu=14
--slurm_partition=gpu
--slurm_workdir=/path/to/workdir
```

Sources: [sample_factory/launcher/run_slurm.py:23-148]()

---

# Page: Population-Based Training

# Population-Based Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



Population-Based Training (PBT) is Sample Factory's implementation of automated hyperparameter optimization during training. It maintains a population of policies that train simultaneously, periodically evaluating their performance and replacing underperforming policies with mutated variants of the best performers.

For information about multi-policy training without hyperparameter optimization, see [Multi-Agent Training](#8.3). For basic training configuration, see [Training Parameters](#7.2).

## Overview

PBT operates by running multiple policies concurrently and applying evolutionary principles to optimize both hyperparameters and model weights. The system periodically ranks policies by performance and replaces the worst performers with perturbed copies of the best performers.

### PBT Algorithm Flow

```mermaid
flowchart TD
    Init["Initialize Population"] --> Train["Train All Policies"]
    Train --> Eval["Evaluate Performance"]
    Eval --> Check{"Time for PBT Update?"}
    Check -->|No| Train
    Check -->|Yes| Rank["Rank Policies by Objective"]
    Rank --> Select["Select Best/Worst Policies"]
    Select --> Replace["Replace Worst with Mutated Best"]
    Replace --> Save["Save Model Checkpoints"]
    Save --> Load["Load Replacement Models"]
    Load --> Update["Update Hyperparameters"]
    Update --> Train
```

Sources: [sample_factory/pbt/population_based_training.py:107-416]()

## System Architecture

PBT integrates with Sample Factory's core training system through the observer pattern, monitoring training progress and intervening when performance evaluations trigger population updates.

### PBT Integration with Training System

```mermaid
flowchart TB
    subgraph "Runner System"
        Runner["Runner"]
        Writers["SummaryWriter[]"]
        EnvSteps["env_steps tracking"]
    end
    
    subgraph "PBT System"
        PBT["PopulationBasedTraining"]
        PolicyCfg["policy_cfg[]"]
        RewardShaping["policy_reward_shaping[]"]
    end
    
    subgraph "Learning Components"
        Learners["LearnerWorker[]"]
        Models["ActorCritic models"]
    end
    
    Runner --> PBT
    PBT --> PolicyCfg
    PBT --> RewardShaping
    PBT -->|"update_cfg_signal"| Learners
    PBT -->|"save_model_signal"| Learners  
    PBT -->|"load_model_signal"| Learners
    Learners -->|"saved_model"| PBT
    Writers --> PBT
    EnvSteps --> PBT
```

Sources: [sample_factory/pbt/population_based_training.py:107-189](), [sample_factory/algo/runners/runner.py:52-74]()

## Configuration and Hyperparameters

### Tunable Parameters

PBT can optimize various categories of hyperparameters defined in `HYPERPARAMS_TO_TUNE`:

| Parameter Category | Examples | Perturbation Method |
|-------------------|----------|-------------------|
| Learning rates | `learning_rate` | `perturb_float` |
| Loss coefficients | `exploration_loss_coeff`, `value_loss_coeff` | `perturb_float` |
| PPO parameters | `ppo_clip_ratio`, `ppo_clip_value` | `perturb_float` |
| Gradient clipping | `max_grad_norm` | `perturb_float` |
| Exponential decay | `gamma`, `adam_beta1` | `perturb_exponential_decay` |
| Batch sizes | `batch_size` | `perturb_batch_size` |

Sources: [sample_factory/pbt/population_based_training.py:58-84]()

### Hyperparameter Perturbation

```mermaid
flowchart TD
    Start["Parameter to Mutate"] --> Check{"Mutation Rate Check"}
    Check -->|"Skip"| Keep["Keep Original Value"]
    Check -->|"Mutate"| Default{"Reset to Default?"}
    Default -->|"Yes (1% chance)"| Reset["Use Default Value"]
    Default -->|"No"| Type{"Parameter Type?"}
    Type -->|"Special"| Special["Apply Special Perturbation"]
    Type -->|"Float"| Float["perturb_float()"]
    Type -->|"Bool"| Bool["Flip Boolean"]
    Special --> Done["New Parameter Value"]
    Float --> Done
    Bool --> Done
    Reset --> Done
    Keep --> Done
```

Sources: [sample_factory/pbt/population_based_training.py:209-249]()

## Population Management

### Policy Evaluation and Selection

The `_update_policy` method implements the core PBT logic:

```mermaid
flowchart TD
    Objective["Get Target Objective Stats"] --> Sufficient{"Enough Data?"}
    Sufficient -->|No| Skip["Skip Update"]
    Sufficient -->|Yes| Rank["Rank All Policies"]
    Rank --> Split["Split into Best/Worst"]
    Split --> CheckPolicy{"Current Policy in Worst?"}
    CheckPolicy -->|No| Skip
    CheckPolicy -->|Yes| Gap{"Performance Gap Large Enough?"}
    Gap -->|No| KeepSelf["Keep Current Config"]
    Gap -->|Yes| SelectBest["Select Random Best Policy"]
    SelectBest --> Replace["Replace with Mutated Copy"]
    KeepSelf --> Save["Save and Update"]
    Replace --> Save
```

Sources: [sample_factory/pbt/population_based_training.py:296-366]()

### Model Replacement Process

When a policy needs replacement, PBT coordinates model weight copying and configuration updates:

```mermaid
sequenceDiagram
    participant PBT as "PopulationBasedTraining"
    participant LP as "LearnerWorker (policy_id)"
    participant LR as "LearnerWorker (replacement)"
    participant R as "Runner"
    
    PBT->>LR: save_model_signal
    LR->>LR: Save checkpoint
    LR->>PBT: saved_model signal
    PBT->>LP: load_model_signal(replacement_id)
    LP->>LP: Load replacement checkpoint
    PBT->>LP: update_cfg_signal
    LP->>LP: Update hyperparameters
    PBT->>R: update_reward_shaping
    R->>R: Propagate to samplers
```

Sources: [sample_factory/pbt/population_based_training.py:367-388]()

## Reward Shaping Optimization

Beyond hyperparameters, PBT can optimize environment reward shaping parameters:

### Reward Categories

```mermaid
flowchart LR
    DefaultShaping["Default Reward Shaping"] --> Categories["Environment-Specific Categories"]
    Categories --> Doom["doom_: delta, selected_weapon"]
    Categories --> Custom["Custom Environment Rewards"]
    
    Perturbation["Reward Perturbation"] --> TupleHandling["Handle Tuple Values"]
    Perturbation --> ScalarHandling["Handle Scalar Values"]
```

Sources: [sample_factory/pbt/population_based_training.py:68-71](), [sample_factory/pbt/population_based_training.py:255-271]()

## Configuration Files and Persistence

PBT maintains policy-specific configurations that persist across training sessions:

| File Type | Location | Purpose |
|-----------|----------|---------|
| Policy Config | `policy_{id:02d}_cfg.json` | Hyperparameter values |
| Reward Shaping | `policy_{id:02d}_reward_shaping.json` | Environment reward weights |

### Configuration Loading

```mermaid
flowchart TD
    Init["PBT Initialization"] --> CheckFiles{"Config Files Exist?"}
    CheckFiles -->|Yes| Load["Load from Files"]
    CheckFiles -->|No| Create["Create New Configs"]
    Create --> Mutate{"Policy ID > 0?"}
    Mutate -->|Yes| Perturb["Apply Initial Perturbation"]
    Mutate -->|No| Default["Keep Default Values"]
    Load --> Validate["Validate and Save"]
    Perturb --> Validate
    Default --> Validate
```

Sources: [sample_factory/pbt/population_based_training.py:140-183]()

## Integration with Learner Components

PBT communicates with learner components through signal-slot connections and configuration updates:

### Learner Configuration Updates

The `Learner` class supports PBT through several mechanisms:

```mermaid
classDiagram
    class Learner {
        +new_cfg: Optional[Dict]
        +policy_to_load: Optional[PolicyID]
        +set_new_cfg(new_cfg)
        +set_policy_to_load(policy_id)
        +_maybe_update_cfg()
        +_maybe_load_policy()
    }
    
    class PopulationBasedTraining {
        +policy_cfg: List[Dict]
        +replacement_policy: Dict
        +_learner_update_cfg(policy_id)
        +on_saved_model(policy_id)
    }
    
    PopulationBasedTraining --> Learner : "configuration updates"
```

Sources: [sample_factory/algo/learning/learner.py:155-429](), [sample_factory/pbt/population_based_training.py:273-388]()

## Performance Monitoring and Summaries

PBT writes detailed summaries to TensorBoard for tracking optimization progress:

### Summary Categories

```mermaid
flowchart LR
    Summaries["PBT Summaries"] --> Cfg["zz_pbt/cfg_*"]
    Summaries --> Reward["zz_pbt/rew_*"]
    
    Cfg --> LR["Learning Rate Tracking"]
    Cfg --> Losses["Loss Coefficient Tracking"]
    
    Reward --> Categories["Environment-Specific Rewards"]
    Reward --> Shaping["Reward Shaping Parameters"]
```

Sources: [sample_factory/pbt/population_based_training.py:277-295]()

---

# Page: Custom Models

# Custom Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/09-environment-integrations/nethack.md](docs/09-environment-integrations/nethack.md)
- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/nethack/models/chaotic_dwarf.py](sf_examples/nethack/models/chaotic_dwarf.py)
- [sf_examples/nethack/nethack_env.py](sf_examples/nethack/nethack_env.py)
- [sf_examples/nethack/train_nethack.py](sf_examples/nethack/train_nethack.py)
- [sf_examples/nethack/utils/task_rewards.py](sf_examples/nethack/utils/task_rewards.py)
- [sf_examples/nethack/utils/wrappers/__init__.py](sf_examples/nethack/utils/wrappers/__init__.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This document covers how to create custom neural network architectures and encoders within Sample Factory. Custom models allow you to implement specialized network architectures for specific observation spaces, environments, or research requirements.

For general configuration of training parameters, see [Training Parameters](#7.2). For environment-specific integration, see [Environment System](#5.1).

## Model Architecture Overview

Sample Factory uses a modular model architecture where custom components can be plugged into the training pipeline through a factory pattern. The core abstraction is the `Encoder` class, which processes observations and produces feature representations for the policy and value networks.

```mermaid
graph TB
    subgraph "Model Factory System"
        Factory["global_model_factory()"] --> Registry["Encoder Registry"]
        Registry --> Creator["Encoder Factory Function"]
    end
    
    subgraph "Model Creation"
        Creator --> BaseEncoder["Encoder Base Class"]
        BaseEncoder --> CustomEncoder["Custom Encoder Implementation"]
    end
    
    subgraph "Training Integration"
        CustomEncoder --> ActorCritic["ActorCritic Model"]
        ActorCritic --> PolicyHead["Policy Head"]
        ActorCritic --> ValueHead["Value Head"]
    end
    
    subgraph "Observation Processing"
        ObsDict["Observation Dict"] --> CustomEncoder
        CustomEncoder --> Features["Feature Vector"]
        Features --> PolicyHead
        Features --> ValueHead
    end
```

**Model Factory and Registration Flow**

Sources: [sample_factory/algo/utils/context.py:19](), [sf_examples/train_custom_env_custom_model.py:134-137]()

## Creating Custom Encoders

Custom encoders must inherit from the `Encoder` base class and implement two key methods: `forward()` for processing observations and `get_out_size()` for reporting output dimensions.

### Basic Encoder Structure

```mermaid
graph TB
    subgraph "Encoder Interface"
        BaseEncoder["Encoder"]
        BaseEncoder --> Forward["forward(obs_dict)"]
        BaseEncoder --> GetSize["get_out_size()"]
    end
    
    subgraph "Implementation Requirements"
        Forward --> ObsProcessing["Process Observation Dict"]
        ObsProcessing --> FeatureVector["Return Feature Tensor"]
        GetSize --> OutputSize["Return Integer Size"]
    end
    
    subgraph "PyTorch Integration"
        BaseEncoder --> TorchModule["nn.Module"]
        TorchModule --> Parameters["Learnable Parameters"]
        TorchModule --> GPU["GPU/CPU Compatibility"]
    end
```

**Encoder Base Class and Required Methods**

### Simple Custom Encoder Example

The `CustomEncoder` class demonstrates basic encoder implementation with convolutional layers for image observations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `__init__()` | Initialize layers and compute output size | [sf_examples/train_custom_env_custom_model.py:102-116]() |
| `forward()` | Process observations through conv layers | [sf_examples/train_custom_env_custom_model.py:117-123]() |
| `get_out_size()` | Return computed output dimensions | [sf_examples/train_custom_env_custom_model.py:125-126]() |

Sources: [sf_examples/train_custom_env_custom_model.py:99-127](), [sample_factory/algo/utils/torch_utils.py:32]()

## Encoder Registration System

Custom encoders are registered through a factory function that returns encoder instances. The registration integrates with Sample Factory's component discovery system.

```mermaid
graph LR
    subgraph "Registration Process"
        FactoryFunc["make_custom_encoder()"]
        FactoryFunc --> EncoderInstance["Encoder Instance"]
        GlobalFactory["global_model_factory()"]
        GlobalFactory --> RegisterCall["register_encoder_factory()"]
        RegisterCall --> FactoryFunc
    end
    
    subgraph "Component Discovery"
        RegisterCall --> Discovery["Component Registration"]
        Discovery --> TrainingLoop["Training System"]
        TrainingLoop --> ModelCreation["Model Instantiation"]
        ModelCreation --> EncoderInstance
    end
    
    subgraph "Configuration Integration"
        Config["cfg: Config"]
        ObsSpace["obs_space: ObsSpace"]
        Config --> FactoryFunc
        ObsSpace --> FactoryFunc
    end
```

**Encoder Factory Registration and Discovery**

The registration follows this pattern:

1. Define factory function: `make_custom_encoder(cfg: Config, obs_space: ObsSpace) -> Encoder`
2. Register factory: `global_model_factory().register_encoder_factory(make_custom_encoder)`
3. Integrate with component registration: Called during `register_custom_components()`

Sources: [sf_examples/train_custom_env_custom_model.py:129-137](), [sample_factory/algo/utils/context.py:19]()

## Complex Multi-Component Encoder

The `ChaoticDwarvenGPT5` encoder demonstrates advanced encoder design with multiple specialized sub-encoders for different observation modalities.

### Component Architecture

```mermaid
graph TB
    subgraph "ChaoticDwarvenGPT5 Encoder"
        MainEncoder["ChaoticDwarvenGPT5"]
        MainEncoder --> ScreenEnc["ScreenEncoder"]
        MainEncoder --> ToplineEnc["TopLineEncoder"]
        MainEncoder --> BottomlineEnc["BottomLinesEncoder"]
        MainEncoder --> PrevActions["Previous Actions"]
    end
    
    subgraph "Sub-Encoder Details"
        ScreenEnc --> ConvLayers["Convolutional Layers"]
        ConvLayers --> FlattenFC["Flatten + FC"]
        
        ToplineEnc --> MessageProc["Message Processing"]
        MessageProc --> MessageFC["Message FC Layers"]
        
        BottomlineEnc --> StatsNorm["Stats Normalization"]
        StatsNorm --> StatsFC["Stats FC Layers"]
        
        PrevActions --> OneHot["One-Hot Encoding"]
    end
    
    subgraph "Output Combination"
        FlattenFC --> Concat["torch.cat()"]
        MessageFC --> Concat
        StatsFC --> Concat
        OneHot --> Concat
        Concat --> FinalFeatures["Final Feature Vector"]
    end
```

**Multi-Modal Encoder Architecture**

### Observation Space Handling

The encoder adapts to different observation keys and configurations:

| Configuration | Observation Keys | Encoder Selection |
|---------------|------------------|------------------|
| `use_tty_only=True` | `tty_chars` | `TopLineEncoder`, `BottomLinesEncoder` |
| `use_tty_only=False` | `message`, `blstats` | `MessageEncoder`, `BLStatsEncoder` |
| `use_prev_action=True` | `prev_actions` | One-hot encoding |
| Always | `screen_image` | `ScreenEncoder` |

Sources: [sf_examples/nethack/models/chaotic_dwarf.py:236-299](), [sf_examples/nethack/models/chaotic_dwarf.py:246-274]()

## Integration with Training

Custom encoders integrate seamlessly with Sample Factory's training pipeline through the actor-critic architecture and parameter sharing system.

### Training Pipeline Integration

```mermaid
graph TB
    subgraph "Model Creation"
        Config["Configuration"]
        EnvInfo["Environment Info"]
        Config --> CreateAC["create_actor_critic()"]
        EnvInfo --> CreateAC
        CreateAC --> ActorCritic["ActorCritic Model"]
    end
    
    subgraph "Encoder Integration"
        ActorCritic --> EncoderFactory["Encoder Factory"]
        EncoderFactory --> CustomEncoder["Custom Encoder"]
        CustomEncoder --> SharedTrunk["Shared Encoder Trunk"]
    end
    
    subgraph "Parameter Sharing"
        SharedTrunk --> ParameterServer["Parameter Server"]
        ParameterServer --> LearnerWorkers["Learner Workers"]
        ParameterServer --> InferenceWorkers["Inference Workers"]
        ParameterServer --> RolloutWorkers["Rollout Workers"]
    end
    
    subgraph "Training Loop"
        RolloutWorkers --> Observations["Observations"]
        Observations --> CustomEncoder
        CustomEncoder --> PolicyActions["Policy Actions"]
        LearnerWorkers --> GradientUpdates["Gradient Updates"]
        GradientUpdates --> ParameterServer
    end
```

**Custom Encoder Training Integration**

### Parameter Sharing Across Workers

Custom encoders participate in the distributed parameter sharing system:

1. **Parameter Server**: Maintains master copy of encoder weights
2. **Weight Updates**: Learner workers update encoder parameters during training  
3. **Weight Distribution**: Updated weights shared with inference and rollout workers
4. **Version Tracking**: Parameter versions tracked for consistency

Sources: [sample_factory/algo/utils/model_sharing.py:17-44](), [sample_factory/model/actor_critic.py:12]()

## Best Practices

### Design Principles

| Principle | Implementation | Example |
|-----------|----------------|---------|
| **Modular Design** | Separate sub-encoders for different modalities | [sf_examples/nethack/models/chaotic_dwarf.py:188-234]() |
| **Configurable Architecture** | Use cfg parameters to control encoder behavior | [sf_examples/nethack/models/chaotic_dwarf.py:242-244]() |
| **Efficient Computation** | Use `calc_num_elements()` for output size calculation | [sf_examples/train_custom_env_custom_model.py:115]() |
| **Memory Format Optimization** | Specify `memory_format=torch.contiguous_format` | [sf_examples/nethack/models/chaotic_dwarf.py:287-289]() |

### Common Patterns

**Output Size Calculation**: Use `calc_num_elements()` utility to determine layer output sizes automatically rather than manual calculation.

**Observation Dictionary Access**: Always access observations through the dictionary interface with `obs_dict["obs"]` for the primary observation.

**JIT Optimization**: Wrap sub-encoders with `torch.jit.script()` for performance optimization in production models.

**Configuration Integration**: Accept configuration parameters in `__init__()` to make encoders adaptable to different experimental settings.

Sources: [sample_factory/algo/utils/torch_utils.py:32](), [sf_examples/nethack/models/chaotic_dwarf.py:246-251](), [sf_examples/train_custom_env_custom_model.py:102-104]()

---

# Page: Multi-Agent Training

# Multi-Agent Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/sampling/batched_sampling.py](sample_factory/algo/sampling/batched_sampling.py)
- [sample_factory/algo/sampling/non_batched_sampling.py](sample_factory/algo/sampling/non_batched_sampling.py)
- [sample_factory/algo/sampling/sampling_utils.py](sample_factory/algo/sampling/sampling_utils.py)
- [sample_factory/algo/utils/env_info.py](sample_factory/algo/utils/env_info.py)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This document covers Sample Factory's capabilities for training multiple agents simultaneously, including multi-agent environments, policy sharing, and coordination mechanisms. For information about Population-Based Training with multiple policies, see [Population-Based Training](#8.1). For custom environment creation in general, see [Custom Environments](#5.3).

## Overview

Sample Factory supports multi-agent training through several complementary mechanisms:

- **Multi-agent environments**: Environments where multiple agents act simultaneously in shared or separate spaces
- **Multi-policy training**: Training multiple different policies simultaneously, potentially with different hyperparameters
- **Agent-to-policy mapping**: Flexible assignment of agents to policies, enabling scenarios like self-play or heterogeneous agent populations
- **Coordinated sampling**: Synchronized collection of experience from multiple agents with different policies

The framework distinguishes between the number of agents (entities acting in the environment) and the number of policies (distinct neural networks being trained), allowing for flexible multi-agent scenarios.

Sources: [sample_factory/algo/utils/env_info.py:23-38](), [sf_examples/train_custom_multi_env.py:26-46]()

## Multi-Agent Environment Architecture

### Environment Information Structure

Multi-agent capabilities are tracked through the `EnvInfo` dataclass, which captures essential multi-agent properties:

```mermaid
graph TB
    subgraph "Environment Information"
        EnvInfo["EnvInfo"]
        NumAgents["num_agents: int"]
        ObsSpace["obs_space: gym.Space"]
        ActionSpace["action_space: gym.Space"]
        GPUActions["gpu_actions: bool"]
        GPUObs["gpu_observations: bool"]
    end
    
    subgraph "Multi-Agent Properties"
        AgentCount["Agent Count"]
        SharedSpaces["Shared Action/Obs Spaces"]
        DeviceConfig["GPU/CPU Configuration"]
    end
    
    EnvInfo --> NumAgents
    EnvInfo --> ObsSpace
    EnvInfo --> ActionSpace
    EnvInfo --> GPUActions
    EnvInfo --> GPUObs
    
    NumAgents --> AgentCount
    ObsSpace --> SharedSpaces
    ActionSpace --> SharedSpaces
    GPUActions --> DeviceConfig
    GPUObs --> DeviceConfig
```

Sources: [sample_factory/algo/utils/env_info.py:22-38]()

### Multi-Agent Environment Interface

Sample Factory expects multi-agent environments to follow specific conventions:

```mermaid
graph LR
    subgraph "Environment Interface"
        Reset["reset()"]
        Step["step(actions)"]
        Render["render()"]
    end
    
    subgraph "Multi-Agent Data Flow"
        ObsList["List[Observation]"]
        ActionsList["List[Action]"]
        RewardsList["List[Reward]"]
        DonesList["List[Done]"]
        InfosList["List[Info]"]
    end
    
    subgraph "Agent State Management"
        ActiveFlag["is_active flag"]
        AgentReset["Auto-reset handling"]
        EpisodeStats["Episode statistics"]
    end
    
    Reset --> ObsList
    ActionsList --> Step
    Step --> RewardsList
    Step --> DonesList
    Step --> InfosList
    
    InfosList --> ActiveFlag
    DonesList --> AgentReset
    InfosList --> EpisodeStats
```

Sources: [sf_examples/train_custom_multi_env.py:63-111](), [sample_factory/algo/sampling/non_batched_sampling.py:175-217]()

## Agent-to-Policy Mapping

### Policy Assignment System

The `AgentPolicyMapping` class manages the assignment of agents to policies, enabling flexible multi-agent scenarios:

```mermaid
graph TB
    subgraph "Policy Mapping System"
        PolicyMgr["AgentPolicyMapping"]
        GetPolicy["get_policy_for_agent()"]
        PolicyConfig["Policy Configuration"]
    end
    
    subgraph "Agent Identification"
        AgentIdx["agent_idx: int"]
        EnvIdx["env_idx: int"]
        GlobalEnvIdx["global_env_idx: int"]
    end
    
    subgraph "Policy Selection"
        PolicyID["PolicyID"]
        PBTMapping["PBT-based assignment"]
        StaticMapping["Static assignment"]
        RandomMapping["Random assignment"]
    end
    
    PolicyMgr --> GetPolicy
    GetPolicy --> AgentIdx
    GetPolicy --> EnvIdx
    GetPolicy --> GlobalEnvIdx
    
    GetPolicy --> PolicyID
    PolicyConfig --> PBTMapping
    PolicyConfig --> StaticMapping
    PolicyConfig --> RandomMapping
```

Sources: [sample_factory/algo/sampling/non_batched_sampling.py:58-60](), [sample_factory/algo/sampling/non_batched_sampling.py:211-213]()

### Actor State Management

Each agent maintains individual state through the `ActorState` class:

| Property | Type | Purpose |
|----------|------|---------|
| `curr_policy_id` | `PolicyID` | Currently assigned policy |
| `is_active` | `bool` | Whether agent is participating |
| `last_obs` | `Observation` | Latest observation |
| `last_rnn_state` | `Tensor` | RNN hidden state |
| `curr_traj_buffer` | `TensorDict` | Trajectory storage |
| `ready` | `bool` | Whether actions are available |

Sources: [sample_factory/algo/sampling/non_batched_sampling.py:25-95]()

## Sampling Strategies

### Non-Batched Multi-Agent Sampling

The `NonBatchedVectorEnvRunner` handles multi-agent scenarios where agents can be controlled by different policies:

```mermaid
graph TD
    subgraph "Non-Batched Sampling"
        VectorRunner["NonBatchedVectorEnvRunner"]
        ActorStates["actor_states[env][agent]"]
        PolicyRequests["Policy Requests"]
    end
    
    subgraph "Per-Agent Processing"
        IndividualPolicy["Individual Policy Assignment"]
        TrajectoryBuffers["Separate Trajectory Buffers"]
        ActionCollection["Action Collection"]
    end
    
    subgraph "Coordination"
        AllActorsReady["All Actors Ready Check"]
        SyncStep["Synchronized Environment Step"]
        EpisodeHandling["Episode Boundary Management"]
    end
    
    VectorRunner --> ActorStates
    ActorStates --> IndividualPolicy
    IndividualPolicy --> TrajectoryBuffers
    TrajectoryBuffers --> ActionCollection
    
    ActionCollection --> AllActorsReady
    AllActorsReady --> SyncStep
    SyncStep --> EpisodeHandling
    
    PolicyRequests --> IndividualPolicy
```

Sources: [sample_factory/algo/sampling/non_batched_sampling.py:313-329](), [sample_factory/algo/sampling/non_batched_sampling.py:449-501]()

### Batched Multi-Agent Sampling

The `BatchedVectorEnvRunner` provides optimized sampling for scenarios where all agents use the same policy:

```mermaid
graph LR
    subgraph "Batched Sampling"
        BatchedRunner["BatchedVectorEnvRunner"]
        SinglePolicy["Single Policy ID"]
        VectorizedOps["Vectorized Operations"]
    end
    
    subgraph "Efficiency Optimizations"
        SharedBuffers["Shared Memory Buffers"]
        BatchedInference["Batched Policy Inference"]
        VectorizedEnvStep["Vectorized Environment Steps"]
    end
    
    BatchedRunner --> SinglePolicy
    SinglePolicy --> VectorizedOps
    VectorizedOps --> SharedBuffers
    SharedBuffers --> BatchedInference
    BatchedInference --> VectorizedEnvStep
```

Sources: [sample_factory/algo/sampling/batched_sampling.py:85-102](), [sample_factory/algo/sampling/batched_sampling.py:130-131]()

## Environment Integration

### Custom Multi-Agent Environment Example

The framework includes a complete example of multi-agent environment implementation:

```mermaid
graph TB
    subgraph "CustomMultiEnv Implementation"
        EnvClass["CustomMultiEnv"]
        TrainingInterface["TrainingInfoInterface"]
        RewardInterface["RewardShapingInterface"]
    end
    
    subgraph "Multi-Agent Properties"
        NumAgents["num_agents = 2"]
        IsMultiAgent["is_multiagent = True"]
        ActionSpace["action_space: Discrete(2)"]
        ObsSpace["observation_space: Box"]
    end
    
    subgraph "Agent Management"
        InactiveSteps["inactive_steps[]"]
        EpisodeRewards["episode_rewards[]"]
        RewardShaping["reward_shaping[]"]
    end
    
    subgraph "Step Logic"
        ActionProcessing["Process Actions"]
        RewardCalculation["Calculate Rewards"]
        ActivityCheck["Check Agent Activity"]
        InfoGeneration["Generate Info Dicts"]
    end
    
    EnvClass --> TrainingInterface
    EnvClass --> RewardInterface
    EnvClass --> NumAgents
    EnvClass --> IsMultiAgent
    
    NumAgents --> InactiveSteps
    NumAgents --> EpisodeRewards
    NumAgents --> RewardShaping
    
    ActionProcessing --> RewardCalculation
    RewardCalculation --> ActivityCheck
    ActivityCheck --> InfoGeneration
```

Sources: [sf_examples/train_custom_multi_env.py:26-111]()

### Inactive Agent Handling

Sample Factory supports dynamic agent activation/deactivation:

| Mechanism | Implementation | Purpose |
|-----------|----------------|---------|
| `is_active` flag | `info["is_active"] = bool` | Mark agents as inactive |
| Experience masking | `policy_id = -1` for inactive | Exclude from learning |
| Reward zeroing | `rewards[agent_idx] = 0` | No reward for inactive agents |
| Auto-reactivation | Time-based or event-based | Return agents to active state |

Sources: [sf_examples/train_custom_multi_env.py:73-80](), [sample_factory/algo/sampling/non_batched_sampling.py:196-198](), [sample_factory/algo/sampling/non_batched_sampling.py:203]()

## Advanced Multi-Agent Features

### Reward Shaping Per Agent

Individual agents can have different reward shaping schemes:

```mermaid
graph LR
    subgraph "Per-Agent Reward Shaping"
        RewardInterface["RewardShapingInterface"]
        SetMethod["set_reward_shaping()"]
        AgentIndex["agent_idx: int | slice"]
    end
    
    subgraph "Reward Configuration"
        IndividualWeights["Individual Reward Weights"]
        SharedComponents["Shared Reward Components"]
        DynamicUpdates["Dynamic PBT Updates"]
    end
    
    RewardInterface --> SetMethod
    SetMethod --> AgentIndex
    AgentIndex --> IndividualWeights
    IndividualWeights --> SharedComponents
    SharedComponents --> DynamicUpdates
```

Sources: [sf_examples/train_custom_multi_env.py:116-120](), [sample_factory/algo/sampling/non_batched_sampling.py:106-108]()

### Policy Coordination and Synchronization

Multi-agent training requires careful coordination between policies:

```mermaid
graph TB
    subgraph "Policy Coordination"
        PolicySync["Policy Synchronization"]
        ActionCollection["Action Collection"]
        BufferManagement["Buffer Management"]
    end
    
    subgraph "Synchronization Points"
        AllActorsReady["_process_policy_outputs()"]
        EnvironmentStep["Synchronized env.step()"]
        TrajectoryFinalization["finalize_trajectory()"]
    end
    
    subgraph "Multi-Policy Scenarios"
        PolicyChanges["Policy Changes at Episode Boundary"]
        TrajectorySharing["Multi-Policy Trajectory Handling"]
        BufferCopying["Buffer Copying for Multiple Learners"]
    end
    
    PolicySync --> AllActorsReady
    ActionCollection --> AllActorsReady
    AllActorsReady --> EnvironmentStep
    EnvironmentStep --> TrajectoryFinalization
    
    TrajectoryFinalization --> PolicyChanges
    PolicyChanges --> TrajectorySharing
    TrajectorySharing --> BufferCopying
```

Sources: [sample_factory/algo/sampling/non_batched_sampling.py:449-501](), [sample_factory/algo/sampling/non_batched_sampling.py:219-286]()

### Training Configuration

Multi-agent training can be configured through several parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `num_policies` | Number of distinct policies to train | 1 |
| `batched_sampling` | Use batched vs non-batched sampling | True |
| `num_agents` | Agents per environment (env-specific) | 1 |
| `with_pbt` | Enable Population-Based Training | False |
| `policy_workers_per_policy` | Inference workers per policy | 1 |

The choice between batched and non-batched sampling depends on whether agents need different policies:

- **Batched sampling**: All agents use the same policy (more efficient)
- **Non-batched sampling**: Agents can use different policies (more flexible)

Sources: [tests/examples/test_example_multi.py:10-15](), [tests/examples/test_example_multi.py:31-40]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/sampling/evaluation_sampling_api.py](sample_factory/algo/sampling/evaluation_sampling_api.py)
- [sample_factory/algo/sampling/stats.py](sample_factory/algo/sampling/stats.py)
- [sample_factory/algo/sampling/sync_sampling_api.py](sample_factory/algo/sampling/sync_sampling_api.py)
- [sample_factory/algo/utils/tensor_utils.py](sample_factory/algo/utils/tensor_utils.py)
- [sample_factory/cfg/arguments.py](sample_factory/cfg/arguments.py)
- [sample_factory/eval.py](sample_factory/eval.py)
- [sf_examples/sampler/use_simplified_sampling_api.py](sf_examples/sampler/use_simplified_sampling_api.py)
- [tests/algo/test_learner.py](tests/algo/test_learner.py)

</details>



This document provides a comprehensive reference for Sample Factory's public APIs. These APIs enable users to integrate Sample Factory's training and evaluation capabilities into custom applications, create custom sampling workflows, and extend the framework's functionality.

For configuration and parameter details, see [Configuration](#7). For environment integration patterns, see [Environment Integration](#5). For advanced training concepts, see [Advanced Topics](#8).

## API Overview

Sample Factory exposes three main categories of APIs that work together to provide flexible access to the framework's capabilities:

```mermaid
graph TB
    subgraph "Core APIs"
        RUNNER["Runner"]
        CONFIG_API["Configuration APIs<br/>parse_sf_args()<br/>parse_full_cfg()"]
        EVAL_FUNC["Evaluation Functions<br/>do_eval()<br/>generate_trajectories()"]
    end
    
    subgraph "Sampling APIs"
        EVAL_API["EvalSamplingAPI<br/>Asynchronous Evaluation"]
        SYNC_API["SyncSamplingAPI<br/>Synchronous Sampling"]
        SAMPLING_LOOP["SamplingLoop<br/>Event-driven Sampling"]
    end
    
    subgraph "Utility APIs"
        TENSOR_UTILS["Tensor Utilities<br/>clone_tensor()<br/>cat_tensors()"]
        STATS_UTILS["Statistics Handlers<br/>timing_msg_handler()<br/>stats_msg_handler()"]
        CONFIG_UTILS["Configuration Utilities<br/>cfg_dict()<br/>verify_cfg()"]
    end
    
    CONFIG_API --> EVAL_FUNC
    CONFIG_API --> EVAL_API
    CONFIG_API --> SYNC_API
    
    EVAL_FUNC --> EVAL_API
    SYNC_API --> SAMPLING_LOOP
    EVAL_API --> SAMPLING_LOOP
    
    SAMPLING_LOOP --> TENSOR_UTILS
    SAMPLING_LOOP --> STATS_UTILS
    EVAL_FUNC --> CONFIG_UTILS
```

Sources: [sample_factory/eval.py](), [sample_factory/cfg/arguments.py](), [sample_factory/algo/sampling/evaluation_sampling_api.py](), [sample_factory/algo/sampling/sync_sampling_api.py](), [sample_factory/algo/utils/tensor_utils.py](), [sample_factory/algo/sampling/stats.py]()

## Core APIs

The core APIs provide the primary entry points for training and evaluation workflows. These APIs handle configuration parsing, model evaluation, and high-level orchestration.

### Configuration APIs

```mermaid
graph LR
    CLI_ARGS["Command Line Arguments"] --> PARSE_SF["parse_sf_args()"]
    PARSE_SF --> PARSER["ArgumentParser"]
    PARSER --> PARSE_FULL["parse_full_cfg()"]
    PARSE_FULL --> CONFIG["Config Object"]
    CONFIG --> VERIFY["verify_cfg()"]
    VERIFY --> VALIDATED_CONFIG["Validated Config"]
    
    CONFIG --> LOAD_CHECKPOINT["load_from_checkpoint()"]
    LOAD_CHECKPOINT --> MERGED_CONFIG["Merged Config"]
```

**Key Functions:**
- `parse_sf_args(argv, evaluation)` - Parse known Sample Factory arguments [sample_factory/cfg/arguments.py:24-52]()
- `parse_full_cfg(parser, argv)` - Parse complete configuration from arguments [sample_factory/cfg/arguments.py:55-63]()
- `verify_cfg(cfg, env_info)` - Validate configuration compatibility [sample_factory/cfg/arguments.py:105-201]()
- `load_from_checkpoint(cfg)` - Load configuration from saved checkpoint [sample_factory/cfg/arguments.py:227-261]()

### Evaluation APIs

```mermaid
graph TB
    DO_EVAL["do_eval(cfg)"] --> SETUP["Environment Setup<br/>obtain_env_info_in_a_separate_process()"]
    SETUP --> GEN_TRAJ["generate_trajectories()"]
    GEN_TRAJ --> EVAL_API["EvalSamplingAPI"]
    EVAL_API --> SAMPLING["Trajectory Sampling"]
    SAMPLING --> STATS["Statistics Collection"]
    STATS --> SAVE["Save Results<br/>_save_eval_results()"]
    STATS --> PRINT["Print Summaries<br/>_print_eval_summaries()"]
```

**Key Functions:**
- `do_eval(cfg)` - Main evaluation entry point [sample_factory/eval.py:113-119]()
- `generate_trajectories(cfg, env_info, sample_env_episodes)` - Generate trajectory data [sample_factory/eval.py:77-110]()

Sources: [sample_factory/eval.py:1-120](), [sample_factory/cfg/arguments.py:24-296]()

## Sampling APIs

The sampling APIs provide fine-grained control over data collection and evaluation processes. These APIs are designed for custom training loops and evaluation scenarios.

### EvalSamplingAPI

The `EvalSamplingAPI` provides asynchronous evaluation capabilities with full control over the sampling process:

```mermaid
graph TB
    INIT["EvalSamplingAPI.__init__()"] --> SETUP_BUFFERS["BufferMgr Setup"]
    SETUP_BUFFERS --> SETUP_PARAM["ParameterServer Setup"]
    SETUP_PARAM --> SETUP_LEARNERS["Learner Initialization"]
    SETUP_LEARNERS --> SAMPLING_LOOP["SamplingLoop Creation"]
    
    START["start()"] --> MODEL_INIT["Model Initialization"]
    MODEL_INIT --> ASYNC_SAMPLING["Asynchronous Sampling"]
    
    ASYNC_SAMPLING --> NEW_TRAJ["_on_new_trajectories()"]
    NEW_TRAJ --> STATS_UPDATE["Statistics Update"]
    
    STOP["stop()"] --> JOIN_THREAD["Thread Cleanup"]
```

**Key Methods:**
- `init()` - Initialize sampling components [sample_factory/algo/sampling/evaluation_sampling_api.py:255-283]()
- `start(init_model_data)` - Begin sampling process [sample_factory/algo/sampling/evaluation_sampling_api.py:300-303]()
- `stop()` - Stop sampling and cleanup [sample_factory/algo/sampling/evaluation_sampling_api.py:312-315]()

**Properties:**
- `eval_stats` - Access to collected statistics [sample_factory/algo/sampling/evaluation_sampling_api.py:285-288]()
- `eval_episodes` - Episode count per policy [sample_factory/algo/sampling/evaluation_sampling_api.py:291-292]()
- `total_samples` - Total samples collected [sample_factory/algo/sampling/evaluation_sampling_api.py:253]()

### SyncSamplingAPI

The `SyncSamplingAPI` provides synchronous trajectory collection for simple use cases:

```mermaid
graph LR
    INIT_SYNC["SyncSamplingAPI.__init__()"] --> SAMPLING_LOOP_SYNC["SamplingLoop"]
    SAMPLING_LOOP_SYNC --> THREAD_START["Thread Start"]
    
    START_SYNC["start()"] --> GET_TRAJ["get_trajectories_sync()"]
    GET_TRAJ --> TRAJ_QUEUE["Trajectory Queue"]
    TRAJ_QUEUE --> PROCESS["Process Trajectory"]
    PROCESS --> GET_TRAJ
    
    GET_TRAJ --> STOP_SYNC["stop()"]
```

**Key Methods:**
- `get_trajectories_sync()` - Synchronously retrieve trajectories [sample_factory/algo/sampling/sync_sampling_api.py:51-60]()
- `start(init_model_data)` - Start sampling [sample_factory/algo/sampling/sync_sampling_api.py:33-34]()
- `stop()` - Stop and join sampling thread [sample_factory/algo/sampling/sync_sampling_api.py:62-65]()

### SamplingLoop

The `SamplingLoop` is the core event-driven sampling engine used by both evaluation APIs:

**Key Components:**
- Event-driven architecture using signal-slot pattern [sample_factory/algo/sampling/evaluation_sampling_api.py:36-38]()
- Message handling system for stats and timing [sample_factory/algo/sampling/evaluation_sampling_api.py:69-78]()
- Trajectory callback system [sample_factory/algo/sampling/evaluation_sampling_api.py:188-200]()

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:1-316](), [sample_factory/algo/sampling/sync_sampling_api.py:1-66]()

## Utility APIs

The utility APIs provide supporting functionality for tensor operations, statistics handling, and configuration management.

### Tensor Utilities

```mermaid
graph TB
    INPUT_TENSOR["Tensor | np.ndarray"] --> CLONE["clone_tensor()"]
    INPUT_TENSOR --> UNSQUEEZE["unsqueeze_tensor()"]
    INPUT_TENSOR --> ENSURE_TORCH["ensure_torch_tensor()"]
    INPUT_TENSOR --> ENSURE_NUMPY["ensure_numpy_array()"]
    
    TENSOR_LIST["List[Tensor | np.ndarray]"] --> CAT["cat_tensors()"]
    
    DICT_LISTS["Dict[Any, List | Tensor]"] --> DICT_CAT["dict_of_lists_cat()"]
```

**Key Functions:**
- `clone_tensor(t)` - Clone tensors or numpy arrays [sample_factory/algo/utils/tensor_utils.py:10-14]()
- `cat_tensors(lt)` - Concatenate list of tensors [sample_factory/algo/utils/tensor_utils.py:24-28]()
- `ensure_torch_tensor(t)` - Convert to PyTorch tensor [sample_factory/algo/utils/tensor_utils.py:36-40]()
- `ensure_numpy_array(t)` - Convert to numpy array [sample_factory/algo/utils/tensor_utils.py:43-47]()

### Statistics Handlers

The statistics system uses a message-passing pattern for collecting training and evaluation metrics:

| Handler Function | Purpose | Message Key |
|-----------------|---------|-------------|
| `timing_msg_handler` | Process timing statistics | `"timing"` |
| `stats_msg_handler` | Process general statistics | `"stats"` |
| `samples_stats_handler` | Track sample collection | `SAMPLES_COLLECTED` |

**Usage Pattern:**
```python
# Handlers expect objects with specific attributes
# timing_msg_handler requires: obj.avg_stats (dict)
# stats_msg_handler requires: obj.stats (dict)
# samples_stats_handler requires: obj.samples_collected (list)
```

### Configuration Utilities

**Key Functions:**
- `cfg_dict(cfg)` - Convert config to AttrDict [sample_factory/cfg/arguments.py:204-208]()
- `cfg_str(cfg)` - Convert config to string representation [sample_factory/cfg/arguments.py:211-216]()
- `default_cfg(algo, env, experiment)` - Create default configuration [sample_factory/cfg/arguments.py:219-224]()

Sources: [sample_factory/algo/utils/tensor_utils.py:1-48](), [sample_factory/algo/sampling/stats.py:1-32](), [sample_factory/cfg/arguments.py:204-296]()

---

# Page: Core APIs

# Core APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)
- [sample_factory/algo/utils/torch_utils.py](sample_factory/algo/utils/torch_utils.py)
- [sample_factory/benchmarking/benchmarking_isaacgym_ant.txt](sample_factory/benchmarking/benchmarking_isaacgym_ant.txt)
- [sample_factory/train.py](sample_factory/train.py)

</details>



This document covers the main training APIs, Runner system, and core interfaces that form the foundation of Sample Factory's training pipeline. These APIs provide the primary entry points for launching experiments and orchestrating the distributed training process.

For environment-specific APIs and sampling interfaces, see [Sampling APIs](#9.2). For utility functions and helper APIs, see [Utility APIs](#9.3).

## Main Training Entry Points

Sample Factory provides high-level entry points that abstract the complexity of distributed training setup and orchestration.

### Training Functions

The primary training interface is the `run_rl()` function, which handles the complete training lifecycle:

```python
def run_rl(cfg: Config) -> StatusCode
```

This function creates a runner, initializes all components, and executes the training loop. It internally calls `make_runner()` to construct the appropriate runner type based on configuration.

The `make_runner()` function creates the runner instance and optionally registers Population-Based Training:

```python
def make_runner(cfg: Config) -> Tuple[Config, Runner]
```

This function handles checkpoint resumption, selects between `SerialRunner` and `ParallelRunner` based on `cfg.serial_mode`, and integrates PBT if enabled.

**Training Flow Diagram**

```mermaid
graph TD
    RUNRL["run_rl(cfg)"] --> MAKERUNNER["make_runner(cfg)"]
    MAKERUNNER --> CHECKLOAD["maybe_load_from_checkpoint()"]
    CHECKLOAD --> RUNNERCHOICE{"cfg.serial_mode?"}
    RUNNERCHOICE -->|True| SERIAL["SerialRunner(cfg)"]
    RUNNERCHOICE -->|False| PARALLEL["ParallelRunner(cfg)"]
    SERIAL --> PBTCHECK{"cfg.with_pbt?"}
    PARALLEL --> PBTCHECK
    PBTCHECK -->|True| PBT["register PBT observer"]
    PBTCHECK -->|False| INIT["runner.init()"]
    PBT --> INIT
    INIT --> SUCCESS{"status == SUCCESS?"}
    SUCCESS -->|True| RUN["runner.run()"]
    SUCCESS -->|False| FAIL["return FAILURE"]
    RUN --> STATUS["return status"]
```

Sources: [sample_factory/train.py:31-41](), [sample_factory/train.py:12-28]()

## Runner System

The `Runner` class serves as the central orchestrator for the entire training process, managing component lifecycle, message passing, and coordination between samplers, learners, and batchers.

### Runner Class Architecture

The `Runner` class inherits from both `EventLoopObject` and `Configurable`, providing event-driven communication and configuration management:

```python
class Runner(EventLoopObject, Configurable):
    def __init__(self, cfg, unique_name=None)
    def init(self) -> StatusCode
    def run(self) -> StatusCode
```

Key responsibilities include:
- **Component Management**: Creates and manages learners, batchers, and samplers
- **Message Handling**: Processes statistics, timing, and training progress messages  
- **Checkpointing**: Coordinates periodic saving and loading of model checkpoints
- **Monitoring**: Collects and reports performance metrics and training statistics
- **Lifecycle**: Handles initialization, training loop execution, and graceful shutdown

**Runner Component Relationships**

```mermaid
graph TB
    RUNNER["Runner"] --> EVENTLOOP["EventLoop"]
    RUNNER --> BUFFERMGR["BufferMgr"]
    RUNNER --> LEARNERS["Dict[PolicyID, LearnerWorker]"]
    RUNNER --> BATCHERS["Dict[PolicyID, Batcher]"]
    RUNNER --> SAMPLER["AbstractSampler"]
    
    RUNNER --> MSGHANDLERS["msg_handlers"]
    RUNNER --> POLICYMSGHANDLERS["policy_msg_handlers"]
    RUNNER --> OBSERVERS["List[AlgoObserver]"]
    RUNNER --> WRITERS["Dict[int, SummaryWriter]"]
    
    EVENTLOOP --> TIMERS["List[Timer]"]
    TIMERS --> REPORTSTATS["_update_stats_and_print_report"]
    TIMERS --> SUMMARIES["_report_experiment_summaries"]
    TIMERS --> SAVEPERIODIC["_save_policy"]
    TIMERS --> SAVEBEST["_save_best_policy"]
```

Sources: [sample_factory/algo/runners/runner.py:80-87](), [sample_factory/algo/runners/runner.py:521-542]()

### Observer Pattern

The `AlgoObserver` abstract class enables extensible monitoring and custom behavior injection:

```python
class AlgoObserver:
    def on_init(self, runner: Runner) -> None
    def on_connect_components(self, runner: Runner) -> None  
    def on_start(self, runner: Runner) -> None
    def on_training_step(self, runner: Runner, training_iteration_since_resume: int) -> None
    def extra_summaries(self, runner: Runner, policy_id: PolicyID, env_steps: int, writer: SummaryWriter) -> None
    def on_stop(self, runner: Runner) -> None
```

This pattern allows Population-Based Training, custom logging, and other extensions to hook into the training lifecycle without modifying core Runner logic.

Sources: [sample_factory/algo/runners/runner.py:52-74]()

## Learner System

The `Learner` class implements the core policy optimization logic, handling neural network updates, checkpointing, and training statistics collection.

### Learner Class Interface

```python
class Learner(Configurable):
    def __init__(self, cfg: Config, env_info: EnvInfo, policy_versions_tensor: Tensor, 
                 policy_id: PolicyID, param_server: ParameterServer)
    def init(self) -> InitModelData
    def save(self) -> bool
    def load_from_checkpoint(self, policy_id: PolicyID, load_progress: bool = True) -> None
```

The learner manages:
- **Model Architecture**: Creates and initializes actor-critic networks
- **Optimization**: Handles gradient computation, clipping, and parameter updates
- **Learning Rate Scheduling**: Supports multiple adaptive and fixed schedules
- **Loss Computation**: Implements PPO policy loss, value loss, and exploration losses
- **Checkpointing**: Saves and loads model states with versioning

### Learning Rate Schedulers

Sample Factory provides several learning rate scheduling strategies through a hierarchy of scheduler classes:

**Scheduler Class Hierarchy**

```mermaid
graph TD
    LRSCHEDULER["LearningRateScheduler"] --> KONSTANT["constant schedule"]
    LRSCHEDULER --> KLADAPTIVE["KlAdaptiveScheduler"]
    LRSCHEDULER --> LINEAR["LinearDecayScheduler"]
    
    KLADAPTIVE --> KLMINIBATCH["KlAdaptiveSchedulerPerMinibatch"]
    KLADAPTIVE --> KLEPOCH["KlAdaptiveSchedulerPerEpoch"]
    
    GETSCHEDULER["get_lr_scheduler(cfg)"] --> KONSTANT
    GETSCHEDULER --> KLMINIBATCH  
    GETSCHEDULER --> KLEPOCH
    GETSCHEDULER --> LINEAR
```

The `get_lr_scheduler()` function factory creates the appropriate scheduler based on `cfg.lr_schedule`:
- `"constant"`: Fixed learning rate
- `"kl_adaptive_minibatch"`: Adjusts LR based on KL divergence per minibatch
- `"kl_adaptive_epoch"`: Adjusts LR based on KL divergence per epoch  
- `"linear_decay"`: Linear decay from initial LR to zero

Sources: [sample_factory/algo/learning/learner.py:125-176](), [sample_factory/algo/learning/learner.py:103-114](), [sample_factory/algo/learning/learner.py:46-101]()

## Buffer Management

The buffer management system handles shared memory allocation, device placement, and tensor lifecycle for efficient data exchange between distributed components.

### BufferMgr Class

The `BufferMgr` class centralizes memory management for trajectory data and policy outputs:

```python
class BufferMgr(Configurable):
    def __init__(self, cfg, env_info: EnvInfo)
```

Key responsibilities:
- **Device Allocation**: Determines optimal device placement for different worker types
- **Trajectory Buffers**: Allocates shared memory tensors for environment trajectories  
- **Policy Output Buffers**: Manages tensors for action predictions and policy outputs
- **Queue Management**: Provides buffer queues for producer-consumer coordination

**Buffer Architecture**

```mermaid
graph TB
    BUFFERMGR["BufferMgr"] --> DEVICEMAP["buffers_per_device: Dict[Device, int]"]
    BUFFERMGR --> TRAJQUEUES["traj_buffer_queues: Dict[Device, MpQueue]"]
    BUFFERMGR --> TRAJTENSORS["traj_tensors_torch: Dict[Device, TensorDict]"]
    BUFFERMGR --> POLICYTENSORS["policy_output_tensors_torch: Dict[Device, ...]"]
    
    DEVICEMAP --> CPU["cpu"]
    DEVICEMAP --> GPU["cuda:0, cuda:1, ..."]
    
    TRAJTENSORS --> OBS["obs: observation tensors"]
    TRAJTENSORS --> ACTIONS["actions, action_logits, log_prob_actions"]
    TRAJTENSORS --> VALUES["values, rewards, dones"]
    TRAJTENSORS --> RNNSTATES["rnn_states"]
    TRAJTENSORS --> VALIDITY["policy_id, valids"]
```

### Device Management

The `policy_device()` function determines the appropriate device for policy computation:

```python
def policy_device(cfg: AttrDict, policy_id: PolicyID) -> torch.device
```

This function returns CPU for `cfg.device == "cpu"` or selects an appropriate CUDA device based on the policy ID and available GPUs.

Sources: [sample_factory/algo/utils/shared_buffers.py:152-240](), [sample_factory/algo/utils/shared_buffers.py:26-33]()

## Core Initialization APIs

### Model Initialization

The `model_initialization_data()` function creates the data structure needed to share model parameters across processes:

```python
def model_initialization_data(cfg: Config, policy_id: PolicyID, actor_critic: Module, 
                            policy_version: int, device: torch.device) -> InitModelData
```

This function returns a tuple containing policy ID, state dict (or None in serial mode), device, and policy version for parameter server initialization.

### Tensor Allocation

The buffer system provides several allocation functions for different tensor types:

- `alloc_trajectory_tensors()`: Allocates memory for complete trajectory data including observations, actions, rewards, and auxiliary information
- `alloc_policy_output_tensors()`: Creates tensors for policy predictions and RNN states
- `init_tensor()`: Low-level tensor allocation with device placement and memory sharing

**Tensor Allocation Flow**

```mermaid
graph TD
    ALLOCTRAJTENSORS["alloc_trajectory_tensors()"] --> OBSDICT["obs: TensorDict"]
    ALLOCTRAJTENSORS --> POLICYOUTS["policy outputs"]
    ALLOCTRAJTENSORS --> ENVOUTS["env outputs"]
    
    OBSDICT --> SPACES["for space in obs_space.spaces"]
    POLICYOUTS --> ACTIONS["actions, action_logits"]
    POLICYOUTS --> VALUES["values, log_prob_actions"]
    ENVOUTS --> REWARDS["rewards, dones, time_outs"]
    
    INITTENSOR["init_tensor()"] --> LEADINGDIMS["leading_dimensions"]
    INITTENSOR --> TENSORSHAPE["tensor_shape"]
    INITTENSOR --> DEVICE["device placement"]
    INITTENSOR --> SHARE["share_memory_()"]
```

Sources: [sample_factory/algo/learning/learner.py:116-123](), [sample_factory/algo/utils/shared_buffers.py:79-117](), [sample_factory/algo/utils/shared_buffers.py:35-57]()

---

# Page: Sampling APIs

# Sampling APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/batcher.py](sample_factory/algo/learning/batcher.py)
- [sample_factory/algo/learning/learner_worker.py](sample_factory/algo/learning/learner_worker.py)
- [sample_factory/algo/sampling/evaluation_sampling_api.py](sample_factory/algo/sampling/evaluation_sampling_api.py)
- [sample_factory/algo/sampling/inference_worker.py](sample_factory/algo/sampling/inference_worker.py)
- [sample_factory/algo/sampling/rollout_worker.py](sample_factory/algo/sampling/rollout_worker.py)
- [sample_factory/algo/sampling/sampler.py](sample_factory/algo/sampling/sampler.py)
- [sample_factory/algo/sampling/stats.py](sample_factory/algo/sampling/stats.py)
- [sample_factory/algo/sampling/sync_sampling_api.py](sample_factory/algo/sampling/sync_sampling_api.py)
- [sample_factory/algo/utils/heartbeat.py](sample_factory/algo/utils/heartbeat.py)
- [sample_factory/cfg/arguments.py](sample_factory/cfg/arguments.py)
- [sample_factory/eval.py](sample_factory/eval.py)
- [sf_examples/sampler/use_simplified_sampling_api.py](sf_examples/sampler/use_simplified_sampling_api.py)
- [tests/algo/test_learner.py](tests/algo/test_learner.py)

</details>



This document covers Sample Factory's sampling APIs that provide programmatic interfaces for collecting trajectories and episodes from trained models. These APIs are primarily used for evaluation, testing, and custom sampling scenarios outside of the main training loop.

For information about the core training APIs and Runner system, see [Core APIs](#9.1). For utility functions that support sampling operations, see [Utility APIs](#9.3).

## Overview

Sample Factory provides two main sampling APIs for different use cases:

| API | Purpose | Interface | Use Cases |
|-----|---------|-----------|-----------|
| `EvalSamplingAPI` | Evaluation and episode collection | Asynchronous with stats | Model evaluation, benchmarking, episode analysis |
| `SyncSamplingAPI` | Simple trajectory collection | Synchronous blocking calls | Custom sampling, research experiments, simple evaluation |

Both APIs are built on top of the `SamplingLoop` class, which handles the underlying sampling mechanics and can operate in either serial or parallel modes.

## API Architecture

```mermaid
graph TB
    subgraph "Public APIs"
        ESA["EvalSamplingAPI<br/>Evaluation & Stats Collection"]
        SSA["SyncSamplingAPI<br/>Synchronous Sampling"]
    end
    
    subgraph "Core Implementation"
        SL["SamplingLoop<br/>Event-driven sampling loop"]
        BM["BufferMgr<br/>Shared memory management"]
        PS["ParameterServer<br/>Model weight sharing"]
    end
    
    subgraph "Sampling Components"
        SAM["AbstractSampler<br/>SerialSampler | ParallelSampler"]
        RW["RolloutWorker<br/>Environment interaction"]
        IW["InferenceWorker<br/>Policy inference"]
    end
    
    subgraph "Environment Layer"
        ENV["Environment<br/>Via make_env system"]
    end
    
    ESA --> SL
    SSA --> SL
    SL --> BM
    SL --> PS
    SL --> SAM
    SAM --> RW
    SAM --> IW
    RW --> ENV
    
    style ESA fill:#e8f5e8
    style SSA fill:#e8f5e8
    style SL fill:#f3e5f5
```

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:234-316](), [sample_factory/algo/sampling/sync_sampling_api.py:16-66](), [sample_factory/algo/sampling/evaluation_sampling_api.py:31-233]()

## EvalSamplingAPI

The `EvalSamplingAPI` is designed for evaluation scenarios where you need to collect episodes and gather detailed statistics about model performance.

### Key Features

- **Asynchronous operation**: Runs sampling in a separate thread
- **Episode tracking**: Automatically tracks episodes per policy
- **Statistics collection**: Collects rewards, episode lengths, and custom metrics
- **Device management**: Handles GPU/CPU sampling device coordination

### Basic Usage Pattern

```mermaid
graph LR
    INIT["api = EvalSamplingAPI(cfg, env_info)<br/>api.init()"]
    START["api.start()<br/>Begin sampling"]
    MONITOR["Monitor progress<br/>api.eval_episodes<br/>api.eval_stats"]
    STOP["status = api.stop()<br/>Cleanup resources"]
    
    INIT --> START
    START --> MONITOR
    MONITOR --> STOP
    
    style INIT fill:#e1f5fe
    style START fill:#e8f5e8
    style MONITOR fill:#fff3e0
    style STOP fill:#ffebee
```

### Core Methods and Properties

| Method/Property | Description | Return Type |
|----------------|-------------|-------------|
| `init()` | Initialize sampling components | None |
| `start(init_model_data)` | Start sampling with model weights | None |
| `stop()` | Stop sampling and return status | `StatusCode` |
| `eval_stats` | Per-policy episode statistics | `Dict[str, List[List]]` |
| `eval_episodes` | Episode counts per policy | `List[List]` |
| `eval_env_steps` | Environment steps per policy | `List[int]` |

### Implementation Details

The `EvalSamplingAPI` manages several components internally:

```mermaid
graph TB
    subgraph "EvalSamplingAPI Components"
        API["`EvalSamplingAPI
        - cfg: Config
        - env_info: EnvInfo
        - total_samples: int`"]
        
        LOOP["`SamplingLoop
        - event_loop: EventLoop
        - policy_avg_stats: Dict
        - ready: bool`"]
        
        BUF["`BufferMgr
        - traj_tensors_torch: Dict
        - policy_versions: Tensor`"]
        
        PS["`ParameterServer[]
        - policy_id: PolicyID
        - param_client: Client`"]
        
        LEARN["`Learner[]
        - actor_critic: Model
        - init_model_data: Dict`"]
    end
    
    API --> LOOP
    API --> BUF
    API --> PS
    API --> LEARN
    LOOP --> BUF
    PS --> LEARN
    
    style API fill:#e8f5e8
```

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:234-316](), [sample_factory/algo/sampling/evaluation_sampling_api.py:255-282]()

## SyncSamplingAPI

The `SyncSamplingAPI` provides a simpler, synchronous interface for collecting trajectories one at a time. This is useful for research experiments, debugging, or scenarios where you need direct control over trajectory collection.

### Key Features

- **Synchronous operation**: Blocking calls for trajectory collection
- **Simple interface**: Single method to get trajectories
- **Automatic buffering**: Internal queue management
- **Thread-safe**: Safe to use from multiple threads

### Basic Usage Pattern

```mermaid
graph TD
    CREATE["sampler = SyncSamplingAPI(cfg, env_info)"]
    START["sampler.start()"]
    LOOP_START["while collecting:"]
    GET["traj = sampler.get_trajectories_sync()"]
    PROCESS["process(traj)"]
    CHECK["if traj is None:<br/>break"]
    STOP["status = sampler.stop()"]
    
    CREATE --> START
    START --> LOOP_START
    LOOP_START --> GET
    GET --> PROCESS
    PROCESS --> CHECK
    CHECK -->|continue| GET
    CHECK -->|break| STOP
    
    style CREATE fill:#e1f5fe
    style GET fill:#e8f5e8
    style STOP fill:#ffebee
```

### Core Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `__init__(cfg, env_info, ...)` | Create sampling API | `cfg`, `env_info`, optional `buffer_mgr`, `param_servers` | None |
| `start(init_model_data)` | Start sampling | Optional model initialization data | None |
| `get_trajectories_sync()` | Get next trajectory (blocking) | None | `Optional[TensorDict]` |
| `stop()` | Stop sampling | None | `StatusCode` |

Sources: [sample_factory/algo/sampling/sync_sampling_api.py:16-66](), [sample_factory/algo/sampling/sync_sampling_api.py:51-61]()

## SamplingLoop

The `SamplingLoop` is the core implementation that both APIs use internally. It manages the event-driven sampling process and coordinates between rollout workers, inference workers, and the environment.

### Architecture and Components

```mermaid
graph TB
    subgraph "SamplingLoop Internal Architecture"
        EL["`EventLoop
        - serial_mode: bool
        - owner: SamplingLoop`"]
        
        SAMPLER["`AbstractSampler
        - SerialSampler | ParallelSampler
        - rollout_workers: List
        - inference_workers: Dict`"]
        
        BM["`BufferMgr
        - traj_tensors_torch: Dict
        - traj_buffer_queues: Dict`"]
        
        PS["`ParameterServer[]
        - policy_versions: Tensor
        - param_client: Client`"]
        
        MSG["`Message Handlers
        - timing_msg_handler
        - stats_msg_handler
        - episodic_stats_handler`"]
    end
    
    EL --> SAMPLER
    EL --> MSG
    SAMPLER --> BM
    SAMPLER --> PS
    MSG --> EL
    
    style EL fill:#f3e5f5
    style SAMPLER fill:#e8f5e8
```

### Signal/Slot Communication

The `SamplingLoop` uses an event-driven architecture with signal/slot communication:

```mermaid
graph LR
    subgraph "Signals"
        MI["model_initialized"]
        TBA["trajectory_buffers_available"] 
        STOP["stop"]
    end
    
    subgraph "Event Handlers"
        OSS["on_sampler_started"]
        OSI["on_sampler_initialized"]
        ONT["on_new_trajectories"]
        PM["_process_msg"]
    end
    
    subgraph "Message Types"
        TIMING["TIMING_STATS"]
        STATS["STATS_KEY"]
        EPISODIC["EPISODIC"]
        SAMPLES["SAMPLES_COLLECTED"]
    end
    
    MI --> OSI
    TBA --> ONT
    STOP --> PM
    
    PM --> TIMING
    PM --> STATS
    PM --> EPISODIC
    PM --> SAMPLES
    
    style MI fill:#e8f5e8
    style TBA fill:#e8f5e8
    style STOP fill:#ffebee
```

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:31-233](), [sample_factory/algo/sampling/evaluation_sampling_api.py:82-89](), [sample_factory/algo/sampling/evaluation_sampling_api.py:125-143]()

## Usage Examples

### Evaluation with EvalSamplingAPI

The evaluation script demonstrates typical usage for model evaluation:

```python
def generate_trajectories(cfg: Config, env_info: EnvInfo, sample_env_episodes: int = 1024) -> StatusCode:
    sampler = EvalSamplingAPI(cfg, env_info)
    sampler.init()
    sampler.start()
    
    episodes_sampled = 0
    while episodes_sampled < sample_env_episodes:
        # Monitor progress
        policy_id = 0
        episodes_sampled = len(sampler.eval_episodes[policy_id])
        env_steps_sampled = sampler.total_samples
        
        # Print statistics periodically
        if time.time() - last_print > print_interval_sec:
            log.info(f"Progress: {episodes_sampled}/{sample_env_episodes} episodes sampled")
    
    status = sampler.stop()
    return status
```

Sources: [sample_factory/eval.py:77-111]()

### Simple Trajectory Collection

Example usage of `SyncSamplingAPI` for custom sampling scenarios:

```python
def generate_trajectories(cfg: Config, env_info: EnvInfo, sample_env_steps: int = 1_000_000) -> StatusCode:
    sampler = SyncSamplingAPI(cfg, env_info)
    sampler.start()
    
    sampled = 0
    while sampled < sample_env_steps:
        trajectory = sampler.get_trajectories_sync()
        if trajectory is None:
            break
            
        sampled += samples_per_trajectory(trajectory)
        # Process trajectory as needed
    
    status = sampler.stop()
    return status
```

Sources: [sf_examples/sampler/use_simplified_sampling_api.py:26-53]()

## Configuration and Customization

### Key Configuration Parameters

| Parameter | Description | Effect on Sampling |
|-----------|-------------|-------------------|
| `serial_mode` | Run all components in single process | Simplified debugging, slower performance |
| `num_workers` | Number of rollout workers | Parallel environment interaction |
| `policy_workers_per_policy` | Inference workers per policy | Parallel policy inference |
| `sample_env_episodes` | Target episode count for evaluation | Controls when evaluation stops |
| `episode_counter` | Enable episode number tracking | Required for proper evaluation statistics |

### Device Management

The sampling APIs automatically handle device placement for different components:

- **Rollout workers**: Can use CPU or GPU based on `actor_worker_gpus`
- **Inference workers**: Use `policy_device()` for model inference
- **Shared buffers**: Coordinate between sampling and inference devices

Sources: [sample_factory/cfg/arguments.py:113-120](), [sample_factory/algo/sampling/rollout_worker.py:94-95](), [sample_factory/algo/sampling/inference_worker.py:93-94]()

---

# Page: Utility APIs

# Utility APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/utils/make_env.py](sample_factory/algo/utils/make_env.py)
- [sample_factory/algo/utils/tensor_utils.py](sample_factory/algo/utils/tensor_utils.py)
- [sf_examples/isaacgym_examples/experiments/isaacgym_runs.py](sf_examples/isaacgym_examples/experiments/isaacgym_runs.py)
- [tests/envs/dmlab/test_dmlab.py](tests/envs/dmlab/test_dmlab.py)

</details>



This page documents the utility APIs and helper functions that support Sample Factory's core training and environment systems. These utilities provide common operations for tensor manipulation, environment creation and wrapping, multi-agent support, and data type conversions. For core training APIs, see [Core APIs](#9.1). For environment-specific functionality, see [Environment System](#5.1).

## Tensor Utilities

Sample Factory provides unified tensor utilities that work seamlessly with both PyTorch tensors and NumPy arrays. These utilities handle the complexity of working with mixed data types in distributed training environments.

### Tensor Operations

The `tensor_utils` module provides functions for common tensor operations that maintain compatibility between PyTorch and NumPy:

| Function | Purpose | Input Types | Output Type |
|----------|---------|-------------|-------------|
| `clone_tensor()` | Create deep copy | `Tensor \| np.ndarray` | Same as input |
| `unsqueeze_tensor()` | Add dimension | `Tensor \| np.ndarray` | Same as input |
| `cat_tensors()` | Concatenate list | `List[Tensor \| np.ndarray]` | Same as input elements |
| `dict_of_lists_cat()` | Concatenate dict values | `Dict[Any, List \| Tensor]` | In-place modification |

### Data Type Conversion

```mermaid
graph TB
    Input["Mixed Data Types<br/>Tensors, NumPy, Lists"] --> TensorUtils["tensor_utils module"]
    
    TensorUtils --> CloneTensor["clone_tensor()<br/>Deep copy operation"]
    TensorUtils --> UnsqueezeTensor["unsqueeze_tensor()<br/>Dimension expansion"]
    TensorUtils --> CatTensors["cat_tensors()<br/>Concatenation"]
    TensorUtils --> EnsureTorch["ensure_torch_tensor()<br/>Force PyTorch conversion"]
    TensorUtils --> EnsureNumpy["ensure_numpy_array()<br/>Force NumPy conversion"]
    
    CloneTensor --> Output1["Cloned Tensor/Array"]
    UnsqueezeTensor --> Output2["Expanded Tensor/Array"]
    CatTensors --> Output3["Concatenated Tensor/Array"]
    EnsureTorch --> Output4["PyTorch Tensor"]
    EnsureNumpy --> Output5["NumPy Array"]
```

**Sources:** [sample_factory/algo/utils/tensor_utils.py:10-48]()

## Environment Creation Utilities

The environment utilities provide a standardized interface for creating and wrapping environments, ensuring consistent behavior across different environment types and configurations.

### Environment Factory Functions

Sample Factory provides two main environment factory functions that handle different sampling modes:

```mermaid
graph LR
    Config["Configuration + env_config"] --> Factory{"Environment Factory"}
    
    Factory --> BatchedFactory["make_env_func_batched()<br/>Returns BatchedVecEnv"]
    Factory --> NonBatchedFactory["make_env_func_non_batched()<br/>Returns NonBatchedVecEnv"]
    
    BatchedFactory --> BatchedEnv["Batched Environment<br/>Dict[str, Tensor] observations<br/>Tensor rewards/dones"]
    NonBatchedFactory --> NonBatchedEnv["Non-Batched Environment<br/>List[Dict] observations<br/>List rewards/dones"]
    
    BatchedEnv --> BatchedSampler["Batched Sampler<br/>Vectorized operations"]
    NonBatchedEnv --> NonBatchedSampler["Non-Batched Sampler<br/>Individual agent processing"]
```

**Sources:** [sample_factory/algo/utils/make_env.py:338-352](), [sample_factory/algo/utils/make_env.py:372-382]()

### Environment Wrapper Hierarchy

The environment wrapper system ensures consistent data formats regardless of the underlying environment implementation:

```mermaid
graph TB
    RawEnv["Raw Environment<br/>Any observation format"] --> Wrapper1["Observation Format Wrappers"]
    
    Wrapper1 --> DictObs["BatchedDictObservationsWrapper<br/>Ensures Dict observations"]
    Wrapper1 --> NonBatchedDictObs["NonBatchedDictObservationsWrapper<br/>List of Dict observations"]
    
    DictObs --> MultiAgent1["Multi-Agent Wrappers"]
    NonBatchedDictObs --> MultiAgent2["Multi-Agent Wrappers"]
    
    MultiAgent1 --> BatchedMultiAgent["BatchedMultiAgentWrapper<br/>Single->Multi agent conversion"]
    MultiAgent2 --> NonBatchedMultiAgent["NonBatchedMultiAgentWrapper<br/>Single->Multi agent conversion"]
    
    BatchedMultiAgent --> FinalBatched["BatchedVecEnv<br/>Tensor conversion"]
    NonBatchedMultiAgent --> FinalNonBatched["NonBatchedVecEnv<br/>List format"]
    
    FinalBatched --> TensorOutput["Dict[str, Tensor] output"]
    FinalNonBatched --> ListOutput["List[Dict] output"]
```

**Sources:** [sample_factory/algo/utils/make_env.py:48-145](), [sample_factory/algo/utils/make_env.py:147-238](), [sample_factory/algo/utils/make_env.py:354-382]()

## Multi-Agent Environment Support

Sample Factory provides utilities to handle both single-agent and multi-agent environments through a unified interface.

### Multi-Agent Detection and Configuration

The system automatically detects multi-agent capabilities and configures environments accordingly:

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_multiagent_info()` | Extract agent count and multi-agent flag | `Tuple[bool, int]` |
| `is_multiagent_env()` | Check if environment supports multiple agents | `bool` |

### Multi-Agent Wrapper Types

```mermaid
graph TB
    SingleAgent["Single-Agent Environment"] --> Detection{"Multi-Agent Detection<br/>get_multiagent_info()"}
    MultiAgent["Multi-Agent Environment"] --> Detection
    
    Detection --> SinglePath["Single-Agent Path<br/>is_multiagent=False, num_agents=1"]
    Detection --> MultiPath["Multi-Agent Path<br/>is_multiagent=True, num_agents>1"]
    
    SinglePath --> BatchedWrapper["BatchedMultiAgentWrapper<br/>Convert to multi-agent format<br/>Dict[str, List] observations"]
    SinglePath --> NonBatchedWrapper["NonBatchedMultiAgentWrapper<br/>Convert to list format<br/>List observations"]
    
    MultiPath --> ListToDict["BatchedListToDictWrapper<br/>Convert List[Dict] to Dict[List]"]
    MultiPath --> KeepList["Keep List[Dict] format<br/>For non-batched processing"]
    
    BatchedWrapper --> UnifiedBatched["Unified Batched Interface<br/>All envs return Dict[str, Tensor]"]
    NonBatchedWrapper --> UnifiedNonBatched["Unified Non-Batched Interface<br/>All envs return List[Dict]"]
    ListToDict --> UnifiedBatched
    KeepList --> UnifiedNonBatched
```

**Sources:** [sample_factory/algo/utils/make_env.py:36-46](), [sample_factory/algo/utils/make_env.py:69-119](), [sample_factory/algo/utils/make_env.py:133-144]()

## Data Conversion and Type Handling

Sample Factory's utility APIs handle automatic data type conversion and format standardization to ensure compatibility across different components.

### Automatic Type Conversion

The `BatchedVecEnv` wrapper includes intelligent type conversion based on runtime data inspection:

```mermaid
graph LR
    Input["Environment Data<br/>Unknown format"] --> Inspect["Runtime Type Inspection<br/>_get_convert_func()"]
    
    Inspect --> TensorCheck{"isinstance(x, Tensor)"}
    Inspect --> NumpyCheck{"isinstance(x, np.ndarray)"}
    Inspect --> ListCheck{"isinstance(x, (list, tuple))"}
    
    TensorCheck -->|Yes| NoOp["lambda x_: x_<br/>No conversion needed"]
    NumpyCheck -->|Yes| FromNumpy["lambda x_: torch.from_numpy(x_)<br/>NumPy to Tensor"]
    ListCheck -->|Yes| ListConvert["Complex list conversion<br/>Handle nested structures"]
    
    NoOp --> TensorOutput["Tensor output"]
    FromNumpy --> TensorOutput
    ListConvert --> TensorOutput
    
    TensorOutput --> CachedFunc["Cached conversion function<br/>Reused for subsequent calls"]
```

**Sources:** [sample_factory/algo/utils/make_env.py:178-197](), [sample_factory/algo/utils/make_env.py:207-237]()

### Dictionary Operations

The utility APIs provide specialized functions for working with dictionaries of lists, which are common in multi-agent and batched environments:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Append to dict of lists | `dict_of_lists_append()` | Add items to existing dict structure |
| Convert list of dicts | `list_of_dicts_to_dict_of_lists()` | Transform data structure format |
| Concatenate dict values | `dict_of_lists_cat()` | Merge dictionary contents |

**Sources:** [sample_factory/algo/utils/make_env.py:12-21](), [sample_factory/algo/utils/make_env.py:31-34]()

## Sequential Environment Vectorization

For environments that cannot be efficiently parallelized, Sample Factory provides sequential vectorization through the `SequentialVectorizeWrapper`.

### Sequential Vectorization Architecture

```mermaid
graph TB
    MultipleEnvs["Multiple Environment Instances<br/>envs[0], envs[1], ..., envs[n]"] --> SeqWrapper["SequentialVectorizeWrapper<br/>Vector interface simulation"]
    
    SeqWrapper --> SingleStep["step(actions) method"]
    SingleStep --> Split["Split actions by environment<br/>actions[0:n], actions[n:2n], ..."]
    
    Split --> Env1["envs[0].step(actions[0:n])"]
    Split --> Env2["envs[1].step(actions[n:2n])"]
    Split --> EnvN["envs[n].step(actions[...])"]
    
    Env1 --> Collect["Collect and concatenate results<br/>obs, rewards, dones, infos"]
    Env2 --> Collect
    EnvN --> Collect
    
    Collect --> VectorOutput["Unified vector output<br/>Same format as true vectorized env"]
    
    SeqWrapper --> Interfaces["Interface Management"]
    Interfaces --> TrainingInfo["TrainingInfoInterface<br/>Propagate training metadata"]
    Interfaces --> RewardShaping["RewardShapingInterface<br/>Handle reward modifications"]
```

**Sources:** [sample_factory/algo/utils/make_env.py:240-336]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cover-ci.yml](.github/workflows/cover-ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [.gitignore](.gitignore)
- [docs/07-advanced-topics/profiling.md](docs/07-advanced-topics/profiling.md)
- [docs/09-environment-integrations/isaacgym.md](docs/09-environment-integrations/isaacgym.md)
- [docs/cfg-params.sh](docs/cfg-params.sh)
- [sf_examples/isaacgym_examples/train_isaacgym.py](sf_examples/isaacgym_examples/train_isaacgym.py)
- [tests/algo/test_model.py](tests/algo/test_model.py)
- [tests/envs/pettingzoo/test_pettingzoo.py](tests/envs/pettingzoo/test_pettingzoo.py)

</details>



This page provides comprehensive information for developers contributing to Sample Factory, including the development workflow, testing framework, CI/CD pipeline, and code quality standards. It covers the technical infrastructure that ensures code quality and maintainability.

For information about using Sample Factory's APIs, see [API Reference](#9). For details about contributing environments or models, see [Custom Environments](#5.3) and [Custom Models](#8.2).

## Development Workflow Overview

Sample Factory follows a standard GitHub-based development workflow with automated testing, code quality checks, and documentation generation. The project supports multiple Python versions and platforms through comprehensive CI/CD pipelines.

```mermaid
graph TD
    DEV["Developer"] --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Write Code + Tests"]
    CODE --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to GitHub"]
    
    PUSH --> PR["Create Pull Request"]
    PR --> CI_TRIGGER["Trigger CI Workflows"]
    
    CI_TRIGGER --> TEST_CI["test-ci.yml<br/>Multi-platform Testing"]
    CI_TRIGGER --> COVER_CI["cover-ci.yml<br/>Coverage Analysis"] 
    CI_TRIGGER --> QUALITY["Code Quality Checks"]
    
    TEST_CI --> PYTEST["pytest Execution<br/>Python 3.9, 3.10, 3.11"]
    COVER_CI --> CODECOV["codecov Upload<br/>Coverage Reports"]
    QUALITY --> BLACK["black Formatting"]
    QUALITY --> ISORT["isort Import Sorting"]
    QUALITY --> FLAKE8["flake8 Linting"]
    
    PYTEST --> RESULTS["Test Results"]
    CODECOV --> RESULTS
    BLACK --> RESULTS
    ISORT --> RESULTS
    FLAKE8 --> RESULTS
    
    RESULTS --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to master"]
    
    MERGE --> DOCS_CI["docs.yml<br/>Auto-deploy Documentation"]
    DOCS_CI --> MKDOCS["mkdocs gh-deploy"]
```

Sources: [.github/workflows/test-ci.yml:1-93](), [.github/workflows/cover-ci.yml:1-47](), [.github/workflows/docs.yml:1-27]()

## CI/CD Pipeline Architecture

The project uses three main GitHub Actions workflows for continuous integration and deployment:

### Testing Pipeline

```mermaid
graph TB
    TRIGGER["Push/PR Trigger"] --> MATRIX["Test Matrix Strategy"]
    
    MATRIX --> UBUNTU["ubuntu-latest<br/>Python 3.9, 3.10, 3.11"]
    MATRIX --> MACOS["macos-latest<br/>Python 3.9, 3.10, 3.11"]
    
    UBUNTU --> SETUP_U["Setup Environment<br/>conda + pip install"]
    MACOS --> SETUP_M["Setup Environment<br/>miniconda + dependencies"]
    
    SETUP_U --> DEPS_U["Install Dependencies<br/>atari, mujoco, envpool, pettingzoo, onnx"]
    SETUP_M --> DEPS_M["Install Dependencies<br/>atari, mujoco, pettingzoo, onnx"]
    
    DEPS_U --> PRECHECK["Pre-check Tests<br/>test_precheck.py + test_pbt.py"]
    DEPS_M --> PRECHECK
    
    PRECHECK --> MAIN_TESTS["Main Test Suite<br/>pytest -s -k 'not torch_tensor_share'"]
    
    subgraph "Coverage Pipeline"
        COV_TRIGGER["Push to master"] --> COV_SETUP["Ubuntu + Python 3.9"]
        COV_SETUP --> COV_DEPS["Install pytest-cov"]
        COV_DEPS --> COV_RUN["pytest --cov=./ --cov-config=./.core-coveragerc"]
        COV_RUN --> CODECOV_UPLOAD["Upload to codecov"]
    end
```

Sources: [.github/workflows/test-ci.yml:14-48](), [.github/workflows/test-ci.yml:50-92](), [.github/workflows/cover-ci.yml:12-46]()

### Documentation Pipeline

```mermaid
graph LR
    MASTER_PUSH["Push to master"] --> DOC_SETUP["Setup Python 3.9<br/>Ubuntu Environment"]
    
    DOC_SETUP --> INSTALL_DEPS["Install Documentation Dependencies"]
    INSTALL_DEPS --> MKDOCS_MAT["mkdocs-material"]
    INSTALL_DEPS --> MKDOCS_MIN["mkdocs-minify-plugin"]
    INSTALL_DEPS --> MKDOCS_RED["mkdocs-redirects"]
    INSTALL_DEPS --> MKDOCS_GIT["mkdocs-git-*-plugins"]
    
    MKDOCS_MAT --> SF_INSTALL["pip install -e ."]
    MKDOCS_MIN --> SF_INSTALL
    MKDOCS_RED --> SF_INSTALL
    MKDOCS_GIT --> SF_INSTALL
    
    SF_INSTALL --> CFG_GEN["Generate Config Docs<br/>bash ./docs/cfg-params.sh"]
    CFG_GEN --> DEPLOY["mkdocs gh-deploy --force"]
```

Sources: [.github/workflows/docs.yml:8-26](), [docs/cfg-params.sh:1-17]()

## Testing Framework

Sample Factory uses a comprehensive testing framework built on `pytest` with support for multiple environment types and testing scenarios.

### Test Structure and Components

```mermaid
graph TB
    TESTS["tests/"] --> ALGO["algo/<br/>Algorithm Tests"]
    TESTS --> ENVS["envs/<br/>Environment Tests"]
    TESTS --> UTILS["*_utils.py<br/>Testing Utilities"]
    
    ALGO --> TEST_PBT["test_pbt.py<br/>Population Based Training"]
    ALGO --> TEST_MODEL["test_model.py<br/>Neural Network Models"]
    
    ENVS --> PETTINGZOO["pettingzoo/<br/>Multi-agent Environments"]
    ENVS --> OTHER_ENVS["Other Environment Types"]
    
    PETTINGZOO --> TEST_PETTINGZOO["test_pettingzoo.py<br/>TestPettingZooEnv Class"]
    
    UTILS --> EVAL_UTILS["eval_env_performance()<br/>Performance Testing"]
    UTILS --> EXPORT_UTILS["check_export_onnx()<br/>ONNX Export Testing"]
    UTILS --> CLEAN_UTILS["clean_test_dir()<br/>Directory Management"]
    
    subgraph "Test Execution Flow"
        REGISTER["register_custom_components()"] --> MAKE_ENV["make_env() Functions"]
        MAKE_ENV --> RUN_TEST["_run_test_env() Methods"]
        RUN_TEST --> ASSERTIONS["Assert Success + Cleanup"]
    end
```

Sources: [tests/envs/pettingzoo/test_pettingzoo.py:16-77](), [tests/algo/test_model.py:12-59](), [tests/export_onnx_utils.py](), [tests/utils.py]()

### Test Configuration and Parameterization

The testing framework supports parameterized testing for different configurations:

| Test Parameter | Values | Purpose |
|---|---|---|
| `batched_sampling` | `[False, True]` | Test both sampling modes |
| `python-version` | `['3.9', '3.10', '3.11']` | Multi-version compatibility |
| `os` | `['ubuntu-latest', 'macos-latest']` | Cross-platform support |
| `serial_mode` | `[True, False]` | Single vs multi-process |
| `async_rl` | `[True, False]` | Synchronous vs asynchronous RL |

Sources: [tests/envs/pettingzoo/test_pettingzoo.py:74-76](), [.github/workflows/test-ci.yml:16-20]()

## Code Quality Standards

Sample Factory enforces code quality through automated tools and standards:

### Formatting and Linting Tools

```mermaid
graph LR
    CODE["Source Code"] --> BLACK["black<br/>Code Formatting"]
    CODE --> ISORT["isort<br/>Import Sorting"]
    CODE --> FLAKE8["flake8<br/>Style Linting"]
    
    BLACK --> FORMATTED["Consistently Formatted Code"]
    ISORT --> ORGANIZED["Organized Imports"] 
    FLAKE8 --> COMPLIANT["Style Compliant Code"]
    
    FORMATTED --> QUALITY_CHECK["Quality Gate"]
    ORGANIZED --> QUALITY_CHECK
    COMPLIANT --> QUALITY_CHECK
    
    QUALITY_CHECK --> PASS["✓ Pass CI"]
    QUALITY_CHECK --> FAIL["✗ Block Merge"]
```

### Git Ignore Configuration

The project maintains a comprehensive `.gitignore` file covering:

- Python artifacts: `__pycache__/`, `*.pyc`, `*.egg-info/`
- Build artifacts: `build/`, `dist/`, `wheels/`
- IDE files: `.idea/`, `.vscode/`, `.DS_Store`
- Environment files: `venv/`, `.env`
- Training outputs: `train_dir/`, `wandb/`
- Documentation: `/site`
- Coverage reports: `.coverage`, `htmlcov/`

Sources: [.gitignore:1-147]()

## Documentation Generation

Sample Factory uses an automated documentation system that generates comprehensive parameter references:

### Parameter Documentation Pipeline

```mermaid
graph TD
    SCRIPT["docs/cfg-params.sh"] --> TEMPLATE["Generate Template Header"]
    TEMPLATE --> HELP_CMD["python -m sf_examples.train_gym_env --env=CartPole-v1 --help"]
    HELP_CMD --> CAPTURE["Capture Help Output"]
    CAPTURE --> APPEND["Append to docs/02-configuration/cfg-params.md"]
    APPEND --> MKDOCS["MkDocs Processing"]
    MKDOCS --> DEPLOY["GitHub Pages Deployment"]
```

The script generates a comprehensive parameter reference by:

1. Creating a markdown template with explanatory text
2. Running a Sample Factory training script with `--help` flag
3. Capturing the complete parameter documentation
4. Formatting it as a code block in the documentation

Sources: [docs/cfg-params.sh:1-17](), [.github/workflows/docs.yml:23-24]()

### MkDocs Configuration

The documentation system uses several MkDocs plugins:

- `mkdocs-material`: Material design theme
- `mkdocs-minify-plugin`: Asset minification
- `mkdocs-redirects`: URL redirection management
- `mkdocs-git-*-plugin`: Git integration for revision dates and authorship

Sources: [.github/workflows/docs.yml:15-21]()

## Development Environment Setup

To set up a development environment for contributing to Sample Factory:

1. **Clone and Install**: Install Sample Factory with development dependencies
2. **Environment Setup**: Use conda for environment management with Python 3.9-3.11
3. **Quality Tools**: Install and configure code quality tools (`black`, `isort`, `flake8`)
4. **Testing**: Run the test suite to verify setup: `pytest -s`
5. **Documentation**: Install MkDocs dependencies for local documentation development

The CI pipeline configuration in [.github/workflows/test-ci.yml:32-38]() shows the exact setup commands used in automated testing.

Sources: [.github/workflows/test-ci.yml:32-38](), [.github/workflows/docs.yml:14-22]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [sample_factory/algo/utils/tensor_utils.py](sample_factory/algo/utils/tensor_utils.py)
- [tests/algo/test_model.py](tests/algo/test_model.py)

</details>



This page covers the testing infrastructure, test organization, and testing practices used in the Sample Factory codebase. It provides guidance on running tests, understanding test structure, and utilizing testing utilities for development and validation.

For information about contributing code and development practices, see [Contributing](#10.2). For details about the core APIs being tested, see [Core APIs](#9.1).

## Test Framework and Structure

Sample Factory uses `pytest` as its primary testing framework, with additional tools for coverage reporting and test organization. The testing infrastructure is designed to validate core functionality across different environments, models, and hardware configurations.

### Test Organization

The tests are organized hierarchically under the `tests/` directory, mirroring the structure of the main codebase:

```mermaid
graph TD
    subgraph "Test Directory Structure"
        TESTS["tests/"]
        ALGO["tests/algo/"]
        MODEL_TEST["tests/algo/test_model.py"]
        UTILS_TEST["tests/utils/"]
        ENV_TEST["tests/envs/"]
    end
    
    subgraph "Source Code Structure"  
        SRC["sample_factory/"]
        ALGO_SRC["sample_factory/algo/"]
        UTILS_SRC["sample_factory/utils/"]
        ENV_SRC["sample_factory/envs/"]
    end
    
    subgraph "Testing Tools"
        PYTEST["pytest Framework"]
        COVERAGE["Coverage Reporting"] 
        FIXTURES["Test Fixtures"]
        TIMING["Timing Utilities"]
    end
    
    TESTS --> ALGO
    ALGO --> MODEL_TEST
    TESTS --> UTILS_TEST
    TESTS --> ENV_TEST
    
    ALGO --> ALGO_SRC
    UTILS_TEST --> UTILS_SRC
    ENV_TEST --> ENV_SRC
    
    MODEL_TEST --> PYTEST
    MODEL_TEST --> FIXTURES
    MODEL_TEST --> TIMING
    
    PYTEST --> COVERAGE
```

Sources: [tests/algo/test_model.py:1-60](), [.gitignore:38-48]()

## Test Types and Categories

### Model and Algorithm Tests

The core algorithm tests focus on validating model functionality, forward passes, and training components. The `TestModel` class demonstrates the typical testing pattern:

| Test Type | Purpose | Example |
|-----------|---------|---------|
| Forward Pass Tests | Validate model inference | `test_forward_pass_cpu()`, `test_forward_pass_gpu()` |
| Device Compatibility | Test CPU/GPU execution | Conditional GPU tests with `@pytest.mark.skipif` |
| Component Registration | Ensure proper initialization | Fixture-based component registration |
| Performance Validation | Timing and throughput | Using `Timing` utility for benchmarking |

### Hardware-Specific Testing

Sample Factory includes conditional testing for different hardware configurations:

```mermaid
graph LR
    subgraph "Test Execution Flow"
        TEST_START["Test Discovery"]
        CPU_TEST["CPU Tests"]
        GPU_CHECK["GPU Available?"]
        GPU_TEST["GPU Tests"] 
        SKIP_GPU["Skip GPU Tests"]
        RESULTS["Test Results"]
    end
    
    TEST_START --> CPU_TEST
    CPU_TEST --> GPU_CHECK
    GPU_CHECK -->|"torch.cuda.is_available()"| GPU_TEST
    GPU_CHECK -->|"No GPU"| SKIP_GPU
    GPU_TEST --> RESULTS
    SKIP_GPU --> RESULTS
    
    subgraph "Test Markers"
        SKIPIF["@pytest.mark.skipif"]
        CONDITION["Hardware Conditions"]
    end
    
    GPU_CHECK --> SKIPIF
    SKIPIF --> CONDITION
```

Sources: [tests/algo/test_model.py:57-59]()

## Test Fixtures and Setup

### Component Registration Fixtures

Test fixtures handle the setup and teardown of testing environments. The `register_atari_fixture` demonstrates the pattern for environment-specific setup:

```python
@pytest.fixture(scope="class", autouse=True)
def register_atari_fixture(self):
    from sf_examples.atari.train_atari import register_atari_components
    register_atari_components()
```

This fixture automatically registers Atari components before running tests in the class, ensuring the testing environment has access to the necessary components.

### Environment and Configuration Setup

Tests use the configuration system to create standardized testing environments:

- Default configurations via `default_cfg()`
- Environment creation through `make_env_func_batched()`
- Model instantiation using `create_actor_critic()`

Sources: [tests/algo/test_model.py:13-17](), [tests/algo/test_model.py:20-35]()

## Testing Utilities

### Tensor Utilities Testing

The codebase includes utility functions that require thorough testing, particularly for tensor operations:

| Utility Function | Purpose | Test Considerations |
|------------------|---------|-------------------|
| `clone_tensor()` | Safe tensor cloning | Both Tensor and numpy array inputs |
| `unsqueeze_tensor()` | Dimension manipulation | Correct dimension handling |
| `cat_tensors()` | Tensor concatenation | Mixed tensor types |
| `ensure_torch_tensor()` | Type conversion | Proper conversion without data loss |

### Performance and Timing

The testing framework includes timing utilities for performance validation:

```mermaid
graph TD
    subgraph "Performance Testing Flow"
        TIMING_START["Timing() Instance"]
        CONTEXT_MGR["timing.timeit('all')"]
        ADD_TIME["timing.add_time('operation')"]
        MEASURE["Execute Operation"]
        RESULTS["timing Results"]
    end
    
    subgraph "Test Operations"
        INPUT_PREP["Input Preparation"]
        FORWARD_PASS["Model Forward Pass"]
        ITERATIONS["Multiple Iterations"]
    end
    
    TIMING_START --> CONTEXT_MGR
    CONTEXT_MGR --> ADD_TIME
    ADD_TIME --> MEASURE
    
    MEASURE --> INPUT_PREP
    MEASURE --> FORWARD_PASS
    MEASURE --> ITERATIONS
    
    FORWARD_PASS --> RESULTS
```

Sources: [tests/algo/test_model.py:36-52](), [sample_factory/algo/utils/tensor_utils.py:1-48]()

## Running Tests

### Basic Test Execution

Tests can be executed using standard pytest commands:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/algo/test_model.py

# Run with coverage
pytest --cov=sample_factory

# Run with verbose output
pytest -v
```

### Test Configuration and Environment Variables

The testing system respects the same configuration system used by the main framework, allowing tests to be run with different parameter sets and environment configurations.

### Continuous Integration

The `.gitignore` file reveals integration with CI/CD systems:

- Coverage reports (`htmlcov/`, `.coverage`)
- Pytest cache (`.pytest_cache/`)
- Test artifacts and temporary files

Sources: [.gitignore:38-48]()

## Coverage and Quality Assurance

### Coverage Reporting

Sample Factory uses coverage tools to ensure comprehensive testing:

- HTML coverage reports
- Coverage XML output for CI integration
- Cache management for improved test performance

### Test Isolation

Tests are designed to be isolated and reproducible:

- Fixture scoping prevents test interference
- Automatic component registration ensures consistent state
- Hardware-specific conditionals prevent environment-dependent failures

The testing infrastructure supports the framework's commitment to reliability and performance validation across diverse hardware configurations and environment types.

Sources: [tests/algo/test_model.py:1-60](), [sample_factory/algo/utils/tensor_utils.py:1-48](), [.gitignore:38-48]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cover-ci.yml](.github/workflows/cover-ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/07-advanced-topics/profiling.md](docs/07-advanced-topics/profiling.md)
- [docs/09-environment-integrations/isaacgym.md](docs/09-environment-integrations/isaacgym.md)
- [docs/cfg-params.sh](docs/cfg-params.sh)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)
- [sf_examples/isaacgym_examples/train_isaacgym.py](sf_examples/isaacgym_examples/train_isaacgym.py)
- [tests/envs/pettingzoo/test_pettingzoo.py](tests/envs/pettingzoo/test_pettingzoo.py)

</details>



This document provides comprehensive guidelines for contributing to Sample Factory, including code contributions, environment integrations, documentation improvements, and community participation. It covers the development setup, code quality standards, testing procedures, and submission processes required for successful contributions.

For information about running and writing tests, see [Testing](#10.1).

## Development Setup

### Installing Development Dependencies

Sample Factory provides a complete development environment through the `dev` extra dependency group. This includes all tools needed for code formatting, testing, and documentation.

```bash
pip install -e '.[dev]'
```

The development dependencies include code formatting tools (`black`, `isort`), testing frameworks (`pytest`), linting tools (`flake8`), and documentation building tools (`mkdocs-material`).

### Pre-commit Hooks

The project uses pre-commit hooks to ensure code quality before commits. Install and configure them:

```bash
pre-commit install
```

Pre-commit will automatically run formatting and linting checks on staged files before each commit, preventing common code quality issues from entering the repository.

Sources: [setup.py:76-81](), [.github/workflows/pre-commit.yml]()

## Code Quality Standards

### Formatting and Style

Sample Factory enforces consistent code style using automated formatting tools. The standards are defined in the Makefile and enforced through CI.

```mermaid
graph TB
    subgraph "Code Quality Tools"
        BLACK["black<br/>Code Formatter"]
        ISORT["isort<br/>Import Sorter"] 
        FLAKE8["flake8<br/>Style Linter"]
    end
    
    subgraph "Configuration"
        MAKEFILE["Makefile<br/>line_len=120"]
        SETUP["setup.py<br/>dev dependencies"]
    end
    
    subgraph "Enforcement"
        PRECOMMIT["pre-commit<br/>Local Hooks"]
        CI["GitHub Actions<br/>pre-commit.yml"]
    end
    
    BLACK --> PRECOMMIT
    ISORT --> PRECOMMIT
    FLAKE8 --> CI
    
    MAKEFILE --> BLACK
    MAKEFILE --> ISORT
    MAKEFILE --> FLAKE8
    
    SETUP --> BLACK
    SETUP --> ISORT
    SETUP --> FLAKE8
```

### Formatting Commands

Use the Makefile commands to format code locally:

```bash
# Format all code automatically
make format

# Check code style without modifying files
make check-codestyle
```

The formatting configuration uses:
- Line length: 120 characters
- Python target: 3.8+
- Black profile for isort compatibility
- Flake8 with specific ignores for black compatibility

Sources: [Makefile:22-42](), [setup.py:76]()

## Testing Framework

### Test Structure and Execution

Sample Factory uses `pytest` as the primary testing framework with comprehensive test coverage across different components and environments.

```mermaid
graph TB
    subgraph "Test Categories"
        PRECHECK["test_precheck.py<br/>Basic Functionality"]
        ALGO["test_pbt.py<br/>Algorithm Tests"]
        ENV["Environment Tests<br/>Atari, Mujoco, etc."]
        EXPORT["ONNX Export Tests"]
    end
    
    subgraph "Test Execution"
        LOCAL["make test<br/>Local Testing"]
        COV["make test-cov<br/>Coverage Testing"]
        CI_TESTS[".github/workflows/test-ci.yml<br/>CI Testing"]
    end
    
    subgraph "Coverage Analysis"
        CODECOV["codecov.io<br/>Coverage Reporting"]
        CORE_COV[".core-coveragerc<br/>Core Coverage Config"]
    end
    
    PRECHECK --> CI_TESTS
    ALGO --> CI_TESTS
    ENV --> CI_TESTS
    
    LOCAL --> COV
    COV --> CODECOV
    CORE_COV --> CODECOV
    
    CI_TESTS --> CODECOV
```

### Running Tests Locally

Execute tests using the provided Makefile commands:

```bash
# Run all tests
make test

# Run tests with coverage
make test-cov

# Run core coverage tests only
make test-cov-core
```

The CI pipeline runs tests on multiple Python versions (3.9, 3.10, 3.11) and operating systems (Ubuntu, macOS) to ensure compatibility.

Sources: [Makefile:46-65](), [.github/workflows/test-ci.yml:14-49](), [.github/workflows/cover-ci.yml]()

## Environment Integration Contributions

### Environment Integration Architecture

Adding new environments to Sample Factory follows a standardized pattern that ensures compatibility with the framework's distributed architecture.

```mermaid
graph TB
    subgraph "Environment Integration Components"
        MAKE_ENV["make_env_function<br/>Environment Factory"]
        REGISTER["register_custom_components<br/>Component Registration"]
        PARSER["add_extra_params_func<br/>CLI Arguments"]
        DEFAULTS["override_default_params_func<br/>Default Configuration"]
    end
    
    subgraph "Integration Files"
        TRAIN_SCRIPT["train_*.py<br/>Training Entry Point"]
        ENJOY_SCRIPT["enjoy_*.py<br/>Evaluation Script"]
        ENV_MODULE["Environment Implementation<br/>Wrapper Classes"]
    end
    
    subgraph "Sample Factory Core"
        ENV_REGISTRY["Environment Registry<br/>register_env()"]
        CFG_SYSTEM["Configuration System<br/>parse_sf_args()"]
        RUNNER["Runner System<br/>run_rl()"]
    end
    
    MAKE_ENV --> ENV_REGISTRY
    REGISTER --> ENV_REGISTRY
    PARSER --> CFG_SYSTEM
    DEFAULTS --> CFG_SYSTEM
    
    TRAIN_SCRIPT --> REGISTER
    TRAIN_SCRIPT --> RUNNER
    ENJOY_SCRIPT --> REGISTER
    
    ENV_MODULE --> MAKE_ENV
```

### Environment Integration Template

New environments should follow the pattern established in existing integrations:

1. **Environment Factory Function**: Implement `make_*_env()` that returns a standardized environment interface
2. **Registration Function**: Create `register_custom_components()` to register the environment with Sample Factory
3. **Parameter Configuration**: Define `add_extra_params_func()` for environment-specific CLI arguments
4. **Default Overrides**: Implement `override_default_params_func()` for environment-specific defaults

Example structure from IsaacGym integration:
- `make_isaacgym_env()` - Environment factory function
- `register_isaacgym_custom_components()` - Component registration
- `add_extra_params_func()` - CLI parameter definitions
- `override_default_params_func()` - Environment-specific defaults

Sources: [sf_examples/isaacgym_examples/train_isaacgym.py:70-126](), [sf_examples/isaacgym_examples/train_isaacgym.py:378-381](), [sf_examples/isaacgym_examples/train_isaacgym.py:128-167]()

## Documentation Contributions

### Documentation Build System

Sample Factory uses MkDocs Material for documentation with automated deployment through GitHub Actions.

```mermaid
graph TB
    subgraph "Documentation Sources"
        MD_FILES["docs/*.md<br/>Markdown Content"]
        CFG_SCRIPT["docs/cfg-params.sh<br/>Config Reference Generator"]
        MKDOCS_YML["mkdocs.yml<br/>Site Configuration"]
    end
    
    subgraph "Build Process"
        LOCAL_BUILD["mkdocs serve<br/>Local Development"]
        GH_DEPLOY["mkdocs gh-deploy<br/>GitHub Pages"]
        CI_BUILD[".github/workflows/docs.yml<br/>Automated Deployment"]
    end
    
    subgraph "Documentation Features"
        SEARCH["Search Integration"]
        GIT_INFO["Git Revision Tracking"]
        MERMAID["Mermaid Diagrams"]
        MATERIAL["Material Theme"]
    end
    
    MD_FILES --> LOCAL_BUILD
    CFG_SCRIPT --> LOCAL_BUILD
    MKDOCS_YML --> LOCAL_BUILD
    
    LOCAL_BUILD --> GH_DEPLOY
    CI_BUILD --> GH_DEPLOY
    
    SEARCH --> MKDOCS_YML
    GIT_INFO --> MKDOCS_YML
    MERMAID --> MKDOCS_YML
    MATERIAL --> MKDOCS_YML
```

### Local Documentation Development

Build and serve documentation locally for development:

```bash
# Serve documentation with live reload
make docs-serve

# Manual approach
bash ./docs/cfg-params.sh && mkdocs serve
```

The `cfg-params.sh` script automatically generates the configuration parameter reference by running the help command and capturing the output.

### Documentation Standards

- Use Mermaid diagrams for system architecture visualization
- Include code references using `[path/to/file:line-range]()` syntax
- Maintain consistent formatting and structure
- Update parameter documentation when adding new configuration options

Sources: [mkdocs.yml](), [docs/cfg-params.sh](), [Makefile:69-72](), [.github/workflows/docs.yml]()

## Pull Request Process

### Continuous Integration Pipeline

All contributions must pass the automated CI pipeline before being merged. The pipeline includes multiple validation stages across different environments.

```mermaid
graph TB
    subgraph "CI Workflow Triggers"
        PUSH["Push to master/sf2"]
        PR["Pull Request"]
    end
    
    subgraph "Test Execution"
        UBUNTU["Ubuntu Tests<br/>Python 3.9-3.11"]
        MACOS["macOS Tests<br/>Python 3.9-3.11"]
        PRECHECK["Pre-check Tests<br/>Basic Functionality"]
    end
    
    subgraph "Quality Checks"
        COVERAGE["Coverage Analysis<br/>codecov.io"]
        PRECOMMIT["Pre-commit Hooks<br/>Style Validation"]
        DOCS_BUILD["Documentation Build<br/>MkDocs Deployment"]
    end
    
    subgraph "Dependencies"
        ATARI["Atari Environments"]
        MUJOCO["MuJoCo Environments"] 
        PETTINGZOO["PettingZoo Environments"]
        ONNX["ONNX Export Support"]
    end
    
    PUSH --> UBUNTU
    PUSH --> MACOS
    PR --> UBUNTU
    PR --> MACOS
    
    UBUNTU --> PRECHECK
    MACOS --> PRECHECK
    
    UBUNTU --> COVERAGE
    PRECOMMIT --> UBUNTU
    PRECOMMIT --> MACOS
    
    PUSH --> DOCS_BUILD
    
    ATARI --> UBUNTU
    MUJOCO --> UBUNTU
    PETTINGZOO --> UBUNTU
    ONNX --> UBUNTU
```

### Submission Requirements

Before submitting a pull request:

1. **Code Quality**: Ensure all formatting and linting checks pass
2. **Testing**: Run the full test suite locally and verify coverage
3. **Documentation**: Update relevant documentation for new features
4. **Environment Testing**: Test with multiple environments if applicable

The CI pipeline will automatically validate:
- Code formatting (black, isort, flake8)
- Test execution across Python versions and operating systems
- Code coverage requirements
- Documentation build success

Sources: [.github/workflows/test-ci.yml](), [.github/workflows/cover-ci.yml](), [.github/workflows/pre-commit.yml](), [.github/workflows/docs.yml]()

## Community Guidelines

### Communication Channels

Sample Factory maintains active community engagement through multiple channels:

- **Discord**: Primary community discussion and support
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and community interaction
- **Twitter**: Project updates and announcements

### Contribution Recognition

The project maintains comprehensive acknowledgments for contributors in the main README, recognizing contributions across code, documentation, testing, and community support.

### Getting Help

For questions about contributing:
1. Check existing documentation and issues
2. Join the Discord community for real-time discussion
3. Open a GitHub issue for specific bugs or feature requests
4. Review existing pull requests for contribution examples

Sources: [README.md:168-169](), [README.md:113-140]()