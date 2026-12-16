# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [docs/release_notes.md](docs/release_notes.md)
- [setup.py](setup.py)

</details>



This document provides an introduction to the Isaac Gym Environments (IsaacGymEnvs) framework, a collection of high-performance GPU-accelerated physics simulation environments designed for reinforcement learning (RL) research in robotics. For more detailed information about specific components, please refer to the corresponding sections in subsequent pages of this documentation.

## Purpose and Scope

IsaacGymEnvs is designed to enable efficient training of reinforcement learning policies for robotics applications by leveraging NVIDIA's Isaac Gym physics simulation engine. The key advantages of this framework include:

- **GPU-accelerated physics simulation** allowing thousands of parallel environments
- **End-to-end GPU pipeline** eliminating CPU-GPU transfers during training
- **Vectorized environment design** for efficient batch processing
- **Domain randomization** capabilities for sim-to-real transfer
- **Variety of pre-built environments** for research benchmarking

This framework integrates with popular RL libraries (primarily RL-Games) and provides a consistent API for developing and training RL agents across diverse robotics tasks.

Sources: [README.md:1-10](), [setup.py:35-39]()

## System Architecture

IsaacGymEnvs follows a modular architecture designed to maximize performance while providing flexibility for research and development.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "IsaacGymEnvs Framework"
        A["isaacgymenvs.make()"] --> B["VecTask Base Class"]
        B --> C["Task Implementations"]
        C --> C1["Locomotion Tasks"]
        C --> C2["Manipulation Tasks"]
        C --> C3["Factory/Industrial Tasks"]
        
        D["Training System"] --> D1["train.py"]
        D1 --> D2["RL-Games Integration"]
        D1 --> D3["Hydra Configuration"]
        
        E["Domain Randomization"] --> E1["Manual DR"]
        E --> E2["Automatic DR (ADR)"]
        
        B <--> D
        E <--> B
    end
    
    subgraph "Isaac Gym Core"
        F["GPU Physics"]
        G["Rendering"]
    end
    
    B <--> F
    B <--> G
```

The architecture is structured around the `VecTask` base class, which provides the foundation for all environments. Task implementations extend this base class to define specific robotic tasks, and the training system interacts with these tasks through a standardized interface.

Sources: [docs/framework.md:6-15](), [README.md:146-151]()

### VecTask Class Hierarchy

```mermaid
classDiagram
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +reset()
        +reset_idx(env_ids)
        +step(actions)
        +apply_randomizations(dr_params)
    }
    
    class TaskImplementations {
        +AllegroHand
        +ShadowHand
        +Ant
        +Humanoid
        +AnymalTerrain
        +FrankaCabinet
        +FactoryTask
        +IndustRealTask
        +etc...
    }
    
    VecTask <|-- TaskImplementations
```

The `VecTask` base class provides the core functionality that all tasks build upon, including methods for simulation initialization, physics stepping, environment reset, and domain randomization.

Sources: [docs/framework.md:36-100](), [README.md:146-151]()

## Key Components

### Environment Creation API

IsaacGymEnvs provides a simple API to create vectorized environments through the `isaacgymenvs.make()` function. This creates standard Gym-compatible environments that can be used with various RL frameworks.

```python
import isaacgym
import isaacgymenvs
import torch

envs = isaacgymenvs.make(
    seed=0, 
    task="Ant", 
    num_envs=2000, 
    sim_device="cuda:0",
    rl_device="cuda:0",
)
```

This API makes it easy to integrate IsaacGymEnvs with third-party RL libraries beyond the built-in RL-Games integration.

Sources: [README.md:28-52]()

### Training Pipeline

The training process is managed through a training script (`train.py`) that leverages the Hydra configuration framework and integrates with RL-Games for reinforcement learning algorithms.

```mermaid
sequenceDiagram
    participant User
    participant train.py
    participant Hydra
    participant RLGames
    participant VecTask
    participant IsaacGym
    
    User->>train.py: python train.py task=TaskName
    train.py->>Hydra: Load configuration
    Hydra-->>train.py: Return config
    train.py->>VecTask: Create environment
    VecTask->>IsaacGym: Initialize simulation
    IsaacGym-->>VecTask: Return simulation handle
    train.py->>RLGames: Initialize algorithm
    
    loop Training Loop
        RLGames->>VecTask: Get observations
        VecTask-->>RLGames: Return observations
        RLGames->>RLGames: Compute actions
        RLGames->>VecTask: Apply actions
        VecTask->>IsaacGym: Step simulation
        VecTask->>VecTask: Compute rewards
        VecTask-->>RLGames: Return rewards
        RLGames->>RLGames: Update policy
    end
```

This diagram illustrates the flow of data and control during the training process, showing how the various components interact.

Sources: [README.md:57-85](), [docs/framework.md:7-34]()

### Available Environment Tasks

IsaacGymEnvs includes a variety of pre-built environment tasks across different categories:

| Category | Tasks | Description |
|----------|-------|-------------|
| Locomotion | Ant, Humanoid, AnymalTerrain, Ingenuity | Tasks focused on teaching agents to walk, run, or fly |
| Manipulation | AllegroHand, ShadowHand, FrankaCabinet, BallBalance | Dexterous manipulation tasks with robotic hands and arms |
| Factory/Industrial | FactoryTaskNutBoltPick, FactoryTaskNutBoltPlace, IndustRealTaskPegsInsert | Realistic industrial automation tasks |
| Motion-Based | HumanoidAMP | Tasks using motion capture data for realistic character animation |

Each task inherits from the `VecTask` base class and implements the specific simulation environment, reward function, and observation space needed for that task.

Sources: [README.md:146-154](), [docs/release_notes.md:11-71]()

### Domain Randomization

IsaacGymEnvs includes a robust domain randomization framework to help with sim-to-real transfer, allowing both manual and automatic domain randomization:

```mermaid
graph TD
    A["Domain Randomization"] --> B["Manual DR"]
    A --> C["Automatic DR (ADR)"]
    
    B --> B1["Physics Parameters"]
    B --> B2["Robot Parameters"]
    B --> B3["Environment Parameters"]
    
    C --> C1["Performance-based Adaptation"]
    C --> C2["Curriculum Learning"]
    
    D["VecTask.apply_randomizations()"] --> B
    D --> C
```

Domain randomization helps bridge the reality gap by varying simulation parameters during training, making policies more robust to real-world conditions.

Sources: [README.md:156-159](), [docs/release_notes.md:35-36]()

## Framework Benefits

### Performance

The main benefit of IsaacGymEnvs is its performance. By leveraging GPU-accelerated physics simulation and an end-to-end GPU pipeline, it can simulate thousands of environments in parallel, significantly speeding up RL training compared to traditional CPU-based simulators.

### Ease of Use

The framework provides a user-friendly API built on top of the Gym interface, making it compatible with existing RL codebases. Configuration is managed through Hydra, allowing for easy customization of environments and training parameters.

### Extensibility

Researchers can create custom tasks by extending the `VecTask` base class and implementing the required methods. The framework also supports integration with external RL libraries beyond the built-in RL-Games integration.

Sources: [README.md:8-23](), [docs/framework.md:103-178]()

## Version Information

The current version of IsaacGymEnvs is 1.5.1, which includes:

- Various benchmark environments for high-speed robot learning
- Integration with RL-Games for reinforcement learning algorithms
- Support for domain randomization and sim-to-real transfer
- Multi-GPU training capabilities
- Population-based training support

Sources: [docs/release_notes.md:1-82](), [setup.py:35-39]()

For information on getting started with IsaacGymEnvs, including installation and basic usage, see [Getting Started](#2).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [docs/release_notes.md](docs/release_notes.md)
- [setup.py](setup.py)

</details>



This document provides a step-by-step guide to setting up and running the IsaacGymEnvs framework for reinforcement learning with GPU-accelerated physics simulation. It covers installation, basic usage patterns, and essential command-line options. For more detailed information about specific tasks and environments, see [Environment Tasks](#4). For details on the core framework architecture, see [Core Framework](#3).

## Prerequisites

Before installing IsaacGymEnvs, you need to have the following:

1. A CUDA-capable NVIDIA GPU (for GPU acceleration)
2. Isaac Gym Preview 4 release (download from the [NVIDIA website](https://developer.nvidia.com/isaac-gym))
3. Python 3.6, 3.7, or 3.8

Sources: [README.md:10-19]()

## Installation

Installation involves two main steps: first installing Isaac Gym, then installing IsaacGymEnvs.

### 1. Install Isaac Gym

1. Download Isaac Gym Preview 4 from the [NVIDIA developer website](https://developer.nvidia.com/isaac-gym)
2. Follow the installation instructions provided in the Isaac Gym documentation
3. Verify installation by running one of the examples from Isaac Gym's `python/examples` directory, such as `joint_monkey.py`

### 2. Install IsaacGymEnvs

Once Isaac Gym is working, install the IsaacGymEnvs package:

```bash
pip install -e .
```

This will install the IsaacGymEnvs package and its dependencies, including:
- rl-games (for reinforcement learning algorithms)
- torch (PyTorch for neural networks)
- gym (standard RL environment interface)
- hydra-core (configuration management)
- other dependencies as specified in setup.py

Sources: [README.md:10-25](), [setup.py:14-29]()

## Creating Environments

IsaacGymEnvs provides a simple API for creating vectorized environments. Here's how to create an environment:

```python
import isaacgym
import isaacgymenvs
import torch

# Create a vectorized environment with 2000 parallel simulations
envs = isaacgymenvs.make(
    seed=0, 
    task="Ant", 
    num_envs=2000, 
    sim_device="cuda:0",
    rl_device="cuda:0",
)

# Get environment information
print("Observation space is", envs.observation_space)
print("Action space is", envs.action_space)

# Reset the environment
obs = envs.reset()

# Run a few random actions
for _ in range(20):
    random_actions = 2.0 * torch.rand((2000,) + envs.action_space.shape, device='cuda:0') - 1.0
    envs.step(random_actions)
```

The diagram below illustrates the environment creation process:

**Environment Creation Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Make as "isaacgymenvs.make()"
    participant TaskMap as "isaac_gym_task_map"
    participant VecTask as "VecTask"
    participant IsaacGym as "Isaac Gym"
    
    User->>Make: make(task="Ant", num_envs=2000, ...)
    Make->>TaskMap: Look up task class
    TaskMap-->>Make: Return task class (e.g., Ant)
    Make->>VecTask: Initialize environment
    VecTask->>VecTask: create_sim()
    VecTask->>IsaacGym: Initialize physics engine
    IsaacGym-->>VecTask: Return simulation handle
    VecTask->>VecTask: allocate_buffers()
    VecTask->>VecTask: prepare_sim()
    VecTask->>VecTask: set_viewer()
    VecTask-->>Make: Return initialized environment
    Make-->>User: Return environment
```

Sources: [README.md:28-52]()

## Running Training

IsaacGymEnvs uses RL Games for training reinforcement learning agents. The simplest way to start training is using the `train.py` script:

### Basic Training Command

```bash
python train.py task=Cartpole
```

This will train an agent for the Cartpole task using the default PPO configuration.

### More Complex Example

```bash
python train.py task=Ant headless=True
```

This trains an agent for the Ant locomotion task without rendering the simulation (headless mode), which typically runs faster.

**Training Execution Flow**

```mermaid
flowchart TD
    A["User: python train.py task=Ant"] --> B["Load Hydra configuration"]
    B --> C["Create environment (VecTask)"]
    C --> D["Initialize RL algorithm (RL Games)"]
    D --> E["Run training loop"]
    
    E --> F["Get observations"]
    F --> G["Compute actions"]
    G --> H["Apply actions to environment"]
    H --> I["Step simulation"]
    I --> J["Compute rewards"]
    J --> K["Update policy"]
    K --> E
    
    E --> L["Periodically save checkpoints"]
    E --> M["Training complete"]
```

Sources: [README.md:55-71](), [README.md:111-131]()

## Loading Trained Models

To load a trained model (checkpoint) and continue training:

```bash
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth
```

To only run inference (no training) with a trained model:

```bash
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth test=True num_envs=64
```

Sources: [README.md:87-108]()

## Command Line Arguments

The training script supports many command line arguments through Hydra configuration:

| Argument | Description | Default |
|----------|-------------|---------|
| `task=TASK` | Selects which environment to use | N/A |
| `train=TRAIN` | Selects training configuration | Defaults to `<TASK>PPO` |
| `num_envs=NUM_ENVS` | Number of parallel environments | Set in task config |
| `seed=SEED` | Random seed | Set in task config |
| `sim_device=SIM_DEVICE` | Device for physics simulation | `cuda:0` |
| `rl_device=RL_DEVICE` | Device for RL algorithm | `cuda:0` |
| `graphics_device_id=ID` | Vulkan graphics device ID | `0` |
| `pipeline=PIPELINE` | API pipeline (`gpu` or `cpu`) | `gpu` |
| `test=TEST` | If `True`, only runs inference | `False` |
| `checkpoint=PATH` | Path to checkpoint to load | None |
| `headless=HEADLESS` | Whether to run without rendering | `False` |
| `experiment=EXPERIMENT` | Name of the experiment | Same as task |
| `max_iterations=MAX` | Max number of training iterations | Set in task config |

You can also set variables in configuration files directly by using dot notation, e.g., `train.params.config.gamma=0.999`.

**Configuration System Architecture**

```mermaid
classDiagram
    class HydraConfig {
        config.yaml
        task/*.yaml
        train/*.yaml
    }
    
    class TaskConfig {
        name
        physics_engine
        env
    }
    
    class EnvConfig {
        numEnvs
        numObservations
        numActions
        clipObservations
        clipActions
    }
    
    class TrainConfig {
        params
        config
    }
    
    class RLGamesParams {
        seed
        gamma
        learning_rate
        max_epochs
        num_actors
    }
    
    HydraConfig --> TaskConfig
    HydraConfig --> TrainConfig
    TaskConfig --> EnvConfig
    TrainConfig --> RLGamesParams
```

Sources: [README.md:111-145]()

## Advanced Features

### Capturing Videos

You can capture videos of your trained agents:

```bash
python train.py capture_video=True capture_video_freq=1500 capture_video_len=100 force_render=False
```

This will automatically save videos in the `videos` folder.

### WandB Integration

To use Weights & Biases for tracking experiments:

```bash
python train.py wandb_activate=True wandb_entity=your_entity wandb_project=your_project
```

### Multi-GPU Training

For multi-GPU training:

```bash
torchrun --standalone --nnodes=1 --nproc_per_node=2 train.py multi_gpu=True task=Ant
```

Sources: [README.md:179-235]()

## Troubleshooting

If you encounter issues:

