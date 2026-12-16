# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [conda/meta.yaml](conda/meta.yaml)
- [ding/__init__.py](ding/__init__.py)
- [ding/entry/serial_entry_offline.py](ding/entry/serial_entry_offline.py)
- [ding/model/template/vac.py](ding/model/template/vac.py)
- [ding/policy/base_policy.py](ding/policy/base_policy.py)
- [ding/utils/__init__.py](ding/utils/__init__.py)
- [ding/utils/memory_helper.py](ding/utils/memory_helper.py)
- [ding/utils/pytorch_ddp_dist_helper.py](ding/utils/pytorch_ddp_dist_helper.py)
- [ding/utils/tests/test_k8s_launcher.py](ding/utils/tests/test_k8s_launcher.py)
- [ding/utils/tests/test_memory_helper.py](ding/utils/tests/test_memory_helper.py)
- [ding/worker/learner/base_learner.py](ding/worker/learner/base_learner.py)
- [ding/worker/learner/learner_hook.py](ding/worker/learner/learner_hook.py)
- [setup.py](setup.py)

</details>



DI-engine is a generalized decision intelligence engine built for PyTorch and JAX. It provides a comprehensive framework for developing, training, and deploying reinforcement learning algorithms and models. This page introduces the high-level architecture, key components, and systems that make up DI-engine.

DI-engine is designed with **python-first** and **asynchronous-native** principles, integrating the core decision-making concepts of Environment, Policy, and Model in a modular architecture. It supports numerous deep reinforcement learning algorithms including DQN, PPO, SAC, QMIX, GAIL, and many others with a focus on performance, efficiency, and reproducibility.

For installation instructions, see [Installation and Setup](#1.1). For getting started with simple examples, see [Getting Started](#1.2).

## Key Features

- Support for a wide range of reinforcement learning algorithms
- Modular architecture for customization and extension
- Distributed training capability for multi-GPU setups
- Middleware and task abstractions for flexible pipelines
- Comprehensive testing and deployment tools
- Support for various environment types and configurations
- Tree-structured data containers for efficient data handling

## High-Level Architecture

DI-engine is organized into six main subsystems that work together to provide a complete reinforcement learning development platform:

```mermaid
graph TD
    subgraph "Core Framework"
        Entry["Entry Points"] --> Config["Configuration System"]
        Entry --> SerialPipeline["Serial Pipeline"]
        Config --> Task["Task & Context"]
        Config --> Middleware["Middleware System"]
    end
    
    subgraph "Policy System"
        BasePolicy["Base Policy Interface"]
        RLAlgorithms["RL Algorithms<br>DQN, PPO, SAC, etc."]
        CommandMode["Command Mode"]
        
        BasePolicy --> CommandMode
        CommandMode --> RLAlgorithms
    end
    
    subgraph "Model System"
        ModelRegistry["MODEL_REGISTRY"]
        ModelTemplates["Model Templates"]
        ModelComponents["Model Components<br>Encoders, Heads, Wrappers"]
        
        ModelRegistry --> ModelTemplates
        ModelTemplates --> ModelComponents
    end
    
    subgraph "Environment System"
        BaseEnv["Base Environment Interface"]
        EnvWrapper["Environment Wrappers"]
        EnvManager["Environment Managers"]
        
        EnvWrapper --> BaseEnv
        EnvManager --> EnvWrapper
    end
    
    subgraph "Pipeline System"
        Pipeline["Training Pipeline"]
        Collectors["Collectors"]
        Evaluators["Evaluators"]
        Learners["Learners"]
        Buffer["Replay Buffer"]
        
        Pipeline --> Collectors
        Pipeline --> Evaluators
        Pipeline --> Learners
        Pipeline --> Buffer
    end
    
    Config --> Policy["Policy System"]
    Config --> Environments["Environment System"]
    Config --> Models["Model System"]
    Config --> Pipeline
    
    Policy --> Models
    Pipeline --> Environments
    Pipeline --> Middleware
    Policy <--> Pipeline
```

Sources: [README.md:47-69](), [setup.py:40-50]()

## Training Pipeline Data Flow

The training process in DI-engine follows a structured pipeline that orchestrates the interaction between different components. The following diagram illustrates how data flows through the system during training:

```mermaid
flowchart TD
    CLI["CLI Entry Point"] --> Config["Configuration System"]
    Config --> SerialPipeline["Serial Pipeline"]
    
    subgraph "Training Pipeline"
        SerialPipeline --> Components["Initialize Components"]
        Components --> MainLoop["Main Training Loop"]
        
        subgraph Components
            CreateEnv["Create Environment"]
            CreatePolicy["Create Policy"]
            CreateCollector["Create Collector"]
            CreateEvaluator["Create Evaluator"]
            CreateBuffer["Create Buffer"]
            CreateLearner["Create Learner"]
        end
        
        subgraph MainLoop
            Collect["Collect Experience"] --> StoreData["Store in Buffer"]
            StoreData --> Train["Train Policy"]
            Train --> UpdatePolicy["Update Policy"]
            UpdatePolicy --> Evaluate["Evaluate Policy"]
            Evaluate --> CheckStop["Check Stop Condition"]
            CheckStop -->|Continue| Collect
            CheckStop -->|Stop| End["End Training"]
        end
    end
    
    Policy["Policy"] <--> Collect
    Policy <--> Train
    Policy <--> Evaluate
    
    Environment["Environment"] <--> Collect
    Environment <--> Evaluate
```

Sources: [ding/worker/learner/base_learner.py:215-279](), [ding/entry/serial_entry_offline.py:18-117]()

## Policy and Model Architecture

The Policy and Model systems in DI-engine are designed with a hierarchical structure that enables flexibility and extensibility. The Policy system implements various reinforcement learning algorithms, while the Model system provides neural network architectures to support these algorithms.

```mermaid
graph TD
    subgraph "Policy Layer"
        BasePolicy["BasePolicy"]
        CommandModePolicy["CommandModePolicy"]
        
        DQNPolicy["DQNPolicy"]
        PPOPolicy["PPOPolicy"] 
        SACPolicy["SACPolicy"]
        MAQMIXPolicy["MAQMIXPolicy"]
        
        BasePolicy --> CommandModePolicy
        CommandModePolicy --> DQNPolicy
        CommandModePolicy --> PPOPolicy
        CommandModePolicy --> SACPolicy
        CommandModePolicy --> MAQMIXPolicy
    end
    
    subgraph "Model Layer"
        ModelRegistry["MODEL_REGISTRY"]
        
        subgraph "Model Templates"
            DQN["DQN Template"]
            VAC["VAC Template"] 
            QAC["QAC Template"]
            QMIX["QMIX Template"]
        end
        
        subgraph "Model Components"
            Encoder["Encoders<br>FCEncoder, ConvEncoder"]
            Head["Heads<br>DiscreteHead, RegressionHead"]
            Wrapper["Model Wrappers<br>TargetNetwork, HiddenState"]
        end
        
        ModelRegistry --> ModelTemplates
        ModelTemplates --> ModelComponents
    end
    
    DQNPolicy --> DQN
    PPOPolicy --> VAC
    SACPolicy --> QAC
    MAQMIXPolicy --> QMIX
    
    DQN --> Encoder
    DQN --> Head
    VAC --> Encoder
    VAC --> Head
    QAC --> Encoder
    QAC --> Head
    QMIX --> Encoder
    QMIX --> Head
    
    ModelTemplates --> Wrapper
    
    subgraph "Operating Modes"
        LearnMode["Learn Mode"]
        CollectMode["Collect Mode"]
        EvalMode["Eval Mode"]
    end
    
    BasePolicy --> LearnMode
    BasePolicy --> CollectMode
    BasePolicy --> EvalMode
```

Sources: [ding/policy/base_policy.py:14-453](), [ding/model/template/vac.py:12-456]()

## Core Components

### Configuration System

The Configuration System is a central component that manages all settings for experiments. It provides a structured way to configure various aspects of the training process, including policies, environments, models, and pipeline components.

Key features:
- Support for both YAML and Python-based configuration
- Default configuration templates for common algorithms
- Configuration validation and compilation
- Automatic derivation of dependent configuration parameters

### Policy System

The Policy System implements various reinforcement learning algorithms. It is built around the `BasePolicy` class, which defines the common interface and functionality for all policies.

Notable characteristics:
- Three distinct operating modes: `learn_mode`, `collect_mode`, and `eval_mode`
- Support for both on-policy and off-policy algorithms
- Command mode pattern for consistency across different algorithms
- Integrated state management for checkpointing and resuming training

```python
# Interface for different modes
Policy.learn_function = namedtuple('learn_function', [
    'forward', 'reset', 'info', 'monitor_vars', 
    'get_attribute', 'set_attribute', 'state_dict', 'load_state_dict'
])

Policy.collect_function = namedtuple('collect_function', [
    'forward', 'process_transition', 'get_train_sample', 
    'reset', 'get_attribute', 'set_attribute', 'state_dict', 'load_state_dict'
])

Policy.eval_function = namedtuple('eval_function', [
    'forward', 'reset', 'get_attribute', 
    'set_attribute', 'state_dict', 'load_state_dict'
])
```

Sources: [ding/policy/base_policy.py:14-45](), [ding/policy/base_policy.py:48-81]()

### Model System

The Model System defines neural network architectures used by policies. It is based on PyTorch's `nn.Module` and provides various templates for different algorithm types.

Key components:
- Model Registry for registering and retrieving model templates
- Encoder components for processing environment observations
- Head components for generating actions or value estimates
- Wrapper components for extending model functionality

Example of a model template registration:
```python
@MODEL_REGISTRY.register('vac')
class VAC(nn.Module):
    """
    The neural network and computation graph of algorithms related to 
    (state) Value Actor-Critic (VAC), such as A2C/PPO/IMPALA.
    """
```

Sources: [ding/model/template/vac.py:12-25](), [ding/utils/registry_factory.py:20-24]()

### Environment System

The Environment System manages interactions with reinforcement learning environments. It provides wrappers and managers to standardize environment interfaces and enable parallel execution.

Key components:
- Base Environment Interface defining common methods for all environments
- Environment Wrappers for transforming observations, rewards, and actions
- Environment Managers for running multiple environments in parallel

### Learning System

The Learning System handles the training process for reinforcement learning algorithms. The `BaseLearner` class orchestrates policy updates, checkpointing, and monitoring.

Key features:
- Hook system for customizing behavior at different points in the training process
- Monitoring and logging of training metrics
- Support for distributed training across multiple GPUs
- Checkpoint management for saving and loading model weights

Sources: [ding/worker/learner/base_learner.py:16-49](), [ding/worker/learner/learner_hook.py:12-70]()

## Distributed Training

DI-engine supports distributed training across multiple GPUs using PyTorch's Distributed Data Parallel (DDP). This enables training on larger batch sizes and faster convergence.

Key features:
- Gradient synchronization across multiple GPUs
- Automatic batch size adjustment for distributed settings
- Support for both synchronous and asynchronous parameter updates
- Utilities for process coordination and communication

```python
# Example of gradient synchronization in distributed training
def sync_gradients(self, model: torch.nn.Module) -> None:
    """Synchronize (allreduce) gradients of model parameters in data-parallel multi-GPU training."""
    if self._bp_update_sync:
        for name, param in model.named_parameters():
            if param.requires_grad:
                # Create indicator tensor
                if param.grad is not None:
                    grad_tensor = param.grad.data
                    indicator = torch.tensor(1.0, device=grad_tensor.device)
                else:
                    grad_tensor = torch.zeros_like(param.data)
                    indicator = torch.tensor(0.0, device=grad_tensor.device)
                    param.grad = grad_tensor

                # Reduce gradient using the indicator
                allreduce_with_indicator(param.grad, indicator)
    else:
        synchronize()
```

Sources: [ding/policy/base_policy.py:415-451](), [ding/utils/pytorch_ddp_dist_helper.py:1-291]()

## Deployment and Tools

DI-engine provides various tools for deployment and optimization:

### Kubernetes Integration

Support for deploying training workloads on Kubernetes clusters:
- Custom Kubernetes launcher for creating and managing clusters
- Integration with the DI-orchestrator for distributed training
- Tools for scaling and monitoring training jobs

Sources: [ding/utils/tests/test_k8s_launcher.py:1-76]()

### Memory Profiling

Tools for monitoring and optimizing memory usage:
- Memory profiling for PyTorch models
- Visualization of memory consumption by layer
- Tools for identifying memory bottlenecks

Sources: [ding/utils/memory_helper.py:1-505](), [ding/utils/tests/test_memory_helper.py:1-40]()

## Conclusion

DI-engine provides a comprehensive framework for reinforcement learning research and application. Its modular architecture, extensive algorithm support, and powerful training tools make it suitable for a wide range of decision intelligence tasks. The combination of flexibility, performance, and reproducibility makes it a valuable tool for researchers and practitioners in the field.

Sources: [README.md:47-126]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [ding/framework/middleware/tests/test_trainer.py](ding/framework/middleware/tests/test_trainer.py)
- [ding/model/template/vac.py](ding/model/template/vac.py)
- [ding/policy/base_policy.py](ding/policy/base_policy.py)
- [ding/utils/__init__.py](ding/utils/__init__.py)
- [ding/utils/memory_helper.py](ding/utils/memory_helper.py)
- [ding/utils/pytorch_ddp_dist_helper.py](ding/utils/pytorch_ddp_dist_helper.py)
- [ding/utils/render_helper.py](ding/utils/render_helper.py)
- [ding/utils/tests/test_memory_helper.py](ding/utils/tests/test_memory_helper.py)
- [ding/worker/learner/base_learner.py](ding/worker/learner/base_learner.py)
- [ding/worker/learner/learner_hook.py](ding/worker/learner/learner_hook.py)
- [dizoo/atari/config/serial/pong/pong_dqn_render_config.py](dizoo/atari/config/serial/pong/pong_dqn_render_config.py)
- [dizoo/dmc2gym/__init__.py](dizoo/dmc2gym/__init__.py)
- [dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py](dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py)
- [dizoo/dmc2gym/envs/__init__.py](dizoo/dmc2gym/envs/__init__.py)
- [dizoo/dmc2gym/envs/dmc2gym_env.py](dizoo/dmc2gym/envs/dmc2gym_env.py)
- [dizoo/dmc2gym/envs/test_dmc2gym_env.py](dizoo/dmc2gym/envs/test_dmc2gym_env.py)
- [docker/Dockerfile.base](docker/Dockerfile.base)
- [docker/Dockerfile.env](docker/Dockerfile.env)
- [docker/Dockerfile.rpc](docker/Dockerfile.rpc)
- [setup.py](setup.py)

</details>



This page explains how to install DI-engine and set up your development environment to begin using the framework. DI-engine is a reinforcement learning framework with various installation options depending on your needs. For information about using DI-engine after installation, see [Getting Started](#1.2).

## System Requirements

Before installing DI-engine, ensure your system meets these requirements:

- Python 3.7 or higher (specified in [setup.py:51]())
- CUDA support (optional but recommended for deep learning)
- Operating system: Linux (recommended), macOS, or Windows

## Installation Methods

DI-engine can be installed using different methods to suit your needs:

```mermaid
flowchart TD
    A["DI-engine Installation"] --> B["PyPI Installation"]
    A --> C["Source Installation"]
    A --> D["Docker Installation"]
    
    B --> B1["Basic Installation"]
    B --> B2["With Optional Components"]
    
    C --> C1["Clone Repository"]
    C --> C2["Install in Development Mode"]
    
    D --> D1["Base Image"]
    D --> D2["Environment-specific Images"]
    
    D2 --> D21["Atari"]
    D2 --> D22["MuJoCo"]
    D2 --> D23["DMC"]
    D2 --> D24["Other Environments"]
```

### PyPI Installation

The simplest way to install DI-engine is through pip:

```bash
pip install DI-engine
```

Sources: [setup.py:1-197]()

### Source Code Installation

For the latest features or development work:

```bash
git clone https://github.com/opendilab/DI-engine.git
cd DI-engine
pip install -e .  # Install in development mode
```

Sources: [setup.py:1-197]()

### Docker Installation

DI-engine provides pre-built Docker images with different environments and dependencies:

```bash
# Base image with core functionality
docker pull opendilab/ding:nightly

# Images with specific environments
docker pull opendilab/ding:nightly-atari    # Atari environments
docker pull opendilab/ding:nightly-mujoco    # MuJoCo environments
docker pull opendilab/ding:nightly-dmc2gym   # DeepMind Control Suite
```

Run a container:
```bash
docker run -it --gpus all opendilab/ding:nightly
```

Sources: [docker/Dockerfile.base:1-72](), [docker/Dockerfile.env:1-148](), [.github/workflows/deploy.yml:1-457]()

## Core Dependencies

DI-engine automatically installs these core dependencies:

| Category | Dependencies |
|----------|-------------|
| Deep Learning | PyTorch (>=1.1.0) |
| Data Processing | NumPy (>=1.18.0), DI-treetensor (>=0.4.0), DI-toolkit (>=0.1.0) |
| Environments | Gym (==0.25.1), Gymnasium |
| Visualization | TensorboardX (>=2.2), Matplotlib, Wandb (<=0.19.0) |
| Utilities | EasyDict, PyYAML, CloudPickle, Hickle, Tabulate |
| Communication | Flask, Werkzeug, Requests, Redis |
| Machine Learning | Einops, Transformers, Datasets |

Sources: [setup.py:52-84]()

## Optional Components

DI-engine supports optional components for different use cases, installed as extras:

```mermaid
flowchart TD
    A["Optional Components"] --> B["Development Tools"]
    A --> C["Performance Optimization"]
    A --> D["Media Support"]
    A --> E["Environment Support"]
    
    B --> B1["test: pytest, coverage, etc."]
    B --> B2["style: flake8, yapf"]
    
    C --> C1["fast: numba, numpy-stl"]
    
    D --> D1["video: moviepy, imageio"]
    
    E --> E1["common_env: Atari, basic Gym"]
    E --> E2["gfootball_env: Google Football"]
    E --> E3["procgen_env: Procedural Generation"]
    E --> E4["minigrid_env: MiniGrid"]
    E --> E5["mario: Super Mario Bros"]
    E --> E6["smac_env: StarCraft Multi-Agent"]
    E --> E7["envpool: High-performance environments"]
```

Install extras by specifying them in brackets:

```bash
pip install DI-engine[test,video]  # Install with testing and video support
```

### Development Tools
```bash
# Testing utilities
pip install DI-engine[test]

# Code style tools
pip install DI-engine[style]
```

### Performance Optimization
```bash
pip install DI-engine[fast]
```

### Media Support
```bash
pip install DI-engine[video]
```

### Environment Support

```bash
# Common environments (Atari, etc.)
pip install DI-engine[common_env]

# Google Football
pip install DI-engine[gfootball_env]

# Procedurally generated environments
pip install DI-engine[procgen_env]

# MiniGrid
pip install DI-engine[minigrid_env]

# Super Mario Bros
pip install DI-engine[mario]

# StarCraft Multi-Agent Challenge
pip install DI-engine[smac_env]

# High-performance environment vectorization
pip install DI-engine[envpool]
```

Sources: [setup.py:86-182]()

## Environment-Specific Setup

### Atari Environments

After installing dependencies:
```bash
pip install DI-engine[common_env]
pip install autorom
AutoROM --accept-license
```

Sources: [docker/Dockerfile.env:1-9]()

### MuJoCo Environment

MuJoCo is a physics engine for detailed rigid body simulations:

1. Install MuJoCo:
```bash
mkdir -p ~/.mujoco
wget https://mujoco.org/download/mujoco210-linux-x86_64.tar.gz -O mujoco.tar.gz
tar -xf mujoco.tar.gz -C ~/.mujoco
```

2. Set environment variables:
```bash
echo "export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/.mujoco/mjpro210/bin:~/.mujoco/mujoco210/bin" >> ~/.bashrc
source ~/.bashrc
```

3. Install Python bindings:
```bash
pip install "cython<3"
pip install numpy
pip install -U "gym[mujoco,mujoco_py]==0.25.1" --user
pip install gymnasium[mujoco]
```

Sources: [docker/Dockerfile.env:10-42]()

### DeepMind Control Suite

The DeepMind Control Suite provides continuous control tasks:

```bash
# Install dmc2gym
pip install git+https://github.com/denisyarats/dmc2gym.git
```

Example usage:

```python
from dizoo.dmc2gym.envs import DMC2GymEnv
from easydict import EasyDict

# Create environment
env = DMC2GymEnv(EasyDict({
    "domain_name": "cartpole",
    "task_name": "balance",
    "frame_skip": 2,
}))

# Reset environment
obs = env.reset()

# Take a random action
random_action = env.random_action()
timestep = env.step(random_action)
```

Sources: [docker/Dockerfile.env:73-88](), [dizoo/dmc2gym/envs/dmc2gym_env.py:1-250]()

## Multi-GPU Training Setup

DI-engine supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel:

```mermaid
flowchart TD
    A["Multi-GPU Training Setup"] --> B["Initialize Distributed Process Group"]
    B --> C["Prepare Model and Data"]
    C --> D["Configure for Multi-GPU"]
    D --> E["Run Training"]
    
    B --> B1["dist_init() function"]
    C --> C1["Move model to CUDA"]
    D --> D1["Set multi_gpu=True in config"]
    E --> E1["Training automatically uses all GPUs"]
```

1. Initialize the distributed process group:

```python
from ding.utils import dist_init

# Initialize with NCCL backend (for GPU)
rank, world_size = dist_init(backend='nccl')
```

2. Configure for multi-GPU:

```python
# In your configuration
config.policy.multi_gpu = True
config.policy.cuda = True

# Convert config to DDP-compatible format
from ding.utils import to_ddp_config
config = to_ddp_config(config)
```

Sources: [ding/utils/pytorch_ddp_dist_helper.py:1-292](), [ding/policy/base_policy.py:1-405]()

## Verification

### Basic Verification
Verify DI-engine installation:

```python
import ding
print(ding.__version__)

# Try importing core components
from ding.policy import DQNPolicy
from ding.model import DQN
from ding.envs import BaseEnvManager
```

### Testing GPU Support

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"GPU device count: {torch.cuda.device_count()}")
print(f"Current GPU device: {torch.cuda.current_device()}")
print(f"GPU device name: {torch.cuda.get_device_name(0)}")
```

### Memory Profiling (Optional)

DI-engine includes a memory profiling utility to help optimize your models:

```python
import torch
from ding.utils import SimpleMemoryProfiler
from ding.model import DQN

# Create model and optimizer
model = DQN(obs_shape=4, action_shape=2)
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

# Create profiler
profiler = SimpleMemoryProfiler(model, optimizer, 'memory_profile', total_steps=1)

# Run your model
x = torch.randn(32, 4)
y = model(x)['logit']

# Profile memory usage
optimizer.zero_grad()
y.mean().backward()
optimizer.step()
profiler.step()
```

Sources: [ding/utils/memory_helper.py:1-100](), [ding/utils/tests/test_memory_helper.py:1-40]()

## Troubleshooting

### Package Conflicts
If you encounter conflicts with existing packages:

```bash
# Create a new virtual environment
python -m venv di_env
source di_env/bin/activate  # On Linux/Mac
di_env\Scripts\activate     # On Windows

# Install DI-engine in the clean environment
pip install DI-engine
```

### CUDA Issues
- Ensure compatible CUDA drivers are installed
- Verify PyTorch was installed with CUDA support
- Try setting: `export CUDA_VISIBLE_DEVICES=0,1,2,3` (use your GPU indices)

### Environment-Specific Issues
- **Atari**: Ensure ROMs are correctly installed with AutoROM
- **MuJoCo**: Verify environment variables are properly set
- **DeepMind Control Suite**: Check for necessary system libraries (OpenGL, etc.)

## DI-engine Architecture Overview

Understanding where installation fits in the overall DI-engine architecture:

```mermaid
flowchart TD
    subgraph "DI-engine Framework"
        A["Core Systems"] --> B["Policy System"]
        A --> C["Environment System"]
        A --> D["Model System"]
        A --> E["Pipeline System"]
        
        F["Deployment Options"] --> G["Local Development"]
        F --> H["Docker Containers"]
        F --> I["Kubernetes Orchestration"]
    end
    
    B --> B1["Reinforcement Learning Algorithms"]
    C --> C1["Environment Interfaces and Wrappers"]
    D --> D1["Neural Network Architectures"]
    E --> E1["Training and Evaluation Workflows"]
    
    J["Installation Process"] --> A
    J --> F
```

The installation process primarily sets up these core components, while optional installations enable specific features and environments.

Sources: [ding/utils/__init__.py:1-44](), [ding/worker/learner/base_learner.py:1-300](), [ding/model/template/vac.py:1-100]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [conda/meta.yaml](conda/meta.yaml)
- [ding/__init__.py](ding/__init__.py)
- [ding/entry/serial_entry_offline.py](ding/entry/serial_entry_offline.py)
- [ding/utils/tests/test_k8s_launcher.py](ding/utils/tests/test_k8s_launcher.py)

</details>



This page provides a quick start guide for new users of DI-engine, a generalized decision intelligence framework for PyTorch. We'll cover basic concepts, show how to create your first reinforcement learning program, and explain common workflows to get you up and running quickly. For detailed installation instructions, see [Installation and Setup](#1.1).

## Basic Concepts in DI-engine

DI-engine is built around several key components that work together to enable reinforcement learning training:

```mermaid
flowchart TD
    subgraph "DI-engine Core Components"
        Config["Configuration System"]
        Env["Environment System"]
        Policy["Policy System"]
        Model["Model System"]
        Pipeline["Training Pipeline"]
    end
    
    Config --> Pipeline
    Config --> Policy
    Config --> Env
    Policy --> Model
    Pipeline --> Env
    Pipeline --> Policy
```

Sources: [README.md:51-63]()

- **Environment**: Interfaces with the outside world where your agent acts
- **Policy**: Implements reinforcement learning algorithms (DQN, PPO, SAC, etc.)
- **Model**: Defines neural network architectures using PyTorch
- **Pipeline**: Orchestrates the training process (collecting data, learning, evaluation)

## Your First RL Program

Let's start with a minimal example to train a DQN agent on the CartPole environment:

```python
# Import necessary modules
from ding.config import compile_config
from ding.policy import create_policy
from ding.envs import get_vec_env_setting, create_env_manager
from ding.entry import serial_pipeline
import cartpole_dqn_config

# Use the provided config or define your own
cfg = cartpole_dqn_config.cartpole_dqn_config
cfg = compile_config(cfg, seed=0)

# Run the training pipeline
policy = serial_pipeline((cfg, cartpole_dqn_config.create_config), seed=0)
```

This minimal example will train a DQN policy on the CartPole environment and return the trained policy. The pipeline handles setting up environments, policy, and all the training components.

### Training Pipeline Flow

```mermaid
flowchart TD
    Start["Start"] --> ReadConfig["Read & Compile Config"]
    ReadConfig --> CreateComponents
    
    subgraph CreateComponents["Create Components"]
        CreateEnv["Create Environment Manager"]
        CreatePolicy["Create Policy (e.g., DQN)"]
        CreateCollector["Create Data Collector"]
        CreateBuffer["Create Replay Buffer"]
        CreateLearner["Create Learner"]
    end
    
    CreateComponents --> TrainingLoop
    
    subgraph TrainingLoop["Training Loop"]
        CollectData["Collect Experience"]
        StoreData["Store in Buffer"]
        SampleData["Sample Batch"]
        UpdatePolicy["Update Policy"]
        EvaluatePolicy["Evaluate Policy"]
        CheckStop["Check Stopping Condition"]
    end
    
    CollectData --> StoreData
    StoreData --> SampleData
    SampleData --> UpdatePolicy
    UpdatePolicy --> EvaluatePolicy
    EvaluatePolicy --> CheckStop
    CheckStop -->|"Continue"| CollectData
    CheckStop -->|"Stop"| End["Return Trained Policy"]
```

Sources: [README.md:47-63](), [ding/entry/serial_entry_offline.py:18-117]()

## Using the Command Line Interface

DI-engine provides a command-line interface to easily run experiments. After installing DI-engine, you can use the `ding` command:

```bash
# Train a DQN agent on CartPole
ding -m serial -c cartpole_dqn_config.py -s 0
```

Where:
- `-m serial` specifies the pipeline mode
- `-c cartpole_dqn_config.py` is the path to your configuration file
- `-s 0` sets the random seed

Sources: [README.md:145-156](), [conda/meta.yaml:11-14]()

## Components in Detail

### Configuration System

The configuration system is central to DI-engine. It allows you to define all aspects of your experiment:

```python
# Example of a basic DQN configuration
cartpole_dqn_config = dict(
    env=dict(
        # Environment settings
        collector_env_num=8,
        evaluator_env_num=5,
        n_evaluator_episode=5,
        stop_value=195,
    ),
    policy=dict(
        # Algorithm settings
        model=dict(
            obs_shape=4,
            action_shape=2,
        ),
        nstep=1,
        discount_factor=0.97,
        learn=dict(
            batch_size=64,
            learning_rate=0.001,
        ),
        collect=dict(
            n_sample=8,
        ),
        eval=dict(
            evaluator=dict(
                eval_freq=100,
            ),
        ),
    ),
)
```

The configuration is compiled using `compile_config()` which fills in default values and validates the configuration.

Sources: [README.md:176-191]()

### Policy and Model Relationship

```mermaid
classDiagram
    class BasePolicy {
        +learn_mode
        +collect_mode
        +eval_mode
        +forward()
        +compute_loss()
        +update()
    }
    
    class DQNPolicy {
        +learn_update()
        +collect_output()
        +eval_output()
    }
    
    class PPOPolicy {
        +learn_update()
        +collect_output()
        +eval_output()
    }
    
    class SACPolicy {
        +learn_update()
        +collect_output()
        +eval_output()
    }
    
    class ModelFactory {
        +create_model()
    }
    
    class QNetwork {
        +forward()
    }
    
    class ActorCritic {
        +forward()
    }
    
    BasePolicy <|-- DQNPolicy
    BasePolicy <|-- PPOPolicy
    BasePolicy <|-- SACPolicy
    
    DQNPolicy --> QNetwork
    PPOPolicy --> ActorCritic
    SACPolicy --> ActorCritic
    
    ModelFactory --> QNetwork
    ModelFactory --> ActorCritic
```

Sources: [README.md:223-246]()

## Common Workflows

### Training a New Agent

1. Define a configuration file for your environment and algorithm
2. Run the experiment using the `ding` command or by calling the pipeline in a Python script
3. Monitor training progress through logs and tensorboard

### Evaluating a Trained Agent

```python
# Evaluate a trained policy
from ding.policy import create_policy
from ding.envs import get_vec_env_setting, create_env_manager

# Create environment
env_fn, _, evaluator_env_cfg = get_vec_env_setting(cfg.env)
evaluator_env = create_env_manager(
    cfg.env.manager, [partial(env_fn, cfg=c) for c in evaluator_env_cfg]
)

# Load policy
policy = create_policy(cfg.policy, enable_field=['eval'])
policy.load_state_dict(torch.load('trained_model.pth'))

# Evaluate
obs = evaluator_env.reset()
while True:
    action = policy.eval(obs)
    obs, reward, done, info = evaluator_env.step(action)
    if done:
        break
```

Sources: [README.md:187-189]()

### Customizing Neural Network Models

DI-engine allows you to customize the neural networks used by your policies:

```python
from ding.model import FCEncoder, ConvEncoder
from ding.torch_utils import MLP

# Define a custom model
class CustomQNetwork(torch.nn.Module):
    def __init__(self, obs_shape, action_shape):
        super().__init__()
        # Use built-in components
        if isinstance(obs_shape, int) or len(obs_shape) == 1:
            self.encoder = FCEncoder(obs_shape, hidden_size_list=[512, 256])
        else:
            self.encoder = ConvEncoder(obs_shape)
        
        self.q_head = MLP(self.encoder.output_size, action_shape, hidden_size_list=[128])
    
    def forward(self, x):
        feature = self.encoder(x)
        q_value = self.q_head(feature)
        return q_value
```

You can then use this model with your policy by passing it as an argument:

```python
model = CustomQNetwork(obs_shape, action_shape)
policy = create_policy(cfg.policy, model=model)
```

Sources: [README.md:186-187]()

## Supported Algorithms and Environments

DI-engine supports a wide variety of reinforcement learning algorithms:

| Category | Algorithms |
|----------|------------|
| Basic RL | DQN, C51, QRDQN, IQN, Rainbow |
| Policy Gradient | PPO, A2C, IMPALA |
| Actor-Critic | SAC, TD3, DDPG |
| Multi-agent | QMIX, WQMIX, MAPPO, MADDPG |
| Offline RL | CQL, BCQ, TD3BC, Decision Transformer |
| Imitation Learning | GAIL, SQIL, DQfD |
| Model-based RL | MBPO, Dreamer |

And many environments:

| Category | Environments |
|----------|--------------|
| Classic Control | CartPole, Pendulum, Acrobot |
| Box2D | LunarLander, BipedalWalker |
| MuJoCo | HalfCheetah, Hopper, Walker2d |
| Atari | Pong, Breakout, SpaceInvaders |
| SMAC | StarCraft Multi-Agent Challenge |
| PettingZoo | Cooperative & competitive multi-agent |
| Custom | GoBigger, MetaDrive, Overcooked |

Sources: [README.md:194-246]()

## Next Steps

Once you're comfortable with the basics, you can explore:

- [Core Architecture](#2) for a deeper understanding of DI-engine's components
- [Configuration System](#2.1) to learn how to configure your experiments
- [Policy System](#4) to understand different RL algorithms
- [Environment System](#3) to learn how to use different environments
- [Model System](#5) to customize neural network architectures

For practical examples, check the `dizoo` directory in the repository, which contains many ready-to-use examples for different environments and algorithms.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [conda/meta.yaml](conda/meta.yaml)
- [ding/__init__.py](ding/__init__.py)
- [ding/entry/serial_entry_offline.py](ding/entry/serial_entry_offline.py)
- [ding/example/dqn_nstep.py](ding/example/dqn_nstep.py)
- [ding/framework/__init__.py](ding/framework/__init__.py)
- [ding/framework/context.py](ding/framework/context.py)
- [ding/framework/middleware/functional/ctx_helper.py](ding/framework/middleware/functional/ctx_helper.py)
- [ding/framework/parallel.py](ding/framework/parallel.py)
- [ding/framework/task.py](ding/framework/task.py)
- [ding/framework/tests/context_fake_data.py](ding/framework/tests/context_fake_data.py)
- [ding/framework/tests/test_context.py](ding/framework/tests/test_context.py)
- [ding/framework/tests/test_parallel.py](ding/framework/tests/test_parallel.py)
- [ding/framework/tests/test_task.py](ding/framework/tests/test_task.py)
- [ding/framework/tests/test_wrapper.py](ding/framework/tests/test_wrapper.py)
- [ding/model/template/vac.py](ding/model/template/vac.py)
- [ding/policy/base_policy.py](ding/policy/base_policy.py)
- [ding/utils/__init__.py](ding/utils/__init__.py)
- [ding/utils/log_helper.py](ding/utils/log_helper.py)
- [ding/utils/log_writer_helper.py](ding/utils/log_writer_helper.py)
- [ding/utils/memory_helper.py](ding/utils/memory_helper.py)
- [ding/utils/pytorch_ddp_dist_helper.py](ding/utils/pytorch_ddp_dist_helper.py)
- [ding/utils/tests/test_k8s_launcher.py](ding/utils/tests/test_k8s_launcher.py)
- [ding/utils/tests/test_log_helper.py](ding/utils/tests/test_log_helper.py)
- [ding/utils/tests/test_log_writer_helper.py](ding/utils/tests/test_log_writer_helper.py)
- [ding/utils/tests/test_memory_helper.py](ding/utils/tests/test_memory_helper.py)
- [ding/worker/learner/base_learner.py](ding/worker/learner/base_learner.py)
- [ding/worker/learner/learner_hook.py](ding/worker/learner/learner_hook.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the core architecture of DI-engine, a generalized decision intelligence engine for PyTorch. It explains the foundational components, their interactions, and the overall system design that powers the various reinforcement learning algorithms in the framework. This page focuses on the internal architecture rather than the usage patterns - for information about how to use DI-engine to implement specific algorithms, see the respective algorithm pages or the [Getting Started](#1.2) guide.

DI-engine's architecture is designed to be modular, extensible, and focused on reinforcement learning workflows. It provides a python-first, asynchronous-native framework built around a task middleware model that coordinates the essential components of reinforcement learning systems: environments, policies, and models.

## High-Level Architecture Overview

```mermaid
graph TD
    subgraph "Core Framework" ["Core Framework"]
        Task["Task & Context"]
        Config["Configuration System"]
        Middleware["Middleware System"]
    end
    
    subgraph "Policy System" ["Policy System"]
        BasePolicy["Base Policy"]
        CommandMode["Command Mode"]
        LearningAlgorithms["RL Algorithms<br>(DQN, PPO, SAC, etc.)"]
    end
    
    subgraph "Model System" ["Model System"]
        ModelRegistry["MODEL_REGISTRY"]
        ModelTemplates["Model Templates"]
        ModelComponents["Model Components<br>(Encoders, Heads)"]
    end
    
    subgraph "Environment System" ["Environment System"]
        BaseEnv["BaseEnv Interface"]
        EnvWrapper["DingEnvWrapper"]
        EnvManager["Environment Managers"]
    end
    
    subgraph "Pipeline System" ["Pipeline System"]
        SerialPipeline["Serial Pipeline"]
        Collectors["Collectors"]
        Evaluators["Evaluators"]
        Learners["Learners"]
        Buffer["Replay Buffer"]
    end
    
    Task --> Middleware
    Task --> SerialPipeline
    
    Config --> BasePolicy
    Config --> EnvManager
    Config --> ModelTemplates
    
    BasePolicy --> CommandMode
    CommandMode --> LearningAlgorithms
    
    LearningAlgorithms --> ModelTemplates
    ModelRegistry --> ModelTemplates
    ModelTemplates --> ModelComponents
    
    EnvManager --> EnvWrapper
    EnvWrapper --> BaseEnv
    
    SerialPipeline --> Collectors
    SerialPipeline --> Evaluators
    SerialPipeline --> Learners
    SerialPipeline --> Buffer
    
    Collectors --> EnvManager
    Collectors --> BasePolicy
    Evaluators --> EnvManager
    Evaluators --> BasePolicy
    Learners --> BasePolicy
```

Sources:
- [README.md:47-63](README.md:47-63)
- [setup.py:38-52](setup.py:38-52)
- [ding/utils/__init__.py:1-44](ding/utils/__init__.py:1-44)

## Framework Core Components

The foundation of DI-engine is built on several key abstractions that structure and orchestrate the workflow of reinforcement learning algorithms. These core components provide the framework within which the rest of the system operates.

### Task and Context

At the heart of DI-engine's architecture is the Task and Context system that orchestrates the workflow of RL algorithms.

```mermaid
classDiagram
    class Task {
        +start(async_mode, ctx, labels) Task
        +use(fn, lock) Task
        +forward(fn, ctx) Generator
        +backward(backward_stack) None
        +run(max_step) None
        +emit(event, *args, **kwargs) None
        +on(event, fn) None
        +wait_for(event, timeout) Any
        -_middleware List
        -_async_stack List
        -_backward_stack OrderedDict
        -_finish boolean
    }
    
    class Context {
        +renew() Context
        +keep(*keys) None
        +has_attr(key) boolean
    }
    
    class OnlineRLContext {
        +total_step int
        +env_step int
        +env_episode int
        +train_iter int
        +train_data Dict
        +train_output Dict
        +obs Tensor
        +action Dict
        +inference_output Dict
        +eval_value float
    }
    
    class OfflineRLContext {
        +total_step int
        +trained_env_step int
        +train_epoch int
        +train_iter int
        +train_data Dict
        +train_output Dict
        +eval_value float
    }
    
    Context <|-- OnlineRLContext
    Context <|-- OfflineRLContext
    Task --> Context : uses
```

- **Task**: Manages the execution flow of the middleware pipeline. It handles execution order, provides async capability, and facilitates communication between components.
- **Context**: Acts as a data container that passes information between middleware. Different context types (OnlineRLContext, OfflineRLContext) store different types of training state.

The Task system provides:
- **Sequential and asynchronous execution modes**: Tasks can run middleware sequentially or in parallel
- **Event-based communication**: Components can emit and listen for events
- **Generator-based control flow**: Middleware can yield to pause execution at strategic points

Sources:
- [ding/framework/task.py:69-553](ding/framework/task.py:69-553)
- [ding/framework/context.py:7-104](ding/framework/context.py:7-104)
- [ding/framework/tests/test_task.py:10-383](ding/framework/tests/test_task.py:10-383)
- [ding/framework/tests/context_fake_data.py:1-69](ding/framework/tests/context_fake_data.py:1-69)

### Middleware System

The middleware system provides a flexible way to define and compose processing steps in the RL pipeline.

```mermaid
graph TD
    subgraph "Middleware Architecture"
        Task["Task"] -- "registers" --> Middleware1["Middleware Function 1"]
        Task -- "registers" --> Middleware2["Middleware Function 2"]
        Task -- "passes" --> Context["Context"]
        Middleware1 -- "reads/writes" --> Context
        Middleware2 -- "reads/writes" --> Context
    end
    
    subgraph "Common Middleware"
        Collector["StepCollector"]
        Evaluator["InteractionEvaluator"]
        Learner["OffPolicyLearner"]
        DataHandler["DataPusher"]
    end
    
    subgraph "Execution Flow"
        Forward["task.forward()"]
        Backward["task.backward()"]
        Run["task.run()"]
        
        Forward --> Backward
        Backward --> Run
    end
```

- **Middleware**: Functions that process the context data and implement steps of the RL workflow
- **Pipeline composition**: Middleware can be composed sequentially or in parallel
- **Yield mechanism**: Middleware can yield control flow to implement before/after patterns

Middleware follows a simple pattern - they are functions that receive a context object, process it, and optionally yield to implement pre/post processing:

```python
def example_middleware(ctx):
    # Pre-processing
    ctx.some_value = prepare_data()
    yield  # Control returns after all other middleware has executed
    # Post-processing
    process_results(ctx.results)
```

Sources:
- [ding/framework/task.py:16-54](ding/framework/task.py:16-54)
- [ding/framework/middleware/functional/ctx_helper.py:1-29](ding/framework/middleware/functional/ctx_helper.py:1-29)
- [ding/example/dqn_nstep.py:1-64](ding/example/dqn_nstep.py:1-64)

### Parallel Execution

DI-engine supports distributed execution through its Parallel system, enabling multi-process and multi-node training.

```mermaid
classDiagram
    class Parallel {
        +runner(n_parallel_workers, mq_type, protocol, topology) Callable
        +on(event, fn) None
        +emit(event, *args, **kwargs) None
        +stop() None
        -_retries int
        -_event_loop EventLoop
        -_listener Thread
    }
    
    class MessageQueue {
        +subscribe(topic) None
        +publish(topic, msg) None
        +recv() Tuple
        +listen() None
    }
    
    Parallel --> MessageQueue : uses
    Parallel --> "EventLoop" : uses
```

Key features of the parallel system:
- **Process-based parallelism**: Spawns multiple processes for parallel execution
- **Message-passing communication**: Uses message queues for inter-process communication
- **Event-based API**: Provides emit/on methods for publishing and subscribing to events
- **Network topologies**: Supports different connection patterns (mesh, star, etc.)
- **Auto-recovery**: Can automatically recover from crashes in worker processes

Sources:
- [ding/framework/parallel.py:1-413](ding/framework/parallel.py:1-413)
- [ding/framework/tests/test_parallel.py:1-157](ding/framework/tests/test_parallel.py:1-157)
- [ding/utils/pytorch_ddp_dist_helper.py:1-251](ding/utils/pytorch_ddp_dist_helper.py:1-251)

## Policy System

The Policy system is the core component for implementing reinforcement learning algorithms. It defines how agents interact with environments, learn from data, and make decisions.

```mermaid
classDiagram
    class Policy {
        +default_config() EasyDict
        +learn_mode learn_function
        +collect_mode collect_function
        +eval_mode eval_function
        #_init_learn() None
        #_init_collect() None
        #_init_eval() None
        #_forward_learn(data) Dict
        #_forward_collect(data) Dict
        #_forward_eval(data) Dict
        #_create_model(cfg, model) Module
    }
    
    class PolicyMode {
        +forward(data) Dict
        +reset() None
        +state_dict() Dict
        +load_state_dict(state_dict) None
    }
    
    class CommandModePolicy {
        +_pre_process(obs) Dict
        +_post_process(output) Dict
        #command mode logic
    }
    
    class DQNPolicy {
        #DQN algorithm implementation
    }
    
    class PPOPolicy {
        #PPO algorithm implementation
    }
    
    class SACPolicy {
        #SAC algorithm implementation
    }
    
    Policy <|-- CommandModePolicy
    CommandModePolicy <|-- DQNPolicy
    CommandModePolicy <|-- PPOPolicy
    CommandModePolicy <|-- SACPolicy
    
    Policy --> "3" PolicyMode : has
```

The Policy system has several key design features:

1. **Three operational modes**:
   - **Learn mode**: For updating the policy from collected data
   - **Collect mode**: For interacting with environments to gather experiences
   - **Eval mode**: For evaluating policy performance

2. **Command Mode Architecture**: All specific algorithm policies inherit from a CommandModePolicy, which provides common pre/post-processing operations.

3. **Configuration System**: Policies use a recursive configuration system, where derived policies inherit and extend base configurations.

4. **Model Integration**: Policies are responsible for creating and using neural network models that implement the algorithm's decision-making and learning capabilities.

Sources:
- [ding/policy/base_policy.py:14-630](ding/policy/base_policy.py:14-630)
- [README.md:194-247](README.md:194-247)

## Model System

The Model system defines the neural network architectures that implement the various reinforcement learning algorithms. It provides a modular approach to building and combining model components.

```mermaid
graph TD
    subgraph "Model Registry System"
        ModelRegistry["MODEL_REGISTRY"]
        ModelCreation["create_model()"]
        
        ModelRegistry --> ModelCreation
    end
    
    subgraph "Model Templates"
        VACModel["VAC (Value Actor-Critic)"]
        DQNModel["DQN"]
        QACModel["QAC (Q Actor-Critic)"]
    end
    
    subgraph "Model Components"
        Encoders["Encoders<br>FCEncoder, ConvEncoder"]
        Heads["Heads<br>DiscreteHead, ReparameterizationHead"]
        Wrappers["Wrappers<br>TargetNetwork, HiddenState"]
    end
    
    ModelCreation --> VACModel
    ModelCreation --> DQNModel
    ModelCreation --> QACModel
    
    VACModel --> Encoders
    VACModel --> Heads
    
    DQNModel --> Encoders
    DQNModel --> Heads
    
    QACModel --> Encoders
    QACModel --> Heads
    
    VACModel --> Wrappers
    DQNModel --> Wrappers
    QACModel --> Wrappers
```

Key components of the Model system:

1. **Registry Pattern**: Models are registered with MODEL_REGISTRY and can be created by name.

2. **Model Templates**: Pre-defined architectures like VAC (Value Actor-Critic), DQN, etc., that implement specific algorithms.

3. **Component Composition**:
   - **Encoders**: Transform observations into feature representations (FCEncoder, ConvEncoder, etc.)
   - **Heads**: Output action distributions or value estimates (DiscreteHead, ReparameterizationHead, etc.)
   - **Wrappers**: Add functionality to models (TargetNetwork, HiddenState, etc.)

4. **Forward Mode Selection**: Models can have different forward methods for different purposes (e.g., `compute_actor`, `compute_critic`).

Example of a model template (VAC - Value Actor-Critic):

The VAC model shows how components are combined into a complete architecture:
- Observation input → Encoder → Actor and Critic Heads → Action logits and state values
- Supports discrete, continuous, and hybrid action spaces
- Configurable sharing of encoder between actor and critic

Sources:
- [ding/model/template/vac.py:1-384](ding/model/template/vac.py:1-384)
- [ding/utils/__init__.py:20-24](ding/utils/__init__.py:20-24)

## Environment System

The Environment system provides a standardized interface for interacting with a variety of reinforcement learning environments. It handles the communication between the agent and the environment.

```mermaid
classDiagram
    class BaseEnv {
        <<Interface>>
        +reset() observation
        +step(action) Tuple
        +close() None
        +seed(seed) None
        +observation_space Any
        +action_space Any
    }
    
    class DingEnvWrapper {
        -_env BaseEnv
        -_cfg Dict
        +reset() observation
        +step(action) Tuple
        +close() None
        +seed(seed, dynamic_seed) None
        +random_action() action
    }
    
    class BaseEnvManager {
        -_env_states List
        -_env_seed int
        +reset(reset_param) List
        +step(actions) List
        +seed(seed, dynamic_seed) None
        +launch(reset_param) None
        +close() None
    }
    
    class AsyncSubprocessEnvManager {
        -_env_fn Callable
        -_shared_memory Any
        -_conn List
        +reset(reset_param) List
        +step(actions) List
        -_worker_fn_robust() None
        -_wait() List
    }
    
    class SyncSubprocessEnvManager {
        +step(actions) List
    }
    
    BaseEnv <|-- DingEnvWrapper : implements
    BaseEnvManager <|-- AsyncSubprocessEnvManager : extends
    AsyncSubprocessEnvManager <|-- SyncSubprocessEnvManager : extends
    BaseEnvManager o-- DingEnvWrapper : manages
```

Key components of the Environment system:

1. **BaseEnv Interface**: Defines the standard methods for environment interaction (reset, step, close, seed).

2. **DingEnvWrapper**: Adapts various environments (Gym, Gymnasium, etc.) to the BaseEnv interface.

3. **Environment Managers**: Coordinate multiple environments for parallel data collection.
   - **AsyncSubprocessEnvManager**: Runs environments in separate processes asynchronously.
   - **SyncSubprocessEnvManager**: Runs environments in separate processes synchronously.
   - **GymVectorEnvManager**: Uses Gym's vectorized environment implementation.

4. **Vectorized Execution**: Enables efficient interaction with multiple environments in parallel.

The environment system supports:
- Various action spaces (discrete, continuous, hybrid)
- Dynamic and fixed seeding for reproducibility
- Environment state serialization for checkpointing
- Automatic retry mechanisms for robustness

Sources:
- [README.md:122-174](README.md:122-174)

## Pipeline System

The Pipeline system orchestrates the training process by connecting the various components of the reinforcement learning workflow.

```mermaid
graph TD
    subgraph "Pipeline System"
        SerialPipeline["Serial Pipeline"]
        
        subgraph "Components"
            Collector["Collector"]
            Evaluator["Evaluator"]
            Learner["Learner"]
            Buffer["Replay Buffer"]
        end
        
        SerialPipeline --> Collector
        SerialPipeline --> Evaluator
        SerialPipeline --> Learner
        SerialPipeline --> Buffer
        
        Collector --> Buffer
        Buffer --> Learner
        Learner --> Policy
        Evaluator --> Policy
        Collector --> Policy
    end
    
    subgraph "Learner Components"
        BaseLearner["BaseLearner"]
        Hooks["Learner Hooks"]
        LogBuffer["Log Buffer"]
        
        BaseLearner --> Hooks
        BaseLearner --> LogBuffer
    end
    
    Policy["Policy System"]
    Environment["Environment System"]
    
    Collector --> Environment
    Evaluator --> Environment
```

Key components of the Pipeline system:

1. **Serial Pipeline**: Orchestrates the training loop by coordinating the other components.

2. **Collector**: Gathers experiences by having the agent interact with the environment.
   - Manages the exploration-exploitation tradeoff
   - Collects transitions (state, action, reward, next state)
   - Handles episode boundaries and terminal states

3. **Buffer**: Stores collected experiences for training.
   - Supports various sampling strategies (uniform, prioritized, etc.)
   - May implement additional processing (n-step returns, etc.)

4. **Learner**: Updates the policy based on collected experiences.
   - Implements the optimization step of RL algorithms
   - Tracks training statistics and learning progress
   - Manages model checkpoints and logging

5. **Evaluator**: Assesses the performance of the current policy.
   - Runs the policy without exploration
   - Computes performance metrics (episode returns, success rate, etc.)
   - May visualize agent behavior

The BaseLearner class handles the learning process with features like:
- Hook system for extensibility (save checkpoints, log metrics, etc.)
- Monitoring training metrics
- Automatic logging to console and tensorboard
- Distributed training support

Sources:
- [ding/worker/learner/base_learner.py:16-634](ding/worker/learner/base_learner.py:16-634)
- [ding/worker/learner/learner_hook.py:1-344](ding/worker/learner/learner_hook.py:1-344)
- [ding/utils/log_helper.py:1-174](ding/utils/log_helper.py:1-174)
- [ding/utils/log_writer_helper.py:1-135](ding/utils/log_writer_helper.py:1-135)

## Integration and Data Flow

Here we illustrate how all the components interact in a complete training pipeline:

```mermaid
sequenceDiagram
    participant CLI as CLI Entry
    participant Pipe as Serial Pipeline
    participant Col as Collector
    participant Env as Environment
    participant Buf as Buffer
    participant Learn as Learner
    participant Pol as Policy
    participant Eval as Evaluator
    
    CLI->>Pipe: Initialize training
    Pipe->>Col: Create collector
    Pipe->>Env: Create environment
    Pipe->>Buf: Create buffer
    Pipe->>Learn: Create learner
    Pipe->>Eval: Create evaluator
    Pipe->>Pol: Create policy
    
    loop Training Loop
        Col->>Pol: Get action (collect mode)
        Pol-->>Col: Return action
        Col->>Env: Apply action
        Env-->>Col: Return observation, reward, done
        Col->>Buf: Store transition
        
        Buf->>Learn: Provide training batch
        Learn->>Pol: Update policy (learn mode)
        Pol-->>Learn: Return training metrics
        
        Eval->>Pol: Get action (eval mode)
        Pol-->>Eval: Return action
        Eval->>Env: Apply action
        Env-->>Eval: Return observation, reward, done
        Eval->>Pipe: Report evaluation metrics
        
        Pipe->>Pipe: Check stopping condition
    end
```

Key integration points:

1. **Configuration Flow**: Configuration parameters flow from the entry point through the pipeline to each component.

2. **Data Flow**:
   - Environment generates observations and rewards
   - Policy generates actions based on observations
   - Collector mediates the interaction and stores transitions
   - Buffer provides data batches to the learner
   - Learner updates the policy
   - Evaluator assesses policy performance

3. **Control Flow**: The task system manages the execution order, ensuring that steps happen in the correct sequence:
   - Collection happens before learning
   - Learning happens before evaluation
   - State is maintained across iterations

4. **Event System**: Components can communicate through the event system:
   - Learner can emit training statistics
   - Evaluator can emit performance metrics
   - Pipeline can emit control events (stop, pause, resume)

Sources:
- [ding/entry/serial_entry_offline.py:18-113](ding/entry/serial_entry_offline.py:18-113)
- [ding/framework/__init__.py:1-12](ding/framework/__init__.py:1-12)

## Advanced Features

DI-engine includes several advanced features that enhance its capabilities:

### Memory Profiling and Optimization

DI-engine provides tools for monitoring and optimizing memory usage:

```mermaid
graph TD
    subgraph "Memory Profiling System"
        Profiler["SimpleMemoryProfiler"]
        MemState["SimpleMemState"]
        ActState["ActivationMemState"]
        
        Profiler --> MemState
        Profiler --> ActState
        
        MemState --> ModelView["Model Memory View"]
        ActState --> ActivationView["Activation Memory View"]
    end
```

- **Memory Profiler**: Tracks memory usage of model parameters, gradients, and activations
- **Memory Tracking**: Hierarchical view of memory usage by model component
- **Visualization**: Generates visualizations of memory usage patterns

Sources:
- [ding/utils/memory_helper.py:1-376](ding/utils/memory_helper.py:1-376)
- [ding/utils/tests/test_memory_helper.py:1-40](ding/utils/tests/test_memory_helper.py:1-40)

### Deployment and Distribution

DI-engine supports deployment on various platforms:

```mermaid
graph TD
    subgraph "Deployment Options"
        Docker["Docker Containers"]
        K8s["Kubernetes"]
        
        Docker --> K8s
        
        K8sLauncher["K8sLauncher"]
        OrchestratorLauncher["OrchestratorLauncher"]
        
        K8s --> K8sLauncher
        K8sLauncher --> OrchestratorLauncher
    end
```

- **Docker Integration**: Ready-to-use Docker images for different environments
- **Kubernetes Support**: Orchestration for large-scale training
- **Multi-GPU Training**: Distributed data parallel training on multiple GPUs

Sources:
- [ding/utils/tests/test_k8s_launcher.py:1-77](ding/utils/tests/test_k8s_launcher.py:1-77)

## Summary

DI-engine's core architecture is built on a flexible framework of Task and Middleware that coordinate the key components of reinforcement learning systems:

- **Policy System**: Implements RL algorithms with learn, collect, and eval modes
- **Model System**: Provides modular neural network components for implementing policies
- **Environment System**: Standardizes interaction with various simulation environments
- **Pipeline System**: Orchestrates the training process connecting all components

This architecture enables:
1. **Modularity**: Components can be developed and tested independently
2. **Flexibility**: Different algorithms can be implemented by combining components
3. **Scalability**: Distributed training across multiple processes and machines
4. **Extensibility**: New features can be added through the middleware system

The middleware-based approach also makes it easy to implement common RL practices like:
- Checkpointing and restoration
- Logging and visualization
- Custom data processing
- Complex training schedules

Sources:
- [README.md:47-126](README.md:47-126)
- [CHANGELOG:1-554](CHANGELOG:1-554)

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/config/config.py](ding/config/config.py)
- [ding/entry/__init__.py](ding/entry/__init__.py)
- [ding/entry/cli.py](ding/entry/cli.py)
- [ding/entry/serial_entry_dqfd.py](ding/entry/serial_entry_dqfd.py)
- [ding/entry/tests/test_serial_entry.py](ding/entry/tests/test_serial_entry.py)
- [ding/entry/tests/test_serial_entry_algo.py](ding/entry/tests/test_serial_entry_algo.py)
- [ding/entry/tests/test_serial_entry_dqfd.py](ding/entry/tests/test_serial_entry_dqfd.py)
- [ding/model/template/__init__.py](ding/model/template/__init__.py)
- [ding/policy/__init__.py](ding/policy/__init__.py)
- [ding/policy/command_mode_policy_instance.py](ding/policy/command_mode_policy_instance.py)
- [ding/policy/dqfd.py](ding/policy/dqfd.py)
- [ding/reward_model/__init__.py](ding/reward_model/__init__.py)
- [ding/rl_utils/__init__.py](ding/rl_utils/__init__.py)
- [ding/rl_utils/tests/test_td.py](ding/rl_utils/tests/test_td.py)
- [dizoo/atari/config/serial/pong/pong_dqfd_config.py](dizoo/atari/config/serial/pong/pong_dqfd_config.py)
- [dizoo/atari/config/serial/qbert/qbert_dqfd_config.py](dizoo/atari/config/serial/qbert/qbert_dqfd_config.py)
- [dizoo/atari/config/serial/spaceinvaders/spaceinvaders_dqfd_config.py](dizoo/atari/config/serial/spaceinvaders/spaceinvaders_dqfd_config.py)
- [dizoo/box2d/lunarlander/config/lunarlander_dqfd_config.py](dizoo/box2d/lunarlander/config/lunarlander_dqfd_config.py)
- [dizoo/classic_control/cartpole/config/__init__.py](dizoo/classic_control/cartpole/config/__init__.py)
- [dizoo/classic_control/cartpole/config/cartpole_dqfd_config.py](dizoo/classic_control/cartpole/config/cartpole_dqfd_config.py)

</details>



## Introduction

The Configuration System in DI-engine provides a structured, flexible approach to configuring reinforcement learning experiments. It serves as the bridge between user-defined parameters and the execution of RL algorithms, handling the reading, compilation, and saving of configurations for various components like policies, environments, collectors, and more.

This page explains how to use the Configuration System, its internal structure, and how it integrates with other components in DI-engine. For information about specific algorithm configurations, see the respective algorithm pages under [Policy System](#4).

Sources: [ding/config/config.py:27-116](), [ding/entry/cli.py:1-290]()

## Configuration System Architecture

The following diagram illustrates the overall architecture of the configuration system in DI-engine:

```mermaid
graph TD
    subgraph "User Layer"
        ConfigFile["Python Config Files"]
        CLIArgs["Command Line Arguments"]
    end
    
    subgraph "Configuration System"
        ConfigReader["Config Reader<br>read_config()"]
        ConfigCompiler["Config Compiler<br>compile_config()"]
        
        subgraph "Default Configs"
            PolicyDefaults["Policy Default Configs"]
            EnvDefaults["Environment Default Configs"]
            BufferDefaults["Buffer Default Configs"]
            CollectorDefaults["Collector Default Configs"]
        end
    end
    
    subgraph "Training System"
        Pipeline["Training Pipeline<br>serial_pipeline()"]
        Components["System Components<br>(Policy, Environment, etc.)"]
    end
    
    ConfigFile --> ConfigReader
    CLIArgs --> ConfigReader
    ConfigReader --> ConfigCompiler
    
    PolicyDefaults --> ConfigCompiler
    EnvDefaults --> ConfigCompiler
    BufferDefaults --> ConfigCompiler
    CollectorDefaults --> ConfigCompiler
    
    ConfigCompiler --> Pipeline
    Pipeline --> Components
```

Sources: [ding/config/config.py:327-474](), [ding/entry/cli.py:182-290]()

## Configuration Structure

In DI-engine, configurations are typically defined as Python dictionaries or EasyDict objects. There are three main types of configuration:

1. **Main Configuration (`main_config`)**: Contains all experiment parameters including environment, policy, and experiment settings
2. **Create Configuration (`create_config`)**: Specifies what types of components to create (environment, policy, buffer, etc.)
3. **System Configuration (`system_config`)**: Used for parallel/distributed training to configure system-related parameters

The core structure follows these templates:

```mermaid
classDiagram
    class MainConfig {
        +env: EnvConfig
        +policy: PolicyConfig
        +exp_name: str
        +seed: int
    }
    
    class CreateConfig {
        +env: dict
        +env_manager: dict
        +policy: dict
        +replay_buffer: dict
        +collector: dict
    }
    
    class PolicyConfig {
        +model: dict
        +learn: dict
        +collect: dict
        +eval: dict
        +other: dict
    }
    
    class EnvConfig {
        +manager: dict
        +collector_env_num: int
        +evaluator_env_num: int
        +n_evaluator_episode: int
        +stop_value: int
    }
    
    MainConfig --> EnvConfig: contains
    MainConfig --> PolicyConfig: contains
```

Sources: [ding/config/config.py:301-310]()

### Configuration Templates

DI-engine provides templates to ensure all required sections are present:

```python
policy_config_template = dict(
    model=dict(),
    learn=dict(learner=dict()),
    collect=dict(collector=dict()),
    eval=dict(evaluator=dict()),
    other=dict(replay_buffer=dict()),
)

env_config_template = dict(
    manager=dict(), 
    stop_value=int(1e10), 
    n_evaluator_episode=4
)
```

Sources: [ding/config/config.py:301-310]()

## Reading and Compiling Configurations

### Reading Configurations

The configuration system provides several functions to read configurations:

| Function | Description |
|----------|-------------|
| `read_config(path)` | Reads a Python file and extracts `main_config` and `create_config` |
| `read_config_with_system(path)` | Also extracts `system_config` for distributed training |
| `read_config_yaml(path)` | Reads configuration from a YAML file |
| `read_config_directly(path)` | Reads a file and returns the config dictionary directly |

Sources: [ding/config/config.py:119-217]()

### The Config Class

The `Config` class is the base class for configuration handling:

```mermaid
classDiagram
    class Config {
        -dict _cfg_dict
        -str _text
        -str _filename
        +__init__(cfg_dict, cfg_text, filename)
        +file_to_dict(filename): Config
        -_file_to_dict(filename): Tuple
        +cfg_dict: dict
    }
```

Sources: [ding/config/config.py:27-116]()

### Configuration Compilation

The core function `compile_config` takes a user configuration and compiles it into a complete configuration by merging it with default configurations from various components:

```mermaid
flowchart TD
    subgraph "Input"
        cfg["User Config"]
        create_cfg["Create Config"]
        seed["Random Seed"]
    end
    
    subgraph "Component Selection"
        env_manager["Environment Manager Class"]
        policy["Policy Class"]
        env["Environment Class"]
    end
    
    subgraph "Default Configs"
        env_default["Environment Default Config"]
        policy_default["Policy Default Config"]
        collector_default["Collector Default Config"]
        buffer_default["Buffer Default Config"]
    end
    
    subgraph "Compilation Process"
        get_defaults["Get Default Configs"]
        merge_defaults["Merge With User Config"]
        compile_special["Compile Special Components"]
    end
    
    subgraph "Output"
        compiled_config["Compiled Configuration"]
        save_config["Save Configuration"]
    end
    
    cfg --> get_defaults
    create_cfg --> env_manager
    create_cfg --> policy
    create_cfg --> env
    
    env --> env_default
    policy --> policy_default
    env_manager --> env_default
    
    env_default --> get_defaults
    policy_default --> get_defaults
    collector_default --> compile_special
    buffer_default --> compile_special
    
    get_defaults --> merge_defaults
    merge_defaults --> compile_special
    compile_special --> compiled_config
    
    compiled_config --> save_config
    seed --> compiled_config
```

Sources: [ding/config/config.py:327-474]()

## Special Configurations

Some components require special compilation methods:

### Buffer Configuration

The `compile_buffer_config` function handles buffer-specific configurations, including support for multiple buffers:

```python
def compile_buffer_config(policy_cfg: EasyDict, user_cfg: EasyDict, buffer_cls) -> EasyDict:
    # Handle single or multi-buffer configurations
    policy_multi_buffer = policy_cfg.other.replay_buffer.get('multi_buffer', False)
    # Merge default buffer configs with user configs
    # Return the compiled buffer config
```

Sources: [ding/config/config.py:243-277]()

### Collector Configuration

The `compile_collector_config` function handles collector-specific configuration:

```python
def compile_collector_config(policy_cfg: EasyDict, user_cfg: EasyDict, collector_cls) -> EasyDict:
    # Get collector class if not provided
    # Merge default collector configs with user configs
    # Return the compiled collector config
```

Sources: [ding/config/config.py:280-298]()

## CLI Integration

The configuration system integrates with the Command Line Interface (CLI) to provide a convenient way to run experiments. The CLI allows users to:

1. Specify a configuration file path
2. Override specific configuration parameters
3. Run different types of experiments (serial, parallel, distributed)

```mermaid
flowchart LR
    subgraph "CLI Arguments"
        config["--config: Config File Path"]
        mode["--mode: Training Mode"]
        seed["--seed: Random Seed"]
        env["--env: Environment Name"]
        policy["--policy: Policy Name"]
        exp_name["--exp-name: Experiment Name"]
    end
    
    subgraph "Configuration Processing"
        read_config["read_config()"]
        get_predefined["get_predefined_config()"]
        run_pipeline["Run Pipeline"]
    end
    
    subgraph "Training Pipeline"
        serial["serial_pipeline()"]
        parallel["parallel_pipeline()"]
        dist["dist_pipeline()"]
    end
    
    config --> read_config
    env --> get_predefined
    policy --> get_predefined
    
    read_config --> run_pipeline
    get_predefined --> run_pipeline
    
    mode --> run_pipeline
    seed --> run_pipeline
    exp_name --> run_pipeline
    
    run_pipeline --> serial
    run_pipeline --> parallel
    run_pipeline --> dist
```

Sources: [ding/entry/cli.py:38-290](), [ding/entry/__init__.py:1-29]()

## Common Usage Patterns

### Basic Usage

The most common pattern for using the configuration system is:

1. Define configuration files with `main_config` and `create_config`
2. Load configurations using the CLI or `read_config`
3. Let the system compile the configuration
4. Pass the compiled configuration to a training pipeline

Example from test code:

```python
# Load and modify configuration
config = [deepcopy(cartpole_dqn_config), deepcopy(cartpole_dqn_create_config)]
config[0].policy.learn.update_per_collect = 1
config[0].exp_name = 'cartpole_dqn_unittest'

# Run training pipeline with configuration
serial_pipeline(config, seed=0, max_train_iter=1)
```

Sources: [ding/entry/tests/test_serial_entry.py:61-70]()

### Algorithm Configurations

Each reinforcement learning algorithm in DI-engine has its own default configuration defined in its policy class:

```python
@POLICY_REGISTRY.register('dqfd')
class DQFDPolicy(DQNPolicy):
    config = dict(
        type='dqfd',
        cuda=False,
        priority=True,
        discount_factor=0.99,
        nstep=10,
        learn=dict(
            lambda1=1.0,  # n-step return
            lambda2=1.0,  # supervised loss
            lambda3=1e-5,  # L2 regularization
            # ... more configuration
        ),
        # ... more configuration
    )
    # ... policy implementation
```

When using these algorithms, their default configurations are automatically merged with user-provided configurations during the compilation process.

Sources: [ding/policy/dqfd.py:68-125](), [ding/policy/command_mode_policy_instance.py:1-469]()

## Available Algorithm Configurations

DI-engine supports a wide range of reinforcement learning algorithms, each with its own configuration. Some of the available algorithms include:

| Algorithm Type | Algorithms |
|---------------|------------|
| Value-Based | DQN, C51, QR-DQN, IQN, FQF, Rainbow |
| Policy Gradient | REINFORCE, A2C, PPO, IMPALA |
| Actor-Critic | DDPG, TD3, SAC |
| Multi-Agent | QMIX, WQMIX, COMA, ATOC, QTRAN |
| Imitation Learning | BC, DQFD, SQIL |
| Offline RL | CQL, TD3+BC, DT |

Sources: [ding/policy/__init__.py:1-61](), [ding/model/template/__init__.py:1-33]()

## Conclusion

The Configuration System in DI-engine provides a flexible, structured approach to configuring reinforcement learning experiments. It handles the complexity of ensuring all components have proper configuration by merging user-provided settings with sensible defaults. This system enables researchers and practitioners to focus on the parameters that matter for their specific experiments while the system handles the rest.

---

# Page: Task and Context Framework

# Task and Context Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/entry/tests/test_serial_entry_preference_based_irl_onpolicy.py](ding/entry/tests/test_serial_entry_preference_based_irl_onpolicy.py)
- [ding/example/dqn.py](ding/example/dqn.py)
- [ding/example/dqn_new_env.py](ding/example/dqn_new_env.py)
- [ding/example/dqn_nstep.py](ding/example/dqn_nstep.py)
- [ding/example/ppo.py](ding/example/ppo.py)
- [ding/example/ppo_with_complex_obs.py](ding/example/ppo_with_complex_obs.py)
- [ding/framework/__init__.py](ding/framework/__init__.py)
- [ding/framework/context.py](ding/framework/context.py)
- [ding/framework/middleware/collector.py](ding/framework/middleware/collector.py)
- [ding/framework/middleware/functional/advantage_estimator.py](ding/framework/middleware/functional/advantage_estimator.py)
- [ding/framework/middleware/functional/collector.py](ding/framework/middleware/functional/collector.py)
- [ding/framework/middleware/functional/ctx_helper.py](ding/framework/middleware/functional/ctx_helper.py)
- [ding/framework/middleware/functional/evaluator.py](ding/framework/middleware/functional/evaluator.py)
- [ding/framework/middleware/functional/trainer.py](ding/framework/middleware/functional/trainer.py)
- [ding/framework/middleware/tests/mock_for_test.py](ding/framework/middleware/tests/mock_for_test.py)
- [ding/framework/middleware/tests/test_collector.py](ding/framework/middleware/tests/test_collector.py)
- [ding/framework/middleware/tests/test_evaluator.py](ding/framework/middleware/tests/test_evaluator.py)
- [ding/framework/parallel.py](ding/framework/parallel.py)
- [ding/framework/task.py](ding/framework/task.py)
- [ding/framework/tests/context_fake_data.py](ding/framework/tests/context_fake_data.py)
- [ding/framework/tests/test_context.py](ding/framework/tests/test_context.py)
- [ding/framework/tests/test_parallel.py](ding/framework/tests/test_parallel.py)
- [ding/framework/tests/test_task.py](ding/framework/tests/test_task.py)
- [ding/framework/tests/test_wrapper.py](ding/framework/tests/test_wrapper.py)
- [ding/policy/ppof.py](ding/policy/ppof.py)
- [ding/utils/default_helper.py](ding/utils/default_helper.py)
- [ding/utils/dict_helper.py](ding/utils/dict_helper.py)
- [ding/utils/log_helper.py](ding/utils/log_helper.py)
- [ding/utils/log_writer_helper.py](ding/utils/log_writer_helper.py)
- [ding/utils/tests/test_log_helper.py](ding/utils/tests/test_log_helper.py)
- [ding/utils/tests/test_log_writer_helper.py](ding/utils/tests/test_log_writer_helper.py)

</details>



The Task and Context Framework is a core component of DI-engine that orchestrates reinforcement learning (RL) workflows. It provides a flexible, composable approach to building RL pipelines using a middleware pattern. This framework enables developers to create modular, reusable components that can be combined to form complete RL algorithms.

For information about the specific middleware implementations that work within this framework, see [Middleware System](#2.3).

## Core Components and Architecture

The Task and Context Framework consists of three main components:

1. **Task**: Manages workflow execution, middleware registration, and control flow
2. **Context**: Provides shared state between middleware components  
3. **Middleware**: Functions that perform specific operations within the RL pipeline

```mermaid
graph TD
    Task["Task class (task.py)"] -- "task.use(middleware)" --> Middleware["Middleware functions"]
    Task -- "ctx = task.ctx" --> Context["Context class (context.py)"]
    Middleware -- "ctx.train_data = data" --> Context
    Context -- "data = ctx.train_data" --> Middleware
    Task -- "ctx = ctx.renew()" --> Context
```

Sources: [ding/framework/task.py](), [ding/framework/context.py]()

### Context

The Context is a dataclass that serves as a shared state container, passing information between middlewares. It maintains a lifecycle tied to a training iteration, with mechanisms to preserve specific data across iterations.

```mermaid
classDiagram
    class Context {
        +_kept_keys: set
        +total_step: int
        +renew() Context
        +keep(*keys) None
        +has_attr(key) bool
    }
    
    class OnlineRLContext {
        +env_step: int
        +env_episode: int
        +train_iter: int
        +train_data: Union[Dict, List]
        +train_output: Union[Dict, List]
        +obs: Tensor
        +action: List
        +inference_output: Dict
        +trajectories: List
        +episodes: List
        +trajectory_end_idx: List
        +eval_value: float
    }
    
    class OfflineRLContext {
        +trained_env_step: int
        +train_epoch: int
        +train_iter: int
        +train_data: Union[Dict, List]
        +train_output: Union[Dict, List]
        +eval_value: float
    }
    
    Context <|-- OnlineRLContext
    Context <|-- OfflineRLContext
```

Sources: [ding/framework/context.py:7-105]()

The base `Context` class provides these key methods:

- **renew()**: Creates a new context for the next iteration, carrying over only "kept" properties
- **keep(\*keys)**: Marks properties to be preserved across context renewals
- **has_attr(key)**: Checks if a specific attribute exists in the context

The framework provides two specialized context classes:

1. **OnlineRLContext**: For online RL algorithms that interact with environments in real-time
2. **OfflineRLContext**: For offline RL algorithms that learn from static datasets

Each context type defines fields appropriate for its use case. For example, `OnlineRLContext` includes environment-related fields (`env_step`, `env_episode`), while both include training-related fields (`train_iter`, `train_data`).

### Task

The `Task` class manages the execution pipeline, middleware registration, and workflow control. It's responsible for orchestrating the entire RL process.

```python
# Example of creating and using a Task
from ding.framework import task
from ding.framework.context import OnlineRLContext

with task.start(ctx=OnlineRLContext()):
    task.use(middleware1)
    task.use(middleware2)
    task.run(max_step=100)
```

Key methods of the `Task` class include:

| Method | Purpose |
|--------|---------|
| `use(fn)` | Register a middleware function |
| `use_wrapper(fn)` | Register a wrapper to be applied to all middlewares |
| `run(max_step)` | Execute the pipeline for a specified number of iterations |
| `forward(fn, ctx)` | Execute a middleware until a yield statement or completion |
| `backward(backward_stack)` | Execute the remaining portion of middlewares (after yield) |
| `serial(*fns)` | Wrap functions to run in serial |
| `parallel(*fns)` | Wrap functions to run in parallel |
| `renew()` | Create a new context for the next iteration |

The `Task` class implements a singleton pattern through the module-level instance `task`.

Sources: [ding/framework/task.py:69-550]()

### Execution Flow

The Task and Context Framework uses a unique forward-backward execution pattern that allows for complex middleware interactions:

```mermaid
graph TD
    subgraph TaskExecution ["Task.run() Execution"]
        direction LR
        RunTask["task.run(max_step)"] --> ForwardPhase["Forward phase: task.forward(fn)"]
        ForwardPhase --> SyncPhase["Sync phase: task.sync()"]
        SyncPhase --> BackwardPhase["Backward phase: task.backward()"]
        BackwardPhase --> RenewContext["Renew context: task.renew()"]
        RenewContext --> NextIterOrFinish["Next iteration or finish"]
    end
    
    subgraph MiddlewareExecution ["Middleware Execution (e.g., gae_estimator)"]
        MiddlewareStart["Process input: ctx.trajectories"] --> YieldPoint["yield: Pause execution"]
        YieldPoint --> MiddlewareResume["Process output: ctx.train_data"]
    end
    
    ForwardPhase -- "Execute until yield" --> MiddlewareStart
    YieldPoint -- "Store in _backward_stack" --> SyncPhase
    BackwardPhase -- "Resume from yield" --> MiddlewareResume
```

Sources: [ding/framework/task.py:194-217]()

The execution flow consists of these key steps:

1. **Forward Phase**: Execute each middleware until a `yield` statement or completion
2. **Sync Phase**: Wait for any asynchronous tasks to complete
3. **Backward Phase**: Resume execution of middlewares that used `yield`
4. **Renew Context**: Create a new context for the next iteration

This pattern allows middlewares to pause execution at strategic points (using `yield`) and resume after other middlewares have executed, enabling complex dependencies and data flows.

## Understanding Middleware

Middlewares are functions that take a context object as input, perform operations, and potentially modify the context. They can be simple functions or generated by factory functions that provide additional configuration.

```mermaid
graph TD
    MW["Middleware Function (e.g., gae_estimator)"] --> Factory["Factory function: returns _gae"]
    Factory --> Inner["Inner function: _gae(ctx)"]
    Inner --> Part1["Part 1: Process input (ctx.trajectories)"]
    Part1 --> Yield["yield statement"]
    Yield --> Part2["Part 2: Process output (ctx.train_data)"]
    
    subgraph Execution["Execution in Task"]
        TaskForward["task.forward(mw)"] --> ExecutePart1["Execute up to yield"]
        ExecutePart1 --> StoreGen["Store generator in _backward_stack"]
        StoreGen --> TaskBackward["task.backward()"]
        TaskBackward --> ExecutePart2["Execute after yield"]
    end
    
    Yield -.-> StoreGen
    Part1 -.-> ExecutePart1
    Part2 -.-> ExecutePart2
```

Sources: [ding/framework/middleware/functional/advantage_estimator.py:18-105](), [ding/framework/middleware/functional/collector.py:50-86](), [ding/framework/middleware/functional/trainer.py:10-54]()

Common middleware types include:

- **Collector**: Gathers experiences from environments (e.g., `StepCollector`, `EpisodeCollector`)
- **Advantage Estimator**: Calculates advantage estimates for policy gradient methods (e.g., `gae_estimator`)
- **Trainer**: Updates the policy based on collected data (e.g., `trainer`, `multistep_trainer`)
- **Evaluator**: Evaluates policy performance (e.g., `interaction_evaluator`)

Middlewares can yield control back to the task at key points, allowing for complex execution patterns. For example, a data collection middleware might yield after gathering experiences, allowing an advantage calculation middleware to process that data before training continues.

Example of a middleware with yield:

```python
def gae_estimator(cfg, policy, buffer_=None):
    def _gae(ctx):
        # Process trajectories data
        data = ttorch_collate(ctx.trajectories, cat_1dim=True)
        
        # Calculate advantages
        with torch.no_grad():
            value = model.forward(data.obs, mode='compute_critic')['value']
            next_value = model.forward(data.next_obs, mode='compute_critic')['value']
            data.adv = gae(data_, cfg.policy.collect.discount_factor, cfg.policy.collect.gae_lambda)
        
        # Store results in context or buffer
        if buffer_ is None:
            ctx.train_data = data
        else:
            for d in data:
                buffer_.push(d)
        
        ctx.trajectories = None
    
    return _gae
```

Sources: [ding/framework/middleware/functional/advantage_estimator.py:18-105]()

## Distributed Execution Support

The Task and Context Framework supports distributed execution through the `Parallel` class and task roles. This allows different parts of an RL workflow to run on separate processes or machines.

```mermaid
graph TD
    subgraph LearnerProcess["Process 1: task.add_role(LEARNER)"]
        LearnerTask["Task instance"]
        TrainerMW["trainer middleware"]
        ModelExMW["ModelExchanger middleware"]
        ParallelL["Parallel instance (router)"]
        
        LearnerTask -- "use()" --> TrainerMW
        LearnerTask -- "use()" --> ModelExMW
        LearnerTask -- "router.emit()" --> ParallelL
    end
    
    subgraph CollectorProcess["Process 2: task.add_role(COLLECTOR)"]
        CollectorTask["Task instance"]
        CollectorMW["StepCollector middleware"]
        ContextExMW["ContextExchanger middleware"]
        ParallelC["Parallel instance (router)"]
        
        CollectorTask -- "use()" --> CollectorMW
        CollectorTask -- "use()" --> ContextExMW
        CollectorTask -- "router.emit()" --> ParallelC
    end
    
    subgraph EvaluatorProcess["Process 3: task.add_role(EVALUATOR)"]
        EvaluatorTask["Task instance"]
        EvaluatorMW["interaction_evaluator middleware"]
        EvalContextExMW["ContextExchanger middleware"]
        ParallelE["Parallel instance (router)"]
        
        EvaluatorTask -- "use()" --> EvaluatorMW
        EvaluatorTask -- "use()" --> EvalContextExMW
        EvaluatorTask -- "router.emit()" --> ParallelE
    end
    
    ParallelC -- "Network communication" --> ParallelL
    ParallelL -- "Network communication" --> ParallelC
    ParallelL -- "Network communication" --> ParallelE
    ParallelE -- "Network communication" --> ParallelL
```

Sources: [ding/framework/parallel.py:23-412](), [ding/framework/task.py:56-63]()

The framework defines four roles that can be assigned to tasks:

```python
class Role(str, enum.Enum):
    LEARNER = "learner"
    COLLECTOR = "collector"
    EVALUATOR = "evaluator"
    FETCHER = 'fetcher'
```

To set up distributed execution:

1. Initialize the task with appropriate roles
2. Use `ContextExchanger` and `ModelExchanger` middlewares to synchronize state
3. Check role before executing role-specific middleware

Example from the PPO implementation:

```python
# Consider the case with multiple processes
if task.router.is_active:
    if task.router.node_id == 0:
        task.add_role(task.role.LEARNER)
    elif task.router.node_id == 1:
        task.add_role(task.role.EVALUATOR)
    else:
        task.add_role(task.role.COLLECTOR)

    # Sync context and model between workers
    task.use(ContextExchanger(skip_n_iter=1))
    task.use(ModelExchanger(model))

task.use(interaction_evaluator(cfg, policy.eval_mode, evaluator_env))
task.use(StepCollector(cfg, policy.collect_mode, collector_env))
task.use(gae_estimator(cfg, policy.collect_mode))
task.use(multistep_trainer(policy.learn_mode, log_freq=50))
```

Sources: [ding/example/ppo.py:54-73]()

The `task.has_role()` method is used within middlewares to determine if the current process should execute specific functionality:

```python
def trainer(cfg, policy, log_freq=100):
    if task.router.is_active and not task.has_role(task.role.LEARNER):
        return task.void()
    
    def _train(ctx):
        # Training logic here
        ...
    
    return _train
```

Sources: [ding/framework/middleware/functional/trainer.py:10-54]()

## Example Usage

Here's a complete example showing how to use the Task and Context Framework to implement a DQN algorithm:

```python
from ding.framework import task
from ding.framework.context import OnlineRLContext
from ding.framework.middleware import OffPolicyLearner, StepCollector, interaction_evaluator, data_pusher, eps_greedy_handler

# Create a context and start a task
with task.start(ctx=OnlineRLContext()):
    # Configure environment
    collector_env = BaseEnvManagerV2(
        env_fn=[lambda: DingEnvWrapper(gym.make("CartPole-v0")) for _ in range(cfg.env.collector_env_num)],
        cfg=cfg.env.manager
    )
    evaluator_env = BaseEnvManagerV2(
        env_fn=[lambda: DingEnvWrapper(gym.make("CartPole-v0")) for _ in range(cfg.env.evaluator_env_num)],
        cfg=cfg.env.manager
    )
    
    # Create model, buffer, and policy
    model = DQN(**cfg.policy.model)
    buffer_ = DequeBuffer(size=cfg.policy.other.replay_buffer.replay_buffer_size)
    policy = DQNPolicy(cfg.policy, model=model)
    
    # Register middlewares
    task.use(interaction_evaluator(cfg, policy.eval_mode, evaluator_env))
    task.use(eps_greedy_handler(cfg))
    task.use(StepCollector(cfg, policy.collect_mode, collector_env))
    task.use(data_pusher(cfg, buffer_))
    task.use(OffPolicyLearner(cfg, policy.learn_mode, buffer_))
    
    # Run the task
    task.run()
```

Sources: [ding/example/dqn.py:58-98]()

## Best Practices

When working with the Task and Context Framework, consider these best practices:

1. **Design focused middlewares**: Each middleware should have a clear, single responsibility
2. **Use `yield` strategically**: Place `yield` statements at points where you want to pause execution and allow other middlewares to process the intermediate data
3. **Manage context fields carefully**: Use `ctx.keep()` for properties that should persist across iterations
4. **Check roles in distributed execution**: Use `task.has_role()` to ensure middlewares only execute on appropriate processes
5. **Use appropriate context type**: Choose `OnlineRLContext` for interactive RL and `OfflineRLContext` for offline RL

## Execution Sequence Diagram

The following diagram illustrates the execution sequence of a typical reinforcement learning workflow using the Task and Context Framework:

```mermaid
sequenceDiagram
    participant Task as "task (Task class)"
    participant Collector as "StepCollector"
    participant GAE as "gae_estimator"
    participant Trainer as "trainer"
    participant Evaluator as "interaction_evaluator"
    
    Task->>Collector: "forward(collector, ctx)"
    Collector->>Task: "yield (after env.step())"
    Task->>GAE: "forward(gae, ctx)"
    GAE->>Task: "yield (after calculating advantages)"
    Task->>Trainer: "forward(trainer, ctx)"
    Trainer->>Task: "yield (after updating policy)"
    Task->>Evaluator: "forward(evaluator, ctx)"
    Evaluator->>Task: "yield (after evaluation)"
    
    Task->>Task: "sync() (wait for async tasks)"
    
    Task->>Evaluator: "backward() (complete execution)"
    Evaluator->>Task: "return"
    Task->>Trainer: "backward() (complete execution)"
    Trainer->>Task: "return"
    Task->>GAE: "backward() (complete execution)"
    GAE->>Task: "return"
    Task->>Collector: "backward() (complete execution)"
    Collector->>Task: "return"
    
    Task->>Task: "renew() (prepare for next iteration)"
```

Sources: [ding/framework/task.py:194-217](), [ding/framework/middleware/collector.py:44-68](), [ding/framework/middleware/functional/advantage_estimator.py:41-105](), [ding/framework/middleware/functional/trainer.py:22-54](), [ding/framework/middleware/functional/evaluator.py:231-327]()

This sequence diagram demonstrates how the Task orchestrates the execution of middlewares in a reinforcement learning workflow, with each middleware performing a specific part of the algorithm and passing data through the shared context.

---

# Page: Middleware System

# Middleware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/entry/tests/test_serial_entry_preference_based_irl_onpolicy.py](ding/entry/tests/test_serial_entry_preference_based_irl_onpolicy.py)
- [ding/example/dqn.py](ding/example/dqn.py)
- [ding/example/dqn_new_env.py](ding/example/dqn_new_env.py)
- [ding/example/dqn_nstep.py](ding/example/dqn_nstep.py)
- [ding/example/ppo.py](ding/example/ppo.py)
- [ding/example/ppo_with_complex_obs.py](ding/example/ppo_with_complex_obs.py)
- [ding/framework/__init__.py](ding/framework/__init__.py)
- [ding/framework/context.py](ding/framework/context.py)
- [ding/framework/middleware/collector.py](ding/framework/middleware/collector.py)
- [ding/framework/middleware/functional/advantage_estimator.py](ding/framework/middleware/functional/advantage_estimator.py)
- [ding/framework/middleware/functional/collector.py](ding/framework/middleware/functional/collector.py)
- [ding/framework/middleware/functional/ctx_helper.py](ding/framework/middleware/functional/ctx_helper.py)
- [ding/framework/middleware/functional/evaluator.py](ding/framework/middleware/functional/evaluator.py)
- [ding/framework/middleware/functional/trainer.py](ding/framework/middleware/functional/trainer.py)
- [ding/framework/middleware/tests/mock_for_test.py](ding/framework/middleware/tests/mock_for_test.py)
- [ding/framework/middleware/tests/test_collector.py](ding/framework/middleware/tests/test_collector.py)
- [ding/framework/middleware/tests/test_evaluator.py](ding/framework/middleware/tests/test_evaluator.py)
- [ding/framework/parallel.py](ding/framework/parallel.py)
- [ding/framework/task.py](ding/framework/task.py)
- [ding/framework/tests/context_fake_data.py](ding/framework/tests/context_fake_data.py)
- [ding/framework/tests/test_context.py](ding/framework/tests/test_context.py)
- [ding/framework/tests/test_parallel.py](ding/framework/tests/test_parallel.py)
- [ding/framework/tests/test_task.py](ding/framework/tests/test_task.py)
- [ding/framework/tests/test_wrapper.py](ding/framework/tests/test_wrapper.py)
- [ding/policy/ppof.py](ding/policy/ppof.py)
- [ding/utils/default_helper.py](ding/utils/default_helper.py)
- [ding/utils/dict_helper.py](ding/utils/dict_helper.py)
- [ding/utils/log_helper.py](ding/utils/log_helper.py)
- [ding/utils/log_writer_helper.py](ding/utils/log_writer_helper.py)
- [ding/utils/tests/test_log_helper.py](ding/utils/tests/test_log_helper.py)
- [ding/utils/tests/test_log_writer_helper.py](ding/utils/tests/test_log_writer_helper.py)

</details>



The Middleware System in DI-engine is a flexible and extensible framework for building reinforcement learning algorithms through composable, reusable components. This document describes the architecture, components, and usage patterns of the middleware system, which serves as the execution backbone for implementing various RL algorithms like DQN, PPO, and others.

## Core Concepts

The middleware system is built around three fundamental concepts:

1. **Task**: The central orchestrator that manages the execution flow
2. **Context**: The shared data container that passes information between middlewares
3. **Middleware**: The functional components that implement specific operations in the RL pipeline

### Relationship Diagram

```mermaid
graph TD
    subgraph "Middleware System Architecture"
        Task["Task"]
        Context["Context"]
        MW1["Middleware 1"]
        MW2["Middleware 2"]
        MW3["Middleware 3"]
        
        Task -- "manages execution" --> MW1
        Task -- "manages execution" --> MW2
        Task -- "manages execution" --> MW3
        
        MW1 -- "reads/updates" --> Context
        MW2 -- "reads/updates" --> Context
        MW3 -- "reads/updates" --> Context
        
        Task -- "initializes" --> Context
    end
```

Sources:
- [ding/framework/task.py](ding/framework/task.py)
- [ding/framework/context.py](ding/framework/context.py)

## Task System

The `Task` class is the central orchestrator of the middleware system. It manages middleware registration, execution order, and controls the execution flow.

```mermaid
classDiagram
    class Task {
        +List[Callable] _middleware
        +List[Callable] _wrappers
        +Context ctx
        +Dict _backward_stack
        +Set _roles
        +bool async_mode
        +start(async_mode, ctx, labels)
        +use(fn, lock)
        +use_wrapper(fn)
        +forward(fn, ctx)
        +backward(backward_stack)
        +run(max_step)
        +renew()
        +parallel(*fns)
        +serial(*fns)
    }
    
    class Role {
        <<enumeration>>
        LEARNER
        COLLECTOR
        EVALUATOR
        FETCHER
    }
    
    Task -- Role
```

The task system provides the following key functionalities:

- **Middleware Registration**: `use()` method to register middlewares
- **Execution Flow Control**: `forward()` and `backward()` methods to control execution
- **Role-Based Execution**: Support for assigning roles to tasks for distributed processing
- **Synchronous/Asynchronous Execution**: Support for both execution modes
- **Parallel/Serial Composition**: Methods to combine middlewares in parallel or serial execution

Sources:
- [ding/framework/task.py:69-553](ding/framework/task.py:69-553)

## Context System

The context is a data container passed between middlewares. It maintains state during a single iteration and can selectively preserve attributes across iterations.

```mermaid
classDiagram
    class Context {
        +Set _kept_keys
        +int total_step
        +renew()
        +keep(*keys)
        +has_attr(key)
    }
    
    class OnlineRLContext {
        +int env_step
        +int env_episode
        +int train_iter
        +any train_data
        +any train_output
        +any obs
        +any action
        +Dict inference_output
        +List trajectories
        +List episodes
        +float eval_value
    }
    
    class OfflineRLContext {
        +int trained_env_step
        +int train_epoch
        +int train_iter
        +any train_data
        +any train_output
        +float eval_value
    }
    
    Context <|-- OnlineRLContext
    Context <|-- OfflineRLContext
```

DI-engine provides two specialized context types:

1. **OnlineRLContext**: For online reinforcement learning algorithms
2. **OfflineRLContext**: For offline reinforcement learning algorithms

Each iteration, the context is renewed with `renew()`, carrying over only attributes marked with `keep()`.

Sources:
- [ding/framework/context.py:8-105](ding/framework/context.py:8-105)

## Middleware Architecture

Middlewares are the functional building blocks of RL pipelines. Each middleware performs a specific operation on the context.

```mermaid
flowchart TB
    subgraph "Middleware Execution Flow"
        direction TB
        Start[Start Pipeline]
        Task[Task Run]
        ForwardPass[Execute Forward Pass]
        Yield{Middleware Yields?}
        BackwardPass[Add to Backward Stack]
        NextMW[Next Middleware]
        BWExec[Execute Backward Stack]
        Renew[Renew Context]
        End[End Pipeline]
        
        Start --> Task
        Task --> ForwardPass
        ForwardPass --> Yield
        Yield -- "Yes" --> BackwardPass --> NextMW
        Yield -- "No" --> NextMW
        NextMW -- "More Middlewares" --> ForwardPass
        NextMW -- "No More Middlewares" --> BWExec
        BWExec --> Renew
        Renew -- "More Iterations" --> ForwardPass
        Renew -- "No More Iterations" --> End
    end
```

The middleware architecture follows these execution principles:

1. **Forward Execution**: Middlewares are executed in the order they are registered
2. **Generator-Based Flow Control**: Middlewares can yield to pause execution
3. **Backward Execution**: After a complete forward pass, yielded middlewares are resumed
4. **Context Renewal**: At the end of each iteration, the context is renewed

Sources:
- [ding/framework/task.py:194-217](ding/framework/task.py:194-217)
- [ding/framework/task.py:260-303](ding/framework/task.py:260-303)

## Functional Middlewares

DI-engine provides several predefined middlewares for common RL operations:

### Collector Middlewares

Collector middlewares collect experiences from environments:

```mermaid
flowchart LR
    subgraph "Collector System"
        direction LR
        StepCollector["StepCollector"]
        EpisodeCollector["EpisodeCollector"]
        
        subgraph "Components"
            Inferencer["inferencer()"]
            Rolloutor["rolloutor()"]
            TransitionList["TransitionList"]
        end
        
        StepCollector --> Inferencer
        StepCollector --> Rolloutor
        StepCollector --> TransitionList
        
        EpisodeCollector --> Inferencer
        EpisodeCollector --> Rolloutor
        EpisodeCollector --> TransitionList
    end
```

- **inferencer**: Performs model inference to get actions
- **rolloutor**: Steps through the environment and collects transitions
- **TransitionList**: Stores collected transitions

Sources:
- [ding/framework/middleware/functional/collector.py:15-215](ding/framework/middleware/functional/collector.py:15-215)
- [ding/framework/middleware/collector.py:14-194](ding/framework/middleware/collector.py:14-194)

### Advantage Estimator Middlewares

Advantage estimator middlewares calculate advantage values for policy gradient methods:

```mermaid
flowchart LR
    subgraph "Advantage Estimation"
        gae_estimator["gae_estimator()"]
        ppof_adv_estimator["ppof_adv_estimator()"]
        montecarlo_return_estimator["montecarlo_return_estimator()"]
    end
```

- **gae_estimator**: Calculates Generalized Advantage Estimation
- **ppof_adv_estimator**: Advantage estimation for PPO-F algorithm
- **montecarlo_return_estimator**: Monte Carlo return estimation

Sources:
- [ding/framework/middleware/functional/advantage_estimator.py:18-157](ding/framework/middleware/functional/advantage_estimator.py:18-157)

### Trainer Middlewares

Trainer middlewares perform model updates:

```mermaid
flowchart LR
    subgraph "Trainer System"
        trainer["trainer()"]
        multistep_trainer["multistep_trainer()"]
    end
```

- **trainer**: Single-step policy training
- **multistep_trainer**: Multi-step policy training

Sources:
- [ding/framework/middleware/functional/trainer.py:10-106](ding/framework/middleware/functional/trainer.py:10-106)

### Evaluator Middlewares

Evaluator middlewares assess agent performance:

```mermaid
flowchart LR
    subgraph "Evaluator System"
        interaction_evaluator["interaction_evaluator()"]
        metric_evaluator["metric_evaluator()"]
        VectorEvalMonitor["VectorEvalMonitor"]
    end
```

- **interaction_evaluator**: Evaluates policy by interaction with environment
- **metric_evaluator**: Evaluates policy using predefined metrics
- **VectorEvalMonitor**: Monitors evaluation progress and collects statistics

Sources:
- [ding/framework/middleware/functional/evaluator.py:41-457](ding/framework/middleware/functional/evaluator.py:41-457)

## Parallel Execution

The middleware system integrates with the `Parallel` class to support distributed execution across multiple processes or machines.

```mermaid
flowchart TB
    subgraph "Distributed Middleware Architecture"
        direction TB
        
        subgraph "Node 1: Learner"
            Task1["Task"]
            OnlineRLContext1["OnlineRLContext"]
            Trainer["multistep_trainer()"]
            ModelEx1["ModelExchanger"]
            CtxEx1["ContextExchanger"]
        end
        
        subgraph "Node 2: Evaluator"
            Task2["Task"]
            OnlineRLContext2["OnlineRLContext"]
            Evaluator["interaction_evaluator()"]
            ModelEx2["ModelExchanger"]
            CtxEx2["ContextExchanger"]
        end
        
        subgraph "Node 3: Collector"
            Task3["Task"]
            OnlineRLContext3["OnlineRLContext"]
            Collector["StepCollector"]
            ModelEx3["ModelExchanger"]
            CtxEx3["ContextExchanger"]
        end
        
        subgraph "Parallel Communication"
            Parallel["Parallel"]
            Router["Router"]
            EventLoop["EventLoop"]
        end
        
        Task1 -- "uses" --> Parallel
        Task2 -- "uses" --> Parallel
        Task3 -- "uses" --> Parallel
        
        Parallel -- "emits events" --> Router
        Router -- "routes messages" --> EventLoop
        
        CtxEx1 <-- "syncs context" --> CtxEx2
        CtxEx1 <-- "syncs context" --> CtxEx3
        CtxEx2 <-- "syncs context" --> CtxEx3
        
        ModelEx1 <-- "syncs model" --> ModelEx2
        ModelEx1 <-- "syncs model" --> ModelEx3
        ModelEx2 <-- "syncs model" --> ModelEx3
    end
```

Key components for parallel execution:

- **Parallel Class**: Manages communication between distributed tasks
- **Router**: Routes messages between nodes
- **ContextExchanger**: Synchronizes context between nodes
- **ModelExchanger**: Synchronizes model parameters between nodes
- **Role Assignment**: Nodes can have specific roles (LEARNER, COLLECTOR, EVALUATOR)

Sources:
- [ding/framework/parallel.py:23-412](ding/framework/parallel.py:23-412)
- [ding/example/ppo.py:54-66](ding/example/ppo.py:54-66)
- [ding/example/dqn.py:75-87](ding/example/dqn.py:75-87)

## Reinforcement Learning Workflow

The middleware system enables the implementation of complete RL workflows. Here's a typical workflow for a policy gradient algorithm like PPO:

```mermaid
flowchart TB
    subgraph "PPO Algorithm Workflow"
        direction TB
        Start[Start Training]
        Collect[Collect Experiences]
        Advantage[Calculate Advantages]
        Train[Train Model]
        Evaluate[Evaluate Model]
        Checkpoint[Save Checkpoint]
        Log[Log Metrics]
        Stop{Stop?}
        End[End Training]
        
        Start --> Collect
        Collect --> Advantage
        Advantage --> Train
        Train --> Evaluate
        Evaluate --> Checkpoint
        Checkpoint --> Log
        Log --> Stop
        Stop -- "Yes" --> End
        Stop -- "No" --> Collect
    end
    
    subgraph "Middleware Components"
        direction TB
        StepCollector["StepCollector"]
        GAE["gae_estimator()"]
        Trainer["multistep_trainer()"]
        Evaluator["interaction_evaluator()"]
        CkptSaver["CkptSaver"]
        Logger["online_logger()"]
    end
    
    Collect --- StepCollector
    Advantage --- GAE
    Train --- Trainer
    Evaluate --- Evaluator
    Checkpoint --- CkptSaver
    Log --- Logger
```

Sources:
- [ding/example/ppo.py:68-74](ding/example/ppo.py:68-74)

## Building a Custom Middleware

Custom middlewares can be created as functions that take a context object and perform operations on it:

```python
def custom_middleware(param1, param2):
    """
    Create a custom middleware function.
    
    Args:
        param1: First parameter
        param2: Second parameter
        
    Returns:
        A middleware function
    """
    def _middleware(ctx):
        # Read data from context
        data = ctx.some_data
        
        # Process data
        result = process_data(data, param1, param2)
        
        # Update context
        ctx.some_result = result
        
        # For generator-based middleware:
        # yield to pause execution
        # yield
        # code after yield runs during backward phase
        
    return _middleware
```

To use a custom middleware:

```python
with task.start(ctx=SomeContext()):
    # Other middleware registrations...
    task.use(custom_middleware(param1_value, param2_value))
    # Run the task
    task.run()
```

## Table of Middleware Types

| Middleware Type | Purpose | Examples |
|----------------|---------|----------|
| **Collector** | Collect experiences from environments | `StepCollector`, `EpisodeCollector` |
| **Advantage Estimator** | Calculate advantage values | `gae_estimator`, `montecarlo_return_estimator` |
| **Trainer** | Update model parameters | `trainer`, `multistep_trainer` |
| **Evaluator** | Assess agent performance | `interaction_evaluator`, `metric_evaluator` |
| **Utility** | Support operations | `eps_greedy_handler`, `CkptSaver`, `online_logger` |
| **Exchanger** | Sync data between nodes | `ContextExchanger`, `ModelExchanger` |

## Example Usage

Here's a minimal example of using the middleware system to implement a PPO algorithm:

```python
# Initialize task with context
with task.start(async_mode=False, ctx=OnlineRLContext()):
    # Create environments
    collector_env = BaseEnvManagerV2(...)
    evaluator_env = BaseEnvManagerV2(...)
    
    # Create model and policy
    model = VAC(...)
    policy = PPOPolicy(cfg.policy, model=model)
    
    # Register middlewares
    task.use(interaction_evaluator(cfg, policy.eval_mode, evaluator_env))
    task.use(StepCollector(cfg, policy.collect_mode, collector_env))
    task.use(gae_estimator(cfg, policy.collect_mode))
    task.use(multistep_trainer(policy.learn_mode))
    task.use(CkptSaver(policy, cfg.exp_name))
    task.use(online_logger())
    
    # Run the task
    task.run()
```

Sources:
- [ding/example/ppo.py:34-74](ding/example/ppo.py:34-74)

## Conclusion

The Middleware System in DI-engine provides a flexible and extensible framework for building reinforcement learning algorithms. By composing middlewares, you can implement complex algorithms with reusable components, execute them in parallel across multiple processes, and customize behavior as needed.

The system's modular design allows for rapid prototyping of new algorithms while maintaining performance and scalability. For more information on specific components that can be used within this middleware framework, refer to the [Environment System](#3), [Policy System](#4), and [Model System](#5) documents.

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/bonus/config.py](ding/bonus/config.py)
- [ding/bonus/ppof.py](ding/bonus/ppof.py)
- [ding/data/level_replay/level_sampler.py](ding/data/level_replay/level_sampler.py)
- [ding/envs/env/default_wrapper.py](ding/envs/env/default_wrapper.py)
- [ding/envs/env/ding_env_wrapper.py](ding/envs/env/ding_env_wrapper.py)
- [ding/envs/env/tests/test_ding_env_wrapper.py](ding/envs/env/tests/test_ding_env_wrapper.py)
- [ding/envs/env_manager/base_env_manager.py](ding/envs/env_manager/base_env_manager.py)
- [ding/envs/env_manager/gym_vector_env_manager.py](ding/envs/env_manager/gym_vector_env_manager.py)
- [ding/envs/env_manager/subprocess_env_manager.py](ding/envs/env_manager/subprocess_env_manager.py)
- [ding/envs/env_manager/tests/conftest.py](ding/envs/env_manager/tests/conftest.py)
- [ding/envs/env_manager/tests/test_base_env_manager.py](ding/envs/env_manager/tests/test_base_env_manager.py)
- [ding/envs/env_manager/tests/test_env_supervisor.py](ding/envs/env_manager/tests/test_env_supervisor.py)
- [ding/envs/env_manager/tests/test_gym_vector_env_manager.py](ding/envs/env_manager/tests/test_gym_vector_env_manager.py)
- [ding/envs/env_manager/tests/test_subprocess_env_manager.py](ding/envs/env_manager/tests/test_subprocess_env_manager.py)
- [ding/envs/env_wrappers/env_wrappers.py](ding/envs/env_wrappers/env_wrappers.py)
- [ding/example/dqn_nstep_gymnasium.py](ding/example/dqn_nstep_gymnasium.py)
- [ding/framework/middleware/functional/__init__.py](ding/framework/middleware/functional/__init__.py)
- [ding/framework/middleware/functional/logger.py](ding/framework/middleware/functional/logger.py)
- [ding/framework/middleware/tests/test_logger.py](ding/framework/middleware/tests/test_logger.py)
- [ding/model/template/hpt.py](ding/model/template/hpt.py)
- [ding/model/template/tests/test_hpt.py](ding/model/template/tests/test_hpt.py)
- [ding/torch_utils/loss/tests/test_contrastive_loss.py](ding/torch_utils/loss/tests/test_contrastive_loss.py)
- [ding/torch_utils/optimizer_helper.py](ding/torch_utils/optimizer_helper.py)
- [ding/torch_utils/tests/test_optimizer.py](ding/torch_utils/tests/test_optimizer.py)
- [ding/worker/collector/tests/speed_test/fake_env.py](ding/worker/collector/tests/speed_test/fake_env.py)
- [ding/worker/collector/tests/test_marine_parallel_collector.py](ding/worker/collector/tests/test_marine_parallel_collector.py)

</details>



The Environment System in DI-engine is responsible for managing and interfacing with reinforcement learning environments. It provides a standardized way to interact with various environments, handle environment parallelization, and implement custom wrappers to modify environment behavior.

This page covers the core architecture and components of the environment system, explaining how environments are wrapped, managed, and used in reinforcement learning training pipelines. For information about configuring environments, see [Configuration System](#2.1), and for details on how environments integrate with the training pipeline, see [Pipeline System](#6).

## Architecture Overview

```mermaid
classDiagram
    direction TB
    class BaseEnv {
        <<Interface>>
        +reset()
        +step(action)
        +close()
        +seed(seed)
        +observation_space
        +action_space
        +reward_space
    }
    
    class DingEnvWrapper {
        -_env
        -_cfg
        +reset()
        +step(action)
        +close()
        +seed(seed, dynamic_seed)
        +random_action()
        +create_collector_env_cfg()
        +create_evaluator_env_cfg()
        +enable_save_replay(replay_path)
    }
    
    class BaseEnvManager {
        -_env_states
        -_env_seed
        +reset(reset_param)
        +step(actions)
        +seed(seed, dynamic_seed)
        +launch(reset_param)
        +close()
        +ready_obs
        +ready_obs_id
        +enable_save_replay(replay_path)
    }
    
    class AsyncSubprocessEnvManager {
        -_env_fn
        -_shared_memory
        -_conn
        -_pipe_parents
        -_pipe_children
        +reset(reset_param)
        +step(actions)
        +~worker_fn_robust()
        +~wait()
    }
    
    class SyncSubprocessEnvManager {
        +step(actions)
    }
    
    BaseEnvManager <|-- AsyncSubprocessEnvManager
    AsyncSubprocessEnvManager <|-- SyncSubprocessEnvManager
    
    DingEnvWrapper --> BaseEnv : implements
    
    BaseEnvManager o-- DingEnvWrapper : manages
```

The Environment System consists of three main components:

1. **Environment Interface (BaseEnv)**: The base interface that all environments must implement
2. **Environment Wrapper (DingEnvWrapper)**: A wrapper that standardizes environment interfaces
3. **Environment Managers**: Components that manage multiple environments for parallel execution

Sources: [ding/envs/env_manager/base_env_manager.py:19-91](), [ding/envs/env/ding_env_wrapper.py:17-24](), [ding/envs/env_manager/subprocess_env_manager.py:34-42]()

## Environment States

```mermaid
stateDiagram-v2
    direction LR
    [*] --> VOID: Initial state
    VOID --> INIT: Create
    INIT --> RESET: launch/reset
    RESET --> RUN: Environment ready
    RUN --> DONE: Episode limit reached
    RUN --> NEED_RESET: Episode done (auto_reset=False)
    RUN --> RESET: Episode done (auto_reset=True)
    NEED_RESET --> RESET: Manual reset
    RUN --> ERROR: Exception occurred
    ERROR --> RESET: Retry (retry_type='reset')
    ERROR --> INIT: Retry (retry_type='renew')
    DONE --> [*]
```

Environments in DI-engine are managed through a state machine that tracks the status of each environment. The possible states are:

- **VOID**: Initial state, environment resources not allocated
- **INIT**: Environment initialized but not reset
- **RESET**: Environment currently resetting
- **RUN**: Environment active and ready for interaction
- **DONE**: Environment completed all episodes
- **ERROR**: Error occurred in the environment
- **NEED_RESET**: Environment needs a manual reset

Sources: [ding/envs/env_manager/base_env_manager.py:20-27]()

## Environment Interface

### BaseEnv

`BaseEnv` is the core interface that all environments must implement. It defines methods for interaction with reinforcement learning algorithms:

```python
class BaseEnv:
    def reset(self) -> Any:
        """Reset the environment and return the initial observation"""
        pass

    def step(self, action: Any) -> BaseEnvTimestep:
        """Take an action and return (observation, reward, done, info)"""
        pass

    def close(self) -> None:
        """Close the environment and release resources"""
        pass

    def seed(self, seed: int, dynamic_seed: bool = True) -> None:
        """Set the random seed for the environment"""
        pass

    @property
    def observation_space(self) -> gym.spaces.Space:
        """Return the observation space of the environment"""
        pass

    @property
    def action_space(self) -> gym.spaces.Space:
        """Return the action space of the environment"""
        pass

    @property
    def reward_space(self) -> gym.spaces.Space:
        """Return the reward space of the environment"""
        pass
```

`BaseEnvTimestep` is a namedtuple that contains the result of a step in the environment:
- `obs`: The observation after taking the action
- `reward`: The reward received from the action
- `done`: Whether the episode is done
- `info`: Additional information provided by the environment

Sources: [ding/envs/env/ding_env_wrapper.py:17-24]()

### DingEnvWrapper

`DingEnvWrapper` is a concrete implementation of `BaseEnv` that wraps both gym and gymnasium environments to provide a consistent interface. It handles various environment-specific details and provides additional functionality:

```python
class DingEnvWrapper(BaseEnv):
    def __init__(
        self,
        env: Union[gym.Env, gymnasium.Env] = None,
        cfg: dict = None,
        seed_api: bool = True,
        caller: str = 'collector',
        is_gymnasium: bool = False
    ) -> None:
        """Initialize the DingEnvWrapper"""
        
    def reset(self) -> np.ndarray:
        """Reset the environment and return the initial observation"""
        
    def step(self, action: Union[np.int64, np.ndarray]) -> BaseEnvTimestep:
        """Take an action and return the timestep"""
        
    def random_action(self) -> np.ndarray:
        """Return a random action from the action space"""
        
    def enable_save_replay(self, replay_path: Optional[str] = None) -> None:
        """Enable saving replay videos"""
        
    def clone(self, caller: str = 'collector') -> BaseEnv:
        """Clone the environment with the same settings"""
```

Key features of `DingEnvWrapper`:
- Supports both gym and gymnasium environments
- Handles action scaling and reward clipping
- Manages environment wrappers for preprocessing observations or modifying environment behavior
- Creates separate environment configurations for collectors and evaluators
- Supports saving replay videos for visualization

Sources: [ding/envs/env/ding_env_wrapper.py:26-370]()

## Environment Managers

Environment managers in DI-engine handle multiple environments for parallel execution, which is essential for efficient data collection in reinforcement learning.

### BaseEnvManager

`BaseEnvManager` is an abstract class that defines the interface for environment managers. It handles environment creation, reset, step, seed, and close operations for multiple environments.

```python
class BaseEnvManager:
    def __init__(self, env_fn: List[Callable], cfg: EasyDict = EasyDict({})) -> None:
        """Initialize the environment manager"""
        
    def reset(self, reset_param: Optional[Dict] = None) -> None:
        """Reset the environments"""
        
    def step(self, actions: Dict[int, Any]) -> Dict[int, BaseEnvTimestep]:
        """Take actions in the environments"""
        
    def seed(self, seed: Union[Dict[int, int], List[int], int], dynamic_seed: bool = None) -> None:
        """Set seeds for the environments"""
        
    def close(self) -> None:
        """Close the environments"""
        
    @property
    def ready_obs(self) -> Dict[int, Any]:
        """Get the next ready observations"""
        
    @property
    def ready_obs_id(self) -> List[int]:
        """Get the ids of environments with ready observations"""
```

Key features of `BaseEnvManager`:
- Manages multiple environments with unique IDs
- Tracks environment states
- Handles environment resets and seeds
- Provides access to ready observations for action selection
- Supports automatic environment reset when episodes are done

Sources: [ding/envs/env_manager/base_env_manager.py:63-564]()

### AsyncSubprocessEnvManager

`AsyncSubprocessEnvManager` runs environments in separate subprocesses for true parallel execution. It communicates with environment processes through pipes and can use shared memory for efficient data transfer.

```python
class AsyncSubprocessEnvManager(BaseEnvManager):
    def __init__(self, env_fn: List[Callable], cfg: EasyDict = EasyDict({})) -> None:
        """Initialize the AsyncSubprocessEnvManager"""
        
    def reset(self, reset_param: Optional[Dict] = None) -> None:
        """Reset the environments"""
        
    def step(self, actions: Dict[int, Any]) -> Dict[int, BaseEnvTimestep]:
        """Take actions in the environments asynchronously"""
        
    @staticmethod
    def worker_fn_robust(parent, child, env_fn_wrapper, obs_buffer, method_name_list, 
                         reset_timeout=None, step_timeout=None, reset_inplace=False) -> None:
        """Worker function for each environment subprocess"""
```

Key features of `AsyncSubprocessEnvManager`:
- Runs environments in separate subprocesses for true parallelism
- Uses pipes for communication between main process and subprocesses
- Can use shared memory for efficient observation transfer
- Supports environment timeouts to handle hanging environments
- Provides robust error handling and environment recovery

Sources: [ding/envs/env_manager/subprocess_env_manager.py:34-651]()

### SyncSubprocessEnvManager

`SyncSubprocessEnvManager` is a synchronous version of the subprocess environment manager. It also runs environments in separate processes but steps through them synchronously.

```python
class SyncSubprocessEnvManager(AsyncSubprocessEnvManager):
    def step(self, actions: Dict[int, Any]) -> Dict[int, BaseEnvTimestep]:
        """Take actions in the environments synchronously"""
```

The main difference between `AsyncSubprocessEnvManager` and `SyncSubprocessEnvManager` is in the `step` method:
- `AsyncSubprocessEnvManager` allows collecting data from ready environments without waiting for all environments
- `SyncSubprocessEnvManager` steps through all environments in lockstep

Sources: [ding/envs/env_manager/subprocess_env_manager.py:677-776]()

## Environment Wrappers

DI-engine includes a variety of environment wrappers that modify environment behavior for different purposes. These wrappers can be composed to create complex preprocessing pipelines.

### Common Environment Wrappers

```mermaid
graph TD
    subgraph "Observation Wrappers"
        WarpFrame["WarpFrameWrapper<br>Resizes observations"]
        ScaledFloat["ScaledFloatFrameWrapper<br>Normalizes to [0,1]"]
        ObsTranspose["ObsTransposeWrapper<br>Rearranges dimensions"]
        ObsNorm["ObsNormWrapper<br>Normalizes observations"]
        FrameStack["FrameStackWrapper<br>Stacks recent frames"]
    end

    subgraph "Action Wrappers"
        ActionRepeat["ActionRepeatWrapper<br>Repeats actions"]
        GymHybridDict["GymHybridDictActionWrapper<br>Converts action spaces"]
    end

    subgraph "Reward Wrappers"
        ClipReward["ClipRewardWrapper<br>Clips rewards to {-1,0,1}"]
        DelayReward["DelayRewardWrapper<br>Delays reward return"]
        RewardNorm["RewardNormWrapper<br>Normalizes rewards"]
    end

    subgraph "Episode Wrappers"
        EpisodicLife["EpisodicLifeWrapper<br>Life = episode"]
        FireReset["FireResetWrapper<br>Fire on reset"]
        MaxAndSkip["MaxAndSkipWrapper<br>Frame skipping"]
        NoopReset["NoopResetWrapper<br>Random noop on reset"]
        EvalEpisodeReturn["EvalEpisodeReturnWrapper<br>Tracks episode return"]
    end

    Environment --> WarpFrame
    WarpFrame --> ScaledFloat
    ScaledFloat --> ObsTranspose
    ObsTranspose --> FrameStack
    FrameStack --> ActionRepeat
    ActionRepeat --> ClipReward
    ClipReward --> EpisodicLife
    EpisodicLife --> NoopReset
    NoopReset --> FireReset
    FireReset --> EvalEpisodeReturn
```

Common environment wrappers in DI-engine include:

1. **Observation processing wrappers**:
   - `WarpFrameWrapper`: Resizes frames to a standard size (usually 84x84)
   - `ScaledFloatFrameWrapper`: Normalizes observations to [0,1]
   - `FrameStackWrapper`: Stacks multiple frames as a single observation
   - `ObsTransposeWrapper`: Transposes observation dimensions

2. **Reward processing wrappers**:
   - `ClipRewardWrapper`: Clips rewards to {-1, 0, +1}
   - `DelayRewardWrapper`: Accumulates rewards and returns them at intervals

3. **Episode management wrappers**:
   - `MaxAndSkipWrapper`: Skips frames for faster execution
   - `NoopResetWrapper`: Executes random no-ops on reset
   - `EpisodicLifeWrapper`: Treats loss of life as end of episode
   - `FireResetWrapper`: Executes 'fire' action on reset
   - `EvalEpisodeReturnWrapper`: Evaluates the episode return

4. **Compatibility wrappers**:
   - `GymToGymnasiumWrapper`: Adapts Gym environments to Gymnasium interface

Sources: [ding/envs/env_wrappers/env_wrappers.py:44-423](), [ding/envs/env/default_wrapper.py:7-47]()

### Default Wrapper Configurations

DI-engine provides default wrapper configurations for common environment types:

1. **Atari environments**:
   - NoopReset → MaxAndSkip → EpisodicLife → FireReset → WarpFrame → ScaledFloat → ClipReward → FrameStack

2. **Mujoco environments**:
   - EvalEpisodeReturn

3. **Gymnasium environments**:
   - GymToGymnasium

These default configurations can be accessed through the `get_default_wrappers` function:

```python
wrappers = get_default_wrappers(env_wrapper_name='atari_default', env_id='PongNoFrameskip-v4', caller='collector')
```

Sources: [ding/envs/env/default_wrapper.py:8-43]()

## Usage Examples

### Creating and Using Environments

```python
# Create a basic environment
env = DingEnvWrapper(gym.make('CartPole-v0'))

# Create an environment with custom wrappers
env_cfg = {
    'env_id': 'PongNoFrameskip-v4',
    'env_wrapper': 'atari_default',
}
env = DingEnvWrapper(cfg=env_cfg)

# Basic interaction with an environment
obs = env.reset()
while True:
    action = env.random_action()  # Replace with your policy's action
    timestep = env.step(action)
    obs, reward, done, info = timestep
    if done:
        break
env.close()
```

### Using Environment Managers for Parallel Execution

```python
# Create environment functions
env_fn = [lambda: DingEnvWrapper(gym.make('CartPole-v0')) for _ in range(4)]

# Create an environment manager
env_manager = AsyncSubprocessEnvManager(
    env_fn=env_fn,
    cfg={'episode_num': 10, 'auto_reset': True}
)

# Launch the environment manager
env_manager.launch()

# Interact with environments
while not env_manager.done:
    # Get observations from ready environments
    obs_dict = env_manager.ready_obs
    
    # Generate actions for ready environments (replace with your policy's actions)
    action_dict = {env_id: env_manager.random_action() for env_id in obs_dict.keys()}
    
    # Step the environments with actions
    timesteps = env_manager.step(action_dict)
    
    # Process the results
    for env_id, timestep in timesteps.items():
        obs, reward, done, info = timestep
        # Process the data...

# Close the environment manager
env_manager.close()
```

Sources: [ding/bonus/ppof.py:239-266](), [ding/example/dqn_nstep_gymnasium.py:21-29]()

## Integration with Training Pipeline

The Environment System integrates with the Training Pipeline through environment managers and specialized middleware components. The typical workflow is:

1. Create an environment wrapper (`DingEnvWrapper`) for the target environment
2. Create environment manager(s) for collector and evaluator
3. Use middleware components like `StepCollector` and `interaction_evaluator` to interact with the environments
4. Process the collected data through the policy and update the model

```mermaid
sequenceDiagram
    participant Policy
    participant EnvManager
    participant Middleware
    participant Buffer
    
    Note over EnvManager: Initialize environments
    EnvManager->>EnvManager: launch()
    
    loop Training Loop
        Middleware->>EnvManager: Get ready_obs
        EnvManager-->>Middleware: Observations
        Middleware->>Policy: Forward observations
        Policy-->>Middleware: Actions
        Middleware->>EnvManager: step(actions)
        EnvManager-->>Middleware: Timesteps (obs, reward, done, info)
        Middleware->>Buffer: Push experience
        
        alt Evaluation
            Middleware->>EnvManager: reset()
            EnvManager-->>Middleware: Initial observations
        end
    end
    
    EnvManager->>EnvManager: close()
```

Sources: [ding/bonus/ppof.py:240-266](), [ding/framework/middleware/functional/__init__.py:3-15]()

## Best Practices

1. **Environment Selection**: Choose the appropriate environment for your task, ensuring it has the right observation and action spaces.

2. **Environment Wrappers**: Use environment wrappers to preprocess observations, modify rewards, or change episode termination conditions. Combine multiple wrappers to create a custom preprocessing pipeline.

3. **Environment Managers**: Use `AsyncSubprocessEnvManager` for efficient data collection with true parallelism. Use `SyncSubprocessEnvManager` when synchronization between environments is important.

4. **Reproducibility**: Set seeds for environments to ensure reproducible results using the `seed` method.

5. **Resource Management**: Always close environments and environment managers when they are no longer needed to free up resources.

6. **Visualization**: Use `enable_save_replay` to save videos of environment interactions for visualization and debugging.

## Advanced Features

### Shared Memory for Efficient Observation Transfer

The subprocess environment managers support using shared memory for efficient observation transfer between processes, which can significantly improve performance for environments with large observations (like images).

```python
env_manager = AsyncSubprocessEnvManager(
    env_fn=env_fn,
    cfg={'shared_memory': True, 'copy_on_get': True}
)
```

Sources: [ding/envs/env_manager/subprocess_env_manager.py:106-122]()

### Error Handling and Recovery

The environment managers include robust error handling and recovery mechanisms, including:
- Timeout handling for environment steps and resets
- Error recovery through environment reset or recreation
- Detection of abnormal timesteps

```python
env_manager = AsyncSubprocessEnvManager(
    env_fn=env_fn,
    cfg={
        'max_retry': 3,           # Maximum retry attempts
        'retry_type': 'reset',    # 'reset' or 'renew'
        'step_timeout': 10,       # Timeout for step operations (seconds)
        'reset_timeout': 10,      # Timeout for reset operations (seconds)
    }
)
```

Sources: [ding/envs/env_manager/subprocess_env_manager.py:403-444](), [ding/envs/env_manager/base_env_manager.py:30-62]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/bonus/config.py](ding/bonus/config.py)
- [ding/bonus/ppof.py](ding/bonus/ppof.py)
- [ding/envs/env/default_wrapper.py](ding/envs/env/default_wrapper.py)
- [ding/envs/env/ding_env_wrapper.py](ding/envs/env/ding_env_wrapper.py)
- [ding/envs/env/tests/test_ding_env_wrapper.py](ding/envs/env/tests/test_ding_env_wrapper.py)
- [ding/envs/env_wrappers/env_wrappers.py](ding/envs/env_wrappers/env_wrappers.py)
- [ding/example/dqn_nstep_gymnasium.py](ding/example/dqn_nstep_gymnasium.py)
- [ding/framework/middleware/functional/__init__.py](ding/framework/middleware/functional/__init__.py)
- [ding/framework/middleware/functional/logger.py](ding/framework/middleware/functional/logger.py)
- [ding/framework/middleware/tests/test_logger.py](ding/framework/middleware/tests/test_logger.py)
- [ding/model/template/hpt.py](ding/model/template/hpt.py)
- [ding/model/template/tests/test_hpt.py](ding/model/template/tests/test_hpt.py)
- [ding/torch_utils/optimizer_helper.py](ding/torch_utils/optimizer_helper.py)
- [ding/torch_utils/tests/test_optimizer.py](ding/torch_utils/tests/test_optimizer.py)

</details>



Environment wrappers in DI-engine provide a flexible and modular way to modify the behavior of reinforcement learning environments. These wrappers allow users to standardize interfaces, preprocess observations, transform actions, modify rewards, and add additional functionality without changing the underlying environment implementation. This page documents the environment wrapper system, its key components, and how to use it within the DI-engine framework.

For information about environment managers that handle parallel environment execution, see [Environment Managers](#3.2).

## Overview of Environment Wrapper System

The environment wrapper system in DI-engine consists of three main components:

1. **DingEnvWrapper**: The main environment wrapper that provides a consistent interface for all environments
2. **Specialized Wrappers**: A collection of modular wrappers that perform specific transformations
3. **Default Wrapper Configurations**: Predefined sets of wrappers for common environment types

```mermaid
graph TD
    subgraph "Environment Wrapper System"
        BaseEnv["BaseEnv Interface"]
        DingEnvWrapper["DingEnvWrapper"]
        SpecializedWrappers["Specialized Wrappers"]
        DefaultConfigs["Default Wrapper Configurations"]
        WrapperRegistry["ENV_WRAPPER_REGISTRY"]
        
        DingEnvWrapper -->|"implements"| BaseEnv
        SpecializedWrappers -->|"registered in"| WrapperRegistry
        DefaultConfigs -->|"provides sets of"| SpecializedWrappers
        DingEnvWrapper -->|"applies"| SpecializedWrappers
    end
    
    subgraph "External Environment Libraries"
        GymEnv["gym.Env"]
        GymnasiumEnv["gymnasium.Env"]
    end
    
    GymEnv -->|"wrapped by"| DingEnvWrapper
    GymnasiumEnv -->|"wrapped by"| DingEnvWrapper
    
    subgraph "DI-engine Components"
        EnvManager["Environment Manager"]
        Pipeline["Training Pipeline"]
    end
    
    DingEnvWrapper -->|"used by"| EnvManager
    EnvManager -->|"used in"| Pipeline
```

Sources:
- [ding/envs/env/ding_env_wrapper.py:17-370]()
- [ding/envs/env_wrappers/env_wrappers.py:1-44]()
- [ding/envs/env/default_wrapper.py:1-52]()

## DingEnvWrapper

The `DingEnvWrapper` class is the central component of the environment wrapper system. It wraps any environment from OpenAI Gym or Gymnasium to provide a consistent interface for the rest of the DI-engine framework.

### Key Features

- **Consistent Interface**: Implements the `BaseEnv` interface, ensuring all environments have the same methods and behavior
- **Environment Compatibility**: Supports both Gym and Gymnasium environments
- **Flexible Configuration**: Accepts configuration for various wrappers and transformations
- **Action Space Handling**: Automatically handles different action space types (Discrete, Box, Tuple)
- **Observation Space Handling**: Normalizes observation spaces for consistent usage

```mermaid
classDiagram
    class BaseEnv {
        <<Interface>>
        +reset() Any
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed) None
        +observation_space
        +action_space
        +reward_space
    }
    
    class DingEnvWrapper {
        -_env: Union[gym.Env, gymnasium.Env]
        -_cfg: dict
        -_seed_api: bool
        -_caller: str
        -_observation_space
        -_action_space
        -_reward_space
        -_replay_path: Optional[str]
        +reset() np.ndarray
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed, dynamic_seed) None
        +random_action() np.ndarray
        +_wrap_env(caller) None
        +clone(caller) BaseEnv
        +create_collector_env_cfg(cfg) List[dict]
        +create_evaluator_env_cfg(cfg) List[dict]
        +enable_save_replay(replay_path) None
    }
    
    BaseEnv <|-- DingEnvWrapper
```

Sources:
- [ding/envs/env/ding_env_wrapper.py:17-89]()
- [ding/envs/env/ding_env_wrapper.py:311-350]()

### Initialization and Configuration

The `DingEnvWrapper` can be initialized in two ways:

1. **Direct Environment Instance**: By passing an existing environment instance
2. **Configuration-based**: By providing a configuration dictionary with an `env_id`

```python
# Method 1: Wrap an existing environment
env = gym.make('CartPole-v1')
wrapped_env = DingEnvWrapper(env=env)

# Method 2: Create from configuration
cfg = {'env_id': 'CartPole-v1', 'env_wrapper': 'default'}
wrapped_env = DingEnvWrapper(cfg=cfg)
```

The configuration can include:
- `env_id`: The ID of the environment to create
- `env_wrapper`: The wrapper configuration to apply (string name or list of wrappers)
- `act_scale`: Whether to scale actions to the environment's action space
- `rew_clip`: Whether to clip rewards

Sources:
- [ding/envs/env/ding_env_wrapper.py:26-89]()
- [ding/bonus/config.py:177-319]()

### Core Methods

The `DingEnvWrapper` implements several key methods:

#### reset()

Resets the environment to an initial state. If the environment hasn't been initialized yet, it is created first.

```python
obs = env.reset()  # Returns the initial observation
```

Sources:
- [ding/envs/env/ding_env_wrapper.py:91-130]()

#### step(action)

Executes the provided action in the environment and returns the result as a `BaseEnvTimestep` object.

```python
timestep = env.step(action)  # Returns observation, reward, done, info in a BaseEnvTimestep
```

The method:
1. Validates the action type
2. Scales the action if `act_scale` is enabled
3. Calls the underlying environment's `step` method
4. Clips the reward if `rew_clip` is enabled
5. Returns the result as a `BaseEnvTimestep`

Sources:
- [ding/envs/env/ding_env_wrapper.py:160-181]()
- [ding/envs/env/ding_env_wrapper.py:183-214]()

#### close()

Cleans up the environment by closing and deleting it.

Sources:
- [ding/envs/env/ding_env_wrapper.py:133-144]()

#### seed(seed, dynamic_seed)

Sets the random seed for the environment and action space.

```python
env.seed(42, dynamic_seed=True)  # Set seed 42 with dynamic seeding enabled
```

Sources:
- [ding/envs/env/ding_env_wrapper.py:147-158]()

#### _wrap_env(caller)

Internal method that applies the configured wrappers to the environment. The `caller` parameter determines which wrappers to apply based on whether the environment is being used for collection or evaluation.

Sources:
- [ding/envs/env/ding_env_wrapper.py:238-259]()

#### Other Methods

- `random_action()`: Returns a random action from the environment's action space
- `create_collector_env_cfg(cfg)`: Creates configuration for collector environments
- `create_evaluator_env_cfg(cfg)`: Creates configuration for evaluator environments
- `enable_save_replay(replay_path)`: Enables saving replay videos
- `clone(caller)`: Creates a copy of the environment wrapper

Sources:
- [ding/envs/env/ding_env_wrapper.py:216-370]()

## Specialized Environment Wrappers

DI-engine provides a wide range of specialized wrappers that can be applied to environments. Each wrapper is designed to perform a specific transformation or add functionality.

### Common Wrappers

| Wrapper | Purpose | Typical Use Case |
|---------|---------|-----------------|
| `NoopResetWrapper` | Executes random no-op actions on reset | Adding stochasticity to initial states |
| `MaxAndSkipWrapper` | Performs frame skipping with maxpool | Reducing temporal correlation and computation |
| `WarpFrameWrapper` | Resizes observations to a standard size | Preprocessing for convolutional networks |
| `ScaledFloatFrameWrapper` | Normalizes observations to [0,1] range | Input normalization for neural networks |
| `ClipRewardWrapper` | Clips rewards to {-1, 0, 1} | Stabilizing training with varied reward scales |
| `DelayRewardWrapper` | Accumulates rewards and returns them periodically | Handling delayed rewards |
| `FrameStackWrapper` | Stacks consecutive frames as a single observation | Capturing temporal information |
| `ObsTransposeWrapper` | Transposes observations for channel-first format | Preparing inputs for PyTorch models |
| `EvalEpisodeReturnWrapper` | Tracks episode returns during evaluation | Monitoring performance |

Sources:
- [ding/envs/env_wrappers/env_wrappers.py:46-485]()

### Wrapper Transformation Flow

The following diagram illustrates how observations and actions flow through a stack of wrappers:

```mermaid
flowchart TD
    Raw["Raw Environment"]
    W1["NoopResetWrapper"]
    W2["MaxAndSkipWrapper"]
    W3["WarpFrameWrapper"]
    W4["ScaledFloatFrameWrapper"]
    W5["FrameStackWrapper"]
    Agent["Agent"]
    
    subgraph "DingEnvWrapper"
        Raw -->|"raw_obs"| W1
        W1 -->|"obs"| W2
        W2 -->|"max_pooled_obs"| W3
        W3 -->|"resized_obs"| W4
        W4 -->|"normalized_obs"| W5
        W5 -->|"stacked_obs"| Agent
        
        Agent -->|"action"| W5
        W5 -->|"action"| W4
        W4 -->|"action"| W3
        W3 -->|"action"| W2
        W2 -->|"action"| W1
        W1 -->|"action"| Raw
        
        Raw -->|"reward"| W1
        W1 -->|"reward"| W2
        W2 -->|"summed_reward"| W3
        W3 -->|"reward"| W4
        W4 -->|"reward"| W5
        W5 -->|"reward"| Agent
    end
```

Sources:
- [ding/envs/env_wrappers/env_wrappers.py:46-568]()
- [ding/envs/env/default_wrapper.py:8-52]()

## Default Wrapper Configurations

DI-engine provides default wrapper configurations for common environment types through the `get_default_wrappers` function. This allows users to quickly set up appropriate wrappers without manually configuring each one.

### Available Default Configurations

| Configuration | Environment Type | Included Wrappers |
|---------------|------------------|-------------------|
| `mujoco_default` | MuJoCo environments | `EvalEpisodeReturnWrapper` |
| `atari_default` | Atari games | `NoopResetWrapper`, `MaxAndSkipWrapper`, `EpisodicLifeWrapper`, `FireResetWrapper` (for some games), `WarpFrameWrapper`, `ScaledFloatFrameWrapper`, `ClipRewardWrapper` (for collection), `FrameStackWrapper`, `EvalEpisodeReturnWrapper` |
| `gym_hybrid_default` | Environments with hybrid action spaces | `GymHybridDictActionWrapper`, `EvalEpisodeReturnWrapper` |
| `default` | Any other environment | `EvalEpisodeReturnWrapper` |

Example of applying default wrappers:

```python
# Create an Atari environment with default wrappers
cfg = {'env_id': 'PongNoFrameskip-v4', 'env_wrapper': 'atari_default'}
env = DingEnvWrapper(cfg=cfg)
```

Sources:
- [ding/envs/env/default_wrapper.py:8-52]()
- [ding/bonus/config.py:177-319]()

## Environment Wrapper Registry

Environment wrappers are registered in the `ENV_WRAPPER_REGISTRY` to make them accessible by name in configuration. This allows for declarative specification of wrapper stacks.

Example of a registered wrapper:

```python
@ENV_WRAPPER_REGISTRY.register('noop_reset')
class NoopResetWrapper(gym.Wrapper):
    # Implementation
```

When a wrapper is specified in configuration, it can be created using the registry:

```python
wrapper_config = {'type': 'noop_reset', 'kwargs': {'noop_max': 30}}
env = create_env_wrapper(env, wrapper_config)
```

Sources:
- [ding/envs/env_wrappers/env_wrappers.py:58-485]()
- [ding/envs/env/ding_env_wrapper.py:238-259]()

## Creating Custom Wrappers

Users can create custom wrappers by subclassing `gym.Wrapper`, `gym.ObservationWrapper`, `gym.RewardWrapper`, or similar base classes, and registering them with the `ENV_WRAPPER_REGISTRY`.

Example structure of a custom wrapper:

```python
from ding.utils import ENV_WRAPPER_REGISTRY

@ENV_WRAPPER_REGISTRY.register('my_custom_wrapper')
class MyCustomWrapper(gym.Wrapper):
    def __init__(self, env, custom_param=None):
        super().__init__(env)
        self.custom_param = custom_param
        
    def reset(self):
        # Custom reset logic
        return self.env.reset()
        
    def step(self, action):
        # Custom step logic
        obs, reward, done, info = self.env.step(action)
        # Apply transformations
        return obs, reward, done, info
```

To use the custom wrapper:

```python
cfg = {
    'env_id': 'CartPole-v1',
    'env_wrapper': [
        {'type': 'my_custom_wrapper', 'kwargs': {'custom_param': 42}},
        {'type': 'eval_episode_return'}
    ]
}
env = DingEnvWrapper(cfg=cfg)
```

Sources:
- [ding/envs/env_wrappers/env_wrappers.py:58-485]()
- [ding/envs/env/ding_env_wrapper.py:238-259]()

## Integration with DI-engine Framework

Environment wrappers are a critical component of the DI-engine reinforcement learning framework, providing standardized interfaces between the environment and the policy/agent.

```mermaid
graph TD
    subgraph "DI-engine Framework"
        Config["Configuration System"]
        EnvManager["Environment Manager"]
        Collector["Collector"]
        Evaluator["Evaluator"]
        Policy["Policy"]
        
        Config -->|"configures"| EnvWrapper
        EnvWrapper -->|"used by"| EnvManager
        EnvManager -->|"used by"| Collector
        EnvManager -->|"used by"| Evaluator
        Collector -->|"interacts with"| Policy
        Evaluator -->|"interacts with"| Policy
    end
    
    subgraph "Environment System"
        EnvWrapper["DingEnvWrapper"]
        WrapperRegistry["ENV_WRAPPER_REGISTRY"]
        SpecializedWrappers["Specialized Wrappers"]
        
        WrapperRegistry -->|"registers"| SpecializedWrappers
        EnvWrapper -->|"applies"| SpecializedWrappers
    end
    
    subgraph "External Libraries"
        Gym["gym.Env"]
        Gymnasium["gymnasium.Env"]
    end
    
    Gym -->|"wrapped by"| EnvWrapper
    Gymnasium -->|"wrapped by"| EnvWrapper
```

### Usage in Training Pipelines

Environment wrappers are instantiated during the setup phase of training pipelines:

```python
# From example/dqn_nstep_gymnasium.py
collector_env = BaseEnvManagerV2(
    env_fn=[lambda: DingEnvWrapper(gym.make("CartPole-v0")) for _ in range(cfg.env.collector_env_num)],
    cfg=cfg.env.manager
)
evaluator_env = BaseEnvManagerV2(
    env_fn=[lambda: DingEnvWrapper(gym.make("CartPole-v0")) for _ in range(cfg.env.evaluator_env_num)],
    cfg=cfg.env.manager
)
```

These wrapped environments are then used by collectors and evaluators in the training pipeline.

Sources:
- [ding/example/dqn_nstep_gymnasium.py:16-49]()
- [ding/bonus/ppof.py:434-470]()

## Summary

Environment wrappers in DI-engine provide a flexible and modular way to customize environment behavior:

1. **DingEnvWrapper** serves as the main wrapper that provides a consistent interface.
2. **Specialized wrappers** perform specific transformations like observation preprocessing or reward modification.
3. **Default wrapper configurations** offer pre-configured wrapper stacks for common environment types.
4. **The wrapper registry** allows for declarative configuration of wrapper stacks.
5. **Custom wrappers** can be created to implement specialized functionality.

Proper use of environment wrappers can significantly impact the performance and stability of reinforcement learning algorithms by providing standardized interfaces, appropriate preprocessing, and domain-specific modifications.

Sources:
- [ding/envs/env/ding_env_wrapper.py:17-370]()
- [ding/envs/env_wrappers/env_wrappers.py:1-44]()
- [ding/envs/env/default_wrapper.py:1-52]()

---

# Page: Environment Managers

# Environment Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/data/level_replay/level_sampler.py](ding/data/level_replay/level_sampler.py)
- [ding/envs/env_manager/base_env_manager.py](ding/envs/env_manager/base_env_manager.py)
- [ding/envs/env_manager/gym_vector_env_manager.py](ding/envs/env_manager/gym_vector_env_manager.py)
- [ding/envs/env_manager/subprocess_env_manager.py](ding/envs/env_manager/subprocess_env_manager.py)
- [ding/envs/env_manager/tests/conftest.py](ding/envs/env_manager/tests/conftest.py)
- [ding/envs/env_manager/tests/test_base_env_manager.py](ding/envs/env_manager/tests/test_base_env_manager.py)
- [ding/envs/env_manager/tests/test_env_supervisor.py](ding/envs/env_manager/tests/test_env_supervisor.py)
- [ding/envs/env_manager/tests/test_gym_vector_env_manager.py](ding/envs/env_manager/tests/test_gym_vector_env_manager.py)
- [ding/envs/env_manager/tests/test_subprocess_env_manager.py](ding/envs/env_manager/tests/test_subprocess_env_manager.py)
- [ding/torch_utils/loss/tests/test_contrastive_loss.py](ding/torch_utils/loss/tests/test_contrastive_loss.py)
- [ding/worker/collector/tests/speed_test/fake_env.py](ding/worker/collector/tests/speed_test/fake_env.py)
- [ding/worker/collector/tests/test_marine_parallel_collector.py](ding/worker/collector/tests/test_marine_parallel_collector.py)

</details>



Environment managers in DI-engine provide a system for efficiently managing multiple reinforcement learning environments. These managers offer a unified interface for running environments in different execution modes (synchronous, asynchronous) and provide essential features like parallel execution, automatic environment reset, and error handling. For information about environment wrappers, see [Environment Wrappers](#3.1).

## Overview

Environment managers control the lifecycle of multiple environments, handling their creation, execution, and termination. They serve as a bridge between policies and environments, facilitating efficient data collection by running multiple environments simultaneously.

```mermaid
graph TD
    subgraph "Environment Management System"
        BaseEnvManager["BaseEnvManager"]
        AsyncSubprocess["AsyncSubprocessEnvManager"]
        SyncSubprocess["SyncSubprocessEnvManager"]
        GymVector["GymVectorEnvManager"]
        
        BaseEnvManager --> AsyncSubprocess
        BaseEnvManager --> GymVector
        AsyncSubprocess --> SyncSubprocess
    end
    
    Policy["Policy"] --> |"step(actions)"| BaseEnvManager
    BaseEnvManager --> |"ready_obs"| Policy
    
    subgraph "Environment Instances"
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        EnvN["Environment N"]
    end
    
    AsyncSubprocess --> Env1
    AsyncSubprocess --> Env2
    AsyncSubprocess --> Env3
    AsyncSubprocess --> EnvN
```

Sources: [ding/envs/env_manager/base_env_manager.py:63-566](), [ding/envs/env_manager/subprocess_env_manager.py:34-776]()

## Environment Manager Types

DI-engine provides several types of environment managers for different use cases:

1. **BaseEnvManager**: A basic environment manager that runs environments sequentially in the main process. Used for simple scenarios and debugging.

2. **AsyncSubprocessEnvManager**: Runs environments in separate subprocesses asynchronously. Ideal for compute-intensive environments.

3. **SyncSubprocessEnvManager**: Similar to AsyncSubprocessEnvManager but ensures environments step in sync. Good for deterministic behavior.

4. **GymVectorEnvManager**: Adapts Gym's vectorized environments to DI-engine's interface.

### Environment Manager Hierarchy

```mermaid
classDiagram
    class BaseEnvManager {
        +env_fn: List[Callable]
        +cfg: EasyDict
        +_envs: List
        +_env_states: Dict
        +reset(reset_param)
        +step(actions)
        +seed(seed, dynamic_seed)
        +close()
        +ready_obs
    }

    class AsyncSubprocessEnvManager {
        +_pipe_parents: Dict
        +_pipe_children: Dict
        +_subprocesses: Dict
        +worker_fn_robust()
        +wait(rest_conn, wait_num, timeout)
    }

    class SyncSubprocessEnvManager {
        +step(actions)
    }

    class GymVectorEnvManager {
        +_env_manager: AsyncVectorEnv
    }

    BaseEnvManager <|-- AsyncSubprocessEnvManager
    BaseEnvManager <|-- GymVectorEnvManager
    AsyncSubprocessEnvManager <|-- SyncSubprocessEnvManager
```

Sources: [ding/envs/env_manager/base_env_manager.py:63-566](), [ding/envs/env_manager/subprocess_env_manager.py:34-776](), [ding/envs/env_manager/gym_vector_env_manager.py:16-138]()

## Environment Manager Internal State Model

Environment managers track the state of each managed environment using an internal state model.

```mermaid
stateDiagram-v2
    [*] --> VOID
    VOID --> INIT: launch
    INIT --> RESET: reset
    RESET --> RUN: reset complete
    RUN --> DONE: episode_count >= episode_num
    RUN --> NEED_RESET: done and auto_reset=False
    RUN --> RESET: done and auto_reset=True
    RUN --> ERROR: exception
    NEED_RESET --> RESET: reset
    ERROR --> RESET: retry
    ERROR --> VOID: abort
    DONE --> VOID: close
    RESET --> VOID: close
    RUN --> VOID: close
    INIT --> VOID: close
```

Sources: [ding/envs/env_manager/base_env_manager.py:20-27](), [ding/envs/env_manager/base_env_manager.py:344-414]()

## Key Concepts

### Environment States

Environment managers use an internal state model to track the status of each managed environment:

| State | Description |
|-------|-------------|
| VOID | Environment not initialized or closed |
| INIT | Environment initialized but not reset |
| RUN | Environment running and ready for stepping |
| RESET | Environment in the process of resetting |
| DONE | Environment finished all episodes |
| ERROR | Environment encountered an error |
| NEED_RESET | Environment done and needs manual reset |

Sources: [ding/envs/env_manager/base_env_manager.py:20-27]()

### Ready Observations

Environment managers provide a special mechanism called "ready observations" to unify both synchronous and asynchronous execution patterns:

```
1. Get ready observations with env_manager.ready_obs
2. Compute actions for these observations
3. Step the environments with these actions
4. Repeat
```

This design allows algorithms to interact with environments in a consistent way regardless of the underlying execution mode.

Sources: [ding/envs/env_manager/base_env_manager.py:212-230](), [ding/envs/env_manager/subprocess_env_manager.py:158-185]()

### Error Handling

Environment managers implement several error handling mechanisms:

1. **Automatic Retries**: Retry environment operations when errors occur
2. **Timeouts**: Detect and handle hanging environments
3. **Error States**: Track environments in error state
4. **Environment Recreation**: Recreate environments when necessary

Sources: [ding/envs/env_manager/base_env_manager.py:376-414](), [ding/envs/env_manager/subprocess_env_manager.py:277-328]()

## Common Configuration

Environment managers share a set of common configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| episode_num | Maximum number of episodes to run | float("inf") |
| max_retry | Maximum retry attempts when errors occur | 1 |
| retry_type | Strategy for retries ('reset' or 'renew') | 'reset' |
| auto_reset | Automatically reset environments when done | True |
| step_timeout | Timeout for step operations | None |
| reset_timeout | Timeout for reset operations | None |
| retry_waiting_time | Wait time between retries | 0.1 |

Additional configuration for subprocess environment managers:

| Parameter | Description | Default |
|-----------|-------------|---------|
| shared_memory | Use shared memory for observations | True |
| copy_on_get | Copy data when retrieving from shared memory | True |
| context | Multiprocessing context ('spawn' or 'fork') | Platform-dependent |
| wait_num | Minimum number of environments to wait for | 2 |
| step_wait_timeout | Timeout for waiting on environment steps | 0.01 |
| connect_timeout | Timeout for subprocess connections | 60 |
| reset_inplace | Reset in subprocess immediately when done | False |

Sources: [ding/envs/env_manager/base_env_manager.py:91-107](), [ding/envs/env_manager/subprocess_env_manager.py:44-60](), [ding/envs/env_manager/subprocess_env_manager.py:677-695]()

## Usage Examples

### Creating an Environment Manager

```python
from ding.envs.env_manager import BaseEnvManager, AsyncSubprocessEnvManager
from easydict import EasyDict

# Create environment functions
env_fns = [lambda: create_my_env() for _ in range(4)]

# Configure the environment manager
cfg = EasyDict({
    'episode_num': 100,
    'auto_reset': True,
    'max_retry': 3,
})

# Create the environment manager
env_manager = AsyncSubprocessEnvManager(env_fns, cfg)
```

### Basic Operations

```python
# Set random seeds
env_manager.seed([42, 43, 44, 45])

# Start the environments
env_manager.launch()

# Main interaction loop
while not env_manager.done:
    # Get observations from ready environments
    obs_dict = env_manager.ready_obs
    
    # Compute actions for these observations
    actions_dict = {env_id: policy(obs) for env_id, obs in obs_dict.items()}
    
    # Execute actions and get timesteps
    timesteps = env_manager.step(actions_dict)
    
    # Process timesteps
    for env_id, timestep in timesteps.items():
        process_data(env_id, timestep)

# Close environments
env_manager.close()
```

## Implementation Details

### BaseEnvManager

The `BaseEnvManager` class provides the foundational implementation for environment management:

- Manages environments in the main process
- Handles environment states and transitions
- Implements core methods (reset, step, seed, close)
- Provides the ready observation mechanism
- Includes error handling and retry logic

BaseEnvManager is best suited for small-scale experiments and debugging since it runs environments sequentially.

Sources: [ding/envs/env_manager/base_env_manager.py:63-566]()

### AsyncSubprocessEnvManager

The `AsyncSubprocessEnvManager` extends BaseEnvManager to run environments in separate subprocesses:

- Creates subprocesses for each environment
- Uses pipes for inter-process communication
- Supports shared memory for observation transfer
- Implements asynchronous environment execution
- Provides worker functions for subprocess execution

Key components:

1. **Subprocess Creation**: Each environment runs in a separate subprocess.
2. **Pipe Communication**: Uses pipes to send commands to subprocesses and receive results.
3. **Shared Memory**: Optionally uses shared memory to efficiently transfer observations.
4. **Worker Function**: Executes environment operations in the subprocess.
5. **Wait Mechanism**: Implements a wait method to collect results from multiple subprocesses.

AsyncSubprocessEnvManager is ideal for compute-intensive environments and when gathering experience from multiple environments in parallel.

Sources: [ding/envs/env_manager/subprocess_env_manager.py:34-650]()

### SyncSubprocessEnvManager

The `SyncSubprocessEnvManager` extends AsyncSubprocessEnvManager but overrides the step method to provide synchronous execution:

- Ensures all environments step together
- Simplifies the step implementation to wait for all environments
- Provides better reproducibility at the cost of efficiency

SyncSubprocessEnvManager is useful when deterministic behavior is important and when all environments need to stay in sync.

Sources: [ding/envs/env_manager/subprocess_env_manager.py:677-775]()

### GymVectorEnvManager

The `GymVectorEnvManager` adapts Gym's vectorized environments to DI-engine's interface:

- Wraps Gym's AsyncVectorEnv
- Converts Gym's interface to DI-engine's interface
- Provides compatibility with Gym's vectorized environments

GymVectorEnvManager allows leveraging Gym's vectorized implementation while maintaining compatibility with DI-engine's systems.

Sources: [ding/envs/env_manager/gym_vector_env_manager.py:16-138]()

## Data Flow

The following diagram illustrates the data flow in the subprocess environment manager:

```mermaid
sequenceDiagram
    participant Policy
    participant EnvManager as AsyncSubprocessEnvManager
    participant Subprocess as Environment Subprocess
    
    EnvManager->>Subprocess: launch/reset
    Subprocess->>EnvManager: observations
    
    loop Until Done
        Policy->>EnvManager: request ready_obs
        EnvManager->>Policy: return ready_obs
        Policy->>EnvManager: step(actions)
        EnvManager->>Subprocess: send actions via pipe
        Subprocess->>Subprocess: process step
        Subprocess->>EnvManager: return timesteps
        
        alt Environment Done
            EnvManager->>Subprocess: reset
            Subprocess->>EnvManager: new observations
        end
    end
    
    Policy->>EnvManager: close
    EnvManager->>Subprocess: close
```

Sources: [ding/envs/env_manager/subprocess_env_manager.py:330-452](), [ding/envs/env_manager/subprocess_env_manager.py:498-582]()

## Conclusion

Environment managers are a critical component of DI-engine, enabling efficient management of multiple environments for reinforcement learning. The modular design allows selecting the appropriate manager based on the specific use case, from simple sequential execution to highly parallelized asynchronous environments.

The environment manager system provides:
- Unified interface for environment interaction
- Parallel execution of environments
- Error handling and recovery
- Flexible configuration options
- Compatible implementations for different scenarios

By abstracting the environment management details, DI-engine allows algorithm implementations to focus on the learning logic rather than environment execution specifics.

---

# Page: Policy System

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/data/buffer/buffer.py](ding/data/buffer/buffer.py)
- [ding/data/buffer/deque_buffer_wrapper.py](ding/data/buffer/deque_buffer_wrapper.py)
- [ding/framework/middleware/tests/test_advantage_estimator.py](ding/framework/middleware/tests/test_advantage_estimator.py)
- [ding/model/template/collaq.py](ding/model/template/collaq.py)
- [ding/model/template/coma.py](ding/model/template/coma.py)
- [ding/model/template/ppg.py](ding/model/template/ppg.py)
- [ding/model/template/q_learning.py](ding/model/template/q_learning.py)
- [ding/model/template/qac.py](ding/model/template/qac.py)
- [ding/model/template/qac_dist.py](ding/model/template/qac_dist.py)
- [ding/model/template/qmix.py](ding/model/template/qmix.py)
- [ding/model/template/qtran.py](ding/model/template/qtran.py)
- [ding/model/template/tests/test_qac.py](ding/model/template/tests/test_qac.py)
- [ding/model/template/wqmix.py](ding/model/template/wqmix.py)
- [ding/policy/cql.py](ding/policy/cql.py)
- [ding/policy/ngu.py](ding/policy/ngu.py)
- [ding/policy/ppo.py](ding/policy/ppo.py)
- [ding/policy/r2d2.py](ding/policy/r2d2.py)
- [ding/policy/r2d2_collect_traj.py](ding/policy/r2d2_collect_traj.py)
- [ding/policy/r2d3.py](ding/policy/r2d3.py)
- [ding/policy/sac.py](ding/policy/sac.py)
- [ding/rl_utils/a2c.py](ding/rl_utils/a2c.py)
- [ding/rl_utils/acer.py](ding/rl_utils/acer.py)
- [ding/rl_utils/adder.py](ding/rl_utils/adder.py)
- [ding/rl_utils/beta_function.py](ding/rl_utils/beta_function.py)
- [ding/rl_utils/coma.py](ding/rl_utils/coma.py)
- [ding/rl_utils/exploration.py](ding/rl_utils/exploration.py)
- [ding/rl_utils/gae.py](ding/rl_utils/gae.py)
- [ding/rl_utils/isw.py](ding/rl_utils/isw.py)
- [ding/rl_utils/ppg.py](ding/rl_utils/ppg.py)
- [ding/rl_utils/retrace.py](ding/rl_utils/retrace.py)
- [ding/rl_utils/td.py](ding/rl_utils/td.py)
- [ding/rl_utils/tests/test_retrace.py](ding/rl_utils/tests/test_retrace.py)
- [ding/rl_utils/upgo.py](ding/rl_utils/upgo.py)
- [ding/rl_utils/vtrace.py](ding/rl_utils/vtrace.py)
- [dizoo/classic_control/pendulum/entry/pendulum_cql_main.py](dizoo/classic_control/pendulum/entry/pendulum_cql_main.py)
- [dizoo/dmc2gym/config/dmc2gym_sac_pixel_config.py](dizoo/dmc2gym/config/dmc2gym_sac_pixel_config.py)
- [dizoo/dmc2gym/config/dmc2gym_sac_state_config.py](dizoo/dmc2gym/config/dmc2gym_sac_state_config.py)
- [dizoo/dmc2gym/entry/dmc2gym_sac_pixel_main.py](dizoo/dmc2gym/entry/dmc2gym_sac_pixel_main.py)
- [dizoo/dmc2gym/entry/dmc2gym_sac_state_main.py](dizoo/dmc2gym/entry/dmc2gym_sac_state_main.py)

</details>



The Policy System in DI-engine is the core component responsible for implementing reinforcement learning algorithms. It defines how agents decide on actions based on observations and manages the training process. This system includes implementations of various RL algorithms such as DQN, PPO, SAC, and QMIX, supporting both single-agent and multi-agent scenarios across discrete, continuous, and hybrid action spaces.

For information about specific algorithm implementations, see the dedicated pages for [Policy Gradient Methods](#4.1), [Value-Based Methods](#4.2), [Actor-Critic Methods](#4.3), and [Multi-Agent Methods](#4.4).

## Policy Architecture

The Policy System is built around a base `Policy` class which defines the core interfaces and functionalities common to all RL algorithms. Specific algorithm implementations inherit from this base class and implement the required methods.

```mermaid
classDiagram
    class Policy {
        <<Abstract>>
        +default_model()
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
        +_monitor_vars_learn()
    }
    
    Policy <|-- PPOPolicy
    Policy <|-- SACPolicy
    Policy <|-- DiscreteSACPolicy 
    Policy <|-- R2D2Policy
    Policy <|-- QMIXPolicy
    Policy <|-- CQLPolicy
    
    class PPOPolicy {
        +config
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
    }
    
    class SACPolicy {
        +config
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
    }
    
    class R2D2Policy {
        +config
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
    }
```

Sources:
- [ding/policy/ppo.py:14-600](ding/policy/ppo.py:14-600)
- [ding/policy/sac.py:19-346](ding/policy/sac.py:19-346)
- [ding/policy/r2d2.py:16-95](ding/policy/r2d2.py:16-95)

Policies in DI-engine follow a common operational mode structure with three primary modes:

1. **Learn Mode**: For updating policy parameters based on collected data
2. **Collect Mode**: For collecting data by interacting with environments
3. **Eval Mode**: For evaluating policy performance without exploration

Each algorithm implementation must define these three modes through corresponding methods:
- `_init_*`: Initializes the necessary components for a specific mode
- `_forward_*`: Defines the forward computation for that mode

## Policy Registry and Configuration

Policies are registered in a central registry, allowing them to be instantiated by name. Each policy has a default configuration that can be customized for specific use cases.

```python
@POLICY_REGISTRY.register('ppo')
class PPOPolicy(Policy):
    config = dict(
        # Policy configuration
        type='ppo',
        cuda=False,
        on_policy=True,
        # ... other config items
    )
    # ... implementation
```

Sources:
- [ding/policy/ppo.py:18-92](ding/policy/ppo.py:18-92)
- [ding/policy/sac.py:19-108](ding/policy/sac.py:19-108)

## Policy Workflow and Interaction

The Policy System interacts with multiple other components of DI-engine, primarily the Model System, Environment System, and Pipeline System. The following diagram illustrates these interactions:

```mermaid
flowchart TD
    subgraph "Policy System"
        Policy["Policy Class"]
        PolicyRegistry["POLICY_REGISTRY"]
        
        subgraph "Policy Modes"
            LearnMode["Learn Mode"]
            CollectMode["Collect Mode"]
            EvalMode["Eval Mode"]
        end
        
        Policy --> LearnMode
        Policy --> CollectMode
        Policy --> EvalMode
        PolicyRegistry --> Policy
    end
    
    subgraph "Model System"
        Model["Neural Networks"]
        ModelRegistry["MODEL_REGISTRY"]
    end
    
    subgraph "Pipeline System"
        Collector["Collector"]
        Learner["Learner"]
        Buffer["Replay Buffer"]
    end
    
    subgraph "Environment System"
        Environment["Environment"]
    end
    
    LearnMode <--> Model
    CollectMode <--> Model
    EvalMode <--> Model
    
    CollectMode <--> Collector
    Collector <--> Environment
    
    LearnMode <--> Learner
    Learner <--> Buffer
    
    ModelRegistry --> Model
    
    Policy -.-> ModelRegistry
```

Sources:
- [ding/policy/ppo.py:94-167](ding/policy/ppo.py:94-167)
- [ding/policy/sac.py:124-193](ding/policy/sac.py:124-193)
- [ding/policy/r2d2.py:162-211](ding/policy/r2d2.py:162-211)

## Policy Learning and Data Flow

The following diagram illustrates the data flow within policy learning:

```mermaid
sequenceDiagram
    participant Buffer as "Replay Buffer"
    participant Policy as "Policy"
    participant Model as "Model"
    participant Optimizer as "Optimizer"
    
    Buffer->>Policy: Data Batch
    Policy->>Policy: Preprocess Data
    Policy->>Model: Forward Pass
    Model-->>Policy: Q-values/Logits
    Policy->>Policy: Compute Loss
    Policy->>Optimizer: Update Weights
    Policy->>Buffer: Update Priorities (if PER)
```

Sources:
- [ding/policy/ppo.py:203-362](ding/policy/ppo.py:203-362)
- [ding/policy/sac.py:195-346](ding/policy/sac.py:195-346)

## Forward Methods and Mode Transitions

```mermaid
flowchart LR
    subgraph "Policy"
        subgraph "Collect Mode"
            FC["_forward_collect()"]
            PT["_process_transition()"]
            GTS["_get_train_sample()"]
        end
        
        subgraph "Learn Mode"
            FL["_forward_learn()"]
        end
        
        subgraph "Eval Mode"
            FE["_forward_eval()"]
        end
        
        FC --> PT --> GTS
        GTS --> FL
    end
    
    subgraph "Environment"
        Env["Environment"]
    end
    
    subgraph "Replay Buffer"
        Buffer["Replay Buffer"]
    end
    
    Env -->|"observation"| FC
    FC -->|"action"| Env
    Env -->|"next_obs, reward, done"| PT
    GTS -->|"train samples"| Buffer
    Buffer -->|"batch data"| FL
    
    Env -->|"observation"| FE
    FE -->|"action"| Env
```

Sources:
- [ding/policy/ppo.py:395-430](ding/policy/ppo.py:395-430)
- [ding/policy/ppo.py:434-463](ding/policy/ppo.py:434-463)
- [ding/policy/ppo.py:465-518](ding/policy/ppo.py:465-518)
- [ding/policy/ppo.py:542-576](ding/policy/ppo.py:542-576)

## Policy Types and Their Models

The Policy System in DI-engine supports various types of reinforcement learning algorithms, each with its own model architecture. The table below summarizes the main policy types and their corresponding models:

| Policy Type | Description | Main Model | Action Space Support |
|-------------|-------------|------------|----------------------|
| PPO | Proximal Policy Optimization | VAC (Value-Actor-Critic) | Discrete, Continuous, Hybrid |
| SAC | Soft Actor-Critic | QAC (Q-Actor-Critic) | Continuous |
| Discrete SAC | Discrete version of SAC | Discrete QAC | Discrete |
| DQN | Deep Q-Network | DQN (Q-Network) | Discrete |
| QRDQN | Quantile Regression DQN | QRDQN (Distributional Q-Network) | Discrete |
| C51DQN | Categorical 51-atom DQN | C51DQN (Distributional Q-Network) | Discrete |
| R2D2 | Recurrent Replay DQN | DRQN (Recurrent Q-Network) | Discrete |
| QMIX | Q-Mixing for MARL | QMIX (Mixing Network) | Discrete |

Sources:
- [ding/policy/ppo.py:95-115](ding/policy/ppo.py:95-115)
- [ding/policy/sac.py:111-122](ding/policy/sac.py:111-122)
- [ding/model/template/q_learning.py:12-133](ding/model/template/q_learning.py:12-133)
- [ding/model/template/qmix.py:101-279](ding/model/template/qmix.py:101-279)

## Policy Component Integration

```mermaid
flowchart TB
    subgraph "Policy"
        direction TB
        Config["Configuration Dict"]
        LearnModel["Learn Model"]
        CollectModel["Collect Model"]
        EvalModel["Eval Model"]
        Optimizer["Optimizer"]
        
        Config --> LearnModel
        Config --> CollectModel
        Config --> EvalModel
        Config --> Optimizer
    end
    
    subgraph "Model System"
        BaseModel["Base Model"]
        ModelWrappers["Model Wrappers"]
        
        BaseModel --> ModelWrappers
    end
    
    subgraph "RL Utils"
        TDLearning["TD Learning"]
        GAE["Generalized Advantage Estimation"]
        Retrace["Retrace Algorithm"]
        VTrace["V-Trace Algorithm"]
    end
    
    BaseModel --> LearnModel
    BaseModel --> CollectModel
    BaseModel --> EvalModel
    
    ModelWrappers -->|"wrap"| LearnModel
    ModelWrappers -->|"wrap"| CollectModel
    ModelWrappers -->|"wrap"| EvalModel
    
    LearnModel <--> TDLearning
    LearnModel <--> GAE
    LearnModel <--> Retrace
    LearnModel <--> VTrace
```

Sources:
- [ding/policy/ppo.py:136-201](ding/policy/ppo.py:136-201)
- [ding/policy/sac.py:124-193](ding/policy/sac.py:124-193)
- [ding/policy/r2d2.py:162-211](ding/policy/r2d2.py:162-211)
- [ding/rl_utils/td.py:26-72](ding/rl_utils/td.py:26-72)
- [ding/rl_utils/gae.py:1-25](ding/rl_utils/gae.py:1-25)

## Common Algorithm Components

Many reinforcement learning algorithms share common components for data processing and loss computation. The following table outlines key utility functions used across different policies:

| Utility Function | Description | Used in |
|------------------|-------------|---------|
| `q_nstep_td_error` | Computes TD error for n-step Q-learning | DQN, R2D2 |
| `v_1step_td_error` | Computes TD error for value function | PPO, SAC |
| `gae` | Generalized Advantage Estimation | PPO |
| `get_train_sample` | Processes transitions into training samples | All policies |
| `get_nstep_return_data` | Computes n-step returns | DQN, R2D2, SAC |

Sources:
- [ding/rl_utils/td.py:26-152](ding/rl_utils/td.py:26-152)
- [ding/rl_utils/adder.py:157-223](ding/rl_utils/adder.py:157-223)
- [ding/rl_utils/gae.py:22-47](ding/rl_utils/gae.py:22-47)

## Policy Modes in Detail

### Learn Mode

The learn mode is responsible for updating policy parameters based on collected data. It typically involves:

1. Data preprocessing
2. Forward pass through the model
3. Loss computation
4. Parameter updates via optimizer
5. Target network updates (if applicable)

Example implementation from PPO:

```python
def _forward_learn(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    # Preprocess data
    data = default_preprocess_learn(data, ignore_done=self._cfg.learn.ignore_done, use_nstep=False)
    
    # PPO forward
    return_infos = []
    self._learn_model.train()
    
    # Iterate through epochs
    for epoch in range(self._cfg.learn.epoch_per_collect):
        # ... compute advantages, values, etc.
        
        # Split data into batches
        for batch in split_data_generator(data, self._cfg.learn.batch_size, shuffle=True):
            # Forward pass
            output = self._learn_model.forward(batch['obs'], mode='compute_actor_critic')
            
            # Compute loss
            # ... PPO-specific loss computation
            
            # Update parameters
            self._optimizer.zero_grad()
            total_loss.backward()
            self._optimizer.step()
            
            # Record metrics
            return_info = {
                'total_loss': total_loss.item(),
                'policy_loss': ppo_loss.policy_loss.item(),
                # ... other metrics
            }
            return_infos.append(return_info)
    
    return return_infos
```

Sources:
- [ding/policy/ppo.py:203-362](ding/policy/ppo.py:203-362)
- [ding/policy/sac.py:195-346](ding/policy/sac.py:195-346)

### Collect Mode

The collect mode is responsible for interacting with the environment to collect new data for training. It typically involves:

1. Processing observations from the environment
2. Selecting actions based on the current policy (with exploration)
3. Processing the transitions for storage in the replay buffer

Example implementation from SAC:

```python
def _forward_collect(self, data: Dict[int, Any], eps: float) -> Dict[int, Any]:
    data_id = list(data.keys())
    data = default_collate(list(data.values()))
    if self._cuda:
        data = to_device(data, self._device)
    self._collect_model.eval()
    with torch.no_grad():
        output = self._collect_model.forward(data, mode='compute_actor', eps=eps)
    if self._cuda:
        output = to_device(output, 'cpu')
    output = default_decollate(output)
    return {i: d for i, d in zip(data_id, output)}

def _process_transition(self, obs: torch.Tensor, policy_output: Dict[str, torch.Tensor],
                       timestep: namedtuple) -> Dict[str, torch.Tensor]:
    transition = {
        'obs': obs,
        'next_obs': timestep.obs,
        'action': policy_output['action'],
        'logit': policy_output['logit'],
        'reward': timestep.reward,
        'done': timestep.done,
    }
    return transition
```

Sources:
- [ding/policy/sac.py:404-466](ding/policy/sac.py:404-466)
- [ding/policy/ppo.py:395-463](ding/policy/ppo.py:395-463)

### Eval Mode

The eval mode is responsible for evaluating the policy's performance. It's similar to collect mode but typically uses a deterministic action selection strategy without exploration:

```python
def _forward_eval(self, data: Dict[int, Any]) -> Dict[int, Any]:
    data_id = list(data.keys())
    data = default_collate(list(data.values()))
    if self._cuda:
        data = to_device(data, self._device)
    self._eval_model.eval()
    with torch.no_grad():
        output = self._eval_model.forward(data, mode='compute_actor')
    if self._cuda:
        output = to_device(output, 'cpu')
    output = default_decollate(output)
    return {i: d for i, d in zip(data_id, output)}
```

Sources:
- [ding/policy/ppo.py:542-576](ding/policy/ppo.py:542-576)
- [ding/policy/sac.py:496-556](ding/policy/sac.py:496-556)

## Policy Models and Templates

The Policy System in DI-engine uses a variety of model templates based on the requirements of different algorithms. These templates provide the neural network architecture for the policy.

```mermaid
classDiagram
    class ModelRegistry {
        +register()
        +build()
    }
    
    ModelRegistry --> DQN
    ModelRegistry --> VAC
    ModelRegistry --> QAC
    ModelRegistry --> QMIX
    ModelRegistry --> DRQN
    
    class DQN {
        +encoder
        +head
        +forward()
    }
    
    class VAC {
        +encoder
        +actor_head
        +critic_head
        +forward()
    }
    
    class QAC {
        +actor_encoder
        +critic_encoder
        +actor_head
        +critic_head
        +forward()
    }
    
    class QMIX {
        +q_network
        +mixer
        +forward()
    }
    
    class DRQN {
        +encoder
        +head
        +rnn
        +forward()
    }
    
    DQN <|-- C51DQN
    DQN <|-- QRDQN
    DQN <|-- BDQ
    
    class C51DQN {
        +distribution_head
    }
    
    class QRDQN {
        +quantile_head
    }
    
    class BDQ {
        +branching_head
    }
```

Sources:
- [ding/model/template/q_learning.py:12-133](ding/model/template/q_learning.py:12-133)
- [ding/model/template/qac.py:12-193](ding/model/template/qac.py:12-193)
- [ding/model/template/qmix.py:101-279](ding/model/template/qmix.py:101-279)

The policy can request a specific model via the `default_model` method, which returns the model name and import path:

```python
def default_model(self) -> Tuple[str, List[str]]:
    if self._cfg.multi_agent:
        return 'mavac', ['ding.model.template.mavac']
    else:
        return 'vac', ['ding.model.template.vac']
```

Sources:
- [ding/policy/ppo.py:95-115](ding/policy/ppo.py:95-115)
- [ding/policy/sac.py:111-122](ding/policy/sac.py:111-122)
- [ding/policy/r2d2.py:148-161](ding/policy/r2d2.py:148-161)

## Policy Monitoring and Visualization

Policies in DI-engine provide a method to monitor training statistics which are then used for logging and visualization. The `_monitor_vars_learn` method returns a list of variable names that should be logged during training:

```python
def _monitor_vars_learn(self) -> List[str]:
    variables = super()._monitor_vars_learn() + [
        'policy_loss',
        'value_loss',
        'entropy_loss',
        'adv_max',
        'adv_mean',
        'approx_kl',
        'clipfrac',
        'value_max',
        'value_mean',
    ]
    if self._action_space == 'continuous':
        variables += ['mu_mean', 'sigma_mean', 'sigma_grad', 'act']
    return variables
```

Sources:
- [ding/policy/ppo.py:578-599](ding/policy/ppo.py:578-599)

## Policy State Management

Policies in DI-engine manage their internal state using `_state_dict_learn` and `_load_state_dict_learn` methods. These methods are responsible for saving and loading the policy's learning state, including model parameters and optimizer states:

```python
def _state_dict_learn(self) -> Dict[str, Any]:
    ret = {
        'model': self._learn_model.state_dict(),
        'target_model': self._target_model.state_dict(),
        'optimizer_q': self._optimizer_q.state_dict(),
        'optimizer_policy': self._optimizer_policy.state_dict(),
    }
    if self._auto_alpha:
        ret.update({'optimizer_alpha': self._alpha_optim.state_dict()})
    return ret

def _load_state_dict_learn(self, state_dict: Dict[str, Any]) -> None:
    self._learn_model.load_state_dict(state_dict['model'])
    self._target_model.load_state_dict(state_dict['target_model'])
    self._optimizer_q.load_state_dict(state_dict['optimizer_q'])
    self._optimizer_policy.load_state_dict(state_dict['optimizer_policy'])
    if self._auto_alpha:
        self._alpha_optim.load_state_dict(state_dict['optimizer_alpha'])
```

Sources:
- [ding/policy/sac.py:349-383](ding/policy/sac.py:349-383)

## Conclusion

The Policy System in DI-engine provides a flexible and extensible framework for implementing a wide range of reinforcement learning algorithms. By separating the policy into different operational modes (learn, collect, eval) and defining clear interfaces for interaction with other components, DI-engine makes it easy to implement new algorithms and integrate them with the rest of the framework.

The system supports various types of reinforcement learning algorithms, from value-based methods like DQN to policy gradient methods like PPO and actor-critic methods like SAC. It also supports both single-agent and multi-agent settings, making it a versatile tool for reinforcement learning research and applications.

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/policy/ppo.py](ding/policy/ppo.py)
- [ding/rl_utils/a2c.py](ding/rl_utils/a2c.py)
- [ding/rl_utils/acer.py](ding/rl_utils/acer.py)
- [ding/rl_utils/adder.py](ding/rl_utils/adder.py)
- [ding/rl_utils/beta_function.py](ding/rl_utils/beta_function.py)
- [ding/rl_utils/coma.py](ding/rl_utils/coma.py)
- [ding/rl_utils/exploration.py](ding/rl_utils/exploration.py)
- [ding/rl_utils/gae.py](ding/rl_utils/gae.py)
- [ding/rl_utils/isw.py](ding/rl_utils/isw.py)
- [ding/rl_utils/ppg.py](ding/rl_utils/ppg.py)
- [ding/rl_utils/retrace.py](ding/rl_utils/retrace.py)
- [ding/rl_utils/td.py](ding/rl_utils/td.py)
- [ding/rl_utils/tests/test_retrace.py](ding/rl_utils/tests/test_retrace.py)
- [ding/rl_utils/upgo.py](ding/rl_utils/upgo.py)
- [ding/rl_utils/vtrace.py](ding/rl_utils/vtrace.py)

</details>



This wiki page provides a detailed explanation of Policy Gradient methods implemented in DI-engine. Policy Gradient methods are a family of reinforcement learning algorithms that directly optimize policy parameters by computing gradients of expected returns. Unlike value-based methods (covered in [Value-Based Methods](#4.2)), policy gradient methods directly parameterize the policy and update it using gradient ascent.

## 1. Overview of Policy Gradient Methods

Policy Gradient methods work by parameterizing the policy πθ(a|s) with parameters θ and updating these parameters in the direction of greater expected returns. The fundamental policy gradient theorem provides the mathematical foundation:

∇θJ(θ) = E[∇θ log πθ(a|s) · Q(s,a)]

In DI-engine, several policy gradient methods are implemented, with Proximal Policy Optimization (PPO) being the primary and most complete implementation.

Sources:
- [ding/policy/ppo.py:18-600]()
- [ding/rl_utils/gae.py:5-71]()

## 2. Architecture 

Policy gradient methods in DI-engine follow a component-based architecture that separates policies, models, and utilities.

```mermaid
flowchart TD
    subgraph "Policy Gradient System"
        BasePolicy["BasePolicy"]
        PPOPolicy["PPOPolicy"]
        PPOPGPolicy["PPOPGPolicy (Pure Policy Gradient)"]
        
        BasePolicy --> PPOPolicy
        BasePolicy --> PPOPGPolicy
    end
    
    subgraph "Model Components"
        VAC["VAC (Value Actor-Critic)"]
        PG["PG (Policy Gradient)"]
        EncoderHead["Encoder + Actor/Critic Heads"]
        
        VAC --> EncoderHead
        PG --> EncoderHead
    end
    
    subgraph "Utility Components"
        GAE["GAE (Generalized Advantage Estimation)"]
        PPO_ERROR["PPO Error Calculation"]
        TD_Error["TD Error"]
    end
    
    PPOPolicy --> VAC
    PPOPGPolicy --> PG
    PPOPolicy --> GAE
    PPOPolicy --> PPO_ERROR
```

Sources:
- [ding/policy/ppo.py:18-114]()
- [ding/policy/ppo.py:602-716]()

## 3. PPO (Proximal Policy Optimization)

Proximal Policy Optimization (PPO) is the main policy gradient implementation in DI-engine. It uses a clipped objective function to ensure stable policy updates.

### 3.1 Key Features

- Supports discrete, continuous, and hybrid action spaces
- On-policy algorithm with stable learning characteristics
- Uses clipping to constrain policy updates
- Incorporates Generalized Advantage Estimation (GAE)
- Supports value normalization
- Implements entropy regularization

### 3.2 PPO Architecture and Workflow

```mermaid
flowchart TD
    subgraph "PPOPolicy"
        direction TB
        Init["Initialize"]
        Learn["Learn Mode\n_forward_learn()"]
        Collect["Collect Mode\n_forward_collect()"]
        Eval["Eval Mode\n_forward_eval()"]
        
        Init --> Learn
        Init --> Collect
        Init --> Eval
        
        subgraph "Learn Mode Components"
            direction LR
            ComputeAdv["Compute Advantages"]
            PolicyUpdate["Policy Update"]
            ValueUpdate["Value Update"]
            EntropyReg["Entropy Regularization"]
            
            ComputeAdv --> PolicyUpdate
            PolicyUpdate --> ValueUpdate
            ValueUpdate --> EntropyReg
        end
        
        Learn --> ComputeAdv
    end
    
    subgraph "Model Wrappers"
        MultiSample["Multinomial Sample\n(Discrete Actions)"]
        ReparamSample["Reparameterization Sample\n(Continuous Actions)"]
        HybridSample["Hybrid Sample"]
        ArgmaxSample["Argmax Sample\n(Evaluation)"]
    end
    
    Collect --> MultiSample
    Collect --> ReparamSample
    Collect --> HybridSample
    Eval --> ArgmaxSample
```

Sources:
- [ding/policy/ppo.py:18-600]()
- [ding/policy/ppo.py:117-361]() (Learn mode)
- [ding/policy/ppo.py:365-393]() (Collect mode)
- [ding/policy/ppo.py:520-576]() (Eval mode)

### 3.3 PPO Configuration

PPO in DI-engine offers extensive configuration options:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `type` | Policy type | `'ppo'` |
| `cuda` | Whether to use CUDA | `False` |
| `on_policy` | Whether the algorithm is on-policy | `True` |
| `action_space` | Action space type | `'discrete'` |
| `recompute_adv` | Whether to recompute advantages | `True` |
| `learn.epoch_per_collect` | Number of epochs per data collection | `10` |
| `learn.batch_size` | Batch size for training | `64` |
| `learn.learning_rate` | Learning rate | `3e-4` |
| `learn.value_weight` | Loss weight of value network | `0.5` |
| `learn.entropy_weight` | Loss weight of entropy regularization | `0.0` |
| `learn.clip_ratio` | PPO clip ratio | `0.2` |
| `learn.adv_norm` | Whether to normalize advantages | `True` |
| `collect.unroll_len` | Unroll length for data collection | `1` |
| `collect.discount_factor` | Discount factor (gamma) | `0.99` |
| `collect.gae_lambda` | GAE lambda factor | `0.95` |

Sources:
- [ding/policy/ppo.py:24-93]()

## 4. Advantage Estimation

Accurate advantage estimation is crucial for policy gradient methods. DI-engine implements Generalized Advantage Estimation (GAE), which balances bias and variance in advantage estimates.

### 4.1 GAE Implementation

The GAE calculation combines one-step TD errors with a decay parameter (lambda) to balance between Monte Carlo returns and TD estimates:

```mermaid
flowchart LR
    subgraph "GAE Calculation"
        direction TB
        Values["State Values V(s)"]
        NextValues["Next State Values V(s')"]
        Rewards["Rewards r"]
        Dones["Done Flags"]
        
        Values --> Delta["δt = rt + γV(s't) - V(st)"]
        NextValues --> Delta
        Rewards --> Delta
        Dones --> Delta
        
        Delta --> Advantage["At = δt + γλAt+1"]
    end
```

Sources:
- [ding/rl_utils/gae.py:25-70]()
- [ding/rl_utils/adder.py:20-94]()

## 5. Action Space Support

PPO in DI-engine supports multiple types of action spaces through different model wrappers:

### 5.1 Discrete Action Spaces

For discrete action spaces, PPO uses:
- `multinomial_sample` wrapper in collect mode (exploration)
- `argmax_sample` wrapper in eval mode (exploitation)

### 5.2 Continuous Action Spaces

For continuous action spaces, PPO uses:
- `reparam_sample` wrapper in collect mode
- `deterministic_sample` wrapper in eval mode

### 5.3 Hybrid Action Spaces

For hybrid action spaces (combining discrete and continuous actions), PPO uses:
- `hybrid_reparam_multinomial_sample` wrapper

```mermaid
flowchart TD
    subgraph "PPO Action Space Handling"
        ActionSpace["action_space parameter"]
        ActionSpace -->|"discrete"| DiscreteAction
        ActionSpace -->|"continuous"| ContinuousAction
        ActionSpace -->|"hybrid"| HybridAction
        
        DiscreteAction -->|"collect mode"| MultinomialSample["multinomial_sample wrapper"]
        DiscreteAction -->|"eval mode"| ArgmaxSample["argmax_sample wrapper"]
        
        ContinuousAction -->|"collect mode"| ReparamSample["reparam_sample wrapper"]
        ContinuousAction -->|"eval mode"| DeterministicSample["deterministic_sample wrapper"]
        
        HybridAction -->|"collect/eval mode"| HybridWrapper["hybrid_reparam_multinomial_sample wrapper"]
    end
```

Sources:
- [ding/policy/ppo.py:382-389]() (Collect mode)
- [ding/policy/ppo.py:531-538]() (Eval mode)

## 6. PPO Training Process

The PPO training process follows these steps:

1. **Data Collection**: Collect trajectories using the current policy
2. **Advantage Calculation**: Compute advantages using GAE
3. **Policy Update**: Update the policy with the clipped objective
4. **Value Function Update**: Update the value function
5. **Repeat**: Collect new data and continue the process

```mermaid
sequenceDiagram
    participant Collector
    participant PPOPolicy
    participant GAE
    participant Model
    
    Collector->>PPOPolicy: Collect trajectories
    PPOPolicy->>Collector: Return actions (stochastic sampling)
    Collector->>PPOPolicy: Forward collected data for learning
    PPOPolicy->>GAE: Compute advantages
    GAE->>PPOPolicy: Return advantage estimates
    
    loop For epoch_per_collect epochs
        PPOPolicy->>Model: Forward pass with observations
        Model->>PPOPolicy: Return logits, values
        PPOPolicy->>PPOPolicy: Compute policy loss with clipping
        PPOPolicy->>PPOPolicy: Compute value loss
        PPOPolicy->>PPOPolicy: Compute entropy loss
        PPOPolicy->>PPOPolicy: Update network weights
    end
```

Sources:
- [ding/policy/ppo.py:203-363]() (Forward learn method)
- [ding/rl_utils/gae.py:25-70]() (GAE calculation)

## 7. Pure Policy Gradient Variant (PPO-PG)

DI-engine also implements a pure policy gradient variant of PPO that doesn't use a value function. This variant is simpler but may be less sample-efficient than the full PPO algorithm.

### 7.1 Key Differences from PPO

- No value network - only a policy network
- Simpler implementation
- Uses reinforcement signal directly rather than advantage estimates

Sources:
- [ding/policy/ppo.py:602-716]() (PPOPGPolicy implementation)

## 8. Additional Policy Gradient Utilities

DI-engine includes several utility functions for policy gradient methods:

| Utility | Description | File |
|---------|-------------|------|
| GAE | Generalized Advantage Estimation | `ding/rl_utils/gae.py` |
| A2C | Advantage Actor-Critic implementation | `ding/rl_utils/a2c.py` |
| V-trace | V-trace estimation for off-policy correction | `ding/rl_utils/vtrace.py` |
| ACER | Actor-Critic with Experience Replay utilities | `ding/rl_utils/acer.py` |
| PPG | Phasic Policy Gradient utilities | `ding/rl_utils/ppg.py` |

Sources:
- [ding/rl_utils/gae.py:1-71]()
- [ding/rl_utils/vtrace.py:1-212]()
- [ding/rl_utils/acer.py:1-124]()
- [ding/rl_utils/a2c.py:1-88]()
- [ding/rl_utils/ppg.py:1-69]()

## 9. Conclusion

Policy Gradient methods, particularly PPO, are a core part of DI-engine's reinforcement learning toolkit. The implementation is flexible, supporting various action spaces and providing numerous configuration options. By separating the policy, model, and utility components, DI-engine achieves a modular design that allows for easy extension and customization.

For more information on other reinforcement learning algorithms implemented in DI-engine, see [Value-Based Methods](#4.2) and [Actor-Critic Methods](#4.3).

---

# Page: Value-Based Methods

# Value-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/config/config.py](ding/config/config.py)
- [ding/entry/cli.py](ding/entry/cli.py)
- [ding/entry/serial_entry_dqfd.py](ding/entry/serial_entry_dqfd.py)
- [ding/entry/tests/test_serial_entry_dqfd.py](ding/entry/tests/test_serial_entry_dqfd.py)
- [ding/model/template/collaq.py](ding/model/template/collaq.py)
- [ding/model/template/coma.py](ding/model/template/coma.py)
- [ding/model/template/q_learning.py](ding/model/template/q_learning.py)
- [ding/model/template/qmix.py](ding/model/template/qmix.py)
- [ding/model/template/qtran.py](ding/model/template/qtran.py)
- [ding/model/template/wqmix.py](ding/model/template/wqmix.py)
- [ding/policy/dqfd.py](ding/policy/dqfd.py)
- [ding/policy/ngu.py](ding/policy/ngu.py)
- [ding/policy/r2d2.py](ding/policy/r2d2.py)
- [ding/policy/r2d2_collect_traj.py](ding/policy/r2d2_collect_traj.py)
- [ding/policy/r2d3.py](ding/policy/r2d3.py)
- [ding/rl_utils/tests/test_td.py](ding/rl_utils/tests/test_td.py)
- [dizoo/atari/config/serial/pong/pong_dqfd_config.py](dizoo/atari/config/serial/pong/pong_dqfd_config.py)
- [dizoo/atari/config/serial/qbert/qbert_dqfd_config.py](dizoo/atari/config/serial/qbert/qbert_dqfd_config.py)
- [dizoo/atari/config/serial/spaceinvaders/spaceinvaders_dqfd_config.py](dizoo/atari/config/serial/spaceinvaders/spaceinvaders_dqfd_config.py)
- [dizoo/box2d/lunarlander/config/lunarlander_dqfd_config.py](dizoo/box2d/lunarlander/config/lunarlander_dqfd_config.py)
- [dizoo/classic_control/cartpole/config/__init__.py](dizoo/classic_control/cartpole/config/__init__.py)
- [dizoo/classic_control/cartpole/config/cartpole_dqfd_config.py](dizoo/classic_control/cartpole/config/cartpole_dqfd_config.py)

</details>



Value-based methods are a fundamental category of reinforcement learning algorithms that focus on estimating the value function of states or state-action pairs. These methods form the foundation for many successful deep reinforcement learning approaches. This page documents the value-based algorithms implemented in DI-engine, including DQN and its variants, distributional RL methods, recurrent approaches, and multi-agent extensions.

For information about other RL algorithm categories such as policy-based methods, see [Policy Gradient Methods](#4.1) and [Actor-Critic Methods](#4.3).

## Core Concepts

Value-based methods revolve around estimating either the state-value function (V-function) or the action-value function (Q-function):

- **State-Value Function (V)**: Represents the expected return when starting in state s and following a policy π.
- **Action-Value Function (Q)**: Represents the expected return when starting in state s, taking action a, and then following policy π.

These methods frequently use the Bellman equation to iteratively update value estimates and typically employ Temporal Difference (TD) learning to bootstrap from subsequent states.

The algorithms in DI-engine implement various Deep Q-Learning approaches, which combine Q-learning with deep neural networks to handle high-dimensional state spaces.

```mermaid
flowchart LR
    subgraph "Value-Based Methods Overview"
        A["Environment"] --> |"State s"|B["Agent (Neural Network)"]
        B --> |"Action a"|A
        B --> C["Value Functions"]
        C --> |"Updates"|B
        
        subgraph "C: Value Functions"
            V["V(s): State Value"] 
            Q["Q(s,a): Action Value"]
            D["Distributional Value Functions"]
        end
    end
```

Sources: [ding/model/template/q_learning.py:14-133](), [ding/rl_utils/tests/test_td.py:1-10]()

## Algorithm Hierarchy

DI-engine implements a diverse range of value-based methods, organized in the following hierarchy:

```mermaid
flowchart TD
    VB["Value-Based Methods"]
    
    VB --> StdQL["Standard Q-Learning"]
    VB --> DistRL["Distributional RL"]
    VB --> RecRL["Recurrent RL"]
    VB --> MARL["Multi-Agent RL"]
    VB --> IM["Imitation Methods"]
    
    StdQL --> DQN["DQN"]
    StdQL --> DDQN["Double DQN"]
    StdQL --> DuelingDQN["Dueling DQN"]
    StdQL --> Rainbow["Rainbow DQN"]
    StdQL --> BDQ["Branching DQN (BDQ)"]
    StdQL --> SQL["Soft Q-Learning (SQL)"]
    
    DistRL --> C51["C51 DQN"]
    DistRL --> QRDQN["QR-DQN"]
    DistRL --> IQN["IQN"]
    DistRL --> FQF["FQF"]
    
    RecRL --> R2D2["R2D2"]
    RecRL --> NGU["Never Give Up (NGU)"]
    
    MARL --> QMIX["QMIX"]
    MARL --> CollaQ["CollaQ"]
    MARL --> QTRAN["QTRAN"]
    MARL --> WQMIX["WQMIX"]
    
    IM --> DQFD["DQN from Demonstrations (DQFD)"]
    IM --> R2D3["R2D3"]
```

Sources: [ding/model/template/q_learning.py](), [ding/model/template/qmix.py](), [ding/policy/r2d2.py](), [ding/policy/dqfd.py](), [ding/model/template/collaq.py](), [ding/model/template/qtran.py](), [ding/model/template/wqmix.py]()

## DQN and Variants

### Deep Q-Network (DQN)

DQN combines Q-learning with deep neural networks to handle high-dimensional state spaces. Key innovations include:
1. Experience replay to break correlations in the training data
2. Target network to stabilize learning

The basic DQN architecture in DI-engine:

```mermaid
classDiagram
    class DQN {
        +__init__(obs_shape, action_shape, encoder_hidden_size_list, dueling, etc)
        +forward(x) Dict
        -encoder: FCEncoder/ConvEncoder
        -head: DiscreteHead/DuelingHead
    }
    
    class FCEncoder {
        +forward(x)
    }
    
    class ConvEncoder {
        +forward(x)
    }
    
    class DiscreteHead {
        +forward(x)
    }
    
    class DuelingHead {
        +forward(x)
    }
    
    DQN --> FCEncoder
    DQN --> ConvEncoder
    DQN --> DiscreteHead
    DQN --> DuelingHead
```

Sources: [ding/model/template/q_learning.py:12-133]()

### Dueling DQN

Dueling DQN separates the Q-function into two components:
- Value stream: Estimates the state value V(s)
- Advantage stream: Estimates the advantage A(s,a) of each action

This decomposition allows the network to learn which states are valuable without learning the effect of each action for those states.

DI-engine implements Dueling architecture as a head option in the DQN model:

```python
# Dueling architecture can be enabled in configuration:
dueling=True  # Enables DuelingHead instead of DiscreteHead
```

Sources: [ding/model/template/q_learning.py:49-50](), [ding/model/template/q_learning.py:80-83]()

### Branching DQN (BDQ)

BDQ extends DQN to handle action spaces that can be decomposed into multiple independent sub-actions. This is useful for problems with factorized action spaces where different action dimensions can be considered separately.

Sources: [ding/model/template/q_learning.py:136-228]()

## Distributional RL Methods

Distributional RL methods model the entire distribution of returns rather than just the expected value, capturing the uncertainty and variance in outcomes.

### C51 (Categorical 51 DQN)

C51 approximates the return distribution using a discrete set of atoms (51 by default). It learns the probability masses assigned to each atom.

```mermaid
flowchart LR
    subgraph "C51 DQN Architecture"
        Input["Observation"] --> Encoder["Encoder"]
        Encoder --> Head["Distribution Head"]
        Head --> Output["Distribution Output <br>(51 atoms per action)"]
    end
```

Sources: [ding/model/template/q_learning.py:231-358]()

### QR-DQN (Quantile Regression DQN)

QR-DQN approximates the return distribution through quantile regression, representing the distribution through a fixed set of quantiles.

Sources: [ding/model/template/q_learning.py:361-467]()

### IQN (Implicit Quantile Networks)

IQN extends QR-DQN by implicitly representing quantiles through a learned mapping from sampled quantile values to distributional outputs.

Sources: [ding/model/template/q_learning.py:470-581]()

### FQF (Fully Parameterized Quantile Function)

FQF improves upon IQN by learning the quantile fractions rather than sampling them randomly, focusing computational resources on the most important parts of the distribution.

Sources: [ding/model/template/q_learning.py:584-699]()

## Recurrent Approaches

### R2D2 (Recurrent Replay Distributed DQN)

R2D2 extends DQN to handle partial observability by incorporating recurrent neural networks. It introduces techniques for effective experience replay with RNNs, including:
- Burn-in mechanism: To initialize the hidden state
- Stored hidden states: To maintain consistency in sequence processing

```mermaid
flowchart TD
    subgraph "R2D2 Architecture"
        Input["Observation Sequence"] --> BurninObs["Burnin Observation Sequence"]
        Input --> MainObs["Main Observation Sequence"]
        Input --> TargetObs["Target Observation Sequence"]
        
        BurninObs --> LearnModel["Learn Model (DRQN)"]
        BurninObs --> TargetModel["Target Model (DRQN)"]
        
        LearnModel --> |"Hidden State"|MainModelForward["Learn Model Forward"]
        TargetModel --> |"Hidden State"|TargetModelForward["Target Model Forward"]
        
        MainObs --> MainModelForward
        TargetObs --> TargetModelForward
        
        MainModelForward --> QValues["Q-Values"]
        TargetModelForward --> TargetQValues["Target Q-Values"]
        
        QValues --> TDLoss["TD Loss"]
        TargetQValues --> TDLoss
    end
```

Sources: [ding/policy/r2d2.py:62-146](), [ding/policy/r2d2.py:148-212]()

### Never Give Up (NGU)

NGU extends intrinsic motivation with episodic novelty and RNN state representation, using R2D2 as its base. It encourages exploration in sparse reward environments.

Sources: [ding/policy/ngu.py]()

## Learning from Demonstrations

### DQFD (DQN from Demonstrations)

DQFD accelerates DQN learning by incorporating expert demonstrations. It adds:
1. A supervised large-margin classification loss
2. Expert data prioritization in the replay buffer
3. A combined loss that balances RL and imitation objectives

```mermaid
flowchart LR
    subgraph "DQFD Training Process"
        ExpertData["Expert Demonstrations"] --> Buffer["Prioritized Replay Buffer"]
        AgentData["Agent Experiences"] --> Buffer
        
        Buffer --> Batch["Sample Batch"]
        Batch --> Loss["Combined Loss"]
        
        subgraph "Loss Components"
            TDLoss["1-step TD Loss"]
            NStepLoss["n-step TD Loss"]
            SupervisedLoss["Supervised Margin Loss"]
            L2Loss["L2 Regularization"]
        end
        
        Loss --> ModelUpdate["Update Model"]
        ModelUpdate --> ImprovedPolicy["Improved Policy"]
    end
```

Sources: [ding/policy/dqfd.py:18-252](), [ding/entry/serial_entry_dqfd.py:19-124]()

### R2D3 (R2D2 from Demonstrations)

R2D3 combines R2D2 with learning from demonstrations, similar to how DQFD extends DQN. It's effective for complex partially observable environments where expert guidance can significantly accelerate learning.

Sources: [ding/policy/r2d3.py]()

## Multi-Agent RL Methods

### QMIX

QMIX is a value-based multi-agent RL algorithm that learns a centralized but factorizable joint action-value function. It uses a mixing network that monotonically combines per-agent Q-values into a global Q-value.

```mermaid
flowchart TD
    subgraph "QMIX Architecture"
        AgentObs["Agent Observations"] --> AgentNets["Agent Networks (DRQN)"]
        AgentNets --> AgentQValues["Agent Q-Values"]
        
        GlobalState["Global State"] --> HyperNetworks["Hypernetworks"]
        HyperNetworks --> MixerWeights["Mixer Network Weights"]
        
        AgentQValues --> Mixer["Mixer Network"]
        MixerWeights --> Mixer
        
        Mixer --> JointQValue["Joint Q-Value"]
    end
```

Sources: [ding/model/template/qmix.py:14-98](), [ding/model/template/qmix.py:101-280]()

### CollaQ (Collaborative Q-Learning)

CollaQ enhances multi-agent Q-learning with attention mechanisms that help agents focus on relevant information from other agents. It consists of:
- Q-network for joint action values
- Q-alone network for independent agent values
- Attention module for agent interaction

Sources: [ding/model/template/collaq.py:12-117](), [ding/model/template/collaq.py:209-355]()

### QTRAN

QTRAN transforms the joint action-value function to satisfy centralized-decentralized consistency without imposing QMIX's monotonicity constraint, enabling more complex coordination patterns.

Sources: [ding/model/template/qtran.py]()

### WQMIX (Weighted QMIX)

WQMIX extends QMIX by introducing a weighted projection to better capture the optimal joint action, particularly in environments where the optimal policy cannot be represented by QMIX's monotonic constraints.

Sources: [ding/model/template/wqmix.py]()

## Implementation Details

### Common Architecture Components

The value-based methods in DI-engine follow a modular design with three main components:

1. **Encoders**: Transform raw observations into feature vectors
   - `FCEncoder`: For vector state spaces
   - `ConvEncoder`: For visual observation spaces

2. **Heads**: Transform encoded features into value estimates
   - `DiscreteHead`: Standard Q-value output
   - `DuelingHead`: Separate value and advantage streams
   - `DistributionHead`: Categorical distribution for C51
   - `QRDQNHead`: Quantile outputs for QR-DQN
   - Various other specialized heads for different algorithms

3. **Model Wrappers**: Add functionality to basic models
   - `model_wrap(target)`: Creates target networks
   - `model_wrap(hidden_state)`: Manages RNN state
   - `model_wrap(argmax_sample)`: Action selection logic

Sources: [ding/model/template/q_learning.py:67-74](), [ding/model/template/q_learning.py:86-103]()

### Temporal Difference Learning

DI-engine implements various TD learning mechanisms with a unified interface:

```mermaid
flowchart LR
    subgraph "TD Learning Update Flow"
        Data["Experience Data"] --> TDData["TD Data Preparation"]
        TDData --> TDError["TD Error Calculation"]
        TDError --> Loss["Loss Computation"]
        Loss --> Backprop["Backpropagation"]
        Backprop --> ModelUpdate["Model Update"]
    end
```

Key TD learning functions include:
- `q_nstep_td_error`: N-step TD learning for DQN
- `q_nstep_td_error_with_rescale`: With value rescaling for better stability
- `dist_nstep_td_error`: For distributional RL methods
- `qrdqn_nstep_td_error`, `iqn_nstep_td_error`, `fqf_nstep_td_error`: For respective algorithms
- `dqfd_nstep_td_error`: Includes demonstration loss components

Sources: [ding/rl_utils/tests/test_td.py:12-246]()

## Configuration and Usage

### Basic Configuration Structure

Value-based methods in DI-engine share a common configuration structure:

```python
config = dict(
    exp_name='experiment_name',
    env=dict(
        # Environment settings
        collector_env_num=8,
        evaluator_env_num=8,
        n_evaluator_episode=8,
        stop_value=200,  # Target performance threshold
    ),
    policy=dict(
        # Algorithm settings
        cuda=True,
        model=dict(
            obs_shape=8,
            action_shape=4,
            encoder_hidden_size_list=[512, 64],
            dueling=True,
        ),
        nstep=3,
        discount_factor=0.97,
        learn=dict(
            # Learning process settings
            batch_size=64,
            learning_rate=0.001,
            target_update_freq=100,
        ),
        collect=dict(
            # Data collection settings
            n_sample=64,
        ),
        eval=dict(
            # Evaluation settings
            evaluator=dict(eval_freq=50),
        ),
        other=dict(
            # Additional settings like exploration
            eps=dict(
                type='exp',
                start=0.95,
                end=0.1,
                decay=10000,
            ),
            replay_buffer=dict(replay_buffer_size=20000),
        ),
    ),
)
```

Sources: [dizoo/classic_control/cartpole/config/cartpole_dqfd_config.py:3-52](), [dizoo/atari/config/serial/pong/pong_dqfd_config.py:3-57]()

### Training Process

Training value-based methods follows a standard pipeline:

```mermaid
flowchart TD
    Config["Config Definition"] --> Pipeline["Serial Pipeline"]
    
    subgraph "Training Pipeline"
        Env["Create Environment"]
        Policy["Create Policy"]
        Buffer["Create Replay Buffer"]
        Collector["Create Collector"]
        Evaluator["Create Evaluator"]
        
        Pipeline --> Env
        Pipeline --> Policy
        Pipeline --> Buffer
        Pipeline --> Collector
        Pipeline --> Evaluator
        
        subgraph "Training Loop"
            Collect["Collect Experience"]
            Store["Store in Buffer"]
            Sample["Sample Batch"]
            Learn["Update Policy"]
            Evaluate["Evaluate Performance"]
            
            Collect --> Store
            Store --> Sample
            Sample --> Learn
            Learn --> Evaluate
            Evaluate --> |"Continue"|Collect
            Evaluate --> |"Done"|Return["Return Trained Policy"]
        end
    end
```

Sources: [ding/entry/cli.py:136-179](), [ding/entry/cli.py:183-224]()

## Example Configurations

DI-engine provides pre-configured examples for various environments:

### CartPole with DQN variants
```python
# CartPole with DQFD
cartpole_dqfd_config = dict(
    exp_name='cartpole_dqfd_seed0',
    env=dict(
        collector_env_num=8,
        evaluator_env_num=5,
        n_evaluator_episode=5,
        stop_value=195,
    ),
    policy=dict(
        cuda=True,
        priority=True,
        model=dict(
            obs_shape=4,
            action_shape=2,
            encoder_hidden_size_list=[128, 128, 64],
            dueling=True,
        ),
        # ... other settings
    ),
)
```

### Atari Games with Value-Based Methods
```python
# Pong with DQFD
pong_dqfd_config = dict(
    exp_name='pong_dqfd_seed0',
    env=dict(
        collector_env_num=8,
        evaluator_env_num=8,
        n_evaluator_episode=8,
        stop_value=20,
        env_id='PongNoFrameskip-v4',
        frame_stack=4,
    ),
    policy=dict(
        cuda=True,
        priority=True,
        model=dict(
            obs_shape=[4, 84, 84],
            action_shape=6,
            encoder_hidden_size_list=[128, 128, 512],
        ),
        # ... other settings
    ),
)
```

Sources: [dizoo/classic_control/cartpole/config/cartpole_dqfd_config.py:3-64](), [dizoo/atari/config/serial/pong/pong_dqfd_config.py:3-57](), [dizoo/atari/config/serial/spaceinvaders/spaceinvaders_dqfd_config.py:3-64]()

## Common Hyperparameters and Their Effects

Key hyperparameters for value-based methods include:

| Parameter | Purpose | Typical Values | Effect |
|-----------|---------|----------------|--------|
| `discount_factor` | Future reward discounting | 0.95-0.99 | Higher values emphasize long-term rewards |
| `nstep` | Number of steps for TD updates | 1-5 | Higher values trade off bias for variance |
| `target_update_freq` | Target network update frequency | 100-10000 | Higher values provide more stability but slower adaptation |
| `learning_rate` | Optimizer step size | 0.0001-0.001 | Too high: unstable, Too low: slow learning |
| `batch_size` | Training batch size | 32-512 | Larger batches: more stable but more computation |
| `prioritized` | Whether to use prioritized replay | True/False | Focuses learning on surprising transitions |
| `dueling` | Whether to use dueling architecture | True/False | Better value estimation for some environments |

Sources: [ding/policy/r2d2.py:62-146](), [ding/policy/dqfd.py:68-125](), [dizoo/classic_control/cartpole/config/cartpole_dqfd_config.py:12-51]()

## Summary

Value-based methods in DI-engine provide a comprehensive suite of algorithms for various reinforcement learning scenarios:

- **Standard DQN variants** for discrete action spaces
- **Distributional methods** (C51, QR-DQN, IQN, FQF) for capturing return uncertainty
- **Recurrent methods** (R2D2, NGU) for partial observability
- **Demonstration-based methods** (DQFD, R2D3) for accelerated learning
- **Multi-agent methods** (QMIX, CollaQ, QTRAN, WQMIX) for coordinated behaviors

These implementations follow a modular design pattern that allows for easy configuration, extension, and experimentation.

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/data/buffer/buffer.py](ding/data/buffer/buffer.py)
- [ding/data/buffer/deque_buffer_wrapper.py](ding/data/buffer/deque_buffer_wrapper.py)
- [ding/framework/middleware/tests/test_advantage_estimator.py](ding/framework/middleware/tests/test_advantage_estimator.py)
- [ding/model/template/ppg.py](ding/model/template/ppg.py)
- [ding/model/template/qac.py](ding/model/template/qac.py)
- [ding/model/template/qac_dist.py](ding/model/template/qac_dist.py)
- [ding/model/template/tests/test_qac.py](ding/model/template/tests/test_qac.py)
- [ding/policy/cql.py](ding/policy/cql.py)
- [ding/policy/sac.py](ding/policy/sac.py)
- [dizoo/classic_control/pendulum/entry/pendulum_cql_main.py](dizoo/classic_control/pendulum/entry/pendulum_cql_main.py)
- [dizoo/dmc2gym/config/dmc2gym_sac_pixel_config.py](dizoo/dmc2gym/config/dmc2gym_sac_pixel_config.py)
- [dizoo/dmc2gym/config/dmc2gym_sac_state_config.py](dizoo/dmc2gym/config/dmc2gym_sac_state_config.py)
- [dizoo/dmc2gym/entry/dmc2gym_sac_pixel_main.py](dizoo/dmc2gym/entry/dmc2gym_sac_pixel_main.py)
- [dizoo/dmc2gym/entry/dmc2gym_sac_state_main.py](dizoo/dmc2gym/entry/dmc2gym_sac_state_main.py)

</details>



Actor-Critic methods represent a fundamental family of reinforcement learning algorithms that combine policy-based and value-based approaches. This document explains the actor-critic implementations in DI-engine, focusing primarily on the Soft Actor-Critic (SAC) algorithm, its variants, and model architecture.

For information on other policy types, see [Policy Gradient Methods](#4.1) and [Value-Based Methods](#4.2).

## Introduction to Actor-Critic Methods

Actor-Critic methods integrate two key components:

1. **Actor**: A policy network that determines which actions to take in each state
2. **Critic**: A value network that evaluates the actor's policy by estimating state or state-action values

This hybrid approach combines the advantages of both policy-based and value-based methods:
- Direct policy optimization without requiring a max operation over action values
- Reduced variance in policy gradient estimates compared to pure policy gradient methods
- Effective performance in both continuous and discrete action spaces

### Actor-Critic Architecture

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        Input["Observation Input"] --> Encoder
        
        subgraph "Encoder"
            Encoder --> |"Optional"| SharedEncoder["Shared Encoder"]
            Encoder --> |"Optional"| SeparateEncoders["Separate Encoders"]
            
            SharedEncoder --> SharedFeatures["Feature Representation"]
            SeparateEncoders --> ActorFeatures["Actor Features"]
            SeparateEncoders --> CriticFeatures["Critic Features"]
            
            SharedFeatures --> ActorHead["Actor Head"]
            SharedFeatures --> CriticHead["Critic Head"]
            
            ActorFeatures --> ActorHead
            CriticFeatures --> CriticHead
        end
        
        ActorHead --> ActionOutput["Action Distribution"]
        
        action["Action (from Actor)"] --> critic_input["Critic Input"]
        obs_critic["Observation"] --> critic_input
        critic_input --> CriticHead
        
        CriticHead --> QValue["Q-Value(s)"]
    end
```

Sources:
- [ding/model/template/qac.py:13-102]()/[ding/model/template/qac.py:337-541]()
- [ding/policy/sac.py:552-680]()

## Soft Actor-Critic (SAC)

Soft Actor-Critic is an off-policy actor-critic algorithm that incorporates entropy maximization to improve exploration and robustness. SAC is particularly effective for continuous control tasks, but DI-engine also implements a discrete version.

### Key Features of SAC

- **Maximum Entropy Reinforcement Learning**: Balances exploitation and exploration by including an entropy term in the objective
- **Automatic Temperature Tuning**: Dynamically adjusts the temperature parameter to maintain a target entropy
- **Twin Critics**: Uses two Q-networks to mitigate overestimation bias (similar to TD3)
- **Off-Policy Learning**: Uses a replay buffer for sample efficiency

### SAC Algorithm Flow

```mermaid
flowchart TD
    Start["Initialize Networks:
    Actor (Policy) Network
    Critic (Q-value) Network(s)
    Target Critic Network"] --> Collect["Collect Experience
    Using Current Policy"]
    
    Collect --> Buffer["Store in
    Replay Buffer"]
    
    Buffer --> Sample["Sample Batch
    from Buffer"]
    
    Sample --> UpdateCritic["Update Critic:
    1. Predict target Q-values using target networks
    2. Add entropy bonus
    3. Compute TD error
    4. Update Q-networks"]
    
    UpdateCritic --> UpdateActor["Update Actor:
    1. Sample actions from policy
    2. Compute policy gradient using Q-values
       and entropy regularization"]
    
    UpdateActor --> UpdateAlpha["Update Temperature (α):
    1. Compute policy entropy
    2. Adjust α to maintain target entropy"]
    
    UpdateAlpha --> UpdateTarget["Soft Update 
    Target Networks"]
    
    UpdateTarget --> Iterate["Continue to 
    Next Iteration"]
    
    Iterate --> Collect
```

Sources:
- [ding/policy/sac.py:194-346]()/[ding/policy/sac.py:552-680]()

## Model Implementation

DI-engine implements actor-critic methods with two main model templates:

1. **ContinuousQAC**: For continuous action spaces (used in SAC)
2. **DiscreteQAC**: For discrete action spaces (used in DiscreteSAC)

### Model Components

```mermaid
graph TD
    subgraph "QAC Model Components"
        subgraph "Actor Network"
            actor_encoder["Actor Encoder"] --> actor_head["Actor Head"]
            actor_head --> action_output["Action Output"]
            
            subgraph "Actor Head Types"
                regression_head["Regression Head
                (DDPG/TD3)"]
                reparam_head["Reparameterization Head
                (SAC)"]
                discrete_head["Discrete Head
                (Discrete SAC)"]
            end
        end
        
        subgraph "Critic Network"
            critic_encoder["Critic Encoder"] --> critic_head["Critic Head"]
            
            subgraph "Critic Options"
                single_critic["Single Critic"]
                twin_critic["Twin Critics"]
            end
            
            critic_head --> q_values["Q-value(s)"]
        end
    end
```

Sources:
- [ding/model/template/qac.py:13-193]()/[ding/model/template/qac.py:337-541]()

### Core Model Classes

The model implementation provides several action space options:

- **Regression**: Used for deterministic policies (e.g., DDPG, TD3)
- **Reparameterization**: Used for stochastic policies with continuous actions (SAC)
- **Discrete**: Used for discrete action spaces (DiscreteSAC)

The model architecture can use either separate encoders for actor and critic or a shared encoder, which is particularly useful for image-based observations.

## SAC Implementation Details

DI-engine implements two main variants of SAC:

1. **SACPolicy**: For continuous action spaces
2. **DiscreteSACPolicy**: For discrete action spaces

### Continuous SAC

The continuous SAC implementation uses a Gaussian policy with state-dependent mean and standard deviation, leveraging the reparameterization trick for gradient computation. The critic estimates Q-values for state-action pairs.

Key components in the learning process include:

- Computing target Q-values using minimum of twin critics
- Adding entropy regularization to target values
- Updating critic networks using TD learning
- Updating the actor network using the reparameterized policy gradient
- Automatic adjustment of the entropy coefficient (alpha)

### Discrete SAC

The discrete SAC implementation adapts the SAC algorithm to discrete action spaces. It maintains the entropy regularization concept but applies it to a categorical distribution over discrete actions.

## How SAC Works in Forward Learning

```mermaid
flowchart TD
    Input["Input Batch Data"] --> Preprocess["Preprocess Data"]
    Preprocess --> QValue["1. Predict Q-value from current state-action"]
    QValue --> TargetComputation["2. Compute Target Value:
    - Sample next action from policy
    - Get Q-value from target network 
    - Subtract entropy term"]
    
    TargetComputation --> CriticLoss["3. Compute Critic Loss:
    - Compute TD error
    - Update Q-network"]
    
    CriticLoss --> PolicyEval["4. Evaluate Current Policy:
    - Sample actions from current policy
    - Estimate Q-values for these actions"]
    
    PolicyEval --> PolicyLoss["5. Compute Policy Loss:
    - Balance Q-value maximization
      with entropy maximization"]
    
    PolicyLoss --> PolicyUpdate["6. Update Policy Network"]
    
    PolicyUpdate --> AlphaLoss["7. Compute Alpha Loss:
    - Adjust temperature parameter
      based on entropy"]
    
    AlphaLoss --> AlphaUpdate["8. Update Alpha"]
    
    AlphaUpdate --> TargetUpdate["9. Soft Update Target Networks"]
    
    TargetUpdate --> Output["Return Updated Networks"]
```

Sources:
- [ding/policy/sac.py:194-347]()

## Conservative Q-Learning (CQL)

Conservative Q-Learning (CQL) extends SAC for offline reinforcement learning by adding a conservative term to the Q-function update. This prevents the overestimation of Q-values for unseen state-action pairs, which is a common issue in offline RL.

DI-engine implements CQL by building on the SAC implementation, with additional loss terms to penalize Q-values for out-of-distribution actions.

Sources:
- [ding/policy/cql.py:19-497]()

## Configuration and Usage

### Example Configuration

Here's an example configuration for SAC:

```python
sac_config = dict(
    # Policy type
    type='sac',
    # Common configuration
    cuda=True,
    on_policy=False,
    priority=False,
    # Model configuration
    model=dict(
        twin_critic=True,
        action_space='reparameterization',
    ),
    # Learning parameters
    learn=dict(
        update_per_collect=1,
        batch_size=256,
        learning_rate_q=3e-4,
        learning_rate_policy=3e-4,
        learning_rate_alpha=3e-4,
        target_theta=0.005,
        discount_factor=0.99,
        alpha=0.2,
        auto_alpha=True,
    ),
    # Collection configuration
    collect=dict(
        n_sample=1,
        unroll_len=1,
    ),
    # Replay buffer configuration
    other=dict(
        replay_buffer=dict(
            replay_buffer_size=1000000,
        ),
    ),
)
```

Sources:
- [dizoo/dmc2gym/config/dmc2gym_sac_state_config.py:3-69]()
- [dizoo/dmc2gym/config/dmc2gym_sac_pixel_config.py:4-74]()

### Usage Example

To use SAC in a DI-engine pipeline:

```python
# Create model
model = ContinuousQAC(**cfg.policy.model)

# Create replay buffer
buffer = DequeBuffer(size=cfg.policy.other.replay_buffer.replay_buffer_size)

# Create SAC policy
policy = SACPolicy(cfg.policy, model=model)

# Set up training pipeline
task.use(interaction_evaluator(cfg, policy.eval_mode, evaluator_env))
task.use(StepCollector(cfg, policy.collect_mode, collector_env))
task.use(data_pusher(cfg, buffer))
task.use(OffPolicyLearner(cfg, policy.learn_mode, buffer))
```

Sources:
- [dizoo/dmc2gym/entry/dmc2gym_sac_state_main.py:38-83]()
- [dizoo/dmc2gym/entry/dmc2gym_sac_pixel_main.py:38-84]()

## Implementation Classes

The key policy classes for actor-critic methods in DI-engine are:

| Class | Description | Action Space |
|-------|-------------|--------------|
| `SACPolicy` | Soft Actor-Critic for continuous action spaces | Continuous |
| `DiscreteSACPolicy` | Soft Actor-Critic adapted for discrete action spaces | Discrete |
| `CQLPolicy` | Conservative Q-Learning (extends SAC for offline RL) | Continuous |
| `DiscreteCQLPolicy` | Discrete version of Conservative Q-Learning | Discrete |

The model templates that support these policies:

| Class | Description | Action Space |
|-------|-------------|--------------|
| `ContinuousQAC` | Actor-critic model template for continuous action spaces | Continuous |
| `DiscreteQAC` | Actor-critic model template for discrete action spaces | Discrete |
| `QACDIST` | Distributional actor-critic model (for use with distributional critics) | Continuous/Discrete |

Sources:
- [ding/policy/sac.py:19-550]()/[ding/policy/sac.py:552-680]()
- [ding/policy/cql.py:19-497]()
- [ding/model/template/qac.py:13-193]()/[ding/model/template/qac.py:337-541]()
- [ding/model/template/qac_dist.py:9-247]()

## Summary

Actor-critic methods in DI-engine, particularly SAC, provide a powerful framework for reinforcement learning in both continuous and discrete domains. The implementation features entropy regularization for exploration, automatic temperature adjustment, and twin critics for stable learning. SAC is implemented as an off-policy algorithm that can efficiently learn from a replay buffer.

The extension to CQL enables offline reinforcement learning by adding conservative regularization to prevent overestimation of Q-values for unseen state-action pairs.

DI-engine's modular architecture allows for easy configuration and experimentation with different actor-critic variants across a wide range of environments.

---

# Page: Multi-Agent Methods

# Multi-Agent Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/model/template/collaq.py](ding/model/template/collaq.py)
- [ding/model/template/coma.py](ding/model/template/coma.py)
- [ding/model/template/q_learning.py](ding/model/template/q_learning.py)
- [ding/model/template/qmix.py](ding/model/template/qmix.py)
- [ding/model/template/qtran.py](ding/model/template/qtran.py)
- [ding/model/template/wqmix.py](ding/model/template/wqmix.py)
- [ding/policy/ngu.py](ding/policy/ngu.py)
- [ding/policy/r2d2.py](ding/policy/r2d2.py)
- [ding/policy/r2d2_collect_traj.py](ding/policy/r2d2_collect_traj.py)
- [ding/policy/r2d3.py](ding/policy/r2d3.py)

</details>



This page documents the multi-agent reinforcement learning (MARL) methods implemented in DI-engine. These methods enable training multiple cooperating agents in shared environments, addressing challenges like team coordination, credit assignment, and scalability. For information about single-agent methods like DQN or PPO, see [Value-Based Methods](#4.2) and [Policy Gradient Methods](#4.1).

## Introduction to Multi-Agent Reinforcement Learning

Multi-agent reinforcement learning involves training multiple agents that interact within the same environment. Unlike single-agent RL, agents in MARL need to consider the behavior of other agents, making the learning problem more complex.

The most common paradigm used in cooperative MARL is **Centralized Training with Decentralized Execution (CTDE)**, where agents have access to global information during training but must act based only on their local observations during execution.

```mermaid
flowchart TD
    subgraph "Multi-Agent Environment"
        A1["Agent 1"] 
        A2["Agent 2"]
        A3["Agent 3"]
        Env["Environment"]
        
        A1 <--> Env
        A2 <--> Env
        A3 <--> Env
    end
    
    subgraph "CTDE Paradigm"
        CT["Centralized Training"]
        DE["Decentralized Execution"]
        
        CT --> |"Train with\nglobal information"| DE
        DE --> |"Execute with\nlocal observations"| A1
        DE --> |"Execute with\nlocal observations"| A2
        DE --> |"Execute with\nlocal observations"| A3
    end
    
    subgraph "DI-engine Methods"
        VM["Value-Based Methods\nQMIX, WQMIX, CollaQ, QTRAN"]
        PG["Policy Gradient Methods\nCOMA"]
        
        VM --> CT
        PG --> CT
    end
```

Sources: [ding/model/template/qmix.py:101-280](), [ding/model/template/wqmix.py:80-254](), [ding/model/template/coma.py:185-276]()

## Multi-Agent Method Architecture

DI-engine implements several state-of-the-art multi-agent RL methods. The following diagram shows the core architecture of these methods within the framework:

```mermaid
classDiagram
    class BasePolicy {
        <<Interface>>
        _init_learn()
        _forward_learn()
        _init_collect()
        _forward_collect()
        _process_transition()
        _get_train_sample()
    }
    
    class QMIX {
        _q_network : DRQN
        _mixer : Mixer
        _global_state_encoder
        forward(data, single_step)
    }
    
    class Mixer {
        hyper_w_1
        hyper_w_2
        hyper_b_1
        V
        forward(agent_qs, states)
    }
    
    class WQMIX {
        _q_network : DRQN
        _q_network_star : DRQN
        _mixer : Mixer
        _mixer_star : MixerStar
        forward(data, single_step, q_star)
    }
    
    class MixerStar {
        net
        V
        forward(agent_qs, states)
    }
    
    class CollaQ {
        _q_network : DRQN
        _q_alone_network : DRQN
        _self_attention
        _mixer : Mixer
        forward(data, single_step)
    }
    
    class QTRAN {
        _q_network : DRQN
        Q
        V
        action_encoding
        forward(data, single_step)
    }
    
    class COMA {
        actor : COMAActorNetwork
        critic : COMACriticNetwork
        forward(inputs, mode)
    }
    
    class DRQN {
        <<Component>>
        encoder
        rnn
        head
        forward(inputs)
    }
    
    BasePolicy <|-- QMIX
    BasePolicy <|-- WQMIX
    BasePolicy <|-- CollaQ
    BasePolicy <|-- QTRAN
    BasePolicy <|-- COMA
    
    QMIX o-- Mixer
    QMIX o-- DRQN
    
    WQMIX o-- Mixer
    WQMIX o-- MixerStar
    WQMIX o-- DRQN
    
    CollaQ o-- DRQN
    CollaQ o-- Mixer
    
    QTRAN o-- DRQN
    
    COMA o-- COMAActorNetwork
    COMA o-- COMACriticNetwork
    
    COMAActorNetwork o-- DRQN
```

Sources: [ding/model/template/qmix.py:14-98](), [ding/model/template/qmix.py:101-280](), [ding/model/template/wqmix.py:13-77](), [ding/model/template/wqmix.py:80-254](), [ding/model/template/collaq.py:209-488](), [ding/model/template/qtran.py:14-144](), [ding/model/template/coma.py:185-276]()

## Value-Based Multi-Agent Methods

### QMIX

QMIX is a value-based CTDE method that learns a monotonic mixing network to combine individual agent Q-values into a joint team Q-value. The monotonicity constraint ensures that if an individual agent's Q-value increases, the joint Q-value also increases, enabling decentralized execution with theoretical guarantees.

```mermaid
flowchart TB
    subgraph "QMIX Architecture"
        direction TB
        
        subgraph "Agent Networks"
            A1Net["Agent 1 Q-Network (DRQN)"]
            A2Net["Agent 2 Q-Network (DRQN)"]
            A3Net["Agent 3 Q-Network (DRQN)"]
        end
        
        subgraph "Mixer Network"
            direction TB
            HyperW1["hyper_w_1\n(State → Weights)"]
            HyperB1["hyper_b_1\n(State → Biases)"]
            HyperWF["hyper_w_final\n(State → Weights)"]
            V["V(s)"]
            
            Mix1["First Layer Mixing"]
            Mix2["Final Mixing"]
            
            HyperW1 --> |"Weights (abs)"| Mix1
            HyperB1 --> |"Biases"| Mix1
            HyperWF --> |"Weights (abs)"| Mix2
            V --> |"State-Dependent Bias"| Mix2
        end
        
        A1Net --> |"Agent 1 Q-Value"| Mix1
        A2Net --> |"Agent 2 Q-Value"| Mix1
        A3Net --> |"Agent 3 Q-Value"| Mix1
        
        Mix1 --> |"Hidden Layer"| Mix2
        Mix2 --> |"Joint Q-Value"| Qtot["Q_total(s,a)"]
        
        GlobalState["Global State"] --> HyperW1
        GlobalState --> HyperB1
        GlobalState --> HyperWF
        GlobalState --> V
        
        LocalObs1["Local Obs 1"] --> A1Net
        LocalObs2["Local Obs 2"] --> A2Net
        LocalObs3["Local Obs 3"] --> A3Net
    end
```

Key components of QMIX:

1. **Individual Agent Networks**: DRQN networks that compute individual agent Q-values from local observations
2. **Mixing Network**: A state-dependent network that combines individual Q-values into a joint Q-value
3. **Hypernetworks**: Generate weights for the mixing network based on the global state

The mixing network maintains monotonicity by using absolute values for weights, ensuring ∂Q_tot/∂Q_i ≥ 0.

Sources: [ding/model/template/qmix.py:14-98](), [ding/model/template/qmix.py:101-280]()

### WQMIX (Weighted QMIX)

WQMIX extends QMIX by introducing a novel weighting scheme to improve credit assignment. It maintains two separate networks: a standard QMIX network that enforces monotonicity and an unrestricted "MixerStar" network that allows more expressive value functions.

```mermaid
flowchart TB
    subgraph "WQMIX Architecture"
        AgentQ["Agent Q-Networks (DRQN)"] --> |"Agent Q-Values"| Mixer["QMIX Mixer\n(Monotonic)"]
        AgentQ --> |"Agent Q-Values"| MixerStar["MixerStar\n(Unrestricted)"]
        
        GlobalState["Global State"] --> Mixer
        GlobalState --> MixerStar
        
        Mixer --> |"Q_tot"| Qtot["Joint Q-Value"]
        MixerStar --> |"Q_star"| Qstar["Unrestricted Q-Value"]
        
        Qtot --> |"Used for\ngreedy action\nselection"| Actions["Joint Actions"]
        Qstar --> |"Used for\nloss computation\nwith weights"| Loss["TD Loss"]
    end
```

The key innovation in WQMIX is the MixerStar network, which provides a more expressive joint action-value function without monotonicity constraints:

```python
# MixerStar in WQMIX
self.net = nn.Sequential(
    nn.Linear(self.input_dim, self.embed_dim), non_lin, 
    nn.Linear(self.embed_dim, self.embed_dim), non_lin,
    nn.Linear(self.embed_dim, self.embed_dim), non_lin, 
    nn.Linear(self.embed_dim, 1)
)
```

Sources: [ding/model/template/wqmix.py:13-77](), [ding/model/template/wqmix.py:80-254]()

### CollaQ (Collaborative Q-learning)

CollaQ enhances multi-agent coordination through attention mechanisms. It maintains two networks for each agent: a collaborative network that uses attention to focus on relevant information from other agents, and an individual network that acts independently.

```mermaid
flowchart TB
    subgraph "CollaQ Architecture"
        Obs["Agent Observations"] --> SelfFeatures["Self Features"]
        Obs --> AllyFeatures["Ally Features"]
        
        SelfFeatures --> Attention["Multi-Head Attention"]
        AllyFeatures --> Attention
        
        Attention --> |"Enhanced Observations"| QCollaborative["Collaborative Q-Network"]
        Obs --> |"Individual Features"| QAlone["Individual Q-Network"]
        
        QCollaborative --> |"Collaborative Q-Value"| MixingLayer["Q-Value Mixing"]
        QAlone --> |"Individual Q-Value"| MixingLayer
        
        MixingLayer --> |"Agent Q-Value"| AgentQ["Agent Q-Value"]
        
        AgentQ --> |"Agent Q-Values"| Mixer["Mixer Network"]
        GlobalState["Global State"] --> Mixer
        
        Mixer --> Qtot["Joint Q-Value"]
    end
```

Key components of CollaQ:

1. **Attention Module**: Processes agent observations to focus on relevant information
2. **Collaborative Q-Network**: Learns with attention-enhanced observations
3. **Individual Q-Network**: Learns with local observations only
4. **Mixing**: Combines collaborative and individual Q-values for each agent
5. **Mixer**: QMIX-style network to combine individual agent values into a joint value

Sources: [ding/model/template/collaq.py:12-117](), [ding/model/template/collaq.py:209-488]()

### QTRAN

QTRAN relaxes QMIX's monotonicity constraint by using a transformation of the joint action-value function. This allows more expressive value functions while still enabling decentralized execution.

```mermaid
flowchart TB
    subgraph "QTRAN Architecture"
        Obs["Agent Observations"] --> AgentQ["Agent Q-Networks (DRQN)"]
        
        AgentQ --> |"Agent Q-Values"| QTransform["Joint Q-Transform Network"]
        AgentQ --> |"Hidden States + Actions"| ActionEncoding["Action Encoding Network"]
        
        GlobalState["Global State"] --> QTransform
        GlobalState --> V["State Value Network V(s)"]
        
        ActionEncoding --> |"Encoded State-Action"| QTransform
        V --> |"State Value"| QTransform
        
        QTransform --> Qtot["Transformed Joint Q-Value"]
    end
```

Key components of QTRAN:

1. **Agent Networks**: DRQN networks for individual agent Q-values
2. **Action Encoding**: Encodes agent actions and hidden states
3. **Joint Q-Transform**: Transforms individual values into a joint value
4. **State Value Network**: Computes a baseline state value function

Sources: [ding/model/template/qtran.py:14-144]()

## Policy Gradient Multi-Agent Methods

### COMA (Counterfactual Multi-Agent Policy Gradients)

COMA is a policy gradient method that uses a centralized critic with a counterfactual baseline to address credit assignment. The actor networks act based on local observations, while the critic uses global information.

```mermaid
flowchart TB
    subgraph "COMA Architecture"
        subgraph "Actor Networks"
            ActorNet1["Agent 1 Actor Network"]
            ActorNet2["Agent 2 Actor Network"]
            ActorNet3["Agent 3 Actor Network"]
        end
        
        subgraph "Critic Network"
            Critic["Centralized Critic\nMLP"]
        end
        
        LocalObs1["Local Obs 1"] --> ActorNet1
        LocalObs2["Local Obs 2"] --> ActorNet2
        LocalObs3["Local Obs 3"] --> ActorNet3
        
        ActorNet1 --> |"Agent 1 Action"| Actions["Joint Actions"]
        ActorNet2 --> |"Agent 2 Action"| Actions
        ActorNet3 --> |"Agent 3 Action"| Actions
        
        GlobalState["Global State"] --> Critic
        AgentStates["Agent States"] --> Critic
        Actions --> Critic
        LastActions["Last Actions"] --> Critic
        AgentIDs["Agent IDs"] --> Critic
        
        Critic --> |"Counterfactual\nBaseline"| Advantage["Advantage Function"]
        Advantage --> |"Policy\nGradient"| PolicyUpdate["Policy Update"]
    end
```

COMA's centralized critic takes as input:
- Global state
- Agent states
- Actions of all agents
- Last actions of all agents
- Agent IDs

This rich input allows the critic to estimate the value of joint actions and compute counterfactual advantages for each agent.

Sources: [ding/model/template/coma.py:11-79](), [ding/model/template/coma.py:82-183](), [ding/model/template/coma.py:185-276]()

## Data Flow in Multi-Agent Methods

The following diagram illustrates the data flow during the forward pass of a typical multi-agent method in DI-engine:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agents as Agent Networks
    participant Mixer as Mixing Network
    participant Policy as MARL Policy
    
    Policy->>Agents: Reset hidden states
    Env->>Policy: Local observations for each agent
    Policy->>Agents: Forward local observations
    Agents->>Policy: Individual agent Q-values
    
    alt During Training (Centralized)
        Env->>Policy: Global state
        Policy->>Mixer: Forward agent Q-values and global state
        Mixer->>Policy: Joint Q-value
        Policy->>Policy: Compute loss and update networks
    else During Execution (Decentralized)
        Policy->>Policy: Select actions based on individual Q-values
    end
    
    Policy->>Env: Execute actions
    Env->>Policy: Rewards and next observations
```

Sources: [ding/model/template/qmix.py:181-258](), [ding/policy/r2d2.py:279-395]()

## Implementation Details and Integration

### Model Registration and Configuration

Multi-agent methods are registered using the MODEL_REGISTRY decorator:

```python
@MODEL_REGISTRY.register('qmix')
class QMix(nn.Module):
    # Implementation...
```

This allows them to be instantiated dynamically from configuration files in DI-engine.

### Common Components

Most multi-agent methods in DI-engine share several common components:

| Component | Purpose | Methods |
|-----------|---------|---------|
| DRQN | Recurrent agent network for individual Q-values | QMIX, WQMIX, CollaQ, QTRAN |
| Mixer | Monotonic mixing network for joint Q-values | QMIX, WQMIX, CollaQ |
| Attention Mechanisms | Enhance agent coordination | CollaQ |
| Hypernetworks | Generate state-dependent network parameters | QMIX, WQMIX |
| Centralized Critic | Compute advantages for policy gradient | COMA |

### Usage with Environment Wrappers

Multi-agent methods typically require specialized environment wrappers that expose both local observations and global state information. These environments should provide:

1. Agent-specific observations
2. Global state information
3. Team rewards
4. Action masks for valid actions

## Conclusion

DI-engine provides a comprehensive suite of multi-agent reinforcement learning methods that address the key challenges in cooperative multi-agent scenarios. The implemented methods range from value-based approaches like QMIX and WQMIX to policy gradient methods like COMA, offering flexibility for different multi-agent tasks.

The modular design allows for easy extension and customization of these methods, while the CTDE paradigm enables efficient training and deployment in complex multi-agent environments.

Sources: [ding/model/template/qmix.py](), [ding/model/template/wqmix.py](), [ding/model/template/collaq.py](), [ding/model/template/qtran.py](), [ding/model/template/coma.py]()

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/model/common/__init__.py](ding/model/common/__init__.py)
- [ding/model/common/encoder.py](ding/model/common/encoder.py)
- [ding/model/common/head.py](ding/model/common/head.py)
- [ding/model/common/utils.py](ding/model/common/utils.py)
- [ding/model/template/acer.py](ding/model/template/acer.py)
- [ding/model/template/maqac.py](ding/model/template/maqac.py)
- [ding/model/template/tests/test_maqac.py](ding/model/template/tests/test_maqac.py)
- [ding/model/template/vae.py](ding/model/template/vae.py)
- [ding/model/wrapper/model_wrappers.py](ding/model/wrapper/model_wrappers.py)
- [ding/model/wrapper/test_model_wrappers.py](ding/model/wrapper/test_model_wrappers.py)
- [ding/policy/r2d2_gtrxl.py](ding/policy/r2d2_gtrxl.py)
- [ding/torch_utils/network/__init__.py](ding/torch_utils/network/__init__.py)
- [ding/torch_utils/network/gtrxl.py](ding/torch_utils/network/gtrxl.py)
- [ding/torch_utils/network/tests/test_gtrxl.py](ding/torch_utils/network/tests/test_gtrxl.py)
- [ding/torch_utils/network/tests/test_merge.py](ding/torch_utils/network/tests/test_merge.py)
- [dizoo/classic_control/cartpole/config/cartpole_ngu_config.py](dizoo/classic_control/cartpole/config/cartpole_ngu_config.py)
- [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py](dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py)
- [dizoo/tabmwp/envs/tabmwp_env.py](dizoo/tabmwp/envs/tabmwp_env.py)
- [dizoo/tabmwp/envs/utils.py](dizoo/tabmwp/envs/utils.py)

</details>



The Model System in DI-engine provides the neural network architecture components and utilities for building, configuring, and extending reinforcement learning models. It serves as the foundation for defining the neural network structures used by policies to implement various reinforcement learning algorithms.

This page covers the core components of the Model System, how they are structured, and how they can be combined to create models for different reinforcement learning tasks. For information about how to use these models in reinforcement learning algorithms, see the [Policy System](#4).

## Core Architecture

The Model System consists of four main components:

```mermaid
graph TD
    subgraph "Model System Core Components"
        MT["Model Templates"] --- EN["Encoders"]
        MT --- HD["Heads"]
        MT --- MW["Model Wrappers"]
        
        EN --- HD
        HD --- MW
    end
    
    MT --- UT["Utility Functions"]
    
    subgraph "DI-engine Framework"
        PS["Policy System"] --- MT
    end
    
    style MT fill:none
    style EN fill:none
    style HD fill:none
    style MW fill:none
    style UT fill:none
    style PS fill:none
```

- **Encoders**: Process raw observations (like images or state vectors) into meaningful embeddings
- **Heads**: Transform embeddings into appropriate outputs (like Q-values or action probabilities)
- **Model Wrappers**: Add functionality to models without modifying their core implementation
- **Model Templates**: Pre-configured combinations of encoders and heads for common RL algorithms

The typical flow for model construction and usage is:

```mermaid
graph LR
    subgraph "Model Construction and Usage Flow"
        CONFIG["Configuration"] -->|defines| TEMPLATE["Model Template"]
        TEMPLATE -->|combines| ENCODER["Encoder"]
        TEMPLATE -->|combines| HEAD["Head"]
        ENCODER --- HEAD
        HEAD -->|wrapped by| WRAPPER["Model Wrapper(s)"]
        WRAPPER -->|used by| POLICY["Policy"]
    end
    
    style CONFIG fill:none
    style TEMPLATE fill:none
    style ENCODER fill:none
    style HEAD fill:none
    style WRAPPER fill:none
    style POLICY fill:none
```

Sources:
- [ding/model/common/__init__.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/__init__.py)
- [ding/model/wrapper/model_wrappers.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/wrapper/model_wrappers.py)
- [ding/model/common/utils.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/utils.py)

## Encoders

Encoders transform raw observations (like states or images) into embedding vectors that can be further processed by other network components. The encoder type is chosen based on the observation structure.

### Encoder Types and Structure

```mermaid
classDiagram
    class Encoder {
        <<interface>>
        +forward(observation) embedding
    }
    
    class ConvEncoder {
        +obs_shape: Sequence
        +hidden_size_list: Sequence
        +activation: nn.Module
        +kernel_size: Sequence
        +stride: Sequence
        +padding: Sequence
        +layer_norm: bool
        +norm_type: str
        +forward(x: torch.Tensor) torch.Tensor
    }
    
    class FCEncoder {
        +obs_shape: int
        +hidden_size_list: Sequence
        +res_block: bool
        +activation: nn.Module
        +norm_type: str
        +dropout: float
        +forward(x: torch.Tensor) torch.Tensor
    }
    
    class IMPALAConvEncoder {
        +obs_shape: Sequence
        +channels: Sequence
        +outsize: int
        +scale_ob: float
        +nblock: int
        +final_relu: bool
        +forward(x: torch.Tensor) torch.Tensor
    }
    
    Encoder <|-- ConvEncoder
    Encoder <|-- FCEncoder
    Encoder <|-- IMPALAConvEncoder
```

1. **ConvEncoder**: Processes 2D image observations using convolutional neural networks
   - Used for: Image-based environments (like Atari games)
   - Key parameters: Observation shape, channel sizes, kernel sizes, strides

2. **FCEncoder**: Processes 1D vector observations using fully-connected networks
   - Used for: Low-dimensional state spaces (like classic control problems)
   - Key parameters: Observation shape, hidden sizes, whether to use residual blocks

3. **IMPALAConvEncoder**: A specialized CNN encoder used in the IMPALA algorithm
   - Used for: Complex visual environments requiring scalable distributed training
   - Key parameters: Observation shape, channels, number of residual blocks

Sources:
- [ding/model/common/encoder.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/encoder.py)

### Example Usage

When creating a model configuration, you specify the encoder type and parameters based on your observation space:

```python
# For an image-based environment (ConvEncoder)
model_config = {
    'obs_shape': (4, 84, 84),  # (channel, height, width)
    'hidden_size_list': [32, 64, 64, 128],
    'activation': 'ReLU',
    'kernel_size': [8, 4, 3],
    'stride': [4, 2, 1]
}

# For a vector-based environment (FCEncoder)
model_config = {
    'obs_shape': 4,  # 4-dimensional state vector
    'hidden_size_list': [64, 64, 128],
    'activation': 'ReLU'
}
```

## Heads

Heads transform the embeddings from encoders into outputs appropriate for the RL algorithm, such as Q-values, policy logits, or value estimates. Different heads are optimized for different types of algorithms and action spaces.

### Head Types and Structure

```mermaid
classDiagram
    class Head {
        <<interface>>
        +forward(embedding) output
    }
    
    class DiscreteHead {
        +hidden_size: int
        +output_size: int
        +layer_num: int
        +activation: nn.Module
        +norm_type: str
        +forward(x: torch.Tensor) Dict
    }
    
    class DistributionHead {
        +hidden_size: int
        +output_size: int
        +n_atom: int
        +v_min: float
        +v_max: float
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    class RainbowHead {
        +hidden_size: int
        +output_size: int
        +n_atom: int
        +v_min: float
        +v_max: float
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    class QRDQNHead {
        +hidden_size: int
        +output_size: int
        +num_quantiles: int
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    class BranchingHead {
        +hidden_size: int
        +num_branches: int
        +action_bins_per_branch: int
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    Head <|-- DiscreteHead
    Head <|-- DistributionHead
    Head <|-- RainbowHead
    Head <|-- QRDQNHead
    Head <|-- BranchingHead
```

1. **DiscreteHead**: Generates Q-values or action logits for discrete action spaces
   - Used for: DQN, PPO with discrete actions
   - Output: Action logits

2. **DistributionHead**: Generates a distribution over Q-values for distributional RL
   - Used for: C51 algorithm
   - Output: Value distribution represented by atoms

3. **RainbowHead**: Combines advantages of dueling architecture and distributional RL
   - Used for: Rainbow DQN
   - Output: Value distribution with dueling architecture

4. **QRDQNHead**: Implementation for Quantile Regression DQN
   - Used for: QR-DQN algorithm
   - Output: Quantile values representing the value distribution

5. **BranchingHead**: For high-dimensional discrete action spaces with independent dimensions
   - Used for: Branching DQN
   - Output: Value function for each action dimension

Sources:
- [ding/model/common/head.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/head.py)

### Head Selection

The choice of head depends on:
1. The action space (discrete vs. continuous)
2. The reinforcement learning algorithm
3. Whether you need distributional properties

## Model Wrappers

Model wrappers extend model functionality without modifying the core implementation. They "wrap" an existing model and intercept method calls, adding behavior before or after the model's methods execute.

### Wrapper Types and Hierarchy

```mermaid
classDiagram
    class IModelWrapper {
        <<interface>>
        +__init__(model)
        +forward(*args, **kwargs)
        +reset(data_id)
    }
    
    class BaseModelWrapper {
        No additional functionality
    }
    
    class HiddenStateWrapper {
        +state_num: int
        +save_prev_state: bool
        +init_fn: Callable
        +_state: Dict
        +forward(data, data_id) Dict
        +reset(state, state_id) None
    }
    
    class ActionSamplingWrappers {
        <<group>>
        MultinomialSampleWrapper
        ArgmaxSampleWrapper
        EpsGreedySampleWrapper
        ReparamSampleWrapper
    }
    
    class TransformerWrappers {
        <<group>>
        TransformerInputWrapper
        TransformerSegmentWrapper
        TransformerMemoryWrapper
    }
    
    class ActionNoiseWrapper {
        +noise_type: str
        +noise_kwargs: Dict
        +noise_range: Dict
        +action_range: Dict
        +forward(*args, **kwargs) Dict
    }
    
    IModelWrapper <|-- BaseModelWrapper
    IModelWrapper <|-- HiddenStateWrapper
    IModelWrapper <|-- ActionSamplingWrappers
    IModelWrapper <|-- TransformerWrappers
    IModelWrapper <|-- ActionNoiseWrapper
```

1. **HiddenStateWrapper**: Maintains hidden state for RNN-based models
   - Used for: Recurrent policies (e.g., R2D2, DRQN)
   - Key feature: Manages hidden states across time steps

2. **Action Sampling Wrappers**: Implement different strategies for selecting actions
   - **ArgmaxSampleWrapper**: Selects the highest probability action (greedy)
   - **MultinomialSampleWrapper**: Samples actions based on their probabilities
   - **EpsGreedySampleWrapper**: Implements epsilon-greedy exploration
   - **ReparamSampleWrapper**: For continuous action spaces with reparameterization trick

3. **Transformer Wrappers**: Special wrappers for transformer architectures
   - **TransformerInputWrapper**: Manages input sequences for transformers
   - **TransformerSegmentWrapper**: Handles segmentation of long sequences
   - **TransformerMemoryWrapper**: Manages memory for transformer models

4. **ActionNoiseWrapper**: Adds noise to actions for exploration in continuous spaces
   - Used for: Algorithms like DDPG and TD3
   - Key feature: Supports different noise types (Gaussian, OU noise)

Sources:
- [ding/model/wrapper/model_wrappers.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/wrapper/model_wrappers.py)

### Common Wrapper Stacks

Different policies require different wrapper stacks:

```mermaid
graph LR
    subgraph "DQN Wrapper Stack"
        DQNBase["DQN Base Model"] --> ArgmaxEval["ArgmaxSampleWrapper<br>(Evaluation)"]
        DQNBase --> EpsCollect["EpsGreedySampleWrapper<br>(Collection)"]
    end
    
    subgraph "Recurrent Policy Wrapper Stack"
        RNNBase["R2D2 Base Model"] --> HiddenState["HiddenStateWrapper"]
        HiddenState --> ArgmaxEvalRNN["ArgmaxSampleWrapper<br>(Evaluation)"]
        HiddenState --> EpsCollectRNN["EpsGreedySampleWrapper<br>(Collection)"]
    end
    
    subgraph "Transformer Policy Wrapper Stack"
        TransBase["GTrXL Base Model"] --> TransInput["TransformerInputWrapper"]
        TransInput --> TransSegment["TransformerSegmentWrapper"]
        TransSegment --> TransMemory["TransformerMemoryWrapper"]
        TransMemory --> ArgmaxEvalTrans["ArgmaxSampleWrapper<br>(Evaluation)"]
    end
    
    style DQNBase fill:none
    style ArgmaxEval fill:none
    style EpsCollect fill:none
    style RNNBase fill:none
    style HiddenState fill:none
    style ArgmaxEvalRNN fill:none
    style EpsCollectRNN fill:none
    style TransBase fill:none
    style TransInput fill:none
    style TransSegment fill:none
    style TransMemory fill:none
    style ArgmaxEvalTrans fill:none
```

Wrappers are applied using the `model_wrap` function:

```python
from ding.model import model_wrap

# Create evaluation model (greedy action selection)
eval_model = model_wrap(
    model,
    wrapper_name='argmax_sample'
)

# Create collection model (epsilon-greedy exploration)
collect_model = model_wrap(
    model,
    wrapper_name='eps_greedy_sample'
)

# For recurrent models, add hidden state management
rnn_model = model_wrap(
    model,
    wrapper_name='hidden_state',
    state_num=env_num,
    save_prev_state=True
)
```

Sources:
- [ding/policy/r2d2_gtrxl.py:127-174](https://github.com/opendilab/DI-engine/blob/main/ding/policy/r2d2_gtrxl.py#L127-L174)

## Model Templates

Model templates provide pre-configured combinations of encoders and heads for common RL algorithms. They abstract away the details of constructing neural networks for specific algorithms.

### Standard Model Structure

```mermaid
graph TD
    subgraph "Standard Model Structure"
        Input["Observations"] --> Encoder["Encoder Component"]
        Encoder --> Embedding["Embedding Vector"]
        Embedding --> Head["Head Component"]
        Head --> Output["Output<br>(Q-values, Actions, etc.)"]
    end
    
    style Input fill:none
    style Encoder fill:none
    style Embedding fill:none
    style Head fill:none
    style Output fill:none
```

### Example Templates

1. **DQN Template**:
   - Encoder: ConvEncoder or FCEncoder based on observation shape
   - Head: DiscreteHead for Q-values

2. **Rainbow Template**:
   - Encoder: ConvEncoder or FCEncoder
   - Head: RainbowHead for distributional Q-values

3. **GTrXL Template** (for transformers):
   - Encoder: GTrXL network
   - Head: DiscreteHead for Q-values

4. **MAQAC Template** (Multi-Agent Q-Value Actor-Critic):
   - Encoder: Custom encoders for agent and global states
   - Heads: Separate heads for actor (DiscreteHead) and critic (DiscreteHead)

Sources:
- [ding/model/template/maqac.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/template/maqac.py)
- [ding/model/template/vae.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/template/vae.py)

## Creating and Using Models

The model system provides a flexible framework for creating and using models in reinforcement learning algorithms.

### Model Creation Process

```mermaid
graph LR
    subgraph "Model Creation Process"
        Config["Configuration Dict"] --> CreateModel["create_model Function"]
        CreateModel --> ImportModule["Import Model Module"]
        ImportModule --> BuildModel["Build Model<br>Using MODEL_REGISTRY"]
        BuildModel --> Model["Neural Network Model"]
    end
    
    style Config fill:none
    style CreateModel fill:none
    style ImportModule fill:none
    style BuildModel fill:none
    style Model fill:none
```

The `create_model` function in `ding/model/common/utils.py` is the primary entry point for creating models:

```python
from ding.model.common.utils import create_model
from easydict import EasyDict

# Define a model configuration
model_config = EasyDict({
    'import_names': ['ding.model.template.q_learning'],
    'type': 'dqn',
    'obs_shape': 4,
    'action_shape': 2,
})

# Create the model
model = create_model(model_config)
```

The model can then be wrapped for different purposes (evaluation, collection) and used in a policy.

### Integration with Policy System

The Model System integrates with the Policy System, providing the neural network components needed by policies to implement reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Policy-Model Integration"
        Config["Policy Configuration"] --> Policy["Policy Instance"]
        
        Policy --> LModel["Learn Model"]
        Policy --> CModel["Collect Model"]
        Policy --> EModel["Eval Model"]
        
        LModel --> Wrapped1["Wrapped with<br>Learning Wrappers"]
        CModel --> Wrapped2["Wrapped with<br>Collection Wrappers"]
        EModel --> Wrapped3["Wrapped with<br>Evaluation Wrappers"]
    end
    
    style Config fill:none
    style Policy fill:none
    style LModel fill:none
    style CModel fill:none
    style EModel fill:none
    style Wrapped1 fill:none
    style Wrapped2 fill:none
    style Wrapped3 fill:none
```

Source:
- [ding/model/common/utils.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/utils.py)
- [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py](https://github.com/opendilab/DI-engine/blob/main/dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py)

## Advanced Models

The Model System also supports advanced neural network architectures for specialized reinforcement learning algorithms.

### Transformer-Based Models (GTrXL)

For problems requiring long-term dependencies, DI-engine implements the Gated Transformer-XL (GTrXL) architecture:

```mermaid
graph TD
    subgraph "GTrXL Architecture"
        Input["Input Sequence"] --> PosEmbed["Positional Embedding"]
        
        PosEmbed --> GTrXLLayer1["GTrXL Layer 1"]
        GTrXLLayer1 --> GTrXLLayer2["GTrXL Layer 2"]
        GTrXLLayer2 --> GTrXLLayer3["GTrXL Layer 3"]
        
        GTrXLLayer1 -- "Memory" --> Mem1["Layer 1 Memory"]
        GTrXLLayer2 -- "Memory" --> Mem2["Layer 2 Memory"]
        GTrXLLayer3 -- "Memory" --> Mem3["Layer 3 Memory"]
        
        GTrXLLayer3 --> Output["Output Embedding"]
    end
    
    subgraph "Layer Structure"
        In["Layer Input"] --> LN1["LayerNorm"]
        LN1 --> Attention["Multi-Head Attention"]
        Attention --> GRU1["GRU Gating Unit"]
        GRU1 --> LN2["LayerNorm"]
        LN2 --> MLP["MLP"]
        MLP --> GRU2["GRU Gating Unit"]
        GRU2 --> Out["Layer Output"]
    end
    
    style Input fill:none
    style PosEmbed fill:none
    style GTrXLLayer1 fill:none
    style GTrXLLayer2 fill:none
    style GTrXLLayer3 fill:none
    style Mem1 fill:none
    style Mem2 fill:none
    style Mem3 fill:none
    style Output fill:none
    style In fill:none
    style LN1 fill:none
    style Attention fill:none
    style GRU1 fill:none
    style LN2 fill:none
    style MLP fill:none
    style GRU2 fill:none
    style Out fill:none
```

GTrXL models are used with special wrappers and configurations to effectively handle memory and sequence data.

Sources:
- [ding/torch_utils/network/gtrxl.py](https://github.com/opendilab/DI-engine/blob/main/ding/torch_utils/network/gtrxl.py)
- [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py](https://github.com/opendilab/DI-engine/blob/main/dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py)

### Multi-Agent Models

For multi-agent reinforcement learning, DI-engine provides specialized model templates like MAQAC (Multi-Agent Q-Value Actor-Critic):

```mermaid
graph TD
    subgraph "MAQAC Model Architecture"
        AgentObs["Agent Observations"] --> AgentEncoder["Agent Encoder"]
        GlobalObs["Global Observations"] --> GlobalEncoder["Global Encoder"]
        
        AgentEncoder --> ActorHead["Actor Head<br>(DiscreteHead/RegressionHead)"]
        GlobalEncoder --> CriticHead["Critic Head<br>(DiscreteHead/RegressionHead)"]
        
        ActorHead --> Actions["Actions"]
        CriticHead --> QValues["Q-Values"]
    end
    
    style AgentObs fill:none
    style GlobalObs fill:none
    style AgentEncoder fill:none
    style GlobalEncoder fill:none
    style ActorHead fill:none
    style CriticHead fill:none
    style Actions fill:none
    style QValues fill:none
```

Sources:
- [ding/model/template/maqac.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/template/maqac.py)

## Conclusion

The Model System in DI-engine provides a flexible and modular framework for creating neural network models for reinforcement learning. By combining encoders, heads, and model wrappers, users can easily configure and customize models for a wide range of reinforcement learning algorithms and environments.

Key benefits of the Model System include:
- Modular design that promotes code reuse and customization
- Pre-configured templates for common RL algorithms
- Support for advanced architectures like transformers
- Integration with the Policy System for implementing RL algorithms

For more information on how to use these models in reinforcement learning algorithms, see the [Policy System](#4) documentation.

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/model/common/__init__.py](ding/model/common/__init__.py)
- [ding/model/common/encoder.py](ding/model/common/encoder.py)
- [ding/model/common/head.py](ding/model/common/head.py)
- [ding/model/common/utils.py](ding/model/common/utils.py)
- [ding/model/template/acer.py](ding/model/template/acer.py)
- [ding/model/template/maqac.py](ding/model/template/maqac.py)
- [ding/model/template/tests/test_maqac.py](ding/model/template/tests/test_maqac.py)
- [ding/model/template/vae.py](ding/model/template/vae.py)
- [ding/torch_utils/network/__init__.py](ding/torch_utils/network/__init__.py)
- [ding/torch_utils/network/tests/test_merge.py](ding/torch_utils/network/tests/test_merge.py)

</details>



## Introduction

This page documents the model components in DI-engine's neural network system. DI-engine provides a modular architecture for building reinforcement learning models, where components can be mixed and matched to create complex architectures. The two primary types of model components are **encoders** and **heads**.

For information about how these components are assembled into complete models, see [Model Templates](#5.2). For information about model wrappers that extend component functionality, see [Model Wrappers](#5.3).

Sources: [ding/model/common/__init__.py:1-5]()

## Architecture Overview

Model components in DI-engine follow a modular design that allows for flexible composition of neural network architectures. The general structure involves encoders that process input observations into latent representations, followed by heads that transform these representations into actionable outputs (e.g., action values, action probabilities, etc.).

```mermaid
graph TD
    subgraph "Model Structure"
        Input["Input Observation"] --> Encoder
        Encoder --> LatentRepresentation["Latent Representation"]
        LatentRepresentation --> Head
        Head --> Output["Output (Actions/Values)"]
    end
    
    subgraph "Encoder Types"
        Encoder --> ConvEncoder["ConvEncoder\n(2D Images)"]
        Encoder --> FCEncoder["FCEncoder\n(1D Vectors)"]
        Encoder --> IMPALAConvEncoder["IMPALAConvEncoder\n(IMPALA-style)"]
        Encoder --> TimeEncoder["GaussianFourierProjectionTimeEncoder\n(Time Encoding)"]
    end
    
    subgraph "Head Types"
        Head --> DiscreteHead["DiscreteHead\n(Discrete Actions)"]
        Head --> DuelingHead["DuelingHead\n(Value + Advantage)"]
        Head --> DistributionHead["DistributionHead\n(Value Distributions)"]
        Head --> RainbowHead["RainbowHead\n(Rainbow DQN)"]
        Head --> OtherHeads["Other Specialized Heads\n(QRDQN, Quantile, FQF, etc.)"]
    end
```

Sources: [ding/model/common/encoder.py:14-516](), [ding/model/common/head.py:14-790]()

## Encoders

Encoders transform input observations (like images or feature vectors) into latent representations that capture relevant information for decision-making. These latent representations are then fed to heads that produce action values or probabilities.

### Encoder Types

```mermaid
classDiagram
    class nn.Module {
        +forward()
    }
    
    class ConvEncoder {
        +obs_shape
        +hidden_size_list
        +activation
        +forward(x): tensor
    }
    
    class FCEncoder {
        +obs_shape
        +activation
        +forward(x): tensor
    }
    
    class IMPALAConvEncoder {
        +scale_ob
        +channels
        +outsize
        +forward(x): tensor
    }
    
    class IMPALACnnDownStack {
        +in_channnel
        +out_channel
        +forward(x): tensor
        +output_shape(inshape): tuple
    }
    
    class IMPALACnnResidualBlock {
        +in_channnel
        +forward(x): tensor
        +residual(x): tensor
    }
    
    class GaussianFourierProjectionTimeEncoder {
        +W
        +forward(x): tensor
    }
    
    nn.Module <|-- ConvEncoder
    nn.Module <|-- FCEncoder
    nn.Module <|-- IMPALAConvEncoder
    nn.Module <|-- IMPALACnnDownStack
    nn.Module <|-- IMPALACnnResidualBlock
    nn.Module <|-- GaussianFourierProjectionTimeEncoder
    
    IMPALAConvEncoder o-- IMPALACnnDownStack : uses
    IMPALACnnDownStack o-- IMPALACnnResidualBlock : uses
```

Sources: [ding/model/common/encoder.py:14-516]()

#### ConvEncoder

The `ConvEncoder` is designed for encoding 2D image observations. It processes input images through a series of convolutional layers, optionally followed by residual blocks, and outputs a flattened feature vector.

Key characteristics:
- Input: 2D images with shape `(batch_size, channels, height, width)`
- Architecture: Convolutional layers followed by optional residual blocks
- Output: 1D feature vector with shape `(batch_size, hidden_size)`

```python
# Example usage of ConvEncoder
conv_encoder = ConvEncoder(
    obs_shape=(4, 84, 84),  # (channels, height, width)
    hidden_size_list=[32, 64, 64, 128],
    activation=nn.ReLU(),
    kernel_size=[8, 4, 3],
    stride=[4, 2, 1]
)
```

Sources: [ding/model/common/encoder.py:24-155]()

#### FCEncoder

The `FCEncoder` processes 1D vector inputs through fully connected layers. It's suitable for environments with structured or vectorized observations (like sensor readings or state vectors).

Key characteristics:
- Input: 1D vectors with shape `(batch_size, obs_shape)`
- Architecture: Fully connected layers, optionally with residual connections
- Output: 1D feature vector with shape `(batch_size, hidden_size)`

```python
# Example usage of FCEncoder
fc_encoder = FCEncoder(
    obs_shape=24,  # Dimension of observation
    hidden_size_list=[64, 64, 32],
    res_block=False,
    activation=nn.ReLU()
)
```

Sources: [ding/model/common/encoder.py:158-236]()

#### IMPALAConvEncoder

The `IMPALAConvEncoder` is a specialized encoder based on the IMPALA paper architecture. It's designed for processing image observations in IMPALA algorithm implementations.

Key characteristics:
- Input: 2D images with shape `(batch_size, channels, height, width)`
- Architecture: Series of downsampling stacks with residual connections
- Output: 1D feature vector with shape `(batch_size, outsize)`

Sources: [ding/model/common/encoder.py:390-473]()

#### GaussianFourierProjectionTimeEncoder

This encoder is used for encoding time steps in generative models like diffusion models. It uses Gaussian random features to encode time steps.

Key characteristics:
- Input: 1D time step tensor with shape `(batch_size,)`
- Output: Embedded time representation with shape `(batch_size, embed_dim)`

Sources: [ding/model/common/encoder.py:476-516]()

## Heads

Heads are components that transform encoded representations into outputs directly related to agent decision-making, such as action values, action probabilities, or value distributions.

### Head Types

```mermaid
classDiagram
    class nn.Module {
        +forward()
    }
    
    class DiscreteHead {
        +Q
        +forward(x): dict
    }
    
    class DuelingHead {
        +A
        +V
        +forward(x): dict
    }
    
    class DistributionHead {
        +Q
        +n_atom
        +v_min
        +v_max
        +forward(x): dict
    }
    
    class RainbowHead {
        +A
        +Q
        +n_atom
        +v_min
        +v_max
        +forward(x): dict
    }
    
    class QRDQNHead {
        +Q
        +num_quantiles
        +forward(x): dict
    }
    
    class QuantileHead {
        +Q
        +num_quantiles
        +forward(x): dict
        +quantile_net(quantiles): tensor
    }
    
    class FQFHead {
        +Q
        +num_quantiles
        +forward(x): dict
        +quantile_net(quantiles): tensor
    }
    
    class BranchingHead {
        +V
        +branches
        +forward(x): dict
    }
    
    nn.Module <|-- DiscreteHead
    nn.Module <|-- DuelingHead
    nn.Module <|-- DistributionHead
    nn.Module <|-- RainbowHead
    nn.Module <|-- QRDQNHead
    nn.Module <|-- QuantileHead
    nn.Module <|-- FQFHead
    nn.Module <|-- BranchingHead
```

Sources: [ding/model/common/head.py:14-790]()

#### DiscreteHead

The most basic head, which generates discrete action logits or Q-values for discrete action spaces. Used in standard Q-learning and actor-critic algorithms.

Key characteristics:
- Input: Encoded features with shape `(batch_size, hidden_size)`
- Output: Action logits with shape `(batch_size, output_size)`

```python
# Example usage of DiscreteHead
discrete_head = DiscreteHead(
    hidden_size=64,
    output_size=6,  # Number of discrete actions
    layer_num=2,
    activation=nn.ReLU()
)
```

Sources: [ding/model/common/head.py:14-83]()

#### DuelingHead

Implements the dueling architecture, which decomposes Q-values into state value and advantage functions. Used in Dueling DQN and related algorithms.

Key characteristics:
- Separate value and advantage streams
- Combines value and advantage to produce Q-values
- Helps in better state value estimation

```python
# Example usage of DuelingHead
dueling_head = DuelingHead(
    hidden_size=64,
    output_size=6,  # Number of discrete actions
    layer_num=2,
    activation=nn.ReLU()
)
```

Sources: [ding/model/common/head.py:791-870]()

#### DistributionHead

Used to generate distributions for Q-values rather than point estimates. This head is used in C51 (Categorical DQN) algorithm.

Key characteristics:
- Outputs a categorical distribution over atom values
- Supports distributional reinforcement learning
- Uses softmax to convert logits to probabilities

Sources: [ding/model/common/head.py:86-173]()

#### RainbowHead

Specialized head for Rainbow DQN, which combines several improvements to DQN including distributional RL and dueling networks.

Key characteristics:
- Combines features of DistributionHead and DuelingHead
- Outputs distributional Q-values with dueling architecture

Sources: [ding/model/common/head.py:289-390]()

#### QRDQNHead

Used in Quantile Regression DQN (QR-DQN) to output quantile values for distributional RL.

Key characteristics:
- Outputs quantile values instead of a categorical distribution
- Supports more flexible distributional representation

Sources: [ding/model/common/head.py:393-473]()

#### QuantileHead

Used in Implicit Quantile Networks (IQN) to model the state-action quantile function.

Key characteristics:
- Maps from state-actions and samples from base distributions
- More sample-efficient than QR-DQN for distributional RL

Sources: [ding/model/common/head.py:476-609]()

#### FQFHead

Used in Fully parameterized Quantile Function (FQF) to estimate adjustable quantile values for approximating return distributions.

Key characteristics:
- Learns the quantile fractions (unlike IQN which samples them)
- More expressive representation of return distributions

Sources: [ding/model/common/head.py:612-787]()

#### BranchingHead

Used for high-dimensional action spaces. Allows for a level of independence for each individual action dimension, making it suitable for environments with many degrees of freedom.

Key characteristics:
- Independently computes action-values for each action dimension
- Linear scaling with action dimensions instead of exponential

Sources: [ding/model/common/head.py:176-286]()

## Component Integration

The following diagram illustrates how encoders and heads are typically integrated within a RL model:

```mermaid
graph TD
    subgraph "Example: DQN Model"
        Input["Observation"] --> Encoder["Encoder\n(ConvEncoder/FCEncoder)"]
        Encoder --> EncodedFeatures["Encoded Features"]
        EncodedFeatures --> Head["Head\n(DiscreteHead/DuelingHead)"]
        Head --> Logits["Action Logits/Q-Values"]
        Logits --> ActionSelection["Action Selection"]
    end
    
    subgraph "Example: Actor-Critic Model"
        Input2["Observation"] --> SharedEncoder["Shared Encoder"]
        SharedEncoder --> SharedFeatures["Shared Features"]
        SharedFeatures --> ActorHead["Actor Head\n(DiscreteHead/Regression)"]
        SharedFeatures --> CriticHead["Critic Head\n(Value Estimation)"]
        ActorHead --> PolicyOutput["Policy (Action Probabilities)"]
        CriticHead --> ValueOutput["Value Estimate"]
    end
```

In practice, components are integrated using Python's object-oriented design patterns. Model templates compose encoder and head components to form complete models that implement specific RL algorithms. The following code snippet demonstrates how components are used in a typical model:

```python
# Simplified example from model templates
class RLModel(nn.Module):
    def __init__(self, obs_shape, action_shape):
        super(RLModel, self).__init__()
        # Create encoder
        self.encoder = ConvEncoder(obs_shape, hidden_size_list=[32, 64, 64, 128])
        # Create head
        self.head = DuelingHead(hidden_size=128, output_size=action_shape)
    
    def forward(self, obs):
        # Pass observation through encoder
        features = self.encoder(obs)
        # Pass features through head
        output = self.head(features)
        return output
```

Sources: [ding/model/template/maqac.py:12-222](), [ding/model/template/acer.py:10-155]()

## Component Factory and Registration

DI-engine provides a factory pattern for creating model components. The `create_model` function allows for dynamic component instantiation based on configuration.

```mermaid
graph TD
    Config["Configuration"] --> CreateModel["create_model()"]
    CreateModel --> ImportModules["Import Required Modules"]
    ImportModules --> BuildModel["MODEL_REGISTRY.build()"]
    BuildModel --> ModelInstance["Model Instance"]
```

The model registration system works as follows:
1. Model classes are registered with `MODEL_REGISTRY` using the `@MODEL_REGISTRY.register()` decorator
2. The `create_model` function takes a configuration dictionary and dynamically creates the appropriate model
3. The configuration specifies the model type, which determines which registered model to instantiate

Sources: [ding/model/common/utils.py:1-32]()

## Integration with Policy System

Model components are heavily used by the Policy System (see [Policy System](#4)) to implement various reinforcement learning algorithms.

```mermaid
graph TD
    subgraph "Policy System"
        Policy["Policy Class\n(e.g., DQNPolicy)"] --> Model["Model\n(Encoder + Head)"]
        Policy --> LearningAlgorithm["Learning Algorithm"]
        Model --> Forward["Forward Pass\n(State → Action)"]
        Model --> LearningAlgorithm
        LearningAlgorithm --> UpdateModel["Model Update"]
    end
```

Different policies use different combinations of encoders and heads:
- DQN-based policies typically use a combination of ConvEncoder/FCEncoder with DiscreteHead or DuelingHead
- Distributional RL policies use specialized heads like DistributionHead or QRDQNHead
- Actor-critic policies may use shared encoders with separate heads for actor and critic

Sources: [ding/model/template/maqac.py:12-478]()

## Summary

Model components in DI-engine provide a flexible foundation for building various reinforcement learning algorithms. By combining different encoders and heads, users can implement classic algorithms like DQN, advanced methods like Rainbow or SAC, and even custom models tailored to specific needs.

The modularity of these components enables experimentation with novel architectural variations without rewriting the entire learning framework. Components can be mixed and matched to create hybrid models or to adapt existing algorithms to new environments.

For information on how these components are assembled into complete models, see [Model Templates](#5.2).

---

# Page: Model Templates

# Model Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/model/template/collaq.py](ding/model/template/collaq.py)
- [ding/model/template/coma.py](ding/model/template/coma.py)
- [ding/model/template/q_learning.py](ding/model/template/q_learning.py)
- [ding/model/template/qmix.py](ding/model/template/qmix.py)
- [ding/model/template/qtran.py](ding/model/template/qtran.py)
- [ding/model/template/wqmix.py](ding/model/template/wqmix.py)
- [ding/policy/ngu.py](ding/policy/ngu.py)
- [ding/policy/r2d2.py](ding/policy/r2d2.py)
- [ding/policy/r2d2_collect_traj.py](ding/policy/r2d2_collect_traj.py)
- [ding/policy/r2d3.py](ding/policy/r2d3.py)

</details>



## Purpose and Scope

Model Templates in DI-engine provide pre-defined neural network architectures for different reinforcement learning algorithms. These templates encapsulate common architectures with standardized interfaces, making it easy to implement various RL algorithms while maintaining consistency in model structure. This page documents the available model templates, their architecture, and how they interact with other components of the system.

For information about specific model components like encoders and heads, see [Model Components](#5.1). For details on how model functionality can be extended, see [Model Wrappers](#5.3).

## Overview

Model Templates serve as the backbone of the model system in DI-engine, offering ready-to-use neural network architectures for various reinforcement learning algorithms. Each template is designed based on the specific requirements of an algorithm while following a consistent pattern that includes an encoder for feature extraction and a head for output generation.

```mermaid
graph TD
    subgraph "Model Templates System"
        ModelRegistry["MODEL_REGISTRY"]
        
        subgraph "Value-Based Templates"
            DQN["DQN"]
            C51DQN["C51DQN"]
            QRDQN["QRDQN"]
            IQN["IQN"]
            FQF["FQF"]
            Rainbow["RainbowDQN"]
            DRQN["DRQN"]
        end
        
        subgraph "Multi-Agent Templates"
            QMix["QMix"]
            WQMix["WQMix"]
            CollaQ["CollaQ"]
            QTran["QTran"]
            COMA["COMA"]
        end
        
        subgraph "Components"
            Encoders["Encoders<br>(FCEncoder, ConvEncoder)"]
            Heads["Heads<br>(DiscreteHead, DuelingHead,<br>DistributionHead, etc.)"]
        end
        
        ModelRegistry --> DQN
        ModelRegistry --> C51DQN
        ModelRegistry --> QRDQN
        ModelRegistry --> IQN
        ModelRegistry --> FQF
        ModelRegistry --> Rainbow
        ModelRegistry --> DRQN
        ModelRegistry --> QMix
        ModelRegistry --> WQMix
        ModelRegistry --> CollaQ
        ModelRegistry --> QTran
        ModelRegistry --> COMA
        
        DQN --> Encoders
        DQN --> Heads
        C51DQN --> Encoders
        C51DQN --> Heads
        QRDQN --> Encoders
        QRDQN --> Heads
        IQN --> Encoders
        IQN --> Heads
        FQF --> Encoders
        FQF --> Heads
        Rainbow --> Encoders
        Rainbow --> Heads
        DRQN --> Encoders
        DRQN --> Heads
        
        QMix --> DRQN
        QMix --> Mixer["Mixer Network"]
        WQMix --> DRQN
        WQMix --> MixerStar["MixerStar Network"]
        CollaQ --> DRQN
        QTran --> DRQN
        COMA --> DRQN
    end
```

Sources:
- [ding/model/template/q_learning.py:12-133]()
- [ding/model/template/qmix.py:14-97]()
- [ding/model/template/wqmix.py:13-77]()
- [ding/model/template/collaq.py:12-116]()
- [ding/model/template/qtran.py:14-143]()
- [ding/model/template/coma.py:11-81]()

## Registration Mechanism

Model templates in DI-engine are registered using the `MODEL_REGISTRY` to make them available throughout the system. This registry allows policies to easily create the appropriate model by its registered name.

```mermaid
sequenceDiagram
    participant Policy as "Policy"
    participant Registry as "MODEL_REGISTRY"
    participant Template as "Model Template"
    
    Policy->>Policy: default_model()
    Policy->>Registry: register("name", [import_paths])
    Registry-->>Policy: Return registered model class
    Policy->>Template: Create model instance
    Template->>Template: __init__(...)
    Template-->>Policy: Return initialized model
```

Sources:
- [ding/model/template/q_learning.py:12]()
- [ding/policy/r2d2.py:148-161]()

## Template Structure Pattern

Most model templates in DI-engine follow a common structure that combines an encoder for feature extraction and a head for output generation. This pattern provides a clean separation of concerns while maintaining flexibility.

```mermaid
graph TD
    subgraph "Common Model Template Structure"
        Input["Input Observation"]
        Encoder["Encoder<br>(FCEncoder/ConvEncoder)"]
        Head["Head<br>(Various Types)"]
        Output["Output Dict<br>{logit, etc.}"]
        
        Input --> Encoder
        Encoder --> Head
        Head --> Output
    end
```

Sources:
- [ding/model/template/q_learning.py:107-133]()

## Value-Based Model Templates

### DQN and Variants

The Deep Q-Network (DQN) template and its variants form the foundation of value-based reinforcement learning in DI-engine. These templates provide implementations of various DQN-based algorithms with different characteristics.

#### DQN

The basic DQN template combines an encoder (either FC or Conv based on observation shape) with a head (either Discrete or Dueling).

```python
@MODEL_REGISTRY.register('dqn')
class DQN(nn.Module):
    # DQN implementation with encoder + head structure
```

Sources:
- [ding/model/template/q_learning.py:12-133]()

#### Distributional DQN Variants

Several templates implement distributional reinforcement learning approaches:

- **C51DQN**: Categorical DQN with fixed, discrete supports
- **QRDQN**: Quantile Regression DQN
- **IQN**: Implicit Quantile Networks
- **FQF**: Fully parameterized Quantile Function
- **RainbowDQN**: Combines multiple DQN improvements

Sources:
- [ding/model/template/q_learning.py:231-358]() (C51DQN)
- [ding/model/template/q_learning.py:361-467]() (QRDQN)
- [ding/model/template/q_learning.py:470-580]() (IQN)
- [ding/model/template/q_learning.py:584-699]() (FQF)
- [ding/model/template/q_learning.py:702-786]() (RainbowDQN)

### Recurrent Models

#### DRQN

The Deep Recurrent Q-Network (DRQN) template extends DQN with recurrent neural networks to handle partial observability and temporal dependencies.

```python
@MODEL_REGISTRY.register('drqn')
class DRQN(nn.Module):
    # DRQN implementation with encoder + recurrent layer + head
```

DRQN is used extensively in sequence-based policies like R2D2 and forms the foundation for many multi-agent models.

Sources:
- [ding/model/template/q_learning.py:822-944]()
- [ding/policy/r2d2.py:148-161]()

## Multi-Agent Model Templates

Multi-agent reinforcement learning requires specialized model templates that can handle agent interactions and team coordination.

### QMix

QMix combines individual agent networks with a mixing network to enable value function factorization while maintaining monotonicity.

```mermaid
graph TD
    subgraph "QMix Template Architecture"
        Input["Agent Observations"]
        AgentQNet["Agent Q-Networks<br>(DRQN)"]
        MixerNet["Mixer Network"]
        Output["Joint Q-Value"]
        
        Input --> AgentQNet
        AgentQNet --> IndividualQ["Individual Q-Values"]
        IndividualQ --> MixerNet
        GlobalState["Global State"] --> MixerNet
        MixerNet --> Output
    end
```

Sources:
- [ding/model/template/qmix.py:14-97]() (Mixer)
- [ding/model/template/qmix.py:101-280]() (QMix)

### WQMix

WQMix (Weighted QMix) extends QMix with an additional unrestricted mixing network (MixerStar) to address the limitations of monotonic value factorization.

Sources:
- [ding/model/template/wqmix.py:13-77]() (MixerStar)
- [ding/model/template/wqmix.py:80-254]() (WQMix)

### CollaQ

CollaQ (Collaborative Q-learning) uses attention mechanisms to focus on relevant agent information and implements a dual-network approach for distinguishing individual and collaborative contributions.

```mermaid
graph TD
    subgraph "CollaQ Template Architecture"
        Input["Agent Observations"]
        Attention["Attention Module"]
        QNetwork["Q Network<br>(DRQN)"]
        QAloneNetwork["Q Alone Network<br>(DRQN)"]
        Mixer["Mixer Network"]
        Output["Team Q-Value"]
        
        Input --> Attention
        Attention --> QNetwork
        Input --> QAloneNetwork
        QNetwork --> QValue["Q Values"]
        QAloneNetwork --> QAloneValue["Q Alone Values"]
        QValue --> Difference["Q Difference"]
        QAloneValue --> Difference
        Difference --> Mixer
        GlobalState["Global State"] --> Mixer
        Mixer --> Output
    end
```

Sources:
- [ding/model/template/collaq.py:12-116]() (CollaQMultiHeadAttention)
- [ding/model/template/collaq.py:119-206]() (CollaQSMACAttentionModule)
- [ding/model/template/collaq.py:209-487]() (CollaQ)

### QTRAN and COMA

Additional multi-agent templates include:

- **QTRAN**: Q-learning with transformed value functions for improved exploration
- **COMA**: Counterfactual Multi-Agent policy gradient with centralized critic and decentralized actors

Sources:
- [ding/model/template/qtran.py:14-143]() (QTRAN)
- [ding/model/template/coma.py:11-81]() (COMAActorNetwork)
- [ding/model/template/coma.py:82-182]() (COMACriticNetwork)
- [ding/model/template/coma.py:185-275]() (COMA)

## Detailed Template Examples

### DQN Template Structure

The DQN template provides a foundation for value-based methods, with a simple yet flexible architecture.

```mermaid
classDiagram
    class DQN {
        -encoder: nn.Module
        -head: nn.Module
        +__init__(obs_shape, action_shape, encoder_hidden_size_list, dueling, etc.)
        +forward(x: torch.Tensor) -> Dict
    }
    
    class FCEncoder {
        +forward(x)
    }
    
    class ConvEncoder {
        +forward(x)
    }
    
    class DiscreteHead {
        +forward(x)
    }
    
    class DuelingHead {
        +forward(x)
    }
    
    DQN --> FCEncoder : uses if obs is flat
    DQN --> ConvEncoder : uses if obs is image
    DQN --> DiscreteHead : uses if dueling=False
    DQN --> DuelingHead : uses if dueling=True
```

Key characteristics:
- Automatically selects encoder type based on observation shape
- Supports both standard and dueling network architectures
- Returns standardized output dictionary format with 'logit' key

Sources:
- [ding/model/template/q_learning.py:12-133]()

### QMix Template Structure

The QMix template demonstrates how multi-agent models coordinate individual agent networks with mixing networks.

```mermaid
classDiagram
    class QMix {
        -_q_network: DRQN
        -_mixer: Mixer
        -_global_state_encoder: nn.Module
        +__init__(agent_num, obs_shape, global_obs_shape, action_shape, etc.)
        +forward(data: dict, single_step: bool) -> dict
    }
    
    class DRQN {
        +forward(data)
    }
    
    class Mixer {
        -n_agents: int
        -state_dim: int
        -embed_dim: int
        -hyper_w_1: nn.Sequential
        -hyper_w_final: nn.Sequential
        -hyper_b_1: nn.Linear
        -V: nn.Sequential
        +forward(agent_qs, states)
    }
    
    QMix --> DRQN : uses for individual agents
    QMix --> Mixer : uses for joint Q-value
```

Key characteristics:
- Uses shared DRQN networks for all agents
- Employs hypernetwork-based mixer to maintain monotonicity
- Handles batched sequences with variable timesteps

Sources:
- [ding/model/template/qmix.py:14-97]() (Mixer)
- [ding/model/template/qmix.py:101-280]() (QMix)

## Creating Custom Model Templates

To create a custom model template in DI-engine, you should:

1. Define a new class inheriting from `nn.Module`
2. Register it with `MODEL_REGISTRY.register('your_model_name')`
3. Follow the encoder + head pattern for consistency
4. Implement a `forward` method that returns a dictionary with at least a 'logit' key

Example pattern:

```python
@MODEL_REGISTRY.register('custom_model')
class CustomModel(nn.Module):
    def __init__(self, obs_shape, action_shape, ...):
        super(CustomModel, self).__init__()
        # Initialize encoder based on observation shape
        if isinstance(obs_shape, int) or len(obs_shape) == 1:
            self.encoder = FCEncoder(...)
        elif len(obs_shape) == 3:
            self.encoder = ConvEncoder(...)
        else:
            raise RuntimeError("Unsupported observation shape")
        
        # Initialize head
        self.head = YourCustomHead(...)
    
    def forward(self, x):
        x = self.encoder(x)
        x = self.head(x)
        return x  # Should be a dict with 'logit' key
```

## Integration with Policies

Model templates are used by policies through the registration mechanism. Policies define which model templates they use through their `default_model` method.

Example from R2D2 policy:

```python
def default_model(self) -> Tuple[str, List[str]]:
    """
    Return this algorithm default neural network model setting.
    """
    return 'drqn', ['ding.model.template.q_learning']
```

This registration mechanism allows policies to be flexible about which model template they use while ensuring correct integration.

Sources:
- [ding/policy/r2d2.py:148-161]()

## Summary

Model templates in DI-engine provide standardized neural network architectures for various reinforcement learning algorithms. They follow consistent patterns with encoders and heads, are registered through a central registry, and can be easily extended for custom needs. The templates range from value-based methods like DQN and its variants to multi-agent approaches like QMix, COMA, and CollaQ.

This structured approach to model design enables consistent implementation across different algorithms while maintaining the flexibility needed for algorithm-specific requirements.

---

# Page: Model Wrappers

# Model Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/model/wrapper/model_wrappers.py](ding/model/wrapper/model_wrappers.py)
- [ding/model/wrapper/test_model_wrappers.py](ding/model/wrapper/test_model_wrappers.py)
- [ding/policy/r2d2_gtrxl.py](ding/policy/r2d2_gtrxl.py)
- [ding/torch_utils/network/gtrxl.py](ding/torch_utils/network/gtrxl.py)
- [ding/torch_utils/network/tests/test_gtrxl.py](ding/torch_utils/network/tests/test_gtrxl.py)
- [dizoo/classic_control/cartpole/config/cartpole_ngu_config.py](dizoo/classic_control/cartpole/config/cartpole_ngu_config.py)
- [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py](dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py)
- [dizoo/tabmwp/envs/tabmwp_env.py](dizoo/tabmwp/envs/tabmwp_env.py)
- [dizoo/tabmwp/envs/utils.py](dizoo/tabmwp/envs/utils.py)

</details>



## Overview

Model Wrappers in DI-engine are components that add extra functionality to neural network models by using a decorator pattern. They provide a clean way to extend model behavior without modifying the original model implementation. This page explains the wrapper architecture, available wrapper types, and their usage patterns.

Model Wrappers are used throughout DI-engine to implement features such as:

- Maintaining hidden states for RNN-based models
- Managing transformer memory states
- Action selection strategies (argmax, epsilon-greedy, etc.)
- Adding noise for exploration
- Handling different action space types

For information about the model components that these wrappers enhance, see [Model Components](#5.1). For model templates that use these wrappers, see [Model Templates](#5.2).

## Wrapper Architecture

```mermaid
classDiagram
    class IModelWrapper {
        <<Interface>>
        +__init__(model)
        +__getattr__(key)
        +info(attr_name)
        +reset(data_id)
        +forward(*args, **kwargs)
    }
    
    class BaseModelWrapper {
        +__init__(model)
    }
    
    class HiddenStateWrapper {
        -_state: dict
        +__init__(model, state_num, save_prev_state, init_fn)
        +reset_state(state, state_id)
        +before_forward(data, state_id)
        +after_forward(h, state_info, valid_id)
    }
    
    class TransformerWrappers {
        +TransformerInputWrapper
        +TransformerSegmentWrapper
        +TransformerMemoryWrapper
    }
    
    class ActionSelectionWrappers {
        +ArgmaxSampleWrapper
        +MultinomialSampleWrapper
        +EpsGreedySampleWrapper
        +HybridArgmaxSampleWrapper
        +HybridMultinomialSampleWrapper
        +etc.
    }
    
    class ExplorationWrappers {
        +ActionNoiseWrapper
    }
    
    IModelWrapper <|-- BaseModelWrapper
    IModelWrapper <|-- HiddenStateWrapper
    IModelWrapper <|-- TransformerWrappers
    IModelWrapper <|-- ActionSelectionWrappers
    IModelWrapper <|-- ExplorationWrappers
```

**Diagram: Model Wrapper Architecture**

Sources: [ding/model/wrapper/model_wrappers.py:13-87]()

At the core of the model wrapper architecture is the `IModelWrapper` interface class that defines the common methods all wrappers should implement. The main methods include:

1. `__init__(model)`: Initializes the wrapper with a model to wrap
2. `__getattr__(key)`: Allows accessing the wrapped model's attributes
3. `reset(data_id)`: Resets stateful variables when needed
4. `forward(*args, **kwargs)`: Processes the model's forward method

Each wrapper class inherits from `IModelWrapper` and can be composed with other wrappers to provide multiple functionalities to a single model.

## Wrapper Registration and Application

```mermaid
sequenceDiagram
    participant Policy as "Policy"
    participant ModelWrap as "model_wrap function"
    participant Registry as "WRAPPER_REGISTRY"
    participant Wrapper as "Wrapper Class"
    participant Model as "Neural Network Model"
    
    Policy->>ModelWrap: model_wrap(model, wrapper_name='argmax_sample')
    ModelWrap->>Registry: Get wrapper class for 'argmax_sample'
    Registry-->>ModelWrap: Return ArgmaxSampleWrapper class
    ModelWrap->>Wrapper: Create wrapper instance with model
    Wrapper->>Model: Store reference to model
    Wrapper-->>ModelWrap: Return wrapped model
    ModelWrap-->>Policy: Return wrapped model
    
    Policy->>ModelWrap: model_wrap(model, wrapper_name='hidden_state', state_num=4)
    ModelWrap->>Registry: Get wrapper class for 'hidden_state'
    Registry-->>ModelWrap: Return HiddenStateWrapper class
    ModelWrap->>Wrapper: Create wrapper instance with model and state_num=4
    Wrapper->>Model: Store reference to model
    Wrapper-->>ModelWrap: Return wrapped model
    ModelWrap-->>Policy: Return wrapped model
```

**Diagram: Model Wrapper Application Process**

Sources: [ding/model/wrapper/test_model_wrappers.py:220-230](), [ding/policy/r2d2_gtrxl.py:162-173]()

Model wrappers are typically applied using the `model_wrap` function, which takes a model instance and wrapper specifications. Wrappers can be stacked by applying `model_wrap` multiple times. For example, in R2D2GTrXL policy:

```python
self._target_model = model_wrap(
    self._target_model,
    wrapper_name='target',
    update_type='momentum',
    update_kwargs={'theta': self._cfg.learn.target_update_theta}
)
self._target_model = model_wrap(self._target_model, seq_len=self._seq_len, wrapper_name='transformer_segment')

self._learn_model = model_wrap(self._model, wrapper_name='argmax_sample')
self._learn_model = model_wrap(self._learn_model, seq_len=self._seq_len, wrapper_name='transformer_segment')
```

## State Management Wrappers

### HiddenStateWrapper

The `HiddenStateWrapper` maintains hidden states for RNN-based models, allowing each sample in a batch to have its own persistent state.

```mermaid
flowchart TD
    subgraph "HiddenStateWrapper"
        direction LR
        Input["Input"]
        State["Internal States Dictionary"]
        BeforeForward["before_forward()"]
        Model["Wrapped Model forward()"]
        AfterForward["after_forward()"]
        Output["Output with State"]
        
        Input --> BeforeForward
        State --> BeforeForward
        BeforeForward --> |"Add prev_state"| Model
        Model --> |"Extract next_state"| AfterForward
        AfterForward --> |"Update state"| State
        AfterForward --> Output
    end
```

**Diagram: HiddenStateWrapper Flow**

Sources: [ding/model/wrapper/model_wrappers.py:100-188]()

Key features:
- Maintains a dictionary of hidden states for multiple data samples
- Automatically provides previous states to the model and captures next states
- Supports selective reset of states for specific data IDs
- Can optionally include previous states in the output

### Transformer Wrappers

DI-engine provides three specialized wrappers for transformer models:

1. **TransformerInputWrapper**: Maintains a sliding window of past observations to provide the required context sequence length to transformer models.

2. **TransformerSegmentWrapper**: Splits long trajectories into fixed-length segments for transformer processing, padding the last segment if necessary.

3. **TransformerMemoryWrapper**: Manages transformer memory across different execution phases (evaluate, collect, learn), preventing interference between phases.

```mermaid
flowchart TD
    subgraph "Transformer Wrappers"
        direction TB
        TInput["TransformerInputWrapper"]
        TSegment["TransformerSegmentWrapper"]
        TMemory["TransformerMemoryWrapper"]
        
        InputObs[/"Single Observation"/] --> TInput
        TInput --> |"Sequence of obs"| GTrXL["GTrXL Model"]
        
        LongSeq[/"Long Sequence"/] --> TSegment
        TSegment --> |"Multiple segments"| GTrXL
        
        GTrXL --> TMemory
        TMemory --> |"Preserved memory states"| GTrXL
    end
```

**Diagram: Transformer Wrapper Interactions**

Sources: [ding/model/wrapper/model_wrappers.py:190-400](), [ding/torch_utils/network/gtrxl.py:449-639]()

## Action Selection Wrappers

Action selection wrappers implement different strategies for selecting actions from model outputs. They generally process the `logit` field in the model output to produce an `action` field.

```mermaid
flowchart LR
    Model["Neural Network"] --> |"{'logit': tensor}"| Wrapper["Action Selection Wrapper"]
    Wrapper --> |"{'logit': tensor, 'action': tensor}"| Agent["Agent"]
    
    subgraph "Action Selection Wrappers"
        direction TB
        ArgmaxWrapper["ArgmaxSampleWrapper\n(Greedy Selection)"]
        EpsGreedyWrapper["EpsGreedySampleWrapper\n(Exploration/Exploitation)"]
        MultinomialWrapper["MultinomialSampleWrapper\n(Stochastic Selection)"]
        
        HybridArgmax["HybridArgmaxSampleWrapper\n(Mixed Action Spaces)"] 
        HybridEpsGreedy["HybridEpsGreedySampleWrapper\n(Mixed Action Spaces)"]
        ReparamSample["ReparamSampleWrapper\n(Continuous Actions)"]
    end
```

**Diagram: Action Selection Wrappers**

Sources: [ding/model/wrapper/model_wrappers.py:402-828]()

DI-engine provides specialized wrappers for different action spaces:

1. **Discrete action spaces**:
   - `ArgmaxSampleWrapper`: Selects the action with the highest logit value
   - `MultinomialSampleWrapper`: Samples actions probabilistically from logits
   - `EpsGreedySampleWrapper`: Balances exploration and exploitation using an epsilon parameter

2. **Continuous action spaces**:
   - `ReparamSampleWrapper`: Implements reparameterization for sampling continuous actions
   - `DeterministicSampleWrapper`: Uses the mean value directly for evaluation

3. **Hybrid action spaces** (combining discrete and continuous):
   - `HybridArgmaxSampleWrapper`
   - `HybridEpsGreedySampleWrapper`
   - `HybridReparamMultinomialSampleWrapper`

## Usage Patterns

### Common Usage in Policies

Model wrappers are extensively used in RL policies to prepare models for different phases of training and evaluation. A typical pattern is:

1. **Learn model**: Apply wrappers for training
2. **Collect model**: Apply wrappers for exploration during data collection
3. **Eval model**: Apply wrappers for deterministic evaluation

For example, in R2D2GTrXL:

```mermaid
flowchart TD
    BaseModel["GTrXL Base Model"]
    
    BaseModel --> |"model_wrap(wrapper_name='argmax_sample')\nmodel_wrap(wrapper_name='transformer_segment')"| LearnModel["Learn Model"]
    
    BaseModel --> |"model_wrap(wrapper_name='transformer_input')\nmodel_wrap(wrapper_name='eps_greedy_sample')\nmodel_wrap(wrapper_name='transformer_memory')"| CollectModel["Collect Model"]
    
    BaseModel --> |"model_wrap(wrapper_name='transformer_input')\nmodel_wrap(wrapper_name='argmax_sample')\nmodel_wrap(wrapper_name='transformer_memory')"| EvalModel["Eval Model"]
```

**Diagram: R2D2GTrXL Policy Model Wrappers**

Sources: [ding/policy/r2d2_gtrxl.py:130-174](), [ding/policy/r2d2_gtrxl.py:347-362](), [ding/policy/r2d2_gtrxl.py:431-439]()

### Wrapper Composition

Wrappers can be composed to provide multiple functionalities. The order of wrapper application matters, as each wrapper processes the input and output of the next wrapper in the chain.

```mermaid
flowchart LR
    Model["Base Model"] --> Wrapper1["HiddenStateWrapper"]
    Wrapper1 --> Wrapper2["EpsGreedySampleWrapper"]
    Wrapper2 --> Agent["Agent Interface"]
```

**Diagram: Wrapper Composition**

Sources: [ding/model/wrapper/test_model_wrappers.py:594-619]()

## Wrapper Types Reference

The following table summarizes the main model wrappers available in DI-engine:

| Wrapper | Purpose | Common Usage |
|---------|---------|--------------|
| `BaseModelWrapper` | Placeholder with no extra operations | Default wrapper for consistency |
| `HiddenStateWrapper` | Maintains hidden states for RNNs | RNN-based policies |
| `TransformerInputWrapper` | Manages sliding window of observations | Transformer-based policies |
| `TransformerSegmentWrapper` | Splits sequences into segments | Transformer training |
| `TransformerMemoryWrapper` | Preserves memory across phases | Transformer model phases |
| `ArgmaxSampleWrapper` | Selects maximum logit value | Evaluation phase |
| `MultinomialSampleWrapper` | Samples actions probabilistically | Training phase |
| `EpsGreedySampleWrapper` | Balances exploration/exploitation | Collection phase |
| `ActionNoiseWrapper` | Adds noise to continuous actions | Exploration in continuous domains |
| `HybridArgmaxSampleWrapper` | Handles mixed action spaces | Evaluation in hybrid action spaces |
| `ReparamSampleWrapper` | Implements reparameterization trick | Continuous action sampling |

Sources: [ding/model/wrapper/model_wrappers.py:13-887]()

## Creating Custom Wrappers

To create a custom wrapper, inherit from `IModelWrapper` and implement the required methods:

1. `__init__(self, model, ...)`: Initialize the wrapper with the model and any additional parameters
2. `forward(self, *args, **kwargs)`: Process the model's forward method
3. `reset(self, data_id=None, **kwargs)`: Reset any stateful variables (if needed)

```python
class CustomWrapper(IModelWrapper):
    def __init__(self, model, custom_param):
        super().__init__(model)
        self.custom_param = custom_param
        
    def forward(self, *args, **kwargs):
        # Pre-processing
        output = self._model.forward(*args, **kwargs)
        # Post-processing
        return output
        
    def reset(self, data_id=None, **kwargs):
        # Reset internal state if needed
        if hasattr(self._model, 'reset'):
            return self._model.reset(data_id=data_id, **kwargs)
```

Sources: [ding/model/wrapper/model_wrappers.py:13-87]()

## Example: R2D2GTrXL with Transformer Wrappers

The R2D2GTrXL policy is an excellent example of using different wrappers for different phases of training. It uses transformer wrappers to manage the transformer model's memory and input processing:

```mermaid
flowchart TB
    subgraph "R2D2GTrXL Policy"
        direction TB
        
        BaseModel["GTrXL Model"]
        
        subgraph "Learn Phase"
            TargetModel["Target Model"]
            LearnModel["Learn Model"]
            
            BaseModel --> |"model_wrap(wrapper_name='target')"| TargetModel
            TargetModel --> |"model_wrap(wrapper_name='transformer_segment')"| TargetModelFinal["Target Model with Segment"]
            
            BaseModel --> |"model_wrap(wrapper_name='argmax_sample')"| LearnModel
            LearnModel --> |"model_wrap(wrapper_name='transformer_segment')"| LearnModelFinal["Learn Model with Segment"]
        end
        
        subgraph "Collect Phase"
            BaseModel --> |"model_wrap(wrapper_name='transformer_input')"| CollectModel1["Collect Model with Input"]
            CollectModel1 --> |"model_wrap(wrapper_name='eps_greedy_sample')"| CollectModel2["Collect Model with Exploration"]
            CollectModel2 --> |"model_wrap(wrapper_name='transformer_memory')"| CollectModelFinal["Collect Model with Memory"]
        end
        
        subgraph "Eval Phase"
            BaseModel --> |"model_wrap(wrapper_name='transformer_input')"| EvalModel1["Eval Model with Input"]
            EvalModel1 --> |"model_wrap(wrapper_name='argmax_sample')"| EvalModel2["Eval Model with Argmax"]
            EvalModel2 --> |"model_wrap(wrapper_name='transformer_memory')"| EvalModelFinal["Eval Model with Memory"]
        end
    end
```

**Diagram: R2D2GTrXL Policy with Model Wrappers**

Sources: [ding/policy/r2d2_gtrxl.py:127-440](), [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py:1-79]()

The different wrappers serve specific purposes:
- `transformer_segment`: Splits training sequences into fixed-length segments for transformer processing
- `transformer_input`: Maintains a sliding window of past observations to feed the transformer
- `transformer_memory`: Preserves memory states across different phases
- `argmax_sample` and `eps_greedy_sample`: Handle action selection strategies for evaluation and exploration

## Conclusion

Model Wrappers provide a flexible and modular way to extend model functionality in DI-engine. By composing multiple wrappers, complex behaviors can be implemented without modifying the underlying model architecture. This pattern is extensively used throughout DI-engine, particularly in policies that require stateful processing or specialized action selection strategies.

For more information on how model wrappers are used in specific policies, refer to the policy implementation documentation and examples in the repository.

---

# Page: Training Pipelines

# Training Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/entry/__init__.py](ding/entry/__init__.py)
- [ding/entry/serial_entry.py](ding/entry/serial_entry.py)
- [ding/entry/serial_entry_onpolicy.py](ding/entry/serial_entry_onpolicy.py)
- [ding/entry/tests/test_serial_entry.py](ding/entry/tests/test_serial_entry.py)
- [ding/entry/tests/test_serial_entry_algo.py](ding/entry/tests/test_serial_entry_algo.py)
- [ding/model/template/__init__.py](ding/model/template/__init__.py)
- [ding/policy/__init__.py](ding/policy/__init__.py)
- [ding/policy/command_mode_policy_instance.py](ding/policy/command_mode_policy_instance.py)
- [ding/reward_model/__init__.py](ding/reward_model/__init__.py)
- [ding/rl_utils/__init__.py](ding/rl_utils/__init__.py)
- [ding/worker/collector/battle_interaction_serial_evaluator.py](ding/worker/collector/battle_interaction_serial_evaluator.py)
- [ding/worker/collector/battle_sample_serial_collector.py](ding/worker/collector/battle_sample_serial_collector.py)
- [ding/worker/collector/interaction_serial_evaluator.py](ding/worker/collector/interaction_serial_evaluator.py)
- [ding/worker/collector/sample_serial_collector.py](ding/worker/collector/sample_serial_collector.py)
- [dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py](dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_config.py](dizoo/atari/config/serial/pong/pong_ppo_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py](dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py)
- [dizoo/atari/example/atari_dqn_ddp.py](dizoo/atari/example/atari_dqn_ddp.py)
- [dizoo/atari/example/atari_ppo.py](dizoo/atari/example/atari_ppo.py)
- [dizoo/atari/example/atari_ppo_ddp.py](dizoo/atari/example/atari_ppo_ddp.py)
- [dizoo/classic_control/cartpole/config/cartpole_dqn_ddp_config.py](dizoo/classic_control/cartpole/config/cartpole_dqn_ddp_config.py)
- [dizoo/classic_control/cartpole/config/cartpole_ppo_ddp_config.py](dizoo/classic_control/cartpole/config/cartpole_ppo_ddp_config.py)

</details>



## Overview

Training Pipelines in DI-engine orchestrate the reinforcement learning (RL) training process by coordinating interactions between policies, environments, data collection, and learning components. They provide standardized workflows for different types of RL algorithms (off-policy, on-policy, offline, etc.) while abstracting away common implementation details.

This document focuses on the architecture and functionality of training pipelines within DI-engine. For information about specific policies, see [Policy System](#4), and for environment integration, see [Environment System](#3).

## Key Components

The training pipeline system consists of several key components that work together to implement the complete RL training loop:

```mermaid
flowchart TB
    subgraph "Training Pipeline Components"
        Commander["BaseSerialCommander"]
        Collector["SerialCollector"]
        Evaluator["InteractionSerialEvaluator"]
        Learner["BaseLearner"]
        Buffer["ReplayBuffer"]
        Policy["Policy(Command Mode)"]
        Env["EnvManager"]
    end

    Commander --> |"command"| Collector
    Commander --> |"command"| Evaluator
    Commander --> |"command"| Learner
    
    Collector --> |"collect data"| Buffer
    Buffer --> |"sample data"| Learner
    Collector <--> |"interact"| Env
    Evaluator <--> |"evaluate"| Env
    
    Learner --> |"update"| Policy
    Policy --> |"generate actions"| Collector
    Policy --> |"generate actions"| Evaluator
```

Sources: 
- [ding/entry/serial_entry.py:18-147](ding/entry/serial_entry.py)
- [ding/worker/collector/sample_serial_collector.py:15-226](ding/worker/collector/sample_serial_collector.py)
- [ding/worker/collector/interaction_serial_evaluator.py:13-184](ding/worker/collector/interaction_serial_evaluator.py)

### Component Descriptions

1. **Commander**: Coordinates the overall training process, providing commands to collectors, evaluators, and learners.

2. **Collector**: Interacts with environments to collect experience data by executing the current policy.

3. **Evaluator**: Periodically assesses policy performance in evaluation environments.

4. **Learner**: Updates the policy based on collected experience data.

5. **Replay Buffer**: Stores collected experiences for off-policy learning algorithms.

6. **Policy (Command Mode)**: RL algorithm implementation that generates actions and learns from experiences.

7. **Environment Manager**: Manages multiple environment instances for data collection and evaluation.

## Pipeline Types

DI-engine provides different types of pipelines tailored to specific RL paradigms:

### Serial Pipeline (Off-Policy)

The standard pipeline for off-policy algorithms (e.g., DQN, SAC, TD3) that use experience replay.

```mermaid
flowchart LR
    subgraph "Serial Pipeline (Off-Policy)"
        direction TB
        Start[("Start")]
        Config["Load Config"]
        Init["Initialize Components"]
        Loop["Main Loop"]
        End[("End")]
        
        subgraph "Main Loop"
            direction TB
            Command["Get Commander Settings"]
            Eval["Evaluate (if needed)"]
            Collect["Collect Experience"]
            Push["Push to Buffer"]
            Sample["Sample from Buffer"]
            Learn["Update Policy"]
            Check["Check Termination"]
        end
        
        Start --> Config --> Init --> Loop --> End
        Command --> Eval --> Collect --> Push --> Sample --> Learn --> Check
        Check -->|"continue"| Command
    end
```

Sources:
- [ding/entry/serial_entry.py:18-147](ding/entry/serial_entry.py)

### On-Policy Serial Pipeline

Specialized pipeline for on-policy algorithms (e.g., PPO, A2C) that learn directly from newly collected data.

```mermaid
flowchart LR
    subgraph "On-Policy Serial Pipeline"
        direction TB
        Start[("Start")]
        Config["Load Config"]
        Init["Initialize Components"]
        Loop["Main Loop"]
        End[("End")]
        
        subgraph "Main Loop"
            direction TB
            Command["Get Commander Settings"]
            Eval["Evaluate (if needed)"]
            Collect["Collect Experience"]
            Learn["Update Policy Directly"]
            Check["Check Termination"]
        end
        
        Start --> Config --> Init --> Loop --> End
        Command --> Eval --> Collect --> Learn --> Check
        Check -->|"continue"| Command
    end
```

Sources:
- [ding/entry/serial_entry_onpolicy.py:18-126](ding/entry/serial_entry_onpolicy.py)

### Offline Serial Pipeline

Pipeline for offline RL algorithms (e.g., CQL, TD3+BC) that learn from pre-collected datasets.

### Distributed Pipelines

Support for multi-GPU training using PyTorch's Distributed Data Parallel (DDP).

## Data Flow

The training pipeline orchestrates data flow between components during the reinforcement learning process:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Env as Environment
    participant Policy as Policy
    participant Collector as Collector
    participant Buffer as Replay Buffer
    participant Learner as Learner
    participant Evaluator as Evaluator
    
    Config->>Env: Create & Configure
    Config->>Policy: Create & Configure
    Config->>Collector: Create & Configure
    Config->>Buffer: Create & Configure
    Config->>Learner: Create & Configure
    Config->>Evaluator: Create & Configure
    
    loop Main Training Loop
        Collector->>Env: Request observation
        Env->>Collector: Return observation
        Collector->>Policy: Forward observation
        Policy->>Collector: Return action
        Collector->>Env: Execute action
        Env->>Collector: Return next state, reward, done
        Collector->>Buffer: Store transition
        
        Buffer->>Learner: Sample batch
        Learner->>Policy: Update policy
        
        alt Evaluation Iteration
            Evaluator->>Env: Request observation
            Env->>Evaluator: Return observation
            Evaluator->>Policy: Forward observation
            Policy->>Evaluator: Return action
            Evaluator->>Env: Execute action
            Env->>Evaluator: Return next state, reward, done
        end
    end
```

Sources:
- [ding/entry/serial_entry.py:96-128](ding/entry/serial_entry.py)
- [ding/worker/collector/sample_serial_collector.py:224-324](ding/worker/collector/sample_serial_collector.py)
- [ding/worker/collector/interaction_serial_evaluator.py:184-322](ding/worker/collector/interaction_serial_evaluator.py)

## Command Mode Integration

Training pipelines in DI-engine use a command mode interface to standardize interactions with different policy types. This design allows the pipeline to work with various RL algorithms through a consistent interface.

```mermaid
classDiagram
    class BasePolicy {
        <<abstract>>
        +forward()
        +reset()
        +learn()
    }
    
    class CommandModePolicy {
        +collect_mode
        +eval_mode
        +learn_mode
        +_init_command()
        +_get_setting_collect()
        +_get_setting_learn()
        +_get_setting_eval()
    }
    
    class EpsCommandModePolicy {
        +epsilon_greedy
        +_init_command()
        +_get_setting_collect()
        +_get_setting_learn()
        +_get_setting_eval()
    }
    
    class DummyCommandModePolicy {
        +_init_command()
        +_get_setting_collect()
        +_get_setting_learn()
        +_get_setting_eval()
    }
    
    class AlgorithmPolicy {
        <<algorithm specific>>
        +forward()
        +process_transition()
        +get_train_sample()
        +learn()
    }
    
    class ConcreteCommandPolicy {
        <<registered policy>>
    }
    
    BasePolicy <|-- CommandModePolicy
    CommandModePolicy <|-- EpsCommandModePolicy
    CommandModePolicy <|-- DummyCommandModePolicy
    BasePolicy <|-- AlgorithmPolicy
    
    AlgorithmPolicy <|-- ConcreteCommandPolicy
    EpsCommandModePolicy <|-- ConcreteCommandPolicy
```

Sources:
- [ding/policy/command_mode_policy_instance.py:1-469](ding/policy/command_mode_policy_instance.py)
- [ding/entry/serial_entry.py:69-91](ding/entry/serial_entry.py)

## Pipeline Configuration and Usage

### Basic Configuration Structure

A typical pipeline configuration consists of environment settings, policy settings, and component-specific settings:

```python
config = dict(
    env=dict(
        collector_env_num=8,       # Number of collection environments
        evaluator_env_num=8,       # Number of evaluation environments
        n_evaluator_episode=8,     # Episodes per evaluation
        stop_value=20,             # Stopping criterion
        env_id='PongNoFrameskip-v4', # Environment ID
        frame_stack=4,             # Frame stacking for observations
    ),
    policy=dict(
        cuda=True,                 # Use GPU
        model=dict(...),           # Model architecture
        learn=dict(...),           # Learning parameters
        collect=dict(              # Collection parameters
            n_sample=3200,         # Samples per collection
            unroll_len=1,          # Trajectory unroll length
        ),
        eval=dict(...),            # Evaluation parameters
        other=dict(...),           # Additional parameters
    ),
)
```

Sources:
- [dizoo/atari/config/serial/pong/pong_ppo_config.py:3-52](dizoo/atari/config/serial/pong/pong_ppo_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py:3-53](dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py)

### Usage Example

Here's how to use the serial pipeline for training:

```python
from ding.entry import serial_pipeline
from your_config_file import main_config, create_config

# For off-policy algorithms (e.g., DQN, SAC)
serial_pipeline((main_config, create_config), seed=0)

# For on-policy algorithms (e.g., PPO, A2C)
from ding.entry import serial_pipeline_onpolicy
serial_pipeline_onpolicy((main_config, create_config), seed=0)
```

### Distributed Training

DI-engine supports distributed training using PyTorch DDP:

```python
from ding.utils import DDPContext
from ding.entry import serial_pipeline

with DDPContext():
    serial_pipeline((main_config, create_config), seed=0)
```

Sources:
- [dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py:56-67](dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py:66-76](dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py)

## Collector and Evaluator Implementation

### Collector

The collector is responsible for gathering experience data through environment interactions:

| Collector Type | Description | Use Case |
|----------------|-------------|----------|
| `SampleSerialCollector` | Collects individual transitions | General off-policy algorithms |
| `EpisodeSerialCollector` | Collects complete episodes | Some on-policy algorithms |
| `BattleSampleSerialCollector` | Collects data from multi-agent environments | Multi-agent RL |

The collector's main operation is the `collect` method, which:
1. Gets observations from environments
2. Forwards observations to the policy to get actions
3. Executes actions in environments
4. Processes the resulting transitions
5. Returns collected data for training

Sources:
- [ding/worker/collector/sample_serial_collector.py:224-378](ding/worker/collector/sample_serial_collector.py)
- [ding/worker/collector/battle_sample_serial_collector.py:213-323](ding/worker/collector/battle_sample_serial_collector.py)

### Evaluator

The evaluator periodically assesses policy performance:

| Evaluator Type | Description | Use Case |
|----------------|-------------|----------|
| `InteractionSerialEvaluator` | Standard single-agent evaluator | Most RL tasks |
| `BattleInteractionSerialEvaluator` | Multi-agent evaluator | Multi-agent RL tasks |

The evaluator's main operation is the `eval` method, which:
1. Runs the policy for a specified number of episodes
2. Computes performance metrics
3. Logs results
4. Saves checkpoints of the best performing policy
5. Determines if the training should stop based on performance

Sources:
- [ding/worker/collector/interaction_serial_evaluator.py:184-325](ding/worker/collector/interaction_serial_evaluator.py)
- [ding/worker/collector/battle_interaction_serial_evaluator.py:171-277](ding/worker/collector/battle_interaction_serial_evaluator.py)

## Supported Algorithms

The pipeline system supports a wide range of reinforcement learning algorithms:

| Algorithm Type | Examples | Pipeline Type |
|----------------|----------|---------------|
| Value-Based | DQN, C51, QR-DQN, IQN, Rainbow | Serial Pipeline |
| Policy Gradient | PG, A2C | Serial Pipeline OnPolicy |
| Actor-Critic | PPO, IMPALA, ACER | Serial Pipeline OnPolicy |
| Off-Policy Actor-Critic | SAC, TD3, DDPG | Serial Pipeline |
| Multi-Agent | QMIX, WQMIX, COMA, ATOC | Serial Pipeline with specialized collectors/evaluators |
| Offline RL | CQL, TD3+BC, DT | Serial Pipeline Offline |

Sources:
- [ding/entry/tests/test_serial_entry.py:59-146](ding/entry/tests/test_serial_entry.py)
- [ding/entry/tests/test_serial_entry_algo.py:54-450](ding/entry/tests/test_serial_entry_algo.py)
- [ding/model/template/__init__.py:1-32](ding/model/template/__init__.py)
- [ding/policy/__init__.py:1-60](ding/policy/__init__.py)

## Conclusion

The Training Pipeline system in DI-engine provides a flexible and unified framework for implementing reinforcement learning algorithms. By standardizing the training workflow and component interactions, it allows researchers and practitioners to focus on algorithm development rather than infrastructure. The pipelines support a wide range of RL paradigms, from traditional off-policy and on-policy methods to offline RL and multi-agent systems, making DI-engine a versatile platform for reinforcement learning research and applications.

---

# Page: Serial Pipeline

# Serial Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/entry/__init__.py](ding/entry/__init__.py)
- [ding/entry/tests/test_serial_entry.py](ding/entry/tests/test_serial_entry.py)
- [ding/entry/tests/test_serial_entry_algo.py](ding/entry/tests/test_serial_entry_algo.py)
- [ding/model/template/__init__.py](ding/model/template/__init__.py)
- [ding/policy/__init__.py](ding/policy/__init__.py)
- [ding/policy/command_mode_policy_instance.py](ding/policy/command_mode_policy_instance.py)
- [ding/reward_model/__init__.py](ding/reward_model/__init__.py)
- [ding/rl_utils/__init__.py](ding/rl_utils/__init__.py)

</details>



## Purpose and Scope

The Serial Pipeline in DI-engine is a fundamental orchestration mechanism that manages the complete training workflow for reinforcement learning algorithms in a single process. It handles the initialization of all necessary components, coordinates their interactions, and executes the main training loop that involves collecting experience, training the policy, and evaluating its performance.

This document explains the structure, workflow, and usage of the Serial Pipeline. For information about parallel training or specialized variants, see [Training Pipelines](#6) and [Collectors and Evaluators](#6.2).

Sources: [ding/entry/__init__.py:1-5](), [ding/entry/tests/test_serial_entry.py:7]()

## Serial Pipeline Architecture

### Overview

The Serial Pipeline orchestrates the entire reinforcement learning training process by creating and managing various components and their interactions. It provides a streamlined way to train policies using a variety of algorithms (DQN, PPO, SAC, etc.) while handling the complexity of environment interaction, data collection, policy updates, and evaluation.

```mermaid
flowchart TB
    subgraph "Serial Pipeline Overview"
        SerialPipeline["serial_pipeline()"]
        SerialPipeline --> InitializeComponents["Initialize Components"]
        SerialPipeline --> MainLoop["Execute Main Training Loop"]
        SerialPipeline --> ReturnPolicy["Return Trained Policy"]
        
        subgraph "Component Initialization"
            InitializeComponents --> CreateEnv["Create Environment"]
            InitializeComponents --> CreatePolicy["Create Policy"]
            InitializeComponents --> CreateBuffer["Create Replay Buffer"]
            InitializeComponents --> CreateCollector["Create Collector"]
            InitializeComponents --> CreateLearner["Create Learner"]
            InitializeComponents --> CreateEvaluator["Create Evaluator"]
        end
        
        subgraph "Main Training Loop"
            MainLoop --> Collect["Collect Experience"]
            MainLoop --> Train["Train Policy"]
            MainLoop --> Evaluate["Evaluate Policy"]
            MainLoop --> CheckStop["Check Stop Condition"]
            
            Collect --> Buffer["Replay Buffer"]
            Buffer --> Train
            Train --> Evaluate
            Evaluate --> CheckStop
            CheckStop --> |"Continue"| Collect
            CheckStop --> |"Stop"| Exit["Exit Loop"]
        end
    end
```

Sources: [ding/entry/tests/test_serial_entry.py:66-68](), [ding/entry/tests/test_serial_entry_algo.py:58-60]()

### Component Details

The Serial Pipeline creates and manages the following key components:

1. **Environment**: Interface for agent interaction
2. **Policy**: Implementation of RL algorithm (DQN, PPO, SAC, etc.)
3. **Replay Buffer**: Storage for experience data
4. **Collector**: Gathers experience from environment interactions
5. **Learner**: Updates policy based on collected experience
6. **Evaluator**: Assesses policy performance periodically

Each component is configured through the passed configuration dictionary and created accordingly.

Sources: [ding/entry/tests/test_serial_entry.py:7-56](), [ding/policy/__init__.py:1-60]()

## Training Workflow

### Main Loop Process

The Serial Pipeline implements the standard reinforcement learning training loop. This process consists of three primary phases that repeat until a stopping condition is met:

```mermaid
sequenceDiagram
    participant Collector
    participant Buffer as "Replay Buffer"
    participant Learner
    participant Evaluator
    participant Policy
    participant Environment
    
    loop Training Loop
        Collector->>Environment: Interact with environment
        Environment->>Collector: Return observations, rewards
        Collector->>Buffer: Store experience
        Buffer->>Learner: Provide training data
        Learner->>Policy: Update policy parameters
        Policy->>Evaluator: Provide current policy
        Evaluator->>Environment: Evaluate policy
        Environment->>Evaluator: Return evaluation metrics
        Evaluator->>SerialPipeline: Report metrics
        Note over SerialPipeline: Check stopping criteria
    end
```

Sources: [ding/entry/tests/test_serial_entry.py:62-70](), [ding/entry/tests/test_serial_entry_algo.py:50-60]()

### Data Flow Between Components

The data flow within the Serial Pipeline involves several key steps:

1. **Collection Phase**: The Collector uses the current policy to interact with the environment, gathering transitions (state, action, reward, next state) that are stored in the replay buffer.

2. **Learning Phase**: The Learner samples batches of experience data from the replay buffer and updates the policy parameters using the appropriate reinforcement learning algorithm.

3. **Evaluation Phase**: The Evaluator periodically tests the updated policy in the environment to measure its performance without exploration, reporting metrics like average episode rewards.

This cycle continues until either the maximum number of iterations is reached or the policy achieves a target performance level.

Sources: [ding/entry/tests/test_serial_entry.py:75-85](), [ding/entry/tests/test_serial_entry_algo.py:50-60]()

## Policy Integration

The Serial Pipeline works with a wide variety of reinforcement learning algorithms through DI-engine's policy system. The type of policy determines the specific learning mechanism, and the pipeline handles the appropriate data flow and training loop accordingly.

```mermaid
classDiagram
    class CommandModePolicy {
        +learn_mode()
        +collect_mode()
        +eval_mode()
    }
    
    class AlgorithmPolicy {
        +_init_learn()
        +_forward_learn()
        +_forward_collect()
        +_forward_eval()
    }
    
    CommandModePolicy <|-- AlgorithmPolicy
    
    AlgorithmPolicy <|-- DQNCommandModePolicy
    AlgorithmPolicy <|-- PPOCommandModePolicy
    AlgorithmPolicy <|-- SACCommandModePolicy
    AlgorithmPolicy <|-- TD3CommandModePolicy
    AlgorithmPolicy <|-- QMIXCommandModePolicy
    
    note for CommandModePolicy "Base for all policies used in SerialPipeline"
    note for AlgorithmPolicy "Specific algorithm implementation"
```

Serial Pipeline interacts with policies through different modes (learn, collect, eval), which are handled by the CommandModePolicy interface. This allows the pipeline to work with many different algorithms while maintaining a consistent interface.

Sources: [ding/policy/command_mode_policy_instance.py:1-470](), [ding/policy/__init__.py:1-60]()

## Model Architecture Support

The Serial Pipeline supports various neural network architectures used by different reinforcement learning algorithms. The policy configurations specify which model templates to use.

```mermaid
graph TD
    SerialPipeline["SerialPipeline"]
    
    subgraph "Model Templates"
        DQN["DQN Template"]
        VAC["VAC Template (PPO)"]
        QAC["QAC Template (SAC)"]
        DRQN["DRQN Template (R2D2)"]
        QMix["QMix Template"]
    end
    
    subgraph "Model Components"
        Encoder["Encoders (CNN, MLP)"]
        Head["Heads (Value, Action)"]
        Wrapper["Model Wrappers"]
    end
    
    SerialPipeline --> Policy["Policy"]
    Policy --> ModelTemplates["Model Templates"]
    ModelTemplates --> DQN
    ModelTemplates --> VAC
    ModelTemplates --> QAC
    ModelTemplates --> DRQN
    ModelTemplates --> QMix
    
    DQN --> Encoder
    DQN --> Head
    VAC --> Encoder
    VAC --> Head
    QAC --> Encoder
    QAC --> Head
    DRQN --> Encoder
    DRQN --> Head
    QMix --> Encoder
    QMix --> Head
```

Sources: [ding/model/template/__init__.py:1-33]()

## Usage Example

Using the Serial Pipeline involves creating appropriate configuration dictionaries and calling the `serial_pipeline` function. Here's a basic pattern observed in the test files:

```python
# Import the serial pipeline
from ding.entry import serial_pipeline

# Import or create configuration dictionaries
# config - main configuration dictionary
# create_config - configuration for component creation

# Execute the pipeline
trained_policy = serial_pipeline(
    [config, create_config],
    seed=0,                    # Random seed for reproducibility
    max_train_iter=100,        # Maximum training iterations
    dynamic_seed=False         # Whether to use dynamic seeding
)
```

This pattern is used consistently across all supported algorithms, with algorithm-specific configurations.

Sources: [ding/entry/tests/test_serial_entry.py:62-70](), [ding/entry/tests/test_serial_entry_algo.py:50-60]()

## Serial Pipeline Variants

DI-engine provides several specialized variants of the Serial Pipeline to address different training paradigms:

| Pipeline Variant | Purpose | Key Differences |
|------------------|---------|-----------------|
| `serial_pipeline` | Standard RL training | Basic collect-train-evaluate loop |
| `serial_pipeline_offline` | Offline RL | Uses pre-collected data instead of environment interaction |
| `serial_pipeline_onpolicy` | On-policy algorithms | Modified data collection for on-policy methods like PPO |
| `serial_pipeline_onpolicy_ppg` | PPG algorithm | Specialized for Phasic Policy Gradient |
| `serial_pipeline_ngu` | NGU algorithm | Supports Never Give Up exploration |
| `serial_pipeline_dqfd` | DQfD algorithm | Deep Q-learning from Demonstrations |

Each variant maintains the core structure of the Serial Pipeline but adapts the workflow to suit specific algorithm requirements.

Sources: [ding/entry/__init__.py:1-29]()

## Configuration Structure

The Serial Pipeline requires two configuration dictionaries:

1. **Main Config**: Contains settings for the environment, policy, and training parameters
2. **Create Config**: Specifies how to create various components

A typical configuration pattern includes:

```mermaid
graph TD
    Config["Main Config"]
    CreateConfig["Create Config"]
    
    Config --> EnvConfig["Environment Configuration"]
    Config --> PolicyConfig["Policy Configuration"]
    Config --> SeedConfig["Seed Configuration"]
    Config --> OtherConfig["Other Settings"]
    
    PolicyConfig --> LearnConfig["Learn Mode Settings"]
    PolicyConfig --> CollectConfig["Collect Mode Settings"]
    PolicyConfig --> EvalConfig["Eval Mode Settings"]
    PolicyConfig --> ModelConfig["Model Architecture"]
    
    CreateConfig --> EnvCreateFn["Environment Create Function"]
    CreateConfig --> PolicyCreateFn["Policy Create Function"]
    CreateConfig --> CollectorCreateFn["Collector Create Function"]
    CreateConfig --> BufferCreateFn["Buffer Create Function"]
```

Sources: [ding/entry/tests/test_serial_entry.py:62-66](), [ding/entry/tests/test_serial_entry_algo.py:56-58]()

## Exploration Integration

The Serial Pipeline integrates exploration mechanisms through the CommandModePolicy interface. Each policy can specify how to handle exploration:

```mermaid
flowchart TD
    SerialPipeline["SerialPipeline"]
    SerialPipeline --> CommandInfo["Command Info (env_step, learner_step)"]
    CommandInfo --> Policy["Policy's Collect Mode"]
    
    subgraph "Exploration Types"
        EpsGreedy["Epsilon Greedy"]
        Noise["Action Noise"]
        Entropy["Entropy-based (SAC)"]
    end
    
    Policy --> |"Uses appropriate exploration"| ExplorationStrategy["Exploration Strategy"]
    ExplorationStrategy --> EpsGreedy
    ExplorationStrategy --> Noise
    ExplorationStrategy --> Entropy
```

The epsilon greedy exploration is handled by a decay function that reduces exploration over time, based on either environment steps or learning steps.

Sources: [ding/policy/command_mode_policy_instance.py:58-84](), [ding/rl_utils/__init__.py:1-2]()

## Conclusion

The Serial Pipeline is a fundamental component of DI-engine that simplifies the implementation of reinforcement learning algorithms. By handling the complex orchestration of environment interaction, data collection, policy learning, and evaluation, it allows researchers and practitioners to focus on algorithm development rather than infrastructure concerns.

The pipeline's modular design supports a wide range of algorithms and can be extended with custom components when needed. For more complex training scenarios, variants of the Serial Pipeline or the parallel pipeline might be more appropriate.

---

# Page: Collectors and Evaluators

# Collectors and Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/entry/serial_entry.py](ding/entry/serial_entry.py)
- [ding/entry/serial_entry_onpolicy.py](ding/entry/serial_entry_onpolicy.py)
- [ding/entry/tests/test_serial_entry_preference_based_irl_onpolicy.py](ding/entry/tests/test_serial_entry_preference_based_irl_onpolicy.py)
- [ding/example/dqn.py](ding/example/dqn.py)
- [ding/example/dqn_new_env.py](ding/example/dqn_new_env.py)
- [ding/example/ppo.py](ding/example/ppo.py)
- [ding/example/ppo_with_complex_obs.py](ding/example/ppo_with_complex_obs.py)
- [ding/framework/middleware/collector.py](ding/framework/middleware/collector.py)
- [ding/framework/middleware/functional/advantage_estimator.py](ding/framework/middleware/functional/advantage_estimator.py)
- [ding/framework/middleware/functional/collector.py](ding/framework/middleware/functional/collector.py)
- [ding/framework/middleware/functional/evaluator.py](ding/framework/middleware/functional/evaluator.py)
- [ding/framework/middleware/functional/trainer.py](ding/framework/middleware/functional/trainer.py)
- [ding/framework/middleware/tests/mock_for_test.py](ding/framework/middleware/tests/mock_for_test.py)
- [ding/framework/middleware/tests/test_collector.py](ding/framework/middleware/tests/test_collector.py)
- [ding/framework/middleware/tests/test_evaluator.py](ding/framework/middleware/tests/test_evaluator.py)
- [ding/policy/ppof.py](ding/policy/ppof.py)
- [ding/utils/default_helper.py](ding/utils/default_helper.py)
- [ding/utils/dict_helper.py](ding/utils/dict_helper.py)
- [ding/worker/collector/battle_interaction_serial_evaluator.py](ding/worker/collector/battle_interaction_serial_evaluator.py)
- [ding/worker/collector/battle_sample_serial_collector.py](ding/worker/collector/battle_sample_serial_collector.py)
- [ding/worker/collector/interaction_serial_evaluator.py](ding/worker/collector/interaction_serial_evaluator.py)
- [ding/worker/collector/sample_serial_collector.py](ding/worker/collector/sample_serial_collector.py)
- [dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py](dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_config.py](dizoo/atari/config/serial/pong/pong_ppo_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py](dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py)
- [dizoo/atari/example/atari_dqn_ddp.py](dizoo/atari/example/atari_dqn_ddp.py)
- [dizoo/atari/example/atari_ppo.py](dizoo/atari/example/atari_ppo.py)
- [dizoo/atari/example/atari_ppo_ddp.py](dizoo/atari/example/atari_ppo_ddp.py)
- [dizoo/classic_control/cartpole/config/cartpole_dqn_ddp_config.py](dizoo/classic_control/cartpole/config/cartpole_dqn_ddp_config.py)
- [dizoo/classic_control/cartpole/config/cartpole_ppo_ddp_config.py](dizoo/classic_control/cartpole/config/cartpole_ppo_ddp_config.py)

</details>



## Overview

Collectors and Evaluators are two crucial components in the DI-engine reinforcement learning (RL) framework. They serve as the interface between policies (agents) and environments, with distinct but complementary roles in the training pipeline. This document explains their architecture, functionality, and integration within the framework.

- **Collectors** gather experience data by having policies interact with environments. They organize and process transitions for training.
- **Evaluators** assess policy performance by measuring metrics like average episode return during periodic evaluation episodes.

For information about the training process that uses the collected data, see [Learners](#6.3). For the data storage components, see [Replay Buffer](#6.4).

## Role in RL Pipeline

```mermaid
flowchart TD
    subgraph Training["Training Pipeline"]
        direction LR
        Collector["Collector"] -->|"Transitions/Episodes"| Buffer["Replay Buffer"]
        Buffer -->|"Training Samples"| Learner["Learner"]
        Learner -->|"Update Policy"| Policy["Policy"]
        Policy -->|"Actions"| Collector
        Policy -->|"Actions"| Evaluator["Evaluator"]
        Evaluator -->|"Performance Metrics"| Training
    end
    
    Environment["Environment"] <-->|"Action/Observation"| Collector
    Environment <-->|"Action/Observation"| Evaluator
```

Sources: [ding/entry/serial_entry.py:92-127](). [ding/framework/middleware/functional/collector.py:49-166]()

In the reinforcement learning loop, Collectors and Evaluators serve different purposes:

1. **Collectors** execute the policy in the environment to gather experience data. They:
   - Take policy outputs (actions) and apply them to environments
   - Process resulting transitions (state, action, reward, next state, done)
   - Organize transitions into trajectories or episodes
   - Deliver processed data for training

2. **Evaluators** measure policy performance periodically. They:
   - Run the policy for complete episodes without collecting data for training
   - Calculate metrics like average episode return
   - Determine when to save checkpoints based on performance
   - Provide stopping conditions when performance reaches target values

## Collector System

### Collector Architecture

```mermaid
classDiagram
    class ISerialCollector {
        <<Interface>>
        +reset(policy, env)
        +reset_policy(policy)
        +reset_env(env)
        +collect(n_sample, train_iter, ...)
        +close()
        +envstep
    }
    
    class SampleSerialCollector {
        -_obs_pool: CachePool
        -_policy_output_pool: CachePool
        -_traj_buffer: Dict[env_id, TrajBuffer]
        -_env_info: Dict
        -_episode_info: List
        -_total_envstep_count: int
        +collect(n_sample, train_iter, ...)
        -_reset_stat(env_id)
        -_output_log(train_iter)
    }
    
    class BattleSampleSerialCollector {
        -_policy_num: int
        +collect(n_sample, train_iter, ...)
    }
    
    class CachePool {
        +update(data)
        +reset(env_id)
    }
    
    class TrajBuffer {
        +append(transition)
        +clear()
    }
    
    class TransitionList {
        +append(env_id, transition)
        +to_trajectories()
        +to_episodes()
        +clear()
    }
    
    class StepCollector {
        -_transitions: TransitionList
        -_inferencer: Function
        -_rolloutor: Function
        +__call__(ctx)
    }
    
    class EpisodeCollector {
        -_transitions: TransitionList
        -_inferencer: Function
        -_rolloutor: Function
        +__call__(ctx)
    }
    
    ISerialCollector <|-- SampleSerialCollector
    ISerialCollector <|-- BattleSampleSerialCollector
    SampleSerialCollector *-- CachePool
    SampleSerialCollector *-- TrajBuffer
    StepCollector *-- TransitionList
    EpisodeCollector *-- TransitionList
```

Sources: [ding/worker/collector/sample_serial_collector.py:15-200](), [ding/worker/collector/battle_sample_serial_collector.py:13-100](), [ding/framework/middleware/collector.py:14-165]()

The collector system in DI-engine has two main implementations:

1. **Worker-based Collectors** (`ISerialCollector` and its implementations):
   - Object-oriented implementation used in the serial pipeline
   - Manages environment and policy interactions directly
   - Maintains internal buffers and data structures
   - Used in traditional entry points like `serial_pipeline`

2. **Middleware-based Collectors** (`StepCollector`, `EpisodeCollector`):
   - Functional implementation used in the task framework
   - Uses context objects to pass data between pipeline components
   - More lightweight and composable
   - Used in newer, more modular pipeline implementations

### Collecting Process

```mermaid
sequenceDiagram
    participant P as Policy
    participant C as Collector
    participant E as Environment
    participant B as Buffer
    
    C->>E: Ready observations
    E-->>C: Observations
    C->>P: Forward observations
    P-->>C: Policy outputs (actions)
    C->>E: Step(actions)
    E-->>C: Timesteps (obs, reward, done, info)
    
    loop For each environment ID
        C->>P: Process transition
        P-->>C: Transition data
        C->>C: Store in trajectory buffer
        
        alt Trajectory complete or buffer full
            C->>C: Process trajectories
            C->>B: Return training samples
        end
    end
    
    C->>C: Log collection statistics
```

Sources: [ding/worker/collector/sample_serial_collector.py:224-378](), [ding/framework/middleware/functional/collector.py:50-166]()

The collection process involves the following steps:

1. **Preparation**: The collector retrieves ready observations from the environment
2. **Policy Forward**: The observations are sent to the policy to get actions
3. **Environment Step**: Actions are applied to the environment to get new timesteps
4. **Transition Processing**: Each timestep is processed with the policy to create transitions
5. **Storage**: Transitions are stored in trajectory buffers
6. **Completion Check**: When trajectories are complete (episode done or buffer full):
   - Transitions are converted to training samples
   - Buffers are cleared for new data
7. **Logging**: Collection statistics are logged periodically

### Key Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `n_sample` | Number of samples to collect | Algorithm-specific |
| `unroll_len` | Length of trajectory segments | 1 |
| `traj_len_inf` | Whether trajectory length is infinite | False |
| `deepcopy_obs` | Whether to deep copy observations | False |
| `transform_obs` | Whether to transform observations to tensor | False |
| `collect_print_freq` | Frequency of logging collection stats | 100 |
| `random_collect_size` | Number of samples to collect randomly (exploration) | 0 |

Sources: [ding/worker/collector/sample_serial_collector.py:28-29](), [ding/entry/serial_entry.py:100-102]()

## Evaluator System

### Evaluator Architecture

```mermaid
classDiagram
    class ISerialEvaluator {
        <<Interface>>
        +reset(policy, env)
        +reset_policy(policy)
        +reset_env(env)
        +eval(save_ckpt_fn, train_iter, envstep, n_episode)
        +should_eval(train_iter)
        +close()
    }
    
    class InteractionSerialEvaluator {
        -_cfg: EasyDict
        -_max_episode_return: float
        -_stop_value: float
        -_last_eval_iter: int
        -_render: dict
        +eval(save_ckpt_fn, train_iter, envstep, n_episode)
        +should_eval(train_iter)
        -_should_render(envstep, train_iter)
    }
    
    class BattleInteractionSerialEvaluator {
        -_policy_num: int
        +eval(save_ckpt_fn, train_iter, envstep, n_episode)
    }
    
    class VectorEvalMonitor {
        -_reward: Dict[env_id, Deque]
        -_info: Dict[env_id, Deque]
        -_video: Dict[env_id, Deque]
        +is_finished()
        +update_info(env_id, info)
        +update_reward(env_id, reward)
        +get_episode_return()
        +get_episode_info()
        +update_video(imgs)
        +get_episode_video()
    }
    
    ISerialEvaluator <|-- InteractionSerialEvaluator
    ISerialEvaluator <|-- BattleInteractionSerialEvaluator
    InteractionSerialEvaluator *-- VectorEvalMonitor
    BattleInteractionSerialEvaluator *-- VectorEvalMonitor
```

Sources: [ding/worker/collector/interaction_serial_evaluator.py:13-326](), [ding/worker/collector/battle_interaction_serial_evaluator.py:13-140](), [ding/framework/middleware/functional/evaluator.py:19-457]()

Similar to collectors, evaluators in DI-engine have two main implementations:

1. **Worker-based Evaluators** (`ISerialEvaluator` and its implementations):
   - Traditional object-oriented implementation
   - Manages complete evaluation cycles
   - Used in serial pipeline entry points

2. **Middleware-based Evaluators** (`interaction_evaluator` function):
   - Functional implementation for task framework
   - Uses context objects to pass data between pipeline components
   - More modular and composable

Both systems use `VectorEvalMonitor` to track evaluation metrics across multiple environments.

### Evaluation Process

```mermaid
sequenceDiagram
    participant P as Policy
    participant E as Evaluator
    participant ENV as Environment
    participant M as VectorEvalMonitor
    
    Note over E: should_eval(train_iter) == True
    
    E->>ENV: Reset environments
    E->>P: Reset policy
    E->>M: Create monitor (n_episodes)
    
    loop Until monitor.is_finished()
        E->>ENV: Get ready observations
        ENV-->>E: Observations
        E->>P: Forward observations
        P-->>E: Policy outputs (actions)
        E->>ENV: Step(actions)
        ENV-->>E: Timesteps
        
        loop For each environment ID with done=True
            E->>P: Reset policy for env_id
            E->>M: update_reward(env_id, episode_return)
            E->>M: update_info(env_id, episode_info)
        end
    end
    
    E->>M: Calculate episode statistics
    E->>E: Check if performance > max_performance
    alt New best performance
        E->>E: Save best checkpoint
    end
    
    E->>E: Check if performance >= stop_value
    alt Should stop
        E-->>E: Set stop_flag = True
    end
```

Sources: [ding/worker/collector/interaction_serial_evaluator.py:184-326](), [ding/framework/middleware/functional/evaluator.py:213-328]()

The evaluation process follows these steps:

1. **Initialization**: Reset environments and policy, create evaluation monitor
2. **Interaction Loop**: Run policy in environments until sufficient episodes are completed
   - Get observations and compute actions
   - Step environments with actions
   - When episodes complete, update metrics
3. **Performance Analysis**:
   - Calculate episode statistics (mean, std, min, max rewards)
   - Check if performance exceeds previous best
   - Save checkpoint if performance improved
   - Check if performance meets stopping criterion

### Key Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `eval_freq` | Frequency of evaluation (by training iterations) | 1000 |
| `n_episode` | Number of episodes to evaluate | Environment-specific |
| `stop_value` | Performance threshold to stop training | Environment-specific |
| `render` | Configuration for rendering visualization | `{'render_freq': -1, 'mode': 'train_iter'}` |
| `figure_path` | Path to save evaluation visualizations | `None` |

Sources: [ding/worker/collector/interaction_serial_evaluator.py:24-34]()

## Integration into Training Pipeline

DI-engine provides two main ways to integrate collectors and evaluators into training pipelines:

### 1. Serial Pipeline Integration

In the traditional serial pipeline, collectors and evaluators are constructed as part of the pipeline initialization:

```mermaid
flowchart TD
    subgraph Serial Pipeline
        direction TB
        config["Read & Compile Config"]
        create_env["Create Environment Manager"]
        create_policy["Create Policy"]
        create_learner["Create Learner"]
        create_collector["Create Collector"]
        create_evaluator["Create Evaluator"]
        create_buffer["Create Replay Buffer"]
        commander["Create Commander"]
        
        main_loop["Main Training Loop"]
        
        config --> create_env
        config --> create_policy
        create_env --> create_collector
        create_env --> create_evaluator
        create_policy --> create_learner
        create_policy --> create_collector
        create_policy --> create_evaluator
        
        create_collector --> commander
        create_evaluator --> commander
        create_learner --> commander
        create_buffer --> commander
        
        commander --> main_loop
    end
```

Sources: [ding/entry/serial_entry.py:18-147](), [ding/entry/serial_entry_onpolicy.py:18-127]()

1. **Collector Creation**: Using `create_serial_collector` factory function that:
   - Instantiates the appropriate collector type (sample, episode, etc.)
   - Links collector to environment manager and policy
   - Configures collection parameters

2. **Evaluator Creation**: Using `create_serial_evaluator` or direct instantiation that:
   - Creates the evaluator with configured parameters
   - Links to environment manager and policy

3. **Main Loop**: Orchestrates the interaction:
   - Evaluator runs periodically (`evaluator.should_eval()`)
   - Collector provides data for each training iteration
   - Learner uses collected data to update policy

### 2. Task Framework Integration

In the newer task framework, collectors and evaluators are middleware components:

```mermaid
flowchart TD
    subgraph Task Framework
        direction LR
        context["OnlineRLContext"]
        
        subgraph Middleware
            direction TB
            evaluator["interaction_evaluator"]
            collector["StepCollector/EpisodeCollector"]
            advantage["gae_estimator"]
            trainer["trainer/multistep_trainer"]
            saver["CkptSaver"]
            logger["online_logger"]
        end
        
        context --> evaluator
        evaluator --> collector
        collector --> advantage
        advantage --> trainer
        trainer --> saver
        saver --> logger
        logger ---> context
    end
```

Sources: [ding/example/ppo.py:34-74](), [ding/example/dqn.py:54-97]()

1. **Component Registration**: Use `task.use()` to register middleware:
   - `interaction_evaluator()` for evaluation
   - `StepCollector`/`EpisodeCollector` for data collection

2. **Context Flow**: Data flows between components through context object:
   - Collectors update `ctx.trajectories`/`ctx.episodes`
   - Advantage estimators create `ctx.train_data`
   - Evaluators update `ctx.eval_value`

3. **Distributed Integration**: Additional middleware for distributed operation:
   - `ContextExchanger` for sharing context between processes
   - `ModelExchanger` for sharing policy models

## Specialized Collectors and Evaluators

DI-engine provides specialized variants for different training scenarios:

### Battle Collectors and Evaluators 

Used for multi-agent environments with competitive agents:

```mermaid
flowchart TD
    subgraph Multi-Agent Collection
        direction TB
        env["Multi-Agent Environment"]
        policies["Multiple Policies"]
        collector["BattleSampleSerialCollector"]
        
        policies -->|"Actions per agent"| collector
        collector -->|"Actions"| env
        env -->|"Observations, Rewards"| collector
        collector -->|"Observations"| policies
        collector -->|"Training Data per policy"| return["Return Data"]
    end
```

Sources: [ding/worker/collector/battle_sample_serial_collector.py:13-364](), [ding/worker/collector/battle_interaction_serial_evaluator.py:13-278]()

Battle collectors and evaluators handle:
- Multiple policies interacting in the same environment
- Per-policy data collection and processing
- Policy-specific performance metrics

### Middleware Collectors with Advanced Features

The middleware implementations provide additional features:

1. **Random Collection**: Initial exploration phase with random policy:
   ```python
   StepCollector(cfg, policy, env, random_collect_size=10000)
   ```

2. **Episode-Based Collection**: For algorithms that require complete episodes:
   ```python
   EpisodeCollector(cfg, policy, env)
   ```

3. **Advantage Estimation**: Pre-processing for policy gradient methods:
   ```python
   gae_estimator(cfg, policy)
   ```

Sources: [ding/framework/middleware/collector.py:14-190](), [ding/framework/middleware/functional/advantage_estimator.py:18-156]()

## Performance and Implementation Considerations

When using collectors and evaluators, consider the following:

1. **Environment Vectorization**: Both collectors and evaluators work with vectorized environments to parallelize data collection:
   - `collector_env_num` determines collection parallelism
   - `evaluator_env_num` determines evaluation parallelism

2. **Collection Efficiency**:
   - Using `n_sample` with values divisible by `env_num` improves efficiency
   - `deepcopy_obs=False` reduces memory usage but requires careful handling

3. **Evaluation Scheduling**:
   - `eval_freq` controls the frequency of evaluation
   - Too frequent evaluation slows training
   - Too infrequent evaluation might miss optimal policy checkpoints

4. **Distributed Collection**:
   - Multiple collectors can run on different machines
   - `allreduce_data()` synchronizes statistics across distributed collectors

Sources: [ding/worker/collector/sample_serial_collector.py:254-257](), [ding/worker/collector/interaction_serial_evaluator.py:162-173]()

## Conclusion

Collectors and Evaluators are essential components in DI-engine that bridge policies and environments. They handle the data flow for both training and assessment, supporting various RL algorithms and training pipelines.

- **Collectors** manage the experience gathering process, providing structured data for learning algorithms
- **Evaluators** assess policy performance and help determine when training should stop
- Both components support various configurations to adapt to different algorithms and environments

Understanding how to properly configure and integrate these components is crucial for effective reinforcement learning with DI-engine.

---

# Page: Deployment and Tools

# Deployment and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/algo_test.yml](.github/workflows/algo_test.yml)
- [.github/workflows/badge.yml](.github/workflows/badge.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/envpool_test.yml](.github/workflows/envpool_test.yml)
- [.github/workflows/platform_test.yml](.github/workflows/platform_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_conda.yml](.github/workflows/release_conda.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [cloc.sh](cloc.sh)
- [conda/conda_build_config.yaml](conda/conda_build_config.yaml)
- [ding/framework/middleware/tests/test_trainer.py](ding/framework/middleware/tests/test_trainer.py)
- [ding/utils/render_helper.py](ding/utils/render_helper.py)
- [dizoo/atari/config/serial/pong/pong_dqn_render_config.py](dizoo/atari/config/serial/pong/pong_dqn_render_config.py)
- [dizoo/dmc2gym/__init__.py](dizoo/dmc2gym/__init__.py)
- [dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py](dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py)
- [dizoo/dmc2gym/envs/__init__.py](dizoo/dmc2gym/envs/__init__.py)
- [dizoo/dmc2gym/envs/dmc2gym_env.py](dizoo/dmc2gym/envs/dmc2gym_env.py)
- [dizoo/dmc2gym/envs/test_dmc2gym_env.py](dizoo/dmc2gym/envs/test_dmc2gym_env.py)
- [dizoo/image_classification/imagenet.png](dizoo/image_classification/imagenet.png)
- [docker/Dockerfile.base](docker/Dockerfile.base)
- [docker/Dockerfile.env](docker/Dockerfile.env)
- [docker/Dockerfile.rpc](docker/Dockerfile.rpc)

</details>



## Purpose and Scope

This document covers the deployment options and tooling ecosystem for DI-engine, explaining how to package, distribute, and deploy reinforcement learning environments and algorithms using Docker containers, CI/CD pipelines, and various deployment targets. It also describes utilities for rendering and recording training sessions. For information on the core architecture of DI-engine, see [Core Architecture](#2).

## Docker Containerization

DI-engine provides a comprehensive Docker containerization system for creating reproducible environments across various platforms and deployment scenarios.

### Container Architecture

```mermaid
flowchart TD
    subgraph "Base Images"
        base["opendilab/ding:nightly
        (PyTorch + DI-engine)"]
        doc["opendilab/ding:nightly-doc
        (Documentation Build)"]
    end

    subgraph "Environment Images"
        atari["opendilab/ding:nightly-atari"]
        mujoco["opendilab/ding:nightly-mujoco"]
        smac["opendilab/ding:nightly-smac"]
        grf["opendilab/ding:nightly-grf"]
        dmc2gym["opendilab/ding:nightly-dmc2gym"]
        metaworld["opendilab/ding:nightly-metaworld"]
        cityflow["opendilab/ding:nightly-cityflow"]
        evogym["opendilab/ding:nightly-evogym"]
        d4rl["opendilab/ding:nightly-d4rl"]
    end

    subgraph "RPC Images"
        rpc_base["opendilab/ding:nightly-rpc-base"]
    end

    base --> atari
    base --> mujoco
    base --> smac
    base --> grf
    base --> dmc2gym
    base --> cityflow
    base --> evogym
    mujoco --> metaworld
    mujoco --> d4rl
```

Sources: [docker/Dockerfile.base](), [docker/Dockerfile.env](), [docker/Dockerfile.rpc](), [.github/workflows/deploy.yml]()

### Base Images

The base image (`opendilab/ding:nightly`) is built on PyTorch 1.12.1 with CUDA 11.3 support and includes all core DI-engine dependencies. A separate documentation image (`opendilab/ding:nightly-doc`) is available for documentation building.

The base image is defined in [docker/Dockerfile.base]() with the following key characteristics:

- Built on PyTorch 1.12.1 CUDA 11.3 cuDNN8 runtime
- Includes system dependencies for graphics rendering and development
- Pre-installs DI-engine with fast and test dependencies

### Environment-Specific Images

DI-engine provides specialized Docker images for different simulation environments, each extending the base image with environment-specific dependencies:

| Image | Environment | Key Features |
|-------|------------|--------------|
| `opendilab/ding:nightly-atari` | Atari games | Includes AutoROM for automatic ROM installation |
| `opendilab/ding:nightly-mujoco` | MuJoCo physics simulation | Pre-installed MuJoCo 2.1.0, OpenGL support |
| `opendilab/ding:nightly-smac` | StarCraft Multi-Agent Challenge | StarCraftII 4.10.0, SMAC environment |
| `opendilab/ding:nightly-grf` | Google Research Football | GFootball simulator, rendering support |
| `opendilab/ding:nightly-dmc2gym` | DeepMind Control Suite | DMC environment with gym wrapper |
| `opendilab/ding:nightly-metaworld` | Meta-World | Robotic manipulation benchmarks |
| `opendilab/ding:nightly-cityflow` | CityFlow | Traffic simulation environment |
| `opendilab/ding:nightly-evogym` | Evolution Gym | Co-optimization of robot design and control |
| `opendilab/ding:nightly-d4rl` | D4RL | Datasets for offline RL |

Sources: [docker/Dockerfile.env](), [.github/workflows/deploy.yml]()

## CI/CD Pipeline

DI-engine implements a comprehensive CI/CD pipeline using GitHub Actions to automate testing, building, and deployment processes.

### CI/CD Architecture

```mermaid
flowchart TD
    subgraph "Code Validation"
        style_check["Style Checks
        (flake8, yapf)"]
        unit_test["Unit Tests
        (Python 3.8/3.9/3.10)"]
        algo_test["Algorithm Tests
        (Policy/Model changes)"]
        platform_test["Platform Tests
        (macOS, Windows)"]
        envpool_test["EnvPool Tests"]
        benchmark["Benchmark Tests"]
    end

    subgraph "Artifact Creation"
        doc_build["Documentation Build"]
        docker_base["Docker Base Image Build"]
        pypi_package["PyPI Package Build"]
        conda_package["Conda Package Build"]
    end

    subgraph "Deployment"
        gh_pages["GitHub Pages
        (Documentation)"]
        dockerhub["DockerHub
        (Container Registry)"]
        pypi["PyPI Registry"]
        anaconda["Anaconda Registry"]
    end

    style_check --> unit_test
    unit_test --> algo_test
    algo_test --> doc_build
    platform_test --> doc_build
    envpool_test --> doc_build
    benchmark --> doc_build
    
    unit_test --> docker_base
    docker_base --> docker_env["Docker Environment Images"]
    
    unit_test --> pypi_package
    unit_test --> conda_package
    
    doc_build --> gh_pages
    docker_base --> dockerhub
    docker_env --> dockerhub
    pypi_package --> pypi
    conda_package --> anaconda
```

Sources: [.github/workflows/unit_test.yml](), [.github/workflows/algo_test.yml](), [.github/workflows/platform_test.yml](), [.github/workflows/envpool_test.yml](), [.github/workflows/style.yml](), [.github/workflows/doc.yml](), [.github/workflows/deploy.yml](), [.github/workflows/release.yml](), [.github/workflows/release_conda.yml](), [.github/workflows/badge.yml]()

### GitHub Actions Workflows

DI-engine uses several GitHub Actions workflows to automate different parts of the CI/CD process:

| Workflow | Purpose | Trigger | 
|----------|---------|---------|
| `style.yml` | Check code style with flake8 and yapf | Push, Pull Request |
| `unit_test.yml` | Run unit tests and upload coverage | Push, Pull Request |
| `algo_test.yml` | Test RL algorithms | Changes to policy, model, or RL utils |
| `platform_test.yml` | Test on macOS and Windows | Push, Pull Request |
| `envpool_test.yml` | Test EnvPool integration | Push, Pull Request |
| `doc.yml` | Build and deploy documentation | Push to main or doc branches |
| `deploy.yml` | Build and push Docker images | Push to main or deploy/docker branches |
| `release.yml` | Publish package to PyPI | Tag creation |
| `release_conda.yml` | Publish package to Conda | Tag creation or commit message with "conda" |
| `badge.yml` | Update repository badges | Push to main, badge, or doc branches |

Sources: [.github/workflows/]()

### Docker Image Deployment

The Docker image deployment workflow (`deploy.yml`) builds multiple Docker images:

1. Base image (`opendilab/ding:nightly`)
2. Documentation image (`opendilab/ding:nightly-doc`)
3. Environment-specific images (atari, mujoco, etc.)

The workflow builds images using Docker BuildX for cross-platform compatibility and pushes them to Docker Hub.

Sources: [.github/workflows/deploy.yml]()

### Package Deployment

DI-engine can be deployed as both PyPI and Conda packages:

1. **PyPI Deployment**: The `release.yml` workflow builds sdist and wheel packages and publishes them to PyPI when a new tag is created.

2. **Conda Deployment**: The `release_conda.yml` workflow builds Conda packages and publishes them to Anaconda.org when a new tag is created or a commit message contains "conda".

Sources: [.github/workflows/release.yml](), [.github/workflows/release_conda.yml](), [conda/conda_build_config.yaml]()

## Testing Infrastructure

DI-engine has an extensive testing infrastructure to ensure code quality and functionality:

### Test Types

| Test Type | Purpose | Configuration |
|-----------|---------|---------------|
| Unit Tests | Test individual components | Running with specific Python versions (3.8, 3.9, 3.10) |
| Algorithm Tests | Test RL algorithms | Triggered by changes to policy, model, or RL utils |
| Environment Tests | Test environment integrations | EnvPool and specific environment tests |
| Platform Tests | Test cross-platform compatibility | macOS and Windows testing |
| Benchmark Tests | Performance benchmarking | Included as part of unit test workflow |

Sources: [.github/workflows/unit_test.yml](), [.github/workflows/algo_test.yml](), [.github/workflows/platform_test.yml](), [.github/workflows/envpool_test.yml]()

### K8s Integration

DI-engine includes Kubernetes integration tools for distributed training and deployment. These are installed as part of the test environment setup:

```bash
./ding/scripts/install-k8s-tools.sh
```

Sources: [.github/workflows/unit_test.yml:29]()

## Environment Recording and Rendering

DI-engine provides tools for recording environment interactions as videos and rendering environments for visualization.

### Recording Architecture

```mermaid
flowchart LR
    subgraph "Environment Components"
        BaseEnv["BaseEnv"]
        BaseEnvManager["BaseEnvManager"]
    end

    subgraph "Rendering Utilities"
        render["render(env)"]
        fps["fps(env_manager)"]
        render_env["render_env(gym_env)"]
    end

    subgraph "Recording Tools"
        enable_save_replay["enable_save_replay(path)"]
        video_recorder["gym.wrappers.RecordVideo"]
    end

    BaseEnv --> enable_save_replay
    enable_save_replay --> video_recorder
    BaseEnv --> render
    render --> render_env
    BaseEnvManager --> fps
```

Sources: [ding/utils/render_helper.py](), [dizoo/dmc2gym/envs/dmc2gym_env.py]()

### Enable Replay Saving

The `enable_save_replay` method on environment classes allows recording interactions to video:

```python
env.enable_save_replay(replay_path)
```

This configuration is demonstrated in [dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py]() and [dizoo/atari/config/serial/pong/pong_dqn_render_config.py]().

For specific environments like DMC2Gym, video recording is implemented using Gym's `RecordVideo` wrapper:

```python
self._env = gym.wrappers.RecordVideo(
    self._env,
    video_folder=self._replay_path,
    episode_trigger=lambda episode_id: True,
    name_prefix='rl-video-{}'.format(id(self))
)
```

Sources: [dizoo/dmc2gym/envs/dmc2gym_env.py:181-187]()

### Rendering Utilities

The `render_helper.py` module provides utilities for rendering environments:

- `render(env)`: Renders a DI-engine environment's current frame
- `render_env(env)`: Renders a raw gym environment's current frame
- `fps(env_manager)`: Gets the frames per second for an environment

These utilities handle different environment types automatically, including MuJoCo environments that require special rendering setup.

Sources: [ding/utils/render_helper.py]()

## Documentation Tools

DI-engine includes a dedicated documentation build system and Docker image.

### Documentation Build

Documentation is built using Sphinx and deployed to GitHub Pages. The process is automated through the `doc.yml` GitHub Actions workflow, which:

1. Clones the DI-engine-docs repository
2. Installs documentation dependencies
3. Builds the HTML documentation
4. Deploys to GitHub Pages

The documentation Docker image (`opendilab/ding:nightly-doc`) includes all tools necessary for building documentation.

Sources: [docker/Dockerfile.base:30-72](), [.github/workflows/doc.yml]()

## Repository Metrics

DI-engine includes tools for calculating and displaying repository metrics as badges, including:

- Lines of code
- Comment percentage

These metrics are calculated using the `cloc.sh` script and updated automatically by the `badge.yml` workflow.

Sources: [cloc.sh](), [.github/workflows/badge.yml]()

---

# Page: Docker Integration

# Docker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [ding/framework/middleware/tests/test_trainer.py](ding/framework/middleware/tests/test_trainer.py)
- [ding/utils/render_helper.py](ding/utils/render_helper.py)
- [dizoo/atari/config/serial/pong/pong_dqn_render_config.py](dizoo/atari/config/serial/pong/pong_dqn_render_config.py)
- [dizoo/dmc2gym/__init__.py](dizoo/dmc2gym/__init__.py)
- [dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py](dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py)
- [dizoo/dmc2gym/envs/__init__.py](dizoo/dmc2gym/envs/__init__.py)
- [dizoo/dmc2gym/envs/dmc2gym_env.py](dizoo/dmc2gym/envs/dmc2gym_env.py)
- [dizoo/dmc2gym/envs/test_dmc2gym_env.py](dizoo/dmc2gym/envs/test_dmc2gym_env.py)
- [docker/Dockerfile.base](docker/Dockerfile.base)
- [docker/Dockerfile.env](docker/Dockerfile.env)
- [docker/Dockerfile.rpc](docker/Dockerfile.rpc)

</details>



## Purpose and Scope

This document details Docker integration in DI-engine, explaining available container images, build processes, and how to use containerized environments for reinforcement learning tasks. Docker containers ensure reproducible environments and simplify dependency management across different reinforcement learning environments. For information about the CI/CD pipeline that builds these Docker images, see [CI/CD Pipeline](#7.2).

## Docker Image Architecture

DI-engine provides multiple Docker images to support various reinforcement learning environments and use cases. These images are organized in a hierarchy, with each specialized image building upon a base image.

### Docker Image Hierarchy

```mermaid
graph TD
    pytorch["pytorch/pytorch:1.12.1-cuda11.3-cudnn8-runtime"] --> base["opendilab/ding:nightly<br>Base Image"]
    distar["opendilab/di-star:latest"] --> smac["opendilab/ding:nightly-smac<br>SMAC Environment"]
    
    base --> doc["opendilab/ding:nightly-doc<br>Documentation Image"]
    base --> atari["opendilab/ding:nightly-atari<br>Atari Environment"]
    base --> mujoco["opendilab/ding:nightly-mujoco<br>MuJoCo Environment"]
    base --> grf["opendilab/ding:nightly-grf<br>Google Research Football"]
    base --> dmc2gym["opendilab/ding:nightly-dmc2gym<br>DeepMind Control Suite"]
    base --> evogym["opendilab/ding:nightly-evogym<br>Evolutionary Gymnasium"]
    base --> cityflow["opendilab/ding:nightly-cityflow<br>CityFlow Traffic Sim"]
    base --> rpc["opendilab/ding:nightly-rpc-base<br>RPC Support"]
    
    mujoco --> metaworld["opendilab/ding:nightly-metaworld<br>Meta-World Environment"]
    mujoco --> d4rl["opendilab/ding:nightly-d4rl<br>D4RL Dataset"]
```

Sources: [docker/Dockerfile.base](), [docker/Dockerfile.env](), [docker/Dockerfile.rpc](), [.github/workflows/deploy.yml]()

## Available Docker Images

DI-engine provides a variety of Docker images to support different reinforcement learning environments and use cases:

| Image Tag | Purpose | Base | Key Features |
|-----------|---------|------|-------------|
| `opendilab/ding:nightly` | Base image with DI-engine | PyTorch | Core DI-engine with fast dependencies |
| `opendilab/ding:nightly-doc` | Documentation generation | Ubuntu 20.04 | Includes doc dependencies and DI-engine-docs repository |
| `opendilab/ding:nightly-atari` | Atari games support | Base image | Includes ROM support via AutoROM |
| `opendilab/ding:nightly-mujoco` | MuJoCo physics simulation | Base image | MuJoCo 2.1.0, OpenGL support, Gymnasium MuJoCo |
| `opendilab/ding:nightly-metaworld` | Meta-World benchmark | MuJoCo image | Meta-World for multi-task learning |
| `opendilab/ding:nightly-smac` | StarCraft Multi-Agent Challenge | di-star | StarCraft II environment for MARL |
| `opendilab/ding:nightly-grf` | Google Research Football | Base image | Football environment |
| `opendilab/ding:nightly-dmc2gym` | DeepMind Control Suite | Base image | DMC wrapped as Gym environments |
| `opendilab/ding:nightly-cityflow` | Traffic simulation | Base image | CityFlow and DI-smartcross |
| `opendilab/ding:nightly-evogym` | Evolutionary robotics | Base image | Evolutionary Gymnasium |
| `opendilab/ding:nightly-d4rl` | Offline RL datasets | MuJoCo image | D4RL benchmark datasets |
| `opendilab/ding:nightly-rpc-base` | RPC support | Tensorpipe fix | For distributed training |

Sources: [docker/Dockerfile.base](), [docker/Dockerfile.env](), [docker/Dockerfile.rpc](), [.github/workflows/deploy.yml]()

## Docker Image Contents

### Base Image

The base image (`opendilab/ding:nightly`) includes:

- PyTorch 1.12.1 with CUDA 11.3 and cuDNN 8
- Essential system dependencies for rendering and visualization
- Rust environment for certain performance-critical components
- DI-engine installation with fast and test dependencies

```
FROM pytorch/pytorch:1.12.1-cuda11.3-cudnn8-runtime as base
```

Source: [docker/Dockerfile.base:1-29]()

### Environment-Specific Images

Environment-specific images extend the base image with additional dependencies and configurations for specific reinforcement learning environments.

#### Atari Image

The Atari image includes:
- AutoROM for managing Atari ROM files
- Common environment dependencies for Atari games

```
FROM opendilab/ding:nightly as atari
```

Source: [docker/Dockerfile.env:1-8]()

#### MuJoCo Image

The MuJoCo image includes:
- MuJoCo 2.1.0 physics engine
- OpenGL and rendering libraries
- Gym and Gymnasium MuJoCo support

```
FROM opendilab/ding:nightly as mujoco
```

Source: [docker/Dockerfile.env:10-42]()

#### DeepMind Control Suite (DMC2Gym) Image

The DMC2Gym image includes:
- Dependencies for DeepMind Control Suite environments
- DMC2Gym wrapper for using DMC with Gym interface

```
FROM opendilab/ding:nightly as dmc2gym
```

Source: [docker/Dockerfile.env:73-87]()

## Docker Image Build Process

DI-engine Docker images are built and deployed through GitHub Actions workflows defined in the `.github/workflows/deploy.yml` file.

### Build Workflow

```mermaid
flowchart TD
    trigger["GitHub Push to main branch"] --> workflow["deploy.yml workflow"]
    
    workflow --> docker_base["docker_base job<br>Build base image"]
    workflow --> docker_doc["docker_doc job<br>Build documentation image"]
    
    docker_base --> docker_atari["docker_atari job<br>Build Atari image"]
    docker_base --> docker_mujoco["docker_mujoco job<br>Build MuJoCo image"]
    
    docker_mujoco --> docker_metaworld["docker_metaworld job<br>Build Meta-World image"]
    docker_mujoco --> docker_d4rl["docker_d4rl job<br>Build D4RL image"]
    
    docker_base --> docker_grf["docker_grf job<br>Build GRF image"]
    docker_base --> docker_dmc2gym["docker_dmc2gym job<br>Build DMC2Gym image"]
    docker_base --> docker_evogym["docker_evogym job<br>Build EvoGym image"]
    docker_base --> docker_cityflow["docker_cityflow job<br>Build CityFlow image"]
    docker_base --> docker_rpc["docker_rpc job<br>Build RPC image"]
    docker_base --> docker_smac["docker_smac job<br>Build SMAC image"]
```

Sources: [.github/workflows/deploy.yml:1-456]()

### Build Triggers

The Docker image build process is triggered by:

- Pushes to the `main` branch
- Pushes to branches containing `*deploy*` or `*docker*` in their names
- Specific environment images are built only when the commit message contains special flags (e.g., "metaworld docker", "smac docker")

Source: [.github/workflows/deploy.yml:3-6](), [.github/workflows/deploy.yml:262-263]()

## Using Docker Images

### Pulling Docker Images

To use a DI-engine Docker image, first pull it from Docker Hub:

```bash
# Pull the base image
docker pull opendilab/ding:nightly

# Pull an environment-specific image (e.g., Atari)
docker pull opendilab/ding:nightly-atari
```

### Running Containers

Launch a container with the appropriate image for your environment:

```bash
# Run a container with the Atari image
docker run -it --gpus all opendilab/ding:nightly-atari

# Run a container with the MuJoCo image, mounting your code
docker run -it --gpus all -v /path/to/your/code:/workspace opendilab/ding:nightly-mujoco
```

## Environment Integration with Docker

Docker containers provide consistent environments for reinforcement learning tasks. Each environment-specific image contains all necessary dependencies for that environment.

### Environment Workflow

```mermaid
flowchart LR
    subgraph "User Code"
        usercode["DI-engine Application"] --> env_registry["ENV_REGISTRY"]
    end
    
    subgraph "Docker Container"
        env_registry --> env_class["Environment Class<br>(e.g., DMC2GymEnv)"]
        env_class --> env_import["Environment Import<br>(e.g., dmc2gym)"]
        env_import --> env_lib["Container-Installed Libraries<br>(e.g., MuJoCo)"]
    end
    
    env_class --> obs["Observations"]
    action["Actions"] --> env_class
    
    style usercode fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Docker fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [dizoo/dmc2gym/envs/dmc2gym_env.py:106-249]()

### Example: DMC2Gym Environment

The DMC2Gym environment is registered in the environment registry and provides a consistent interface for DeepMind Control Suite tasks:

```python
@ENV_REGISTRY.register('dmc2gym')
class DMC2GymEnv(BaseEnv):
    # DMC2Gym environment implementation
```

This environment works seamlessly inside the Docker container because all required dependencies (like the DMC2Gym library) are pre-installed in the container image.

Sources: [dizoo/dmc2gym/envs/dmc2gym_env.py:106-107](), [docker/Dockerfile.env:73-87]()

## Rendering and Visualization

Docker containers include necessary libraries for rendering and visualization. The `render_helper.py` utility provides functions to render environments within containers:

```python
def render(env: "BaseEnv", render_mode: Optional[str] = 'rgb_array') -> "ndarray":
    # Render the environment's current frame
    gym_env = env._env
    return render_env(gym_env, render_mode=render_mode)
```

Source: [ding/utils/render_helper.py:26-37]()

### Saving Replays in Containers

Example of saving environment replays to a path inside a Docker container:

```python
evaluator_env.enable_save_replay(cfg.env.replay_path)
```

Source: [dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py:101]()

## Customizing Docker Images

To customize a Docker image for specific needs, create a new Dockerfile that extends an existing DI-engine image:

```dockerfile
FROM opendilab/ding:nightly-mujoco

# Install additional dependencies
RUN pip install your-extra-packages

# Add your custom code
ADD your_code /workspace/your_code

# Set working directory
WORKDIR /workspace
```

## Conclusion

Docker integration in DI-engine provides a consistent, reproducible environment for reinforcement learning research and development. The available Docker images cover a wide range of environments and use cases, from simple Atari games to complex physics simulations. Using these Docker images simplifies dependency management and enables researchers to focus on algorithm development rather than environment setup.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/algo_test.yml](.github/workflows/algo_test.yml)
- [.github/workflows/badge.yml](.github/workflows/badge.yml)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/envpool_test.yml](.github/workflows/envpool_test.yml)
- [.github/workflows/platform_test.yml](.github/workflows/platform_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_conda.yml](.github/workflows/release_conda.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [cloc.sh](cloc.sh)
- [conda/conda_build_config.yaml](conda/conda_build_config.yaml)
- [dizoo/image_classification/imagenet.png](dizoo/image_classification/imagenet.png)

</details>



## Introduction

This document provides a comprehensive overview of the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented in DI-engine. The CI/CD pipeline automates testing, code quality verification, documentation generation, and package distribution processes. It ensures that all code changes are properly tested and validated before being merged into the main codebase or released.

The CI/CD infrastructure is implemented using GitHub Actions with workflow definitions stored in YAML files under the `.github/workflows/` directory. For information about Docker-based deployment options, see [Docker Integration](#7.1).

## Workflow Architecture

DI-engine's CI/CD system is comprised of several GitHub Action workflows that are triggered by repository events (push, pull request). These workflows handle various aspects of the software development lifecycle:

```mermaid
flowchart TD
    subgraph "GitHub Events"
        Push["Code Push"]
        PR["Pull Request"]
    end
    
    Push --> TestFlow["Testing Workflows"]
    PR --> TestFlow
    Push --> QualFlow["Quality Workflows"]
    PR --> QualFlow
    Push --> DocFlow["Documentation Workflow"]
    Push --> RelFlow["Release Workflows"]
    Push --> BadgeFlow["Badge Generation"]
    
    subgraph "Testing Workflows"
        UnitTest["unit_test.yml"]
        PlatTest["platform_test.yml"]
        AlgoTest["algo_test.yml"]
        EnvTest["envpool_test.yml"]
    end
    
    subgraph "Quality Workflows"
        Style["style.yml"]
    end
    
    subgraph "Documentation Workflow"
        Doc["doc.yml"]
    end
    
    subgraph "Release Workflows"
        PyPI["release.yml"]
        Conda["release_conda.yml"]
    end
    
    subgraph "Badge Workflow"
        Badge["badge.yml"]
    end
```

Sources: [.github/workflows/unit_test.yml](), [.github/workflows/platform_test.yml](), [.github/workflows/algo_test.yml](), [.github/workflows/envpool_test.yml](), [.github/workflows/style.yml](), [.github/workflows/doc.yml](), [.github/workflows/release.yml](), [.github/workflows/release_conda.yml](), [.github/workflows/badge.yml]()

## Testing Workflows

### Unit Tests

The unit test workflow (`unit_test.yml`) runs the core test suite on Ubuntu with Python 3.8, 3.9, and 3.10. It consists of two primary jobs:

1. `test_unittest`: Executes unit tests and uploads coverage reports to Codecov
2. `test_benchmark`: Runs performance benchmarks to measure computational efficiency

```mermaid
flowchart TD
    Start["Push/Pull Request"] --> SkipCheck{"!contains(message,\n'ci skip') &&\n!contains(message,\n'ut skip')"}
    
    SkipCheck -->|"True"| UnitTest["test_unittest job"]
    SkipCheck -->|"True"| Benchmark["test_benchmark job"]
    SkipCheck -->|"False"| Skip["Skip CI"]
    
    subgraph "test_unittest"
        SetupPy1["Setup Python\n3.8/3.9/3.10"] --> InstallDeps1["Install Dependencies"]
        InstallDeps1 --> RunUT["Run make unittest"]
        RunUT --> UploadCov["Upload to Codecov"]
    end
    
    subgraph "test_benchmark"
        SetupPy2["Setup Python\n3.8/3.9/3.10"] --> InstallDeps2["Install Dependencies"]
        InstallDeps2 --> RunBench["Run make benchmark"]
    end
```

This workflow installs DI-engine with test and Kubernetes dependencies, runs the test suite, and uploads coverage data to Codecov for tracking test coverage metrics.

Sources: [.github/workflows/unit_test.yml:9-59]()

### Platform Tests

The platform test workflow (`platform_test.yml`) verifies cross-platform compatibility on macOS and Windows with Python 3.8 and 3.9:

```mermaid
flowchart TD
    Start["Push/Pull Request"] --> SkipCheck{"!contains(message,\n'ci skip')"}
    
    SkipCheck -->|"True"| PlatformMatrix["Matrix: OS × Python\nmacos-13, windows-latest\nPython 3.8, 3.9"]
    SkipCheck -->|"False"| Skip["Skip CI"]
    
    PlatformMatrix --> SetupPython["Setup Python version"]
    SetupPython --> InstallDI["pip install ."]
    InstallDI --> InstallDeps["pip install .[test,k8s]"]
    InstallDeps --> RunTest["make platformtest"]
```

This workflow ensures DI-engine functions correctly across different operating systems and Python versions.

Sources: [.github/workflows/platform_test.yml:8-30]()

### Algorithm Tests

The algorithm test workflow (`algo_test.yml`) specifically tests RL algorithms when changes are made to core algorithmic components:

```mermaid
flowchart TD
    PathFilters["Path filters:\nding/policy/*\nding/model/*\nding/rl_utils/*"] --> Start["Push"]
    Start --> SkipCheck{"!contains(message,\n'ci skip')"}
    
    SkipCheck -->|"True"| Setup["Setup Python 3.8/3.9"]
    SkipCheck -->|"False"| Skip["Skip CI"]
    
    Setup --> InstallDeps["Install Dependencies"]
    InstallDeps --> SetEnv["Set Environment Variables\nWORKERS=4\nDURATIONS=600"]
    SetEnv --> RunAlgo["make algotest"]
```

This workflow is triggered only when changes are made to files in critical algorithm paths, focusing computational resources efficiently.

Sources: [.github/workflows/algo_test.yml:6-36]()

### Environment Pool Tests

The environment pool test workflow (`envpool_test.yml`) verifies the functioning of environment pools:

```mermaid
flowchart TD
    Start["Push/Pull Request"] --> SkipCheck{"!contains(message,\n'ci skip')"}
    
    SkipCheck -->|"True"| Setup["Setup Python 3.8"]
    SkipCheck -->|"False"| Skip["Skip CI"]
    
    Setup --> InstallDI["pip install ."]
    InstallDI --> InstallTest["pip install .[test,k8s]"]
    InstallTest --> InstallEnvpool["pip install .[envpool]"]
    InstallEnvpool --> RunTest["make envpooltest"]
```

Sources: [.github/workflows/envpool_test.yml:8-29]()

## Code Quality Workflow

The style check workflow (`style.yml`) enforces coding standards using industry-standard tools:

```mermaid
flowchart TD
    Start["Push/Pull Request"] --> Setup["Setup Python 3.8/3.9/3.10"]
    Setup --> InstallYapf["Install yapf 0.29.0"]
    InstallYapf --> InstallFlake["Install flake8 <= 3.9.2"]
    InstallFlake --> InstallImport["Install importlib-metadata < 5.0.0"]
    InstallImport --> RunFormat["make format_test"]
    RunFormat --> RunFlake["make flake_check"]
```

This workflow ensures consistent code formatting and adherence to Python style guidelines.

Sources: [.github/workflows/style.yml:8-26]()

## Documentation Workflow

The documentation workflow (`doc.yml`) builds and publishes the DI-engine documentation:

```mermaid
flowchart TD
    BranchFilter["Branch: main or *doc*"] --> Start["Push"]
    Start --> Setup["Setup Python 3.8"]
    Setup --> InstallDI["pip install ."]
    InstallDI --> CloneRepo["Clone DI-engine-docs"]
    CloneRepo --> InstallReq["Install requirements.txt"]
    InstallReq --> BuildHTML["make html"]
    BuildHTML --> MoveFiles["Move build/html to public"]
    MoveFiles --> DeployPages["Deploy to gh-pages branch"]
```

This workflow automatically updates the documentation when changes are pushed to the main branch or any branch containing "doc" in its name.

Sources: [.github/workflows/doc.yml:6-38]()

## Release Workflows

### PyPI Release

The PyPI release workflow (`release.yml`) publishes packages to the Python Package Index:

```mermaid
flowchart TD
    Start["Push with Tag"] --> TagCheck{"starts with 'refs/tags'"}
    
    TagCheck -->|"True"| Setup["Setup Python 3.8"]
    TagCheck -->|"False"| Skip["Skip workflow"]
    
    Setup --> InstallTools["Install build tools"]
    InstallTools --> BuildPackage["Build sdist and wheel"]
    BuildPackage --> PublishPyPI["Publish to PyPI"]
```

This workflow is triggered only when a new tag is pushed, automating the release process.

Sources: [.github/workflows/release.yml:5-36]()

### Conda Release

The Conda release workflow (`release_conda.yml`) publishes packages to Anaconda:

```mermaid
flowchart TD
    Start["Push"] --> CondCheck{"Tag Push OR\ncontains 'conda' in\ncommit message"}
    
    CondCheck -->|"True"| PublishConda["Publish to Conda\nPlatforms: win, osx, linux"]
    CondCheck -->|"False"| Skip["Skip workflow"]
```

This workflow builds and publishes Conda packages for multiple platforms when a tag is pushed or when a commit message contains "conda".

Sources: [.github/workflows/release_conda.yml:3-16](), [conda/conda_build_config.yaml]()

## Badge Generation

The badge generation workflow (`badge.yml`) creates dynamic status badges:

```mermaid
flowchart TD
    BranchFilter["Branch: main,\nbadge/*, doc/*"] --> Start["Push/Pull Request"]
    
    Start --> Setup["Setup Python 3.8"]
    Setup --> InstallCloc["Install cloc"]
    InstallCloc --> RunCloc["Run cloc analysis"]
    RunCloc --> ExtractLOC["Extract lines of code"]
    ExtractLOC --> ExtractComments["Extract comment percentage"]
    ExtractComments --> UpdateLOCBadge["Update LOC badge"]
    ExtractComments --> UpdateCommentBadge["Update comment % badge"]
```

This workflow calculates and updates code statistics badges that appear in the repository README.

Sources: [.github/workflows/badge.yml:3-50](), [cloc.sh:1-70]()

## Workflow Execution Control

DI-engine's CI/CD workflows include mechanisms to skip certain jobs based on commit messages:

| Skip Pattern | Workflows Skipped |
|--------------|-------------------|
| `ci skip` | All workflows |
| `ut skip` | Unit tests only |

This allows contributors to bypass specific CI steps when making minor changes.

Sources: [.github/workflows/unit_test.yml:11](), [.github/workflows/platform_test.yml:11](), [.github/workflows/algo_test.yml:16](), [.github/workflows/envpool_test.yml:11]()

## Integration with DI-engine Architecture

The CI/CD pipeline integrates with DI-engine's core architecture components, ensuring comprehensive testing coverage:

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        UnitTest["Unit Tests"]
        PlatformTest["Platform Tests"]
        AlgoTest["Algorithm Tests"] 
        EnvPoolTest["Environment Pool Tests"]
        StyleCheck["Style Checks"]
        ReleaseProcess["Release Process"]
    end
    
    subgraph "DI-engine Architecture"
        Core["Core Framework"]
        Environments["Environment System"]
        Policies["Policy System"]
        Models["Model System"] 
        Pipeline["Pipeline System"]
        Deployment["Deployment System"]
    end
    
    UnitTest --> Core
    UnitTest --> Environments
    UnitTest --> Policies
    UnitTest --> Models
    UnitTest --> Pipeline
    
    PlatformTest --> Core
    PlatformTest --> Environments
    
    AlgoTest --> Policies
    AlgoTest --> Models
    
    EnvPoolTest --> Environments
    
    StyleCheck --> Core
    StyleCheck --> Environments
    StyleCheck --> Policies
    StyleCheck --> Models
    StyleCheck --> Pipeline
    
    ReleaseProcess --> Deployment
```

This diagram illustrates how each CI/CD workflow tests specific components of the DI-engine architecture.

## Contributor Development Workflow

When contributing to DI-engine, the CI/CD pipeline helps ensure code quality. A typical development workflow includes:

1. Fork and clone the repository
2. Create a feature branch
3. Make changes and commit them
4. Run local tests:
   ```
   make unittest         # Run unit tests
   make format_test      # Check code formatting
   make flake_check      # Check code style
   ```
5. Push changes and create a pull request
6. Address any issues flagged by the CI/CD pipeline

## Conclusion

DI-engine's CI/CD pipeline provides a robust framework for ensuring code quality, compatibility, and reliability across different environments. It automates testing, documentation, and release processes, allowing developers to focus on implementation while maintaining high quality standards.

The pipeline's modular structure allows for targeted testing of specific components, efficient use of computing resources, and flexible release strategies for both PyPI and Conda packages.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/torch_utils/__init__.py](ding/torch_utils/__init__.py)
- [ding/torch_utils/data_helper.py](ding/torch_utils/data_helper.py)
- [ding/torch_utils/tests/test_data_helper.py](ding/torch_utils/tests/test_data_helper.py)

</details>



The DI-engine framework provides a comprehensive suite of utility functions and helper classes to facilitate common operations in reinforcement learning development. These utilities handle data conversion, tensor manipulation, device management, and other technical tasks that simplify implementation across the codebase. This page provides an overview of these utilities and their primary use cases.

For specific PyTorch utilities, see [PyTorch Utilities](#8.1). For reinforcement learning specific utilities, see [Reinforcement Learning Utilities](#8.2).

## Utility Categories

DI-engine's utilities are organized into several categories to support different aspects of the framework:

```mermaid
flowchart TD
    subgraph Utilities ["DI-engine Utilities"]
        DataConversion["Data Conversion Utilities"]
        DeviceManagement["Device Management"]
        ShapeManipulation["Shape Manipulation"]
        HelperClasses["Helper Classes"]
        CheckpointHelpers["Checkpoint Helpers"]
        MathHelpers["Math Helpers"]
        OptimizationTools["Optimization Tools"]
        NetworkUtils["Network Utilities"]
    end

    DataConversion --> |"Includes"| DC1["to_tensor()"]
    DataConversion --> |"Includes"| DC2["to_ndarray()"]
    DataConversion --> |"Includes"| DC3["to_list()"]
    DataConversion --> |"Includes"| DC4["to_dtype()"]
    DataConversion --> |"Includes"| DC5["to_item()"]

    DeviceManagement --> |"Includes"| DM1["to_device()"]
    DeviceManagement --> |"Includes"| DM2["CudaFetcher"]

    ShapeManipulation --> |"Includes"| SM1["squeeze()"]
    ShapeManipulation --> |"Includes"| SM2["unsqueeze()"]
    ShapeManipulation --> |"Includes"| SM3["zeros_like()"]
    ShapeManipulation --> |"Includes"| SM4["same_shape()"]

    HelperClasses --> |"Includes"| HC1["LogDict"]

    CheckpointHelpers --> |"Includes"| CH1["build_checkpoint_helper()"]
    CheckpointHelpers --> |"Includes"| CH2["auto_checkpoint()"]

    MathHelpers --> |"Includes"| MH1["cov()"]

    OptimizationTools --> |"Includes"| OT1["Adam"]
    OptimizationTools --> |"Includes"| OT2["calculate_grad_norm()"]

    NetworkUtils --> |"Includes"| NU1["is_differentiable()"]
```

Sources: [ding/torch_utils/__init__.py:1-14]()

## Data Conversion Utilities

DI-engine provides a set of functions for seamless conversion between different data types commonly used in deep learning:

```mermaid
graph TD
    subgraph "Data Conversion Flow"
        NumpyArray["numpy.ndarray"]
        PyTorchTensor["torch.Tensor"]
        PythonList["Python List"]
        PythonScalar["Python Scalar"]
        Dict["Dictionary/Container"]
        
        NumpyArray -->|"to_tensor()"| PyTorchTensor
        PyTorchTensor -->|"to_ndarray()"| NumpyArray
        
        PyTorchTensor -->|"to_list()/tensor_to_list()"| PythonList
        NumpyArray -->|"to_list()"| PythonList
        
        PyTorchTensor -->|"to_item()"| PythonScalar
        NumpyArray -->|"to_item()"| PythonScalar
        
        Dict -->|"Applies conversion to each element"| Dict
    end
```

Sources: [ding/torch_utils/data_helper.py:120-213](), [ding/torch_utils/data_helper.py:216-287](), [ding/torch_utils/data_helper.py:291-332](), [ding/torch_utils/data_helper.py:335-382](), [ding/torch_utils/data_helper.py:385-440]()

### to_tensor

Converts `numpy.ndarray` objects to `torch.Tensor` objects. It can process individual arrays, lists, tuples, or dictionaries containing arrays.

```python
to_tensor(
    item: Any, 
    dtype: Optional[torch.dtype] = None, 
    ignore_keys: list = [], 
    transform_scalar: bool = True
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:120-213]()

### to_ndarray

Converts `torch.Tensor` objects to `numpy.ndarray` objects. Like `to_tensor`, it can process nested data structures.

```python
to_ndarray(
    item: Any, 
    dtype: np.dtype = None
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:216-287]()

### to_list and tensor_to_list

Convert `torch.Tensor` or `numpy.ndarray` objects to Python lists. The `to_list` function works with both tensor and array types, while `tensor_to_list` specifically handles tensors.

```python
to_list(
    item: Any
) -> Any

tensor_to_list(
    item: Any
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:291-332](), [ding/torch_utils/data_helper.py:335-382]()

### to_item

Converts data to Python native scalars. This is particularly useful for extracting single values from tensors or arrays.

```python
to_item(
    data: Any, 
    ignore_error: bool = True
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:385-440]()

### to_dtype

Changes data to a specified dtype. Works with `torch.Tensor` objects and containers of tensors.

```python
to_dtype(
    item: Any, 
    dtype: type
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:82-117]()

## Device Management

### to_device

Transfers data to a specified device (CPU or GPU). Handles various data types including tensors, modules, and nested containers.

```python
to_device(
    item: Any, 
    device: str, 
    ignore_keys: list = []
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:16-79]()

### CudaFetcher

A utility class for asynchronous data fetching and device transfer. It helps optimize the pipeline by pre-loading data to the GPU while the model is processing the current batch.

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Producer as "Producer Thread"
    participant Queue as "Internal Queue"
    participant CUDA as "CUDA Stream"
    
    Main->>CudaFetcher: Initialize with data source, device
    Main->>CudaFetcher: Run()
    activate Producer
    
    loop Until closed
        Producer->>CUDA: Fetch data in CUDA stream
        Producer->>Queue: Put data on device
        Main->>Queue: Get data via __next__()
        Main->>Main: Process data
    end
    
    Main->>CudaFetcher: Close()
    deactivate Producer
```

Sources: [ding/torch_utils/data_helper.py:523-593]()

## Shape Manipulation

DI-engine provides several utilities for manipulating tensor shapes:

### squeeze and unsqueeze

Add or remove dimensions from tensor data, including handling of nested data structures.

```python
squeeze(
    data: Any, 
    dim: int = 0
) -> Any

unsqueeze(
    data: Any, 
    dim: int = 0
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:626-658](), [ding/torch_utils/data_helper.py:661-693]()

### zeros_like

Creates zero tensors with the same shape as input data. Works with tensors and nested containers.

```python
zeros_like(
    h: Any
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:722-756]()

### same_shape

Checks if all data elements in a list have the same shapes.

```python
same_shape(
    data: list
) -> bool
```

Sources: [ding/torch_utils/data_helper.py:443-460]()

## Helper Classes

### LogDict

A specialized dictionary class that automatically converts `torch.Tensor` objects to lists for convenient logging.

```python
class LogDict(dict):
    # Automatically converts tensors to lists when they're added
    def __setitem__(self, key: Any, value: Any) -> None
    def update(self, data: dict) -> None
```

Sources: [ding/torch_utils/data_helper.py:463-503]()

### Additional Utilities

The LogDict can be created using the `build_log_buffer()` function:

```python
build_log_buffer() -> LogDict
```

Sources: [ding/torch_utils/data_helper.py:506-520]()

## Other Utility Functions

### get_tensor_data

Gets tensor data without disturbing the gradient computation graph.

```python
get_tensor_data(
    data: Any
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:595-623]()

### get_null_data

Creates null data based on a template, useful for padding sequences or creating placeholder entries.

```python
get_null_data(
    template: Any, 
    num: int
) -> List[Any]
```

Sources: [ding/torch_utils/data_helper.py:696-719]()

## Usage Patterns

The utilities in DI-engine are designed to facilitate common operations across the framework. The following table shows typical usage patterns for these utilities:

| Scenario | Utility Function | Example Use |
|----------|------------------|-------------|
| Transferring model to GPU | `to_device` | `model = to_device(model, 'cuda:0')` |
| Converting numpy observation to tensor | `to_tensor` | `obs_tensor = to_tensor(obs_array)` |
| Extracting scalar value from tensor | `to_item` | `reward_value = to_item(reward_tensor)` |
| Creating a log-friendly dict | `build_log_buffer` | `log = build_log_buffer()` |
| Batch dimension manipulation | `unsqueeze`/`squeeze` | `batch_obs = unsqueeze(obs, dim=0)` |
| Asynchronous data loading | `CudaFetcher` | `fetcher = CudaFetcher(dataloader, 'cuda')` |

## Integration with DI-engine Components

The utility functions described here are used throughout the DI-engine framework to facilitate operations between different components:

```mermaid
graph TD
    subgraph "DI-engine Components"
        Collector["Collector"]
        Policy["Policy"]
        Environment["Environment"]
        Model["Model"]
        Buffer["Replay Buffer"]
        Learner["Learner"]
    end
    
    subgraph "Utility Functions"
        DataConversion["Data Conversion Utilities"]
        DeviceManagement["Device Management"]
        ShapeManipulation["Shape Manipulation"]
    end
    
    Environment -->|"Produces numpy arrays"| DataConversion
    DataConversion -->|"Converts to tensors"| Policy
    Policy -->|"Transfers to GPU"| DeviceManagement
    DeviceManagement -->|"Enables GPU computation"| Model
    Policy -->|"Reshapes batches"| ShapeManipulation
    Buffer -->|"Stores and retrieves data"| DataConversion
    DataConversion -->|"Prepares batches"| Learner
```

These utilities handle the data transformation pipeline, ensuring seamless conversion between different formats used by various components of the system.

Sources: [ding/torch_utils/data_helper.py:16-756]()

---

# Page: PyTorch Utilities

# PyTorch Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/torch_utils/__init__.py](ding/torch_utils/__init__.py)
- [ding/torch_utils/data_helper.py](ding/torch_utils/data_helper.py)
- [ding/torch_utils/tests/test_data_helper.py](ding/torch_utils/tests/test_data_helper.py)

</details>



## Purpose and Scope

The PyTorch Utilities module provides a comprehensive set of tools for data handling, conversion, and manipulation when working with PyTorch tensors in DI-engine. This page documents the utility functions in the `ding.torch_utils` package that facilitate seamless data type conversions, device management, tensor manipulation, and logging operations.

For RL-specific utilities, see [Reinforcement Learning Utilities](#8.2).

## Overview

```mermaid
flowchart TD
    subgraph "PyTorch Utilities Categories"
        DataConversion["Data Type Conversion"]
        DeviceManagement["Device Management"]
        TensorManipulation["Tensor Manipulation"]
        LoggingUtils["Logging Utilities"]
    end
    
    DataConversion --> |"Functions"| dc["to_tensor\nto_ndarray\nto_list\ntensor_to_list\nto_item"]
    DeviceManagement --> |"Functions"| dm["to_device\nCudaFetcher"]
    TensorManipulation --> |"Functions"| tm["to_dtype\nsqueeze/unsqueeze\nsame_shape\nzeros_like\nget_tensor_data\nget_null_data"]
    LoggingUtils --> |"Classes"| lg["LogDict\nbuild_log_buffer"]
```

Sources: [ding/torch_utils/data_helper.py:1-756](), [ding/torch_utils/__init__.py:1-15]()

## Data Type Conversion Utilities

These utilities enable seamless conversion between different data types, particularly between PyTorch tensors, NumPy arrays, and Python native types.

### Data Conversion Flow

```mermaid
flowchart LR
    Python["Python Native\n(list, dict, scalars)"]
    Numpy["NumPy Array\n(np.ndarray)"]
    Tensor["PyTorch Tensor\n(torch.Tensor)"]
    
    Python --> |"to_tensor()"| Tensor
    Tensor --> |"to_ndarray()"| Numpy
    Tensor --> |"tensor_to_list()\nto_list()"| Python
    Numpy --> |"to_list()"| Python
    Numpy --> |"to_tensor()"| Tensor
    Python --> |"to_item()"| Scalars["Python Scalars"]
    Tensor --> |"to_item()"| Scalars
    Numpy --> |"to_item()"| Scalars
```

Sources: [ding/torch_utils/data_helper.py:82-440]()

### Key Conversion Functions

| Function | Description | Input Types | Output Types |
|----------|-------------|-------------|--------------|
| `to_tensor()` | Converts data to PyTorch tensors | numpy.ndarray, list, dict, scalar | torch.Tensor |
| `to_ndarray()` | Converts data to NumPy arrays | torch.Tensor, list, dict, scalar | numpy.ndarray |
| `to_list()` | Converts data to Python lists | torch.Tensor, numpy.ndarray, dict, list | list |
| `tensor_to_list()` | Specialized conversion of tensors to lists | torch.Tensor, dict, list | list |
| `to_item()` | Converts data to Python native scalars | torch.Tensor, numpy.ndarray, dict, list | Python scalar |

Sources: [ding/torch_utils/data_helper.py:120-440]()

#### Example Usage

For `to_tensor()`:
```python
# Convert scalar
scalar_tensor = to_tensor(10)  # Results in a tensor with single value 10

# Convert numpy array
np_array = np.random.random(3)
tensor = to_tensor(np_array, torch.float32)  # Convert to float32 tensor

# Convert dictionary with nested structures
data_dict = {'values': np.random.random(3), 'label': 1}
tensor_dict = to_tensor(data_dict)  # All applicable values converted to tensors
```

For `to_ndarray()`:
```python
# Convert tensor to numpy array
tensor = torch.randn(3, 5)
array = to_ndarray(tensor)  # Shape (3, 5) numpy array

# Convert list of tensors
tensor_list = [torch.randn(5) for _ in range(3)]
array_list = to_ndarray(tensor_list)  # List of numpy arrays
```

Sources: [ding/torch_utils/data_helper.py:120-288](), [ding/torch_utils/tests/test_data_helper.py:45-82]()

## Device Management Utilities

These utilities help manage data transfer between devices (CPU and GPU).

```mermaid
flowchart TD
    subgraph "Device Management Flow"
        Input["Input Data\n(Tensors, Modules, Containers)"] 
        CPU["CPU Device"]
        GPU["GPU Device"]
        
        Input --> |"to_device(data, 'cpu')"| CPU
        Input --> |"to_device(data, 'cuda')"| GPU
        
        subgraph "CudaFetcher Process"
            DataSource["Data Source\n(Iterable)"]
            Queue["Internal Queue"]
            Consumer["Consumer Thread"]
            
            DataSource --> |"Producer Thread"| Queue
            Queue --> |"__next__()"| Consumer
        end
    end
```

Sources: [ding/torch_utils/data_helper.py:16-79](), [ding/torch_utils/data_helper.py:523-593]()

### to_device

The `to_device()` function transfers data to a specified device, supporting various data types including tensors, modules, and nested containers.

```python
# Move a tensor to GPU
gpu_tensor = to_device(tensor, 'cuda')

# Move an entire dict with nested tensors to GPU, except for 'module'
setup_data_dict = {'tensor': torch.randn(4), 'module': nn.Linear(3, 5)}
gpu_dict = to_device(setup_data_dict, 'cuda', ignore_keys=['module'])
# The 'module' will remain on CPU while other tensors move to GPU
```

Sources: [ding/torch_utils/data_helper.py:16-79](), [ding/torch_utils/tests/test_data_helper.py:231-250]()

### CudaFetcher

`CudaFetcher` is a class that efficiently fetches data from a source and transfers it to a specified CUDA device using a separate thread, which helps overlap data transfer with computation.

```python
# Create a CudaFetcher from a dataloader
dataloader = iter([...])  # Some iterable data source
cuda_fetcher = CudaFetcher(dataloader, device='cuda', queue_size=4, sleep=0.1)
cuda_fetcher.run()  # Start the producer thread

# Get data in your training loop
for i in range(10):
    data = next(cuda_fetcher)  # Data is already on GPU
    # Process data...

cuda_fetcher.close()  # Stop the producer thread
```

Sources: [ding/torch_utils/data_helper.py:523-593](), [ding/torch_utils/tests/test_data_helper.py:177-229]()

## Tensor Manipulation Utilities

These utilities provide functions for manipulating tensor properties and structures.

### Data Type Manipulation

The `to_dtype()` function changes the data type of tensors:

```python
# Convert integer tensor to float
int_tensor = torch.randint(0, 10, (3, 5))
float_tensor = to_dtype(int_tensor, torch.float)

# Convert tensor in dictionary
tensor_dict = {'values': torch.randint(0, 10, (3, 5))}
float_dict = to_dtype(tensor_dict, torch.float)
```

Sources: [ding/torch_utils/data_helper.py:82-117](), [ding/torch_utils/tests/test_data_helper.py:32-43]()

### Dimension Manipulation

The `squeeze()` and `unsqueeze()` functions modify tensor dimensions:

```python
# Add dimension at position 0
tensor = torch.randn(3, 3)
expanded = unsqueeze(tensor, dim=0)  # Shape becomes [1, 3, 3]

# Remove dimension at position 0
tensor = torch.randn(1, 3, 3)
squeezed = squeeze(tensor, dim=0)  # Shape becomes [3, 3]
```

These functions work with individual tensors, lists of tensors, or dictionaries containing tensors.

Sources: [ding/torch_utils/data_helper.py:626-693]()

### Other Tensor Utilities

| Function | Description |
|----------|-------------|
| `same_shape()` | Checks if all tensors in a list have the same shape |
| `zeros_like()` | Creates tensor(s) of zeros with the same shape as input |
| `get_tensor_data()` | Gets tensor data without affecting the computation graph |
| `get_null_data()` | Generates null data based on a template |

Sources: [ding/torch_utils/data_helper.py:443-756]()

## Logging Utilities

The logging utilities provide tools for capturing data during training that can be easily logged.

### LogDict and build_log_buffer

`LogDict` is a specialized dictionary class that automatically converts tensors to lists for easier logging.

```python
# Create a log buffer
log_buffer = build_log_buffer()

# Add a tensor - will be automatically converted to list
log_buffer['values'] = torch.randn(3)  # Stored as a Python list

# Update with multiple values
log_buffer.update({
    'loss': 0.5,
    'accuracy': torch.tensor(0.85)  # Will be converted to a scalar
})
```

Sources: [ding/torch_utils/data_helper.py:463-520](), [ding/torch_utils/tests/test_data_helper.py:167-174]()

## Example Use Cases

### In Training Pipelines

PyTorch utilities are extensively used in training pipelines for:

1. Transferring data between CPU and GPU
2. Converting between different data formats (tensors, arrays, lists)
3. Manipulating tensor dimensions for model input/output
4. Logging training metrics

### Integration with Other DI-engine Components

```mermaid
flowchart TD
    subgraph "DI-engine Components"
        Environments["Environment System"]
        Models["Model System"]
        Policies["Policy System"]
        Pipeline["Pipeline System"]
    end
    
    subgraph "PyTorch Utilities"
        DataConversion["Data Conversion"]
        DeviceManagement["Device Management"]
        TensorManipulation["Tensor Manipulation"]
        Logging["Logging"]
    end
    
    Environments --> |"Environment Observations"| DataConversion
    DataConversion --> |"Tensor Data"| Models
    Models --> |"Model Outputs"| TensorManipulation
    TensorManipulation --> |"Processed Data"| Policies
    Policies --> |"Actions"| DataConversion
    DataConversion --> |"Numpy Actions"| Environments
    
    Models <--> |"Model Transfer"| DeviceManagement
    Pipeline --> |"Metrics"| Logging
```

Sources: [ding/torch_utils/__init__.py:1-15](), [ding/torch_utils/data_helper.py:1-756]()

## Summary

The PyTorch Utilities module provides essential functions for working with PyTorch tensors in the DI-engine framework. These utilities enable:

1. Seamless conversion between different data types (tensors, arrays, lists)
2. Efficient management of data across different devices (CPU/GPU)
3. Various tensor manipulation operations
4. Convenient logging of tensor data

The utilities are designed to work with complex nested structures, making it easier to handle the diverse data formats encountered in reinforcement learning workflows.

---

# Page: Reinforcement Learning Utilities

# Reinforcement Learning Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/policy/ppo.py](ding/policy/ppo.py)
- [ding/rl_utils/a2c.py](ding/rl_utils/a2c.py)
- [ding/rl_utils/acer.py](ding/rl_utils/acer.py)
- [ding/rl_utils/adder.py](ding/rl_utils/adder.py)
- [ding/rl_utils/beta_function.py](ding/rl_utils/beta_function.py)
- [ding/rl_utils/coma.py](ding/rl_utils/coma.py)
- [ding/rl_utils/exploration.py](ding/rl_utils/exploration.py)
- [ding/rl_utils/gae.py](ding/rl_utils/gae.py)
- [ding/rl_utils/isw.py](ding/rl_utils/isw.py)
- [ding/rl_utils/ppg.py](ding/rl_utils/ppg.py)
- [ding/rl_utils/retrace.py](ding/rl_utils/retrace.py)
- [ding/rl_utils/td.py](ding/rl_utils/td.py)
- [ding/rl_utils/tests/test_retrace.py](ding/rl_utils/tests/test_retrace.py)
- [ding/rl_utils/upgo.py](ding/rl_utils/upgo.py)
- [ding/rl_utils/vtrace.py](ding/rl_utils/vtrace.py)

</details>



## Purpose and Scope

The Reinforcement Learning Utilities module in DI-engine provides essential mathematical functions and helper classes that implement core RL operations used across various algorithms. These utilities handle common reinforcement learning operations like computing TD errors, advantage estimation, n-step returns, exploration strategies, and algorithm-specific calculations. They serve as the building blocks for implementing sophisticated RL algorithms in a modular, reusable manner.

For PyTorch-specific utilities like tensor operations and optimizers, see [PyTorch Utilities](#8.1).

## Overview of RL Utilities

```mermaid
graph TD
    subgraph "RL Utilities Components"
        TD["TD Learning Functions<br>(q_1step_td_error, dist_nstep_td_error)"]
        ADV["Advantage Estimation<br>(gae, upgo_returns)"]
        EXP["Exploration Utilities<br>(get_epsilon_greedy_fn, noise_generators)"]
        ALGO["Algorithm-specific Utilities<br>(vtrace_error, acer_policy_error)"]
        DATA["Data Processing<br>(Adder, get_train_sample)"]
        RISK["Risk-sensitive Functions<br>(beta_function_map)"]
    end
    
    subgraph "Integration with Core Systems"
        POLICY["Policy System<br>(PPOPolicy, SACPolicy, etc.)"]
        PIPELINE["Pipeline System<br>(Collectors, Learners)"]
    end
    
    POLICY --> TD
    POLICY --> ADV
    POLICY --> ALGO
    POLICY --> EXP
    
    PIPELINE --> DATA
    DATA --> TD
    ADV --> POLICY
```

Sources: [ding/rl_utils/td.py](), [ding/rl_utils/gae.py](), [ding/rl_utils/exploration.py](), [ding/rl_utils/vtrace.py](), [ding/rl_utils/adder.py](), [ding/rl_utils/beta_function.py]()

## TD Learning Functions

Temporal Difference (TD) Learning is a fundamental approach in reinforcement learning. DI-engine provides a comprehensive set of TD error calculation functions:

### Q-value TD Functions

- `q_1step_td_error`: Calculates 1-step TD error for Q-learning algorithms
- `q_nstep_td_error`: Calculates n-step TD error for Q-learning algorithms
- `m_q_1step_td_error`: Calculates Munchausen 1-step TD error for DQN variants
- `q_v_1step_td_error`: Calculates TD error between Q and V values for SAC

### Value-function TD Functions

- `v_1step_td_error`: Calculates 1-step TD error for value-based methods
- `v_nstep_td_error`: Calculates n-step TD error for value-based methods

### Distributional RL TD Functions

- `dist_1step_td_error`: Calculates 1-step TD error for distributional RL algorithms
- `dist_nstep_td_error`: Calculates n-step TD error for distributional RL algorithms

### N-step Return Calculations

- `nstep_return`: Calculates n-step return for DQN-based algorithms

The TD learning functions typically operate on named tuples that encapsulate the necessary data, such as:

```python
q_1step_td_data = namedtuple('q_1step_td_data', 
                            ['q', 'next_q', 'act', 'next_act', 'reward', 'done', 'weight'])
```

Sources: [ding/rl_utils/td.py:14-77](), [ding/rl_utils/td.py:164-219](), [ding/rl_utils/td.py:294-383](), [ding/rl_utils/td.py:526-573](), [ding/rl_utils/td.py:620-719]()

## Advantage Estimation

Advantage estimation is crucial for policy gradient methods. DI-engine provides implementations of common advantage estimation techniques:

### Generalized Advantage Estimation (GAE)

```mermaid
flowchart LR
    subgraph "GAE Calculation"
        direction LR
        gaeData["gae_data<br>(value, next_value, reward, done, traj_flag)"] --> gaeFunc["gae()"]
        gaeFunc --> advantages["advantages (torch.Tensor)"]
    end
    
    subgraph "Higher-Level Wrappers"
        getGAE["get_gae()"] --> gaeFunc
        getGAEDefault["get_gae_with_default_last_value()"] --> getGAE
    end
```

The GAE function calculates advantages using the generalized advantage estimation technique, which balances bias and variance in advantage estimates:

```python
# Example usage
value = torch.randn(2, 3)  # timesteps=2, batch_size=3
next_value = torch.randn(2, 3)
reward = torch.randn(2, 3)
done = torch.zeros(2, 3)
traj_flag = None  # Will default to done

data = gae_data(value, next_value, reward, done, traj_flag)
advantages = gae(data, gamma=0.99, lambda_=0.95)
```

### UPGO Returns

UPGO (Upgoing Policy Gradients) provides an alternative advantage estimation technique:

- `upgo_returns`: Calculates UPGO returns for policy optimization
- `upgo_loss`: Calculates the loss function for UPGO

Sources: [ding/rl_utils/gae.py:5-70](), [ding/rl_utils/upgo.py:46-111](), [ding/rl_utils/adder.py:20-94]()

## Exploration Utilities

Exploration is essential for reinforcement learning to discover optimal policies. DI-engine provides functions to implement various exploration strategies:

### Epsilon-Greedy Function

`get_epsilon_greedy_fn` creates a decaying epsilon function that can use linear or exponential decay:

```python
# Create epsilon function with exponential decay
eps_fn = get_epsilon_greedy_fn(start=1.0, end=0.1, decay=10000, type_='exp')

# Get current epsilon value
current_step = 5000
epsilon = eps_fn(current_step)  # Returns value between start and end
```

### Noise Generators for Continuous Actions

```mermaid
classDiagram
    class BaseNoise {
        <<Abstract>>
        __call__(shape, device) torch.Tensor
    }
    
    class GaussianNoise {
        +mu float
        +sigma float
        __call__(shape, device) torch.Tensor
    }
    
    class OUNoise {
        +mu float
        +alpha float
        +beta float
        +x0 Union[float, torch.Tensor]
        +reset()
        +__call__(shape, device, mu) torch.Tensor
    }
    
    class noise_mapping {
        gauss -> GaussianNoise
        ou -> OUNoise
    }
    
    BaseNoise <|-- GaussianNoise
    BaseNoise <|-- OUNoise
    
    class create_noise_generator {
        <<Function>>
        (noise_type, noise_kwargs) -> BaseNoise
    }
    
    create_noise_generator --> noise_mapping
```

- `GaussianNoise`: Generates Gaussian noise with specified mean and standard deviation
- `OUNoise`: Implements Ornstein-Uhlenbeck process noise for temporally correlated exploration
- `create_noise_generator`: Factory function to create noise generator instances

Sources: [ding/rl_utils/exploration.py:10-211]()

## Data Processing Utilities

DI-engine provides utilities for processing transitions and trajectories for reinforcement learning algorithms:

### Adder Class

The `Adder` class handles transformations and calculations for transitions in collectors:

```mermaid
flowchart TD
    subgraph "Adder Utilities"
        getGAE["get_gae()"]
        getGAEDefault["get_gae_with_default_last_value()"]
        getNstepReturn["get_nstep_return_data()"]
        getTrainSample["get_train_sample()"]
    end
    
    subgraph "Processing Flow"
        rawData["Raw transitions"] --> getNstepReturn
        getNstepReturn --> processedData["Processed transitions"]
        processedData --> getGAE
        getGAE --> advData["Transitions with advantages"]
        advData --> getTrainSample
        getTrainSample --> trainBatch["Training batches"]
    end
```

Key methods in the Adder class:

- `get_gae`: Calculates GAE advantages for a list of transitions
- `get_gae_with_default_last_value`: Handles GAE when the last value isn't explicitly provided
- `get_nstep_return_data`: Updates transitions with n-step information
- `get_train_sample`: Formats transitions into training samples with proper unrolling

### Importance Sampling Weights

`compute_importance_weights` calculates importance sampling weights for off-policy correction:

```python
# For discrete action spaces
rhos = compute_importance_weights(
    target_output,    # logits from target policy
    behaviour_output, # logits from behavior policy
    action,           # taken actions
    'discrete'        # action space type
)
```

Sources: [ding/rl_utils/adder.py:10-245](), [ding/rl_utils/isw.py:6-59]()

## Algorithm-specific Utilities

DI-engine provides specialized utility functions for various RL algorithms:

### V-trace Functions

V-trace is an off-policy correction method used in IMPALA:

- `vtrace_nstep_return`: Computes V-trace return targets
- `vtrace_advantage`: Computes advantages using V-trace
- `vtrace_error_discrete_action`: Calculates V-trace loss for discrete action spaces
- `vtrace_error_continuous_action`: Calculates V-trace loss for continuous action spaces

### Retrace Operation

- `compute_q_retraces`: Computes Q-retrace values for off-policy correction

### ACER Functions

- `acer_policy_error`: Calculates policy loss for ACER
- `acer_value_error`: Calculates value function loss for ACER
- `acer_trust_region_update`: Implements trust region updating for ACER

### PPG Functions

- `ppg_joint_error`: Calculates joint loss for Phasic Policy Gradient algorithm

### Other Algorithm-specific Functions

- `coma_error`: Calculates loss for Counterfactual Multi-Agent policy gradient
- `a2c_error`: Calculates loss for Advantage Actor-Critic (discrete actions)
- `a2c_error_continuous`: Calculates loss for A2C with continuous actions

Sources: [ding/rl_utils/vtrace.py:9-212](), [ding/rl_utils/retrace.py:7-56](), [ding/rl_utils/acer.py:8-124](), [ding/rl_utils/ppg.py:10-69](), [ding/rl_utils/coma.py:10-60](), [ding/rl_utils/a2c.py:10-88]()

## Risk-sensitive Functions

For risk-sensitive reinforcement learning, DI-engine provides several utility functions to transform probability distributions:

- `beta_function_map`: Dictionary mapping function names to implementations
- `cpw`: Cumulative Probability Weighting function (risk-averse for small values, risk-seeking for larger values)
- `CVaR`: Conditional Value at Risk function (risk-averse)
- `Pow`: Power function (risk-averse with eta < 0, risk-seeking with eta > 0)

These functions are used to implement risk-sensitive policies by transforming probability distributions before making decisions.

Sources: [ding/rl_utils/beta_function.py:7-67]()

## Integration with Policy System

The RL utilities are extensively used in the implementation of policy classes. Here's an example of how they integrate with the PPO policy:

```mermaid
flowchart TD
    subgraph "PPOPolicy"
        direction TD
        init["_init_learn()"]
        forward["_forward_learn()"]
        process["_process_transition()"]
        getTrain["_get_train_sample()"]
    end
    
    subgraph "RL Utilities Used"
        gae["get_gae()"]
        trainSample["get_train_sample()"]
        ppoError["ppo_error()"]
        ppoErrorCont["ppo_error_continuous()"]
    end
    
    forward --> ppoError
    forward --> ppoErrorCont
    getTrain --> gae
    getTrain --> trainSample
```

The PPO policy uses GAE for advantage estimation and specialized PPO error functions for discrete and continuous action spaces. The policy's `_get_train_sample` method processes transitions using the adder utilities to prepare data for training.

Sources: [ding/policy/ppo.py:117-518]()

## Performance Optimization

Many RL utility functions are optimized for performance using the `hpc_wrapper` decorator from the `ding.hpc_rl` module:

- `dist_nstep_td_error`
- `q_nstep_td_error`
- `gae`
- `upgo_loss`
- `vtrace_error_discrete_action`

This enables efficient computation on high-performance computing platforms by optimizing memory allocation and tensor operations.

Sources: [ding/rl_utils/td.py:407-413](), [ding/rl_utils/td.py:648-649](), [ding/rl_utils/gae.py:22-24](), [ding/rl_utils/upgo.py:71-76](), [ding/rl_utils/vtrace.py:66-71]()

## Data Structures

DI-engine uses named tuples to organize data for RL calculations. Common data structures include:

| Named Tuple | Purpose | Fields |
|-------------|---------|--------|
| `q_1step_td_data` | 1-step TD error for Q-learning | q, next_q, act, next_act, reward, done, weight |
| `v_1step_td_data` | 1-step TD error for value methods | v, next_v, reward, done, weight |
| `gae_data` | GAE calculation | value, next_value, reward, done, traj_flag |
| `nstep_return_data` | N-step return calculation | reward, next_value, done |
| `a2c_data` | A2C algorithm data | logit, action, value, adv, return_, weight |
| `vtrace_data` | V-trace algorithm data | target_output, behaviour_output, action, value, reward, weight |

These data structures provide a consistent interface for passing information between different components of the RL pipeline.

Sources: [ding/rl_utils/td.py:14-577](), [ding/rl_utils/gae.py:5](), [ding/rl_utils/vtrace.py:48-49](), [ding/rl_utils/a2c.py:6-7]()