<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacGymEnvs · page 2 Getting Started · fetched 2026-11-13 -->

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