1. Make sure Isaac Gym is installed correctly by running examples from its `python/examples` directory
2. Check that your CUDA installation is working properly
3. Verify that you're using a compatible Python version (3.6, 3.7, or 3.8)
4. Submit issues through GitHub or the [Isaac Gym forum](https://forums.developer.nvidia.com/c/agx-autonomous-machines/isaac/isaac-gym/322)

Sources: [README.md:242-246]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [docs/release_notes.md](docs/release_notes.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing the IsaacGymEnvs repository and its dependencies. IsaacGymEnvs is a collection of reinforcement learning environments built on top of NVIDIA's Isaac Gym physics simulation platform. This page covers the prerequisites, installation steps, and verification procedures needed to get started with the framework.

For information on basic usage after installation, please see [Basic Usage](#2.2).

## Prerequisites

Before installing IsaacGymEnvs, ensure your system meets the following requirements:

1. **NVIDIA GPU** with compute capability 7.0+ (Pascal architecture or newer)
2. **CUDA** compatible with your GPU and system
3. **Python** 3.6, 3.7 or 3.8
4. **Git** for cloning the repository

### System Requirements Diagram

```mermaid
flowchart LR
    subgraph "Hardware Requirements"
        GPU["NVIDIA GPU (Compute 7.0+)"]
        CPU["CPU (any compatible with OS)"]
        RAM["RAM (8GB+ recommended)"]
    end
    
    subgraph "Software Prerequisites"
        CUDA["CUDA Toolkit"]
        Python["Python 3.6-3.8"]
        Git["Git"]
        OS["Operating System (Linux/Windows)"]
    end
    
    GPU --> CUDA
    Python --> IsaacGym["Isaac Gym"]
    IsaacGym --> IsaacGymEnvs["IsaacGymEnvs Repository"]
```

Sources: [README.md:11-20]()

## Installing Isaac Gym

IsaacGymEnvs requires the Isaac Gym simulator as its foundation. Follow these steps to install Isaac Gym:

1. Download Isaac Gym Preview 4 release from the [NVIDIA developer website](https://developer.nvidia.com/isaac-gym)
2. Extract the downloaded archive to your desired location
3. Follow the installation instructions in the Isaac Gym documentation
4. Verify Isaac Gym works by running an example:

```bash
cd isaacgym/python/examples
python joint_monkey.py
```

If the example runs successfully, Isaac Gym is installed correctly.

Sources: [README.md:13-19]()

## Installing IsaacGymEnvs

Once Isaac Gym is installed and working, you can install the IsaacGymEnvs repository:

1. Clone the IsaacGymEnvs repository:
   ```bash
   git clone https://github.com/isaac-sim/IsaacGymEnvs.git
   cd IsaacGymEnvs
   ```

2. Install the package in development mode:
   ```bash
   pip install -e .
   ```

This will install the package and all its dependencies listed in the setup.py file.

### Installation Process Diagram

```mermaid
sequenceDiagram
    participant User
    participant GPU as "NVIDIA GPU"
    participant IsaacGym as "Isaac Gym"
    participant IsaacGymEnvs as "IsaacGymEnvs"
    participant Dependencies as "Python Dependencies"
    
    User->>GPU: Ensure compatible GPU
    User->>IsaacGym: Download & Install
    User->>IsaacGym: Run sample (joint_monkey.py)
    IsaacGym-->>User: Sample runs successfully
    User->>IsaacGymEnvs: Clone repository
    User->>IsaacGymEnvs: Run "pip install -e ."
    IsaacGymEnvs->>Dependencies: Install required packages
    Dependencies-->>User: Installation complete
    User->>IsaacGymEnvs: Run verification test
    IsaacGymEnvs-->>User: Verification successful
```

Sources: [README.md:13-25](), [setup.py:1-49]()

## Dependencies

IsaacGymEnvs relies on several Python packages which are automatically installed when you run `pip install -e .`. The key dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| gym | 0.23.1 | OpenAI Gym interface |
| torch | - | PyTorch for deep learning |
| omegaconf | - | Configuration management |
| hydra-core | ≥1.2 | Configuration framework |
| rl-games | ≥1.6.0 | RL algorithms implementation |
| pyvirtualdisplay | - | Virtual display for headless rendering |
| urdfpy | 0.0.22 | URDF parsing |
| pysdf | 0.1.9 | SDF parsing |
| warp-lang | 0.10.1 | NVIDIA Warp for simulation |
| trimesh | 3.23.5 | Mesh processing utilities |

### Dependencies Relationship Diagram

```mermaid
graph TD
    IsaacGymEnvs["IsaacGymEnvs Package"]
    IsaacGym["Isaac Gym Core"]
    RLGames["rl-games"]
    PyTorch["torch"]
    Gym["gym==0.23.1"]
    Hydra["hydra-core>=1.2"]
    Omegaconf["omegaconf"]
    Jinja["jinja2"]
    PVDisplay["pyvirtualdisplay"]
    URDF["urdfpy==0.0.22"]
    SDF["pysdf==0.1.9"]
    Warp["warp-lang==0.10.1"]
    Trimesh["trimesh==3.23.5"]
    Termcolor["termcolor"]
    
    IsaacGymEnvs --> IsaacGym
    IsaacGymEnvs --> RLGames
    IsaacGymEnvs --> PyTorch
    IsaacGymEnvs --> Gym
    IsaacGymEnvs --> Hydra
    IsaacGymEnvs --> Omegaconf
    IsaacGymEnvs --> Jinja
    IsaacGymEnvs --> PVDisplay
    IsaacGymEnvs --> URDF
    IsaacGymEnvs --> SDF
    IsaacGymEnvs --> Warp
    IsaacGymEnvs --> Trimesh
    IsaacGymEnvs --> Termcolor
    
    Hydra --> Omegaconf
```

Sources: [setup.py:15-29]()

### Installing rl-games

The rl-games library is a key dependency for IsaacGymEnvs as it provides the reinforcement learning algorithms. It is automatically installed with IsaacGymEnvs, but if you need to install it manually:

```bash
pip install rl-games
```

Or to use the latest, unreleased version:

```bash
git clone https://github.com/Denys88/rl_games.git
cd rl_games
pip install -e .
```

Sources: [docs/framework.md:12-23]()

## Verifying Installation

To verify that IsaacGymEnvs is installed correctly, run a simple test with the Cartpole environment:

```bash
python train.py task=Cartpole
```

This should start training the Cartpole environment, and you should see a viewer window showing the cartpole task. If this works, your installation is successful.

### Components Interaction Diagram

```mermaid
graph TB
    subgraph "IsaacGymEnvs Framework"
        Make["isaacgymenvs.make()"]
        VecTask["VecTask Base Class"]
        EnvTasks["Environment Tasks"]
        TrainPipeline["Training Pipeline"]
        DR["Domain Randomization"]
    end
    
    subgraph "Core Dependencies"
        IsaacGym["Isaac Gym Simulator"]
        RLGames["RL Games Library"]
        PyTorch["PyTorch"]
        Hydra["Hydra Configuration"]
    end
    
    RLGames --> TrainPipeline
    PyTorch --> RLGames
    PyTorch --> VecTask
    Hydra --> TrainPipeline
    IsaacGym --> VecTask
    VecTask --> EnvTasks
    Make --> VecTask
    TrainPipeline --> EnvTasks
    DR --> EnvTasks
```

Sources: [README.md:57-62](), [docs/framework.md:34-40]()

## Troubleshooting

If you encounter issues during installation or when running IsaacGymEnvs, here are some common troubleshooting steps:

1. **Isaac Gym examples don't run**: Ensure your GPU drivers are up-to-date and compatible with your CUDA version.

2. **Missing dependencies**: If you encounter errors about missing packages, try installing them manually:
   ```bash
   pip install -r requirements.txt  # If available
   # or install the specific missing package
   pip install package_name
   ```

3. **CUDA errors**: Make sure your CUDA installation is compatible with your GPU and PyTorch version.

4. **Hydra configuration errors**: Check that you have hydra-core version 1.2 or higher installed:
   ```bash
   pip install --upgrade hydra-core
   ```

5. **For more detailed troubleshooting**: Check the Isaac Gym installation documentation or post issues on the [Isaac Gym forum](https://forums.developer.nvidia.com/c/agx-autonomous-machines/isaac/isaac-gym/322).

Sources: [README.md:242-246](), [docs/release_notes.md:12-13]()

## Version Compatibility

IsaacGymEnvs is continuously updated. The latest release (as of writing) is version 1.5.1. When installing, be aware of these version compatibilities:

| IsaacGymEnvs Version | Required Isaac Gym Version | Key Features Added |
|----------------------|---------------------------|-------------------|
| 1.5.1 | Preview 4 | Bug fixes for IndustRealSim |
| 1.5.0 | Preview 4 | Added IndustReal environments, Updated hydra to 1.2 |
| 1.4.0 | Preview 4 | Added DexPBT, multi-node training support |
| 1.3.x | Preview 4 | Added DeXtreme environments, SAC training examples |
| 1.2.0 | Preview 4 | Added AMP training environment |
| 1.1.0 | Preview 4 | Added Anymal Rough Terrain and Trifinger |
| 1.0.0 | Preview 4 | Initial release |

Sources: [docs/release_notes.md:1-82]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [isaacgymenvs/__init__.py](isaacgymenvs/__init__.py)
- [isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py](isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py)
- [isaacgymenvs/tasks/amp/utils_amp/gym_util.py](isaacgymenvs/tasks/amp/utils_amp/gym_util.py)
- [isaacgymenvs/tasks/amp/utils_amp/logger.py](isaacgymenvs/tasks/amp/utils_amp/logger.py)

</details>



This guide provides essential information on how to get started with Isaac Gym Environments after completing the installation. It covers creating environments, running basic training, and working with pre-trained models. For detailed installation instructions, see [Installation](#2.1).

## Creating Environments

Isaac Gym Environments provides a simple API for creating vectorized reinforcement learning environments. The primary way to create an environment is through the `isaacgymenvs.make()` function.

```python
import isaacgym
import isaacgymenvs
import torch

# Create a vectorized environment with 2000 parallel environments
envs = isaacgymenvs.make(
    seed=0,
    task="Ant",  # Choose task from available environments
    num_envs=2000,  # Number of parallel environments
    sim_device="cuda:0",  # Device for physics simulation
    rl_device="cuda:0",  # Device for RL algorithm
)

# Check environment specifications
print("Observation space is", envs.observation_space)
print("Action space is", envs.action_space)

# Reset the environment to get initial observations
obs = envs.reset()

# Run a few random actions
for _ in range(20):
    random_actions = 2.0 * torch.rand((2000,) + envs.action_space.shape, device='cuda:0') - 1.0
    envs.step(random_actions)
```

Sources: [README.md:32-52](), [isaacgymenvs/__init__.py:14-55]()

### Environment Creation Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "isaacgymenvs.make()"
    participant Hydra as "Hydra Config"
    participant Creator as "rlgames_env_creator"
    participant Sim as "Isaac Gym Simulation"
    
    User->>API: make(task="Ant", num_envs=2000, etc.)
    API->>Hydra: compose(config_name="config", overrides=["task=Ant"])
    Hydra-->>API: Return task config
    API->>Creator: get_rlgames_env_creator(config)
    Creator->>Sim: Create simulation
    Creator->>Creator: Create VecTask environment
    Creator-->>API: Return environment
    API-->>User: Return initialized VecEnv
```

Sources: [isaacgymenvs/__init__.py:14-55]()

## Running Training

The simplest way to train a policy is using the included `train.py` script. This script uses Hydra for configuration management, allowing for easy parameter customization through command-line arguments.

### Basic Training Command

```bash
# Train a Cartpole agent - a good starting point
python train.py task=Cartpole

# Train an Ant locomotion policy
python train.py task=Ant
```

By default, a preview window will show the training process. Press the `v` key to toggle the rendering, which allows training to proceed faster when disabled. Press `esc` to stop training early.

Sources: [README.md:55-75]()

### Headless Training

For faster training without visualization:

```bash
# Train headlessly (no visualization)
python train.py task=Ant headless=True
```

Sources: [README.md:78-85]()

### Training Flow

```mermaid
flowchart TD
    A["train.py"] --> B["Load Configuration via Hydra"]
    B --> C["Create Environment via isaacgymenvs.make()"]
    C --> D["Initialize RL Algorithm (RL Games)"]
    D --> E["Training Loop"]
    E --> |"Collect Experience"| F["Get Observations"]
    F --> G["Compute Actions"]
    G --> H["Apply Actions to Environment"]
    H --> I["Step Simulation"]
    I --> J["Compute Rewards"]
    J --> K["Update Policy"]
    K --> |"Loop"| E
    K --> |"Periodic"| L["Save Checkpoint"]
```

Sources: [README.md:112-132](), [docs/framework.md:31-34]()

## Loading Trained Models

Checkpoints are saved in the folder `runs/EXPERIMENT_NAME/nn` where `EXPERIMENT_NAME` defaults to the task name but can be overridden.

### Continuing Training

To continue training from a saved checkpoint:

```bash
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth
```

Sources: [README.md:88-96]()

### Running Inference (No Training)

To run only inference using a trained model:

```bash
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth test=True num_envs=64
```

This loads the model and runs it without further training. Using fewer environments (`num_envs=64`) reduces computational overhead during visualization.

Sources: [README.md:98-104]()

## Key Command-Line Arguments

Isaac Gym Environments uses [Hydra](https://hydra.cc/) for configuration management. Here are the most important command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `task=TASK` | Selects which environment to use | - |
| `train=TRAIN` | Selects training configuration | Based on task |
| `num_envs=NUM_ENVS` | Number of parallel environments | From task config |
| `seed=SEED` | Random seed | From task config |
| `sim_device=SIM_DEVICE` | Device for physics simulation | `cuda:0` |
| `rl_device=RL_DEVICE` | Device for RL algorithm | `cuda:0` |
| `graphics_device_id=ID` | Vulkan graphics device ID | `0` |
| `pipeline=PIPELINE` | API pipeline (`gpu` or `cpu`) | `gpu` |
| `test=TEST` | Run inference only (no training) | `False` |
| `checkpoint=PATH` | Checkpoint path to load | - |
| `headless=HEADLESS` | Run without visualization | `False` |
| `experiment=NAME` | Experiment name | Task name |

Sources: [README.md:112-132]()

## Interacting with the Viewer

When running with visualization enabled, you can interact with the viewer using these keys:

| Key | Action |
|-----|--------|
| `v` | Toggle rendering on/off to speed up training |
| `esc` | Stop training and exit |
| `Tab` | Toggle the left panel |
| `R` | Begin video recording |

Sources: [docs/framework.md:219-225]()

## Capturing Videos

You can capture videos of agents' performance using the standard gym API or with command-line arguments:

### Programmatic Video Capture

```python
import gym
import isaacgym
import isaacgymenvs
import torch

# Create environment with video capture settings
envs = isaacgymenvs.make(
    seed=0, 
    task="Ant", 
    num_envs=64, 
    sim_device="cuda:0",
    rl_device="cuda:0",
    virtual_screen_capture=True,
)
envs.is_vector_env = True

# Wrap with video recorder
envs = gym.wrappers.RecordVideo(
    envs,
    "./videos",
    step_trigger=lambda step: step % 10000 == 0,  # Record every 10000 steps
    video_length=100  # Record 100 frames per video
)
```

Sources: [README.md:186-221]()

### Command-Line Video Capture

```bash
python train.py capture_video=True capture_video_freq=1500 capture_video_len=100 force_render=False
```

Sources: [README.md:227-229]()

## Environment Architecture Overview

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +step(actions)
        +reset()
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class TaskImplementations {
        +AllegroHand
        +Ant
        +Humanoid
        +FrankaCabinet
        +etc...
    }
    
    Env <|-- VecTask
    VecTask <|-- TaskImplementations
```

This diagram shows the inheritance hierarchy of environments. All environment tasks inherit from the `VecTask` base class, which provides the core functionality for vectorized environments.

Sources: [docs/framework.md:36-98]()

## Available Tasks

Isaac Gym Environments provides a wide range of pre-built tasks for reinforcement learning:

| Category | Tasks |
|----------|-------|
| Locomotion | Ant, Humanoid, Anymal, Ingenuity |
| Manipulation | AllegroHand, ShadowHand, FrankaCabinet |
| Simple Controls | Cartpole, BallBalance |
| Advanced | HumanoidAMP, Factory Tasks, DeXtreme |

Sources: [README.md:146-153](), [README.md:118-119]()

When training, simply specify the desired task with the `task=` parameter:

```bash
python train.py task=Cartpole  # Simple balancing task
python train.py task=Ant       # Locomotion task
python train.py task=ShadowHand  # Dexterous manipulation
```

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



The Core Framework of IsaacGymEnvs provides the foundation for creating, managing, and training reinforcement learning agents in physics-based environments. This document outlines the architecture and key components that enable high-performance, GPU-accelerated simulation of robotics environments across multiple parallel instances.

For information about creating custom tasks, see [Extending the Framework](#7).

## Environment Architecture

The Core Framework is built around a hierarchical class structure that provides standardized interfaces for reinforcement learning algorithms to interact with physics simulations.

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +allocate_buffers()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +observation_space
        +action_space
        +num_envs
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +apply_randomizations(dr_params)
        +render()
    }
    
    class TaskImplementations {
        +Ant
        +Humanoid
        +ShadowHand
        +FrankaCabinet
        +etc...
    }
    
    Env <|-- VecTask
    VecTask <|-- TaskImplementations
```

**Diagram: Class Hierarchy in the Core Framework**

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:67-207](isaacgymenvs/tasks/base/vec_task.py:67-207)
- [docs/framework.md:36-63](docs/framework.md:36-63)

### Base Classes

The framework consists of two main base classes:

1. **Env**: An abstract base class that defines the interface for all environments, including methods for stepping through simulations, resetting environments, and accessing observation and action spaces.

2. **VecTask**: The primary class that extends `Env` and implements common functionality for vectorized environments. This class handles:
   - Creation and management of the simulation
   - Observation and reward buffers
   - Physics stepping
   - Rendering
   - Domain randomization

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:67-206](isaacgymenvs/tasks/base/vec_task.py:67-206)
- [isaacgymenvs/tasks/base/vec_task.py:207-1196](isaacgymenvs/tasks/base/vec_task.py:207-1196)

## Environment Creation

The framework provides a streamlined approach to creating vectorized environments through the `isaacgymenvs.make()` function.

```mermaid
sequenceDiagram
    participant User
    participant make as "isaacgymenvs.make()"
    participant TaskMap as "isaacgym_task_map"
    participant TaskClass as "Task Class"
    participant VecTask as "VecTask"
    participant IsaacGym as "Isaac Gym API"
    
    User->>make: make(seed, task_name, num_envs, ...)
    make->>TaskMap: Look up task by name
    TaskMap->>make: Return task class
    make->>TaskClass: Create task instance
    TaskClass->>VecTask: Initialize base class
    VecTask->>IsaacGym: create_sim()
    IsaacGym-->>VecTask: Return simulation handle
    VecTask->>VecTask: allocate_buffers()
    VecTask->>VecTask: set_viewer()
    VecTask-->>TaskClass: Base initialization complete
    TaskClass-->>make: Return initialized task
    make-->>User: Return environment
```

**Diagram: Environment Creation Flow**

Sources:
- [train.py:123-145](train.py:123-145)
- [isaacgymenvs/utils/rlgames_utils.py:53-127](isaacgymenvs/utils/rlgames_utils.py:53-127)

### Environment Creation Parameters

When creating environments, several key parameters can be configured:

| Parameter | Description |
|-----------|-------------|
| `seed` | Random seed for reproducibility |
| `task_name` | Name of the task to create (e.g., "Ant", "Humanoid") |
| `num_envs` | Number of parallel environments to simulate |
| `sim_device` | Device for physics simulation (e.g., "cuda:0" or "cpu") |
| `rl_device` | Device for RL algorithms (e.g., "cuda:0") |
| `graphics_device_id` | Graphics device ID for rendering |
| `headless` | Whether to run without visualization |
| `force_render` | Whether to always render in each step |
| `virtual_screen_capture` | Enable screen capture for RGB array rendering |

Sources:
- [train.py:123-145](train.py:123-145)
- [README.md:38-52](README.md:38-52)

## Simulation Step Cycle

The core of the framework is the simulation step cycle, which defines how actions are applied, physics is simulated, and observations are collected.

```mermaid
flowchart TD
    A["step(actions)"] --> B["pre_physics_step(actions)"]
    B --> C["simulate physics for control_freq_inv steps"]
    C --> D["post_physics_step()"]
    D --> E["compute rewards"]
    E --> F["check for environment resets"]
    F --> G["return observations, rewards, resets, info"]
    
    subgraph "Task-specific implementation"
        B
        D
        E
    end
    
    subgraph "VecTask implementation"
        A
        C
        F
        G
    end
```

**Diagram: Simulation Step Cycle**

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:360-408](isaacgymenvs/tasks/base/vec_task.py:360-408)

### Key Components of the Step Cycle

1. **Pre-Physics Step**:
   - Task-specific implementation that applies actions to the environment
   - Must be implemented by derived task classes
   
2. **Physics Simulation**:
   - Simulates the environment for a specified number of physics steps
   - Controlled by `control_freq_inv` parameter
   
3. **Post-Physics Step**:
   - Task-specific implementation that computes observations and rewards
   - Must be implemented by derived task classes
   
4. **Observation and Reward Processing**:
   - Updates observation and reward buffers
   - Handles domain randomization if enabled
   - Clips observations to specified ranges

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:348-358](isaacgymenvs/tasks/base/vec_task.py:348-358)
- [isaacgymenvs/tasks/base/vec_task.py:360-408](isaacgymenvs/tasks/base/vec_task.py:360-408)

## Buffer Management

The `VecTask` class manages several essential buffers for reinforcement learning:

| Buffer | Description | Shape |
|--------|-------------|-------|
| `obs_buf` | Observation buffer | (num_envs, num_observations) |
| `states_buf` | State buffer for asymmetric actor-critic | (num_envs, num_states) |
| `rew_buf` | Reward buffer | (num_envs) |
| `reset_buf` | Reset indicators | (num_envs) |
| `timeout_buf` | Timeout indicators | (num_envs) |
| `progress_buf` | Step counters | (num_envs) |
| `randomize_buf` | Domain randomization counters | (num_envs) |

These buffers are allocated on the appropriate device (CPU or GPU) and provide the interface between the physics simulation and the reinforcement learning algorithms.

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:301-325](isaacgymenvs/tasks/base/vec_task.py:301-325)

## Training Integration

The core framework integrates with RL Games for training through a well-defined interface.

```mermaid
sequenceDiagram
    participant train as "train.py"
    participant Hydra as "Hydra Config"
    participant RLGames as "RL Games"
    participant RLGPUEnv as "RLGPUEnv Wrapper"
    participant VecTask as "VecTask Environment"
    
    train->>Hydra: Load configuration
    Note over train,Hydra: Config includes task and training parameters
    
    train->>VecTask: Create environment via isaacgymenvs.make()
    
    train->>RLGPUEnv: Wrap environment for RL Games
    RLGPUEnv->>VecTask: Wrap environment interface
    
    train->>RLGames: Initialize algorithms with config
    
    loop Training Loop
        RLGames->>RLGPUEnv: Get observations
        RLGPUEnv->>VecTask: Call env.step() or env.reset()
        VecTask-->>RLGPUEnv: Return observations, rewards, dones, info
        RLGPUEnv-->>RLGames: Return processed observations
        
        RLGames->>RLGames: Compute actions using policy
        RLGames->>RLGPUEnv: Apply actions
        RLGPUEnv->>VecTask: Pass actions to env.step()
        
        RLGames->>RLGames: Update policy with collected experiences
    end
    
    train->>train: Save trained model
```

**Diagram: Training Integration**

Sources:
- [train.py:70-216](train.py:70-216)
- [isaacgymenvs/utils/rlgames_utils.py:242-296](isaacgymenvs/utils/rlgames_utils.py:242-296)

### RL Games Integration Components

1. **Environment Wrappers**:
   - `RLGPUEnv`: Standard wrapper for vectorized environments
   - `ComplexObsRLGPUEnv`: Wrapper for environments with complex observation spaces

2. **Observers**:
   - `RLGPUAlgoObserver`: Monitors training statistics and logs them
   - `MultiObserver`: Allows combining multiple observers

3. **Training Configuration**:
   - Managed through Hydra configuration system
   - Includes algorithm parameters, network architecture, and training hyperparameters

Sources:
- [isaacgymenvs/utils/rlgames_utils.py:130-423](isaacgymenvs/utils/rlgames_utils.py:130-423)
- [train.py:38-69](train.py:38-69)

## Configuration System

The framework uses Hydra for configuration management, allowing for flexible and modular configuration of tasks and training algorithms.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Hydra"]
    B --> C1["Base Config (config.yaml)"]
    C1 --> D["Merged Configuration"]
    
    B --> C2["Task Config (task/Ant.yaml)"]
    C2 --> D
    
    B --> C3["Training Config (train/AntPPO.yaml)"]
    C3 --> D
    
    D --> E["train.py"]
    E --> F["Environment Creation"]
    E --> G["Training Setup"]
```

**Diagram: Configuration System**

Sources:
- [train.py:71-72](train.py:71-72)
- [isaacgymenvs/cfg/config.yaml:1-73](isaacgymenvs/cfg/config.yaml:1-73)
- [README.md:112-141](README.md:112-141)

### Key Configuration Categories

| Configuration | Purpose | Example File |
|---------------|---------|--------------|
| Base Config | Global settings | `config.yaml` |
| Task Config | Environment-specific settings | `task/Ant.yaml` |
| Training Config | Algorithm parameters | `train/AntPPO.yaml` |

The configuration system enables:
- Command-line overrides for experiments
- Structured organization of parameters
- Default values with environment-specific overrides
- Integration with training algorithms

Sources:
- [README.md:112-141](README.md:112-141)

## Domain Randomization Support

The Core Framework includes built-in support for domain randomization, which is crucial for sim-to-real transfer in robotics applications.

```mermaid
flowchart TD
    A["apply_randomizations()"] --> B["Determine Randomization Scope"]
    B --> C1["Non-environment Parameters"]
    B --> C2["Environment-specific Parameters"]
    
    C1 --> D1["Observations"]
    C1 --> D2["Actions"]
    C1 --> D3["Simulation Parameters"]
    
    C2 --> E1["Actor Properties"]
    E1 --> F1["DOF Properties"]
    E1 --> F2["Rigid Body Properties"]
    E1 --> F3["Rigid Shape Properties"]
    
    D1 --> G["Apply Distribution"]
    D2 --> G
    D3 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    
    G --> H1["Uniform Distribution"]
    G --> H2["Gaussian Distribution"]
    G --> H3["LogUniform Distribution"]
    
    H1 --> I["Apply Operation"]
    H2 --> I
    H3 --> I
    
    I --> J1["Additive"]
    I --> J2["Scaling"]
```

**Diagram: Domain Randomization System**

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:610-740](isaacgymenvs/tasks/base/vec_task.py:610-740)
- [isaacgymenvs/utils/dr_utils.py:35-228](isaacgymenvs/utils/dr_utils.py:35-228)

### Domain Randomization Components

1. **Randomization Types**:
   - Observations: Modify agent observations
   - Actions: Modify agent actions
   - Simulation Parameters: Modify physics simulation parameters
   - Actor Properties: Modify robot properties (stiffness, damping, etc.)

2. **Distribution Types**:
   - Uniform: Random values from a uniform distribution
   - Gaussian: Random values from a normal distribution
   - LogUniform: Random values from a log-uniform distribution

3. **Operations**:
   - Additive: Add random values to parameters
   - Scaling: Multiply parameters by random values

4. **Scheduling**:
   - Linear: Gradually increase randomization over time
   - Constant: Apply randomization after a specified number of steps

Sources:
- [isaacgymenvs/utils/dr_utils.py:71-132](isaacgymenvs/utils/dr_utils.py:71-132)
- [isaacgymenvs/tasks/base/vec_task.py:610-740](isaacgymenvs/tasks/base/vec_task.py:610-740)

## Summary

The Core Framework of IsaacGymEnvs provides a comprehensive foundation for reinforcement learning in physics-based environments. Key advantages include:

1. **Vectorized Execution**: Simulates hundreds or thousands of environments in parallel for efficient data collection
2. **GPU Acceleration**: Leverages GPU for physics simulation and RL computation
3. **Standardized Interface**: Provides a consistent API for different tasks and algorithms
4. **Domain Randomization**: Built-in support for sim-to-real transfer techniques
5. **Flexible Configuration**: Hydra-based configuration system for easy experiment management

Understanding the Core Framework is essential for both using the provided environments and extending the system with custom tasks and training algorithms.

Sources:
- [README.md:6-14](README.md:6-14)
- [docs/framework.md:1-45](docs/framework.md:1-45)

---

# Page: Environment Creation

# Environment Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [isaacgymenvs/__init__.py](isaacgymenvs/__init__.py)
- [isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py](isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py)
- [isaacgymenvs/tasks/amp/utils_amp/gym_util.py](isaacgymenvs/tasks/amp/utils_amp/gym_util.py)
- [isaacgymenvs/tasks/amp/utils_amp/logger.py](isaacgymenvs/tasks/amp/utils_amp/logger.py)

</details>



This page explains how environments are created and initialized in the IsaacGymEnvs framework. The framework provides a simple but powerful API for creating vectorized environments that leverage NVIDIA's GPU-accelerated physics simulation. For information about the base `VecTask` class that powers these environments, see [VecTask Class](#3.2).

## Overview

IsaacGymEnvs provides the `isaacgymenvs.make()` function as the primary entry point for creating environments. This function handles all the complexity of setting up GPU-accelerated physics simulations with multiple parallel environments, allowing users to focus on developing reinforcement learning algorithms rather than dealing with simulation setup.

The environment creation process involves:
1. Loading task configuration using Hydra
2. Setting up the physics simulation
3. Creating the vectorized environment
4. Configuring observation and action spaces

## The `make()` Function

The primary API for creating environments is the `isaacgymenvs.make()` function, which creates a vectorized environment based on the specified task.

```mermaid
flowchart TD
    A["isaacgymenvs.make()"] --> B["Load Configuration"]
    B --> C["Create Environment Creator"]
    C --> D["Initialize Physics Simulation"]
    D --> E["Create VecTask Instance"]
    E --> F["Return Environment"]
```

The function signature and parameters are:

```python
def make(
    seed: int,                    # Random seed for reproducibility
    task: str,                    # Task name (e.g., "Ant", "Humanoid", "ShadowHand")
    num_envs: int,                # Number of parallel environments
    sim_device: str,              # Device for physics simulation (e.g., "cuda:0", "cpu")
    rl_device: str,               # Device for RL algorithms (e.g., "cuda:0", "cpu")
    graphics_device_id: int = -1, # Graphics device ID for rendering
    headless: bool = False,       # Whether to run without visualization
    multi_gpu: bool = False,      # Whether to use multiple GPUs
    virtual_screen_capture: bool = False, # Enable virtual screen capture
    force_render: bool = True,    # Force rendering
    cfg: DictConfig = None        # Optional Hydra config
)
```

Sources: [isaacgymenvs/__init__.py:14-55](), [README.md:28-52]()

## Basic Usage

Here's a basic example of creating an environment and running random actions:

```python
import isaacgym
import isaacgymenvs
import torch

num_envs = 2000

envs = isaacgymenvs.make(
    seed=0, 
    task="Ant", 
    num_envs=num_envs, 
    sim_device="cuda:0",
    rl_device="cuda:0",
)
print("Observation space is", envs.observation_space)
print("Action space is", envs.action_space)
obs = envs.reset()
for _ in range(20):
    random_actions = 2.0 * torch.rand((num_envs,) + envs.action_space.shape, device='cuda:0') - 1.0
    envs.step(random_actions)
```

Sources: [README.md:32-52]()

## Environment Creation Process

Let's explore the environment creation process in detail:

```mermaid
sequenceDiagram
    participant User
    participant make as isaacgymenvs.make()
    participant Hydra
    participant EnvCreator as get_rlgames_env_creator
    participant VecTask
    participant IsaacGym as Isaac Gym Physics

    User->>make: Call with task name and params
    
    alt No config provided
        make->>Hydra: Initialize and compose config
        Hydra-->>make: Return task config
        make->>make: Set numEnvs in config
    else
        make->>make: Use provided config
    end
    
    make->>EnvCreator: get_rlgames_env_creator(...)
    EnvCreator-->>make: Return environment creator function
    make->>EnvCreator: Call environment creator function
    
    EnvCreator->>VecTask: Create task-specific VecTask
    VecTask->>IsaacGym: create_sim()
    IsaacGym-->>VecTask: Return simulation handle
    VecTask->>VecTask: Set up obs/action spaces
    VecTask->>VecTask: Allocate buffers
    VecTask-->>EnvCreator: Return initialized VecTask
    
    EnvCreator-->>make: Return environment
    make-->>User: Return environment
```

When `make()` is called, it performs the following steps:

1. **Configuration Loading**: If a configuration is not provided, Hydra is used to load the configuration for the specified task from `isaacgymenvs/cfg/task/`.

2. **Environment Creator**: The function calls `get_rlgames_env_creator()` to create a function that will instantiate the environment.

3. **Task Instantiation**: The created function then creates an instance of the task-specific `VecTask` subclass that implements the environment logic.

4. **Simulation Setup**: The `VecTask` instance initializes the Isaac Gym physics simulation and sets up the environments.

5. **Buffer Allocation**: Buffers for observations, rewards, resets, etc. are allocated on the specified device.

Sources: [isaacgymenvs/__init__.py:14-55](), [docs/framework.md:39-101]()

## Environment and Task Relationship

The environment creation process maps task names to concrete implementations of the `VecTask` class.

```mermaid
classDiagram
    class VecTask {
        <<Abstract>>
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +render()
    }
    
    class Ant {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class Humanoid {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class ShadowHand {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class AllegroHand {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    VecTask <|-- Ant
    VecTask <|-- Humanoid
    VecTask <|-- ShadowHand
    VecTask <|-- AllegroHand
```

Each task implements:

1. **`create_sim()`**: Sets up the simulation environment and creates the robot and terrain
2. **`pre_physics_step(actions)`**: Applies actions to the simulation before physics stepping
3. **`post_physics_step()`**: Computes rewards and observations after physics stepping

Sources: [docs/framework.md:147-164]()

## Configuration System

IsaacGymEnvs uses Hydra for configuration management. When creating an environment, the `make()` function composes a configuration for the specified task.

```mermaid
graph TD
    A["isaacgymenvs.make(task='Ant')"] --> B["Hydra Configuration Loading"]
    B --> C["cfg/config.yaml (Base)"]
    B --> D["cfg/task/Ant.yaml (Task-specific)"]
    C --> E["Merged Configuration"]
    D --> E
    E --> F["Environment Creation"]
```

The configuration includes parameters such as:
- Number of environments (`numEnvs`)
- Observation and action dimensions
- Physics parameters
- Reward function weights
- Domain randomization settings

Sources: [README.md:112-141](), [isaacgymenvs/__init__.py:29-41]()

## Creating Custom Environments

To create a custom environment, you need to:

1. Create a class that inherits from `VecTask`
2. Implement the required methods: `create_sim()`, `pre_physics_step()`, and `post_physics_step()`
3. Create configuration files for your task
4. Add your task to the task map in `isaacgymenvs/tasks/__init__.py`

A minimal implementation would look like:

```python
from isaacgymenvs.tasks.base.vec_task import VecTask

class MyNewTask(VecTask):
    def __init__(self, cfg, sim_device, headless):
        super().__init__(cfg=cfg)
        
    def create_sim(self):
        # Set up simulation environment
        # Create robots, terrain, etc.
        
    def pre_physics_step(self, actions):
        # Apply actions to robots
        
    def post_physics_step(self):
        # Compute rewards and observations
        # Return obs, rewards, dones, info
```

Sources: [docs/framework.md:103-187]()

## Conclusion

The environment creation process in IsaacGymEnvs provides a clean, efficient way to set up GPU-accelerated physics simulations for reinforcement learning. By using the `make()` function, users can easily create vectorized environments for a variety of tasks, enabling efficient training of RL policies.

For more details on the individual tasks available in the framework, see [Environment Tasks](#4), and for information on the training pipeline, see [Training Pipeline](#3.3).

Sources: [README.md:28-52](), [isaacgymenvs/__init__.py:14-55](), [docs/framework.md:39-101]()

---

# Page: VecTask Class

# VecTask Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)

</details>



This document provides technical details about the `VecTask` class, the core base class that powers all simulation environments in the IsaacGymEnvs framework. This class serves as the interface between reinforcement learning algorithms and the Isaac Gym physics simulation.

For information about creating custom environments based on VecTask, see [Creating Custom Tasks](#7.1). For details about the environment creation process, see [Environment Creation](#3.1).

## Overview

The `VecTask` class provides a standardized interface for vectorized reinforcement learning environments in IsaacGymEnvs. It handles the simulation lifecycle, observation and action processing, domain randomization, and rendering. All specific task environments (like Ant, Humanoid, AllegroHand, etc.) inherit from this class.

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +allocate_buffers()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +apply_randomizations(dr_params)
    }
    
    class SpecificTasks {
        +Ant
        +Humanoid
        +ShadowHand
        +AllegroHand
        +FrankaCabinet
        +OtherTasks...
    }
    
    Env <|-- VecTask
    VecTask <|-- SpecificTasks
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:207-211](). [README.md:150-152]().

## Key Responsibilities

The `VecTask` class has several key responsibilities:

1. **Environment Creation**: Initializes and manages Isaac Gym simulation environments
2. **Buffer Management**: Allocates and manages tensors for observations, states, rewards, etc.
3. **Simulation Control**: Controls physics stepping and provides hooks for pre- and post-physics operations
4. **Rendering**: Handles visualization and camera management
5. **Domain Randomization**: Provides mechanisms for randomizing physical properties for sim-to-real transfer
6. **Environment Reset**: Manages environment resets (full and partial)

Sources: [isaacgymenvs/tasks/base/vec_task.py:211-230]().

## Class Structure and Inheritance

`VecTask` inherits from the abstract `Env` class and provides concrete implementations of its abstract methods. All specific task environments (like Ant, Humanoid, etc.) inherit from `VecTask`.

```mermaid
graph TD
    subgraph "Inheritance Hierarchy"
        A["Env (Abstract)"] --> B["VecTask"]
        B --> C1["Locomotion Tasks"]
        B --> C2["Manipulation Tasks"]
        B --> C3["Advanced Tasks"]
        
        C1 --> D1["Ant"]
        C1 --> D2["Humanoid"]
        C1 --> D3["AnymalTerrain"]
        
        C2 --> E1["AllegroHand"]
        C2 --> E2["ShadowHand"]
        C2 --> E3["FrankaCabinet"]
        
        C3 --> F1["HumanoidAMP"]
        C3 --> F2["Factory Tasks"]
    end
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:67-207](), [isaacgymenvs/tasks/base/vec_task.py:207-840]().

## Initialization and Setup

When initializing a `VecTask`, several important operations occur:

1. Configuration processing
2. Device setup (CPU/GPU)
3. Simulation creation
4. Buffer allocation
5. Viewer setup

Here's a breakdown of the initialization process:

```mermaid
sequenceDiagram
    participant Task as Task Class
    participant VecTask as VecTask.__init__
    participant Env as Env.__init__
    participant Sim as Isaac Gym Simulation
    
    Task->>VecTask: Initialize with config
    VecTask->>Env: Call parent constructor
    Env->>Env: Process config
    Env->>Env: Setup device settings
    Env->>VecTask: Return to VecTask init
    VecTask->>VecTask: Parse simulation parameters
    VecTask->>Sim: create_sim()
    Sim-->>VecTask: Return simulation handle
    VecTask->>Sim: prepare_sim()
    VecTask->>VecTask: set_viewer()
    VecTask->>VecTask: allocate_buffers()
    VecTask-->>Task: Initialization complete
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:211-269](), [isaacgymenvs/tasks/base/vec_task.py:326-342]().

## Core Buffers

The `VecTask` class allocates several important tensor buffers that are used throughout the reinforcement learning process:

| Buffer Name      | Shape                  | Description                                        |
|------------------|------------------------|----------------------------------------------------|
| `obs_buf`        | (num_envs, num_obs)    | Stores observations for each environment           |
| `states_buf`     | (num_envs, num_states) | Stores privileged states for asymmetric actor-critic |
| `rew_buf`        | (num_envs)             | Stores rewards for each environment                |
| `reset_buf`      | (num_envs)             | Indicates which environments need to be reset      |
| `timeout_buf`    | (num_envs)             | Indicates which environments have timed out        |
| `progress_buf`   | (num_envs)             | Tracks progress/steps for each environment         |
| `randomize_buf`  | (num_envs)             | Used for domain randomization tracking             |

Sources: [isaacgymenvs/tasks/base/vec_task.py:301-324]().

## Environment Stepping

The central method in `VecTask` is the `step()` method, which advances the simulation by one step and returns observations, rewards, resets, and additional info. The process involves:

1. Applying actions to the environment
2. Stepping the physics simulation
3. Computing observations and rewards
4. Handling resets

```mermaid
flowchart TD
    A["step(actions)"] --> B["Clip actions"]
    B --> C["pre_physics_step(actions)"]
    C --> D["Step physics simulation"]
    D --> E["post_physics_step()"]
    E --> F["Process observations"]
    F --> G["Return observations, rewards, resets, info"]
    
    subgraph "Task-Specific (Implemented by Child Classes)"
        C
        E
    end
    
    subgraph "VecTask Core Logic"
        A
        B
        D
        F
        G
    end
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408]().

## Required Task Implementation

When creating a task that inherits from `VecTask`, you must implement the following abstract methods:

1. `create_sim()`: Setup the simulation environment
2. `pre_physics_step(actions)`: Apply actions before physics simulation step
3. `post_physics_step()`: Compute observations and rewards after physics simulation
4. `reset_idx(env_ids)`: Reset specific environments by index

The framework divides responsibility between the `VecTask` base class and the task-specific implementations:

```mermaid
graph TD
    subgraph "VecTask Base Class Responsibilities"
        A1["Buffer management"]
        A2["Physics stepping"]
        A3["Rendering"]
        A4["Domain randomization"]
        A5["Core simulation lifecycle"]
    end
    
    subgraph "Task-Specific Implementations"
        B1["Environment creation"]
        B2["Action application"]
        B3["Observation computation"]
        B4["Reward computation"]
        B5["Reset logic"]
    end
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:348-359](), [docs/framework.md:146-164]().

## Domain Randomization

`VecTask` includes extensive support for domain randomization through the `apply_randomizations()` method. This is crucial for sim-to-real transfer, allowing physical properties to be randomized during training to create more robust policies.

The domain randomization system can affect:

- Actor properties (e.g., dynamics, friction, etc.)
- Simulation parameters
- Observations and actions

```mermaid
flowchart TD
    A["apply_randomizations(dr_params)"] --> B["Check randomization frequency"]
    B --> C["Determine what to randomize"]
    C --> D["Apply non-environment randomizations"]
    C --> E["Apply environment randomizations"]
    D --> F["Randomize observations/actions"]
    D --> G["Randomize simulation parameters"]
    E --> H["Randomize actor properties"]
    H --> I1["Randomize DOF properties"]
    H --> I2["Randomize rigid body properties"]
    H --> I3["Randomize rigid shape properties"]
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-839](), [isaacgymenvs/utils/dr_utils.py:35-228]().

## Rendering and Visualization

The `VecTask` class includes functionality for rendering the simulation through the `render()` method. This method:

1. Checks for viewer events (keyboard input, etc.)
2. Steps the graphics
3. Synchronizes the frame time to maintain a consistent frame rate
4. Handles frame capturing if recording is enabled

Keyboard shortcuts in the viewer:
- `ESC`: Quit the application
- `V`: Toggle viewer sync (can speed up training)
- `R`: Toggle frame recording

Sources: [isaacgymenvs/tasks/base/vec_task.py:457-512]().

## Integration with RL Algorithms

The `VecTask` class is designed to integrate smoothly with reinforcement learning algorithms. It provides the standard environment interface expected by RL frameworks:

```mermaid
sequenceDiagram
    participant RLAlgorithm as "RL Algorithm"
    participant VecTask as "VecTask"
    participant Physics as "Isaac Gym Physics"
    
    Note over RLAlgorithm,Physics: Training Loop
    
    RLAlgorithm->>VecTask: reset()
    VecTask-->>RLAlgorithm: observations
    
    loop For each episode
        RLAlgorithm->>RLAlgorithm: Compute actions
        RLAlgorithm->>VecTask: step(actions)
        VecTask->>VecTask: pre_physics_step(actions)
        VecTask->>Physics: Simulate
        VecTask->>VecTask: post_physics_step()
        VecTask-->>RLAlgorithm: observations, rewards, dones, info
        RLAlgorithm->>RLAlgorithm: Update policy
        Note over VecTask: Handle resets as needed
    end
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408](), [docs/framework.md:30-37]().

## Complete Usage Example

Below is a simplified example of how you would typically use the `VecTask` class in a custom task implementation:

1. Create a class that inherits from `VecTask`
2. Implement required methods (`create_sim`, `pre_physics_step`, `post_physics_step`, `reset_idx`)
3. Set up the simulation environment in `create_sim`
4. Define action application in `pre_physics_step`
5. Compute observations and rewards in `post_physics_step`
6. Define reset logic in `reset_idx`

Once implemented, you can use the task with the training pipeline by adding it to the task map and creating appropriate configuration files.

Sources: [docs/framework.md:103-187]().

## Conclusion

The `VecTask` class serves as the foundation for all simulation environments in IsaacGymEnvs. It provides a standardized interface for vectorized reinforcement learning environments, handling the simulation lifecycle, observation and action processing, domain randomization, and rendering. When creating custom environments, you build on this foundation by implementing task-specific logic while leveraging the core functionality provided by `VecTask`.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



This page documents the training pipeline in IsaacGymEnvs, focusing on how the system orchestrates reinforcement learning training processes. The pipeline connects Isaac Gym environments with the RL Games library to enable efficient policy training on GPU-accelerated physics simulations.

For information about the environments themselves, see [VecTask Class](#3.2). For details on specific training configurations, see [Training Configurations](#6).

## Overview

The training pipeline in IsaacGymEnvs provides a streamlined process for training reinforcement learning agents using the RL Games library. It handles environment creation, neural network initialization, configuration management, training execution, and model checkpointing. The pipeline is designed for high-performance training through GPU acceleration and vectorized environments.

```mermaid
flowchart TD
    A["train.py Command Line Interface"] --> B["Hydra Configuration System"]
    B --> C["Environment Creation"]
    B --> D["RL Algorithm Selection"]
    C --> E["Isaac Gym Environment"]
    D --> F["RL Games Runner"]
    E --> G["Training Loop"]
    F --> G
    G --> H["Model Checkpoints"]
    G --> I["Metrics & Logging"]
    
    classDef default font-size:14px;
```

Sources: [train.py:71-220](), [README.md:55-105]()

## Configuration Management

The training pipeline uses Hydra to manage configurations, allowing for easy customization through command-line arguments and configuration files.

### Configuration Hierarchy

```mermaid
flowchart TD
    A["config.yaml (Base Configuration)"] --> B["task/*.yaml (Task-specific)"]
    A --> C["train/*.yaml (RL Algorithm)"]
    A --> D["pbt/*.yaml (Population-based Training)"]
    
    B --> E["Command-line Overrides"]
    C --> E
    D --> E
    
    E --> F["Final Merged Configuration"]

    classDef default font-size:14px;
```

Sources: [train.py:32-70](), [README.md:112-144](), [isaacgymenvs/cfg/config.yaml:1-74]()

### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `task` | Task name (e.g., Ant, Humanoid) | Ant |
| `train` | Training configuration | ${task}PPO |
| `num_envs` | Number of parallel environments | Task-specific |
| `seed` | Random seed (-1 for random) | 42 |
| `sim_device` | Device for physics simulation | cuda:0 |
| `rl_device` | Device for RL algorithm | cuda:0 |
| `headless` | Run without viewer | False |
| `checkpoint` | Path to checkpoint file | '' |
| `test` | Run in inference mode | False |

Sources: [isaacgymenvs/cfg/config.yaml:1-74](), [README.md:112-131]()

## Training Workflow

The training workflow follows a sequential process from initialization to policy execution.

```mermaid
sequenceDiagram
    participant U as User
    participant T as train.py
    participant H as Hydra
    participant E as isaacgymenvs.make()
    participant R as RL Games Runner
    participant V as VecTask Environment
    
    U->>T: python train.py task=Ant
    T->>H: Load and process configs
    H-->>T: Return merged config
    
    T->>E: Create environment
    E->>V: Initialize VecTask
    V-->>E: Return env instance
    E-->>T: Return vectorized env
    
    T->>T: Preprocess training config
    T->>R: Initialize RL Games runner
    R->>R: Set up algorithm & networks
    
    loop Training Loop
        R->>V: Get observations
        V-->>R: Return observations
        R->>R: Compute actions
        R->>V: Apply actions
        V->>V: Step physics simulation
        V->>V: Compute rewards
        V-->>R: Return rewards, dones
        R->>R: Update policy
        alt Checkpoint Interval
            R->>R: Save checkpoint
        end
    end
    
    T-->>U: Training complete
```

Sources: [train.py:71-220](), [docs/framework.md:1-37]()

## Integration with RL Games

The training pipeline interfaces with RL Games, which handles the reinforcement learning algorithms (primarily PPO and SAC). This integration is facilitated through environment wrappers and observer classes.

### RL Games Environment Wrappers

```mermaid
classDiagram
    class IVecEnv {
        <<Interface>>
        +step(actions)
        +reset()
        +get_number_of_agents()
        +get_env_info()
    }
    
    class RLGPUEnv {
        -env
        +step(actions)
        +reset()
        +reset_done()
        +get_number_of_agents()
        +get_env_info()
        +set_train_info()
        +get_env_state()
        +set_env_state()
    }
    
    class ComplexObsRLGPUEnv {
        -env
        -obs_spec
        +_generate_obs()
        +step(actions)
        +reset()
        +get_number_of_agents()
        +get_env_info()
        +gen_obs_dict()
        +gen_obs_space()
    }
    
    class VecTask {
        +step(actions)
        +reset()
        +get_obs()
        +get_rew()
    }
    
    IVecEnv <|-- RLGPUEnv
    IVecEnv <|-- ComplexObsRLGPUEnv
    RLGPUEnv o-- VecTask : contains
    ComplexObsRLGPUEnv o-- VecTask : contains
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:242-422]()

### Observers for Logging and Monitoring

```mermaid
classDiagram
    class AlgoObserver {
        <<Interface>>
        +before_init()
        +after_init()
        +process_infos()
        +after_steps()
        +after_clear_stats()
        +after_print_stats()
    }
    
    class RLGPUAlgoObserver {
        -algo
        -writer
        -ep_infos
        -direct_info
        -episode_cumulative
        -episode_cumulative_avg
        +after_init(algo)
        +process_infos(infos, done_indices)
        +after_print_stats(frame, epoch_num, total_time)
    }
    
    class MultiObserver {
        -observers
        +_call_multi(method, *args, **kwargs)
        +before_init()
        +after_init()
        +process_infos()
        +after_steps()
        +after_clear_stats()
        +after_print_stats()
    }
    
    AlgoObserver <|-- RLGPUAlgoObserver
    AlgoObserver <|-- MultiObserver
    MultiObserver o-- AlgoObserver : contains
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:130-239](), [train.py:173-197]()

## Environment Creation Process

The training pipeline creates environments using the `isaacgymenvs.make()` function, which initializes task-specific environments derived from the VecTask base class.

```mermaid
flowchart TD
    A["train.py:launch_rlg_hydra()"] --> B["create_isaacgym_env()"]
    B --> C["isaacgymenvs.make()"]
    C --> D["get_rlgames_env_creator()"]
    D --> E["create_rlgpu_env()"]
    E --> F["isaacgym_task_map[task_name]"]
    F --> G["VecTask Instance"]
    
    H["env_configurations.register('rlgpu')"] --> I["RLGPUEnv/ComplexObsRLGPUEnv"]
    I --> J["Register with RL Games"]
    G --> I
    
    classDef default font-size:14px;
```

Sources: [train.py:122-168](), [isaacgymenvs/utils/rlgames_utils.py:53-127]()

## Training Execution

The training process is handled by the `Runner` class from RL Games, which the training pipeline configures with task-specific parameters.

### Runner Setup and Execution

```mermaid
flowchart TD
    A["launch_rlg_hydra()"] --> B["build_runner(MultiObserver)"]
    B --> C["Register algorithm builders"]
    C --> D["Register network builders"]
    B --> E["Return runner instance"]
    
    A --> F["runner.load(config)"]
    F --> G["runner.reset()"]
    G --> H["runner.run()"]
    
    H --> I{{"test = True?"}}
    I -->|Yes| J["Play mode (inference)"]
    I -->|No| K["Train mode"]
    
    J --> L["Load checkpoint"]
    K --> M["Train policy"]
    M --> N["Save checkpoints"]
    
    classDef default font-size:14px;
```

Sources: [train.py:185-215]()

### AMP Algorithm Registration

For specialized tasks like HumanoidAMP, the pipeline registers custom algorithm implementations:

```mermaid
flowchart LR
    A["build_runner()"] --> B["Register 'amp_continuous' builder"]
    A --> C["Register 'amp_continuous' player"]
    A --> D["Register 'continuous_amp' model"]
    A --> E["Register 'amp' network"]
    
    B --> F["amp_continuous.AMPAgent"]
    C --> G["amp_players.AMPPlayerContinuous"]
    D --> H["amp_models.ModelAMPContinuous"]
    E --> I["amp_network_builder.AMPBuilder"]
    
    classDef default font-size:14px;
```

Sources: [train.py:186-193]()

## Checkpoint Management

The training pipeline manages checkpoints for saving and loading trained models.

### Checkpoint Operations

```mermaid
flowchart TD
    A["Training Pipeline"] --> B["Save Checkpoints"]
    A --> C["Load Checkpoints"]
    
    B --> D["runs/{experiment_name}/nn/*.pth"]
    C --> E["train.py checkpoint=..."]
    
    E --> F{{"test=True?"}}
    F -->|Yes| G["Inference mode"]
    F -->|No| H["Continue training"]
    
    classDef default font-size:14px;
```

Sources: [train.py:107-109](), [train.py:200-215](), [README.md:88-109]()

## Video Capturing

The training pipeline includes functionality for capturing videos of agent behavior during training or testing.

```mermaid
flowchart TD
    A["train.py"] --> B["capture_video Flag"]
    B -->|True| C["Enable video capture"]
    
    C --> D["create_isaacgym_env()"]
    D --> E["gym.wrappers.RecordVideo"]
    E --> F["Video files in videos/{run_name}"]
    
    classDef default font-size:14px;
```

Sources: [train.py:137-145](), [README.md:183-235]()

## Multi-GPU Training Support

The training pipeline supports distributed training across multiple GPUs using PyTorch's distributed capabilities.

```mermaid
flowchart TD
    A["torchrun --nproc_per_node=N train.py multi_gpu=True"] --> B["Multiple training processes"]
    
    B --> C["process 0 (GPU 0)"]
    B --> D["process 1 (GPU 1)"]
    B --> E["..."]
    B --> F["process N-1 (GPU N-1)"]
    
    C --> G["LOCAL_RANK = 0"]
    D --> H["LOCAL_RANK = 1"]
    F --> I["LOCAL_RANK = N-1"]
    
    G --> J["VecTask on GPU 0"]
    H --> K["VecTask on GPU 1"]
    I --> L["VecTask on GPU N-1"]
    
    classDef default font-size:14px;
```

Sources: [README.md:165-172](), [isaacgymenvs/utils/rlgames_utils.py:44-50](), [isaacgymenvs/utils/rlgames_utils.py:89-107]()

## Population-Based Training

The training pipeline also supports Population-Based Training (PBT), which trains multiple agents with different hyperparameters and periodically replaces poorly performing ones with modified versions of better performers.

```mermaid
flowchart TD
    A["train.py pbt.enabled=True"] --> B["PbtAlgoObserver"]
    B --> C["Multiple policy instances"]
    
    C --> D["Policy 0"]
    C --> E["Policy 1"]
    C --> F["..."]
    C --> G["Policy N"]
    
    H["Training"] --> I["Periodic evaluation"]
    I --> J["Replace poor performers"]
    J --> H
    
    classDef default font-size:14px;
```

Sources: [train.py:88-90](), [train.py:174-176](), [README.md:174-177]()

## Summary

The IsaacGymEnvs training pipeline provides a complete system for training reinforcement learning policies on physically simulated environments. It leverages GPU acceleration, Hydra configuration management, and integration with the RL Games library to enable efficient and flexible training. The pipeline supports various features including checkpoint management, video capture, multi-GPU training, and population-based training.

Sources: [train.py:1-220](), [README.md:1-346](), [isaacgymenvs/utils/rlgames_utils.py:1-423](), [isaacgymenvs/cfg/config.yaml:1-74](), [docs/framework.md:1-225]()

---

# Page: Environment Tasks

# Environment Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/tasks/allegro_hand.py](isaacgymenvs/tasks/allegro_hand.py)
- [isaacgymenvs/tasks/anymal_terrain.py](isaacgymenvs/tasks/anymal_terrain.py)
- [isaacgymenvs/tasks/ball_balance.py](isaacgymenvs/tasks/ball_balance.py)
- [isaacgymenvs/tasks/cartpole.py](isaacgymenvs/tasks/cartpole.py)
- [isaacgymenvs/tasks/franka_cabinet.py](isaacgymenvs/tasks/franka_cabinet.py)
- [isaacgymenvs/tasks/ingenuity.py](isaacgymenvs/tasks/ingenuity.py)
- [isaacgymenvs/tasks/shadow_hand.py](isaacgymenvs/tasks/shadow_hand.py)

</details>



This page provides an overview of the various environment tasks available in IsaacGymEnvs. Environment tasks are the core simulation environments used for reinforcement learning, each implementing specific physics-based challenges with custom observations, actions, rewards, and reset conditions. For information about domain randomization techniques that can be applied to these tasks, see [Domain Randomization](#5). For details on the base task architecture, see [VecTask Class](#3.2).

## Task Architecture

Environment tasks in IsaacGymEnvs are implementations of the `VecTask` base class, each creating a specific simulation environment with unique properties and learning objectives. Each task follows a common structure while defining its specific simulation details.

```mermaid
classDiagram
    class VecTask {
        <<Abstract Base Class>>
        +create_sim()
        +reset_idx(env_ids)
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_observations()
        +compute_reward(actions)
    }
    
    VecTask <|-- LocomotionTasks
    VecTask <|-- ManipulationTasks
    VecTask <|-- ControlTasks
    VecTask <|-- FactoryTasks
    
    LocomotionTasks <|-- Ant
    LocomotionTasks <|-- Humanoid
    LocomotionTasks <|-- AnymalTerrain
    
    ManipulationTasks <|-- ShadowHand
    ManipulationTasks <|-- AllegroHand
    
    ControlTasks <|-- Cartpole
    ControlTasks <|-- BallBalance
    
    FactoryTasks <|-- IndustReal
```

Sources: [isaacgymenvs/tasks/base/vec_task.py](), [isaacgymenvs/tasks/allegro_hand.py:41-604](), [isaacgymenvs/tasks/anymal_terrain.py:43-475]()

## Task Lifecycle

Each environment task follows a common execution pattern during reinforcement learning. The diagram below shows the typical lifecycle of a task and the key methods that are called at each stage.

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Initialize Task"] --> B["create_sim()"]
        B --> C["_create_ground_plane()"]
        C --> D["_create_envs()"]
    end
    
    subgraph "Training Loop"
        E["reset_idx()"] --> F["pre_physics_step(actions)"]
        F --> G["Physics Simulation Step"]
        G --> H["post_physics_step()"]
        H --> I["compute_observations()"]
        I --> J["compute_reward()"]
        J --> K["Check reset conditions"]
        K --> E
    end
    
    subgraph "Tensors"
        L["Actor Root State Tensor"]
        M["DOF State Tensor"]
        N["Rigid Body State Tensor"]
        O["Force Sensor Tensor"]
    end
    
    D --> E
    L --> I
    M --> I
    N --> I
    O --> I
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:198-302](), [isaacgymenvs/tasks/anymal_terrain.py:163-205](), [isaacgymenvs/tasks/shadow_hand.py:203-414]()

## Categories of Environment Tasks

IsaacGymEnvs provides a diverse range of environment tasks that can be grouped into the following categories:

### Locomotion Tasks

Locomotion tasks focus on training agents to control robotic systems for efficient movement across various terrains. These tasks typically involve developing gaits and balance control for legged robots.

**Key examples:**
- **Ant**: Trains a quadruped robot to run forward as fast as possible
- **Humanoid**: Similar to Ant but with a bipedal humanoid model
- **AnymalTerrain**: Trains the ANYmal quadruped to traverse rough terrain with advanced sim-to-real capabilities

```mermaid
graph TD
    subgraph "Locomotion Tasks"
        direction LR
        A["Ant"] --> |"Observations"| A1["DOF states, root states, forces"]
        A --> |"Actions"| A2["Joint torques"]
        A --> |"Reward"| A3["Forward velocity, energy efficiency"]
        
        H["Humanoid"] --> |"Observations"| H1["DOF states, root states, forces"]
        H --> |"Actions"| H2["Joint torques"]
        H --> |"Reward"| H3["Forward velocity, energy efficiency"]
        
        AT["AnymalTerrain"] --> |"Observations"| AT1["DOF states, terrain height, gravity"]
        AT --> |"Actions"| AT2["Joint targets"]
        AT --> |"Reward"| AT3["Velocity tracking, energy efficiency"]
        
        I["Ingenuity"] --> |"Observations"| I1["Root state"]
        I --> |"Actions"| I2["Rotor thrust forces"]
        I --> |"Reward"| I3["Position and orientation"]
    end
```

Sources: [docs/rl_examples.md:34-67](), [docs/rl_examples.md:68-89](), [docs/rl_examples.md:207-232](), [isaacgymenvs/tasks/anymal_terrain.py:43-467]()

### Manipulation Tasks

Manipulation tasks involve controlling robotic hands or arms to interact with objects. These tasks range from simple grasping to complex dexterous manipulation.

**Key examples:**
- **ShadowHand**: Trains a dexterous Shadow Hand to manipulate objects (cube, egg, or pen)
- **AllegroHand**: Similar to Shadow Hand but using the Allegro hand model
- **FrankaCabinet**: Trains a Franka arm to open a cabinet drawer

```mermaid
graph TD
    subgraph "Manipulation Tasks"
        direction LR
        SH["ShadowHand"] --> |"Observations"| SH1["Hand DOF states, object pose, fingertip states"]
        SH --> |"Actions"| SH2["Joint position targets"]
        SH --> |"Reward"| SH3["Object orientation matching, contact forces"]
        
        AH["AllegroHand"] --> |"Observations"| AH1["Hand DOF states, object pose"]
        AH --> |"Actions"| AH2["Joint position targets"]
        AH --> |"Reward"| AH3["Object orientation matching"]
        
        FC["FrankaCabinet"] --> |"Observations"| FC1["Arm DOF states, cabinet state, grasp positions"]
        FC --> |"Actions"| FC2["Arm joint position targets"]
        FC --> |"Reward"| FC3["Drawer opening distance"]
    end
```

Sources: [docs/rl_examples.md:91-176](), [docs/rl_examples.md:179-190](), [docs/rl_examples.md:298-315](), [isaacgymenvs/tasks/shadow_hand.py:42-505](), [isaacgymenvs/tasks/allegro_hand.py:41-201](), [isaacgymenvs/tasks/franka_cabinet.py:39-378]()

### Control Tasks

Control tasks focus on fundamental control problems, generally simpler than locomotion or manipulation tasks. They serve as excellent starting points for understanding RL in physics simulations.

**Key examples:**
- **Cartpole**: The classic inverted pendulum problem
- **BallBalance**: Control a table to balance a ball on its surface

```mermaid
graph TD
    subgraph "Control Tasks"
        direction LR
        CP["Cartpole"] --> |"Observations"| CP1["Cart position/velocity, pole angle/velocity"]
        CP --> |"Actions"| CP2["Cart force"]
        CP --> |"Reward"| CP3["Pole balance, minimal movement"]
        
        BB["BallBalance"] --> |"Observations"| BB1["Table DOF states, ball position/velocity, sensor data"]
        BB --> |"Actions"| BB2["Table leg position targets"]
        BB --> |"Reward"| BB3["Ball distance from center"]
    end
```

Sources: [docs/rl_examples.md:271-282](), [docs/rl_examples.md:284-297](), [isaacgymenvs/tasks/cartpole.py:36-196](), [isaacgymenvs/tasks/ball_balance.py:57-466]()

### Factory and Industrial Tasks

These tasks focus on industrial robot applications, particularly assembly tasks that require precise manipulation and contact-rich interactions.

**Key examples:**
- **Factory**: Tasks for robotic assembly including nut-bolt pick, place, and screwing
- **IndustReal**: Industrial robot tasks with transfer from simulation to reality

```mermaid
graph TD
    subgraph "Factory Tasks"
        direction LR
        F1["FactoryTaskNutBoltPick"] --> |"Observations"| F1_1["Robot states, object poses"]
        F1 --> |"Actions"| F1_2["Robot joint commands"]
        F1 --> |"Reward"| F1_3["Grasp success, alignment"]
        
        F2["FactoryTaskNutBoltPlace"] --> |"Observations"| F2_1["Robot states, object poses"]
        F2 --> |"Actions"| F2_2["Robot joint commands"]
        F2 --> |"Reward"| F2_3["Placement success, alignment"]
        
        IR["IndustReal"] --> |"Observations"| IR1["Robot states, object poses"]
        IR --> |"Actions"| IR2["Robot joint commands"]
        IR --> |"Reward"| IR3["Assembly success, contact forces"]
    end
```

Sources: [docs/rl_examples.md:400-428](), [docs/rl_examples.md:517-562]()

### Motion-Based Tasks

Tasks that leverage motion capture data or other reference motions to train physically simulated characters.

**Key example:**
- **HumanoidAMP**: Trains a humanoid to imitate motion capture data using Adversarial Motion Priors

```mermaid
graph TD
    subgraph "Motion-Based Tasks"
        direction LR
        HA["HumanoidAMP"] --> |"Observations"| HA1["Humanoid state, motion reference"]
        HA --> |"Actions"| HA2["Joint position targets"]
        HA --> |"Reward"| HA3["Motion matching, discriminator score"]
    end
```

Sources: [docs/rl_examples.md:344-395]()

## Task Implementation Structure

Each environment task follows a common implementation pattern. Below is a diagram showing the key components and methods of a typical task implementation.

```mermaid
classDiagram
    class EnvironmentTask {
        +__init__(cfg, devices)
        +create_sim()
        +_create_ground_plane()
        +_create_envs(num_envs, spacing, num_per_row)
        +compute_reward(actions)
        +compute_observations()
        +reset_idx(env_ids)
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class SimulationData {
        +actor_root_state_tensor
        +dof_state_tensor
        +rigid_body_tensor
        +force_sensor_tensor
        +contact_force_tensor
    }
    
    class Buffers {
        +obs_buf
        +rew_buf
        +reset_buf
        +progress_buf
    }
    
    EnvironmentTask --> SimulationData : "acquires & uses"
    EnvironmentTask --> Buffers : "maintains"
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:42-600](), [isaacgymenvs/tasks/shadow_hand.py:42-505](), [isaacgymenvs/tasks/anymal_terrain.py:44-250]()

### Common Task Implementation Components

1. **Initialization**: Each task defines its specific parameters and acquires necessary tensor handles from Isaac Gym.
2. **Simulation Creation**: The `create_sim()` method initializes the physics simulation and loads assets.
3. **Environment Creation**: `_create_envs()` creates multiple parallel environments with the required actors.
4. **Observation Computation**: `compute_observations()` extracts the relevant state information for the agent.
5. **Reward Computation**: `compute_reward()` calculates the reward based on the task objectives.
6. **Reset Logic**: `reset_idx()` handles resetting environments when episodes terminate.
7. **Physics Step Hooks**: `pre_physics_step()` and `post_physics_step()` handle actions and updates before and after physics simulation.

## Creating Custom Tasks

To create a custom environment task, you need to:

1. Create a new class inheriting from `VecTask`
2. Implement the required methods (`create_sim`, `compute_reward`, etc.)
3. Define the observation and action spaces
4. Configure the task through YAML configuration files

The task should be added to the `isaacgymenvs/tasks` directory and referenced in the appropriate configuration files.

## Task Configuration

Tasks are configured through YAML files in the `isaacgymenvs/cfg/task` directory. These files define parameters such as:

- Number of environments
- Task-specific parameters
- Observation and action spaces
- Physics parameters
- Domain randomization settings (if applicable)

```
Task Configuration
|
├── Common Parameters
|   ├── numEnvs
|   ├── envSpacing
|   └── episodeLength
|
├── Observation Parameters
|   ├── numObservations
|   └── observationType
|
├── Action Parameters
|   ├── numActions
|   └── actionScale
|
└── Task-Specific Parameters
    ├── rewardScales
    ├── resetParameters
    └── physicsParameters
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:45-126](), [isaacgymenvs/tasks/anymal_terrain.py:47-100](), [isaacgymenvs/tasks/shadow_hand.py:46-133]()

## Summary

IsaacGymEnvs provides a comprehensive set of environment tasks for RL research, ranging from simple control problems to complex dexterous manipulation and locomotion tasks. Each task follows a common structure derived from the `VecTask` base class while implementing its unique simulation requirements, observations, actions, and reward calculations.

The vectorized implementation enables highly efficient parallel simulation, allowing researchers to train with thousands of environments simultaneously on a single GPU, dramatically accelerating reinforcement learning.

---

# Page: Locomotion Tasks

# Locomotion Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/tasks/__init__.py](isaacgymenvs/tasks/__init__.py)
- [isaacgymenvs/tasks/anymal_terrain.py](isaacgymenvs/tasks/anymal_terrain.py)
- [isaacgymenvs/tasks/ball_balance.py](isaacgymenvs/tasks/ball_balance.py)
- [isaacgymenvs/tasks/cartpole.py](isaacgymenvs/tasks/cartpole.py)
- [isaacgymenvs/tasks/franka_cabinet.py](isaacgymenvs/tasks/franka_cabinet.py)
- [isaacgymenvs/tasks/ingenuity.py](isaacgymenvs/tasks/ingenuity.py)
- [isaacgymenvs/tasks/quadcopter.py](isaacgymenvs/tasks/quadcopter.py)

</details>



## Purpose and Scope

This document covers the locomotion tasks available in IsaacGymEnvs, which are reinforcement learning environments designed for training agents to control various types of robotic systems for movement-based activities. These tasks include walking robots (Ant, Humanoid, Anymal), and flying robots (Ingenuity Helicopter, Quadcopter). This page focuses specifically on the ground-based locomotion tasks. For information about aerial locomotion tasks like the Ingenuity helicopter and Quadcopter, see section [Aerial Locomotion Tasks](#4.1.3). For manipulation tasks like Shadow Hand, see [Manipulation Tasks](#4.2).

## Core Architecture

Locomotion tasks within IsaacGymEnvs follow a consistent architecture pattern that enables efficient vectorized simulation across thousands of parallel environments.

### Task Structure Diagram

```mermaid
classDiagram
    class VecTask {
        <<Abstract>>
        +reset()
        +step(actions)
        +reset_idx(env_ids)
        +compute_observations()
        +compute_reward()
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class LocomotionTask {
        +dof_state_tensor
        +actor_root_state_tensor
        +force_sensor_tensor
        +commands
        +default_dof_pos
        +calculate_metrics()
        +update_terrain()
    }
    
    class Ant {
        +num_dof: 8
        +observation_space: 60
        +action_space: 8
    }
    
    class Humanoid {
        +num_dof: 21
        +observation_space: 108
        +action_space: 21
    }
    
    class Anymal {
        +num_dof: 12
        +observation_space: 48
        +action_space: 12
    }
    
    class AnymalTerrain {
        +num_dof: 12
        +observation_space: 188
        +action_space: 12
        +terrain_levels
        +apply_curriculum()
    }
    
    VecTask <|-- LocomotionTask
    LocomotionTask <|-- Ant
    LocomotionTask <|-- Humanoid
    LocomotionTask <|-- Anymal
    LocomotionTask <|-- AnymalTerrain
```

Sources: 
- [isaacgymenvs/tasks/__init__.py:44-97](isaacgymenvs/tasks/__init__.py:44-97)
- [isaacgymenvs/tasks/anymal_terrain.py:43-161](isaacgymenvs/tasks/anymal_terrain.py:43-161)

### Common Components

All locomotion tasks are derived from the `VecTask` base class and share these key components:

1. **State Tensor Acquisition**:
   - Actor root state tensor - provides data for the robot's root body (position, rotation, velocities)
   - DOF state tensor - provides joint positions and velocities
   - Force sensor tensor - provides contact information with the ground

2. **Core Methods**:
   - `pre_physics_step()` - Processes agent actions before physics simulation
   - `post_physics_step()` - Updates observations and computes rewards after physics step
   - `compute_observations()` - Constructs observation vectors for agents
   - `compute_reward()` - Calculates reward based on task objectives
   - `reset_idx()` - Resets specified environments to initial conditions

3. **Observation Composition**:
   - Most locomotion tasks include joint positions, joint velocities, linear velocities, angular velocities, and various task-specific observations

Sources:
- [isaacgymenvs/tasks/anymal_terrain.py:117-135](isaacgymenvs/tasks/anymal_terrain.py:117-135)
- [isaacgymenvs/tasks/anymal_terrain.py:442-486](isaacgymenvs/tasks/anymal_terrain.py:442-486)

## Ground-Based Locomotion Tasks

### Common Reward Structure

Ground-based locomotion tasks typically use reward functions with these components:

```mermaid
flowchart TD
    TotalReward["Total Reward"]
    
    VelocityTracking["Velocity Tracking\n(lin_vel_xy, ang_vel_z)"]
    PosturePenalties["Posture Penalties\n(lin_vel_z, ang_vel_xy)"]
    OrientationReward["Upright Orientation\n(projected_gravity)"]
    EnergyPenalties["Energy Penalties\n(torque, joint_acc)"]
    ContactRewards["Contact Rewards\n(air_time, stumble, collision)"]
    
    TotalReward --> VelocityTracking
    TotalReward --> PosturePenalties
    TotalReward --> OrientationReward
    TotalReward --> EnergyPenalties
    TotalReward --> ContactRewards
```

Sources:
- [isaacgymenvs/tasks/anymal_terrain.py:315-368](isaacgymenvs/tasks/anymal_terrain.py:315-368)

### Available Tasks

| Task | Description | Observation Space | Action Space | Key Features |
|------|-------------|------------------|--------------|--------------|
| Ant | Quadruped robot trained to run forward | 60 dims (joints, velocities, contacts) | 8 dims (joint forces) | Simple design, fast training |
| Humanoid | Humanoid robot trained to walk/run | 108 dims (joints, velocities, COM) | 21 dims (joint positions) | Complex articulation, balance |
| Anymal | Realistic quadruped robot following velocity commands | 48 dims | 12 dims (joint positions) | Realistic robot model |
| AnymalTerrain | Anymal traversing procedurally generated terrain | 188 dims (includes heightfield samples) | 12 dims (joint positions) | Terrain curriculum, height sensing |

Sources:
- [docs/rl_examples.md:34-66](docs/rl_examples.md:34-66)
- [docs/rl_examples.md:68-89](docs/rl_examples.md:68-89)
- [docs/rl_examples.md:193-232](docs/rl_examples.md:193-232)

### Ant Task

The Ant task features a quadruped robot designed to learn forward locomotion. It demonstrates usage of the actor root state tensor, DOF state tensor, and force sensor tensor APIs.

Key implementation aspects:
- Uses DOF actuation force tensor to apply joint forces
- Reward based on forward velocity and penalties for energy usage
- Contact sensing on legs to detect valid locomotion

Sources:
- [docs/rl_examples.md:34-66](docs/rl_examples.md:34-66)

### Humanoid Task

The Humanoid task involves a bipedal agent learning to walk efficiently. It shares conceptual similarities with the Ant task but with a more complex articulated structure.

Key implementation aspects:
- Higher-dimensional observation and action spaces compared to Ant
- Increased complexity in maintaining balance and posture
- Reward function focuses on forward velocity and upright orientation

Sources:
- [docs/rl_examples.md:68-89](docs/rl_examples.md:68-89)

### Anymal and AnymalTerrain Tasks

The AnymalTerrain task is an advanced locomotion environment featuring the ANYmal quadruped robot navigating procedurally generated rough terrain.

```mermaid
flowchart TD
    AnymalTerrain["AnymalTerrain Class"]
    
    CreateTerrain["Terrain Generation\nMultiple difficulty levels"]
    CurriculumLearning["Curriculum Learning\nProgressive terrain difficulty"]
    HeightSampling["Height Sampling\nEnvironment perception"]
    CommandGeneration["Command Generation\nVelocity targets"]
    RewardComputation["Reward Computation\n- Velocity tracking\n- Energy efficiency\n- Terrain adaptation"]
    
    AnymalTerrain --> CreateTerrain
    AnymalTerrain --> CurriculumLearning
    AnymalTerrain --> HeightSampling
    AnymalTerrain --> CommandGeneration
    AnymalTerrain --> RewardComputation
```

Terrain types include:
- Flat terrain
- Discrete obstacles
- Stairs
- Random rough patches
- Slopes

Key implementation aspects:
- Curriculum learning with progressive terrain difficulty
- Height sampling for terrain perception
- Command following (target linear and angular velocities)
- Extensive reward components promoting efficient, stable locomotion

Sources:
- [isaacgymenvs/tasks/anymal_terrain.py:43-161](isaacgymenvs/tasks/anymal_terrain.py:43-161)
- [isaacgymenvs/tasks/anymal_terrain.py:542-574](isaacgymenvs/tasks/anymal_terrain.py:542-574)
- [docs/rl_examples.md:193-232](docs/rl_examples.md:193-232)

## Aerial Locomotion Tasks

### Ingenuity Helicopter

This task simulates a simplified model of NASA's Ingenuity helicopter navigating to moving targets. It features:

- Martian gravity simulation
- Force-based control
- Procedurally generated 3D model
- Target tracking rewards

Sources:
- [docs/rl_examples.md:254-269](docs/rl_examples.md:254-269)
- [isaacgymenvs/tasks/ingenuity.py:41-440](isaacgymenvs/tasks/ingenuity.py:41-440)

### Quadcopter

The Quadcopter task trains a simplified quadcopter model to reach and hover at a fixed position:

- Direct thrust force application
- Pitch and roll control of rotors
- Reward based on position accuracy and stability

Sources:
- [docs/rl_examples.md:330-341](docs/rl_examples.md:330-341)
- [isaacgymenvs/tasks/quadcopter.py:40-418](isaacgymenvs/tasks/quadcopter.py:40-418)

## Observation and Action Spaces

### Observation Components

```mermaid
flowchart TD
    ObservationVector["Observation Vector"]
    
    BaseVelocity["Base Linear/Angular Velocity\n(lin_vel, ang_vel)"]
    JointStates["Joint Positions and Velocities\n(dof_pos, dof_vel)"]
    Commands["Command Signals\n(target velocities)"]
    GravityProjection["Gravity Projection\n(for orientation awareness)"]
    
    AnymalTerrain["AnymalTerrain additional:"]
    TerrainHeight["Terrain Height Measurements\n(measured_heights)"]
    ContactForces["Feet Contact Information\n(contact_forces)"]
    
    ObservationVector --> BaseVelocity
    ObservationVector --> JointStates
    ObservationVector --> Commands
    ObservationVector --> GravityProjection
    ObservationVector -.-> AnymalTerrain
    AnymalTerrain --> TerrainHeight
    AnymalTerrain --> ContactForces
```

Sources:
- [isaacgymenvs/tasks/anymal_terrain.py:302-313](isaacgymenvs/tasks/anymal_terrain.py:302-313)

### Action Space Handling

In locomotion tasks, actions are typically processed through these steps:

1. Agent outputs raw actions (-1 to 1 range)
2. `pre_physics_step()` scales and applies actions:
   - For position-controlled joints: Set position targets
   - For force-controlled joints: Apply force directly
3. Actions are applied using APIs like:
   - `set_dof_position_target_tensor`
   - `set_dof_actuation_force_tensor`

Sources:
- [isaacgymenvs/tasks/anymal_terrain.py:441-452](isaacgymenvs/tasks/anymal_terrain.py:441-452)

## Domain Randomization 

Locomotion tasks support domain randomization to improve sim-to-real transfer:

- Friction coefficient randomization
- Dynamics parameter variations
- Initial state randomization
- Noise in observations

The AnymalTerrain task particularly demonstrates extensive use of these techniques.

Sources:
- [isaacgymenvs/tasks/anymal_terrain.py:235-241](isaacgymenvs/tasks/anymal_terrain.py:235-241)
- [docs/domain_randomization.md:112-131](docs/domain_randomization.md:112-131)

## Training Configuration

To train locomotion tasks, use the following command:

```
python train.py task=<TaskName>
```

Where `<TaskName>` is one of: Ant, Humanoid, Anymal, AnymalTerrain, Ingenuity, or Quadcopter.

Each task has associated configuration files:
- Task configuration (e.g., `isaacgymenvs/cfg/task/Ant.yaml`)
- RL algorithm configuration (e.g., `isaacgymenvs/cfg/train/AntPPO.yaml`)

Sources:
- [docs/rl_examples.md:4-10](docs/rl_examples.md:4-10)
- [docs/rl_examples.md:56-64](docs/rl_examples.md:56-64)

## Special Considerations

### Curriculum Learning

AnymalTerrain implements curriculum learning to progressively increase task difficulty:

- Terrain complexity increases as agent performance improves
- Multiple terrain types with increasing difficulty
- Automatic progress tracking based on success metrics

Sources:
- [isaacgymenvs/tasks/anymal_terrain.py:427-435](isaacgymenvs/tasks/anymal_terrain.py:427-435)

### Sim-to-Real Transfer

For successful sim-to-real transfer, consider:

- Using domain randomization (see Domain Randomization section)
- Realistic actuator modeling (proper damping, friction, limits)
- Sensor modeling (add appropriate noise to observations)
- Contact modeling (adjust contact parameters)

Sources:
- [docs/domain_randomization.md:1-20](docs/domain_randomization.md:1-20)

---

# Page: Manipulation Tasks

# Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isaacgymenvs/cfg/task/AllegroHand.yaml](isaacgymenvs/cfg/task/AllegroHand.yaml)
- [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml](isaacgymenvs/cfg/task/AllegroHandLSTM.yaml)
- [isaacgymenvs/cfg/task/ShadowHand.yaml](isaacgymenvs/cfg/task/ShadowHand.yaml)
- [isaacgymenvs/tasks/allegro_hand.py](isaacgymenvs/tasks/allegro_hand.py)
- [isaacgymenvs/tasks/anymal_terrain.py](isaacgymenvs/tasks/anymal_terrain.py)
- [isaacgymenvs/tasks/ball_balance.py](isaacgymenvs/tasks/ball_balance.py)
- [isaacgymenvs/tasks/cartpole.py](isaacgymenvs/tasks/cartpole.py)
- [isaacgymenvs/tasks/franka_cabinet.py](isaacgymenvs/tasks/franka_cabinet.py)
- [isaacgymenvs/tasks/ingenuity.py](isaacgymenvs/tasks/ingenuity.py)
- [isaacgymenvs/tasks/shadow_hand.py](isaacgymenvs/tasks/shadow_hand.py)

</details>



This page documents the manipulation tasks available in the Isaac Gym Environments framework. These tasks focus on dexterous manipulation using various robotic manipulators such as robotic hands and arms. For information about locomotion tasks, see [Locomotion Tasks](#4.1), and for factory and industrial tasks, see [Factory and Industrial Tasks](#4.3).

## Overview of Manipulation Tasks

The Isaac Gym Environments framework provides a set of manipulation tasks that are designed to train reinforcement learning agents to control robotic manipulators. These tasks include dexterous manipulation with complex hand models, arm control for cabinet opening, ball balancing, and basic manipulation control.

```mermaid
flowchart TD
    A["Manipulation Tasks"] --> B["Dexterous Hand Tasks"]
    A --> C["Arm Manipulation Tasks"]
    A --> D["Precision Control Tasks"]
    
    B --> B1["AllegroHand"]
    B --> B2["ShadowHand"]
    
    C --> C1["FrankaCabinet"]
    
    D --> D1["BallBalance"]
    D --> D2["Cartpole"]
    
    B1 --- E1["Object Types"]
    B2 --- E1
    E1 --> E1a["block"]
    E1 --> E1b["egg"]
    E1 --> E1c["pen"]
```

Sources: 
- `isaacgymenvs/tasks/allegro_hand.py`
- `isaacgymenvs/tasks/shadow_hand.py`
- `isaacgymenvs/tasks/franka_cabinet.py`
- `isaacgymenvs/tasks/ball_balance.py`
- `isaacgymenvs/tasks/cartpole.py`

## Dexterous Hand Tasks

The framework includes two main dexterous hand manipulation tasks: AllegroHand and ShadowHand. Both tasks involve controlling a robotic hand to manipulate and reposition objects, with similar structure but different hand models.

### Common Architecture for Hand Tasks

```mermaid
classDiagram
    VecTask <|-- AllegroHand
    VecTask <|-- ShadowHand
    
    class VecTask {
        +create_sim()
        +set_targets()
        +reset_idx()
        +pre_physics_step()
        +post_physics_step()
        +compute_observations()
        +compute_reward()
    }
    
    class AllegroHand {
        +num_shadow_hand_dofs: int
        +object_type: string
        +dof_state_tensor: Tensor
        +reset_target_pose()
        +compute_full_observations()
        +compute_full_state()
    }
    
    class ShadowHand {
        +num_shadow_hand_dofs: int
        +object_type: string
        +fingertips: list
        +dof_state_tensor: Tensor
        +reset_target_pose()
        +compute_fingertip_observations()
        +compute_full_observations()
        +compute_full_state()
    }
```

Sources:
- `isaacgymenvs/tasks/allegro_hand.py`
- `isaacgymenvs/tasks/shadow_hand.py`

### AllegroHand Task

The AllegroHand task involves controlling an Allegro robotic hand to manipulate objects. The task supports three object types: blocks, eggs, and pens. The main goal is to reorient the object to match a target orientation.

Key components:
- 16 degrees of freedom (DOFs) for controlling the hand joints
- Three types of objects: block, egg, and pen
- Rewards based on object position and orientation relative to the target

```mermaid
graph TD
    A["AllegroHand Task"] --> B["Allegro URDF Model"]
    A --> C["Object Assets"]
    
    B --> B1["16 DOFs"]
    B --> B2["Hand Joints"]
    
    C --> C1["Block"]
    C --> C2["Egg"]
    C --> C3["Pen"]
    
    A --> D["Observations"]
    D --> D1["Hand DOF Positions"]
    D --> D2["Hand DOF Velocities"]
    D --> D3["Object Position/Orientation"]
    D --> D4["Goal Position/Orientation"]
    
    A --> E["Rewards"]
    E --> E1["Distance Reward"]
    E --> E2["Rotation Reward"]
    E --> E3["Action Penalty"]
    
    A --> F["Domain Randomization"]
    F --> F1["Physics Parameters"]
    F --> F2["Object Properties"]
    F --> F3["Random Forces"]
```

Sources:
- `isaacgymenvs/tasks/allegro_hand.py`
- `isaacgymenvs/cfg/task/AllegroHand.yaml`
- `isaacgymenvs/cfg/task/AllegroHandLSTM.yaml`

The AllegroHand task uses a 16 DOF hand model with observations that include:
- Hand DOF positions and velocities
- Object position, orientation, and velocities
- Goal position and orientation
- Relative orientation between object and goal

The actions control the target positions for each of the hand joints. The reward function is defined in [isaacgymenvs/tasks/allegro_hand.py:663-696]() and considers:
- Distance between object and goal positions
- Alignment of object and goal orientations
- Action penalty for excessive movements

Configuration parameters can be customized in the YAML files:
- Basic configuration: `AllegroHand.yaml`
- Advanced configuration with LSTM: `AllegroHandLSTM.yaml`

### ShadowHand Task

The ShadowHand task is similar to the AllegroHand task but uses the Shadow Hand model, which has a different joint structure and more complex actuation including tendons.

Key components:
- 20 degrees of freedom (DOFs) for controlling the hand joints
- Same object types as AllegroHand: block, egg, pen
- Fingertip sensors for more detailed feedback

```mermaid
graph TD
    A["ShadowHand Task"] --> B["Shadow Hand MJCF Model"]
    A --> C["Object Assets"]
    
    B --> B1["20 DOFs"]
    B --> B2["Tendon Properties"]
    B --> B3["5 Fingertips"]
    
    C --> C1["Block"]
    C --> C2["Egg"]
    C --> C3["Pen"]
    
    A --> D["Observations"]
    D --> D1["OpenAI Obs Set"]
    D --> D2["Full No Vel Obs Set"]
    D --> D3["Full Obs Set"]
    D --> D4["Full State Obs Set"]
    
    D1 --> D1a["Fingertip Positions"]
    D1 --> D1b["Object Position"]
    D1 --> D1c["Relative Goal Rotation"]
    
    A --> E["Rewards"]
    E --> E1["Distance Reward"]
    E --> E2["Rotation Reward"]
    E --> E3["Action Penalty"]
```

Sources:
- `isaacgymenvs/tasks/shadow_hand.py`
- `isaacgymenvs/cfg/task/ShadowHand.yaml`

The ShadowHand task includes multiple observation types:
- "openai": Fingertip positions, object position, and relative goal orientation
- "full_no_vel": Joint positions, object/goal poses, without velocity information
- "full": Complete state with velocities
- "full_state": Complete state with force/torque sensors

The ShadowHand model includes force sensors on the fingertips, providing more detailed contact information. Like the AllegroHand task, it supports object reorientation with blocks, eggs, and pens.

## Arm Manipulation Tasks

### FrankaCabinet Task

The FrankaCabinet task involves a Franka Emika robotic arm that must open a cabinet drawer. This task demonstrates more complex manipulation involving a robotic arm interacting with articulated furniture.

Key components:
- 9 DOFs (7 for arm joints, 2 for gripper)
- Cabinet with drawer joint
- Optional props that can be placed in the drawer
- Rewards based on gripper positioning and drawer opening

```mermaid
graph TD
    A["FrankaCabinet Task"] --> B["Franka Robot Model"]
    A --> C["Cabinet Model"]
    A --> D["Props"]
    
    B --> B1["7 Arm DOFs"]
    B --> B2["2 Gripper DOFs"]
    
    C --> C1["Cabinet Body"]
    C --> C2["Drawer Joint"]
    
    D --> D1["Optional Box Props"]
    
    A --> E["Observations"]
    E --> E1["Arm DOF Positions/Velocities"]
    E --> E2["Cabinet DOF Position/Velocity"]
    E --> E3["Hand/Drawer Positions"]
    E --> E4["Relative Positions"]
    
    A --> F["Rewards"]
    F --> F1["Distance Reward"]
    F --> F2["Rotation Reward"]
    F --> F3["Around Handle Reward"]
    F --> F4["Open Reward"]
    F --> F5["Finger Distance Reward"]
```

Sources:
- `isaacgymenvs/tasks/franka_cabinet.py`

The FrankaCabinet task uses a 9 DOF robotic arm (7 arm joints and 2 gripper DOFs) to interact with a cabinet. The main objective is to grasp the drawer handle and pull it open.

Observations include:
- Arm DOF positions and velocities
- Cabinet drawer position and velocity
- Hand, fingertip, and drawer positions
- Relative positions and orientations

The reward function in [isaacgymenvs/tasks/franka_cabinet.py:349-357]() considers:
- Distance between hand and drawer handle
- Alignment of hand and drawer handle
- Reward for proximity to handle
- Reward for opening the drawer
- Finger distance to optimal grasping position

## Precision Control Tasks

### BallBalance Task

The BallBalance task involves controlling a robotic tray to balance a ball at a target position. This task focuses on precision control and dynamic stability.

Key components:
- 6 DOFs (3 legs with 2 joints each)
- Ball object that needs to be balanced
- 3 force sensors on the tray
- Rewards based on ball position and stability

```mermaid
graph TD
    A["BallBalance Task"] --> B["BalanceBot Model"]
    A --> C["Ball Object"]
    
    B --> B1["Tray Body"]
    B --> B2["3 Legs"]
    B --> B3["6 DOFs"]
    B --> B4["3 Force Sensors"]
    
    C --> C1["Spherical Ball"]
    
    A --> D["Observations"]
    D --> D1["DOF Positions/Velocities"]
    D --> D2["Ball Position/Velocity"]
    D --> D3["Sensor Forces/Torques"]
    
    A --> E["Actions"]
    E --> E1["Target Velocities"]
    E --> E2["Leg Joint Control"]
    
    A --> F["Reward"]
    F --> F1["Ball Position"]
    F --> F2["Ball Stability"]
```

Sources:
- `isaacgymenvs/tasks/ball_balance.py`

The BallBalance task uses a tray supported by three legs, each with two joints. The task is to balance a ball on the tray by controlling the leg joints.

Observations include:
- DOF positions and velocities for the actuated joints
- Ball position and linear velocity
- Force and torque readings from three sensors on the tray

The reward function in [isaacgymenvs/tasks/ball_balance.py:354-362]() focuses on keeping the ball centered on the tray and minimizing its velocity.

### Cartpole Task

The Cartpole task is a classic control problem implemented in the Isaac Gym framework. It involves balancing an inverted pendulum on a cart.

Key components:
- 2 DOFs (cart position and pole angle)
- 1 actuated DOF (cart)
- Rewards based on pole angle and cart position
- Simple physics model

```mermaid
graph TD
    A["Cartpole Task"] --> B["Cartpole Model"]
    
    B --> B1["Cart"]
    B --> B2["Pole"]
    
    A --> C["Observations"]
    C --> C1["Cart Position"]
    C --> C2["Cart Velocity"]
    C --> C3["Pole Angle"]
    C --> C4["Pole Velocity"]
    
    A --> D["Actions"]
    D --> D1["Cart Force"]
    
    A --> E["Reward"]
    E --> E1["Pole Uprightness"]
    E --> E2["Cart Position"]
    E --> E3["Minimal Velocities"]
```

Sources:
- `isaacgymenvs/tasks/cartpole.py`

The Cartpole task is a simpler manipulation task with only one actuated degree of freedom (the cart). The objective is to keep the pole balanced in an upright position.

Observations include:
- Cart position and velocity
- Pole angle and angular velocity

The reward function in [isaacgymenvs/tasks/cartpole.py:179-196]() rewards keeping the pole upright (minimizing angle from vertical), minimizing cart velocity, and keeping the cart near the center.

## Task Configuration and Parameters

The manipulation tasks are highly configurable through YAML files. Here are the key parameters for the dexterous hand tasks:

| Parameter Category | Description | Example Parameters |
|-------------------|-------------|-------------------|
| Environment | Basic environment settings | numEnvs, maxEpisodeLength, enableDebugVis |
| Object | Object type and properties | objectType ("block", "egg", "pen") |
| Rewards | Reward scales and thresholds | distRewardScale, rotRewardScale, actionPenaltyScale |
| Randomization | Domain randomization settings | startPositionNoise, resetRotationNoise |
| Physics | Physics simulation parameters | dt, substeps, gravity |
| Observations | Observation types and settings | observationType, asymmetric_observations |

Sources:
- `isaacgymenvs/cfg/task/AllegroHand.yaml`
- `isaacgymenvs/cfg/task/AllegroHandLSTM.yaml`
- `isaacgymenvs/cfg/task/ShadowHand.yaml`

## Observation and Action Spaces

Different manipulation tasks have different observation and action spaces. Here's a summary:

| Task | Observation Space | Action Space |
|------|------------------|--------------|
| AllegroHand | Hand DOF positions/velocities, object states, goal states (50-88 dims) | 16 joint positions |
| ShadowHand | Fingertip states, hand DOF positions/velocities, object states (42-211 dims) | 20 joint positions |
| FrankaCabinet | Arm DOF states, cabinet state, relative positions (23 dims) | 9 joint positions |
| BallBalance | DOF states, ball state, sensor readings (24 dims) | 3 leg joint velocities |
| Cartpole | Cart position/velocity, pole angle/velocity (4 dims) | 1 cart force |

Sources:
- `isaacgymenvs/tasks/allegro_hand.py`
- `isaacgymenvs/tasks/shadow_hand.py`
- `isaacgymenvs/tasks/franka_cabinet.py`
- `isaacgymenvs/tasks/ball_balance.py`
- `isaacgymenvs/tasks/cartpole.py`

## Implementation Structure

The manipulation tasks follow a common implementation structure, inheriting from the `VecTask` base class. Here's a diagram showing the key methods:

```mermaid
classDiagram
    VecTask <|-- ManipulationTask
    
    class VecTask {
        +create_sim()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +apply_randomizations(dr_params)
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class ManipulationTask {
        +_create_ground_plane()
        +_create_envs(num_envs, spacing, num_per_row)
        +compute_observations()
        +compute_reward(actions)
        +reset_idx(env_ids)
        +pre_physics_step(actions)
        +post_physics_step()
    }
```

Sources:
- `isaacgymenvs/tasks/allegro_hand.py`
- `isaacgymenvs/tasks/shadow_hand.py`
- `isaacgymenvs/tasks/franka_cabinet.py`
- `isaacgymenvs/tasks/ball_balance.py`
- `isaacgymenvs/tasks/cartpole.py`

Key methods in the manipulation tasks:
- `create_sim()`: Initializes the physics simulation with appropriate parameters
- `_create_ground_plane()`: Creates the ground plane for the environment
- `_create_envs()`: Creates the individual environments with robots and objects
- `compute_observations()`: Processes the raw state into observations for the RL agent
- `compute_reward()`: Calculates rewards based on the current state
- `reset_idx()`: Resets specific environments to initial states
- `pre_physics_step()`: Applies actions before physics simulation step
- `post_physics_step()`: Processes states after physics simulation step

For domain randomization, the manipulation tasks support both manual and automatic domain randomization as described in [Domain Randomization](#5).

---

# Page: Factory and Industrial Tasks

# Factory and Industrial Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isaacgymenvs/cfg/task/FactoryTaskNutBoltScrew.yaml](isaacgymenvs/cfg/task/FactoryTaskNutBoltScrew.yaml)
- [isaacgymenvs/cfg/task/IndustRealTaskGearsInsert.yaml](isaacgymenvs/cfg/task/IndustRealTaskGearsInsert.yaml)
- [isaacgymenvs/cfg/train/FactoryTaskNutBoltScrewPPO.yaml](isaacgymenvs/cfg/train/FactoryTaskNutBoltScrewPPO.yaml)
- [isaacgymenvs/tasks/factory/factory_base.py](isaacgymenvs/tasks/factory/factory_base.py)
- [isaacgymenvs/tasks/factory/factory_env_gears.py](isaacgymenvs/tasks/factory/factory_env_gears.py)
- [isaacgymenvs/tasks/factory/factory_env_insertion.py](isaacgymenvs/tasks/factory/factory_env_insertion.py)
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py](isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py)
- [isaacgymenvs/tasks/industreal/industreal_algo_utils.py](isaacgymenvs/tasks/industreal/industreal_algo_utils.py)
- [isaacgymenvs/tasks/industreal/industreal_base.py](isaacgymenvs/tasks/industreal/industreal_base.py)

</details>



This page documents the factory and industrial manipulation tasks included in the IsaacGymEnvs framework. These tasks simulate robotic manipulation scenarios in manufacturing environments, focusing on precision assembly operations like nut-bolt screwing and gear insertion. The tasks demonstrate complex contact-rich interactions and provide environments for training dexterous manipulation policies.

## Task Architecture Overview

The factory and industrial tasks follow a hierarchical architecture with specialized components for different task types. All tasks build upon the base VecTask class, with additional specialized classes for factory environments and specific manipulation tasks.

```mermaid
classDiagram
    class VecTask {
        <<Base>>
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class FactoryBase {
        +create_sim()
        +import_franka_assets()
        +acquire_base_tensors()
        +refresh_base_tensors()
        +generate_ctrl_signals()
    }
    
    class FactoryABCTask {
        <<Abstract>>
        +compute_observations()
        +compute_reward()
    }
    
    class FactoryEnvNutBolt {
        +create_envs()
        +_import_env_assets()
        +_create_actors()
        +refresh_env_tensors()
    }
    
    class FactoryEnvInsertion {
        +create_envs()
        +_import_env_assets()
        +_create_actors()
        +refresh_env_tensors()
    }

    class FactoryEnvGears {
        +create_envs()
        +_import_env_assets()
        +_create_actors()
        +refresh_env_tensors()
    }
    
    class FactoryTaskNutBoltScrew {
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_observations()
        +compute_reward()
        +reset_idx(env_ids)
        +_apply_actions_as_ctrl_targets()
    }

    class IndustRealBase {
        +import_franka_assets()
        +acquire_base_tensors()
        +generate_ctrl_signals()
        +simulate_and_refresh()
    }
    
    class IndustRealTaskGearsInsert {
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_observations()
        +compute_reward()
        +reset_idx(env_ids)
    }
    
    VecTask <|-- FactoryBase
    FactoryBase <|-- FactoryEnvNutBolt
    FactoryBase <|-- FactoryEnvInsertion
    FactoryBase <|-- FactoryEnvGears
    FactoryBase <|-- IndustRealBase
    
    FactoryABCTask <|-- FactoryTaskNutBoltScrew
    FactoryABCTask <|-- IndustRealTaskGearsInsert
    
    FactoryEnvNutBolt <|-- FactoryTaskNutBoltScrew
    IndustRealBase <|-- IndustRealTaskGearsInsert
```

Sources:
- [isaacgymenvs/tasks/factory/factory_base.py]()
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py]()
- [isaacgymenvs/tasks/factory/factory_env_nut_bolt.py]()
- [isaacgymenvs/tasks/factory/factory_env_insertion.py]()
- [isaacgymenvs/tasks/factory/factory_env_gears.py]()
- [isaacgymenvs/tasks/industreal/industreal_base.py]()

## Factory Nut-Bolt Assembly Task

The `FactoryTaskNutBoltScrew` task simulates a precision assembly process where a Franka robot arm must grasp a nut and screw it onto a bolt. This is a contact-rich task that requires precise control and coordination.

### Task Components and Initialization

The nut-bolt screwing task consists of three main components:
1. Franka robotic arm with a parallel gripper
2. A nut with hexagonal geometry
3. A bolt fixed to a table

On initialization, the task:
1. Loads YAML configuration parameters
2. Initializes the environment and physics engine
3. Sets up the Franka arm, nut, and bolt in their initial positions
4. Configures the robot controller (operational space motion by default)

```mermaid
flowchart TB
    subgraph "Task Execution Flow"
        Init["Initialize Task\n_get_task_yaml_params()"]
        -->|Load config| Setup["Setup Environment\n_acquire_task_tensors()"]
        -->|Create tensors| Action["Process Actions\npre_physics_step()"]
        -->|Apply control| Physics["Physics Simulation\n(IsaacGym)"]
        -->|Update state| Post["Post Processing\npost_physics_step()"]
        -->|Compute observations| Reward["Calculate Reward\ncompute_reward()"]
        -->|Check completion| Reset["Reset if needed\nreset_idx()"]
        -->|Next step| Action
    end
```

Sources:
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py:52-69]()
- [isaacgymenvs/cfg/task/FactoryTaskNutBoltScrew.yaml]()

### Action Space and Control

The task has a 12-dimensional action space:
- Positions (3): Desired end-effector position displacement
- Rotations (3): Desired end-effector rotation in axis-angle format
- Forces (3): Desired contact forces (only used in force control modes)
- Torques (3): Desired contact torques (only used in force control modes)

The control system translates these actions into robot joint commands using one of several controller types:
- `operational_space_motion` (default): End-effector position and orientation control
- `task_space_impedance`: Cartesian impedance control
- `joint_space_ik`: Joint-space control using inverse kinematics
- `hybrid_force_motion`: Combined force and position control

```python
# Position and rotation targets are extracted from actions
pos_actions = actions[:, 0:3]  # XYZ position offsets
rot_actions = actions[:, 3:6]  # Rotation as axis-angle
```

Sources:
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py:242-268]()
- [isaacgymenvs/cfg/task/FactoryTaskNutBoltScrew.yaml:45-87]()

### Observations and State

The observation space includes:
- Fingertip midpoint position (3)
- Fingertip midpoint quaternion orientation (4)
- Fingertip midpoint linear velocity (3)
- Fingertip midpoint angular velocity (3)
- Nut center of mass position (3)
- Nut center of mass quaternion orientation (4)
- Nut center of mass linear velocity (3)
- Nut center of mass angular velocity (3)
- Optionally, finger contact forces (6)

These observations provide the policy with information about both the robot end-effector and the nut, allowing it to learn the precise movements needed for successful screwing.

Sources:
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py:131-150]()

### Reward Function and Success Criteria

The reward function combines:
1. Keypoint-based alignment between the nut and the target position
2. Action penalty to encourage smooth movements
3. Success bonus when the nut is successfully screwed

```python
# Reward calculation
keypoint_reward = -(self.nut_keypoint_dist + self.finger_nut_keypoint_dist)
action_penalty = torch.norm(self.actions, p=2, dim=-1)

self.rew_buf[:] = keypoint_reward * self.cfg_task.rl.keypoint_reward_scale \
                  - action_penalty * self.cfg_task.rl.action_penalty_scale \
                  + curr_successes * self.cfg_task.rl.success_bonus
```

Success conditions:
- The nut must be close to the target position (within one thread pitch)
- The simulation terminates upon success or failure conditions

Failure conditions:
- Maximum episode length exceeded
- Nut too far from target position
- Nut has slipped from the gripper
- Nut has fallen off the bolt

Sources:
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py:152-175]()
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py:338-350]()
- [isaacgymenvs/tasks/factory/factory_task_nut_bolt_screw.py:352-384]()

## IndustReal Tasks

IndustReal tasks extend the factory task framework to include more realistic industrial assembly scenarios. These tasks are designed to bridge the sim-to-real gap with advanced simulation techniques.

### IndustReal Base Architecture

The `IndustRealBase` class extends `FactoryBase` with additional functionality specific to industrial tasks:

- Enhanced robot control with improved Jacobian handling
- Methods for gripper control (opening and closing)
- Frame transformation utilities between world and robot coordinate systems
- Simulation stabilization methods

```mermaid
sequenceDiagram
    participant Policy as "RL Policy"
    participant Task as "IndustRealTaskGearsInsert"
    participant Base as "IndustRealBase"
    participant Sim as "Isaac Gym Simulation"
    
    Policy->>Task: actions
    Task->>Task: pre_physics_step(actions)
    Task->>Base: _apply_actions_as_ctrl_targets()
    Base->>Base: generate_ctrl_signals()
    Base->>Sim: set_dof_position_target_tensor()
    Sim->>Sim: simulate()
    Base->>Base: refresh_base_tensors()
    Base->>Task: refresh_env_tensors()
    Task->>Task: _refresh_task_tensors()
    Task->>Task: compute_observations()
    Task->>Task: compute_reward()
    Task-->>Policy: observations, rewards
```

Sources:
- [isaacgymenvs/tasks/industreal/industreal_base.py:51-95]()
- [isaacgymenvs/tasks/industreal/industreal_base.py:353-386]()

### Gear Insertion Tasks

The gear insertion task requires the robot to grasp and place gears onto corresponding shafts. This task requires precise alignment and controlled insertion to avoid jamming or damaging the components.

Key components:
- Franka robotic arm with a parallel gripper
- Gears of different sizes (small, medium, large)
- Base with corresponding shafts for each gear

The task configuration in `IndustRealTaskGearsInsert.yaml` defines parameters such as:
- Initial positions and orientations
- Randomization bounds for positions
- Reward scales for different objectives
- Success criteria thresholds

Sources:
- [isaacgymenvs/tasks/factory/factory_env_gears.py:48-409]()
- [isaacgymenvs/cfg/task/IndustRealTaskGearsInsert.yaml]()

### Advanced Algorithms

IndustReal tasks implement several advanced algorithms to improve training stability and sim-to-real transfer:

#### 1. Simulation-Aware Policy Update (SAPU)

SAPU detects interpenetrations between objects and adjusts the reward scale to prevent the policy from learning physically implausible behaviors:

```python
# Compute reward scale for environments with low interpenetration
reward_scale = 1 - torch.tanh(max_interpen_dists[low_interpen_envs] / interpen_thresh)
```

#### 2. SDF-Based Reward

Uses signed distance fields (SDFs) to calculate precise distance metrics between the gear and its target position:

```python
# Compute SDF values and generate reward
sdf_dists = torch.abs(torch.where(sdf_dists > 0.0, 0.0, sdf_dists))
sdf_reward = -torch.log(torch.mean(sdf_dists))
```

#### 3. Sampling-Based Curriculum (SBC)

Dynamically adjusts task difficulty based on success rates:

```python
# Adjust task difficulty based on success rate
if curr_success > cfg_task.rl.curriculum_success_thresh:
    # Make task harder
    new_max_disp = max(curr_max_disp + cfg_task.rl.curriculum_height_step[0],
                       cfg_task.rl.curriculum_height_bound[0])
elif curr_success < cfg_task.rl.curriculum_failure_thresh:
    # Make task easier
    new_max_disp = min(curr_max_disp + cfg_task.rl.curriculum_height_step[1],
                       cfg_task.rl.curriculum_height_bound[1])
```

Sources:
- [isaacgymenvs/tasks/industreal/industreal_algo_utils.py:44-196]() - SAPU implementation
- [isaacgymenvs/tasks/industreal/industreal_algo_utils.py:197-277]() - SDF-Based Reward
- [isaacgymenvs/tasks/industreal/industreal_algo_utils.py:278-327]() - Sampling-Based Curriculum

## Common Components and Utilities

### Control Systems

Factory and IndustReal tasks support multiple control schemes:

| Control Type | Description | Use Case |
|--------------|-------------|----------|
| `gym_default` | Default Gym position control | Basic tasks |
| `joint_space_ik` | Joint position control with inverse kinematics | Precise positioning |
| `joint_space_id` | Joint impedance control with inverse dynamics | Compliant motion |
| `task_space_impedance` | Cartesian impedance control | Contact-rich tasks |
| `operational_space_motion` | Operational space control | Precision manipulation |
| `hybrid_force_motion` | Combined force and motion control | Assembly with tight tolerances |

The controller is selected in the task configuration file and parsed in the `parse_controller_spec()` method.

Sources:
- [isaacgymenvs/tasks/factory/factory_base.py:274-418]()
- [isaacgymenvs/cfg/task/FactoryTaskNutBoltScrew.yaml:45-87]()

### Asset Handling and Physics Properties

Factory tasks carefully configure physics properties to ensure realistic simulation:

```python
# Physics property configuration for parts
plug_shape_props[0].friction = self.asset_info_insertion[subassembly][components[0]]['friction']
plug_shape_props[0].rolling_friction = 0.0  # default = 0.0
plug_shape_props[0].torsion_friction = 0.0  # default = 0.0
plug_shape_props[0].restitution = 0.0  # default = 0.0
plug_shape_props[0].compliance = 0.0  # default = 0.0
plug_shape_props[0].thickness = 0.0  # default = 0.0
```

Asset configuration includes:
- Density and mass properties
- Friction coefficients
- Collision properties
- Visual rendering settings

Sources:
- [isaacgymenvs/tasks/factory/factory_env_insertion.py:87-125]()
- [isaacgymenvs/tasks/factory/factory_base.py:108-162]()

### Training Configuration

Factory tasks use PPO (Proximal Policy Optimization) as the default training algorithm:

```yaml
# Key PPO parameters
learning_rate: 1.0e-4
gamma: 0.99  # Discount factor
e_clip: 0.2  # PPO clipping parameter
horizon_length: 128  # Steps per update
minibatch_size: 512  # Batch size for updates
mini_epochs: 8  # Optimization epochs per update
```

The training configuration emphasizes:
- Stable learning with appropriate hyperparameters
- Normalized observations and advantages
- Value function bootstrapping
- Gradient norm clipping

Sources:
- [isaacgymenvs/cfg/train/FactoryTaskNutBoltScrewPPO.yaml:36-72]()

---

# Page: Motion-Based Tasks

# Motion-Based Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [isaacgymenvs/__init__.py](isaacgymenvs/__init__.py)
- [isaacgymenvs/learning/amp_players.py](isaacgymenvs/learning/amp_players.py)
- [isaacgymenvs/learning/common_player.py](isaacgymenvs/learning/common_player.py)
- [isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py](isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py)
- [isaacgymenvs/tasks/amp/utils_amp/gym_util.py](isaacgymenvs/tasks/amp/utils_amp/gym_util.py)
- [isaacgymenvs/tasks/amp/utils_amp/logger.py](isaacgymenvs/tasks/amp/utils_amp/logger.py)
- [isaacgymenvs/tasks/amp/utils_amp/motion_lib.py](isaacgymenvs/tasks/amp/utils_amp/motion_lib.py)
- [isaacgymenvs/tasks/humanoid_amp.py](isaacgymenvs/tasks/humanoid_amp.py)

</details>



This page documents the motion-based tasks in IsaacGymEnvs, specifically focusing on tasks that utilize reference motion data to guide the learning of physically realistic movements. The primary implementation is the HumanoidAMP environment, which demonstrates the Adversarial Motion Priors (AMP) approach for humanoid character control.

## Overview

Motion-based tasks in IsaacGymEnvs use reference motion data (typically from motion capture) to train reinforcement learning policies that produce natural, realistic movements while also achieving task goals. These tasks are particularly useful for developing physically plausible character animation and robotics control.

### Key Features

- Reference motion data integration from motion capture files
- Time-series observation construction to capture motion dynamics
- Adversarial reward mechanisms that encourage realistic movement
- Multiple state initialization strategies to promote robust policies
- Support for different character morphologies

### Motion-Based Tasks Architecture

```mermaid
graph TD
    A["Motion Data (.npy files)"] --> B["MotionLib"]
    B --> C["HumanoidAMP Task"]
    C --> D["Observation Construction"]
    C --> E["Reward Computation"]
    C --> F["State Management"]
    
    G["Policy Network"] --> H["Actions"]
    H --> C
    
    I["Discriminator Network"] --> E
    
    D --> J["AMP Observations"]
    J --> G
    J --> I
    
    K["State Initialization"] --> F
    L["Reference Motion"] --> K
    L --> I
```

Sources: [isaacgymenvs/tasks/humanoid_amp.py:47-85](), [isaacgymenvs/tasks/amp/utils_amp/motion_lib.py:41-154]()

## Motion Data Management

Motion data is loaded and processed by the `MotionLib` class, which provides an interface to extract poses, rotations, and velocities from reference motion files.

### Motion Library Structure

```mermaid
classDiagram
    class MotionLib {
        +motion_file: str
        +num_dofs: int
        +key_body_ids: Tensor
        +device: str
        +_motions: List[SkeletonMotion]
        +_motion_lengths: ndarray
        +_motion_weights: ndarray
        +_load_motions()
        +num_motions()
        +get_total_length()
        +sample_motions(n)
        +sample_time(motion_ids)
        +get_motion_state(motion_ids, motion_times)
    }
    
    class SkeletonMotion {
        +tensor: Tensor
        +skeleton_tree: SkeletonTree
        +local_rotation: Tensor
        +global_rotation: Tensor
        +global_translation: Tensor
        +fps: float
        +global_velocity: Tensor
        +global_angular_velocity: Tensor
    }
    
    MotionLib --> SkeletonMotion: "loads and manages"
```

Sources: [isaacgymenvs/tasks/amp/utils_amp/motion_lib.py:41-323](), [isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py:1026-1148]()

### Motion Loading Process

The `MotionLib` class handles loading motion data from files:

1. Motion files are specified via path, with optional YAML configuration for multiple motions
2. Each motion file is loaded as a `SkeletonMotion` object
3. Motion velocities are computed from position data
4. The system maintains statistics like motion duration and frame count

Motion data can be sampled randomly or deterministically, and the library provides methods to extract state information at specific time points within a motion.

Sources: [isaacgymenvs/tasks/amp/utils_amp/motion_lib.py:155-206](), [isaacgymenvs/tasks/amp/utils_amp/motion_lib.py:83-153]()

## HumanoidAMP Task Implementation

The `HumanoidAMP` class is the main implementation of a motion-based task. It inherits from `HumanoidAMPBase` and adds functionality specific to the AMP approach.

### Class Structure

```mermaid
classDiagram
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class HumanoidAMPBase {
        +_build_env()
        +_create_ground_plane()
        +_create_envs()
        +_compute_reward()
        +_reset_actors()
    }
    
    class HumanoidAMP {
        +StateInit: Enum
        -_state_init: StateInit
        -_hybrid_init_prob: float
        -_num_amp_obs_steps: int
        -_motion_lib: MotionLib
        -_amp_obs_buf: Tensor
        +get_num_amp_obs()
        +amp_observation_space
        +fetch_amp_obs_demo()
        -_reset_actors(env_ids)
        -_reset_ref_state_init(env_ids)
        -_compute_amp_observations()
    }
    
    VecTask <|-- HumanoidAMPBase
    HumanoidAMPBase <|-- HumanoidAMP
```

Sources: [isaacgymenvs/tasks/humanoid_amp.py:49-105]()

### State Initialization Strategies

The `HumanoidAMP` class supports multiple state initialization strategies, defined in the `StateInit` enum:

| Strategy | Description |
|----------|-------------|
| Default | Initialize with default pose defined in the humanoid asset |
| Start | Initialize from the beginning of a reference motion |
| Random | Initialize from a random point in a reference motion |
| Hybrid | Probabilistically choose between reference and default initialization |

The initialization strategy can be configured via the task configuration file:

```
stateInit: "Random"  # or "Default", "Start", "Hybrid"
hybridInitProb: 0.5  # Probability of using reference init in Hybrid mode
```

Sources: [isaacgymenvs/tasks/humanoid_amp.py:51-55](), [isaacgymenvs/tasks/humanoid_amp.py:151-165]()

## AMP Observations

A key aspect of motion-based tasks is the construction of observations that capture the temporal dynamics of motion.

### Observation Components

The AMP observations include:
- Root height (1 value)
- Root rotation (6 values - tangent/normal representation)
- Root velocity (3 values)
- Root angular velocity (3 values)
- DOF positions (52 values)
- DOF velocities (28 values)
- Key body positions (12 values)

These values are collected for multiple time steps (configured via `numAMPObsSteps`) to capture the temporal aspect of the motion.

```mermaid
graph TD
    A["Character State"] --> B["Root State"]
    A --> C["DOF State"]
    A --> D["Key Body Positions"]
    
    B --> B1["Root Height"]
    B --> B2["Root Rotation"]
    B --> B3["Root Velocity"]
    B --> B4["Root Angular Velocity"]
    
    C --> C1["DOF Positions"]
    C --> C2["DOF Velocities"]
    
    E["History Buffer"] --> F["Current Observation"]
    
    F --> G["History Observation t-1"]
    G --> H["History Observation t-2"]
    H --> I["..."]
    
    B1 --> F
    B2 --> F
    B3 --> F
    B4 --> F
    C1 --> F
    C2 --> F
    D --> F
```

Sources: [isaacgymenvs/tasks/humanoid_amp.py:46](), [isaacgymenvs/tasks/humanoid_amp.py:75-81](), [isaacgymenvs/tasks/humanoid_amp.py:300-333]()

### Observation Construction Process

The observation construction process involves:

1. Capturing the current character state (root state, DOF state, key body positions)
2. Computing local observations relative to the character's frame of reference
3. Storing the current observation in a buffer
4. Maintaining a history of previous observations
5. Flattening the observation buffer for input to the policy and discriminator networks

Sources: [isaacgymenvs/tasks/humanoid_amp.py:283-292](), [isaacgymenvs/tasks/humanoid_amp.py:274-281]()

## Training with AMP

Training a motion-based task with AMP involves both a policy network and a discriminator network. The policy network learns to perform the task, while the discriminator learns to distinguish between the agent's motions and reference motions.

### AMP Training Workflow

```mermaid
sequenceDiagram
    participant Environment as "HumanoidAMP Environment"
    participant Policy as "Policy Network"
    participant Discriminator as "Discriminator Network"
    participant MotionData as "Reference Motion Data"
    
    Environment->>Environment: Initialize with motion data
    
    loop Training Loop
        Environment->>Policy: Provide observations
        Policy->>Environment: Generate actions
        Environment->>Environment: Step simulation
        Environment->>Environment: Compute AMP observations
        
        Environment->>Discriminator: Real motion samples
        MotionData->>Discriminator: Reference motion samples
        Discriminator->>Environment: Discriminator reward
        
        Environment->>Policy: Update policy with rewards
        Environment->>Discriminator: Update discriminator
    end
```

Sources: [isaacgymenvs/learning/amp_players.py:38-115](), [isaacgymenvs/tasks/humanoid_amp.py:87-96]()

### AMP Player Implementation

The `AMPPlayerContinuous` class handles the inference part of AMP:

```mermaid
classDiagram
    class BasePlayer {
        +run()
        +reset()
    }
    
    class CommonPlayer {
        +_build_net_config()
        +_post_step()
        +_build_net()
    }
    
    class AMPPlayerContinuous {
        -_normalize_amp_input: bool
        -_disc_reward_scale: float
        -_print_disc_prediction: bool
        +_build_net()
        +_post_step()
        +_build_net_config()
        -_preproc_amp_obs()
        -_eval_disc()
        -_calc_amp_rewards()
        -_calc_disc_rewards()
    }
    
    BasePlayer <|-- CommonPlayer
    CommonPlayer <|-- AMPPlayerContinuous
```

Sources: [isaacgymenvs/learning/amp_players.py:38-115](), [isaacgymenvs/learning/common_player.py:37-196]()

## Motion Demonstration Sampling

To train the discriminator, the system needs to sample motion demonstrations from the reference data. The `fetch_amp_obs_demo` method provides this functionality.

### Demo Sampling Process

1. Sample random motion IDs from the motion library
2. Sample random time points within those motions
3. Extract motion states (positions, rotations, velocities) at those time points
4. Construct AMP observations from the sampled states
5. Create a buffer of demonstration observations for the discriminator

Sources: [isaacgymenvs/tasks/humanoid_amp.py:108-137]()

## Advanced Features and Extensions

### Motion Retargeting

The PoseLib library includes functionality for retargeting motions between different character skeletons, which can be useful for adapting motion data to different character morphologies.

```mermaid
graph TD
    A["Source Motion"] --> B["Skeleton Mapping"]
    C["Source Skeleton"] --> B
    D["Target Skeleton"] --> B
    B --> E["Retargeted Motion"]
    
    F["Source T-Pose"] --> G["Pose Transformation"]
    H["Target T-Pose"] --> G
    G --> E
```

Sources: [isaacgymenvs/tasks/amp/poselib/poselib/skeleton/skeleton3d.py:783-879]()

### Hybrid Initialization

To promote robust policies, the hybrid initialization strategy combines random sampling from reference motions with default initialization:

```python
ref_probs = torch.tensor([hybrid_init_prob] * num_envs)
ref_init_mask = torch.bernoulli(ref_probs) == 1.0

ref_reset_ids = env_ids[ref_init_mask]         # Initialize from reference
default_reset_ids = env_ids[~ref_init_mask]    # Initialize with defaults
```

This helps prevent overfitting to specific motion clips or initialization conditions.

Sources: [isaacgymenvs/tasks/humanoid_amp.py:210-223]()

## Integration with Isaac Gym

Motion-based tasks are fully integrated with the Isaac Gym environment:

1. The `HumanoidAMP` task extends the VecTask base class
2. Physics simulation is performed by Isaac Gym's GPU-accelerated simulator
3. Observations and rewards are computed on the GPU for efficiency
4. The task is compatible with the standard training pipeline using RL Games

Sources: [isaacgymenvs/__init__.py:14-55](), [isaacgymenvs/tasks/humanoid_amp.py:57-69]()

## Conclusion

Motion-based tasks in IsaacGymEnvs, particularly the HumanoidAMP implementation, provide a powerful framework for learning physically realistic motion skills from reference data. By combining GPU-accelerated physics simulation with the AMP approach, these tasks enable efficient training of policies that produce natural, human-like movements.

---

# Page: Domain Randomization

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dextreme.md](docs/dextreme.md)
- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml)
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py](isaacgymenvs/tasks/dextreme/adr_vec_task.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)

</details>



## Purpose and Scope

This page documents the domain randomization systems in IsaacGymEnvs, which provide methods to make reinforcement learning policies more robust to different physics parameters than those used during training. Domain randomization is particularly important for sim-to-real transfer, allowing policies trained in simulation to perform well in the real world by being exposed to a wide range of simulation conditions. 

For information about DeXtreme, which extends domain randomization capabilities with a practical application to dexterous manipulation tasks, see the DeXtreme Framework documentation in the wiki.

## Overview

Domain randomization works by varying simulation parameters (such as friction, mass, damping, etc.) during training to help policies generalize across different environmental conditions. IsaacGymEnvs supports two approaches to domain randomization:

1. **Manual Domain Randomization**: User-defined fixed ranges for various physics parameters
2. **Automatic Domain Randomization (ADR)**: Dynamically adjusted parameter ranges based on agent performance

The implementation allows for "on the fly" domain randomization, where dynamics can be changed when resetting the environment without needing to reload assets. This makes the randomization process computationally efficient.

```mermaid
flowchart TD
    A["RL Training Loop"] --> B["Environment Reset"]
    B --> C["apply_randomizations()"]
    C --> D["Sample Parameters from Distributions"]
    D --> E["Apply Parameters to Environment"]
    E --> F["Continue Training"]
    F --> B
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-840](), [docs/domain_randomization.md:4-32]()

## Domain Randomization Dictionary

The domain randomization system uses a nested dictionary structure to specify parameters, distributions, and scheduling options. This dictionary can be configured in the YAML files or programmatically.

### Parameter Groups

Four main parameter groups can be randomized:

| Parameter Group | Description | Example |
|---|---|---|
| `observations` | Adds noise to agent observations | Camera noise, sensor errors |
| `actions` | Adds noise to agent actions | Control imprecision |
| `sim_params` | Physics parameters for the entire scene | Gravity, contact parameters |
| `actor_params` | Properties of specific actors | Joint friction, mass, damping |

### Randomization Options

For each parameter to randomize, you can specify:

| Option | Description | Possible Values |
|---|---|---|
| `distribution` | Distribution type to sample from | `uniform`, `loguniform`, `gaussian` |
| `range` | Range of values | `[a, b]` for min/max or mean/variance |
| `operation` | How to apply the sampled value | `additive`, `scaling` |
| `schedule` | How to change randomization over time | `constant`, `linear` |
| `schedule_steps` | Frames until full randomization | Integer frame count |
| `setup_only` | Randomize only during setup | `True`, `False` (default) |

```mermaid
flowchart TD
    A["Domain Randomization Dictionary"] --> B["observations"]
    A --> C["actions"]
    A --> D["sim_params"]
    A --> E["actor_params"]
    
    B --> B1["distribution: 'uniform'"]
    B --> B2["range: [0, 0.05]"]
    B --> B3["operation: 'additive'"]
    B --> B4["schedule: 'linear'"]
    
    D --> D1["gravity"]
    D1 --> D1a["range: [0, 0.4]"]
    D1 --> D1b["operation: 'additive'"]
    D1 --> D1c["distribution: 'uniform'"]
    
    E --> E1["actor_name"]
    E1 --> E2["dof_properties"]
    E2 --> E2a["damping"]
    E2a --> E2a1["range: [0.3, 3.0]"]
    E2a --> E2a2["operation: 'scaling'"]
    E2a --> E2a3["distribution: 'loguniform'"]
    
    E1 --> E3["rigid_body_properties"]
    E3 --> E3a["mass"]
    E3a --> E3a1["range: [0.5, 1.5]"]
    E3a --> E3a2["operation: 'scaling'"]
    E3a --> E3a3["setup_only: True"]
```

Sources: [docs/domain_randomization.md:35-107](), [isaacgymenvs/utils/dr_utils.py:70-132]()

## Manual Domain Randomization

Manual domain randomization involves explicitly specifying the ranges for parameters you want to randomize during training.

### Configuration in YAML

To enable domain randomization, add the following to your task's YAML config file:

```yaml
task:
  randomize: True
  randomization_params:
    frequency: 600  # How many frames between randomizations
    
    # Add noise to observations
    observations:
      range: [0, .05]
      operation: "additive"
      distribution: "uniform"
      schedule: "constant"
      schedule_steps: 5000
    
    # Add noise to actions
    actions:
      range: [0., .05]
      operation: "additive"
      distribution: "uniform"
      schedule: "linear"
      schedule_steps: 5000
    
    # Randomize simulation parameters
    sim_params: 
      gravity:
        range: [0, 0.4]
        operation: "additive"
        distribution: "uniform"
    
    # Randomize actor properties
    actor_params:
      hand:  # Actor name must match what's used in gym.create_actor
        dof_properties:
          damping:
            range: [0.3, 3.0]
            operation: "scaling"
            distribution: "loguniform"
```

### Implementation in Task Code

To use manual domain randomization in your task class:

1. Load the randomization parameters in your task's `__init__` method:
   ```python
   self.randomization_params = self.cfg["task"]["randomization_params"]
   ```

2. Call `apply_randomizations` in the `create_sim()` method for initial randomization (required for properties like mass and scale that can't be changed during simulation):
   ```python
   def create_sim(self):
       # Create sim code...
       self.apply_randomizations(self.randomization_params)
   ```

3. Update the randomize buffer in your task's `post_physics_step` method:
   ```python
   def post_physics_step(self):
       self.randomize_buf += 1
       # Rest of post_physics_step code...
   ```

4. Apply randomizations during reset:
   ```python
   def reset(self, env_ids):
       self.apply_randomizations(self.randomization_params)
       # Rest of reset code...
   ```

```mermaid
sequenceDiagram
    participant Task as "RL Task"
    participant VecTask as "VecTask.apply_randomizations()"
    participant Utils as "dr_utils"
    participant Sim as "Isaac Gym Simulation"
    
    Task->>VecTask: Call with randomization_params
    VecTask->>VecTask: Determine environments to randomize
    VecTask->>Utils: get_property_setter_map()
    VecTask->>Utils: get_property_getter_map()
    
    loop For each randomization type
        alt Observations/Actions
            VecTask->>Utils: generate_random_samples()
            VecTask->>VecTask: Store randomization function
        else Sim params
            VecTask->>Sim: Get simulation parameters
            VecTask->>Utils: apply_random_samples()
            VecTask->>Sim: Update simulation parameters
        else Actor params
            loop For each environment and actor
                VecTask->>Sim: Find actor handle
                VecTask->>Sim: Get current properties
                VecTask->>Utils: apply_random_samples()
                VecTask->>Sim: Set updated properties
            end
        end
    end
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-840](), [docs/domain_randomization.md:108-238]()

## Automatic Domain Randomization (ADR)

Automatic Domain Randomization (ADR) extends manual domain randomization by automatically adjusting the parameter ranges based on agent performance. This creates a natural curriculum where randomization ranges gradually increase as the agent improves.

### How ADR Works

ADR dedicates a portion of environments (typically around 40%) to evaluate agent performance at the boundaries of the current parameter ranges. Based on performance:

1. If the agent performs well at the upper/lower boundary, the range is expanded
2. If the agent performs poorly, the range is contracted

This adaptation allows policies to gradually handle increasing diversity of environments.

```mermaid
flowchart TD
    subgraph "Parameter Range Adaptation"
        A["Test Parameter at Lower Bound"] -->|"Performance < Threshold"| B["Shrink Range (Increase Lower Bound)"]
        A -->|"Performance > Threshold"| C["Expand Range (Decrease Lower Bound)"]
        
        D["Test Parameter at Upper Bound"] -->|"Performance > Threshold"| E["Expand Range (Increase Upper Bound)"]
        D -->|"Performance < Threshold"| F["Shrink Range (Decrease Upper Bound)"]
    end
```

### ADR Configuration in YAML

ADR is configured in your task's YAML file under the `adr` section:

```yaml
task:
  adr:
    use_adr: True
    update_adr_ranges: True  # Set to false for evaluation only
    worker_adr_boundary_fraction: 0.4  # Fraction of environments for boundary testing
    adr_queue_threshold_length: 256  # Statistics window size
    adr_objective_threshold_low: 5  # Lower performance threshold
    adr_objective_threshold_high: 20  # Upper performance threshold
    
    params:
      hand_damping:  # Parameter name
        range_path: actor_params.hand.dof_properties.damping.range
        init_range: [0.5, 2.0]  # Initial range
        limits: [0.01, 20.0]  # Min/max possible values
        delta: 0.01  # Increment for range adjustments
        delta_style: 'additive'  # How to apply the delta
```

### Implementation Details

The ADR system is implemented through the `ADRVecTask` class, which extends the base `VecTask` class to add ADR functionality:

```mermaid
classDiagram
    class VecTask {
        -dr_randomizations: dict
        -original_props: dict
        +apply_randomizations(dr_params)
    }
    
    class dr_utils {
        +generate_random_samples()
        +apply_random_samples()
        +get_property_setter_map()
        +get_property_getter_map()
    }
    
    class ADRVecTask {
        -use_adr: bool
        -adr_params: dict
        -worker_types: tensor
        -adr_objective_queues: list
        +get_current_adr_params(dr_params)
        +get_dr_params_by_env_id(env_id, default_dr_params, current_adr_params)
        +adr_update(...)
    }
    
    class RolloutWorkerModes {
        <<enumeration>>
        ADR_ROLLOUT
        ADR_BOUNDARY
        TEST_ENV
    }
    
    VecTask --> dr_utils: uses
    ADRVecTask --|> VecTask: extends
    ADRVecTask --> RolloutWorkerModes: uses
```

The ADR system uses different worker types:
- `ADR_ROLLOUT`: Standard training environments using current parameter ranges
- `ADR_BOUNDARY`: Environments used to evaluate performance at range boundaries
- `TEST_ENV`: Environments for measuring overall performance metrics

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:57-61](), [isaacgymenvs/tasks/dextreme/adr_vec_task.py:489-611](), [docs/domain_randomization.md:253-274]()

## Available Randomizable Properties

The domain randomization system can randomize various properties for different components of the simulation.

### Rigid Body Properties
- `mass`: Mass value in kg 
- `invMass`: Inverse of mass value

### Rigid Shape Properties
- `friction`: Coefficient of static friction
- `rolling_friction`: Coefficient of rolling friction
- `torsion_friction`: Coefficient of torsion friction
- `restitution`: Coefficient of restitution
- `compliance`: Material compliance coefficient
- `thickness`: Object rest distance from surface

### DOF Properties
- `lower`: Lower limit of DOF (radians/meters)
- `upper`: Upper limit of DOF (radians/meters)
- `velocity`: Maximum velocity of DOF
- `effort`: Maximum effort/force
- `stiffness`: DOF stiffness
- `damping`: DOF damping
- `friction`: DOF friction coefficient
- `armature`: DOF armature (added inertia)

### Tendon Properties
- `stiffness`: Tendon spring stiffness
- `damping`: Tendon and limit damping
- `fixed_spring_rest_length`: Fixed tendon spring rest length
- `fixed_lower_limit`: Fixed tendon length lower limit
- `fixed_upper_limit`: Fixed tendon length upper limit

Sources: [docs/domain_randomization.md:175-207](), [isaacgymenvs/utils/dr_utils.py:145-208]()

## Practical Use Cases

Domain randomization has been successfully used in several tasks in IsaacGymEnvs:

### DeXtreme Framework

The DeXtreme framework uses advanced domain randomization techniques to transfer policies for dexterous manipulation from simulation to real Allegro Hand robots. It offers both manual domain randomization and ADR variants.

Example for training with manual domain randomization:

```bash
python train.py task=AllegroHandDextremeManualDR task.env.resetTime=8 task.env.successTolerance=0.4
```

Example for training with ADR:

```bash
python train.py task=AllegroHandDextremeADR num_envs=8192 task.env.resetTime=8 task.env.controlFrequencyInv=2
```

### ANYmal Rough Terrain

The ANYmal Rough Terrain environment uses domain randomization to train policies that can handle various terrain types and robot dynamics:

```bash
python train.py task=AnymalTerrain
```

Sources: [docs/dextreme.md:90-145](), [docs/rl_examples.md:207-231]()

## Conclusion

Domain randomization is a powerful technique for training robust policies that can transfer from simulation to the real world. IsaacGymEnvs provides a comprehensive framework for both manual domain randomization and automatic domain randomization, with extensive configuration options to tailor the randomization to specific tasks.

The implementation is highly efficient, allowing for "on the fly" randomization without the computational overhead of reloading assets. This makes it practical to use domain randomization at scale, with thousands of parallel environments.

By using the domain randomization capabilities in IsaacGymEnvs, you can significantly improve the robustness of your policies and increase the likelihood of successful sim-to-real transfer.

---

# Page: Manual Domain Randomization

# Manual Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/cfg/task/AllegroHand.yaml](isaacgymenvs/cfg/task/AllegroHand.yaml)
- [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml](isaacgymenvs/cfg/task/AllegroHandLSTM.yaml)
- [isaacgymenvs/cfg/task/ShadowHand.yaml](isaacgymenvs/cfg/task/ShadowHand.yaml)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)

</details>



This document provides a comprehensive guide to Manual Domain Randomization (MDR) in IsaacGymEnvs. MDR is a technique used to make reinforcement learning policies more robust by randomizing simulation parameters during training. By training agents with varying physics properties, MDR helps bridge the "sim-to-real gap" when transferring policies to real-world hardware.

For information about Automatic Domain Randomization (ADR), which adaptively adjusts randomization ranges based on agent performance, see [Automatic Domain Randomization](#5.2).

## What is Manual Domain Randomization?

Manual Domain Randomization involves explicitly defining the ranges of simulation parameters to be randomized during training. This approach requires specifying exactly how much each parameter can vary, rather than allowing the system to automatically adjust these ranges based on agent performance.

```mermaid
flowchart TD
    subgraph "MDR Overview"
        A["Policy Training Loop"] --> B["Environment Reset"]
        B --> C["apply_randomizations()"]
        C --> D["Randomized Simulation Parameters"]
        D --> E["Policy Training with Varied Physics"]
        E --> F["Robust Policy"]
    end
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-840](), [docs/domain_randomization.md:7-32]()

## Domain Randomization Architecture

The manual domain randomization system is integrated into the core `VecTask` class and consists of several components working together:

```mermaid
classDiagram
    class VecTask {
        -dr_randomizations
        -original_props
        -first_randomization
        -randomize_buf
        +apply_randomizations(dr_params)
        +get_actor_params_info(dr_params, env)
    }
    
    class DrUtils {
        +get_property_setter_map(gym)
        +get_property_getter_map(gym)
        +get_default_setter_args(gym)
        +generate_random_samples(params, shape, step_count)
        +apply_random_samples(prop, og_prop, attr, params, step_count)
        +check_buckets(gym, envs, dr_params)
    }
    
    class YamlConfig {
        +randomize: bool
        +randomization_params: dict
        +frequency: int
        +observations: dict
        +actions: dict
        +sim_params: dict
        +actor_params: dict
    }
    
    VecTask --> DrUtils: Uses utilities
    VecTask --> YamlConfig: Reads configuration
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-840](), [isaacgymenvs/utils/dr_utils.py:35-228]()

## Randomizable Parameters

Domain randomization can be applied to four main categories of parameters:

| Category | Description | Examples |
|----------|-------------|----------|
| **observations** | Adds noise to agent observations | Position, velocity observations |
| **actions** | Adds noise to agent actions | Motor commands, torques |
| **sim_params** | Physics engine parameters | Gravity, contact parameters |
| **actor_params** | Actor-specific properties | Mass, damping, friction, DOF limits |

For each parameter, you can specify:

1. **Distribution**: How random values are sampled
2. **Range**: Minimum and maximum values or mean and variance
3. **Operation**: How random values are applied (additive or scaling)
4. **Schedule**: How randomization changes over time
5. **Frequency**: How often randomization is applied

Sources: [docs/domain_randomization.md:33-106](), [isaacgymenvs/cfg/task/AllegroHand.yaml:67-159]()

## Randomization Distributions and Operations

The system supports multiple ways to generate and apply random values:

```mermaid
graph TD
    subgraph "Distribution Types"
        U["Uniform Distribution
        U(min, max)"] 
        LU["LogUniform Distribution
        exp(U(log(min), log(max)))"]
        G["Gaussian Distribution
        N(mean, variance)"]
    end
    
    subgraph "Operations"
        A["Additive
        value = original + random"]
        S["Scaling
        value = original * random"]
    end
    
    subgraph "Scheduling"
        C["Constant
        Apply after N steps"]
        L["Linear
        Gradually increase strength"]
    end
    
    U --> P["Parameter Value"]
    LU --> P
    G --> P
    
    P --> A
    P --> S
    
    A --> F["Final Parameter Value"]
    S --> F
    
    C --> R["Randomization Strength"]
    L --> R
    
    R --> P
```

Sources: [isaacgymenvs/utils/dr_utils.py:71-132](), [docs/domain_randomization.md:57-95]()

## Configuring Domain Randomization

Domain randomization is configured through YAML files with the following structure:

```mermaid
graph TD
    subgraph "YAML Configuration"
        TP["task.randomize: True"] --> RP["randomization_params"]
        RP --> FREQ["frequency: N"]
        RP --> OBS["observations"]
        RP --> ACT["actions"]
        RP --> SIM["sim_params"]
        RP --> ACT_P["actor_params"]
        
        OBS --> OBS_PROPS["range
        operation
        distribution
        schedule
        schedule_steps"]
        
        ACT --> ACT_PROPS["range
        operation
        distribution
        schedule
        schedule_steps"]
        
        SIM --> SIM_PROPS["gravity
        other_params"]
        
        ACT_P --> ACTORS["actor_name (e.g., 'hand', 'object')"]
        
        ACTORS --> PROPS["dof_properties
        rigid_body_properties
        rigid_shape_properties
        tendon_properties
        color
        scale"]
        
        PROPS --> ATTR["specific attributes
        (damping, stiffness, etc.)"]
        
        ATTR --> CONF["range
        operation
        distribution
        schedule
        schedule_steps
        setup_only
        num_buckets"]
    end
```

Sources: [docs/domain_randomization.md:108-169](), [isaacgymenvs/cfg/task/AllegroHand.yaml:67-159]()

## Actor Properties Available for Randomization

The following properties can be randomized for actors in the simulation:

| Property Type | Attributes | Description |
|---------------|------------|-------------|
| **dof_properties** | lower, upper, velocity, effort, stiffness, damping, friction, armature | Properties of degrees of freedom |
| **rigid_body_properties** | mass, invMass | Mass properties of rigid bodies |
| **rigid_shape_properties** | friction, rolling_friction, torsion_friction, restitution, compliance, thickness | Contact properties of rigid shapes |
| **tendon_properties** | stiffness, damping, fixed_spring_rest_length, fixed_lower_limit, fixed_upper_limit | Properties of tendons |

Sources: [docs/domain_randomization.md:175-207](), [isaacgymenvs/cfg/task/ShadowHand.yaml:92-169]()

## Implementation in Code

To implement domain randomization in your environment:

1. **Initialize randomization params in your Task's `__init__`**:
   ```python
   self.randomization_params = self.cfg["task"]["randomization_params"]
   ```

2. **Apply initial randomization in `create_sim()`** (required for `mass` or `scale` properties):
   ```python
   self.apply_randomizations(self.randomization_params)
   ```

3. **Track randomization scheduling in `post_physics_step()`**:
   ```python
   self.randomize_buf += 1
   ```

4. **Apply randomizations during resets**:
   ```python
   def reset_idx(self, env_ids):
       self.apply_randomizations(self.randomization_params)
       # ... rest of reset code
   ```

Sources: [docs/domain_randomization.md:211-237](), [isaacgymenvs/tasks/base/vec_task.py:610-620]()

## Understanding the Randomization Function

The `apply_randomizations` method in `VecTask` is the core of the domain randomization system:

```mermaid
flowchart TD
    A["apply_randomizations(dr_params)"] --> B{"First randomization?"}
    B -->|Yes| C["Randomize all environments"]
    B -->|No| D["Check environments for randomization"]
    C --> E["Get parameters to randomize"]
    D --> E
    
    E --> F["Process non-physical params
    (observations, actions)"]
    E --> G["Process sim_params"]
    E --> H["Process actor_params"]
    
    H --> I["For each actor and property:"]
    I --> J["Get original values"]
    J --> K["Apply random samples"]
    K --> L["Set new property values"]
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-840](), [isaacgymenvs/utils/dr_utils.py:148-208]()

## Example Configuration

Here's an example configuration from the AllegroHand task:

```yaml
task:
  randomize: True
  randomization_params:
    frequency: 720  # How many steps between randomizations
    observations:
      range: [0, .002]  # White noise range
      range_correlated: [0, .001]  # Correlated noise range
      operation: "additive"
      distribution: "gaussian"
    actions:
      range: [0., .05]
      range_correlated: [0, .015] 
      operation: "additive"
      distribution: "gaussian"
    sim_params:
      gravity:
        range: [0, 0.4]
        operation: "additive"
        distribution: "gaussian"
    actor_params:
      hand:
        color: True
        dof_properties:
          damping: 
            range: [0.3, 3.0]
            operation: "scaling"
            distribution: "loguniform"
          stiffness:
            range: [0.75, 1.5]
            operation: "scaling"
            distribution: "loguniform"
```

Sources: [isaacgymenvs/cfg/task/AllegroHand.yaml:67-135]()

## Special Considerations

### Bucketing for Material Properties

For friction and other material properties, a bucketing system is used to limit the number of unique materials:

```mermaid
graph TD
    A["Property with num_buckets > 0"] --> B["Compute bucket boundaries"]
    B --> C["Assign property to nearest bucket"]
    C --> D["Limited set of unique material values"]
```

Sources: [isaacgymenvs/utils/dr_utils.py:135-145](), [isaacgymenvs/utils/dr_utils.py:210-228]()

### Setup-Only Properties

Some properties like `mass` and `scale` can only be randomized once before simulation starts:

```yaml
rigid_body_properties:
  mass: 
    range: [0.5, 1.5]
    operation: "scaling"
    distribution: "uniform"
    setup_only: True  # Randomized only once before simulation
```

Sources: [docs/domain_randomization.md:96-100](), [isaacgymenvs/cfg/task/AllegroHand.yaml:121-127]()

## Practical Tips

1. **Start Small**: Begin with narrow randomization ranges and gradually increase them.
2. **Prioritize Physical Parameters**: Focus on parameters likely to vary in the real world (friction, mass, damping).
3. **Balance Randomization and Learning**: Excessive randomization can make tasks too difficult to learn.
4. **Monitor Performance**: Track policy performance across different randomization values.
5. **Use Scheduling**: Gradually introduce randomization using the schedule feature.

Sources: [docs/domain_randomization.md:7-32](), [docs/domain_randomization.md:223-230]()

## Comparison with Automatic Domain Randomization

| Feature | Manual DR | Automatic DR |
|---------|-----------|--------------|
| **Range Setting** | Manually specified in config | Automatically adjusted based on agent performance |
| **Configuration** | Fixed ranges in YAML | Initial ranges that expand/contract automatically |
| **Adaptation** | None during training | Continuous adaptation of ranges |
| **Implementation** | Simpler, requires less computation | More complex, requires performance evaluation |
| **Best For** | Known parameter variations | Unknown or wide parameter variations |

Sources: [docs/domain_randomization.md:253-290]()

Manual Domain Randomization is ideal when you have good prior knowledge about the range of parameter variations you expect to encounter in the real world. When these ranges are unknown or when you want the policy to be robust to the widest possible range of parameters, consider using Automatic Domain Randomization instead ([see ADR documentation](#5.2)).

---

# Page: Automatic Domain Randomization (ADR)

# Automatic Domain Randomization (ADR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dextreme.md](docs/dextreme.md)
- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml](isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml)
- [isaacgymenvs/cfg/task/AllegroHandDextremeManualDR.yaml](isaacgymenvs/cfg/task/AllegroHandDextremeManualDR.yaml)
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml)
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml)
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py](isaacgymenvs/tasks/dextreme/adr_vec_task.py)

</details>



## Overview

Automatic Domain Randomization (ADR) is a technique for improving sim-to-real transfer of reinforcement learning policies by automatically adapting randomization parameter ranges during training. Unlike manual domain randomization where parameter ranges are fixed, ADR dynamically expands or contracts these ranges based on agent performance, creating a natural curriculum that enhances policy robustness.

This page documents the ADR implementation in IsaacGymEnvs, which is particularly relevant for dexterous manipulation tasks such as in the DeXtreme project. For information about manual domain randomization, see [Manual Domain Randomization](#5.1).

Sources: [docs/domain_randomization.md:252-284](), [docs/dextreme.md:252-284]()

## Core Concepts

ADR builds upon traditional domain randomization by automatically adjusting the randomization ranges during training. The fundamental idea is to:

1. Start with narrow parameter ranges where the policy can succeed
2. Gradually expand ranges when the policy performs well at the boundaries
3. Contract ranges when the policy performs poorly at the boundaries
4. Create a natural curriculum that allows policies to learn increasingly difficult scenarios

This approach leads to more robust policies that can handle a wider variety of real-world conditions without having to manually tune randomization ranges.

```mermaid
graph TD
    subgraph "ADR Process"
        A["Initialize narrow parameter ranges"]
        B["Train policy across parameter range"]
        C["Evaluate performance at range boundaries"]
        D["Expand/contract range based on performance"]
        E["Repeat until convergence or time limit"]
        
        A --> B
        B --> C
        C --> D
        D --> B
        B --> E
    end
```

Title: ADR Training Process Flow

Sources: [docs/domain_randomization.md:252-284](), [isaacgymenvs/tasks/dextreme/adr_vec_task.py:550-660]()

## Implementation Architecture

ADR in IsaacGymEnvs is implemented primarily through the `ADRVecTask` class, which extends the `VecTaskDextreme` class. This architecture enables efficient vectorized implementation across multiple parallel environments.

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +step(actions)
        +reset()
    }
    
    class VecTask {
        +apply_randomizations(dr_params)
        +reset()
    }
    
    class VecTaskDextreme {
        +use_dict_obs: bool
        +obs_dict: Dict
    }
    
    class ADRVecTask {
        +use_adr: bool
        +adr_params: Dict
        +worker_types: Tensor
        +adr_tensor_values: Dict
        +adr_objective_queues: List
        +get_current_adr_params()
        +get_dr_params_by_env_id()
        +modify_adr_param()
        +adr_update()
    }
    
    class RolloutWorkerModes {
        +ADR_ROLLOUT: int
        +ADR_BOUNDARY: int
        +TEST_ENV: int
    }
    
    class AllegroHandDextremeADR {
        +update_observations()
        +compute_reward()
    }
    
    Env <|-- VecTask
    VecTask <|-- VecTaskDextreme
    VecTaskDextreme <|-- ADRVecTask
    ADRVecTask <|-- AllegroHandDextremeADR
    ADRVecTask --> RolloutWorkerModes
```

Title: ADR Class Hierarchy in IsaacGymEnvs

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:489-661]()

## Worker Types and Environment Allocation

ADR uses different types of environments to perform different roles during training:

| Worker Type | Purpose | Description |
|-------------|---------|-------------|
| `ADR_ROLLOUT` | Regular training | Uses current ADR parameter ranges for normal policy training |
| `ADR_BOUNDARY` | Performance evaluation | Tests policy at parameter range boundaries to determine expansion/contraction |
| `TEST_ENV` | Overall evaluation | Uses default DR parameters to measure overall success rate |

A fraction of environments (specified by `worker_adr_boundary_fraction` in the configuration) is devoted to boundary testing. The remaining environments are used for normal training rollouts.

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:57-61](), [isaacgymenvs/tasks/dextreme/adr_vec_task.py:500-507]()

## ADR Parameter Configuration

Each parameter controlled by ADR is defined in the YAML configuration with the following attributes:

```mermaid
graph TD
    subgraph "ADR Parameter Configuration"
        A["Parameter Name"]
        B["range_path: path to parameter in DR config"]
        C["init_range: [min, max] starting range values"]
        D["limits: [min, max] absolute limits for range values"]
        E["delta: step size for range adjustment"]
        F["delta_style: 'additive' or 'multiplicative'"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        A --> F
    end
```

Title: ADR Parameter Configuration Structure

Example parameter definition from the configuration:

```yaml
hand_damping:
  range_path: actor_params.hand.dof_properties.damping.range
  init_range: [0.5, 2.0]
  limits: [0.01, 20.0]
  delta: 0.01
  delta_style: 'additive'
```

Sources: [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml:250-332]()

## ADR Algorithm

The core ADR algorithm works by adjusting parameter ranges based on policy performance at the boundaries. This process follows a specific logic for each parameter:

```mermaid
flowchart TD
    A["Choose parameter and boundary (lower/upper)"] --> B["Evaluate policy performance at boundary"]
    B --> C{"Performance above threshold?"}
    
    subgraph "Lower Bound"
        C -->|"Yes (for lower bound)"| D["Expand range by decreasing lower bound"]
        C -->|"No (for lower bound)"| E["Contract range by increasing lower bound"]
    end
    
    subgraph "Upper Bound"
        C -->|"Yes (for upper bound)"| F["Expand range by increasing upper bound"]
        C -->|"No (for upper bound)"| G["Contract range by decreasing upper bound"]
    end
    
    D --> H["Update parameter range"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Continue training with updated ranges"]
```

Title: ADR Range Adjustment Logic

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:612-661](), [docs/domain_randomization.md:264-270]()

## Performance Evaluation

ADR uses a queue-based system to track performance over time. This ensures that range adjustments are based on sustained performance rather than temporary spikes or drops.

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `adr_queue_threshold_length` | Maximum length of the performance queue for each parameter boundary |
| `adr_objective_threshold_low` | Performance threshold below which ranges are contracted |
| `adr_objective_threshold_high` | Performance threshold above which ranges are expanded |
| `adr_rollout_perf_alpha` | Smoothing factor for computing the rolling average performance |

The system maintains separate queues for each parameter's upper and lower boundaries, updating them based on policy evaluations at those boundaries.

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:556-557](), [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml:237-243]()

## Parameter Types and Domains

ADR can be applied to various types of parameters in the simulation:

### Physics Parameters
- Joint properties (damping, stiffness, friction, limits)
- Mass properties
- Contact properties (friction, restitution)

### Observation and Action Parameters
- Observation delays and noise
- Action delays and noise
- Affine transformations of observations and actions

The following table shows examples of common parameters and their typical ranges:

| Parameter | Description | Typical init_range | Typical limits |
|-----------|-------------|-------------------|----------------|
| hand_damping | Joint damping coefficient | [0.5, 2.0] | [0.01, 20.0] |
| object_friction | Object surface friction | [0.4, 0.8] | [0.01, 2.0] |
| affine_action_white | White noise on actions | [0.0, 0.04] | [0.0, 4.0] |
| action_latency | Control delay in steps | [0.0, 0.0] | [0, 60] |

Sources: [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml:252-422]()

## Integration with Training Pipeline

ADR is integrated into the IsaacGymEnvs training pipeline through the domain randomization system. The main integration points are:

```mermaid
sequenceDiagram
    participant Trainer as "Training Loop"
    participant Task as "ADRVecTask"
    participant DR as "Domain Randomization"
    participant Sim as "Physics Simulation"
    
    Trainer->>Task: reset(env_ids)
    Task->>Task: apply_randomizations(dr_params, randomize_buf, adr_objective)
    
    Task->>DR: get_current_adr_params(dr_params)
    DR-->>Task: current_adr_params
    
    loop For each environment
        Task->>Task: get_dr_params_by_env_id(env_id, default_dr_params, current_adr_params)
        Task->>DR: apply_domain_randomization(env_id, dr_params)
        DR->>Sim: update_physics_properties()
    end
    
    Task->>Task: adr_update()
    Task-->>Trainer: observations
    
    Note over Task,DR: ADR ranges are updated based on performance metrics
```

Title: ADR Integration in Training Pipeline

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:560-607]()

## Checkpoint Saving and Loading

ADR parameters and ranges are saved as part of the environment state in checkpoints, allowing training to be resumed with the same ADR state. The environment state can be controlled through:

| Configuration | Description |
|---------------|-------------|
| `adr_load_from_checkpoint` | Whether to load ADR parameters from checkpoint (True) or use initial ranges from config (False) |

The `get_env_state` and `set_env_state` methods handle the saving and loading of ADR parameters:

```python
def get_env_state(self):
    if self.use_adr:
        return dict(adr_params=self.adr_params)
    else:
        return {}

def set_env_state(self, env_state):
    if env_state is None:
        return
    for key in self.get_env_state().keys():
        if key == "adr_params" and self.use_adr and not self.adr_load_from_checkpoint:
            print("Skipping loading ADR params from checkpoint...")
            continue
        value = env_state.get(key, None)
        if value is None:
            continue
        self.__dict__[key] = value
```

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:368-397](), [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml:227-247]()

## Example: DeXtreme Implementation

The DeXtreme project demonstrates a practical application of ADR for transferring dexterous manipulation policies from simulation to the real world using an Allegro Hand. 

Key components of the DeXtreme ADR implementation:

1. **Task Configuration**: `AllegroHandDextremeADR.yaml` defines the ADR parameters and initial ranges
2. **Training Configuration**: `AllegroHandDextremeADRPPO.yaml` specifies the PPO training settings
3. **Task Implementation**: AllegroHandDextremeADR class integrates with the ADR system

Sample command to train with ADR:
```bash
python train.py task=AllegroHandDextremeADR headless=True seed=-1 num_envs=8192 task.env.resetTime=8 task.env.controlFrequencyInv=2
```

Sources: [docs/dextreme.md:119-132](), [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml:1-444]()

## Use Cases and Practical Considerations

ADR is particularly beneficial for:

1. **Complex Contact-Rich Tasks**: Dexterous manipulation, legged locomotion on various terrains
2. **Sim-to-Real Transfer**: When policies trained in simulation need to be deployed in the real world
3. **Training Robust Policies**: When the policy needs to be resilient to a wide range of conditions

Practical considerations when using ADR:

- **Compute Resources**: ADR requires more parallel environments than standard training (typically 8000+ for good results)
- **Training Time**: ADR training generally takes longer due to the expanded parameter exploration
- **Parameter Selection**: Not all parameters benefit equally from ADR; focus on physics parameters with highest real-world uncertainty
- **Tuning Thresholds**: The expansion/contraction thresholds significantly impact training dynamics

Sources: [docs/dextreme.md:1-50](), [docs/domain_randomization.md:252-342]()

## Performance Metrics and Visualization

A key metric for tracking ADR progress is "nats per dimension" (npd), which measures the entropy of the randomization distributions. As ADR expands parameter ranges, npd increases, indicating greater policy robustness.

Other useful metrics include:
- Success rate at parameter boundaries
- Range sizes over time for each parameter
- Overall success rate on evaluation environments

When evaluating ADR-trained policies, it's important to test not just at the parameter means but across the entire randomized range to ensure true robustness.

Sources: [docs/dextreme.md:247-252]()

## Conclusion

Automatic Domain Randomization provides a powerful framework for training robust policies that can successfully transfer from simulation to the real world. By automatically adapting parameter ranges during training, ADR creates a natural curriculum that helps policies generalize across a wide range of conditions without manual tuning of randomization ranges.

IsaacGymEnvs' implementation of ADR makes efficient use of GPU parallelization to train robust policies for complex manipulation tasks, as demonstrated in the DeXtreme project.

---

# Page: DeXtreme Framework

# DeXtreme Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dextreme.md](docs/dextreme.md)
- [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml](isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml)
- [isaacgymenvs/cfg/task/AllegroHandDextremeManualDR.yaml](isaacgymenvs/cfg/task/AllegroHandDextremeManualDR.yaml)
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml)
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml)
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py](isaacgymenvs/tasks/dextreme/adr_vec_task.py)

</details>



The DeXtreme Framework provides a structured implementation for training robotic manipulation policies in simulation that can successfully transfer to real-world hardware. It specifically focuses on challenging dexterous manipulation tasks like cube rotation with an Allegro hand. The framework implements both Manual Domain Randomization (ManualDR) and Automatic Domain Randomization (ADR) approaches to bridge the reality gap between simulation and physical hardware.

For information about general domain randomization in Isaac Gym, see [Domain Randomization](#5) and [Automatic Domain Randomization (ADR)](#5.2).

## 1. Framework Overview

DeXtreme builds upon the standard AllegroHand environment with additional components specifically designed for robust sim-to-real transfer. The framework focuses on systematically addressing the reality gap through comprehensive randomization of both physical parameters (friction, mass, damping) and non-physical aspects (observation delays, action latency, sensor noise).

The core innovation is the implementation of the Automatic Domain Randomization (ADR) approach that dynamically adjusts randomization ranges based on agent performance, progressively expanding the distribution of environments that the policy can handle.

```mermaid
flowchart TD
    subgraph "DeXtreme Framework"
        ADRVecTask["ADRVecTask\n(Base class for ADR)"]
        ManualDREnv["AllegroHandDextremeManualDR\n(Manual Domain Randomization)"]
        ADREnv["AllegroHandDextremeADR\n(Automatic Domain Randomization)"]
        
        Training["Asymmetric Actor-Critic Training"]
        Deployment["Real-world Deployment"]
    end
    
    SimGap["Reality Gap"]
    
    ADRVecTask --> ADREnv
    VecTask["VecTaskDextreme"] --> ADRVecTask
    VecTask --> ManualDREnv
    
    ManualDREnv --> Training
    ADREnv --> Training
    
    Training --> Deployment
    
    SimGap -.-> |"Challenge"| Deployment
    ADREnv -.-> |"Addresses"| SimGap
    ManualDREnv -.-> |"Addresses"| SimGap
```

Sources: 
- [docs/dextreme.md:2-7]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:489-521]()

## 2. System Architecture

The DeXtreme framework extends the IsaacGymEnvs architecture with specialized components for domain randomization. It implements a layered inheritance structure that provides increasing levels of functionality for handling sim-to-real transfer.

### 2.1 Core Components and Inheritance

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +allocate_buffers()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class EnvDextreme {
        +use_dict_obs: bool
        +obs_dict: dict
        +get_env_state()
        +set_env_state()
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +apply_randomizations(dr_params)
    }
    
    class VecTaskDextreme {
        +step(actions)
        +reset()
        +get_randomization_dict()
    }
    
    class ADRVecTask {
        +use_adr: bool
        +adr_params: dict
        +worker_types: tensor
        +adr_objective_queues: list
        +adr_update()
        +sample_adr_tensor()
        +recycle_envs()
        +get_dr_params_by_env_id()
    }
    
    class AllegroHandDextremeManualDR {
        +cube_rotation_task
        +action_randomizations
        +observation_randomizations
    }
    
    class AllegroHandDextremeADR {
        +uses ADRVecTask functionality
        +expanded_randomization_space
    }
    
    Env <|-- EnvDextreme
    EnvDextreme <|-- VecTaskDextreme
    VecTask <|-- VecTaskDextreme
    VecTaskDextreme <|-- ADRVecTask
    ADRVecTask <|-- AllegroHandDextremeADR
    VecTaskDextreme <|-- AllegroHandDextremeManualDR
```

Sources:
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:65-133]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:104-489]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:489-911]()
- [docs/dextreme.md:10-14]()

### 2.2 Worker Types and Execution Modes

The ADR implementation uses different worker types to efficiently manage the domain randomization process:

```mermaid
flowchart TD
    subgraph "Worker Types"
        RolloutWorker["ADR_ROLLOUT\n(Uses current ADR params)"]
        BoundaryWorker["ADR_BOUNDARY\n(Tests boundary values)"]
        TestWorker["TEST_ENV\n(Evaluation with default params)"]
    end
    
    subgraph "Environment Distribution"
        Envs["Multiple parallel environments"]
        Recycle["Environment recycling\n(Reassigns worker types)"]
    end
    
    BoundaryWorkerLow["Boundary workers\n(testing lower bounds)"]
    BoundaryWorkerHigh["Boundary workers\n(testing upper bounds)"]
    
    BoundaryWorker --> BoundaryWorkerLow
    BoundaryWorker --> BoundaryWorkerHigh
    
    Envs --> RolloutWorker
    Envs --> BoundaryWorker
    Envs --> TestWorker
    
    BoundaryWorkerLow --> Performance["Performance\nmeasurement"]
    BoundaryWorkerHigh --> Performance
    
    Performance --> ADRUpdate["ADR range\nupdates"]
    ADRUpdate --> Recycle
    Recycle --> Envs
```

Sources:
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:57-61]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:524-557]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:570-608]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:740-758]()

## 3. Domain Randomization Approaches

DeXtreme implements two distinct approaches to domain randomization, each with its own advantages:

### 3.1 Manual Domain Randomization (ManualDR)

In the Manual DR approach, randomization ranges for all parameters are explicitly defined in the configuration file. This allows for precise control over the randomization process but requires careful tuning and domain expertise.

Key aspects:
- Parameter ranges are fixed throughout training
- Randomizations are applied to physics properties, observations, and actions
- Supports both additive and scaling operations
- Uses different distributions (uniform, Gaussian, log-uniform)

Example randomization config from AllegroHandDextremeManualDR.yaml:

```
randomization_params:
  sim_params:            # Simulation parameters
    gravity:
      range: [0, 0.5]
    
  actor_params:          # Robot and object properties
    hand:
      dof_properties:
        damping: 
          range: [0.3, 3.0]
        stiffness:
          range: [0.75, 1.5]
        
    object:
      rigid_body_properties:
        mass:
          range: [0.5, 1.5]
        
  observations:          # Observation noise
    dof_pos:
      range: [0, .005]
      range_correlated: [0, .01]
      
  actions:               # Action noise
    range: [0., .05]
    range_correlated: [0, .02]
```

Sources:
- [isaacgymenvs/cfg/task/AllegroHandDextremeManualDR.yaml:107-244]()
- [docs/dextreme.md:92-114]()

### 3.2 Automatic Domain Randomization (ADR)

The ADR approach dynamically adjusts randomization ranges based on agent performance, progressively expanding the distribution of environments the policy can handle.

```mermaid
flowchart TD
    Init["Initialize ADR parameters\nwith narrow ranges"]
    Train["Train policy on current\nrandomization ranges"]
    Eval["Evaluate at boundary values\nfor each parameter"]
    
    subgraph "Parameter Update Logic"
        TestLower["Test lower bound\nperformance"]
        TestUpper["Test upper bound\nperformance"]
        
        UpdateLower["Update lower bound\nbased on performance"]
        UpdateUpper["Update upper bound\nbased on performance"]
    end
    
    Init --> Train
    Train --> Eval
    
    Eval --> TestLower
    Eval --> TestUpper
    
    TestLower --> UpdateLower
    TestUpper --> UpdateUpper
    
    UpdateLower --> |"If changed"| ClearQueue["Clear queue &\nrecycle workers"]
    UpdateUpper --> |"If changed"| ClearQueue
    
    ClearQueue --> Train
    
    UpdateLower -.-> |"No change"| Train
    UpdateUpper -.-> |"No change"| Train
```

Key features of the ADR implementation:
- Dedicated worker types for evaluating boundary performance
- Adaptive range expansion based on performance thresholds
- Incremental parameter adjustments (using delta values)
- Performance tracking with exponential moving average
- Entropy measurement through nats per dimension (npd)

Example ADR config from AllegroHandDextremeADR.yaml:

```
adr:
  use_adr: True
  worker_adr_boundary_fraction: 0.4
  adr_objective_threshold_low: 5
  adr_objective_threshold_high: 20
  
  params:
    hand_damping:
      range_path: actor_params.hand.dof_properties.damping.range
      init_range: [0.5, 2.0]
      limits: [0.01, 20.0]
      delta: 0.01
      delta_style: 'additive'
    
    # Other parameters follow similar structure
```

Sources:
- [isaacgymenvs/cfg/task/AllegroHandDextremeADR.yaml:227-422]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:760-910]()
- [docs/dextreme.md:119-134]()
- [docs/dextreme.md:247-251]()

## 4. Training with DeXtreme

The DeXtreme framework uses Asymmetric Actor-Critic (AAC) where the policy and value function receive different sets of observations:
- Policy only receives information available in the real world
- Value function receives additional privileged information from simulation

### 4.1 Observation and Action Spaces

The framework uses dictionary observations to better organize different types of inputs. This approach makes it easier to manage observations and apply specific randomizations to subsets of the observation space.

| Component | Policy Inputs | Value Function Inputs |
|-----------|---------------|------------------------|
| **Proprioception** | `dof_pos_randomized` | `dof_pos`, `dof_vel`, `dof_force` |
| **Object State** | `object_pose_cam_randomized` | `object_pose`, `object_vels` |
| **Goal Information** | `goal_pose_randomized`, `goal_relative_rot_cam_randomized` | `goal_pose`, `goal_relative_rot` |
| **History** | `last_actions_randomized` | `last_actions` |
| **Privileged** | None | `ft_force_torques`, `gravity_vec`, `ft_states`, etc. |

Sources:
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml:24-31]()
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml:102-118]()
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml:24-30]()
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml:106-128]()
- [docs/dextreme.md:14-48]()

### 4.2 Network Architecture

Both variants use recurrent neural networks for handling temporal dependencies:

```mermaid
flowchart TD
    subgraph "Policy Network"
        PolicyObs["Observation\nInputs"]
        PolicyRNN["LSTM\n(512-768 units)"]
        PolicyMLP["MLP\n(512x512)"]
        PolicyOut["Action\nDistribution"]
    end
    
    subgraph "Value Network"
        ValueObs["Observation +\nPrivileged Inputs"]
        ValueRNN["LSTM\n(1024-2048 units)"]
        ValueMLP["MLP\n(1024x512x256)"]
        ValueOut["Value\nEstimate"]
    end
    
    PolicyObs --> PolicyRNN
    PolicyRNN --> PolicyMLP
    PolicyMLP --> PolicyOut
    
    ValueObs --> ValueRNN
    ValueRNN --> ValueMLP
    ValueMLP --> ValueOut
```

Sources:
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml:32-46]()
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml:121-128]()
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml:31-46]()
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml:130-143]()
- [docs/dextreme.md:92-114]()
- [docs/dextreme.md:119-134]()

## 5. Automatic Domain Randomization Implementation

The ADR implementation is a key component of the DeXtreme framework. It follows Algorithm 1 from the OpenAI paper on Automatic Domain Randomization.

### 5.1 ADR Update Process

The core of the ADR system is the `adr_update` method, which updates parameter ranges based on agent performance:

1. For each ADR parameter:
   - Collect performance metrics for environments testing the lower and upper bounds
   - Update parameter ranges if the average performance crosses thresholds
   - Calculate new boundary values for the next evaluation

2. When parameter bounds change:
   - Clear the performance queue for that parameter
   - Reassign worker types to begin testing the new boundaries

The ADR system tracks "nats per dimension" (npd) as a measure of randomization entropy, which is useful for monitoring training progress.

Sources:
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:760-911]()
- [docs/dextreme.md:247-251]()

### 5.2 Key ADR Components

| Component | Purpose |
|-----------|---------|
| `adr_params` | Dictionary of all ADR parameters and their configuration |
| `worker_types` | Tensor assigning a role to each parallel environment |
| `adr_modes` | For boundary workers, indicates which parameter and which bound to test |
| `adr_objective_queues` | Stores performance metrics for each parameter's lower and upper bounds |
| `recycle_envs` | Reassigns worker types when environments complete their episodes |
| `sample_adr_tensor` | Samples parameter values for tensor-based randomizations |
| `get_dr_params_by_env_id` | Returns environment-specific domain randomization parameters |

Sources:
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:524-557]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:570-608]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:662-739]()
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py:740-758]()

## 6. Practical Usage

### 6.1 Training Commands

For training with Manual Domain Randomization:

```bash
python train.py task=AllegroHandDextremeManualDR \
  task.env.resetTime=8 task.env.successTolerance=0.4 \
  experiment='allegrohand_dextreme_manual_dr' \
  headless=True seed=-1 \
  task.env.apply_random_quat=True
```

For training with Automatic Domain Randomization:

```bash
python train.py task=AllegroHandDextremeADR \
  headless=True seed=-1 \
  num_envs=8192 \
  task.env.resetTime=8 \
  task.env.controlFrequencyInv=2
```

Sources:
- [docs/dextreme.md:92-114]()
- [docs/dextreme.md:119-134]()

### 6.2 Multi-GPU Training

The framework supports distributed training across multiple GPUs:

```bash
torchrun --nnodes=1 --nproc_per_node=${GPUS} --master_addr '127.0.0.1' \
  train.py multi_gpu=True \
  task=AllegroHandDextremeADR \
  headless=True seed=-1 \
  num_envs=8192
```

Sources:
- [docs/dextreme.md:227-245]()

### 6.3 Loading Checkpoints

To load a trained checkpoint for evaluation:

```bash
python train.py task=AllegroHandDextremeADR \
  num_envs=2048 checkpoint=<your_checkpoint_path> \
  test=True \
  task.task.adr.adr_load_from_checkpoint=True \
  task.env.printNumSuccesses=True
```

For ADR checkpoints, setting `adr_load_from_checkpoint=True` ensures that the learned ADR parameters are loaded, preserving the expanded randomization ranges.

Sources:
- [docs/dextreme.md:150-173]()

## 7. Summary

The DeXtreme Framework provides a comprehensive approach to training dexterous manipulation policies that can bridge the sim-to-real gap. Its key contributions are:

1. A structured approach to domain randomization with both manual and automatic methods
2. Implementation of asymmetric actor-critic with separate observation spaces for policy and value function
3. Efficient parallel evaluation of boundary conditions for ADR
4. Support for various randomization types including physics parameters, observation noise, and action delays

This framework has proven effective in transferring cube rotation policies from simulation to real Allegro hand hardware, demonstrating the viability of the approach for challenging dexterous manipulation tasks.

Sources:
- [docs/dextreme.md:2-7]()
- [docs/dextreme.md:247-251]()

---

# Page: Training Configurations

# Training Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/urdf/franka_description/robots/franka_panda_gripper.urdf](assets/urdf/franka_description/robots/franka_panda_gripper.urdf)
- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/cfg/task/Ant.yaml](isaacgymenvs/cfg/task/Ant.yaml)
- [isaacgymenvs/cfg/task/AntSAC.yaml](isaacgymenvs/cfg/task/AntSAC.yaml)
- [isaacgymenvs/cfg/task/FrankaCubeStack.yaml](isaacgymenvs/cfg/task/FrankaCubeStack.yaml)
- [isaacgymenvs/cfg/task/HumanoidSAC.yaml](isaacgymenvs/cfg/task/HumanoidSAC.yaml)
- [isaacgymenvs/cfg/train/AllegroHandPPO.yaml](isaacgymenvs/cfg/train/AllegroHandPPO.yaml)
- [isaacgymenvs/cfg/train/AntSAC.yaml](isaacgymenvs/cfg/train/AntSAC.yaml)
- [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml](isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml)
- [isaacgymenvs/cfg/train/HumanoidSAC.yaml](isaacgymenvs/cfg/train/HumanoidSAC.yaml)
- [isaacgymenvs/tasks/amp/humanoid_amp_base.py](isaacgymenvs/tasks/amp/humanoid_amp_base.py)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the training configuration system used in IsaacGymEnvs. It covers how to configure RL algorithms, network architectures, and training hyperparameters for training agents in Isaac Gym environments. For information on domain randomization techniques during training, see [Domain Randomization](#5), and for details on extending training configurations with custom tasks, see [Extending the Framework](#7).

## Overview of Training Configuration System

IsaacGymEnvs uses [Hydra](https://hydra.cc/) to manage configurations for both environment tasks and training algorithms. Training configurations define all aspects of the reinforcement learning process, including:

- The RL algorithm to use (PPO, SAC)
- Neural network architecture
- Learning hyperparameters
- Training process settings (checkpointing, evaluation, etc.)

```mermaid
flowchart TD
    A["config.yaml"] --> B["task config"]
    A --> C["train config"]
    A --> D["other settings"]
    
    B --> B1["environment parameters"]
    B --> B2["simulation parameters"]
    B --> B3["randomization"]
    
    C --> C1["algorithm selection"]
    C --> C2["network architecture"]
    C --> C3["training hyperparameters"]
    
    D --> D1["device selection"]
    D --> D2["seed"]
    D --> D3["checkpointing"]
```

Sources: [isaacgymenvs/cfg/config.yaml:1-74](), [isaacgymenvs/train.py:70-99]()

## Configuration Loading Process

When you run training with `train.py`, the configurations are loaded and processed in the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant Hydra
    participant TrainPy as "train.py"
    participant RLGames as "RL Games"
    participant Task as "Task Environment"
    
    User->>TrainPy: python train.py task=TaskName
    TrainPy->>Hydra: Load configurations
    Hydra-->>TrainPy: Return merged config
    TrainPy->>TrainPy: Process training config
    TrainPy->>RLGames: Initialize Runner with config
    TrainPy->>Task: Create environment
    RLGames->>Task: Train agent
    TrainPy->>User: Return trained model
```

Sources: [isaacgymenvs/train.py:71-219](), [isaacgymenvs/utils/rlgames_utils.py:53-127]()

The command-line arguments override the default configurations specified in the YAML files. For example, to train an Ant task with PPO:

```
python train.py task=Ant
```

Or to use a different algorithm (SAC):

```
python train.py task=AntSAC train=AntSAC
```

## Supported RL Algorithms

IsaacGymEnvs primarily supports two reinforcement learning algorithms through integration with the RL Games library:

### PPO (Proximal Policy Optimization)

PPO is the default algorithm used for most tasks. It's an on-policy algorithm that balances exploration and stability.

```mermaid
classDiagram
    class PPOConfig {
        algo: a2c_continuous
        model: continuous_a2c_logstd
        network: actor_critic
        learning_rate: float
        horizon_length: int
        minibatch_size: int
        mini_epochs: int
        clip_value: bool
        e_clip: float
        normalize_advantage: bool
        gamma: float
        tau: float
    }
```

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:1-79](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:1-72]()

### SAC (Soft Actor-Critic)

SAC is an off-policy algorithm that is particularly suited for continuous control tasks with large action spaces.

```mermaid
classDiagram
    class SACConfig {
        algo: sac
        model: soft_actor_critic
        network: soft_actor_critic
        replay_buffer_size: int
        batch_size: int
        gamma: float
        init_alpha: float
        learnable_temperature: bool
        critic_tau: float
        num_steps_per_episode: int
        actor_lr: float
        critic_lr: float
        alpha_lr: float
    }
```

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml:1-50](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml:1-50]()

## Common Configuration Parameters

The following table lists common parameters found in training configurations:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `seed` | Random seed for reproducibility | `${...seed}` (inherited from main config) |
| `normalize_input` | Whether to normalize observations | `True` |
| `normalize_value` | Whether to normalize value function | `True` |
| `gamma` | Discount factor | `0.99` |
| `learning_rate` | Learning rate for optimization | `5e-4` |
| `max_epochs` | Maximum number of training epochs | `10000` |
| `save_frequency` | How often to save checkpoints | `100` |
| `num_actors` | Number of parallel environments | `${....task.env.numEnvs}` |

Sources: [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:1-72](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:1-79](), [isaacgymenvs/cfg/train/AntSAC.yaml:1-50]()

## PPO-Specific Configuration

PPO configurations include parameters specific to the PPO algorithm:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `e_clip` | PPO clipping parameter | `0.2` |
| `horizon_length` | Number of steps to collect before updating | `8`, `32` |
| `minibatch_size` | Size of minibatches for updates | `16384` |
| `mini_epochs` | Number of epochs per data collection | `5` |
| `critic_coef` | Weight for critic loss | `4` |
| `entropy_coef` | Weight for entropy bonus | `0.0` |
| `bounds_loss_coef` | Weight for action bounds loss | `0.0001` |
| `value_bootstrap` | Whether to bootstrap value estimates | `True` |

Sources: [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:36-71](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:36-73]()

## SAC-Specific Configuration

SAC configurations include parameters specific to the SAC algorithm:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `replay_buffer_size` | Size of experience replay buffer | `1000000` |
| `batch_size` | Batch size for training | `4096` |
| `init_alpha` | Initial temperature parameter | `1.0` |
| `learnable_temperature` | Whether alpha is learnable | `true` |
| `critic_tau` | Target network update rate | `0.005` |
| `num_steps_per_episode` | Steps per training episode | `8` |
| `num_seed_steps` | Initial steps to fill replay buffer | `5` |
| `num_warmup_steps` | Steps before starting training | `10` |

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml:25-49](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml:25-49]()

## Network Architecture Configuration

The network architecture is specified in the training configuration and can be customized based on task requirements.

```mermaid
flowchart TD
    A["network configuration"] --> B["network type"]
    A --> C["architecture parameters"]
    
    B --> B1["actor_critic (PPO)"]
    B --> B2["soft_actor_critic (SAC)"]
    
    C --> C1["MLP parameters"]
    C --> C2["CNN parameters (if applicable)"]
    C --> C3["LSTM parameters (if applicable)"]
    
    C1 --> D1["units: layer sizes"]
    C1 --> D2["activation: activation function"]
    C1 --> D3["initializer/regularizer"]
```

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:10-33](), [isaacgymenvs/cfg/train/AntSAC.yaml:11-22]()

Example MLP configuration for PPO (AllegroHand):

```yaml
network:
  name: actor_critic
  separate: False
  space:
    continuous:
      mu_activation: None
      sigma_activation: None
      mu_init:
        name: default
      sigma_init:
        name: const_initializer
        val: 0
      fixed_sigma: True
  mlp:
    units: [512, 256, 128]
    activation: elu
    d2rl: False
    initializer:
      name: default
    regularizer:
      name: None
```

Source: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:10-33]()

## Task-Specific Training Configurations

Different tasks often require specific hyperparameters for effective training. The framework provides task-specific configurations that are optimized for each environment.

```mermaid
flowchart LR
    A["Default config.yaml"] --"task=Ant"--> B["Ant task config"]
    A --"train=${task}PPO"--> C["AntPPO training config"]
    
    A --"task=AntSAC"--> D["AntSAC task config"]
    A --"train=AntSAC"--> E["AntSAC training config"]
    
    A --"task=FrankaCubeStack"--> F["FrankaCubeStack task config"]
    A --"train=FrankaCubeStackPPO"--> G["FrankaCubeStackPPO training config"]
```

Sources: [isaacgymenvs/cfg/config.yaml:60-66](), [isaacgymenvs/cfg/task/Ant.yaml:1-102](), [isaacgymenvs/cfg/task/AntSAC.yaml:1-8](), [isaacgymenvs/cfg/task/FrankaCubeStack.yaml:1-62]()

For example, FrankaCubeStack uses different network architecture and training parameters compared to Ant:

| Task | Network Architecture | Horizon Length | Minibatch Size |
|------|---------------------|----------------|----------------|
| FrankaCubeStack | `[256, 128, 64]` | 32 | 16384 |
| AllegroHand | `[512, 256, 128]` | 8 | 32768 |

Sources: [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:23-25](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:26-28](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:65-66](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:67-68]()

## Advanced Network Architectures

For more complex tasks, especially those involving memory or hierarchical control, advanced network architectures can be configured.

### AMP (Adversarial Motion Priors)

For tasks like HumanoidAMP that involve learning from motion data, special network architectures are registered:

```mermaid
flowchart TD
    A["build_runner"] --> B["Register AMP components"]
    B --> C1["Register AMPAgent"]
    B --> C2["Register AMPPlayerContinuous"]
    B --> C3["Register ModelAMPContinuous"]
    B --> C4["Register AMPBuilder network"]
```

Sources: [isaacgymenvs/train.py:186-193](), [isaacgymenvs/tasks/amp/humanoid_amp_base.py:49-457]()

## Integration with RL Games

IsaacGymEnvs integrates with the RL Games library for implementing reinforcement learning algorithms. The integration is handled through the following process:

```mermaid
flowchart TD
    A["train.py"] --> B["preprocess_train_config"]
    A --> C["create_isaacgym_env"]
    A --> D["register environment with RL Games"]
    A --> E["build_runner"]
    E --> F["Runner execution"]
    
    B --> B1["Add device settings"]
    B --> B2["Configure model size"]
    
    C --> C1["Create VecTask environment"]
    
    D --> D1["Register RLGPUEnv"]
    D --> D2["Register ComplexObsRLGPUEnv"]
    
    F --> F1["Load config"]
    F --> F2["Train or test"]
```

Sources: [isaacgymenvs/train.py:38-68](), [isaacgymenvs/train.py:120-146](), [isaacgymenvs/train.py:147-167](), [isaacgymenvs/train.py:186-215]()

## Monitoring and Logging

Training progress can be monitored through several logging mechanisms:

1. Console output showing training statistics
2. TensorBoard integration through RL Games
3. Optional WandB (Weights and Biases) integration

The `RLGPUAlgoObserver` class is responsible for collecting and logging metrics during training:

```mermaid
classDiagram
    class RLGPUAlgoObserver {
        +after_init(algo)
        +process_infos(infos, done_indices)
        +after_print_stats(frame, epoch_num, total_time)
        -ep_infos: list
        -direct_info: dict
        -episode_cumulative: dict
        -episode_cumulative_avg: dict
    }
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:130-209](), [isaacgymenvs/train.py:172-197]()

## Running Training

To run training with a specific configuration:

```
python train.py task=TaskName
```

Additional parameters can be specified to override configuration defaults:

```
python train.py task=Ant seed=42 train.params.config.max_epochs=5000
```

To resume training from a checkpoint:

```
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth
```

For testing a trained policy:

```
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth test=True
```

Sources: [isaacgymenvs/train.py:71-219](), [isaacgymenvs/cfg/config.yaml:35-41]()

## Conclusion

This page provided an overview of the training configuration system in IsaacGymEnvs, covering the supported RL algorithms, configuration parameters, and how to customize training for different tasks. For more detailed information about specific algorithms, refer to [PPO Configurations](#6.1) and [SAC Configurations](#6.2), or for advanced network architectures, see [Advanced Network Architectures](#6.3).

---

# Page: PPO Configurations

# PPO Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/urdf/franka_description/robots/franka_panda_gripper.urdf](assets/urdf/franka_description/robots/franka_panda_gripper.urdf)
- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/cfg/task/Ant.yaml](isaacgymenvs/cfg/task/Ant.yaml)
- [isaacgymenvs/cfg/task/AntSAC.yaml](isaacgymenvs/cfg/task/AntSAC.yaml)
- [isaacgymenvs/cfg/task/FrankaCubeStack.yaml](isaacgymenvs/cfg/task/FrankaCubeStack.yaml)
- [isaacgymenvs/cfg/task/HumanoidSAC.yaml](isaacgymenvs/cfg/task/HumanoidSAC.yaml)
- [isaacgymenvs/cfg/train/AllegroHandPPO.yaml](isaacgymenvs/cfg/train/AllegroHandPPO.yaml)
- [isaacgymenvs/cfg/train/AntSAC.yaml](isaacgymenvs/cfg/train/AntSAC.yaml)
- [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml](isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml)
- [isaacgymenvs/cfg/train/HumanoidSAC.yaml](isaacgymenvs/cfg/train/HumanoidSAC.yaml)
- [isaacgymenvs/tasks/amp/humanoid_amp_base.py](isaacgymenvs/tasks/amp/humanoid_amp_base.py)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



This page documents the Proximal Policy Optimization (PPO) configurations available in the IsaacGymEnvs framework. It covers the key parameters, default configurations for different environments, and how to customize PPO settings for your specific training needs. For information about SAC configurations, see [SAC Configurations](#6.2).

## Overview of PPO in IsaacGymEnvs

IsaacGymEnvs uses PPO as its primary reinforcement learning algorithm, leveraging RL Games as the underlying implementation. The PPO algorithm is configured through YAML files and processed using Hydra configuration management.

```mermaid
flowchart TB
    subgraph "PPO Configuration Flow"
        A["Hydra Config Loading"] --> B["Environment Creation"]
        B --> C["RL Games Runner"]
        C --> D["PPO Training Loop"]
        
        E["task=Task PPO YAML"] --> A
        F["config.yaml"] --> A
        
        D -->|"Training Update"| G["Policy Network"]
        D -->|"Value Update"| H["Value Network"]
        
        I["PPO Parameters"] --> D
    end
```

Sources: [isaacgymenvs/train.py:32-215](), [isaacgymenvs/cfg/config.yaml:1-73]()

## Core PPO Parameters

The PPO implementation in IsaacGymEnvs exposes numerous hyperparameters for fine-tuning. Here are the most important ones:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `ppo` | Enables PPO algorithm | `True` |
| `gamma` | Discount factor | 0.99 |
| `tau` | GAE parameter | 0.95 |
| `learning_rate` | Initial learning rate | 5e-4 |
| `lr_schedule` | Learning rate schedule type | `adaptive` |
| `e_clip` | PPO clipping parameter | 0.2 |
| `entropy_coef` | Entropy bonus coefficient | 0.0 |
| `horizon_length` | Steps per environment per update | 8-32 |
| `minibatch_size` | Minibatch size for training | 16384-32768 |
| `mini_epochs` | Optimization epochs per update | 5 |
| `critic_coef` | Value function loss coefficient | 4 |
| `clip_value` | Whether to clip value function | `True` |

Sources: [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:1-72](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:1-79]()

## PPO Configuration Structure

The PPO configuration in IsaacGymEnvs follows a hierarchical structure with several main sections:

```mermaid
classDiagram
    class "PPO Configuration" {
        +params
    }
    
    class "params" {
        +seed
        +algo
        +model
        +network
        +config
    }
    
    class "algo" {
        +name: "a2c_continuous"
    }
    
    class "model" {
        +name: "continuous_a2c_logstd"
    }
    
    class "network" {
        +name: "actor_critic"
        +separate: Boolean
        +space
        +mlp
    }
    
    class "config" {
        +name: String
        +env_name: "rlgpu"
        +ppo: True
        +horizon_length: Integer
        +learning_rate: Float
        +minibatch_size: Integer
        +gamma: Float
        +tau: Float
        +e_clip: Float
        +...
    }
    
    "PPO Configuration" --> "params"
    "params" --> "algo"
    "params" --> "model"
    "params" --> "network"
    "params" --> "config"
```

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:1-79](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:1-72]()

## Network Architecture Configuration

PPO uses neural networks for both policy and value functions. Here's how to configure the network architecture:

```mermaid
flowchart TB
    subgraph "Network Configuration"
        A["network"] --> B["name: actor_critic"]
        A --> C["separate: false/true"]
        A --> D["space configuration"]
        A --> E["mlp configuration"]
        
        D --> D1["continuous"]
        D1 --> D2["mu_activation"]
        D1 --> D3["sigma_activation"]
        D1 --> D4["fixed_sigma"]
        
        E --> E1["units: [512, 256, 128]"]
        E --> E2["activation: elu/relu"]
        E --> E3["d2rl: false/true"]
        E --> E4["initializer/regularizer"]
    end
```

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:10-33](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:9-32]()

### Key Network Parameters:

- `separate`: Determines if policy and value networks are separate or shared
- `units`: Size of each hidden layer in the MLP
- `activation`: Activation function (elu, relu, etc.)
- `d2rl`: Whether to use D2RL architecture (deep dense residual networks)
- `fixed_sigma`: Whether action standard deviation is learned or fixed

## Task-Specific Configurations

Different tasks in IsaacGymEnvs come with tailored PPO configurations. Here are examples of how configurations differ between tasks:

### Manipulation vs Locomotion Tasks

| Parameter | AllegroHand (Manipulation) | Ant (Locomotion) | FrankaCubeStack (Manipulation) |
|-----------|-------------------|-----------------|------------------------|
| Network Units | [512, 256, 128] | N/A (Default) | [256, 128, 64] |
| Horizon Length | 8 | N/A (Default) | 32 |
| Minibatch Size | 32768 | N/A (Default) | 16384 |
| KL Threshold | 0.016 | N/A (Default) | 0.008 |
| Reward Scale | 0.01 | N/A (Default) | 1.0 |

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:25-73](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:24-71](), [isaacgymenvs/cfg/task/Ant.yaml:1-102]()

## PPO vs SAC Configuration

In IsaacGymEnvs, tasks can be configured to use either PPO or SAC. Here's a comparison of key differences:

```mermaid
flowchart LR
    subgraph "Algorithm Selection"
        A["train: ${task}PPO"] --> B["PPO Configuration"]
        C["train: ${task}SAC"] --> D["SAC Configuration"]
    end
    
    subgraph "PPO Properties"
        B --> E["On-policy"]
        B --> F["Clip-based trust region"]
        B --> G["Value function critic"]
        B --> H["Discrete/Continuous actions"]
    end
    
    subgraph "SAC Properties"
        D --> I["Off-policy"]
        D --> J["Entropy regularization"]
        D --> K["Q-function critics"]
        D --> L["Continuous actions only"]
    end
```

Sources: [isaacgymenvs/cfg/config.yaml:60-66](), [isaacgymenvs/cfg/train/AntSAC.yaml:1-50](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml:1-50]()

## Training Pipeline Integration

The PPO configuration integrates with the broader training pipeline as follows:

```mermaid
sequenceDiagram
    participant User
    participant Hydra
    participant TrainScript
    participant RLGames
    participant PPOAgent
    participant Environment
    
    User->>Hydra: python train.py task=MyTask
    Hydra->>TrainScript: Load configuration
    TrainScript->>RLGames: Initialize runner
    RLGames->>PPOAgent: Create agent with PPO config
    PPOAgent->>Environment: Interact with environment
    
    loop Training Loop
        Environment->>PPOAgent: Observations
        PPOAgent->>Environment: Actions
        Environment->>PPOAgent: Rewards, next observations
        PPOAgent->>PPOAgent: Collect trajectory data
        
        alt Horizon reached
            PPOAgent->>PPOAgent: Compute advantages
            loop mini_epochs times
                PPOAgent->>PPOAgent: Update policy (clipped objective)
                PPOAgent->>PPOAgent: Update value function
            end
        end
    end
    
    RLGames->>User: Trained model
```

Sources: [isaacgymenvs/train.py:70-210](), [isaacgymenvs/utils/rlgames_utils.py:43-210]()

## Customizing PPO Configurations

### Overriding Default Parameters

You can override default PPO parameters through command line arguments when launching training:

```bash
python train.py task=Ant train.params.config.learning_rate=1e-4 train.params.config.gamma=0.995
```

### Key Parameters to Tune

1. **Learning Rate & Schedule**: Adjust based on training stability
   - `learning_rate`: Start with 5e-4 and adjust as needed
   - `lr_schedule`: "adaptive" works well with PPO's KL divergence monitoring

2. **Sample Efficiency Parameters**:
   - `horizon_length`: Smaller values (8-16) for complex manipulation tasks
   - `minibatch_size`: Larger values for more stable updates
   - `mini_epochs`: Typically 5-10 (more can lead to overfitting)

3. **Exploration Control**:
   - `entropy_coef`: Increase for more exploration (0.0-0.01)
   - `e_clip`: PPO's trust region size (0.1-0.3)

4. **Network Architecture**:
   - Manipulation tasks often benefit from larger networks (more units)
   - Locomotion tasks can work with smaller networks

Sources: [isaacgymenvs/train.py:170-200](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:40-73](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:36-72]()

## Advanced Features

### Adaptive Learning Rate

PPO in IsaacGymEnvs supports adaptive learning rate scheduling based on KL divergence:

```yaml
learning_rate: 5e-4
lr_schedule: adaptive
schedule_type: standard
kl_threshold: 0.008
```

This adjusts the learning rate to maintain the KL divergence between policy updates near the specified threshold.

### Population-Based Training Support

PPO configurations can be used with population-based training (PBT) for hyperparameter optimization:

```yaml
population_based_training: ${pbt.enabled}
pbt_idx: ${pbt.policy_idx}
```

This allows multiple PPO agents with different hyperparameters to be trained in parallel, with periodic replacement of poorly performing configurations.

Sources: [isaacgymenvs/train.py:45-55]()

## Common Issues and Solutions

| Issue | Possible Solutions |
|-------|-------------------|
| Training instability | Reduce learning rate, increase batch size |
| Premature convergence | Increase entropy coefficient, reduce clipping parameter |
| Slow learning | Increase learning rate, adjust network architecture |
| Value function inaccuracy | Increase critic coefficient, enable value clipping |
| Memory issues | Reduce batch size, simplify network |

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:52-67](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:50-71]()

## Example: Humanoid AMP with PPO

For complex tasks like Humanoid AMP (Adversarial Motion Priors), the PPO configuration integrates with task-specific settings:

```mermaid
flowchart TD
    A["PPO Configuration"] --> B["Humanoid AMP Task"]
    B --> C["Motion Dataset"]
    
    subgraph "PPO-AMP Integration"
        A --> D["Policy Network"]
        A --> E["Value Network"]
        B --> F["Discriminator Network"]
        
        D -->|"Actions"| G["Humanoid Control"]
        F -->|"Style Rewards"| E
        H["Task Rewards"] --> E
    end
```

Sources: [isaacgymenvs/tasks/amp/humanoid_amp_base.py:49-562]()

## Conclusion

PPO is the primary training algorithm in IsaacGymEnvs, with a flexible configuration system that can be adapted to a wide range of tasks. The framework's modular design allows for easy customization of PPO parameters through YAML files and command-line overrides.

For more advanced network architectures or custom training configurations, refer to [Advanced Network Architectures](#6.3) and [Customizing Training](#7.2).

---

# Page: SAC Configurations

# SAC Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/cfg/task/Ant.yaml](isaacgymenvs/cfg/task/Ant.yaml)
- [isaacgymenvs/cfg/task/AntSAC.yaml](isaacgymenvs/cfg/task/AntSAC.yaml)
- [isaacgymenvs/cfg/task/HumanoidSAC.yaml](isaacgymenvs/cfg/task/HumanoidSAC.yaml)
- [isaacgymenvs/cfg/train/AllegroHandPPO.yaml](isaacgymenvs/cfg/train/AllegroHandPPO.yaml)
- [isaacgymenvs/cfg/train/AntSAC.yaml](isaacgymenvs/cfg/train/AntSAC.yaml)
- [isaacgymenvs/cfg/train/HumanoidSAC.yaml](isaacgymenvs/cfg/train/HumanoidSAC.yaml)

</details>



This document details the configuration parameters for using Soft Actor-Critic (SAC) with Isaac Gym Environments. SAC is an off-policy reinforcement learning algorithm designed for continuous control tasks that balances exploration and exploitation through an entropy-maximization framework. For information about PPO configurations in IsaacGymEnvs, see [PPO Configurations](#6.1).

## Algorithm Overview

Soft Actor-Critic (SAC) is a state-of-the-art reinforcement learning algorithm for continuous control domains. Unlike traditional methods that strictly maximize expected reward, SAC includes an entropy term in its objective function. This encourages exploration and improves robustness by maximizing both reward and policy entropy.

The algorithm consists of:
- An actor network (policy) that outputs an action distribution
- Dual critic networks (Q-functions) to mitigate overestimation bias
- A temperature parameter (alpha) to control the entropy contribution
- A replay buffer for off-policy learning

```mermaid
flowchart TD
    A["SAC Algorithm"] --> B["Policy Network"]
    A --> C["Dual Q-Networks"]
    A --> D["Temperature Parameter (α)"]
    A --> E["Replay Buffer"]
    
    B --> F["Action Distribution"]
    C --> G["Action-Value Estimates"]
    
    H["Environment"] --> I["State/Observation"]
    F --> J["Action"]
    J --> H
    
    I --> B
    I --> C
    
    K["Training Loop"] --> L["Sample from Replay Buffer"]
    L --> M["Update Critics"]
    M --> N["Update Policy"]
    N --> O["Update Temperature"]
```

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml]()

## Configuration Structure

SAC configurations in IsaacGymEnvs consist of two main components:

1. **Training Configuration** - Defines algorithm-specific parameters, network architecture, and training hyperparameters
2. **Task Configuration** - Inherits from base task settings with environment-specific adjustments for SAC

```mermaid
graph TD
    A["SAC Configuration"] --> B["Training Configuration"]
    A --> C["Task Configuration"]
    
    B --> D["Algorithm Parameters"]
    B --> E["Network Architecture"]
    B --> F["Learning Parameters"]
    B --> G["Replay Buffer Settings"]
    
    C --> H["Base Task Settings"]
    C --> I["SAC-Specific Overrides"]
    
    H --> J["Physics Settings"]
    H --> K["Reward Function"]
    H --> L["Termination Conditions"]
    
    I --> M["Number of Environments"]
```

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml](), [isaacgymenvs/cfg/task/AntSAC.yaml]()

## Training Configuration Parameters

The training configuration file defines all SAC algorithm parameters and is typically located in `isaacgymenvs/cfg/train/` (e.g., `AntSAC.yaml`).

### Algorithm & Model Parameters

| Parameter | Description |
|-----------|-------------|
| `algo.name` | Algorithm name, set to "sac" |
| `model.name` | Model identifier, set to "soft_actor_critic" |
| `network.name` | Network architecture identifier, set to "soft_actor_critic" |
| `network.separate` | Whether to use separate networks for actor and critic (set to `True`) |
| `network.log_std_bounds` | Range for action log standard deviation: [-5, 2] |

### Network Architecture

| Parameter | Description |
|-----------|-------------|
| `network.mlp.units` | List of hidden layer sizes, default: [512, 256] |
| `network.mlp.activation` | Activation function, default: "relu" |
| `network.mlp.initializer.name` | Weight initialization method |

### Learning Parameters

| Parameter | Description |
|-----------|-------------|
| `config.init_alpha` | Initial temperature parameter (default: 1.0) |
| `config.alpha_lr` | Learning rate for temperature parameter (default: 0.005) |
| `config.actor_lr` | Learning rate for actor network (default: 0.0005) |
| `config.critic_lr` | Learning rate for critic networks (default: 0.0005) |
| `config.critic_tau` | Target smoothing coefficient for critic (default: 0.005) |
| `config.gamma` | Discount factor (default: 0.99) |
| `config.learnable_temperature` | Whether alpha is learnable (default: true) |
| `config.normalize_input` | Whether to normalize observations (default: True) |

### Replay Buffer Parameters

| Parameter | Description |
|-----------|-------------|
| `config.replay_buffer_size` | Maximum replay buffer size (default: 1,000,000) |
| `config.batch_size` | Batch size for training (default: 4096) |
| `config.num_seed_steps` | Initial random steps to fill buffer (default: 5) |
| `config.num_warmup_steps` | Steps before starting training (default: 10) |
| `config.num_steps_per_episode` | Steps per update cycle (default: 8) |

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml:1-50](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml:1-50]()

## Task Configuration Parameters

The task configuration for SAC typically inherits from the base task configuration while making SAC-specific adjustments. These files are located in `isaacgymenvs/cfg/task/` (e.g., `AntSAC.yaml`).

The most significant difference is the number of environments used:

```yaml
env:
  numEnvs: ${resolve_default:64,${...num_envs}}
```

SAC configurations typically use fewer environments (default: 64) compared to PPO configurations (default: 4096), as SAC is an off-policy algorithm that can learn efficiently from a smaller number of environments.

Sources: [isaacgymenvs/cfg/task/AntSAC.yaml:1-8](), [isaacgymenvs/cfg/task/HumanoidSAC.yaml:1-8]()

## Example Usage

To train an environment using SAC, you need to specify both the task and training configurations:

```bash
python train.py task=AntSAC
```

This command will use:
- Task config: `isaacgymenvs/cfg/task/AntSAC.yaml`
- Training config: `isaacgymenvs/cfg/train/AntSAC.yaml`

Currently, these environments have pre-configured SAC settings:
- Ant
- Humanoid

Sources: [docs/rl_examples.md:60-87]()

## Differences from PPO Configurations

SAC differs from PPO configurations in several key aspects:

| Aspect | SAC | PPO |
|--------|-----|-----|
| Algorithm Type | Off-policy | On-policy |
| Number of Environments | Fewer (~64) | More (~4096) |
| Replay Buffer | Required (1M transitions) | Not used |
| Network Structure | Actor + dual critics | Single actor-critic |
| Update Frequency | More frequent | Less frequent |
| Temperature Parameter | Yes (controls exploration) | No (uses fixed entropy coefficient) |
| Learning Rate | Separate for actor/critic/alpha | Single learning rate |

```mermaid
graph TB
    subgraph "SAC Architecture"
        A1["Policy Network"] --> B1["Action Distribution"]
        C1["Q-Network 1"] --> D1["Q-Value 1"]
        E1["Q-Network 2"] --> F1["Q-Value 2"]
        G1["Replay Buffer"] --> H1["Experience Batch"]
        H1 --> A1
        H1 --> C1
        H1 --> E1
    end
    
    subgraph "PPO Architecture"
        A2["Policy Network"] --> B2["Action Distribution"]
        A2 --> C2["Value Estimate"]
        D2["Current Batch"] --> A2
    end
```

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml]()

## Performance Considerations

When using SAC in IsaacGymEnvs, consider the following:

1. **Memory Usage**: SAC requires a replay buffer, which can consume significant memory depending on the observation/action dimensions.

2. **Compute Requirements**: Despite using fewer environments, SAC may require similar compute resources due to more frequent network updates.

3. **Training Stability**: SAC typically offers more stable training than PPO for continuous control tasks, especially those with complex dynamics.

4. **Exploration-Exploitation Balance**: The temperature parameter (`init_alpha` and `learnable_temperature`) significantly affects the exploration behavior of the agent. Higher values promote more exploration.

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml:27-49](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml:27-49]()

---

# Page: Advanced Network Architectures

# Advanced Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isaacgymenvs/cfg/task/AllegroHand.yaml](isaacgymenvs/cfg/task/AllegroHand.yaml)
- [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml](isaacgymenvs/cfg/task/AllegroHandLSTM.yaml)
- [isaacgymenvs/cfg/task/ShadowHand.yaml](isaacgymenvs/cfg/task/ShadowHand.yaml)
- [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml](isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml)
- [isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml](isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml)
- [isaacgymenvs/utils/utils.py](isaacgymenvs/utils/utils.py)

</details>



## Purpose and Scope

This document outlines advanced neural network architectures available in the IsaacGymEnvs framework for reinforcement learning policies. It focuses on memory-enabled networks like LSTMs (Long Short-Term Memory) and complex architecture configurations that extend beyond standard feedforward networks. These advanced architectures are particularly useful for tasks requiring temporal reasoning, handling partial observability, or managing complex state representations. For basic network configurations or general training setups, please see [Training Configurations](#6) and [PPO Configurations](#6.1).

## Memory-Based Network Architectures

IsaacGymEnvs supports recurrent neural network (RNN) architectures to enable policies with memory capabilities, which are essential for tasks with partial observability or those requiring temporal reasoning.

### LSTM Networks

Long Short-Term Memory (LSTM) networks are the primary recurrent architecture supported in IsaacGymEnvs. These networks maintain an internal state that allows the policy to remember past observations and actions.

```mermaid
graph TD
    I["Observation Input"] --> LS["LSTM Layer(s)"]
    LS --> MLP["MLP Layer(s)"]
    MLP --> O["Action Output"]
    
    S["Internal State"] -- "Recurrent State" --> LS
    LS -- "Updated State" --> S
    
    subgraph "LSTM Configuration"
        LC1["units: 512/1024"]
        LC2["layers: 1+"]
        LC3["layer_norm: True/False"]
        LC4["before_mlp: True/False"]
    end
```

Sources: [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:41-47](), [isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml:40-45]()

### Key LSTM Configuration Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `name` | Type of recurrent network | `"lstm"` |
| `units` | Number of hidden units in each LSTM cell | `512`, `1024` |
| `layers` | Number of stacked LSTM layers | `1` (can be increased for more capacity) |
| `before_mlp` | Whether LSTM processes inputs before MLP layers | `True` (typical configuration) |
| `layer_norm` | Whether to apply layer normalization | `True` (improves training stability) |

Sources: [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:41-47](), [isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml:40-45]()

## Network Architecture Organization

The network architecture in IsaacGymEnvs follows a modular design pattern that allows for flexible configuration of different components.

```mermaid
graph LR
    I["Input Layer"] --> PROC["Processing Layers"]
    PROC --> O["Output Layer"]
    
    subgraph "Processing Options"
        RNN["RNN/LSTM"]
        MLP["MLP Layers"]
    end
    
    PROC --- RNN
    PROC --- MLP
    
    subgraph "Configuration Files"
        CF1["task/*.yaml"]
        CF2["train/*.yaml"]
    end
    
    CF2 --> PROC
```

Sources: [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:10-47](), [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml]()

## Actor-Critic Architecture with Memory

IsaacGymEnvs implements memory-based policies within the actor-critic framework, allowing for both actor and critic networks to utilize recurrent connections.

```mermaid
graph TD
    OBS["Observations"] --> AP["Actor Policy"]
    OBS --> CV["Critic Value"]
    
    subgraph "Actor Network"
        ARNN["LSTM Layer"] --> AMLP["MLP Layer(s)"]
        AMLP --> ACT["Action Distribution"]
    end
    
    subgraph "Critic Network"
        CRNN["LSTM Layer"] --> CMLP["MLP Layer(s)"]
        CMLP --> VAL["Value Estimate"]
    end
    
    AP --- ARNN
    CV --- CRNN
```

Sources: [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:10-47](), [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:94-139]()

## Complex Network Architecture Configuration

In complex tasks like dexterous manipulation, IsaacGymEnvs supports combining multiple network architecture components.

### Complex Network Example

```mermaid
graph TD
    subgraph "Policy Network"
        I1["Input Observations"] --> LSTM1["LSTM (1024 units)"]
        LSTM1 --> MLP1["MLP Layers (512 units)"]
        MLP1 --> ACT["Actions"]
    end
    
    subgraph "Value Network"
        I2["Full State"] --> MLP2["MLP Layers (512,512,256,128)"]
        MLP2 --> VAL["Value"]
    end
    
    subgraph "Network Parameters"
        P1["activation: elu"]
        P2["layer_norm: True"]
        P3["d2rl: False"]
    end
```

Sources: [isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml:10-46](), [isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml:87-128]()

## Asymmetric Actor-Critic

IsaacGymEnvs supports asymmetric actor-critic architectures where the critic may have access to privileged information not available to the actor. This is particularly useful with memory-based policies.

```mermaid
graph TD
    OI["Actor Observations"] --> AN["Actor Network (LSTM)"]
    AN --> ACT["Actions"]
    
    subgraph "Privileged Information"
        PI1["Full State"]
        PI2["Ground Truth Positions"]
        PI3["Additional Sensors"]
    end
    
    OI --> CN["Critic Network (LSTM)"]
    PI1 --> CN
    PI2 --> CN
    PI3 --> CN
    CN --> VAL["Value Estimate"]
```

Sources: [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml:90](), [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:94-139]()

## Configuring Advanced Networks

Advanced network architectures are configured through YAML files in the IsaacGymEnvs framework.

### Network Configuration Structure

The configuration is typically split between:
1. Task-specific configuration (`cfg/task/*.yaml`)
2. Training/network configuration (`cfg/train/*.yaml`)

#### Main Network Configuration Section Example

```
network:
  name: actor_critic  # or complex_net for more advanced architectures
  separate: False
  space:
    continuous:
      mu_activation: None
      sigma_activation: None
      # Fixed or learnable action distribution parameters
  
  # Define network inputs  
  inputs:
    dof_pos_randomized: {}
    object_pose_cam_randomized: {}
    goal_pose_randomized: {}
    # Other inputs...
  
  # MLP configuration
  mlp:
    units: [256]  # or [512] for larger networks
    activation: elu
    d2rl: False  # Deep Residual RL option
  
  # LSTM configuration  
  rnn:
    name: lstm
    units: 512  # or 1024 for larger capacity
    layers: 1
    before_mlp: True
    layer_norm: True
```

Sources: [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:10-47](), [isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml:10-45]()

## Training Configuration for Memory-Based Networks

Memory-based networks require special training configurations to handle sequential data properly.

### Key Parameters for Training LSTM Networks

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `seq_length` | Sequence length for LSTM backpropagation | `16` |
| `horizon_length` | PPO horizon length | `16` (often matches seq_length) |
| `minibatch_size` | Batch size for training | `16384` |
| `mini_epochs` | PPO epochs per data collection | `4` |
| `normalize_input` | Whether to normalize network inputs | `True` |
| `normalize_value` | Whether to normalize value outputs | `True` |

Sources: [isaacgymenvs/cfg/train/AllegroHandLSTMPPO.yaml:52-86](), [isaacgymenvs/cfg/train/AllegroHandLSTM_BigPPO.yaml:50-85]()

## Use Cases for Advanced Architectures

### When to Use Memory-Based Networks

Memory-based networks like LSTMs are particularly beneficial in:

1. **Partially Observable Environments**: When the agent cannot directly observe all relevant state information
2. **Tasks with Delays**: When there are sensory delays or action latencies 
3. **Sequential Decision Problems**: Tasks requiring multi-step reasoning
4. **Environments with Noise or Stochasticity**: When noise makes state estimation challenging

Example from the AllegroHand configuration:

```
env:
  # Observation delays that necessitate memory
  cubeObsDelayProb: 0.3
  maxObjectSkipObs: 2
  
  # Action delays that benefit from memory
  actionDelayProbMax: 0.3
  actionLatencyMax: 15
```

Sources: [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml:37-47]()

## Examples and Reference Configurations

IsaacGymEnvs provides several reference configurations for advanced network architectures:

1. **AllegroHandLSTM**: Dexterous manipulation with LSTM policy
2. **ShadowHand**: Complex object manipulation (configurable with LSTMs)

These tasks combine challenging control problems with partial observability, making them ideal candidates for memory-based policies.

Sources: [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml](), [isaacgymenvs/cfg/task/ShadowHand.yaml]()

## Memory Management and Randomization

Advanced network architectures, particularly those with memory components, benefit from proper randomization techniques to ensure robustness:

```
task:
  randomize: True
  randomization_params:
    frequency: 720
    observations:
      # Observation noise helps train robust memory-based policies
      dof_pos:
        range: [0, .005]
        range_correlated: [0, .01]
        operation: "additive"
        distribution: "gaussian"
```

Sources: [isaacgymenvs/cfg/task/AllegroHandLSTM.yaml:105-146]()

---

# Page: Extending the Framework

# Extending the Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/tasks/__init__.py](isaacgymenvs/tasks/__init__.py)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/tasks/quadcopter.py](isaacgymenvs/tasks/quadcopter.py)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



This guide explains how to extend the IsaacGymEnvs framework by creating custom environments and modifying the training process. It focuses on the primary extension points of the framework that allow developers to implement new robotics tasks and customize reinforcement learning algorithms for these tasks.

For basic usage of existing environments, see [Basic Usage](#2.2). For information about the core framework concepts, see [Core Framework](#3).

## Framework Extension Points

IsaacGymEnvs is designed as a flexible framework that can be extended in several key ways:

```mermaid
flowchart TD
    A["IsaacGymEnvs Framework"]
    B["1. Custom Environments"]
    C["2. Training Customization"]
    D["3. Domain Randomization"]
    E["4. Custom Observations/Actions"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> B1["Extend VecTask"]
    B --> B2["Implement Physics"]
    B --> B3["Design Reward Functions"]
    
    C --> C1["Customize PPO/SAC Config"]
    C --> C2["Integrate External RL Libraries"]
    C --> C3["Custom Network Architectures"]
    
    D --> D1["Manual Randomization"]
    D --> D2["Automatic Domain Randomization"]
    
    E --> E1["Custom Observation Space"]
    E --> E2["Custom Action Space"]
    E --> E3["Dict Observations"]
```

Sources: [isaacgymenvs/tasks/base/vec_task.py](), [isaacgymenvs/train.py](), [isaacgymenvs/utils/rlgames_utils.py]()

## Extension Architecture

To effectively extend the framework, it's important to understand the inheritance hierarchy and how different components interact:

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +allocate_buffers()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +apply_randomizations(dr_params)
    }
    
    class CustomTask {
        +__init__(cfg, ...)
        +create_sim()
        +create_envs()
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_observations()
        +compute_reward()
    }
    
    class TrainingSystem {
        +preprocess_train_config()
        +register_algorithms()
        +register_networks()
        +run_training()
    }
    
    Env <|-- VecTask
    VecTask <|-- CustomTask
    CustomTask -- TrainingSystem
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:67-207](), [isaacgymenvs/train.py:38-69]()

## Creating Custom Tasks

The core of extending IsaacGymEnvs is creating custom task environments by inheriting from the `VecTask` class, which provides the foundation for vectorized physics-based environments.

### Custom Task Implementation Steps

1. **Create a new Python file** in the `isaacgymenvs/tasks/` directory
2. **Define a new class** that inherits from `VecTask`
3. **Implement required methods** including:
   - `__init__`: Initialize environment, parse configuration
   - `create_sim`: Set up the physics simulation
   - `pre_physics_step`: Process actions before simulation step
   - `post_physics_step`: Update observations, calculate rewards
   - `reset_idx`: Reset specific environments
   - `compute_observations`: Calculate and return observations
   - `compute_reward`: Calculate rewards and termination conditions

### Required Methods

Here's a more detailed breakdown of the essential methods to implement:

| Method | Purpose | Implementation Notes |
|--------|---------|---------------------|
| `__init__(self, cfg, ...)` | Initialize task | Parse config, set dimensions for observation/action spaces |
| `create_sim(self)` | Set up physics simulation | Configure simulation parameters, create assets |
| `create_envs(self, num_envs, ...)` | Create environment instances | Set up environments with actors and properties |
| `pre_physics_step(self, actions)` | Process actions | Apply actions to robot joints/forces |
| `post_physics_step(self)` | Process simulation results | Update observation and reward buffers |
| `compute_observations(self)` | Generate observations | Fill observation buffer with environment state |
| `compute_reward(self)` | Calculate rewards | Implement reward function and termination logic |
| `reset_idx(self, env_ids)` | Reset environments | Reset specific environments to initial state |

Sources: [isaacgymenvs/tasks/base/vec_task.py:348-359](), [isaacgymenvs/tasks/quadcopter.py:40-121](), [isaacgymenvs/tasks/base/vec_task.py:298-325]()

### Task Registration

After creating your custom task, register it in the `isaacgymenvs/tasks/__init__.py` file to make it accessible to the training system:

1. Import your task class at the top of the file:
   ```python
   from .your_task_file import YourTask
   ```

2. Add your task to the `isaacgym_task_map` dictionary:
   ```python
   isaacgym_task_map = {
       # ... existing tasks
       "YourTask": YourTask,
   }
   ```

Sources: [isaacgymenvs/tasks/__init__.py:29-114]()

### Example Task Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant CustomTask
    participant VecTask
    participant IsaacGym
    
    User->>CustomTask: Create new class inheriting VecTask
    CustomTask->>VecTask: Initialize with config
    VecTask->>IsaacGym: create_sim()
    CustomTask->>IsaacGym: Configure physics settings
    CustomTask->>IsaacGym: Load/create robot assets
    CustomTask->>IsaacGym: Create environments
    
    Note over CustomTask,VecTask: Training Loop
    
    VecTask->>CustomTask: pre_physics_step(actions)
    CustomTask->>IsaacGym: Apply actions to actors
    VecTask->>IsaacGym: Step simulation
    VecTask->>CustomTask: post_physics_step()
    CustomTask->>CustomTask: compute_observations()
    CustomTask->>CustomTask: compute_reward()
    CustomTask-->>VecTask: Return obs, rewards, resets
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408](), [isaacgymenvs/tasks/quadcopter.py:301-380]()

## Customizing Training

In addition to creating custom tasks, the framework allows extensive customization of the training process.

### Training Configuration System

IsaacGymEnvs uses Hydra for configuration management, allowing you to override any aspect of the training configuration:

1. **Create a custom PPO configuration** file in `isaacgymenvs/cfg/train/YourTaskPPO.yaml`
2. **Override default parameters** like learning rate, network architecture, etc.
3. **Run training with your configuration** using command-line arguments

Sources: [isaacgymenvs/cfg/config.yaml:1-74](), [isaacgymenvs/train.py:38-69](), [isaacgymenvs/train.py:71-96]()

### Custom Network Architectures

You can define custom neural network architectures for your agents:

1. Create custom network builders (similar to the AMP network in the codebase)
2. Register these with the RL Games framework in the training script
3. Configure them in your training config file

```python
# Register new network architecture example
runner.algo_factory.register_builder('your_algo_name', lambda **kwargs : YourAgentClass(**kwargs))
runner.player_factory.register_builder('your_algo_name', lambda **kwargs : YourPlayerClass(**kwargs))
model_builder.register_model('your_model_name', lambda network, **kwargs : YourModelClass(network))
model_builder.register_network('your_network', lambda **kwargs : YourNetworkBuilder())
```

Sources: [isaacgymenvs/train.py:186-193]()

### Custom Observation Processing

For complex tasks with structured observations, you can customize observation processing:

```mermaid
flowchart LR
    A["Raw Environment\nObservations"] --> B["ComplexObsRLGPUEnv"]
    B -- "Dictionary Processing" --> C["Structured\nRLGames\nObservations"]
    C --> D["Policy Network"]
    
    subgraph "Observation Customization"
        B
        B1["gen_obs_dict()"]
        B2["gen_obs_space()"]
    end
    
    B --> B1
    B --> B2
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:298-399]()

For complex observations, you can use dictionary-based observations by:

1. Setting up dictionary observation spaces in your task
2. Using the `ComplexObsRLGPUEnv` wrapper provided by the framework
3. Configuring the observation specification in your training script

Sources: [isaacgymenvs/utils/rlgames_utils.py:326-342](), [isaacgymenvs/utils/rlgames_utils.py:379-386]()

## Domain Randomization

Domain randomization is a key technique for developing robust policies that can transfer to the real world. IsaacGymEnvs provides tools for implementing both manual and automatic domain randomization.

### Implementing Domain Randomization

To add domain randomization to your custom task:

1. Create domain randomization configuration in your task config
2. Implement the `apply_randomizations` method from `VecTask`
3. Configure which physical properties to randomize

```python
# Example domain randomization parameters
dr_params = {
    "frequency": 10,  # How often to randomize
    "observations": {
        "range": [0, 0.2],
        "operation": "additive",
        "distribution": "gaussian"
    },
    "sim_params": {
        "gravity": {
            "range": [0.95, 1.05],
            "operation": "scaling",
            "distribution": "uniform"
        }
    },
    "actor_params": {
        "robot": {
            "dof_properties": {
                "damping": {
                    "range": [0.8, 1.2],
                    "operation": "scaling",
                    "distribution": "uniform"
                }
            }
        }
    }
}
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-829](), [isaacgymenvs/utils/dr_utils.py:30-227]()

## Putting It All Together

To create a fully functional custom environment with training:

1. Create your custom task class inheriting from `VecTask`
2. Register your task in `isaacgymenvs/tasks/__init__.py`
3. Create custom training configuration files
4. Run the training using the standard training script

```bash
python isaacgymenvs/train.py task=YourTask
```

### Extension Example Workflow

```mermaid
flowchart TD
    A["1. Extend VecTask Class"] --> B["2. Register Task in\n__init__.py"]
    B --> C["3. Create Training Config\n.yaml file"]
    C --> D["4. Run Training with\ntrain.py"]
    
    subgraph "Task Implementation"
        A1["Implement __init__()"]
        A2["Implement create_sim()"]
        A3["Implement pre_physics_step()"]
        A4["Implement post_physics_step()"]
        A5["Implement compute_reward()"]
        A6["Implement reset_idx()"]
        
        A --> A1
        A --> A2
        A --> A3
        A --> A4
        A --> A5
        A --> A6
    end
    
    subgraph "Config Customization"
        C1["Environment Parameters"]
        C2["PPO/SAC Parameters"]
        C3["Network Architecture"]
        C4["Domain Randomization"]
        
        C --> C1
        C --> C2
        C --> C3
        C --> C4
    end
```

Sources: [isaacgymenvs/train.py:123-146](), [isaacgymenvs/tasks/__init__.py:88-114]()

## Best Practices

When extending the framework, consider these best practices:

1. **Start with a similar existing task** as a reference implementation
2. **Maintain vectorization** for efficiency - avoid Python loops in core functions
3. **Use torch operations** for calculations to maintain GPU acceleration
4. **Handle resets properly** by implementing `reset_idx` correctly
5. **Design a meaningful reward function** that guides learning effectively
6. **Add domain randomization** to make policies robust for sim-to-real transfer
7. **Create a clear observation space** that provides necessary information for the task

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408](), [isaacgymenvs/tasks/quadcopter.py:359-418]()

By following this guide, you can extend the IsaacGymEnvs framework with custom environments and training configurations, leveraging the GPU-accelerated physics simulation to develop effective reinforcement learning policies for robotics tasks.

---

# Page: Creating Custom Tasks

# Creating Custom Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isaacgymenvs/tasks/__init__.py](isaacgymenvs/tasks/__init__.py)
- [isaacgymenvs/tasks/allegro_hand.py](isaacgymenvs/tasks/allegro_hand.py)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/tasks/quadcopter.py](isaacgymenvs/tasks/quadcopter.py)
- [isaacgymenvs/tasks/shadow_hand.py](isaacgymenvs/tasks/shadow_hand.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)

</details>



This guide provides detailed instructions for developing new simulation environments (tasks) in the IsaacGymEnvs framework. You'll learn how to create custom tasks by extending the `VecTask` base class and implementing the necessary methods to define your own reinforcement learning environments.

For information about training with existing tasks, see [Basic Usage](#2.2), and for detailed information about the VecTask class structure, see [VecTask Class](#3.2).

## Task Class Hierarchy

In IsaacGymEnvs, all environment tasks follow a specific inheritance pattern. Understanding this hierarchy is essential for creating custom tasks.

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +allocate_buffers()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +apply_randomizations(dr_params)
    }
    
    class CustomTask {
        +__init__(cfg, ...)
        +create_sim()
        +_create_ground_plane()
        +_create_envs(num_envs, spacing, num_per_row)
        +compute_reward()
        +compute_observations()
        +reset_idx(env_ids)
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    Env <|-- VecTask
    VecTask <|-- CustomTask
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:67-205](), [isaacgymenvs/tasks/base/vec_task.py:207-840]()

## Required Methods for Custom Tasks

When creating a custom task, you must implement several key methods to define your environment's behavior:

| Method | Purpose | Required? |
|--------|---------|-----------|
| `__init__` | Initialize environment parameters | Yes |
| `create_sim` | Create simulation and configure physics parameters | Yes |
| `_create_ground_plane` | Add ground plane to simulation | Usually |
| `_create_envs` | Create environment instances and actors | Yes |
| `compute_reward` | Calculate rewards based on state | Yes |
| `compute_observations` | Prepare observation tensors | Yes |
| `pre_physics_step` | Process actions before physics simulation | Yes |
| `post_physics_step` | Process results after physics simulation | Yes |
| `reset_idx` | Reset specific environments | Yes |

Sources: [isaacgymenvs/tasks/base/vec_task.py:348-358](), [isaacgymenvs/tasks/allegro_hand.py:384-405](), [isaacgymenvs/tasks/shadow_hand.py:415-435]()

## Task Creation Process Flow

The following diagram illustrates the lifecycle of a task and how the various methods interact:

```mermaid
flowchart TD
    A["Initialize Task"] --> B["create_sim()"]
    B --> C["_create_ground_plane()"]
    B --> D["_create_envs()"]
    D --> E["allocate_buffers()"]
    
    F["Training Loop"] --> G["step(actions)"]
    G --> H["pre_physics_step(actions)"]
    H --> I["Physics Simulation"]
    I --> J["post_physics_step()"]
    J --> K["compute_observations()"]
    J --> L["compute_reward()"]
    
    M["Reset Environments"] --> N["reset_idx(env_ids)"]
    N --> O["Reset Actor States"]
    N --> P["Reset Buffers"]
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408](), [isaacgymenvs/tasks/allegro_hand.py:586-624](), [isaacgymenvs/tasks/shadow_hand.py:604-619]()

## Step-by-Step Guide to Creating a Custom Task

### 1. Create a New Task Class

Start by creating a new Python file in the `isaacgymenvs/tasks/` directory. Your class should inherit from `VecTask`:

```python
from isaacgymenvs.tasks.base.vec_task import VecTask

class MyCustomTask(VecTask):
    def __init__(self, cfg, rl_device, sim_device, graphics_device_id, headless, virtual_screen_capture, force_render):
        self.cfg = cfg
        
        # Parse task-specific configuration
        self.max_episode_length = self.cfg["env"]["maxEpisodeLength"]
        # ... other configuration parameters
        
        # Set observation and action dimensions
        self.cfg["env"]["numObservations"] = num_obs
        self.cfg["env"]["numActions"] = num_actions
        
        # Initialize parent class
        super().__init__(config=self.cfg, rl_device=rl_device, sim_device=sim_device, 
                         graphics_device_id=graphics_device_id, headless=headless, 
                         virtual_screen_capture=virtual_screen_capture, force_render=force_render)
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:43-128](), [isaacgymenvs/tasks/shadow_hand.py:42-135](), [isaacgymenvs/tasks/quadcopter.py:42-109]()

### 2. Implement `create_sim()` Method

This method sets up the physics simulation and creates all environment assets:

```python
def create_sim(self):
    # Set simulation parameters
    self.sim_params.up_axis = gymapi.UP_AXIS_Z
    self.sim_params.gravity = gymapi.Vec3(0.0, 0.0, -9.8)
    
    # Create the simulation
    self.sim = super().create_sim(self.device_id, self.graphics_device_id, 
                                  self.physics_engine, self.sim_params)
    
    # Create assets and environments
    self._create_ground_plane()
    self._create_envs(self.num_envs, self.cfg["env"]["envSpacing"], 
                      int(np.sqrt(self.num_envs)))
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:198-204](), [isaacgymenvs/tasks/shadow_hand.py:203-212](), [isaacgymenvs/tasks/quadcopter.py:110-119]()

### 3. Create Ground Plane and Environmental Assets

Most tasks require a ground plane and need to load or create various assets:

```python
def _create_ground_plane(self):
    plane_params = gymapi.PlaneParams()
    plane_params.normal = gymapi.Vec3(0.0, 0.0, 1.0)
    self.gym.add_ground(self.sim, plane_params)

def _create_envs(self, num_envs, spacing, num_per_row):
    # Define environment bounds
    lower = gymapi.Vec3(-spacing, -spacing, 0.0)
    upper = gymapi.Vec3(spacing, spacing, spacing)
    
    # Load assets
    asset_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets')
    asset_file = "your_robot.urdf"  # or other file format
    
    # Configure asset options
    asset_options = gymapi.AssetOptions()
    asset_options.fix_base_link = True
    # ... other asset options
    
    # Load the asset
    asset = self.gym.load_asset(self.sim, asset_root, asset_file, asset_options)
    
    # Create environments and actors
    self.envs = []
    for i in range(num_envs):
        # Create environment
        env = self.gym.create_env(self.sim, lower, upper, num_per_row)
        
        # Create actor in environment
        actor_handle = self.gym.create_actor(env, asset, starting_pose, "actor_name", i, collision_group)
        
        # Set actor properties
        # ... (e.g., DOF properties, colors)
        
        self.envs.append(env)
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:206-366](), [isaacgymenvs/tasks/shadow_hand.py:215-413]()

### 4. Implement Tensor Management Methods

Set up the tensor buffers for observations, states, and other data:

```python
def allocate_buffers(self):
    # Call parent implementation
    super().allocate_buffers()
    
    # Allocate additional custom buffers if needed
    self.custom_buf = torch.zeros(
        (self.num_envs, custom_dim), device=self.device, dtype=torch.float)
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:301-325]()

### 5. Implement Physics Step Methods

These methods handle the pre-physics and post-physics processing:

```python
def pre_physics_step(self, actions):
    # Process resets
    reset_env_ids = self.reset_buf.nonzero(as_tuple=False).squeeze(-1)
    if len(reset_env_ids) > 0:
        self.reset_idx(reset_env_ids)
    
    # Process actions
    # Convert actions to control signals (e.g., torques, position targets)
    # Apply the control signals to the simulation
```

```python
def post_physics_step(self):
    # Update progress buffer
    self.progress_buf += 1
    
    # Refresh tensor data from simulation
    self.gym.refresh_actor_root_state_tensor(self.sim)
    self.gym.refresh_dof_state_tensor(self.sim)
    
    # Compute observations and rewards
    self.compute_observations()
    self.compute_reward()
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:586-652](), [isaacgymenvs/tasks/shadow_hand.py:622-676](), [isaacgymenvs/tasks/quadcopter.py:301-380]()

### 6. Implement Observation and Reward Computation

Define how observations are computed and how rewards are calculated:

```python
def compute_observations(self):
    # Extract state information
    # Process and normalize observations
    self.obs_buf[:, 0:3] = self.object_pos
    self.obs_buf[:, 3:7] = self.object_rot
    # ... other observations
    
    return self.obs_buf

def compute_reward(self):
    # Calculate rewards based on state
    # Set reset conditions
    # Update extras (e.g., success metrics)
    
    self.rew_buf[:] = position_reward + rotation_reward - action_penalty
    self.reset_buf[:] = goal_reset | timeout_reset
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:384-435](), [isaacgymenvs/tasks/allegro_hand.py:437-504](), [isaacgymenvs/tasks/shadow_hand.py:437-583]()

### 7. Implement Reset Method

The `reset_idx` method is crucial for resetting environments to initial states:

```python
def reset_idx(self, env_ids):
    # Reset actor states for specified environments
    # Reset DOF states
    # Reset object positions
    # Reset buffers
    
    # Apply randomization if desired
    
    # Reset progress and reset buffers
    self.progress_buf[env_ids] = 0
    self.reset_buf[env_ids] = 0
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:524-585](), [isaacgymenvs/tasks/shadow_hand.py:604-619]()

## Data Flow in Observation and Action Processing

The following diagram shows how data flows through the custom task:

```mermaid
flowchart LR
    A["Policy Network"] --> B["Actions"]
    B --> C["pre_physics_step()"]
    C --> D["Physics Simulation"]
    D --> E["post_physics_step()"]
    E --> F["compute_observations()"]
    E --> G["compute_reward()"]
    F --> H["Observations"]
    G --> I["Rewards"]
    H --> A
    I --> A
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408]()

## Domain Randomization (Optional)

To make your task more robust, you can implement domain randomization:

```python
def apply_randomizations(self, dr_params):
    # Call the parent implementation
    super().apply_randomizations(dr_params)
    
    # Apply task-specific randomizations
```

See the `apply_randomizations` method in `VecTask` for details on how to implement domain randomization for various environment properties.

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-839](), [isaacgymenvs/utils/dr_utils.py:35-228]()

## Registering Your Custom Task

To make your task available for training, add it to `isaacgymenvs/tasks/__init__.py`:

1. Import your task class at the top of the file:
```python
from .my_custom_task import MyCustomTask
```

2. Add it to the `isaacgym_task_map` dictionary:
```python
isaacgym_task_map = {
    # ... existing tasks
    "MyCustomTask": MyCustomTask,
}
```

Sources: [isaacgymenvs/tasks/__init__.py:29-113]()

## Configuration

Create a configuration file for your task in `isaacgymenvs/cfg/task/my_custom_task.yaml`. This file should define all the parameters needed by your task, such as:

- Environment parameters (number of environments, episode length, etc.)
- Physics parameters
- Observation and action space configurations 
- Reward scales and parameters
- Task-specific parameters

You can refer to existing task configuration files as examples.

## Testing Your Custom Task

Once your task is implemented and registered, you can run it with:

```bash
python train.py task=my_custom_task
```

Make sure to handle debugging cases such as visualization, reward calculation, and reset conditions to ensure your task functions as expected.

---

# Page: Customizing Training

# Customizing Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



This document provides technical guidance on how to customize the training process in IsaacGymEnvs. It covers modifying training configurations, integrating custom networks and algorithms, implementing training callbacks, and leveraging advanced features like multi-GPU training and population-based training. For information about creating custom environments, refer to [Creating Custom Tasks](#7.1).

## Training Pipeline Overview

The IsaacGymEnvs framework uses RL Games as its primary reinforcement learning library, with Hydra for configuration management. Understanding how these components interact is essential for customizing the training process.

```mermaid
flowchart TD
    A["train.py"] --> B["launch_rlg_hydra()"]
    B --> C["Configuration Loading"]
    B --> D["Environment Creation"]
    B --> E["RL Algorithm Setup"]
    B --> F["Training Loop"]
    
    C --> C1["Hydra Config Loading"]
    C --> C2["YAML Processing"]
    C --> C3["preprocess_train_config()"]
    
    D --> D1["isaacgymenvs.make()"]
    D --> D2["VecTask Registration"]
    
    E --> E1["build_runner()"]
    E --> E2["Register Algorithms"]
    E --> E3["Register Network Builders"]
    
    F --> F1["runner.run()"]
    F --> F2["Training/Testing"]
    F --> F3["Checkpoint Management"]
```

Sources: [isaacgymenvs/train.py:71-219]()

The primary entry point for training is `train.py`, which uses Hydra to manage configuration, creates environments through `isaacgymenvs.make()`, and initializes RL Games components for training. The core of the training customization happens through configuration files and optional code modifications.

## Configuration-Based Customization

The most straightforward way to customize training is through the YAML configuration files. IsaacGymEnvs uses a hierarchical configuration system with Hydra.

### Configuration Structure

```mermaid
graph TD
    A["config.yaml"] --> B["task/*.yaml"]
    A --> C["train/*.yaml"]
    A --> D["pbt/*.yaml"]
    
    B --> B1["Task-specific Configs<br>Environment Parameters<br>Observation/Action Spaces"]
    
    C --> C1["Training Configs<br>Algorithm Hyperparameters<br>Network Architecture<br>Reward Scaling"]
    
    D --> D1["Population-Based Training<br>Evolution Parameters"]
    
    E["Command Line Overrides"] --> F["Final Runtime Config"]
    B1 --> F
    C1 --> F
    D1 --> F
```

Sources: [isaacgymenvs/cfg/config.yaml:1-73]()

### Key Configuration Areas

1. **Algorithm Parameters**: PPO, SAC, or other algorithm-specific settings
2. **Network Architecture**: MLP, LSTM, or custom network configurations
3. **Training Schedule**: Learning rates, batch sizes, update frequencies
4. **Reward Scaling**: Adjusting reward scales and weights
5. **Normalization**: Observation and action normalization parameters

### Example: Customizing Network Architecture

To modify the policy network architecture, edit the corresponding `train/*.yaml` file:

```yaml
network:
  name: mlp  # Options: mlp, lstm, or custom
  mlp:
    units: [512, 256, 128]  # Hidden layer sizes
    activation: elu  # Activation function
    initializer: default
    model_size_multiplier: 1  # Scales the network size
```

Sources: [isaacgymenvs/train.py:58-66]()

## Integrating Custom Algorithms and Networks

IsaacGymEnvs allows registration of custom algorithms and network architectures through RL Games integration.

### Custom Algorithm Registration

```mermaid
flowchart TD
    A["build_runner()"] --> B["Create Runner Instance"]
    B --> C["Register Custom Components"]
    C --> C1["Register Algorithms<br>runner.algo_factory.register_builder()"]
    C --> C2["Register Players<br>runner.player_factory.register_builder()"]
    C --> C3["Register Models<br>model_builder.register_model()"]
    C --> C4["Register Networks<br>model_builder.register_network()"]
    
    D["runner.run()"] --> E["Use Registered Components"]
    
    subgraph "Custom Components"
        F1["Custom Algorithm Class"]
        F2["Custom Network Builder"]
        F3["Custom Model"]
        F4["Custom Player"]
    end
    
    F1 --> C1
    F2 --> C4
    F3 --> C3
    F4 --> C2
```

Sources: [isaacgymenvs/train.py:186-193]()

To register a custom algorithm:

1. Create a custom algorithm class that follows RL Games' interface
2. Register it with the runner's algorithm factory
3. Update your configuration to use the custom algorithm

Example from the AMP (Adversarial Motion Priors) implementation:

```python
# Register custom AMP components
runner.algo_factory.register_builder('amp_continuous', lambda **kwargs : amp_continuous.AMPAgent(**kwargs))
runner.player_factory.register_builder('amp_continuous', lambda **kwargs : amp_players.AMPPlayerContinuous(**kwargs))
model_builder.register_model('continuous_amp', lambda network, **kwargs : amp_models.ModelAMPContinuous(network))
model_builder.register_network('amp', lambda **kwargs : amp_network_builder.AMPBuilder())
```

## Training Callbacks and Monitoring

IsaacGymEnvs provides an observer system for monitoring training performance and implementing custom callbacks.

### Observer System Architecture

```mermaid
classDiagram
    class AlgoObserver {
        +before_init()
        +after_init()
        +process_infos()
        +after_steps()
        +after_clear_stats()
        +after_print_stats()
    }
    
    class RLGPUAlgoObserver {
        -algo
        -writer
        -ep_infos
        -direct_info
        -episode_cumulative
        -episode_cumulative_avg
        +after_init()
        +process_infos()
        +after_print_stats()
    }
    
    class MultiObserver {
        -observers
        +_call_multi()
        +before_init()
        +after_init()
        +process_infos()
        +after_steps()
        +after_clear_stats()
        +after_print_stats()
    }
    
    class WandbAlgoObserver {
        +wandb integration
    }
    
    class PbtAlgoObserver {
        +population-based training
    }
    
    AlgoObserver <|-- RLGPUAlgoObserver
    AlgoObserver <|-- MultiObserver
    AlgoObserver <|-- WandbAlgoObserver
    AlgoObserver <|-- PbtAlgoObserver
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:130-209](), [isaacgymenvs/utils/rlgames_utils.py:212-239]()

To create a custom observer:

1. Inherit from `AlgoObserver` or `RLGPUAlgoObserver`
2. Override the necessary methods (e.g., `after_init`, `process_infos`, `after_print_stats`)
3. Add your observer to the list of observers in `train.py`

Example:

```python
# Create custom observers
observers = [RLGPUAlgoObserver()]

# Add optional observers
if cfg.wandb_activate:
    wandb_observer = WandbAlgoObserver(cfg)
    observers.append(wandb_observer)

# Create meta-observer
runner = build_runner(MultiObserver(observers))
```

## Advanced Training Customization

### Multi-GPU Training

IsaacGymEnvs supports multi-GPU training for faster policy learning on large-scale tasks.

```mermaid
flowchart TD
    A["Command: python train.py multi_gpu=True"] --> B["multi_gpu_get_rank()"]
    B --> C{"Is multi_gpu enabled?"}
    C -->|Yes| D["Get LOCAL_RANK<br>from Environment"]
    C -->|No| E["Return 0"]
    
    D --> F["Configure Device<br>cuda:{local_rank}"]
    F --> G["Set Task Rank<br>and RL Device"]
    
    G --> H["global_rank (RANK)<br>world_size (WORLD_SIZE)"]
    H --> I["Train with<br>Distributed Setup"]
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:44-50](), [isaacgymenvs/utils/rlgames_utils.py:90-107]()

To enable multi-GPU training:

1. Run with `multi_gpu=True` command line flag
2. Use a distributed launcher like `torchrun` or `mpirun`
3. The framework automatically handles device assignment and synchronization

### Population-Based Training (PBT)

PBT is an advanced training technique that evolves hyperparameters during training by maintaining a population of policies.

```mermaid
flowchart TD
    A["Config: pbt.enabled=True"] --> B["initial_pbt_check()"]
    B --> C["Create PbtAlgoObserver"]
    C --> D["Add to Observers List"]
    
    E["Training Loop"] --> F["Periodically Evaluate<br>and Update Policies"]
    F --> G["Replace Worst Performers<br>with Mutations of Best"]
    G --> H["Continue Training<br>with New Hyperparameters"]
```

Sources: [isaacgymenvs/train.py:88-89](), [isaacgymenvs/train.py:174-176]()

To use PBT:

1. Configure `pbt.enabled=True` in your configuration
2. Set appropriate PBT hyperparameters in `pbt/*.yaml`
3. The framework handles policy evaluation, selection, and mutation

### Checkpoint Management

IsaacGymEnvs provides comprehensive checkpoint handling for saving and loading training progress.

```mermaid
flowchart TD
    A["Command Line<br>checkpoint=path/to/ckpt"] --> B["Load Checkpoint Path"]
    B --> C["Convert to Absolute Path"]
    
    D["Training/Testing"] --> E{"Test Mode?"}
    E -->|Yes| F["Load Checkpoint<br>Run in Inference Mode"]
    E -->|No| G["Create Experiment Dir<br>Save Config"]
    G --> H["Periodic Checkpoint<br>Saving During Training"]
    
    I["runner.run()"] --> J["Pass Checkpoint<br>and Mode Parameters"]
```

Sources: [isaacgymenvs/train.py:106-108](), [isaacgymenvs/train.py:202-214]()

To manage checkpoints:

1. Save checkpoints: Happens automatically during training
2. Load checkpoints: Use `checkpoint=path/to/checkpoint` command line parameter
3. Test with checkpoints: Add `test=True` flag to evaluate in inference mode

## Environment Integration

Your training customizations often need to interact with the environment. IsaacGymEnvs provides a standardized interface through the `VecTask` class.

```mermaid
classDiagram
    class VecTask {
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +get_observations()
        +get_env_info()
        +set_train_info()
    }
    
    class RLGPUEnv {
        -env
        +step(actions)
        +reset()
        +reset_done()
        +get_number_of_agents()
        +get_env_info()
        +set_train_info()
    }
    
    class ComplexObsRLGPUEnv {
        -env
        -obs_spec
        +_generate_obs()
        +step(actions)
        +reset()
        +get_number_of_agents()
        +get_env_info()
        +gen_obs_dict()
        +gen_obs_space()
    }
    
    VecTask <-- RLGPUEnv : wraps
    VecTask <-- ComplexObsRLGPUEnv : wraps
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:242-296](), [isaacgymenvs/utils/rlgames_utils.py:298-422]()

The `RLGPUEnv` and `ComplexObsRLGPUEnv` classes serve as adapters between IsaacGymEnvs tasks and RL Games, handling observation transformations and information passing. The `ComplexObsRLGPUEnv` specifically handles dictionary observations for more complex environments.

## Training Customization Examples

### 1. Modifying Learning Rate Schedule

```yaml
# In your training config YAML
params:
  config:
    learning_rate: 3.0e-4
    schedule_type: adaptive  # Options: none, linear, adaptive
    lr_schedule_steps: 10000
    min_learning_rate: 1e-6
```

### 2. Using LSTM Network Instead of MLP

```yaml
# In your training config YAML
network:
  name: lstm
  mlp:
    units: [512, 256]
    activation: elu
  rnn:
    name: lstm
    units: 256
    layers: 1
    before_mlp: False  # LSTM after MLP layers
```

### 3. Enabling Multi-GPU Training with Custom Batch Size

```bash
# Command line
python train.py task=Humanoid multi_gpu=True ++train.params.config.batch_size=65536
```

### 4. Creating a Custom Task with Custom Rewards

To customize rewards and observations while keeping the standard training pipeline:

1. Create a custom task inheriting from `VecTask`
2. Implement custom reward computation in the `compute_reward()` method
3. Use the standard training configuration with your custom task

## Performance Optimization Tips

1. **Batch Size Tuning**: Larger batch sizes often lead to more stable training but require more memory. Find the sweet spot for your hardware.

2. **Learning Rate Adjustment**: Start with the default learning rate and adjust based on training curves. Generally, more complex tasks benefit from lower learning rates.

3. **Number of Environments**: More parallel environments improve exploration but increase memory usage. Scale based on your GPU memory.

4. **Network Size**: Larger networks can express more complex policies but train slower. Start with a smaller network and scale up if needed.

5. **Observation Normalization**: Enable observation normalization for tasks with widely varying observation scales.

```yaml
# In your training config YAML
params:
  config:
    normalize_input: True
    normalize_value: True
    use_mini_sequence: True  # For better mini-batch composition
```

## Conclusion

Customizing training in IsaacGymEnvs offers powerful flexibility through configuration-based changes and code extensions. Most common customizations can be accomplished through YAML configuration files, while more advanced use cases might require integration of custom algorithm components through the RL Games API.

For very specific needs, the training pipeline can be extended by inheriting from base classes and registering custom components. The observer system provides a clean way to add monitoring and callbacks without modifying the core training loop.