# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This document provides a comprehensive overview of the Bi-DexHands framework, a bimanual dexterous manipulation platform built on Isaac Gym for reinforcement learning research. The framework enables high-performance training of RL agents across diverse bimanual manipulation tasks with support for multiple algorithm paradigms including single-agent, multi-agent, multi-task, and meta-learning approaches.

For specific training procedures and algorithm configurations, see [Training System](#3). For detailed task environment specifications, see [Task Environments](#4). For algorithm implementations and usage, see [RL Algorithms](#5).

## Framework Architecture

The Bi-DexHands framework follows a layered architecture design that separates concerns across user interfaces, training orchestration, algorithm implementations, environment simulation, and observation processing.

### System Component Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface<br/>train.py / train_rlgames.py"]
        PyAPI["Python API<br/>bidexhands.make()"]
    end
    
    subgraph "Training Orchestration"
        TrainPy["train.py<br/>Main Training Entry Point"]
        TrainRLG["train_rlgames.py<br/>RL-Games Integration"]
        ConfigSystem["Config System<br/>YAML + Python configs"]
    end
    
    subgraph "Algorithm Layer"
        SARL["Single-Agent RL<br/>process_sarl()"]
        MARL["Multi-Agent RL<br/>process_marl()"]
        MTRL["Multi-Task RL<br/>process_mtrl()"]
        MetaRL["Meta RL<br/>process_metarl()"]
        OfflineRL["Offline RL<br/>process_offrl()"]
        RLGames["rl_games Integration<br/>Runner class"]
    end
    
    subgraph "Environment Layer"
        TaskRegistry["Task Registry<br/>parse_task()"]
        EnvFactory["Environment Factory<br/>MultiVecTaskPython"]
        BaseTask["BaseTask<br/>Abstract Base Class"]
    end
    
    subgraph "Simulation Foundation"
        IsaacGym["Isaac Gym<br/>Physics Simulation"]
        GPU["GPU Acceleration<br/>CUDA Tensors"]
    end
    
    CLI --> TrainPy
    CLI --> TrainRLG
    PyAPI --> EnvFactory
    
    TrainPy --> ConfigSystem
    TrainRLG --> ConfigSystem
    ConfigSystem --> SARL
    ConfigSystem --> MARL
    ConfigSystem --> MTRL
    ConfigSystem --> MetaRL
    ConfigSystem --> OfflineRL
    ConfigSystem --> RLGames
    
    SARL --> TaskRegistry
    MARL --> TaskRegistry
    MTRL --> TaskRegistry
    MetaRL --> TaskRegistry
    OfflineRL --> TaskRegistry
    RLGames --> TaskRegistry
    
    TaskRegistry --> EnvFactory
    EnvFactory --> BaseTask
    BaseTask --> IsaacGym
    IsaacGym --> GPU
```

Sources: [README.md:1-540](), [bidexhands/train_rlgames.py:1-73]()

### Environment and Task Hierarchy

```mermaid
graph TB
    subgraph "Base Environment Architecture"
        BaseTask["BaseTask<br/>Abstract Environment Class"]
        MultiVec["MultiVecTaskPython<br/>Multi-Agent Wrapper"]
        VecTask["VecTask<br/>Vectorized Environment"]
    end
    
    subgraph "Task Categories"
        ObjectManip["Object Manipulation<br/>ShadowHandOver, ShadowHandBottleCap"]
        SpatialCoord["Spatial Coordination<br/>ShadowHandCatchUnderarm, ShadowHandLiftUnderarm"]
        EnvInteraction["Environmental Interaction<br/>ShadowHandDoorOpenInward, ShadowHandDoorOpenOutward"]
        PrecisionTasks["Precision Tasks<br/>ShadowHandGraspAndPlace, ShadowHandSwingCup"]
    end
    
    subgraph "Observation Modes"
        FullState["Full State Observations<br/>398+ dimensions"]
        PointCloud["Point Cloud Observations<br/>Visual + State"]
        CameraSystem["Camera System<br/>RGB/Depth Processing"]
    end
    
    subgraph "Multi-Task Extensions"
        MetaMT4["ShadowHandMetaMT4<br/>2000+ Objects"]
        PointCloudTasks["Point Cloud Variants<br/>PC suffix tasks"]
    end
    
    BaseTask --> MultiVec
    BaseTask --> VecTask
    MultiVec --> ObjectManip
    MultiVec --> SpatialCoord
    MultiVec --> EnvInteraction
    MultiVec --> PrecisionTasks
    
    ObjectManip --> MetaMT4
    SpatialCoord --> MetaMT4
    EnvInteraction --> MetaMT4
    PrecisionTasks --> MetaMT4
    
    BaseTask --> FullState
    BaseTask --> PointCloud
    PointCloud --> CameraSystem
    ObjectManip --> PointCloudTasks
    SpatialCoord --> PointCloudTasks
```

Sources: [README.md:104-126](), [README.md:184-233]()

## Core Framework Components

### Training Entry Points

The framework provides two primary training entry points:

- **`train.py`**: Main training script supporting all algorithm categories including single-agent RL, multi-agent RL, multi-task RL, meta-RL, and offline RL
- **`train_rlgames.py`**: Integration with the rl_games library for PPO and PPO-LSTM algorithms

Both entry points use the same configuration system and task parsing infrastructure but route to different algorithm implementations.

Sources: [README.md:133-144](), [bidexhands/train_rlgames.py:32-73]()

### Algorithm Categories

The framework supports five distinct algorithm paradigms:

1. **Single-Agent RL**: PPO, TRPO, TD3, SAC, DDPG algorithms treating the bimanual system as a single agent
2. **Multi-Agent RL**: HAPPO, HATRPO, MAPPO, IPPO, MADDPG algorithms with heterogeneous agent cooperation
3. **Multi-Task RL**: MTPPO, MTTRPO, MTSAC algorithms for learning across multiple task variations
4. **Meta-RL**: ProMP algorithm for rapid adaptation to new tasks
5. **Offline RL**: Training from pre-collected datasets with expert, medium, and random data

Sources: [README.md:146-179]()

### Environment System

The environment system is built on Isaac Gym for high-performance physics simulation with GPU acceleration. Key characteristics include:

- **Multi-vectorized environments**: Support for thousands of parallel environments (40,000+ FPS on RTX 3090)
- **Heterogeneous agents**: Each hand, finger, and joint can be treated as a separate agent with different observation and action spaces
- **Flexible observation modes**: Full state observations (398+ dimensions) or point cloud observations with visual input
- **Task generalization**: Over 2,000 objects from YCB and SAPIEN datasets for meta-learning

Sources: [README.md:19-25](), [README.md:184-233]()

## Python API Interface

The framework provides a gym-like Python API for programmatic environment control:

```python
import bidexhands as bi
env = bi.make(env_name, algo)
obs = env.reset()
obs, reward, done, info = env.step(action)
```

The `MultiVecTaskPython` class provides the core multi-agent wrapper functionality, handling observation distribution across agents and action aggregation.

Sources: [README.md:315-332](), [README.md:184-233]()

## Performance and Scalability

The framework leverages Isaac Gym's GPU-accelerated physics simulation to achieve exceptional performance:

- **High throughput**: 40,000+ FPS with 2,048 parallel environments on a single RTX 3090 GPU
- **Memory efficiency**: All operations performed on GPU using CUDA tensors to eliminate CPU-GPU data transfers
- **Scalable training**: Support for distributed training across multiple GPUs

Sources: [README.md:21](), [README.md:234-237]()

## Visual Observation System

The framework supports both traditional state-based observations and visual observations through point cloud processing:

- **Depth cameras**: Configurable camera poses and pixel density for point cloud generation
- **Multi-view fusion**: Support for multiple camera angles for comprehensive scene understanding
- **Real-time processing**: GPU-accelerated point cloud generation and processing

Sources: [README.md:25](), [README.md:15]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This document provides installation instructions, basic usage examples, and a quick start guide for running your first training session with the Bi-DexHands framework. It covers the essential steps to get up and running with bimanual dexterous manipulation tasks using reinforcement learning.

For detailed information about specific training algorithms, see [RL Algorithms](#5). For comprehensive task documentation, see [Task Environments](#4). For advanced customization and extension, see [Customization and Extension](#6).

## Installation Process

The Bi-DexHands framework requires Isaac Gym as its foundation and supports Ubuntu 18.04/20.04 with Python 3.7/3.8. The installation process follows a specific sequence of dependencies.

### Prerequisites

| Component | Version | Notes |
|-----------|---------|-------|
| Ubuntu | 18.04/20.04 | Required for Isaac Gym compatibility |
| Python | 3.7/3.8 | Managed through Anaconda |
| NVIDIA Driver | 470.74+ | Minimum version for Isaac Gym support |
| Isaac Gym | Preview Release 3/4 | Core physics simulation engine |

### Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"]
    CheckOS["Check Ubuntu 18.04/20.04<br/>Python 3.7/3.8"]
    InstallAnaconda["Install Anaconda<br/>Create virtual environment"]
    InstallDriver["Install NVIDIA Driver 470.74+"]
    DownloadIsaac["Download Isaac Gym<br/>Preview Release 3/4"]
    TestIsaac["Test Isaac Gym<br/>python/examples/joint_monkey.py"]
    InstallBiDex["Install Bi-DexHands<br/>pip install -e ."]
    Complete["Installation Complete"]
    
    Start --> CheckOS
    CheckOS --> InstallAnaconda
    InstallAnaconda --> InstallDriver
    InstallDriver --> DownloadIsaac
    DownloadIsaac --> TestIsaac
    TestIsaac --> InstallBiDex
    InstallBiDex --> Complete
    
    TestIsaac -.->|"Troubleshooting"| TroubleshootIsaac["Follow Isaac Gym<br/>troubleshooting guide"]
    TroubleshootIsaac -.-> TestIsaac
```

**Sources:** [README.md:63-94]()

### Installation Commands

1. **Verify Isaac Gym installation:**
```bash
# Test Isaac Gym with example
python python/examples/joint_monkey.py
```

2. **Install Bi-DexHands from source:**
```bash
pip install -e .
```

**Sources:** [README.md:89-94]()

## Core Usage Patterns

The framework provides three primary entry points for different use cases, each with specific code entities and workflows.

### Training Entry Points

```mermaid
flowchart TD
    UserInput["User Input"]
    
    subgraph "Entry Points"
        TrainPy["train.py<br/>--task --algo"]
        TrainRLG["train_rlgames.py<br/>--task --algo"]
        PythonAPI["bidexhands.make()<br/>Python API"]
    end
    
    subgraph "Algorithm Processing"
        ProcessSARL["process_sarl()<br/>PPO, TRPO, TD3, SAC, DDPG"]
        ProcessMARL["process_marl()<br/>HAPPO, HATRPO, MAPPO, IPPO, MADDPG"]
        ProcessMTRL["process_mtrl()<br/>MTPPO, MTTRPO, MTSAC"]
        ProcessMeta["process_metarl()<br/>ProMP"]
        RLGamesRunner["rl_games.Runner<br/>PPO, PPO_LSTM"]
    end
    
    subgraph "Environment Creation"
        ParseTask["parse_task()<br/>Task Resolution"]
        CreateEnv["MultiVecTaskPython<br/>Environment Factory"]
        TaskEnv["Task Environment<br/>ShadowHandOver, etc."]
    end
    
    UserInput --> TrainPy
    UserInput --> TrainRLG
    UserInput --> PythonAPI
    
    TrainPy --> ProcessSARL
    TrainPy --> ProcessMARL
    TrainPy --> ProcessMTRL
    TrainPy --> ProcessMeta
    TrainRLG --> RLGamesRunner
    
    ProcessSARL --> ParseTask
    ProcessMARL --> ParseTask
    ProcessMTRL --> ParseTask
    ProcessMeta --> ParseTask
    RLGamesRunner --> ParseTask
    PythonAPI --> ParseTask
    
    ParseTask --> CreateEnv
    CreateEnv --> TaskEnv
```

**Sources:** [README.md:132-180](), [train_rlgames.py:32-72]()

### Command Line Interface Structure

| Component | Purpose | Example Values |
|-----------|---------|----------------|
| `--task` | Specifies environment | `ShadowHandOver`, `ShadowHandCatchUnderarm` |
| `--algo` | Selects algorithm | `ppo`, `happo`, `mappo`, `ppo_lstm` |
| `--test` | Enables inference mode | Boolean flag |
| `--model_dir` | Path to trained model | `logs/shadow_hand_over/ppo/model_5000.pt` |

**Sources:** [README.md:135-301]()

## Quick Start Training

### Single-Agent Training

Train a PPO policy on the ShadowHandOver task:

```bash
python train.py --task=ShadowHandOver --algo=ppo
```

### Multi-Agent Training

Train a HAPPO policy for coordinated bimanual control:

```bash
python train.py --task=ShadowHandOver --algo=happo
```

### Alternative Training with rl_games

Use the rl_games integration for PPO training:

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo
```

For LSTM-based PPO:

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo_lstm
```

**Sources:** [README.md:132-145](), [train_rlgames.py:38-44]()

### Training Output Structure

```mermaid
flowchart TD
    Training["Training Process"]
    
    subgraph "Output Structure"
        LogDir["logs/{Task_Name}/{Algorithm_Name}/"]
        ModelFiles["model_*.pt<br/>Trained weights"]
        TensorBoard["Tensorboard logs<br/>Training metrics"]
        ConfigFiles["Configuration files<br/>Hyperparameters"]
    end
    
    subgraph "Model Organization"
        SARL["Single-Agent RL<br/>model_5000.pt"]
        MARL["Multi-Agent RL<br/>models_seed0/"]
        AgentFiles["agent_0.pt<br/>agent_1.pt"]
    end
    
    Training --> LogDir
    LogDir --> ModelFiles
    LogDir --> TensorBoard
    LogDir --> ConfigFiles
    
    ModelFiles --> SARL
    ModelFiles --> MARL
    MARL --> AgentFiles
```

**Sources:** [README.md:287-301]()

## Testing and Inference

### Single-Agent Model Testing

Load a trained PPO model for inference:

```bash
python train.py --task=ShadowHandOver --algo=ppo \
  --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt \
  --test
```

### Multi-Agent Model Testing

Load trained HAPPO models for coordinated inference:

```bash
python train.py --task=ShadowHandOver --algo=happo \
  --model_dir=logs/shadow_hand_over/happo/models_seed0 \
  --test
```

**Sources:** [README.md:285-301]()

### Testing Workflow

```mermaid
flowchart TD
    TestFlag["--test flag"]
    ModelDir["--model_dir specification"]
    
    subgraph "Model Loading"
        LoadSARL["Load Single Model<br/>model_5000.pt"]
        LoadMARL["Load Multi-Agent Models<br/>models_seed0/ directory"]
    end
    
    subgraph "Inference Process"
        NoTraining["Training disabled"]
        ObservationLoop["Observation → Action loop"]
        PerformanceEval["Performance evaluation"]
    end
    
    TestFlag --> ModelDir
    ModelDir --> LoadSARL
    ModelDir --> LoadMARL
    
    LoadSARL --> NoTraining
    LoadMARL --> NoTraining
    NoTraining --> ObservationLoop
    ObservationLoop --> PerformanceEval
```

**Sources:** [README.md:285-301]()

## Python API Usage

### Basic Environment Creation

The `bidexhands.make()` function provides programmatic access to environments:

```python
import bidexhands as bi
import torch

env_name = 'ShadowHandOver'
algo = "ppo"
env = bi.make(env_name, algo)

obs = env.reset()
terminated = False

while not terminated:
    act = torch.tensor(env.action_space.sample()).repeat((env.num_envs, 1))
    obs, reward, done, info = env.step(act)
```

**Sources:** [README.md:315-332]()

### Environment Interface

| Method | Purpose | Returns |
|--------|---------|---------|
| `env.reset()` | Initialize environment | Initial observations |
| `env.step(actions)` | Execute actions | `obs, reward, done, info` |
| `env.action_space.sample()` | Random action sampling | Action tensor |
| `env.num_envs` | Number of parallel environments | Integer |

**Sources:** [README.md:324-331]()

## Performance Monitoring

### Tensorboard Integration

Training metrics are automatically logged for visualization:

```bash
# Generate CSV files from tensorboard logs
python ./utils/logger/tools.py --alg-name ppo --alg-type sarl \
  --env-num 2048 --env-step 8 --root-dir ./logs/shadow_hand_over --refresh

# Generate performance plots
python ./utils/logger/plotter.py --root-dir ./logs/shadow_hand_over \
  --shaded-std --legend-pattern "\\w+" \
  --output-path=./logs/shadow_hand_over/figure.png
```

**Sources:** [README.md:305-313]()

## Next Steps

After completing this quick start guide:

1. **Explore Tasks:** See [Task Environments](#4) for detailed task specifications and reward functions
2. **Algorithm Selection:** See [RL Algorithms](#5) for comprehensive algorithm documentation
3. **Visual Observations:** See [Visual Observations](#7) for point cloud and camera setup
4. **Customization:** See [Customization and Extension](#6) for creating custom environments and adding new hardware

**Sources:** [README.md:40-57]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train.py](bidexhands/train.py)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



## Purpose and Scope

The Training System is the core orchestration layer of the Bi-DexHands framework that manages the execution of reinforcement learning experiments. It provides unified entry points for running different types of RL algorithms, handles configuration management, environment setup, and coordinates the training loop execution across multiple algorithm categories.

For detailed information about specific algorithm implementations, see [RL Algorithms](#5). For Python API usage outside of the training scripts, see [Python API](#3.3). For configuration of specific task environments, see [Task Environments](#4).

## Training Entry Points

The training system provides two primary entry points that serve different use cases:

### Main Training Script (`train.py`)

The `train.py` script serves as the primary entry point for most training scenarios, supporting the full range of algorithm types implemented in the framework.

```mermaid
graph TD
    CLI["Command Line Interface<br/>--task --algo --test --model_dir"]
    TrainMain["train.py"]
    AlgoClassify["Algorithm Classification"]
    
    SARL["SARL_ALGOS<br/>['ppo', 'ddpg', 'sac', 'td3', 'trpo']"]
    MARL["MARL_ALGOS<br/>['mappo', 'happo', 'hatrpo', 'maddpg', 'ippo']"]
    MTRL["MTRL_ALGOS<br/>['mtppo', 'random']"]
    META["META_ALGOS<br/>['mamlppo']"]
    OFFRL["OFFRL_ALGOS<br/>['td3_bc', 'bcq', 'iql', 'ppo_collect']"]
    
    CLI --> TrainMain
    TrainMain --> AlgoClassify
    AlgoClassify --> SARL
    AlgoClassify --> MARL
    AlgoClassify --> MTRL
    AlgoClassify --> META
    AlgoClassify --> OFFRL
```

**Algorithm Classification and Routing**

The training system categorizes algorithms into five distinct types, each with specific processing requirements:

| Algorithm Type | Task Type | Processor Function | Supported Algorithms |
|----------------|-----------|-------------------|---------------------|
| Single-Agent RL | Default | `process_sarl` | PPO, DDPG, SAC, TD3, TRPO |
| Multi-Agent RL | "MultiAgent" | `process_MultiAgentRL` | MAPPO, HAPPO, HATRPO, MADDPG, IPPO |
| Multi-Task RL | "MultiTask" | `process_mtrl` | MTPPO, Random |
| Meta RL | "Meta" | `process_metarl` | MAMLPPO |
| Offline RL | Default | `process_offrl` | TD3_BC, BCQ, IQL, PPO_Collect |

Sources: [bidexhands/train.py:20-24](), [bidexhands/train.py:26-61]()

### RL-Games Integration (`train_rlgames.py`)

The `train_rlgames.py` script provides integration with the external rl-games library, supporting a subset of algorithms with optimized implementations.

```mermaid
graph TD
    CLI["Command Line Interface<br/>--task --algo"]
    TrainRLG["train_rlgames.py"]
    ConfigSelect["Configuration Selection"]
    
    PPO["PPO<br/>cfg/ppo/ppo_continuous.yaml"]
    PPOLSTM["PPO_LSTM<br/>cfg/ppo/ppo_continuous_lstm.yaml"]
    
    Runner["rl_games.torch_runner.Runner"]
    AlgoObserver["IsaacAlgoObserver"]
    
    CLI --> TrainRLG
    TrainRLG --> ConfigSelect
    ConfigSelect --> PPO
    ConfigSelect --> PPOLSTM
    PPO --> Runner
    PPOLSTM --> Runner
    Runner --> AlgoObserver
```

**Supported RL-Games Algorithms**

The rl-games integration currently supports:
- `ppo`: Standard PPO with continuous action spaces
- `ppo_lstm`: PPO with LSTM memory for recurrent policies

Sources: [bidexhands/train_rlgames.py:38-44](), [bidexhands/train_rlgames.py:57-72]()

## Configuration and Environment Setup

The training system follows a consistent initialization pipeline regardless of the chosen algorithm type:

**Configuration Loading Pipeline**

```mermaid
graph TD
    Args["get_args()"]
    LoadCfg["load_cfg(args)"]
    SimParams["parse_sim_params()"]
    SetSeed["set_seed()"]
    
    AgentIndex["get_AgentIndex(cfg)"]
    ParseTask["parse_task()"]
    EnvCreation["Environment Creation"]
    
    Args --> LoadCfg
    LoadCfg --> SimParams
    SimParams --> SetSeed
    SetSeed --> AgentIndex
    AgentIndex --> ParseTask
    ParseTask --> EnvCreation
```

**Key Configuration Components**

- **`cfg`**: Task-specific configuration containing environment parameters
- **`cfg_train`**: Training configuration with algorithm hyperparameters
- **`sim_params`**: Isaac Gym simulation parameters
- **`agent_index`**: Multi-agent environment indexing for agent coordination
- **`logdir`**: Output directory for training logs and model checkpoints

Sources: [bidexhands/train.py:63-68](), [bidexhands/train_rlgames.py:49-54]()

## Training Pipeline Architecture

The training pipeline varies based on algorithm type, but follows a consistent pattern of processor initialization and execution:

**Training Flow Control**

```mermaid
graph TD
    ProcessorInit["Processor Initialization<br/>eval('process_{}'.format(algo))"]
    TestMode{"Test Mode?<br/>--test flag"}
    ModelDir{"Model Directory<br/>Specified?"}
    
    TrainExec["Training Execution<br/>runner.run()"]
    EvalExec["Evaluation Execution<br/>runner.eval(1000)"]
    
    IterConfig["Iteration Configuration<br/>max_iterations"]
    TrainMethod["Training Method Selection"]
    
    MetaTrain["runner.train(train_epoch=iterations)"]
    StandardTrain["runner.run(num_learning_iterations=iterations)"]
    
    ProcessorInit --> TestMode
    TestMode -->|No| TrainExec
    TestMode -->|Yes| ModelDir
    ModelDir -->|Yes| EvalExec
    ModelDir -->|No| TrainExec
    
    TrainExec --> IterConfig
    IterConfig --> TrainMethod
    TrainMethod -->|Meta RL| MetaTrain
    TrainMethod -->|Others| StandardTrain
```

**Algorithm-Specific Processing**

Each algorithm type uses specialized processor functions:

- **Single-Agent RL**: Uses `process_sarl()` function with direct environment interaction
- **Multi-Agent RL**: Uses `process_MultiAgentRL()` with specialized agent indexing and coordination
- **Multi-Task RL**: Uses `process_mtrl()` for handling multiple task variants
- **Meta RL**: Uses `process_metarl()` with episodic training structure
- **Offline RL**: Uses `process_offrl()` for training on pre-collected datasets

Sources: [bidexhands/train.py:33-61](), [bidexhands/utils/process_sarl.py:1](), [bidexhands/utils/process_marl.py:1]()

## Testing and Evaluation Mode

The training system supports inference-only mode for evaluating trained models:

**Testing Mode Configuration**

```mermaid
graph TD
    TestFlag["--test flag"]
    ModelDir["--model_dir parameter"]
    AlgoType["Algorithm Type Check"]
    
    SARLModel["Single-Agent Model<br/>model_5000.pt"]
    MARLModel["Multi-Agent Models<br/>models_seed0/"]
    
    LoadModel["Model Loading"]
    InferenceOnly["Inference Execution<br/>No training updates"]
    
    TestFlag --> ModelDir
    ModelDir --> AlgoType
    AlgoType -->|SARL| SARLModel
    AlgoType -->|MARL| MARLModel
    SARLModel --> LoadModel
    MARLModel --> LoadModel
    LoadModel --> InferenceOnly
```

**Model Loading Requirements**

- **Single-Agent RL**: Requires exact `.pt` file path specification
- **Multi-Agent RL**: Requires directory path containing all agent model files
- **Evaluation Duration**: Fixed at 1000 iterations for MARL, configurable for others

Example usage patterns:
```bash
# Single-agent testing
python train.py --task=ShadowHandOver --algo=ppo --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt --test

# Multi-agent testing  
python train.py --task=ShadowHandOver --algo=happo --model_dir=logs/shadow_hand_over/happo/models_seed0 --test
```

Sources: [bidexhands/train.py:39-42](), [README.md:287-301]()

## Output and Logging

The training system generates structured outputs in the `logs/` directory:

**Log Directory Structure**
```
logs/
├── {task_name}/
│   ├── {algorithm_name}/
│   │   ├── {algorithm_name}_seed{n}/
│   │   │   ├── model_{iteration}.pt
│   │   │   ├── summaries/
│   │   │   └── config.yaml
│   │   └── models_seed{n}/  # For multi-agent
└── tensorboard_logs/
```

**Model Checkpointing**

Models are saved periodically based on the `save_interval` configuration parameter, with the final model always saved upon training completion.

Sources: [bidexhands/train.py:54-60](), [README.md:287-288]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train.py](bidexhands/train.py)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This document covers the command line interface for training and testing reinforcement learning algorithms in the Bi-DexHands framework. The CLI provides the primary entry point for executing training runs, algorithm evaluation, and model testing across all supported algorithm categories.

For information about the Python API for programmatic control, see [Python API](#3.3). For details about the rl_games integration, see [RL Games Integration](#3.2).

## Overview

The Bi-DexHands framework provides two main command line entry points:
- `train.py` - Primary training script supporting all algorithm categories
- `train_rlgames.py` - Alternative training script using the rl_games library

Both scripts accept command line arguments to specify tasks, algorithms, and configuration parameters, then route execution to the appropriate training processors based on the algorithm type.

## Command Line Entry Points

### Primary Training Script Flow

```mermaid
flowchart TD
    CLI["`python train.py
    --task --algo --test`"]
    GetArgs["get_args()"]
    LoadCfg["load_cfg()"]
    ParseSim["parse_sim_params()"]
    SetSeed["set_seed()"]
    TrainFunc["train()"]
    
    AlgoRoute{"`Algorithm Type
    Routing Logic`"}
    
    MARL["`MARL_ALGOS
    process_MultiAgentRL`"]
    SARL["`SARL_ALGOS
    process_sarl`"]
    MTRL["`MTRL_ALGOS
    process_mtrl`"]
    META["`META_ALGOS
    process_metarl`"]
    OFFRL["`OFFRL_ALGOS
    process_offrl`"]
    
    CLI --> GetArgs
    GetArgs --> LoadCfg
    LoadCfg --> ParseSim
    ParseSim --> SetSeed
    SetSeed --> TrainFunc
    TrainFunc --> AlgoRoute
    
    AlgoRoute -->|"`mappo, happo, hatrpo,
    maddpg, ippo`"| MARL
    AlgoRoute -->|"`ppo, ddpg, sac,
    td3, trpo`"| SARL
    AlgoRoute -->|"`mtppo, random`"| MTRL
    AlgoRoute -->|"`mamlppo`"| META
    AlgoRoute -->|"`td3_bc, bcq, iql,
    ppo_collect`"| OFFRL
```

Sources: [bidexhands/train.py:1-69]()

### RL Games Integration Flow

```mermaid
flowchart TD
    RLGames["`python train_rlgames.py
    --task --algo`"]
    GetArgsRLG["get_args(use_rlg_config=True)"]
    ConfigName["`config_name selection
    ppo_continuous.yaml or
    ppo_continuous_lstm.yaml`"]
    LoadCfgRLG["load_cfg(use_rlg_config=True)"]
    ParseTaskRLG["parse_task()"]
    
    YamlOverride["`YAML Config Override
    rlgames_cfg modification`"]
    RunnerSetup["`Runner Setup
    IsaacAlgoObserver`"]
    RunnerRun["runner.run()"]
    
    RLGames --> GetArgsRLG
    GetArgsRLG --> ConfigName
    ConfigName --> LoadCfgRLG
    LoadCfgRLG --> ParseTaskRLG
    ParseTaskRLG --> YamlOverride
    YamlOverride --> RunnerSetup
    RunnerSetup --> RunnerRun
```

Sources: [bidexhands/train_rlgames.py:1-73]()

## Algorithm Categories and Routing

The CLI automatically routes different algorithms to their appropriate processing modules based on predefined algorithm lists:

| Algorithm Category | Algorithms | Processor Function | Task Type |
|-------------------|------------|-------------------|-----------|
| Single-Agent RL | `ppo`, `ddpg`, `sac`, `td3`, `trpo` | `process_sarl` | Default |
| Multi-Agent RL | `mappo`, `happo`, `hatrpo`, `maddpg`, `ippo` | `process_MultiAgentRL` | `MultiAgent` |
| Multi-Task RL | `mtppo`, `random` | `process_mtrl` | `MultiTask` |
| Meta RL | `mamlppo` | `process_metarl` | `Meta` |
| Offline RL | `td3_bc`, `bcq`, `iql`, `ppo_collect` | `process_offrl` | Default |

Sources: [bidexhands/train.py:20-24](), [bidexhands/train.py:33-51]()

## Command Line Arguments

### Basic Training Arguments

The most common command line arguments for training:

```bash
python train.py --task=ShadowHandOver --algo=ppo
python train.py --task=ShadowHandOver --algo=happo
python train.py --task=ShadowHandMetaMT4 --algo=mtppo
```

### Testing Mode Arguments

For model evaluation and testing:

```bash
# Single-Agent RL Testing
python train.py --task=ShadowHandOver --algo=ppo \
    --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt --test

# Multi-Agent RL Testing  
python train.py --task=ShadowHandOver --algo=happo \
    --model_dir=logs/shadow_hand_over/happo/models_seed0 --test
```

### RL Games Arguments

For using the rl_games integration:

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo
python train_rlgames.py --task=ShadowHandOver --algo=ppo_lstm
```

Sources: [README.md:133-144](), [README.md:292-301](), [README.md:485-495]()

## Argument Processing Pipeline

```mermaid
flowchart TD
    Args["`Command Line Arguments
    --task --algo --test --model_dir`"]
    GetArgs["`get_args()
    utils.config`"]
    LoadCfg["`load_cfg()
    Configuration Loading`"]
    ParseSim["`parse_sim_params()
    Isaac Gym Parameters`"]
    
    TaskParsing["`parse_task()
    Task Environment Creation`"]
    AgentIndex["`get_AgentIndex()
    Multi-Agent Setup`"]
    
    ProcessorSelection{"`Processor Selection
    Based on Algorithm Type`"}
    
    Args --> GetArgs
    GetArgs --> LoadCfg
    LoadCfg --> ParseSim
    ParseSim --> TaskParsing
    TaskParsing --> AgentIndex
    AgentIndex --> ProcessorSelection
    
    ProcessorSelection --> ProcessSARL["process_sarl()"]
    ProcessorSelection --> ProcessMARL["process_MultiAgentRL()"]
    ProcessorSelection --> ProcessMTRL["process_mtrl()"]
    ProcessorSelection --> ProcessMeta["process_metarl()"]
    ProcessorSelection --> ProcessOff["process_offrl()"]
```

Sources: [bidexhands/train.py:62-68](), [bidexhands/train.py:26-61]()

## Configuration System Integration

The CLI integrates with multiple configuration sources:

### Configuration Loading Priority

1. **Command Line Arguments** - Highest priority, override all other settings
2. **YAML Configuration Files** - Task-specific and algorithm-specific configs
3. **Default Configuration** - Fallback values defined in code

### Configuration File Selection

The configuration system automatically selects appropriate files based on arguments:

```mermaid
flowchart TD
    TaskArg["`--task argument
    e.g., ShadowHandOver`"]
    AlgoArg["`--algo argument
    e.g., ppo, happo`"]
    
    TaskCfg["`Task Configuration
    cfg/task/{task}.yaml`"]
    AlgoCfg["`Algorithm Configuration
    cfg/train/{algo}.yaml`"]
    
    RLGamesCheck{"`RL Games Mode?
    train_rlgames.py`"}
    RLGamesConfig["`RL Games Config
    cfg/ppo/ppo_continuous.yaml`"]
    
    MergedCfg["`Merged Configuration
    cfg + cfg_train`"]
    
    TaskArg --> TaskCfg
    AlgoArg --> AlgoCfg
    AlgoArg --> RLGamesCheck
    RLGamesCheck -->|Yes| RLGamesConfig
    RLGamesCheck -->|No| AlgoCfg
    
    TaskCfg --> MergedCfg
    AlgoCfg --> MergedCfg
    RLGamesConfig --> MergedCfg
```

Sources: [bidexhands/train.py:65](), [bidexhands/train_rlgames.py:38-49]()

## Training vs Testing Modes

The CLI supports two primary execution modes:

### Training Mode (Default)

When no `--test` flag is provided:
- Creates new model checkpoints
- Runs full training loop with specified iterations
- Logs training metrics and progress
- Saves models periodically based on save interval

### Testing Mode

When `--test` flag is provided:
- Loads pre-trained models from `--model_dir`
- Runs inference-only evaluation
- No training updates or model saving
- Different behavior for single-agent vs multi-agent models

**Single-Agent Testing:**
```bash
--model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt
```
Points to specific `.pt` model file.

**Multi-Agent Testing:**
```bash
--model_dir=logs/shadow_hand_over/happo/models_seed0
```
Points to directory containing multiple agent model files.

Sources: [README.md:289-301](), [bidexhands/train.py:39-42]()

## Error Handling and Validation

The CLI includes built-in validation for algorithm support:

```python
assert args.algo in MARL_ALGOS + SARL_ALGOS + MTRL_ALGOS + META_ALGOS + OFFRL_ALGOS, \
    "Unrecognized algorithm!\nAlgorithm should be one of: [happo, hatrpo, mappo,ippo, \
        maddpg,sac,td3,trpo,ppo,ddpg, mtppo, random, mamlppo, td3_bc, bcq, iql, ppo_collect]"
```

The system also handles environment variable settings for debugging:
```python
os.environ['CUDA_LAUNCH_BLOCKING'] = "1"
```

Sources: [bidexhands/train.py:29-31](), [bidexhands/train_rlgames.py:29]()

## Supported Tasks and Algorithms

The CLI supports all tasks available in the framework. Common examples include:

- **Object Manipulation**: `ShadowHandOver`, `ShadowHandBottleCap`, `ShadowHandScissors`
- **Spatial Coordination**: `ShadowHandCatchUnderarm`, `ShadowHandLiftUnderarm`
- **Environmental Interaction**: `ShadowHandDoorOpenInward`, `ShadowHandDoorOpenOutward`
- **Multi-Task**: `ShadowHandMetaMT4` (supports 2000+ objects)

For complete task descriptions, see [Task Environments](#4). For algorithm details, see [RL Algorithms](#5).

Sources: [README.md:106-126](), [README.md:146-178]()

---

# Page: RL Games Integration

# RL Games Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This document covers the RL Games integration system, which provides an alternative training entry point using the [rl_games](https://github.com/Denys88/rl_games) library instead of the framework's built-in RL algorithms. This integration allows users to leverage the rl_games library's optimized implementations for reinforcement learning training on Bi-DexHands tasks.

For information about the main training system using built-in algorithms, see [Command Line Interface](#3.1). For details about supported algorithms across all training methods, see [RL Algorithms](#5).

## Overview

The RL Games integration provides a streamlined interface to train Bi-DexHands environments using the rl_games library's PPO implementations. This system operates as an alternative to the main `train.py` entry point, utilizing rl_games' optimized training loop and configuration management.

### System Architecture

```mermaid
graph TB
    subgraph "RL Games Integration"
        TrainRLG["train_rlgames.py<br/>Main Entry Point"]
        RLGConfig["RL Games Configuration<br/>YAML Files"]
        RLGRunner["rl_games.Runner<br/>Training Controller"]
    end
    
    subgraph "Configuration Loading"
        PPOConfig["cfg/ppo/ppo_continuous.yaml<br/>PPO Configuration"]
        PPOLSTMConfig["cfg/ppo/ppo_continuous_lstm.yaml<br/>PPO-LSTM Configuration"]
        TaskConfig["Task Configuration<br/>Environment Setup"]
    end
    
    subgraph "RL Games Library"
        Runner["Runner<br/>Training Loop Manager"]
        AlgoObserver["IsaacAlgoObserver<br/>Isaac Gym Observer"]
        TorchRunner["torch_runner.Runner<br/>PyTorch Backend"]
    end
    
    subgraph "Environment Interface"
        ParseTask["parse_task()<br/>Environment Creation"]
        EnvWrapper["Environment Wrapper<br/>Isaac Gym Integration"]
        EnvInfo["env.get_env_info()<br/>Environment Metadata"]
    end
    
    subgraph "Training Output"
        RunsDir["bidexhands/runs/<br/>Training Logs"]
        Checkpoints["Model Checkpoints<br/>Saved Weights"]
    end
    
    TrainRLG --> RLGConfig
    TrainRLG --> PPOConfig
    TrainRLG --> PPOLSTMConfig
    TrainRLG --> TaskConfig
    
    RLGConfig --> RLGRunner
    RLGRunner --> Runner
    Runner --> AlgoObserver
    Runner --> TorchRunner
    
    TrainRLG --> ParseTask
    ParseTask --> EnvWrapper
    EnvWrapper --> EnvInfo
    
    Runner --> RunsDir
    Runner --> Checkpoints
    
    style TrainRLG fill:#e1f5fe
    style RLGRunner fill:#f3e5f5
    style Runner fill:#e8f5e8
```

**Sources:** [bidexhands/train_rlgames.py:1-73](), [README.md:481-498]()

## Configuration System

The RL Games integration uses a dual-configuration approach, combining Bi-DexHands task configurations with rl_games-specific training parameters.

### Configuration Loading Process

```mermaid
flowchart TD
    subgraph "Configuration Selection"
        ArgsCheck{"args.algo == ?"}
        PPOPath["cfg/ppo/ppo_continuous.yaml"]
        PPOLSTMPath["cfg/ppo/ppo_continuous_lstm.yaml"]
        ErrorCase["Unsupported Algorithm<br/>Error Message"]
    end
    
    subgraph "Configuration Processing"
        LoadCfg["load_cfg()<br/>Bi-DexHands Config"]
        YAMLLoad["yaml.safe_load()<br/>RL Games Config"]
        ConfigOverride["Configuration Override<br/>Dynamic Parameters"]
    end
    
    subgraph "Dynamic Parameters"
        TaskName["name: args.task<br/>Environment Name"]
        NumActors["num_actors: env.num_environments<br/>Parallel Environments"]
        SeedSetting["seed: 42<br/>Random Seed"]
        VecEnv["vec_env: env<br/>Environment Instance"]
        EnvInfo["env_info: env.get_env_info()<br/>Environment Metadata"]
        MinibatchSize["minibatch_size: scaled<br/>Batch Size Scaling"]
    end
    
    ArgsCheck -->|"ppo"| PPOPath
    ArgsCheck -->|"ppo_lstm"| PPOLSTMPath
    ArgsCheck -->|"other"| ErrorCase
    
    PPOPath --> LoadCfg
    PPOLSTMPath --> LoadCfg
    LoadCfg --> YAMLLoad
    YAMLLoad --> ConfigOverride
    
    ConfigOverride --> TaskName
    ConfigOverride --> NumActors
    ConfigOverride --> SeedSetting
    ConfigOverride --> VecEnv
    ConfigOverride --> EnvInfo
    ConfigOverride --> MinibatchSize
    
    style ArgsCheck fill:#fff3e0
    style ConfigOverride fill:#e8f5e8
```

**Sources:** [bidexhands/train_rlgames.py:38-66]()

### Configuration Override Details

The system dynamically overrides rl_games configuration parameters to integrate with Bi-DexHands environments:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `name` | `args.task` | Task identifier for logging |
| `num_actors` | `env.num_environments` | Number of parallel environments |
| `seed` | Fixed value `42` | Reproducible training |
| `vec_env` | Environment instance | Direct environment reference |
| `env_info` | `env.get_env_info()` | Environment metadata |
| `minibatch_size` | Scaled by `num_environments` | Batch size optimization |

**Sources:** [bidexhands/train_rlgames.py:59-65]()

## Training Workflow

The RL Games integration follows a streamlined training workflow that leverages the rl_games library's training loop while maintaining compatibility with Bi-DexHands environments.

### Training Execution Flow

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant TrainRLG as "train_rlgames.py"
    participant Config as "Configuration System"
    participant Runner as "rl_games.Runner"
    participant Env as "Isaac Gym Environment"
    participant Observer as "IsaacAlgoObserver"
    
    CLI->>TrainRLG: python train_rlgames.py --task=X --algo=Y
    TrainRLG->>Config: Load configuration files
    Config->>TrainRLG: Return merged config
    TrainRLG->>Env: parse_task() - Create environment
    Env->>TrainRLG: Environment instance + metadata
    TrainRLG->>Observer: Initialize IsaacAlgoObserver
    TrainRLG->>Runner: Create Runner with config
    Runner->>Runner: load(rlgames_cfg)
    Runner->>Runner: reset()
    Runner->>Env: Training loop interactions
    Env->>Runner: Observations, rewards, dones
    Runner->>Observer: Training progress updates
    Observer->>TrainRLG: Logging and checkpoints
```

**Sources:** [bidexhands/train_rlgames.py:32-72]()

## Supported Algorithms

The RL Games integration currently supports a limited subset of algorithms compared to the main training system:

### Available Algorithms

| Algorithm | Configuration File | Description |
|-----------|-------------------|-------------|
| `ppo` | `cfg/ppo/ppo_continuous.yaml` | Proximal Policy Optimization |
| `ppo_lstm` | `cfg/ppo/ppo_continuous_lstm.yaml` | PPO with LSTM memory |

### Algorithm Selection Logic

```mermaid
flowchart LR
    subgraph "Algorithm Selection"
        Input["args.algo"]
        PPOCheck{"algo == 'ppo'?"}
        LSTMCheck{"algo == 'ppo_lstm'?"}
        PPOConfig["ppo_continuous.yaml"]
        LSTMConfig["ppo_continuous_lstm.yaml"]
        Error["Error: Unsupported<br/>Algorithm"]
    end
    
    Input --> PPOCheck
    PPOCheck -->|"Yes"| PPOConfig
    PPOCheck -->|"No"| LSTMCheck
    LSTMCheck -->|"Yes"| LSTMConfig
    LSTMCheck -->|"No"| Error
    
    style Error fill:#ffebee
    style PPOConfig fill:#e8f5e8
    style LSTMConfig fill:#e8f5e8
```

**Sources:** [bidexhands/train_rlgames.py:38-43]()

## Usage Examples

### Basic PPO Training

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo
```

### PPO with LSTM Training

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo_lstm
```

### Training Output

Training logs and checkpoints are saved to the `bidexhands/runs/` directory, following rl_games' default logging structure.

**Sources:** [README.md:485-498]()

## Version Requirements

The RL Games integration has specific version requirements:

- **rl_games version**: `1.5.2` (tested and supported)
- **Compatibility**: Higher or lower versions may cause errors
- **PyTorch backend**: Uses `rl_games.torch_runner.Runner`

**Sources:** [README.md:483]()

## Comparison with Main Training System

| Feature | RL Games Integration | Main Training System |
|---------|---------------------|----------------------|
| **Entry Point** | `train_rlgames.py` | `train.py` |
| **Algorithms** | PPO, PPO-LSTM only | Full algorithm suite |
| **Configuration** | YAML-based | Python-based |
| **Logging** | `bidexhands/runs/` | `bidexhands/logs/` |
| **Customization** | Limited to rl_games | Full framework control |
| **Performance** | rl_games optimized | Framework optimized |

**Sources:** [bidexhands/train_rlgames.py:1-73](), [README.md:481-498]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This section covers the Python scripting API for programmatic control of Bi-DexHands environments and training processes. The Python API provides direct access to Isaac Gym-based environments without requiring command-line execution, enabling integration into custom training loops, research experiments, and interactive development workflows.

For command-line training interfaces, see [Command Line Interface](#3.1). For RL Games integration, see [RL Games Integration](#3.2).

## API Architecture

The Python API consists of three main layers that bridge user code to the underlying Isaac Gym simulation:

```mermaid
graph TB
    subgraph "User Code Layer"
        UserScript["User Python Script"]
        BiMake["bidexhands.make()"]
    end
    
    subgraph "Environment Interface Layer"
        EnvWrapper["Environment Wrapper"]
        ActionSpace["action_space"]
        ObsSpace["observation_space"]
        NumEnvs["num_envs"]
    end
    
    subgraph "Task Implementation Layer"
        MultiVecTask["MultiVecTaskPython"]
        BaseTask["BaseTask"]
        TaskRegistry["parse_task()"]
    end
    
    subgraph "Isaac Gym Layer"
        IsaacEnv["Isaac Gym Environment"]
        GPUTensors["GPU Tensors"]
        PhysicsEngine["Physics Engine"]
    end
    
    UserScript --> BiMake
    BiMake --> EnvWrapper
    EnvWrapper --> ActionSpace
    EnvWrapper --> ObsSpace
    EnvWrapper --> NumEnvs
    EnvWrapper --> MultiVecTask
    MultiVecTask --> BaseTask
    MultiVecTask --> TaskRegistry
    BaseTask --> IsaacEnv
    IsaacEnv --> GPUTensors
    IsaacEnv --> PhysicsEngine
    
    UserScript -.-> EnvWrapper
    EnvWrapper -.-> UserScript
```

Sources: [README.md:315-331](), [README.md:182-233]()

## Environment Creation

### bidexhands.make()

The primary entry point for creating environments is the `bidexhands.make()` function:

```python
env = bidexhands.make(env_name, algo)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | Task environment name (e.g., "ShadowHandOver") |
| `algo` | str | Algorithm type for environment configuration |

The function returns an environment wrapper that provides a standardized interface regardless of the underlying task complexity.

Sources: [README.md:318-323]()

## Environment Interface

### Core Methods

All environments created through `bidexhands.make()` implement the following interface:

```mermaid
graph LR
    subgraph "Environment Methods"
        Reset["reset()"]
        Step["step(actions)"]
        Sample["action_space.sample()"]
        Props["Properties"]
    end
    
    subgraph "Data Flow"
        Obs["observations"]
        Actions["actions"]
        Rewards["rewards"]
        Dones["done_flags"]
        Info["info_dict"]
    end
    
    Reset --> Obs
    Actions --> Step
    Step --> Obs
    Step --> Rewards
    Step --> Dones
    Step --> Info
    Sample --> Actions
    Props --> Actions
```

### Method Specifications

#### reset()
Resets all parallel environments and returns initial observations.

**Returns:**
- `obs`: Initial observation tensor
- `state_all`: Global state information (multi-agent)
- Additional environment-specific data

#### step(actions)
Executes one simulation step with the provided actions.

**Parameters:**
- `actions`: Action tensor with shape `(num_envs, action_dim)`

**Returns:**
- `obs`: New observation tensor
- `reward`: Reward tensor
- `done`: Episode termination flags
- `info`: Additional environment information

#### Properties
- `action_space`: Action space specification
- `observation_space`: Observation space specification  
- `num_envs`: Number of parallel environments

Sources: [README.md:324-331]()

## Multi-Agent Environment Wrapper

### MultiVecTaskPython

The `MultiVecTaskPython` class provides multi-agent coordination capabilities by wrapping single-agent environments:

```mermaid
graph TB
    subgraph "Multi-Agent Wrapper"
        MVTP["MultiVecTaskPython"]
        GetState["get_state()"]
        StepMA["step(actions)"]
        ResetMA["reset()"]
    end
    
    subgraph "Action Processing"
        ActionStack["Action Stacking"]
        ActionClip["Action Clipping"]
        HandActions["a_hand_actions"]
    end
    
    subgraph "Observation Processing"
        ObsBuf["obs_buf"]
        HandObs["hand_obs[]"]
        AgentObs["sub_agent_obs[]"]
        ObsAll["obs_all"]
    end
    
    subgraph "State Management"
        StateBuf["states_buf"]
        AgentState["agent_state[]"]
        StateAll["state_all"]
    end
    
    StepMA --> ActionStack
    ActionStack --> ActionClip
    ActionClip --> HandActions
    
    StepMA --> ObsBuf
    ObsBuf --> HandObs
    HandObs --> AgentObs
    AgentObs --> ObsAll
    
    GetState --> StateBuf
    StateBuf --> AgentState
    AgentState --> StateAll
    
    MVTP --> GetState
    MVTP --> StepMA
    MVTP --> ResetMA
```

### Key Implementation Details

#### Action Stacking
Actions from multiple agents are horizontally stacked before being passed to the underlying environment:

```python
a_hand_actions = actions[0]
for i in range(1, len(actions)):
    a_hand_actions = torch.hstack((a_hand_actions, actions[i]))
```

#### Observation Splitting
Environment observations are split and reassigned to individual agents based on hand-specific indices:

```python
hand_obs.append(torch.cat([obs_buf[:, :self.num_hand_obs], 
                          obs_buf[:, 2*self.num_hand_obs:]], dim=1))
hand_obs.append(torch.cat([obs_buf[:, self.num_hand_obs:2*self.num_hand_obs], 
                          obs_buf[:, 2*self.num_hand_obs:]], dim=1))
```

Sources: [README.md:187-233]()

## Integration with Training Systems

### Algorithm Compatibility

The Python API supports all algorithm categories available in the framework:

| Algorithm Type | Supported Methods | Environment Interface |
|----------------|------------------|---------------------|
| Single-Agent RL | PPO, TRPO, TD3, SAC, DDPG | Standard Gym-like |
| Multi-Agent RL | HAPPO, HATRPO, MAPPO, IPPO, MADDPG | MultiVecTaskPython |
| Multi-Task RL | MTPPO, MTTRPO, MTSAC | Task-aware wrapper |
| Meta RL | ProMP | Meta-learning interface |

### Training Loop Integration

The API integrates seamlessly with custom training loops:

```mermaid
graph TB
    subgraph "Training Loop"
        Init["Environment Creation"]
        Reset["Reset Environment"]
        Collect["Data Collection"]
        Step["Environment Step"]
        Update["Policy Update"]
        Save["Model Save"]
    end
    
    subgraph "API Calls"
        MakeCall["bidexhands.make()"]
        ResetCall["env.reset()"]
        StepCall["env.step(actions)"]
        PropsCall["env.num_envs, env.action_space"]
    end
    
    Init --> MakeCall
    Reset --> ResetCall
    Collect --> StepCall
    Step --> StepCall
    Update --> PropsCall
    
    MakeCall --> Reset
    ResetCall --> Collect
    StepCall --> Update
    PropsCall --> Save
    Save --> Reset
```

Sources: [README.md:244-283]()

## GPU Tensor Operations

### Performance Characteristics

The Python API maintains Isaac Gym's GPU-accelerated performance:

- **Parallel Environments**: Supports 2000+ parallel environments
- **GPU Tensors**: All operations performed on GPU tensors
- **No CPU-GPU Transfer**: Data remains on GPU throughout training
- **High Throughput**: 40,000+ FPS on RTX 3090

### Tensor Interface

All environment data is provided as PyTorch tensors:

```python
# Actions and observations are GPU tensors
actions = torch.tensor(env.action_space.sample()).repeat((env.num_envs, 1))
obs, reward, done, info = env.step(actions)

# Tensor operations maintain GPU locality
actions_clipped = torch.clamp(actions, -1.0, 1.0)
```

Sources: [README.md:21](), [README.md:236]()

## Usage Examples

### Basic Environment Loop

```python
import bidexhands as bi
import torch

env_name = 'ShadowHandOver'
algo = "ppo"
env = bi.make(env_name, algo)

obs = env.reset()
terminated = False

while not terminated:
    act = torch.tensor(env.action_space.sample()).repeat((env.num_envs, 1))
    obs, reward, done, info = env.step(act)
```

### Multi-Agent Coordination

For multi-agent tasks, actions are provided as lists with one element per agent:

```python
# Multi-agent action specification
left_hand_actions = torch.randn(env.num_envs, hand_action_dim)
right_hand_actions = torch.randn(env.num_envs, hand_action_dim)
actions = [left_hand_actions, right_hand_actions]

obs, reward, done, info = env.step(actions)
```

Sources: [README.md:315-331]()

---

# Page: Task Environments

# Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments.md](docs/environments.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the manipulation task environments available in the Bi-DexHands framework. It provides an overview of the task architecture, common observation and action spaces, and the categorization of available manipulation tasks. For detailed information about specific task categories, see [Object Manipulation Tasks](#4.1), [Spatial Coordination Tasks](#4.2), and [Environmental Interaction Tasks](#4.3). For the training system that executes these environments, see [Training System](#3).

## Architecture Overview

The task environment system is built on a hierarchical architecture with `BaseTask` as the foundation and `MultiVecTaskPython` providing multi-agent coordination capabilities. All manipulation tasks inherit from this base structure and implement specific observation spaces, action spaces, and reward functions.

### Task Environment Class Hierarchy

```mermaid
graph TB
    BaseTask["BaseTask<br/>Abstract base class"]
    MultiVec["MultiVecTaskPython<br/>Multi-agent wrapper"]
    
    subgraph "Object Manipulation"
        HandOver["ShadowHandOver<br/>Fixed base passing"]
        BottleCap["ShadowHandBottleCap<br/>Bottle cap opening"]
        Scissors["ShadowHandOpenScissors<br/>Cooperative opening"]
        PenCap["ShadowHandPen<br/>Pen cap removal"]
    end
    
    subgraph "Spatial Coordination"
        CatchUnder["ShadowHandCatchUnderarm<br/>Movable base catching"]
        CatchOver["ShadowHandCatchOver2Underarm<br/>Throwing coordination"]
        CatchAbreast["ShadowHandCatchAbreast<br/>Side-by-side passing"]
        TwoCatch["ShadowHandTwoCatchUnderarm<br/>Dual object coordination"]
    end
    
    subgraph "Environmental Interaction"
        DoorOpen["ShadowHandDoorOpen*<br/>Door opening variants"]
        DoorClose["ShadowHandDoorClose*<br/>Door closing variants"]
        Lift["ShadowHandLiftUnderarm<br/>Pot lifting"]
        PushBlock["ShadowHandPushBlock<br/>Block pushing"]
        SwingCup["ShadowHandSwingCup<br/>Cup swinging"]
        BlockStack["ShadowHandBlockStack<br/>Stacking task"]
        PourWater["ShadowHandPourWater<br/>Water pouring"]
        Switch["ShadowHandSwitch<br/>Button pressing"]
        ReOrientation["ShadowHandReOrientation<br/>Object reorientation"]
    end
    
    subgraph "Multi-Task Variants"
        MetaMT4["ShadowHandMetaMT4<br/>2000+ objects"]
        PointCloud["Point Cloud variants<br/>Visual observations"]
    end
    
    BaseTask --> MultiVec
    MultiVec --> HandOver
    MultiVec --> BottleCap
    MultiVec --> Scissors
    MultiVec --> PenCap
    MultiVec --> CatchUnder
    MultiVec --> CatchOver
    MultiVec --> CatchAbreast
    MultiVec --> TwoCatch
    MultiVec --> DoorOpen
    MultiVec --> DoorClose
    MultiVec --> Lift
    MultiVec --> PushBlock
    MultiVec --> SwingCup
    MultiVec --> BlockStack
    MultiVec --> PourWater
    MultiVec --> Switch
    MultiVec --> ReOrientation
    
    HandOver --> MetaMT4
    BottleCap --> MetaMT4
    CatchUnder --> MetaMT4
    
    BaseTask --> PointCloud
```

Sources: [docs/environments.md:1-902]()

## Observation and Action Space Structure

The framework uses a standardized observation and action space structure across all tasks, with variations based on task complexity and hand mobility requirements.

### Standard Observation Space Components

```mermaid
graph TB
    subgraph "Dual Hand State (398 dimensions)"
        RightHand["Right Hand State<br/>Indices 0-198<br/>• DOF positions (0-23)<br/>• DOF velocities (24-47)<br/>• DOF forces (48-71)<br/>• Fingertip data (72-136)<br/>• Fingertip forces (137-166)<br/>• Base pose (167-172)<br/>• Actions (173-198)"]
        
        LeftHand["Left Hand State<br/>Indices 199-397<br/>• DOF positions (199-222)<br/>• DOF velocities (223-246)<br/>• DOF forces (247-270)<br/>• Fingertip data (271-335)<br/>• Fingertip forces (336-365)<br/>• Base pose (366-371)<br/>• Actions (372-397)"]
    end
    
    subgraph "Task-Specific Observations"
        ObjectState["Object State<br/>• Pose (7D)<br/>• Linear velocity (3D)<br/>• Angular velocity (3D)"]
        
        GoalState["Goal State<br/>• Target pose (7D)<br/>• Rotation difference (4D)"]
        
        TaskSpecific["Task-Specific<br/>• Handle positions<br/>• Additional objects<br/>• Environmental features"]
    end
    
    RightHand --> ObjectState
    LeftHand --> ObjectState
    ObjectState --> GoalState
    GoalState --> TaskSpecific
```

### Action Space Variations

| Task Type | Action Dimensions | Description |
|-----------|------------------|-------------|
| Fixed Base | 40 | Joint control only (`ShadowHandOver`) |
| Movable Base | 52 | Joint control + base translation/rotation |
| Multi-Object | 52 | Base mobility for complex coordination |

Sources: [docs/environments.md:9-28](), [docs/environments.md:32-51](), [docs/environments.md:68-91]()

## Task Categories

The manipulation tasks are organized into three primary categories based on their coordination requirements and interaction patterns:

### Object Manipulation Tasks
Tasks involving direct manipulation of objects with specific grasp and manipulation patterns:
- `ShadowHandOver` - Object passing between fixed hands
- `ShadowHandBottleCap` - Bottle cap opening with coordination
- `ShadowHandOpenScissors` - Scissors opening task
- `ShadowHandPen` - Pen cap removal

### Spatial Coordination Tasks
Tasks requiring dynamic spatial coordination and throwing/catching behaviors:
- `ShadowHandCatchUnderarm` - Basic catching with movable base
- `ShadowHandCatchOver2Underarm` - Vertical to horizontal throwing
- `ShadowHandCatchAbreast` - Side-by-side coordination
- `ShadowHandTwoCatchUnderarm` - Dual object simultaneous catching

### Environmental Interaction Tasks
Tasks involving interaction with environmental objects and complex scenes:
- `ShadowHandDoorOpen*` / `ShadowHandDoorClose*` - Door manipulation variants
- `ShadowHandLiftUnderarm` - Pot lifting with dual handles
- `ShadowHandPushBlock` - Block pushing coordination
- `ShadowHandSwingCup` - Cup swinging with rotational control
- `ShadowHandBlockStack` - Precision stacking task
- `ShadowHandPourWater` - Water pouring simulation
- Additional specialized tasks for switches, reorientation, etc.

Sources: [docs/environments.md:29-902]()

## Reward Function Patterns

Most tasks follow common reward function patterns that combine multiple objectives:

### Common Reward Components

```mermaid
graph LR
    subgraph "Distance Rewards"
        PosDist["Position Distance<br/>torch.norm(target_pos - object_pos)"]
        RotDist["Rotation Distance<br/>quat_mul + torch.asin"]
    end
    
    subgraph "Coordination Rewards"
        HandDist["Hand-Object Distance<br/>Fingertip proximity"]
        BimanualCoord["Bimanual Coordination<br/>Both hands engaged"]
    end
    
    subgraph "Task-Specific Rewards"
        TaskSuccess["Task Success<br/>Threshold-based bonuses"]
        ActionPenalty["Action Penalty<br/>Smoothness incentives"]
    end
    
    PosDist --> FinalReward["Final Reward<br/>Exponential combination"]
    RotDist --> FinalReward
    HandDist --> FinalReward
    BimanualCoord --> FinalReward
    TaskSuccess --> FinalReward
    ActionPenalty --> FinalReward
```

### Typical Reward Formula Pattern
```python
# Common pattern across tasks
goal_dist = torch.norm(target_pos - object_pos, p=2, dim=-1)
quat_diff = quat_mul(object_rot, quat_conjugate(target_rot))
rot_dist = 2.0 * torch.asin(torch.clamp(torch.norm(quat_diff[:, 0:3], p=2, dim=-1), max=1.0))
reward = torch.exp(-0.2*(goal_dist * dist_reward_scale + rot_dist))
```

Sources: [docs/environments.md:52-63](), [docs/environments.md:94-104](), [docs/environments.md:135-146]()

## Task Registration and Usage

Tasks are registered through the task parsing system and can be accessed via command line interface or Python API:

### Command Line Usage
```bash
# Single task execution
python train.py --task=ShadowHandOver --algo=ppo

# Multi-task training
python train.py --task=ShadowHandMetaMT4 --algo=mtppo
```

### Python API Usage
```python
import bidexhands
env = bidexhands.make(task="ShadowHandCatchUnderarm", 
                      num_envs=1024, 
                      sim_device="cuda:0")
```

The task registration system supports both individual task execution and multi-task scenarios with thousands of object variations for generalization research.

Sources: [docs/environments.md:32](), [docs/environments.md:68](), [docs/environments.md:109]()

---

# Page: Object Manipulation Tasks

# Object Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bidexhands/tasks/shadow_hand_block_stack.py](bidexhands/tasks/shadow_hand_block_stack.py)
- [bidexhands/tasks/shadow_hand_bottle_cap.py](bidexhands/tasks/shadow_hand_bottle_cap.py)
- [bidexhands/tasks/shadow_hand_catch_abreast.py](bidexhands/tasks/shadow_hand_catch_abreast.py)
- [bidexhands/tasks/shadow_hand_catch_over2underarm.py](bidexhands/tasks/shadow_hand_catch_over2underarm.py)
- [docs/environments.md](docs/environments.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page covers tasks that involve direct object interaction requiring dexterous manipulation skills. These tasks focus on bimanual coordination where both shadow hands work together to manipulate objects through grasping, opening, passing, and precise positioning. For spatial coordination tasks like catching and throwing, see [Spatial Coordination Tasks](#4.2). For environmental interaction tasks involving doors and complex scenes, see [Environmental Interaction Tasks](#4.3).

## Task Architecture Overview

All object manipulation tasks inherit from the `BaseTask` class and follow a common architectural pattern for bimanual dexterous manipulation using dual Shadow Hand robots.

### Core Task Structure

```mermaid
graph TB
    BaseTask["BaseTask<br/>(base_task.py)"]
    
    BaseTask --> HandOver["ShadowHandOver<br/>Fixed base handover"]
    BaseTask --> BottleCap["ShadowHandBottleCap<br/>Bottle cap opening"]
    BaseTask --> Scissors["ShadowHandOpenScissors<br/>Scissors opening"]
    BaseTask --> PenCap["ShadowHandPen<br/>Pen cap removal"]
    BaseTask --> ReOrient["ShadowHandReOrientation<br/>Object reorientation"]
    BaseTask --> BlockStack["ShadowHandBlockStack<br/>Block stacking"]
    
    HandOver --> ObsSpace["398D observations<br/>40D actions"]
    BottleCap --> ObsSpace2["420D observations<br/>52D actions"]
    Scissors --> ObsSpace3["428D observations<br/>52D actions"]
    PenCap --> ObsSpace4["428D observations<br/>52D actions"]
    ReOrient --> ObsSpace5["446D observations<br/>52D actions"]
    BlockStack --> ObsSpace6["428D observations<br/>52D actions"]
```

Sources: [docs/environments.md:1-900](), [bidexhands/tasks/shadow_hand_bottle_cap.py:23-59](), [bidexhands/tasks/shadow_hand_block_stack.py:23-57]()

### Common Task Components

All object manipulation tasks share core components that enable bimanual dexterous control:

```mermaid
graph LR
    Task["Task Environment"] --> ObsTypes["Observation Types"]
    Task --> ActionSpace["Action Space"]
    Task --> RewardFunc["Reward Function"]
    
    ObsTypes --> FullState["full_state<br/>398-446 dimensions"]
    ObsTypes --> PointCloud["point_cloud<br/>+ 768*3 features"]
    
    ActionSpace --> HandJoints["24 hand DOFs<br/>per hand"]
    ActionSpace --> BaseMotion["6D base motion<br/>(translation + rotation)"]
    
    RewardFunc --> PoseError["Pose distance<br/>object to goal"]
    RewardFunc --> RotError["Rotation alignment"]
    RewardFunc --> ContactReward["Contact/grasp rewards"]
```

Sources: [bidexhands/tasks/shadow_hand_bottle_cap.py:128-175](), [docs/environments.md:7-28]()

## Core Object Manipulation Tasks

### ShadowHandOver - Object Handover

The `ShadowHandOver` task implements object passing between fixed-base shadow hands, requiring precise throwing and catching coordination.

**Key Characteristics:**
- **Fixed base configuration**: Hand bases cannot move (40 total actions vs 52 for movable base tasks)
- **Observation space**: 398 dimensions including dual hand states and object pose
- **Object types**: Block, egg, or pen with different manipulation requirements
- **Challenge**: Object must be airborne during transfer - no direct rolling allowed

**Observation Structure** (398D total):
| Index Range | Description |
|-------------|-------------|
| 0-373 | Dual hand observations (joints, velocities, forces, fingertips) |
| 374-380 | Object pose (position + quaternion) |
| 381-386 | Object linear and angular velocity |
| 387-393 | Goal pose |
| 394-397 | Goal-object rotation difference |

Sources: [docs/environments.md:29-63](), [bidexhands/tasks/shadow_hand_catch_over2underarm.py:111-140]()

### ShadowHandBottleCap - Bottle Cap Opening

The `ShadowHandBottleCap` task requires coordinated bimanual manipulation to hold a bottle with one hand while opening the cap with the other.

**Key Features:**
- **Dual object system**: Bottle body and separable cap with physics joint
- **Cooperative manipulation**: Left hand stabilizes bottle, right hand removes cap
- **Object dynamics**: Cap must be lifted vertically while maintaining bottle stability
- **Observation space**: 420 dimensions including bottle-cap relationship

**Reward Components:**
- Distance from hands to respective targets (bottle vs cap)
- Successful cap lifting distance
- Bottle stability maintenance

**Asset Configuration:**
- Bottle asset: `mjcf/bottle_cap/mobility.urdf` with articulated cap joint
- DOF properties: Stiffness=100, damping=100 for controlled separation

Sources: [bidexhands/tasks/shadow_hand_bottle_cap.py:23-27](), [bidexhands/tasks/shadow_hand_bottle_cap.py:447-465](), [docs/environments.md:417-465]()

### ShadowHandOpenScissors - Scissors Operation

The `ShadowHandOpenScissors` task implements cooperative scissors opening requiring precise finger coordination.

**Manipulation Strategy:**
- Each hand grasps one scissors handle
- Coordinated opening motion against spring resistance
- Target angle achievement (typically 0.59 radians from closed position)

**Reward Mechanism:**
```python
# Reward increases with scissors opening angle
up_rew = torch.where(right_hand_finger_dist < 0.7,
                torch.where(left_hand_finger_dist < 0.7,
                    (0.59 + object_dof_pos[:, 0]) * 5, up_rew), up_rew)
```

Sources: [docs/environments.md:574-624](), [bidexhands/tasks/shadow_hand_bottle_cap.py:607-624]()

### ShadowHandPen - Pen Cap Removal

The `ShadowHandPen` task focuses on precise manipulation to separate a pen cap from the pen body.

**Task Specifics:**
- **Bi-directional pulling**: Hands pull pen and cap in opposite directions
- **Distance-based reward**: Success measured by separation distance between components
- **Precision requirement**: Fingertip distance thresholds (< 0.75) for effective grasp

**Reward Formula:**
- Base contact rewards for both hands approaching targets
- Separation bonus when both hands achieve good contact: `torch.norm(pen_right_handle_pos - pen_left_handle_pos, p=2, dim=-1) * 5 - 0.8`

Sources: [docs/environments.md:678-729]()

### ShadowHandBlockStack - Block Stacking

The `ShadowHandBlockStack` task implements precision stacking of multiple blocks using both hands.

**Environment Setup:**
- **Two blocks**: Primary object and secondary block for stacking
- **Table surface**: Provides stable base for manipulation
- **Gravity enabled**: Realistic physics for stacking stability
- **Friction tuned**: Block friction=0.25, hand friction=0.5 for stable grasping

**Key Implementation Details:**
- Block positions: Primary at (0.0, 0.1, 0.625), secondary at (0.0, -0.1, 0.625)
- Hand positions: Right at (0.0, 0.6, 0.7), left at (0.0, -0.6, 0.7)
- Physics properties: Block density=100, realistic collision dynamics

Sources: [bidexhands/tasks/shadow_hand_block_stack.py:432-439](), [bidexhands/tasks/shadow_hand_block_stack.py:586-592]()

## Observation and Action Patterns

### Standard Observation Space Structure

Object manipulation tasks follow a consistent observation encoding pattern:

```mermaid
graph TB
    FullObs["Full State Observation<br/>(398-446 dimensions)"]
    
    FullObs --> RightHand["Right Hand State<br/>0-166: DOF pos/vel/force<br/>+ fingertip states<br/>+ base pose + actions"]
    FullObs --> LeftHand["Left Hand State<br/>199-397: DOF pos/vel/force<br/>+ fingertip states<br/>+ base pose + actions"] 
    FullObs --> ObjectState["Object Information<br/>398+: pose, velocity<br/>goal state, relative rotation"]
    
    RightHand --> DOF["24 DOF positions<br/>24 DOF velocities<br/>24 DOF forces"]
    RightHand --> Fingertips["5 fingertip states<br/>(13D each: pose + velocity)<br/>+ 6D force/torque each"]
    RightHand --> BasePose["3D position<br/>3D rotation (Euler)"]
    RightHand --> Actions["26D action history"]
```

Sources: [docs/environments.md:9-28](), [bidexhands/tasks/shadow_hand_catch_abreast.py:641-671]()

### Action Space Configuration

Object manipulation tasks support both single-agent and multi-agent control modes:

**Single-Agent Mode (52 actions):**
- Actions 0-25: Right hand actuated joints + base control (if enabled)
- Actions 26-51: Left hand actuated joints + base control (if enabled)

**Multi-Agent Mode (26 actions per agent):**
- Agent 0: Right hand control
- Agent 1: Left hand control
- Configurable finger groupings via `agent_index` parameter

**Base Control Variants:**
- **Fixed base** (HandOver): 20 DOF per hand (finger joints only)
- **Movable base**: 26 DOF per hand (20 finger joints + 6 base DOF)

Sources: [bidexhands/tasks/shadow_hand_bottle_cap.py:160-170](), [bidexhands/tasks/shadow_hand_catch_abreast.py:160-167]()

### Point Cloud Observations

Advanced tasks support visual perception through point cloud observations:

**Point Cloud Processing Pipeline:**
1. **Camera setup**: 256x256 depth cameras positioned for optimal manipulation view
2. **Point generation**: `depth_image_to_point_cloud_GPU()` converts depth to 3D points  
3. **Sampling**: `sample_points()` downsamples to 768 points using random selection
4. **Integration**: Point clouds appended to state observations (768×3 additional dimensions)

**Camera Positioning Examples:**
- BottleCap: `gymapi.Vec3(0.25, -0.6, 0.75)` looking at `(-0.5, -0.6, 0)`
- BlockStack: `gymapi.Vec3(0.25, 0, 1.0)` looking at `(-0.25, 0, -0.5)`

Sources: [bidexhands/tasks/shadow_hand_bottle_cap.py:590-606](), [bidexhands/tasks/shadow_hand_block_stack.py:620-635]()

## Reward Mechanisms

### Common Reward Structure

Object manipulation tasks implement multi-component reward functions balancing task success with manipulation quality:

```mermaid
graph TB
    TotalReward["Total Reward"] --> TaskReward["Task-Specific Reward"]
    TotalReward --> ContactReward["Contact Quality Reward"] 
    TotalReward --> ActionPenalty["Action Penalty"]
    
    TaskReward --> PoseDistance["Pose Distance<br/>torch.norm(target_pos - object_pos)"]
    TaskReward --> RotationAlign["Rotation Alignment<br/>quat_mul(object_rot, quat_conjugate(target_rot))"]
    
    ContactReward --> HandProximity["Hand-Object Proximity<br/>Exponential distance rewards"]
    ContactReward --> FingertipContact["Fingertip Contact Forces<br/>Force sensor feedback"]
    
    ActionPenalty --> ActionSmooth["Action Smoothness<br/>L2 penalty on action magnitude"]
```

### Task-Specific Reward Examples

**Bottle Cap Opening:**
```python
# Contact rewards for proper grasping
right_hand_dist_rew = torch.exp(-10 * right_hand_finger_dist)
left_hand_dist_rew = torch.exp(-10 * left_hand_finger_dist)

# Success reward for cap separation
up_rew = torch.where(right_hand_finger_dist <= 0.3, 
                    torch.norm(bottle_cap_up - bottle_pos, p=2, dim=-1) * 30, up_rew)

reward = 2.0 - right_hand_dist_rew - left_hand_dist_rew + up_rew
```

**Scissors Opening:**
```python
# Angle-based success reward
up_rew = torch.where(right_hand_finger_dist < 0.7,
                torch.where(left_hand_finger_dist < 0.7,
                    (0.59 + object_dof_pos[:, 0]) * 5, up_rew), up_rew)

reward = 2 + up_rew - right_hand_dist_rew - left_hand_dist_rew
```

Sources: [docs/environments.md:447-465](), [docs/environments.md:607-624]()

---

# Page: Spatial Coordination Tasks

# Spatial Coordination Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bidexhands/tasks/shadow_hand_lift_underarm.py](bidexhands/tasks/shadow_hand_lift_underarm.py)
- [docs/environments.md](docs/environments.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the spatial coordination tasks in the Bi-DexHands framework, which require precise coordination between two dexterous hands to manipulate objects through 3D space. These tasks involve dynamic object interaction, throwing, catching, and lifting operations where both hands must work together spatially and temporally.

For object manipulation tasks involving direct object interaction, see [Object Manipulation Tasks](#4.1). For environmental interaction tasks, see [Environmental Interaction Tasks](#4.3).

## Overview

Spatial coordination tasks represent the most challenging category of bimanual manipulation scenarios in the framework. Unlike simple object manipulation, these tasks require the hands to coordinate their movements through space, often involving objects that are temporarily airborne or require synchronized lifting operations.

These tasks are characterized by:
- **Movable hand bases** with 52-dimensional action spaces (vs 40 for fixed-base tasks)
- **Dynamic object trajectories** requiring predictive coordination
- **Temporal synchronization** between left and right hand movements
- **3D spatial reasoning** for catch and throw operations

## Task Categories

### Catching and Throwing Tasks

The framework implements several variants of catch-and-throw coordination:

```mermaid
graph TD
    SpatialCoord["Spatial Coordination Tasks"]
    
    SpatialCoord --> CatchThrow["Catch & Throw Tasks"]
    SpatialCoord --> Lifting["Lifting Tasks"]
    
    CatchThrow --> CatchUnder["ShadowHandCatchUnderarm"]
    CatchThrow --> CatchOver["ShadowHandCatchOver2Underarm"]
    CatchThrow --> CatchAbreast["ShadowHandCatchAbreast"]
    CatchThrow --> TwoCatch["ShadowHandTwoCatchUnderarm"]
    
    Lifting --> LiftUnder["ShadowHandLiftUnderarm"]
    
    CatchUnder --> CatchUnderObs["422 obs dims"]
    CatchOver --> CatchOverObs["422 obs dims"]
    CatchAbreast --> CatchAbreastObs["422 obs dims"]
    TwoCatch --> TwoCatchObs["446 obs dims"]
    LiftUnder --> LiftUnderObs["428 obs dims"]
    
    CatchUnder --> Actions52["52 actions"]
    CatchOver --> Actions52
    CatchAbreast --> Actions52
    TwoCatch --> Actions52
    LiftUnder --> Actions52
```

**Sources:** [docs/environments.md:65-238]()

| Task | Description | Key Challenge |
|------|-------------|---------------|
| `ShadowHandCatchUnderarm` | Palm-up catching between hands | Object trajectory prediction |
| `ShadowHandCatchOver2Underarm` | Vertical to horizontal hand transfer | Mixed hand orientations |
| `ShadowHandCatchAbreast` | Side-by-side hand passing | Same-person coordination |
| `ShadowHandTwoCatchUnderarm` | Dual object coordination | Simultaneous tracking |

### Lifting Tasks

The `ShadowHandLiftUnderarm` task represents coordinated lifting operations where both hands must grasp specific handles and lift objects to target positions.

**Sources:** [docs/environments.md:240-288](), [bidexhands/tasks/shadow_hand_lift_underarm.py:23-59]()

## Action and Observation Spaces

### Action Space Structure

All spatial coordination tasks use the expanded 52-dimensional action space:

```mermaid
graph LR
    Actions52["52-Dimensional Actions"]
    
    Actions52 --> RightHand["Right Hand Actions"]
    Actions52 --> LeftHand["Left Hand Actions"]
    
    RightHand --> RightJoints["Indices 0-19: Joint Actuators"]
    RightHand --> RightTrans["Indices 20-22: Base Translation"]
    RightHand --> RightRot["Indices 23-25: Base Rotation"]
    
    LeftHand --> LeftJoints["Indices 26-45: Joint Actuators"]
    LeftHand --> LeftTrans["Indices 46-48: Base Translation"]
    LeftHand --> LeftRot["Indices 49-51: Base Rotation"]
```

**Sources:** [docs/environments.md:81-91](), [bidexhands/tasks/shadow_hand_lift_underarm.py:1040-1101]()

### Observation Space Components

The observation space varies by task but follows a consistent structure:

| Component | Dimensions | Description |
|-----------|------------|-------------|
| Right hand state | 199 | DOF positions, velocities, forces, fingertip states |
| Left hand state | 199 | DOF positions, velocities, forces, fingertip states |
| Object state | 13-24 | Position, rotation, velocities, handle positions |
| Goal state | 4-11 | Target positions and orientations |

**Sources:** [docs/environments.md:9-27](), [bidexhands/tasks/shadow_hand_lift_underarm.py:702-783]()

## Reward Mechanisms

### Distance-Based Rewards

Spatial coordination tasks use multi-component reward functions that balance:

```mermaid
graph TD
    Reward["Total Reward"]
    
    Reward --> HandObj["Hand-Object Distance"]
    Reward --> ObjGoal["Object-Goal Distance"]
    Reward --> ActionPen["Action Penalty"]
    Reward --> Success["Success Bonus"]
    
    HandObj --> RightDist["Right Hand Distance"]
    HandObj --> LeftDist["Left Hand Distance"]
    
    ObjGoal --> PosDist["Position Distance"]
    ObjGoal --> RotDist["Rotation Distance"]
    
    Success --> Grasp["Grasp Success"]
    Success --> Lift["Lift Success"]
    Success --> Catch["Catch Success"]
```

**Sources:** [docs/environments.md:271-287](), [bidexhands/tasks/shadow_hand_lift_underarm.py:1247-1356]()

### Lift Task Reward Example

The `ShadowHandLiftUnderarm` task implements a three-component reward:

```python
# Distance rewards for hand-handle alignment
right_hand_dist = torch.norm(pot_right_handle_pos - right_hand_pos, p=2, dim=-1)
left_hand_dist = torch.norm(pot_left_handle_pos - left_hand_pos, p=2, dim=-1)

# Lifting bonus when both hands are close to handles
up_rew = torch.where(right_hand_dist < 0.08,
                    torch.where(left_hand_dist < 0.08,
                                3*(0.385 - goal_dist), up_rew), up_rew)

reward = 0.2 - right_hand_dist_rew - left_hand_dist_rew + up_rew
```

**Sources:** [docs/environments.md:273-287](), [bidexhands/tasks/shadow_hand_lift_underarm.py:1331-1337]()

## Implementation Architecture

### Task Inheritance Structure

```mermaid
graph TD
    BaseTask["BaseTask"]
    MultiVec["MultiVecTaskPython"]
    
    BaseTask --> LiftUnderarm["ShadowHandLiftUnderarm"]
    BaseTask --> CatchUnderarm["ShadowHandCatchUnderarm"]
    BaseTask --> CatchOver["ShadowHandCatchOver2Underarm"]
    BaseTask --> CatchAbreast["ShadowHandCatchAbreast"]
    BaseTask --> TwoCatch["ShadowHandTwoCatchUnderarm"]
    
    MultiVec --> BaseTask
    
    LiftUnderarm --> CreateSim["create_sim()"]
    LiftUnderarm --> ComputeObs["compute_observations()"]
    LiftUnderarm --> ComputeRew["compute_reward()"]
    LiftUnderarm --> Reset["reset()"]
    LiftUnderarm --> PrePhysics["pre_physics_step()"]
    LiftUnderarm --> PostPhysics["post_physics_step()"]
```

**Sources:** [bidexhands/tasks/shadow_hand_lift_underarm.py:23-184]()

### Physics and Observation Processing

The spatial coordination tasks implement sophisticated physics processing:

```mermaid
graph LR
    PhysicsStep["Physics Step"]
    
    PhysicsStep --> PrePhysics["pre_physics_step()"]
    PhysicsStep --> SimStep["Isaac Gym Simulation"]
    PhysicsStep --> PostPhysics["post_physics_step()"]
    
    PrePhysics --> ActionProc["Action Processing"]
    PrePhysics --> Reset["Environment Reset"]
    PrePhysics --> ForceApp["Force Application"]
    
    PostPhysics --> ObsComp["Observation Computation"]
    PostPhysics --> RewComp["Reward Computation"]
    PostPhysics --> DebugViz["Debug Visualization"]
    
    ObsComp --> FullState["Full State Obs"]
    ObsComp --> PointCloud["Point Cloud Obs"]
```

**Sources:** [bidexhands/tasks/shadow_hand_lift_underarm.py:1040-1174]()

### Object Handle Computation

For tasks like lifting, the framework computes handle positions dynamically:

```python
# Right handle position calculation
self.pot_right_handle_pos = self.object_pos + quat_apply(
    self.object_rot, 
    to_torch([0, 1, 0], device=self.device).repeat(self.num_envs, 1) * 0.15
)
self.pot_right_handle_pos = self.pot_right_handle_pos + quat_apply(
    self.object_rot, 
    to_torch([0, 0, 1], device=self.device).repeat(self.num_envs, 1) * 0.06
)
```

**Sources:** [bidexhands/tasks/shadow_hand_lift_underarm.py:670-673]()

## Configuration and Usage

### Task Registration

Spatial coordination tasks are registered through the task parsing system:

| Task Command | Class Name | Action Space |
|--------------|------------|--------------|
| `ShadowHandCatchUnderarm` | `ShadowHandCatchUnderarm` | 52 |
| `ShadowHandCatchOver2Underarm` | `ShadowHandCatchOver2Underarm` | 52 |
| `ShadowHandCatchAbreast` | `ShadowHandCatchAbreast` | 52 |
| `ShadowHandTwoCatchUnderarm` | `ShadowHandTwoCatchUnderarm` | 52 |
| `ShadowHandLiftUnderarm` | `ShadowHandLiftUnderarm` | 52 |

**Sources:** [docs/environments.md:68-243]()

### Multi-Agent Configuration

These tasks support multi-agent training where each hand is treated as a separate agent:

```python
if self.is_multi_agent:
    self.num_agents = 2
    self.cfg["env"]["numActions"] = 26  # Per agent
else:
    self.num_agents = 1
    self.cfg["env"]["numActions"] = 52  # Total
```

**Sources:** [bidexhands/tasks/shadow_hand_lift_underarm.py:164-170]()

---

# Page: Environmental Interaction Tasks

# Environmental Interaction Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bidexhands/tasks/shadow_hand_catch_underarm.py](bidexhands/tasks/shadow_hand_catch_underarm.py)
- [bidexhands/tasks/shadow_hand_door_close_inward.py](bidexhands/tasks/shadow_hand_door_close_inward.py)
- [bidexhands/tasks/shadow_hand_door_close_outward.py](bidexhands/tasks/shadow_hand_door_close_outward.py)
- [bidexhands/tasks/shadow_hand_door_open_inward.py](bidexhands/tasks/shadow_hand_door_open_inward.py)
- [bidexhands/tasks/shadow_hand_door_open_outward.py](bidexhands/tasks/shadow_hand_door_open_outward.py)
- [bidexhands/tasks/shadow_hand_grasp_and_place.py](bidexhands/tasks/shadow_hand_grasp_and_place.py)
- [bidexhands/tasks/shadow_hand_kettle.py](bidexhands/tasks/shadow_hand_kettle.py)
- [docs/environments.md](docs/environments.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document covers bimanual manipulation tasks that involve interaction with environmental objects and complex multi-object scenarios in the Bi-DexHands framework. These tasks require the hands to manipulate objects that are part of the environment structure, such as doors, kettles, and complex placement scenarios. For tasks involving direct object manipulation like handover and bottle opening, see [Object Manipulation Tasks](#4.1). For tasks requiring spatial coordination between hands like catching and throwing, see [Spatial Coordination Tasks](#4.2).

Environmental interaction tasks are characterized by:
- Interaction with fixed or semi-fixed environmental elements
- Complex multi-step manipulation sequences
- Realistic daily-life scenarios requiring sophisticated coordination
- Integration of multiple objects with different physical properties

## Task Classification and Implementation

### Environmental Interaction Task Hierarchy

```mermaid
graph TB
    BaseTask["BaseTask<br/>(base_task.py)"] --> EnvTasks["Environmental Interaction Tasks"]
    
    EnvTasks --> DoorTasks["Door Manipulation"]
    EnvTasks --> FluidTasks["Fluid Manipulation"] 
    EnvTasks --> PlacementTasks["Complex Placement"]
    
    DoorTasks --> DoorOpenOut["ShadowHandDoorOpenOutward"]
    DoorTasks --> DoorCloseOut["ShadowHandDoorCloseOutward"]
    DoorTasks --> DoorOpenIn["ShadowHandDoorOpenInward"]
    DoorTasks --> DoorCloseIn["ShadowHandDoorCloseInward"]
    
    FluidTasks --> Kettle["ShadowHandKettle"]
    
    PlacementTasks --> GraspPlace["ShadowHandGraspAndPlace"]
    
    DoorOpenOut --> DoorAsset["mjcf/door/mobility.urdf"]
    DoorCloseOut --> DoorAsset
    DoorOpenIn --> DoorAsset
    DoorCloseIn --> DoorAsset
    
    Kettle --> KettleAsset["mjcf/kettle/mobility.urdf"]
    Kettle --> BucketAsset["mjcf/bucket/100454/mobility.urdf"]
    
    GraspPlace --> BucketAsset
    GraspPlace --> BlockAsset["urdf/objects/cube_multicolor.urdf"]
```

Sources: [bidexhands/tasks/shadow_hand_door_open_outward.py:23-58](), [bidexhands/tasks/shadow_hand_kettle.py:23-59](), [bidexhands/tasks/shadow_hand_grasp_and_place.py:23-57]()

### Task Complexity and Action Spaces

| Task Type | Class Name | Action Space | Object DOFs | Complexity |
|-----------|------------|--------------|-------------|------------|
| Door Open Outward | `ShadowHandDoorOpenOutward` | 52 (push-based) | 4 door DOFs | Medium |
| Door Close Inward | `ShadowHandDoorCloseInward` | 52 (push-based) | 4 door DOFs | Medium |
| Door Open Inward | `ShadowHandDoorOpenInward` | 52 (grasp-based) | 4 door DOFs | High |
| Door Close Outward | `ShadowHandDoorCloseOutward` | 52 (grasp-based) | 4 door DOFs | High |
| Kettle Pouring | `ShadowHandKettle` | 52 | Variable | High |
| Grasp and Place | `ShadowHandGraspAndPlace` | 52 | Variable | High |

Sources: [docs/environments.md:290-415]()

## Door Manipulation Tasks

Door manipulation tasks represent a fundamental class of environmental interaction requiring coordinated bimanual manipulation of articulated environmental objects.

### Door Task Implementation Pattern

```mermaid
graph TB
    DoorInit["Door Task Initialization"] --> AssetLoad["Load Door Asset<br/>mjcf/door/mobility.urdf"]
    AssetLoad --> PoseSetup["Setup Initial Poses"]
    PoseSetup --> Reward["Configure Reward Components"]
    
    Reward --> HandDist["Hand-to-Handle Distance"]
    Reward --> FingerDist["Finger-to-Handle Distance"] 
    Reward --> DoorAngle["Door Opening Angle"]
    
    subgraph "Hand Positioning"
        RightHand["Right Hand: (0.55, 0.2, 0.6)"]
        LeftHand["Left Hand: (0.55, -0.2, 0.6)"]
    end
    
    subgraph "Handle Tracking"
        RightHandle["door_right_handle_pos"]
        LeftHandle["door_left_handle_pos"]
    end
    
    PoseSetup --> RightHand
    PoseSetup --> LeftHand
    FingerDist --> RightHandle
    FingerDist --> LeftHandle
```

Sources: [bidexhands/tasks/shadow_hand_door_open_outward.py:428-458](), [bidexhands/tasks/shadow_hand_door_close_inward.py:428-458]()

### Door Opening Strategies

The framework implements two distinct manipulation strategies:

**Push-Based Tasks** (`DoorOpenOutward`, `DoorCloseInward`):
- Simpler manipulation requiring only pushing motions
- Reward focuses on finger proximity to handles
- Lower complexity due to lack of grasping requirement

**Grasp-Based Tasks** (`DoorOpenInward`, `DoorCloseOutward`):
- Complex manipulation requiring handle grasping and pulling
- Higher difficulty due to coordinated grasp and manipulation
- Enhanced reward structure for grasp stability

### Door Reward Structure

All door tasks use a three-component reward system implemented in the `compute_hand_reward` function:

```mermaid
graph LR
    TotalReward["Total Reward"] --> Component1["Hand Distance Penalty<br/>-right_hand_dist_rew"]
    TotalReward --> Component2["Hand Distance Penalty<br/>-left_hand_dist_rew"] 
    TotalReward --> Component3["Success Bonus<br/>+up_rew"]
    
    Component3 --> Condition["Both hands < 0.5 distance"]
    Condition --> DoorAction["Door Opening/Closing Progress"]
    
    DoorAction --> OpenReward["torch.abs(door_right_handle_pos[:, 1] - door_left_handle_pos[:, 1]) * 2"]
    DoorAction --> CloseReward["1 - torch.abs(door_right_handle_pos[:, 1] - door_left_handle_pos[:, 1]) * 2"]
```

Sources: [docs/environments.md:319-350](), [docs/environments.md:381-414]()

## Kettle Pouring Task

The `ShadowHandKettle` task implements a complex fluid manipulation scenario requiring coordination between kettle handling and bucket positioning.

### Kettle Task Architecture

```mermaid
graph TB
    KettleTask["ShadowHandKettle"] --> MultiObject["Multi-Object Setup"]
    MultiObject --> KettleObj["Kettle Object<br/>mjcf/kettle/mobility.urdf"]
    MultiObject --> BucketObj["Bucket Object<br/>mjcf/bucket/100454/mobility.urdf"]
    MultiObject --> WaterSim["Water Simulation<br/>Small Ball Particles"]
    
    KettleTask --> Coordination["Bimanual Coordination"]
    Coordination --> KettleHand["Hand 1: Kettle Manipulation"]
    Coordination --> BucketHand["Hand 2: Bucket Positioning"]
    
    KettleTask --> Physics["Physics Simulation"]
    Physics --> ParticleCount["4x4x4 = 64 ball particles"]
    Physics --> FluidDynamics["Particle-based fluid simulation"]
    
    KettleHand --> KettleGrasp["Grasp kettle handle"]
    KettleHand --> PourMotion["Execute pouring motion"]
    BucketHand --> BucketPos["Position bucket to catch water"]
```

Sources: [bidexhands/tasks/shadow_hand_kettle.py:25-29](), [bidexhands/tasks/shadow_hand_kettle.py:301-302](), [bidexhands/tasks/shadow_hand_kettle.py:483-484]()

### Water Simulation Implementation

The kettle task uses a particle-based approach to simulate water pouring:

- **Ball Assets**: Created using `self.gym.create_sphere(self.sim, 0.005, gymapi.AssetOptions())`
- **Particle Grid**: 4×4×4 arrangement totaling 64 particles
- **Physics Properties**: Standard rigid body dynamics with collision detection

Sources: [bidexhands/tasks/shadow_hand_kettle.py:301](), [bidexhands/tasks/shadow_hand_kettle.py:483-484]()

## Grasp and Place Task

The `ShadowHandGraspAndPlace` task represents complex manipulation sequences involving object transfer between different locations.

### Grasp and Place Components

```mermaid
graph TB
    GraspPlace["ShadowHandGraspAndPlace"] --> ObjectSetup["Multi-Object Environment"]
    ObjectSetup --> MainObject["Primary Object<br/>Configurable type"]
    ObjectSetup --> Bucket["Target Bucket<br/>mjcf/bucket/100454/mobility.urdf"]
    ObjectSetup --> SecondBlock["Secondary Block<br/>cube_multicolor1.urdf"]
    
    GraspPlace --> ManipSequence["Manipulation Sequence"]
    ManipSequence --> Phase1["Phase 1: Object Acquisition"]
    ManipSequence --> Phase2["Phase 2: Transport"]
    ManipSequence --> Phase3["Phase 3: Precise Placement"]
    
    Phase1 --> DualGrasp["Coordinated dual-hand grasping"]
    Phase2 --> Coordination["Maintain grasp during transport"]
    Phase3 --> Release["Controlled release into bucket"]
    
    GraspPlace --> RewardStructure["Complex Reward Structure"]
    RewardStructure --> GraspReward["Grasp quality assessment"]
    RewardStructure --> TransportReward["Transport efficiency"]
    RewardStructure --> PlacementReward["Placement accuracy"]
```

Sources: [bidexhands/tasks/shadow_hand_grasp_and_place.py:25-27](), [bidexhands/tasks/shadow_hand_grasp_and_place.py:389-390](), [bidexhands/tasks/shadow_hand_grasp_and_place.py:436-438]()

### Object Configuration and Placement

The task supports multiple object types through the `asset_files_dict` configuration:

- **Block Objects**: `"urdf/objects/cube_multicolor.urdf"`
- **Organic Objects**: `"mjcf/open_ai_assets/hand/egg.xml"`
- **Tool Objects**: `"mjcf/open_ai_assets/hand/pen.xml"`
- **Container Objects**: `"mjcf/bucket/100454/mobility.urdf"`

Initial positioning uses strategic placement to encourage specific manipulation strategies:

- **Primary Object**: `(0.0, 0.2, 0.6)` - accessible to right hand
- **Secondary Block**: `(0.0, -0.2, 0.6)` - accessible to left hand  
- **Target Bucket**: Positioned to require coordinated transport

Sources: [bidexhands/tasks/shadow_hand_grasp_and_place.py:114-125](), [bidexhands/tasks/shadow_hand_grasp_and_place.py:431-438]()

## Common Implementation Patterns

### Observation Space Structure

All environmental interaction tasks follow a consistent 417-dimension observation space pattern:

```mermaid
graph TB
    ObsSpace["Observation Space (417 dims)"] --> HandState["Dual Hand State (0-397)"]
    ObsSpace --> ObjectState["Object State (398-404)"]  
    ObsSpace --> Dynamics["Object Dynamics (405-410)"]
    ObsSpace --> Goal["Goal Information (411-417)"]
    ObsSpace --> Additional["Task-Specific Extensions"]
    
    HandState --> RightHand["Right Hand: positions, velocities, forces"]
    HandState --> LeftHand["Left Hand: positions, velocities, forces"]
    
    ObjectState --> ObjPose["Object pose (7 dims)"]
    Dynamics --> LinearVel["Linear velocity (3 dims)"]
    Dynamics --> AngularVel["Angular velocity (3 dims)"]
    
    Additional --> HandlePos["Handle positions (door tasks)"]
    Additional --> BucketInfo["Bucket state (kettle/grasp tasks)"]
```

Sources: [docs/environments.md:295-307](), [docs/environments.md:357-369](), [docs/environments.md:422-427]()

### Asset Loading and Configuration

Environmental tasks utilize complex asset configurations with articulated objects:

```mermaid
graph TB
    AssetConfig["Asset Configuration"] --> Options["AssetOptions Setup"]
    Options --> Physics["Physics Properties"]
    Options --> Mesh["Mesh Properties"] 
    Options --> DOF["DOF Configuration"]
    
    Physics --> Density["density = 500"]
    Physics --> Gravity["disable_gravity = True/False"]
    Physics --> BaseLink["fix_base_link = True/False"]
    
    Mesh --> Materials["use_mesh_materials = True"]
    Mesh --> Normals["mesh_normal_mode = COMPUTE_PER_VERTEX"]
    Mesh --> VHACD["vhacd_enabled = True"]
    
    DOF --> DriveMode["default_dof_drive_mode = DOF_MODE_NONE"]
    DOF --> Resolution["vhacd_params.resolution = 100000-400000"]
```

Sources: [bidexhands/tasks/shadow_hand_door_open_outward.py:382-393](), [bidexhands/tasks/shadow_hand_kettle.py:380-392](), [bidexhands/tasks/shadow_hand_grasp_and_place.py:374-386]()

---

# Page: RL Algorithms

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [assets/image_folder/quick_demo3.gif](assets/image_folder/quick_demo3.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This page provides an overview of the reinforcement learning algorithms supported in the Bi-DexHands framework. It covers single-agent RL, multi-agent RL, multi-task RL, and meta-learning algorithms that can be used to train dexterous manipulation policies for bimanual tasks.

For information about the task environments these algorithms can be applied to, see [Task Environments](#4). For details on how to customize and extend the framework, see [Customization and Extension](#6).

## Algorithm Overview

Bi-DexHands supports a comprehensive set of reinforcement learning algorithms across different categories, enabling research on complex dexterous manipulation tasks. The framework is designed to efficiently leverage GPU acceleration through Isaac Gym, allowing for high-throughput training with thousands of parallel environments.

```mermaid
flowchart TD
    subgraph "Algorithm Categories"
        SARL["Single-Agent RL"]
        MARL["Multi-Agent RL"]
        MTRL["Multi-Task RL"]
        MetaRL["Meta RL"]
        OfflineRL["Offline RL"]
        RLGames["RL Games Integration"]
    end

    subgraph "Single-Agent Algorithms"
        PPO["PPO
        Proximal Policy Optimization"]
        TRPO["TRPO
        Trust Region Policy Optimization"]
        TD3["TD3
        Twin Delayed DDPG"]
        SAC["SAC
        Soft Actor-Critic"]
        DDPG["DDPG
        Deep Deterministic Policy Gradient"]
    end

    subgraph "Multi-Agent Algorithms"
        HAPPO["HAPPO
        Heterogeneous-Agent PPO"]
        HATRPO["HATRPO
        Heterogeneous-Agent TRPO"]
        MAPPO["MAPPO
        Multi-Agent PPO"]
        IPPO["IPPO
        Independent PPO"]
        MADDPG["MADDPG
        Multi-Agent DDPG"]
    end

    subgraph "Multi-Task Algorithms"
        MTPPO["MTPPO
        Multi-Task PPO"]
        MTTRPO["MTTRPO
        Multi-Task TRPO"]
        MTSAC["MTSAC
        Multi-Task SAC"]
    end

    subgraph "Meta-Learning Algorithms"
        ProMP["ProMP
        Proximal Meta-Policy Search"]
    end

    SARL --> PPO
    SARL --> TRPO
    SARL --> TD3
    SARL --> SAC
    SARL --> DDPG
    
    MARL --> HAPPO
    MARL --> HATRPO
    MARL --> MAPPO
    MARL --> IPPO
    MARL --> MADDPG
    
    MTRL --> MTPPO
    MTRL --> MTTRPO
    MTRL --> MTSAC
    
    MetaRL --> ProMP
    
    style SARL fill:#f9f9f9
    style MARL fill:#f9f9f9
    style MTRL fill:#f9f9f9
    style MetaRL fill:#f9f9f9
    style OfflineRL fill:#f9f9f9
    style RLGames fill:#f9f9f9
```

Sources: [README.md:146-179](). [README.md:170-179]().

## Algorithm Selection and Training

The framework provides a unified interface for selecting and training with different algorithms through command-line arguments. The main entry point is the `train.py` script, which routes to the appropriate algorithm implementation based on the specified algorithm type.

```mermaid
flowchart TD
    CLI["Command Line Interface
    --task --algo"]
    
    subgraph "Algorithm Selection"
        Router{"Algorithm Type?"}
        ProcessSARL["process_sarl()
        Single-Agent RL"]
        ProcessMARL["process_marl()
        Multi-Agent RL"]
        ProcessMTRL["process_mtrl()
        Multi-Task RL"]
        ProcessMeta["process_metarl()
        Meta RL"]
        ProcessOffline["process_offrl()
        Offline RL"]
        RLGamesRoute["train_rlgames.py
        RL Games Integration"]
    end
    
    subgraph "Training Loop"
        EnvSetup["Environment Setup
        parse_task.py"]
        DataCollection["Experience Collection"]
        PolicyUpdate["Policy Updates"]
        ModelSave["Model Checkpointing"]
    end
    
    CLI --> Router
    
    Router -->|SARL| ProcessSARL
    Router -->|MARL| ProcessMARL
    Router -->|MTRL| ProcessMTRL
    Router -->|Meta| ProcessMeta
    Router -->|Offline| ProcessOffline
    Router -->|rl_games| RLGamesRoute
    
    ProcessSARL --> EnvSetup
    ProcessMARL --> EnvSetup
    ProcessMTRL --> EnvSetup
    ProcessMeta --> EnvSetup
    ProcessOffline --> EnvSetup
    RLGamesRoute --> EnvSetup
    
    EnvSetup --> DataCollection
    DataCollection --> PolicyUpdate
    PolicyUpdate --> ModelSave
    ModelSave --> DataCollection
```

Sources: [README.md:128-145](). [bidexhands/train_rlgames.py:32-72]().

### Training Examples

To train a policy using a specific algorithm, you can use the command-line interface. For example, to train a policy for the ShadowHandOver task using PPO:

```bash
python train.py --task=ShadowHandOver --algo=ppo
```

For multi-agent algorithms like HAPPO:

```bash
python train.py --task=ShadowHandOver --algo=happo
```

For multi-task or meta-learning algorithms:

```bash
python train.py --task=ShadowHandMetaMT4 --algo=mtppo
```

Sources: [README.md:132-168]().

## Single-Agent RL Algorithms

Single-agent reinforcement learning algorithms treat the entire control problem as a single policy controlling all degrees of freedom. In the context of dexterous hands, this means one policy controls all joints of both hands.

### PPO (Proximal Policy Optimization)

PPO is a policy gradient method that uses a clipped surrogate objective to ensure stable policy updates. It alternates between collecting experience and optimizing the policy using the collected data.

Key features:
- Clipped surrogate objective to prevent too large policy updates
- Value function loss for critic training
- Entropy bonus for exploration
- Multiple epochs of optimization on the same data batch

### TRPO (Trust Region Policy Optimization)

TRPO is a policy optimization algorithm that uses a constraint on the KL divergence between the old and new policies to ensure stable updates. It typically requires more computation per update than PPO but can be more sample-efficient.

Key features:
- KL-constrained policy updates
- Natural gradient descent for policy optimization
- Line search to ensure improvement of the surrogate objective

### SAC (Soft Actor-Critic)

SAC is an off-policy actor-critic algorithm that incorporates entropy maximization to encourage exploration. It learns a stochastic policy and uses two Q-functions to mitigate overestimation bias.

Key features:
- Maximum entropy reinforcement learning
- Twin Q-functions to reduce overestimation bias
- Automatic entropy tuning
- Experience replay buffer

### TD3 (Twin Delayed DDPG)

TD3 is an off-policy algorithm that addresses function approximation errors in DDPG by using twin critics, delayed policy updates, and target policy smoothing.

Key features:
- Twin critics to reduce overestimation bias
- Delayed policy updates
- Target policy smoothing
- Experience replay buffer

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy actor-critic algorithm that learns deterministic policies in continuous action spaces. It uses experience replay and target networks to stabilize learning.

Key features:
- Deterministic policy gradient
- Experience replay buffer
- Target networks with soft updates
- Exploration noise added to actions

Sources: [README.md:146-152]().

## Multi-Agent RL Algorithms

Multi-agent reinforcement learning algorithms treat each hand (or even individual fingers) as separate agents that need to coordinate to solve the task. This approach can be particularly effective for bimanual manipulation tasks that require coordination between hands.

### HAPPO (Heterogeneous-Agent Proximal Policy Optimization)

HAPPO extends PPO to the multi-agent setting with heterogeneous agents. It uses a centralized value function and decentralized policies, with a sequential policy update scheme that ensures monotonic improvement.

Key features:
- Sequential policy updates for heterogeneous agents
- Centralized value function
- Decentralized policies
- Monotonic improvement guarantee

### HATRPO (Heterogeneous-Agent Trust Region Policy Optimization)

HATRPO applies the trust region constraint of TRPO to multi-agent settings with heterogeneous agents. Like HAPPO, it uses a sequential update scheme to ensure monotonic improvement.

Key features:
- Trust region constraints for stable updates
- Sequential policy updates for heterogeneous agents
- Centralized value function
- Decentralized policies

### MAPPO (Multi-Agent Proximal Policy Optimization)

MAPPO is a multi-agent extension of PPO that uses centralized training with decentralized execution. Each agent has its own policy, but the value function can use global information during training.

Key features:
- Centralized value function
- Decentralized policies
- Parallel policy updates
- Shared experience collection

### IPPO (Independent Proximal Policy Optimization)

IPPO applies PPO independently to each agent, without explicit coordination mechanisms. Each agent treats other agents as part of the environment.

Key features:
- Fully decentralized training
- Independent value functions and policies
- No explicit coordination mechanism
- Simple implementation

### MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent settings by using centralized training with decentralized execution. Each agent has its own policy and critic, but the critic can use global information during training.

Key features:
- Centralized critics with full observation
- Decentralized policies
- Experience replay buffer
- Target networks with soft updates

Sources: [README.md:154-160]().

## Multi-Task RL Algorithms

Multi-task reinforcement learning algorithms learn a single policy that can perform multiple related tasks. In Bi-DexHands, this can involve manipulating different objects or performing different manipulation skills.

### MTPPO (Multi-Task Proximal Policy Optimization)

MTPPO extends PPO to the multi-task setting by sharing parameters across tasks while maintaining task-specific value functions.

Key features:
- Shared policy network across tasks
- Task-specific value functions
- Task identifiers as part of the observation
- Balanced sampling across tasks

### MTTRPO (Multi-Task Trust Region Policy Optimization)

MTTRPO applies TRPO to multi-task learning, using trust region constraints to ensure stable updates across all tasks.

Key features:
- Trust region constraints for stable updates
- Shared policy network across tasks
- Task-specific value functions
- KL divergence constraints per task

### MTSAC (Multi-Task Soft Actor-Critic)

MTSAC extends SAC to multi-task learning, using entropy maximization to encourage exploration across all tasks.

Key features:
- Maximum entropy reinforcement learning
- Shared policy and Q-functions across tasks
- Task identifiers as part of the observation
- Automatic entropy tuning per task

Sources: [README.md:170-174]().

## Meta-Learning Algorithms

Meta-learning algorithms aim to learn policies that can quickly adapt to new tasks with minimal additional training. In Bi-DexHands, this can involve adapting to new objects or manipulation scenarios.

### ProMP (Proximal Meta-Policy Search)

ProMP is a meta-learning algorithm that extends PPO to the meta-learning setting. It learns a meta-policy that can quickly adapt to new tasks through gradient-based adaptation.

Key features:
- Meta-policy for initialization
- Fast adaptation through gradient steps
- Trust region constraints for stable meta-updates
- Task distribution sampling

Sources: [README.md:176-178]().

## RL Games Integration

Bi-DexHands also supports integration with the RL Games library, which provides additional reinforcement learning implementations. This integration is accessed through the `train_rlgames.py` script.

```mermaid
flowchart TD
    CLI["Command Line Interface
    --task --algo"]
    
    subgraph "RL Games Integration"
        Config["Load Configuration
        cfg/{algo}/ppo_continuous.yaml"]
        EnvSetup["Environment Setup
        parse_task.py"]
        RLGRunner["RL Games Runner
        Runner class"]
        Training["Training Loop
        rl_games implementation"]
    end
    
    CLI --> Config
    Config --> EnvSetup
    EnvSetup --> RLGRunner
    RLGRunner --> Training
```

Currently supported algorithms through RL Games:
- PPO (Proximal Policy Optimization)
- PPO with LSTM (for memory-based policies)

Example usage:

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo
```

Sources: [README.md:481-497](). [bidexhands/train_rlgames.py:32-72]().

## Gym-Like API and Algorithm Implementation

Bi-DexHands provides a Gym-like API for interacting with the environments, which is used by all the reinforcement learning algorithms. The `MultiVecTaskPython` class serves as the interface between the algorithms and the Isaac Gym environments.

```mermaid
flowchart TD
    subgraph "Environment Interface"
        MultiVecTask["MultiVecTask
        Base class"]
        MultiVecTaskPython["MultiVecTaskPython
        Gym-like wrapper"]
        EnvState["get_state()
        Environment state"]
        Step["step(actions)
        Execute actions"]
        Reset["reset()
        Reset environment"]
    end
    
    subgraph "Algorithm Implementation"
        Trainer["Algorithm Trainer
        e.g., HAPPO_Trainer"]
        Policy["Policy Network
        e.g., HAPPO_Policy"]
        Buffer["Experience Buffer
        Store transitions"]
        Compute["compute()
        Calculate returns"]
        Train["train()
        Update networks"]
    end
    
    MultiVecTask --> MultiVecTaskPython
    MultiVecTaskPython --> EnvState
    MultiVecTaskPython --> Step
    MultiVecTaskPython --> Reset
    
    Step --> Buffer
    Buffer --> Compute
    Compute --> Train
    Train --> Policy
    Policy --> Step
```

The algorithm implementations follow a common structure:
1. Initialize the environment and policy networks
2. Collect experience by interacting with the environment
3. Store transitions in a buffer
4. Compute returns and advantages
5. Update the policy and value networks
6. Repeat steps 2-5 until convergence

Sources: [README.md:182-233](). [README.md:234-283]().

## Testing and Evaluation

After training, models can be evaluated using the `--test` flag along with the `--model_dir` argument to specify the path to the trained model.

For single-agent RL:

```bash
python train.py --task=ShadowHandOver --algo=ppo --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt --test
```

For multi-agent RL:

```bash
python train.py --task=ShadowHandOver --algo=happo --model_dir=logs/shadow_hand_over/happo/models_seed0 --test
```

Sources: [README.md:285-301]().

## Performance Benchmarks

The framework provides benchmark results for various algorithms on different tasks. These benchmarks can be used to compare the performance of different algorithms and to validate new implementations.

| Algorithm | Training Throughput | Sample Efficiency | Success Rate |
|-----------|---------------------|-------------------|--------------|
| PPO       | High (40,000+ FPS)  | Medium            | Task-dependent |
| HAPPO     | High                | High              | Task-dependent |
| MAPPO     | High                | Medium            | Task-dependent |
| SAC       | Medium              | High              | Task-dependent |

The actual performance metrics vary by task and can be found in the benchmark results provided with the framework.

Sources: [README.md:333-439]().

## Python API Usage

Bi-DexHands can also be used programmatically through its Python API:

```python
import bidexhands as bi
import torch

env_name = 'ShadowHandOver'
algo = "ppo"
env = bi.make(env_name, algo)

obs = env.reset()
terminated = False

while not terminated:
    act = torch.tensor(env.action_space.sample()).repeat((env.num_envs, 1))
    obs, reward, done, info = env.step(act)
```

This API allows for integration with custom training loops and research code.

Sources: [README.md:315-331]().

## Conclusion

Bi-DexHands provides a comprehensive suite of reinforcement learning algorithms for dexterous manipulation tasks. The framework supports single-agent RL, multi-agent RL, multi-task RL, and meta-learning approaches, enabling research on complex bimanual manipulation tasks. The high-performance implementation leveraging Isaac Gym allows for efficient training with thousands of parallel environments.

For more detailed information on specific algorithm implementations, refer to the corresponding algorithm pages: [Single-Agent RL](#5.1), [Multi-Agent RL](#5.2), and [Multi-Task and Meta RL](#5.3).

---

# Page: Single-Agent RL

# Single-Agent RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [assets/image_folder/quick_demo3.gif](assets/image_folder/quick_demo3.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This page documents the single-agent reinforcement learning (RL) algorithms implemented in the Bi-DexHands framework. These algorithms are designed for training a single policy to control either one or both dexterous hands in manipulation tasks. For multi-agent approaches where each hand is controlled by a separate policy, see [Multi-Agent RL](#5.2).

## Overview

The Bi-DexHands framework supports five standard single-agent RL algorithms:

1. **PPO** (Proximal Policy Optimization)
2. **TRPO** (Trust Region Policy Optimization)
3. **TD3** (Twin Delayed DDPG)
4. **SAC** (Soft Actor-Critic)
5. **DDPG** (Deep Deterministic Policy Gradient)

These algorithms are implemented to work efficiently with the Isaac Gym physics simulation, enabling high-throughput training on GPU with thousands of parallel environments.

```mermaid
flowchart TD
    subgraph "Single-Agent RL Algorithms"
        PPO["PPO
        (Proximal Policy Optimization)"]
        TRPO["TRPO
        (Trust Region Policy Optimization)"]
        TD3["TD3
        (Twin Delayed DDPG)"]
        SAC["SAC
        (Soft Actor-Critic)"]
        DDPG["DDPG
        (Deep Deterministic Policy Gradient)"]
    end

    subgraph "Training Entry Point"
        TrainPy["train.py
        --task=TaskName --algo=AlgoName"]
    end

    subgraph "Environment"
        EnvFactory["MultiVecTaskPython
        Environment Factory"]
        TaskEnv["Task Environment
        (e.g., ShadowHandOver)"]
    end

    TrainPy --> |"process_sarl()"| PPO
    TrainPy --> |"process_sarl()"| TRPO
    TrainPy --> |"process_sarl()"| TD3
    TrainPy --> |"process_sarl()"| SAC
    TrainPy --> |"process_sarl()"| DDPG
    
    PPO --> EnvFactory
    TRPO --> EnvFactory
    TD3 --> EnvFactory
    SAC --> EnvFactory
    DDPG --> EnvFactory
    
    EnvFactory --> TaskEnv
```

Sources: [README.md:146-152](), [bidexhands/train_rlgames.py:38-44]()

## Algorithm Selection and Initialization

Single-agent RL algorithms are selected via the command-line interface using the `--algo` flag. The training process is initiated through the `process_sarl()` function, which handles algorithm-specific setup and training loop execution.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["train.py --task=TaskName --algo=AlgoName"]
    end

    subgraph "Algorithm Selection"
        ProcessSARL["process_sarl()"]
        AlgoRouter{"Algorithm Type?"}
        PPO["PPO Trainer"]
        TRPO["TRPO Trainer"]
        TD3["TD3 Trainer"]
        SAC["SAC Trainer"]
        DDPG["DDPG Trainer"]
    end

    subgraph "Environment Setup"
        EnvFactory["MultiVecTaskPython"]
        TaskEnv["Task Environment"]
    end

    CLI --> ProcessSARL
    ProcessSARL --> AlgoRouter
    AlgoRouter -->|"algo=ppo"| PPO
    AlgoRouter -->|"algo=trpo"| TRPO
    AlgoRouter -->|"algo=td3"| TD3
    AlgoRouter -->|"algo=sac"| SAC
    AlgoRouter -->|"algo=ddpg"| DDPG
    
    PPO --> EnvFactory
    TRPO --> EnvFactory
    TD3 --> EnvFactory
    SAC --> EnvFactory
    DDPG --> EnvFactory
    
    EnvFactory --> TaskEnv
```

Sources: [README.md:132-139]()

## PPO (Proximal Policy Optimization)

PPO is the primary and most stable algorithm in the framework. It uses a clipped objective function to constrain policy updates, preventing large policy changes that could destabilize training.

### Key Features

- **Clipped Surrogate Objective**: Limits the size of policy updates
- **Value Function Loss**: Helps estimate the advantage function
- **Entropy Bonus**: Encourages exploration by rewarding policy entropy
- **Generalized Advantage Estimation (GAE)**: Reduces variance in policy gradients

### Implementation Details

PPO in Bi-DexHands follows the standard implementation with the following components:

1. **Actor-Critic Architecture**: Separate networks for policy (actor) and value function (critic)
2. **GPU-Accelerated Training**: All operations performed on GPU tensors
3. **Minibatch Updates**: Multiple gradient updates per collected batch of experience
4. **Parallel Environment Sampling**: Collects experience from thousands of environments simultaneously

Sources: [README.md:148]()

## TRPO (Trust Region Policy Optimization)

TRPO is an algorithm that enforces a trust region constraint on policy updates using the Kullback-Leibler (KL) divergence between the old and new policies.

### Key Features

- **KL Divergence Constraint**: Ensures the new policy doesn't deviate too much from the old one
- **Natural Gradient**: Uses the Fisher information matrix to compute policy updates
- **Conjugate Gradient**: Efficiently solves for the natural gradient direction
- **Line Search**: Finds the optimal step size that satisfies the KL constraint

### Implementation Details

TRPO implementation in Bi-DexHands includes:

1. **Fisher-Vector Product Computation**: Efficiently calculates the product of the Fisher information matrix and a vector
2. **Conjugate Gradient Solver**: Iteratively approximates the natural gradient
3. **Backtracking Line Search**: Ensures the KL constraint is satisfied while maximizing improvement

Sources: [README.md:149]()

## TD3 (Twin Delayed DDPG)

TD3 is an off-policy algorithm that addresses the overestimation bias in Q-learning by using twin critics and delayed policy updates.

### Key Features

- **Twin Critics**: Two Q-networks to reduce overestimation bias
- **Delayed Policy Updates**: Updates the policy less frequently than the critics
- **Target Policy Smoothing**: Adds noise to target actions to prevent exploitation of Q-function errors
- **Experience Replay**: Stores and reuses past experiences for improved sample efficiency

### Implementation Details

TD3 in Bi-DexHands includes:

1. **Dual Q-Networks**: Two separate networks to estimate Q-values
2. **Target Networks**: Slowly updated copies of the main networks for stability
3. **Action Noise**: Exploration noise added to actions during training
4. **Delayed Policy Updates**: Policy updated less frequently than Q-networks

Sources: [README.md:150]()

## SAC (Soft Actor-Critic)

SAC is an off-policy algorithm that maximizes both the expected return and the entropy of the policy, encouraging exploration while learning optimal behavior.

### Key Features

- **Maximum Entropy Framework**: Encourages exploration by maximizing policy entropy
- **Off-Policy Learning**: Can reuse past experiences for sample efficiency
- **Automatic Temperature Tuning**: Adjusts the entropy weight automatically
- **Soft Q-Function**: Incorporates the entropy term into the Q-function

### Implementation Details

SAC implementation in Bi-DexHands includes:

1. **Stochastic Policy**: Outputs mean and standard deviation of a Gaussian distribution
2. **Automatic Entropy Tuning**: Adjusts the temperature parameter to maintain a target entropy
3. **Soft Value Function**: Incorporates the entropy bonus into value estimation
4. **Reparameterization Trick**: Enables backpropagation through the stochastic sampling process

Sources: [README.md:151]()

## DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy algorithm that combines ideas from DQN and policy gradients to handle continuous action spaces.

### Key Features

- **Deterministic Policy**: Directly outputs actions rather than a probability distribution
- **Actor-Critic Architecture**: Separate networks for policy and Q-function
- **Target Networks**: Slowly updated copies of the main networks for stability
- **Experience Replay**: Stores and reuses past experiences for improved sample efficiency

### Implementation Details

DDPG in Bi-DexHands includes:

1. **Deterministic Actor**: Directly outputs actions
2. **Q-Network Critic**: Estimates action-values
3. **Target Networks**: Slowly updated copies of actor and critic
4. **Ornstein-Uhlenbeck Process**: Generates temporally correlated exploration noise

Sources: [README.md:152]()

## Training Process

The training process for single-agent RL algorithms follows a standard structure with GPU-accelerated operations for high throughput.

```mermaid
flowchart TD
    subgraph "Initialization"
        Init["Initialize Algorithm Parameters"]
        EnvSetup["Create Environment Instances"]
        NetworkInit["Initialize Neural Networks"]
    end

    subgraph "Training Loop"
        CollectExp["Collect Experience
        (Parallel Environments)"]
        ComputeRet["Compute Returns/Advantages"]
        UpdatePolicy["Update Policy Network"]
        UpdateValue["Update Value Network"]
        LogMetrics["Log Training Metrics"]
        SaveModel["Save Model Checkpoint"]
    end

    subgraph "Evaluation"
        EvalPolicy["Evaluate Policy Performance"]
        ComputeSuccess["Compute Success Metrics"]
    end

    Init --> EnvSetup
    EnvSetup --> NetworkInit
    NetworkInit --> CollectExp
    
    CollectExp --> ComputeRet
    ComputeRet --> UpdatePolicy
    UpdatePolicy --> UpdateValue
    UpdateValue --> LogMetrics
    LogMetrics --> SaveModel
    SaveModel --> |"Next iteration"| CollectExp
    
    CollectExp --> |"Periodic evaluation"| EvalPolicy
    EvalPolicy --> ComputeSuccess
    ComputeSuccess --> CollectExp
```

Sources: [README.md:244-283]()

## Environment Interface

Single-agent RL algorithms interact with the environment through a standardized interface provided by the `MultiVecTaskPython` class, which wraps the Isaac Gym simulation.

### Key Methods

- **reset()**: Initializes or resets the environment to a starting state
- **step(actions)**: Executes actions in the environment and returns observations, rewards, and done flags
- **get_state()**: Retrieves the full state information from the environment

### Observation and Action Spaces

For single-agent RL, the observation and action spaces are structured as follows:

| Component | Description | Typical Dimensions |
|-----------|-------------|-------------------|
| Observation Space | Combined state of both hands and objects | 398+ dimensions |
| Action Space | Joint positions/velocities for both hands | 40+ dimensions |
| Reward | Scalar value indicating task progress | 1 dimension |

Sources: [README.md:182-233]()

## Command-Line Usage

To train a single-agent RL algorithm on a specific task, use the following command:

```bash
python train.py --task=TaskName --algo=AlgoName
```

Where:
- `TaskName` is one of the available tasks (e.g., `ShadowHandOver`)
- `AlgoName` is one of: `ppo`, `trpo`, `td3`, `sac`, or `ddpg`

To test a trained model:

```bash
python train.py --task=TaskName --algo=AlgoName --model_dir=path/to/model.pt --test
```

Sources: [README.md:132-139](), [README.md:289-295]()

## Performance Considerations

Single-agent RL algorithms in Bi-DexHands are optimized for high-throughput training on GPU. Key performance features include:

1. **GPU Tensor Operations**: All computations performed on GPU to minimize CPU-GPU transfers
2. **Parallel Environment Simulation**: Thousands of environments simulated simultaneously
3. **Batched Neural Network Inference**: Forward and backward passes performed on large batches
4. **Efficient Memory Usage**: Careful management of GPU memory for maximum throughput

With these optimizations, the framework can achieve over 40,000 frames per second on a single NVIDIA RTX 3090 GPU when running 2,048 environments in parallel.

Sources: [README.md:20-21]()

## Integration with RL-Games

The Bi-DexHands framework also supports integration with the RL-Games library for single-agent RL training, providing an alternative implementation path.

To use RL-Games for training:

```bash
python train_rlgames.py --task=TaskName --algo=ppo
```

Currently, RL-Games integration supports:
- PPO (standard)
- PPO with LSTM (recurrent policy)

Sources: [README.md:481-495](), [bidexhands/train_rlgames.py:38-44]()

## Known Issues

While all single-agent RL algorithms are implemented in the framework, some have not been extensively tested:

- **DDPG** and **TD3** may contain bugs or performance issues
- Some environments may report PhysX collision calculation errors during extended training runs

Sources: [README.md:502-506]()

---

# Page: Multi-Agent RL

# Multi-Agent RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



## Purpose and Scope

This document covers the multi-agent reinforcement learning (MARL) capabilities in the Bi-DexHands framework, including supported algorithms, environment wrappers, and training processes for coordinated bimanual manipulation tasks. Multi-agent RL treats each dexterous hand as a separate agent that must learn to coordinate with other agents to complete manipulation tasks.

For single-agent RL algorithms, see [Single-Agent RL](#5.1). For multi-task learning approaches, see [Multi-Task and Meta RL](#5.3).

## Overview

Multi-agent RL in Bi-DexHands addresses the challenge of coordinating multiple heterogeneous agents (individual hands, fingers, or joints) to perform complex bimanual manipulation tasks. Unlike traditional multi-agent environments where agents can share parameters, the agents in Bi-DexHands are genuinely heterogeneous, requiring specialized coordination mechanisms.

## Multi-Agent Algorithm Architecture

```mermaid
graph TB
    subgraph "Training Entry Points"
        TrainPy["train.py"]
        CLIArgs["Command Line Args<br/>--algo=happo/mappo/ippo/hatrpo/maddpg"]
    end
    
    subgraph "Algorithm Processing"
        ProcessMARL["process_marl.process_MultiAgentRL()"]
        AlgoMapping["Algorithm Mapping"]
        GetAgentIndex["get_AgentIndex()"]
    end
    
    subgraph "MARL Algorithms"
        HAPPO["HAPPO<br/>Heterogeneous-Agent PPO"]
        HATRPO["HATRPO<br/>Heterogeneous-Agent TRPO"]
        MAPPO["MAPPO<br/>Multi-Agent PPO"]
        IPPO["IPPO<br/>Independent PPO"]
        MADDPG["MADDPG<br/>Multi-Agent DDPG"]
    end
    
    subgraph "Environment Layer"
        MultiVecTask["MultiVecTaskPython<br/>Multi-Agent Wrapper"]
        TaskEnv["Task Environment<br/>ShadowHandOver, etc."]
        AgentObs["Agent Observations<br/>hand_obs[0], hand_obs[1]"]
    end
    
    subgraph "Training Loop"
        DataCollection["Experience Collection<br/>collect()"]
        PolicyUpdate["Policy Updates<br/>train()"]
        ModelSave["Model Checkpointing<br/>save()"]
    end
    
    CLIArgs --> TrainPy
    TrainPy --> ProcessMARL
    ProcessMARL --> AlgoMapping
    ProcessMARL --> GetAgentIndex
    
    AlgoMapping --> HAPPO
    AlgoMapping --> HATRPO
    AlgoMapping --> MAPPO
    AlgoMapping --> IPPO
    AlgoMapping --> MADDPG
    
    GetAgentIndex --> MultiVecTask
    HAPPO --> MultiVecTask
    HATRPO --> MultiVecTask
    MAPPO --> MultiVecTask
    IPPO --> MultiVecTask
    MADDPG --> MultiVecTask
    
    MultiVecTask --> TaskEnv
    TaskEnv --> AgentObs
    AgentObs --> DataCollection
    DataCollection --> PolicyUpdate
    PolicyUpdate --> ModelSave
```

Sources: [README.md:154-160](), [README.md:238-283](), [bidexhands/train_rlgames.py:16]()

## Supported Algorithms

The framework supports five main multi-agent RL algorithms:

| Algorithm | Description | Key Features |
|-----------|-------------|--------------|
| `HAPPO` | Heterogeneous-Agent Proximal Policy Optimization | Handles agent heterogeneity, policy gradient method |
| `HATRPO` | Heterogeneous-Agent Trust Region Policy Optimization | Trust region constraints for heterogeneous agents |
| `MAPPO` | Multi-Agent Proximal Policy Optimization | Standard multi-agent PPO implementation |
| `IPPO` | Independent Proximal Policy Optimization | Independent learning for each agent |
| `MADDPG` | Multi-Agent Deep Deterministic Policy Gradient | Off-policy method for continuous actions |

Sources: [README.md:154-160]()

## Multi-Agent Environment Wrapper

The `MultiVecTaskPython` class serves as the primary interface between MARL algorithms and the Isaac Gym environments, providing multi-agent specific functionality:

### Key Methods

```mermaid
graph TB
    subgraph "MultiVecTaskPython Interface"
        GetState["get_state()<br/>Returns global state"]
        Step["step(actions)<br/>Processes multi-agent actions"]
        Reset["reset()<br/>Resets environment"]
    end
    
    subgraph "Action Processing"
        ActionStack["Action Stacking<br/>a_hand_actions = torch.hstack()"]
        ActionClip["Action Clipping<br/>torch.clamp()"]
        TaskStep["task.step(actions_tensor)"]
    end
    
    subgraph "Observation Processing"
        ObsBuf["obs_buf Processing<br/>torch.clamp()"]
        HandObsSplit["Hand Observation Split<br/>hand_obs[0], hand_obs[1]"]
        MultiAgentFormat["Multi-Agent Format<br/>obs_all, state_all, reward_all"]
    end
    
    Step --> ActionStack
    ActionStack --> ActionClip
    ActionClip --> TaskStep
    TaskStep --> ObsBuf
    ObsBuf --> HandObsSplit
    HandObsSplit --> MultiAgentFormat
    MultiAgentFormat --> GetState
    GetState --> Reset
```

Sources: [README.md:187-233]()

### Agent Indexing System

The framework uses an agent indexing system to map different types of agents to their respective observations and actions:

```mermaid
graph LR
    subgraph "Agent Index Structure"
        AgentIndex["agent_index<br/>[hand1_agents, hand2_agents]"]
        Hand1["Hand 1 Agents<br/>Finger joints, palm"]
        Hand2["Hand 2 Agents<br/>Finger joints, palm"]
    end
    
    subgraph "Observation Mapping"
        GlobalObs["Global Observations<br/>398+ dimensions"]
        Hand1Obs["Hand 1 Observations<br/>hand_obs[0]"]
        Hand2Obs["Hand 2 Observations<br/>hand_obs[1]"]
    end
    
    AgentIndex --> Hand1
    AgentIndex --> Hand2
    Hand1 --> Hand1Obs
    Hand2 --> Hand2Obs
    GlobalObs --> Hand1Obs
    GlobalObs --> Hand2Obs
```

Sources: [README.md:203-205](), [bidexhands/train_rlgames.py:53]()

## Training Process

### MARL Training Loop

The multi-agent training process follows a structured approach as demonstrated in the HATRPO example:

```mermaid
graph TB
    subgraph "Initialization"
        Warmup["warmup()<br/>Pre-training setup"]
        EpisodeSetup["Episode Setup<br/>train_episode_rewards"]
    end
    
    subgraph "Main Training Loop"
        LinearDecay["Linear LR Decay<br/>trainer.policy.lr_decay()"]
        ActionSampling["Action Sampling<br/>collect(step)"]
        EnvStep["Environment Step<br/>envs.step(actions)"]
        RewardTracking["Reward Tracking<br/>done_episodes_rewards"]
        DataInsert["Data Insertion<br/>insert(data)"]
    end
    
    subgraph "Update Phase"
        ComputeReturns["Compute Returns<br/>compute()"]
        PolicyUpdate["Policy Update<br/>train()"]
        ModelSave["Model Saving<br/>save()"]
    end
    
    Warmup --> EpisodeSetup
    EpisodeSetup --> LinearDecay
    LinearDecay --> ActionSampling
    ActionSampling --> EnvStep
    EnvStep --> RewardTracking
    RewardTracking --> DataInsert
    DataInsert --> ComputeReturns
    ComputeReturns --> PolicyUpdate
    PolicyUpdate --> ModelSave
    ModelSave --> LinearDecay
```

Sources: [README.md:244-283]()

### Command Line Usage

Multi-agent training is initiated through the command line interface:

```bash
python train.py --task=ShadowHandOver --algo=happo
```

The training system automatically:
1. Parses the algorithm type through `process_MultiAgentRL`
2. Sets up agent indexing via `get_AgentIndex`
3. Configures the `MultiVecTaskPython` wrapper
4. Initializes the selected MARL algorithm

Sources: [README.md:140-144]()

## Model Loading and Testing

### Single vs Multi-Agent Model Loading

The framework handles model loading differently for single-agent and multi-agent approaches:

**Single-Agent Models**: Specify exact `.pt` file path
```bash
python train.py --task=ShadowHandOver --algo=ppo --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt --test
```

**Multi-Agent Models**: Specify directory containing all agent model files
```bash
python train.py --task=ShadowHandOver --algo=happo --model_dir=logs/shadow_hand_over/happo/models_seed0 --test
```

Sources: [README.md:289-301]()

## Key Implementation Details

### Heterogeneous Agent Coordination

The key challenge addressed by Bi-DexHands MARL is that agents are genuinely heterogeneous - they cannot simply share parameters like in traditional multi-agent environments. Each hand, finger, and joint may have different:

- Observation spaces
- Action spaces  
- Learning dynamics
- Coordination requirements

Sources: [README.md:23]()

### Performance Characteristics

Multi-agent training maintains the high-performance characteristics of the Isaac Gym foundation:
- Supports 2,048+ parallel environments
- Achieves 40,000+ mean FPS on NVIDIA RTX 3090
- GPU-accelerated tensor operations throughout

Sources: [README.md:21](), [README.md:236]()

---

# Page: Multi-Task and Meta RL

# Multi-Task and Meta RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This page documents the multi-task and meta-reinforcement learning capabilities in the DexterousHands framework. These approaches enable training policies that can generalize across different tasks or adapt quickly to new tasks. For information about single-agent RL algorithms, see [Single-Agent RL](#5.1), and for multi-agent RL algorithms, see [Multi-Agent RL](#5.2).

## Overview

The DexterousHands framework supports both multi-task learning (MTL) and meta-learning approaches for reinforcement learning. Multi-task learning trains a single policy to perform multiple tasks simultaneously, while meta-learning trains a policy that can quickly adapt to new tasks with minimal additional training.

```mermaid
flowchart TD
    subgraph "Multi-Task and Meta RL Approaches"
        MTL["Multi-Task Learning (MTL)"]
        Meta["Meta-Learning"]
        
        MTL --> SharedPolicy["Shared Policy Network<br/>Across Multiple Tasks"]
        Meta --> AdaptablePolicy["Adaptable Policy<br/>For Fast Learning"]
        
        SharedPolicy --> MTPPO["MTPPO"]
        SharedPolicy --> MTTRPO["MTTRPO"]
        SharedPolicy --> MTSAC["MTSAC"]
        
        AdaptablePolicy --> ProMP["ProMP"]
    end
    
    subgraph "Task Environment"
        MetaMT4["ShadowHandMetaMT4<br/>2000+ Objects"]
        CustomTasks["Custom Task Collections"]
    end
    
    MTL --> MetaMT4
    Meta --> MetaMT4
    MTL --> CustomTasks
    Meta --> CustomTasks
```

Sources: [README.md:162-179]()

## Supported Algorithms

The DexterousHands framework implements several multi-task and meta-learning algorithms:

### Multi-Task RL Algorithms

1. **MTPPO (Multi-task Proximal Policy Optimization)**: An extension of PPO that trains on multiple tasks simultaneously with a shared policy network.
2. **MTTRPO (Multi-task Trust Region Policy Optimization)**: An extension of TRPO for multi-task learning.
3. **MTSAC (Multi-task Soft Actor-Critic)**: An extension of SAC for multi-task learning.

### Meta RL Algorithms

1. **ProMP (Proximal Meta-Policy Search)**: A meta-learning algorithm that enables fast adaptation to new tasks by learning an initialization that can be quickly fine-tuned.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        CLI["Command Line Interface<br/>--task=ShadowHandMetaMT4<br/>--algo=mtppo/promp"]
        TrainPy["train.py"]
        AlgoRouter{"Algorithm Type?"}
        ProcessMTRL["process_mtrl<br/>Multi-Task RL"]
        ProcessMeta["process_metarl<br/>Meta Learning"]
        Training["Training Loop"]
    end
    
    CLI --> TrainPy
    TrainPy --> AlgoRouter
    AlgoRouter -->|"MTRL"| ProcessMTRL
    AlgoRouter -->|"Meta"| ProcessMeta
    ProcessMTRL --> Training
    ProcessMeta --> Training
```

Sources: [README.md:170-179](), [bidexhands/train_rlgames.py:15-18]()

## Training Multi-Task and Meta RL Policies

### Command Line Interface

To train a multi-task or meta-learning policy, use the `train.py` script with the appropriate task and algorithm:

```bash
# For multi-task learning
python train.py --task=ShadowHandMetaMT4 --algo=mtppo

# For meta-learning
python train.py --task=ShadowHandMetaMT4 --algo=promp
```

The training process will automatically handle the complexities of multi-task or meta-learning, including task sampling and policy updates.

Sources: [README.md:162-179]()

## Task Environments for Multi-Task and Meta RL

The primary environment designed for multi-task and meta-learning is `ShadowHandMetaMT4`, which includes over 2,000 different objects for manipulation. This environment allows policies to learn generalizable skills across a wide variety of objects with different shapes, sizes, and physical properties.

```mermaid
flowchart TD
    subgraph "ShadowHandMetaMT4 Environment"
        BaseTask["BaseTask"]
        MetaMT4["ShadowHandMetaMT4"]
        
        BaseTask --> MetaMT4
        
        MetaMT4 --> Objects["2000+ Objects<br/>From YCB and SAPIEN datasets"]
        MetaMT4 --> Tasks["Multiple Task Types<br/>Handover, Catch, Manipulation"]
        
        Objects --> ObjectSampling["Object Sampling<br/>During Training"]
        Tasks --> TaskSampling["Task Sampling<br/>During Training"]
    end
    
    subgraph "Policy Architecture"
        SharedEncoder["Shared Feature Encoder"]
        TaskSpecificHeads["Task-Specific Policy Heads"]
        
        SharedEncoder --> TaskSpecificHeads
    end
    
    MetaMT4 --> SharedEncoder
```

Sources: [README.md:24](), [README.md:162-179]()

## Multi-Task Learning Implementation

Multi-task learning in DexterousHands trains a single policy to perform multiple tasks. The implementation typically involves:

1. **Task Sampling**: During training, tasks are sampled from the available set.
2. **Shared Parameters**: The policy network shares parameters across tasks, with possible task-specific components.
3. **Joint Optimization**: The policy is optimized to perform well across all tasks simultaneously.

### MTPPO Implementation

MTPPO extends the PPO algorithm to the multi-task setting. It maintains the core PPO algorithm while handling multiple tasks:

1. The policy network receives task identifiers as part of the input.
2. The value function estimates rewards for each task separately.
3. The policy is updated using data from all tasks, with potential task-specific weighting.

Sources: [README.md:172]()

## Meta-Learning Implementation

Meta-learning in DexterousHands focuses on training policies that can quickly adapt to new tasks. The implementation typically involves:

1. **Meta-Training**: The policy is trained across a distribution of tasks.
2. **Fast Adaptation**: The policy learns to adapt quickly to new tasks with minimal additional training.
3. **Meta-Testing**: The adapted policy is evaluated on new tasks not seen during meta-training.

### ProMP Implementation

ProMP (Proximal Meta-Policy Search) is a gradient-based meta-learning algorithm that:

1. Learns an initialization for policy parameters that can be quickly adapted to new tasks.
2. Uses a trust region constraint to ensure stable meta-learning.
3. Optimizes for fast adaptation performance after a small number of gradient steps.

Sources: [README.md:178]()

## Task Generalization

One of the key features of the multi-task and meta-learning capabilities in DexterousHands is task generalization. The framework allows policies to be trained on a variety of tasks and objects, enabling them to generalize to new, unseen scenarios.

```mermaid
flowchart LR
    subgraph "Task Generalization Process"
        Training["Training on<br/>Multiple Tasks/Objects"]
        Generalization["Generalization to<br/>New Tasks/Objects"]
        
        Training --> Generalization
    end
    
    subgraph "Evaluation Metrics"
        SuccessRate["Success Rate on<br/>Unseen Tasks"]
        AdaptationSpeed["Adaptation Speed<br/>to New Tasks"]
        
        Generalization --> SuccessRate
        Generalization --> AdaptationSpeed
    end
```

Sources: [README.md:24]()

## Integration with RL Games

The DexterousHands framework also supports integration with the RL Games library for multi-task and meta-learning. This integration allows users to leverage additional algorithms and features provided by RL Games.

To use RL Games for training, use the `train_rlgames.py` script instead of `train.py`:

```bash
python train_rlgames.py --task=ShadowHandMetaMT4 --algo=ppo
```

Note that currently, only PPO and PPO with LSTM are supported through the RL Games integration.

Sources: [bidexhands/train_rlgames.py:38-44]()

## Performance Considerations

When training multi-task or meta-learning policies, consider the following performance aspects:

1. **Computational Requirements**: Training across multiple tasks requires more computational resources than single-task learning.
2. **Sample Efficiency**: Meta-learning algorithms may require more samples during meta-training but can be more sample-efficient during adaptation.
3. **Hyperparameter Sensitivity**: Multi-task and meta-learning algorithms can be sensitive to hyperparameters, particularly those related to task sampling and adaptation.

## Practical Tips

1. **Task Selection**: Choose tasks that share common structure or skills to improve transfer learning.
2. **Curriculum Learning**: Consider implementing a curriculum that gradually increases task complexity.
3. **Balanced Sampling**: Ensure balanced sampling across tasks to prevent the policy from overfitting to specific tasks.
4. **Evaluation**: Regularly evaluate the policy on held-out tasks to assess generalization performance.

## Conclusion

The multi-task and meta-learning capabilities in DexterousHands provide powerful tools for training policies that can generalize across tasks or adapt quickly to new scenarios. By leveraging these approaches, users can develop more versatile and robust dexterous manipulation policies.

For more information on customizing environments for multi-task or meta-learning, see [Customization and Extension](#6).

---

# Page: Customization and Extension

# Customization and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md](docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md)
- [docs/Change-the-type-of-dexterous-hand.md](docs/Change-the-type-of-dexterous-hand.md)
- [docs/customize-the-environment.md](docs/customize-the-environment.md)

</details>



This document explains how to extend the Bi-DexHands framework with custom components and environments. The framework is designed to be modular, allowing researchers to add new hand types, robotic arms, and create entirely new manipulation tasks.

For information about using existing environments, see [Task Environments](#4). For details on the training system, see [Training System](#3).

## Overview of Extension Points

The Bi-DexHands framework supports three main types of customization:

1. **Adding new dexterous hand types** - Replace the default Shadow Hand with other hand models like Allegro Hand
2. **Adding robotic arms** - Attach robotic arms to drive the dexterous hands for more realistic simulation
3. **Creating custom environments** - Design new manipulation tasks with custom objects and reward functions

```mermaid
flowchart TD
    subgraph "Customization Entry Points"
        HandType["Hand Type Customization"]
        RoboticArm["Robotic Arm Integration"]
        CustomEnv["Custom Environment Creation"]
    end
    
    subgraph "Implementation Steps"
        URDF["1. Prepare URDF/MJCF Model"]
        ActionSpace["2. Modify Action Space"]
        ObsSpace["3. Update Observation Space"]
        RewardFunc["4. Define Reward Function"]
        InitPos["5. Set Initial Positions"]
        Config["6. Create Configuration File"]
        Register["7. Register in Task Registry"]
    end
    
    HandType --> URDF
    HandType --> ActionSpace
    HandType --> ObsSpace
    HandType --> InitPos
    
    RoboticArm --> URDF
    RoboticArm --> ActionSpace
    RoboticArm --> ObsSpace
    RoboticArm --> InitPos
    
    CustomEnv --> URDF
    CustomEnv --> ActionSpace
    CustomEnv --> ObsSpace
    CustomEnv --> RewardFunc
    CustomEnv --> InitPos
    CustomEnv --> Config
    CustomEnv --> Register
    
    style HandType fill:#f9f9f9
    style RoboticArm fill:#f9f9f9
    style CustomEnv fill:#f9f9f9
```

Sources: 
- [docs/Change-the-type-of-dexterous-hand.md]()
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md]()
- [docs/customize-the-environment.md]()

## Adding New Hand Types

The default dexterous hand in the framework is the Shadow Hand. You can replace it with other hand models such as Allegro Hand, TriFinger, or custom designs.

### Implementation Process

```mermaid
flowchart LR
    subgraph "Hand Type Customization Process"
        direction LR
        URDF["Prepare URDF/MJCF Model"] --> LoadModel["Load Model in Environment"]
        LoadModel --> ActionDim["Modify Action Dimensions"]
        ActionDim --> ObsDim["Update Observation Dimensions"]
        ObsDim --> DoFIndex["Adjust DoF Indices"]
        DoFIndex --> InitPos["Set Initial Positions"]
    end
    
    style URDF fill:#f9f9f9
    style LoadModel fill:#f9f9f9
    style ActionDim fill:#f9f9f9
    style ObsDim fill:#f9f9f9
    style DoFIndex fill:#f9f9f9
    style InitPos fill:#f9f9f9
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:10-62]()

### Step 1: Prepare the Hand Model

First, prepare the URDF or MJCF model file for your dexterous hand. The model should include proper joint definitions, collision meshes, and visual meshes.

```python
# Example from AllegroHandOver
allegro_hand_asset_file = "urdf/allegro_hand_model/urdf/allegro_hand_r.urdf"
allegro_hand_another_asset_file = "urdf/allegro_hand_model/urdf/allegro_hand_r.urdf"
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:11-15]()

### Step 2: Modify Action Dimensions

Update the action dimensions based on the degrees of freedom (DoF) of your hand model. For example, the Allegro Hand has 16 DoFs per hand compared to Shadow Hand's 24 DoFs.

```python
# Example from AllegroHandOver
if self.is_multi_agent:
    self.num_agents = 2
    self.cfg["env"]["numActions"] = 16  # 16 DoFs per hand
else:
    self.num_agents = 1
    self.cfg["env"]["numActions"] = 32  # 16 DoFs × 2 hands
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:16-25]()

### Step 3: Update Observation Space

Modify the observation space to match the new hand's DoF structure. This includes updating action observation indices and object observation indices.

```python
# Example from AllegroHandOver
self.obs_buf[:, action_obs_start:action_obs_start + 16] = self.actions[:, :16]

# another_hand
another_hand_start = action_obs_start + 16
# ...
self.obs_buf[:, action_another_obs_start:action_another_obs_start + 16] = self.actions[:, 16:]

obj_obs_start = action_another_obs_start + 16  # 144
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:26-36]()

### Step 4: Adjust DoF Indices and Limits

Update the target DoF positions and apply appropriate scaling and clamping based on the new hand's joint limits.

```python
# Example from AllegroHandOver
self.cur_targets[:, self.actuated_dof_indices] = scale(
    self.actions[:, :16],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices]
)
# Apply moving average for smoother motion
self.cur_targets[:, self.actuated_dof_indices] = self.act_moving_average * self.cur_targets[:,
                                                                                        self.actuated_dof_indices] + (1.0 - self.act_moving_average) * self.prev_targets[:, self.actuated_dof_indices]
# Clamp to joint limits
self.cur_targets[:, self.actuated_dof_indices] = tensor_clamp(
    self.cur_targets[:, self.actuated_dof_indices],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices]
)

# Repeat for the second hand
# ...
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:37-52]()

### Step 5: Set Initial Positions

Define appropriate initial positions and orientations for the hands in the environment.

```python
# Example from AllegroHandOver
allegro_hand_start_pose = gymapi.Transform()
allegro_hand_start_pose.p = gymapi.Vec3(*get_axis_params(0.5, self.up_axis_idx))
allegro_hand_start_pose.r = gymapi.Quat().from_euler_zyx(1.571, -1.571, 0)

allegro_another_hand_start_pose = gymapi.Transform()
allegro_another_hand_start_pose.p = gymapi.Vec3(0, -0.4, 0.5)
allegro_another_hand_start_pose.r = gymapi.Quat().from_euler_zyx(-1.571, -1.571, 0)
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:53-62]()

### Example Implementation

The framework includes an example implementation of Allegro Hand for the Hand Over task. You can run it with:

```
--task=AllegroHandOver --algo=ppo
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:4]()

## Adding Robotic Arms

Adding a robotic arm to drive the dexterous hand makes the environment more realistic and is an important step for sim2real transfer. The framework supports attaching robotic arms like X-Arm 6 to the base of dexterous hands.

### Implementation Process

```mermaid
flowchart LR
    subgraph "Robotic Arm Integration Process"
        direction LR
        CombineModel["Combine Arm & Hand Models"] --> LoadModel["Load Combined Model"]
        LoadModel --> ActionDim["Expand Action Space"]
        ActionDim --> ControlMethod["Implement Control Method"]
        ControlMethod --> DoFLimits["Set DoF Limits"]
        DoFLimits --> InitPos["Configure Initial Positions"]
    end
    
    style CombineModel fill:#f9f9f9
    style LoadModel fill:#f9f9f9
    style ActionDim fill:#f9f9f9
    style ControlMethod fill:#f9f9f9
    style DoFLimits fill:#f9f9f9
    style InitPos fill:#f9f9f9
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:10-46]()

### Step 1: Combine Model Files

Combine the URDF/MJCF model of the robotic arm with the dexterous hand model and load it in the environment.

```python
# Example from AllegroHandCatchUnderarm with X-Arm 6
allegro_hand_asset_file = "urdf/xarm_description/urdf/xarm6.urdf"
allegro_hand_another_asset_file = "urdf/xarm_description/urdf/xarm6.urdf"
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:11-15]()

### Step 2: Implement Control Method

Choose a control method for the robotic arm. The example uses DoF velocity as the action, but other methods like inverse kinematics (IK) can also be implemented.

```python
# Example from AllegroHandCatchUnderarm with X-Arm 6
# x-arm control using velocity
targets = self.prev_targets[:, :6] + self.allegro_hand_dof_speed_scale * self.dt * self.actions[:, :6]
self.cur_targets[:, :6] = tensor_clamp(
    targets,
    self.allegro_hand_dof_lower_limits[:6], 
    self.allegro_hand_dof_upper_limits[:6]
)

# Allegro hand control (position control)
self.cur_targets[:, self.actuated_dof_indices + 6] = scale(
    self.actions[:, 6:22],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices + 6], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices + 6]
)
self.cur_targets[:, self.actuated_dof_indices + 6] = tensor_clamp(
    self.cur_targets[:, self.actuated_dof_indices + 6],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices + 6], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices + 6]
)

# Repeat for second arm and hand
# ...
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:17-37]()

### Step 3: Set Initial DoF Positions

Configure the initial DoF positions for the robotic arm to ensure it starts in a suitable pose.

```python
# Example from AllegroHandCatchUnderarm with X-Arm 6
# create some wrapper tensors for different slices
self.allegro_hand_default_dof_pos = torch.zeros(self.num_allegro_hand_dofs, dtype=torch.float, device=self.device)
self.allegro_hand_default_dof_pos[:6] = torch.tensor([0, 0, -1, 3.14, 0.57, 3.14], dtype=torch.float, device=self.device)
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:41-46]()

### Example Implementation

The framework includes an example implementation of an Allegro Hand with X-Arm 6 for the Catch Underarm task. You can run it with:

```
--task=AllegroHandCatchUnderarm --algo=ppo
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:4]()

## Creating Custom Environments

You can create entirely new manipulation tasks with custom objects, reward functions, and success criteria. The framework provides a flexible architecture for defining new tasks.

### Implementation Process

```mermaid
flowchart TD
    subgraph "Custom Environment Creation Process"
        CreatePy["1. Create Task .py File"] --> CreateYaml["2. Create Config .yaml File"]
        CreateYaml --> RegisterTask["3. Register Task in parse_task.py"]
        RegisterTask --> ImportTask["4. Import Task Class"]
        ImportTask --> ImplementTask["5. Implement Task Logic"]
    end
    
    subgraph "Task Implementation Details"
        ObjectModel["Select/Create Object Models"]
        RewardDesign["Design Reward Function"]
        ObsSpace["Define Observation Space"]
        ActionSpace["Configure Action Space"]
        ResetLogic["Implement Reset Logic"]
        SuccessCriteria["Define Success Criteria"]
    end
    
    ImplementTask --> ObjectModel
    ImplementTask --> RewardDesign
    ImplementTask --> ObsSpace
    ImplementTask --> ActionSpace
    ImplementTask --> ResetLogic
    ImplementTask --> SuccessCriteria
    
    style CreatePy fill:#f9f9f9
    style CreateYaml fill:#f9f9f9
    style RegisterTask fill:#f9f9f9
    style ImportTask fill:#f9f9f9
    style ImplementTask fill:#f9f9f9
```

Sources:
- [docs/customize-the-environment.md:111-134]()

### Step 1: Create Task Python File

Create a new Python file in the `bidexhands/tasks/` directory that defines your task class, inheriting from `BaseTask`.

```python
# Example: bidexhands/tasks/shadow_hand_custom_task.py
class ShadowHandCustomTask(BaseTask):
    def __init__(self, cfg, sim_params, physics_engine, device_type, device_id, headless, agent_index=[[[0, 1], [2, 3]], [[0, 1], [2, 3]]], is_multi_agent=False):
        super().__init__(cfg, sim_params, physics_engine, device_type, device_id, headless, agent_index, is_multi_agent)
        # Task-specific initialization
        # ...
```

Sources:
- [docs/customize-the-environment.md:113-117]()

### Step 2: Create Configuration File

Create a YAML configuration file in the `bidexhands/cfg/` directory for your task.

```yaml
# Example: bidexhands/cfg/shadow_hand_custom_task.yaml
# Task-specific parameters
env:
  numEnvs: 4096
  envSpacing: 1.5
  episodeLength: 200
  enableDebugVis: False
  # ...
```

Sources:
- [docs/customize-the-environment.md:118-121]()

### Step 3: Register Task in Task Registry

Add your task name to the list of supported tasks in `bidexhands/utils/parse_task.py`.

```python
# In bidexhands/utils/parse_task.py
if args.task in ["ShadowHandOver", "ShadowHandCatchUnderarm", "ShadowHandTwoCatchUnderarm",
                "ShadowHandCatchAbreast", "ShadowHandReOrientation",
                "ShadowHandLiftUnderarm", "ShadowHandCatchOver2Underarm", 
                "ShadowHandBottleCap", "ShadowHandDoorCloseInward", 
                "ShadowHandDoorOpenInward", "ShadowHandDoorOpenOutward", 
                "ShadowHandKettle", "ShadowHandPen", "ShadowHandBlockStack", 
                "ShadowHandSwitch", "ShadowHandPushBlock", "ShadowHandSwingCup", 
                "ShadowHandGraspAndPlace", "ShadowHandScissors", "ShadowHandCustomTask"]:
    # ...
```

Sources:
- [docs/customize-the-environment.md:122-129]()

### Step 4: Import Task Class

Import your task class in `bidexhands/utils/parse_task.py`.

```python
# In bidexhands/utils/parse_task.py
from bidexhands.tasks.shadow_hand_custom_task import ShadowHandCustomTask
```

Sources:
- [docs/customize-the-environment.md:130-133]()

### Step 5: Implement Task Logic

Implement the core logic of your task, including:

#### Object Selection and Integration

You can use objects from the YCB dataset or Sapien dataset, or create custom objects.

For YCB dataset objects (suitable for catching tasks):

```python
# Add object path to asset_files_dict
self.asset_files_dict = {
    "block": "urdf/objects/cube_multicolor.urdf",
    "egg": "mjcf/open_ai_assets/hand/egg.xml",
    "pen": "mjcf/open_ai_assets/hand/pen.xml",
    "ycb/banana": "urdf/ycb/011_banana/011_banana.urdf",
    "ycb/can": "urdf/ycb/010_potted_meat_can/010_potted_meat_can.urdf",
    # ...
}
```

For Sapien dataset objects (suitable for manipulation tasks):

```python
# Handle multiple DoFs and auxiliary grasping points
# Get body poses for auxiliary points
self.handle_pos = self.rigid_body_states[:, 26 * 2 + 3, 0:3]
self.handle_rot = self.rigid_body_states[:, 26 * 2 + 3, 3:7]

# Define auxiliary grasping points relative to the body
self.handle_pos = self.handle_pos + quat_apply(
    self.handle_rot, 
    to_torch([0, 1, 0], device=self.device).repeat(self.num_envs, 1) * -0.5
)
```

Sources:
- [docs/customize-the-environment.md:8-109]()

#### Observation Space

Define the observation space for your task, including hand state, object state, and goal information.

```python
# Example observation space setup
def compute_observations(self):
    self.obs_buf[:, 0:self.num_shadow_hand_dofs] = self.shadow_hand_dof_pos
    self.obs_buf[:, self.num_shadow_hand_dofs:2*self.num_shadow_hand_dofs] = self.shadow_hand_dof_vel
    
    # Add object pose and velocity
    self.obs_buf[:, 3*self.num_shadow_hand_dofs:3*self.num_shadow_hand_dofs + 7] = self.object_pose
    self.obs_buf[:, 3*self.num_shadow_hand_dofs + 7:3*self.num_shadow_hand_dofs + 10] = self.object_linvel
    
    # Add goal information
    # ...
    
    return self.obs_buf
```

#### Reward Function

Design a reward function that guides the agent toward successful task completion.

```python
# Example reward function
def compute_reward(self, actions):
    # Distance from hand to object
    self.rew_buf[:], self.reset_buf[:] = compute_hand_reward(
        self.object_pos,
        self.target_pos,
        self.object_rot,
        self.target_rot,
        self.shadow_hand_ff_pos,
        self.shadow_hand_mf_pos,
        self.shadow_hand_rf_pos,
        self.shadow_hand_lf_pos,
        self.shadow_hand_th_pos,
        self.reset_buf,
        self.progress_buf,
        self.rewards,
        self.max_episode_length,
        self.object_scale,
        self.target_scale,
        self.success_tolerance,
        self.reach_goal_bonus,
        self.fall_dist,
        self.fall_penalty,
        self.rotation_weight,
        self.distance_weight,
        self.action_penalty_weight,
        self.finger_distance_weight,
        self.finger_close_weight,
        self.device
    )
    
    return self.rew_buf
```

#### Reset Logic

Implement the reset logic for your environment, handling object placement and state initialization.

```python
# Example reset logic
def reset_target_pose(self, env_ids):
    # Reset target and object positions
    pos = torch.zeros((len(env_ids), 3), device=self.device)
    pos[:, 0] = 0.55 + 0.1 * torch.rand(len(env_ids), device=self.device)
    pos[:, 1] = 0.0 + 0.2 * torch.rand(len(env_ids), device=self.device)
    pos[:, 2] = 0.65 + 0.1 * torch.rand(len(env_ids), device=self.device)
    
    self.target_pos[env_ids, :] = pos
    self.target_rot[env_ids, :] = quat_from_euler_xyz(
        torch.zeros(len(env_ids), device=self.device),
        torch.zeros(len(env_ids), device=self.device),
        torch.zeros(len(env_ids), device=self.device)
    )
    
    # Reset object DoFs if applicable
    if hasattr(self, 'object_dof_pos'):
        self.object_dof_pos[env_ids, :] = torch.zeros((len(env_ids), self.num_object_dofs), device=self.device)
        self.object_dof_vel[env_ids, :] = torch.zeros((len(env_ids), self.num_object_dofs), device=self.device)
```

Sources:
- [docs/customize-the-environment.md:96-109]()

### Handling Special Cases

#### Object Size Adjustment

If an object is too large for the hand to manipulate, you can adjust its scale:

```python
self.gym.set_actor_scale(env_ptr, object_handle, 0.3)
```

#### Initial Position Adjustment

Adjust the initial positions of objects and targets to ensure they're reachable:

```python
object_start_pose = gymapi.Transform()
object_start_pose.p = gymapi.Vec3()
object_start_pose.r = gymapi.Quat().from_euler_zyx(0, -0.7, 0)
pose_dx, pose_dy, pose_dz = -0, 0.45, -0.0

object_start_pose.p.x = shadow_hand_start_pose.p.x + pose_dx
object_start_pose.p.y = shadow_hand_start_pose.p.y + pose_dy
object_start_pose.p.z = shadow_hand_start_pose.p.z + pose_dz
```

#### Handling Multiple DoFs

For objects with multiple joints, handle aggregate body errors and DoF force acquisition:

```python
# Compute aggregate size
max_agg_bodies = self.num_shadow_hand_bodies * 2 + 2
max_agg_shapes = self.num_shadow_hand_shapes * 2 + 2

# Handle DoF force tensor for objects with additional DoFs
dof_force_tensor = self.gym.acquire_dof_force_tensor(self.sim)
self.dof_force_tensor = gymtorch.wrap_tensor(dof_force_tensor).view(self.num_envs, self.num_shadow_hand_dofs * 2 + 4)
self.dof_force_tensor = self.dof_force_tensor[:, :48]  # Exclude object DoFs if needed
```

Sources:
- [docs/customize-the-environment.md:47-59]()

## Debugging Custom Environments

The framework provides debugging visualization tools to help with environment development.

### Enabling Debug Visualization

Enable debug visualization in your task's configuration file:

```yaml
# In bidexhands/cfg/your_task.yaml
env:
  enableDebugVis: True
```

This allows you to visualize auxiliary points, target positions, and other important elements in the environment.

Sources:
- [docs/customize-the-environment.md:88-91]()

### Visualizing Auxiliary Points

You can visualize auxiliary points like grasping targets to fine-tune their positions:

```python
# In your task's compute_observations method
if self.cfg["env"]["enableDebugVis"]:
    # Draw debug visualization for auxiliary points
    self.gym.clear_lines(self.viewer)
    self.gym.add_lines(
        self.viewer,
        self.envs[0],
        self.num_envs,
        self.debug_pos.cpu().numpy(),
        self.debug_colors,
        1.0
    )
```

Sources:
- [docs/customize-the-environment.md:92-96]()

## Summary

The Bi-DexHands framework provides a flexible architecture for customization and extension. By following the guidelines in this document, you can:

1. Add new dexterous hand types by replacing the default Shadow Hand with other models
2. Integrate robotic arms to drive the dexterous hands for more realistic simulation
3. Create entirely new manipulation tasks with custom objects and reward functions

These extension capabilities allow researchers to explore a wide range of dexterous manipulation scenarios and advance the state of the art in reinforcement learning for robotic manipulation.

---

# Page: Adding New Hand Types

# Adding New Hand Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md](docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md)
- [docs/Change-the-type-of-dexterous-hand.md](docs/Change-the-type-of-dexterous-hand.md)
- [docs/customize-the-environment.md](docs/customize-the-environment.md)

</details>



This document provides a step-by-step guide for integrating different dexterous hand models into the Bi-DexHands framework. The default hand model is the Shadow Hand, but you can extend the framework to use other hand types such as the Allegro Hand, TriFinger, or custom designs.

For information about adding robotic arms to drive dexterous hands, see [Adding Robotic Arms](#6.2). For creating entirely new environments, see [Creating Custom Environments](#6.3).

## Overview

The Bi-DexHands framework allows you to replace the default Shadow Hand with different hand models by modifying several key components:

1. Hand model files (URDF/MJCF)
2. Action space dimensions
3. Observation space dimensions
4. Initial hand positions and orientations
5. DoF limits and control parameters

```mermaid
flowchart TD
    subgraph "Hand Integration Process"
        A["Prepare Hand Model Files<br/>(URDF/MJCF)"] --> B["Import Model<br/>into Environment"]
        B --> C["Adjust Action<br/>Dimensions"]
        C --> D["Modify Observation<br/>Space"]
        D --> E["Configure DoF<br/>Parameters"]
        E --> F["Set Initial<br/>Positions"]
    end
```

Sources: [docs/Change-the-type-of-dexterous-hand.md:1-62]()

## Preparing Hand Model Files

The first step is to prepare the URDF or MJCF model files for your new hand type.

```mermaid
flowchart LR
    subgraph "Model File Structure"
        A["assets/urdf/"] --> B["allegro_hand_model/"]
        B --> C["urdf/"]
        C --> D["allegro_hand_r.urdf"]
    end
```

Sources: [docs/Change-the-type-of-dexterous-hand.md:10-15]()

### Example: Allegro Hand

The framework includes an example implementation of the Allegro Hand for the Hand Over task. You can run this example with:

```
--task=AllegroHandOver --algo=ppo
```

The model files for the Allegro Hand are located in the assets directory:

```
assets/urdf/allegro_hand_model/urdf/allegro_hand_r.urdf
```

To import the model into your environment, specify the asset file paths:

```python
allegro_hand_asset_file = "urdf/allegro_hand_model/urdf/allegro_hand_r.urdf"
allegro_hand_another_asset_file = "urdf/allegro_hand_model/urdf/allegro_hand_r.urdf"
```

Sources: [docs/Change-the-type-of-dexterous-hand.md:4-15]()

## Adjusting Action Dimensions

Different hand types have different numbers of actuated degrees of freedom (DoFs). You need to modify the action space dimensions accordingly.

### Single-Agent vs. Multi-Agent

For the Allegro Hand example, the action dimensions are set as follows:

```python
if self.is_multi_agent:
    self.num_agents = 2
    self.cfg["env"]["numActions"] = 16
    
else:
    self.num_agents = 1
    self.cfg["env"]["numActions"] = 32
```

The Allegro Hand has 16 DoFs per hand (compared to 24 for the Shadow Hand), so the action space is adjusted accordingly.

Sources: [docs/Change-the-type-of-dexterous-hand.md:16-25]()

## Modifying Observation Space

The observation space must also be adjusted to match the new hand's DoF structure. This includes:

1. Hand joint positions and velocities
2. Action observations
3. Object-related observations

For the Allegro Hand example:

```python
self.obs_buf[:, action_obs_start:action_obs_start + 16] = self.actions[:, :16]

# another_hand
another_hand_start = action_obs_start + 16
...
self.obs_buf[:, action_another_obs_start:action_another_obs_start + 16] = self.actions[:, 16:]

obj_obs_start = action_another_obs_start + 16  # 144
```

Sources: [docs/Change-the-type-of-dexterous-hand.md:26-36]()

## Configuring DoF Parameters

You need to configure the DoF parameters for your new hand type, including:

1. DoF limits (upper and lower)
2. Target positions
3. Control parameters

```mermaid
flowchart TD
    subgraph "DoF Configuration Process"
        A["Define DoF Limits<br/>(Upper/Lower)"] --> B["Set Actuated<br/>DoF Indices"]
        B --> C["Configure Target<br/>Positions"]
        C --> D["Apply Control<br/>Parameters"]
    end
```

For the Allegro Hand example:

```python
self.cur_targets[:, self.actuated_dof_indices] = scale(self.actions[:, :16],
                                                    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices], 
                                                    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices])

self.cur_targets[:, self.actuated_dof_indices] = self.act_moving_average * self.cur_targets[:,
                                                                                        self.actuated_dof_indices] + 
                                                (1.0 - self.act_moving_average) * self.prev_targets[:, self.actuated_dof_indices]

self.cur_targets[:, self.actuated_dof_indices] = tensor_clamp(self.cur_targets[:, self.actuated_dof_indices],
                                                            self.allegro_hand_dof_lower_limits[self.actuated_dof_indices], 
                                                            self.allegro_hand_dof_upper_limits[self.actuated_dof_indices])
```

Similar adjustments are needed for the second hand in multi-agent scenarios.

Sources: [docs/Change-the-type-of-dexterous-hand.md:37-52]()

## Setting Initial Positions

The initial positions and orientations of the hands must be set appropriately for your task:

```python
allegro_hand_start_pose = gymapi.Transform()
allegro_hand_start_pose.p = gymapi.Vec3(*get_axis_params(0.5, self.up_axis_idx))
allegro_hand_start_pose.r = gymapi.Quat().from_euler_zyx(1.571, -1.571, 0)

allegro_another_hand_start_pose = gymapi.Transform()
allegro_another_hand_start_pose.p = gymapi.Vec3(0, -0.4, 0.5)
allegro_another_hand_start_pose.r = gymapi.Quat().from_euler_zyx(-1.571, -1.571, 0)
```

Sources: [docs/Change-the-type-of-dexterous-hand.md:53-62]()

## Integration with Task Environments

To fully integrate your new hand type with the task environments, you need to:

1. Create a new task class (e.g., `AllegroHandOver`)
2. Create a corresponding configuration file
3. Register the task in the task registry

```mermaid
flowchart TD
    subgraph "Task Integration"
        A["Create Task Class<br/>(e.g., AllegroHandOver)"] --> B["Create Config File<br/>(cfg/allegro_hand_over.yaml)"]
        B --> C["Register Task in<br/>parse_task.py"]
        C --> D["Add Task to<br/>Command Line Interface"]
    end
```

Sources: [docs/customize-the-environment.md:112-134]()

### Creating a New Task Class

Create a new Python file in the `bidexhands/tasks/` directory:

```python
class AllegroHandOver(BaseTask):
    # Implementation details
```

Sources: [docs/customize-the-environment.md:113-117]()

### Creating a Configuration File

Create a YAML configuration file in the `bidexhands/cfg/` directory:

```
bidexhands/cfg/allegro_hand_over.yaml
```

Sources: [docs/customize-the-environment.md:118-121]()

### Registering the Task

Add your task to the task registry in `bidexhands/utils/parse_task.py`:

```python
from bidexhands.tasks.allegro_hand_over import AllegroHandOver
```

And update the task list in the appropriate function:

```python
if args.task in ["ShadowHandOver", "AllegroHandOver", ...]:
    # Task handling code
```

Sources: [docs/customize-the-environment.md:122-134]()

## Common Issues and Solutions

When integrating new hand types, you may encounter several common issues:

### Object Size Compatibility

If the object is too large for the hand to manipulate:

```python
# Reduce object size
self.gym.set_actor_scale(env_ptr, object_handle, 0.3)

# Or adjust object position
object_start_pose = gymapi.Transform()
object_start_pose.p = gymapi.Vec3()
object_start_pose.r = gymapi.Quat().from_euler_zyx(0, -0.7, 0)
pose_dx, pose_dy, pose_dz = -0, 0.45, -0.0
```

Sources: [docs/customize-the-environment.md:32-46]()

### Multi-Joint Objects

For objects with multiple joints:

```python
# Adjust aggregate body count
max_agg_bodies = self.num_shadow_hand_bodies * 2 + 2
max_agg_shapes = self.num_shadow_hand_shapes * 2 + 2

# Handle DoF force tensor
dof_force_tensor = self.gym.acquire_dof_force_tensor(self.sim)
self.dof_force_tensor = gymtorch.wrap_tensor(dof_force_tensor).view(self.num_envs, self.num_shadow_hand_dofs * 2 + 4)
self.dof_force_tensor = self.dof_force_tensor[:, :48]
```

Sources: [docs/customize-the-environment.md:47-59]()

## Complete Integration Example

The following diagram illustrates the complete integration process for a new hand type:

```mermaid
graph TD
    subgraph "Hand Integration Workflow"
        A["1. Prepare Hand Model<br/>URDF/MJCF Files"] --> B["2. Create Task Class<br/>in bidexhands/tasks/"]
        B --> C["3. Create Config File<br/>in bidexhands/cfg/"]
        C --> D["4. Register Task<br/>in parse_task.py"]
        D --> E["5. Adjust Action Space<br/>and Observation Space"]
        E --> F["6. Configure DoF<br/>Parameters and Limits"]
        F --> G["7. Set Initial Positions<br/>and Orientations"]
        G --> H["8. Test and Debug<br/>with --task flag"]
    end
    
    subgraph "Code Structure"
        Task["Task Class<br/>(e.g., AllegroHandOver)"] --> BaseTask["BaseTask<br/>Abstract Base Class"]
        Task --> Config["YAML Config<br/>(e.g., allegro_hand_over.yaml)"]
        Task --> Model["Hand Model Files<br/>(URDF/MJCF)"]
        Task --> Registry["Task Registry<br/>(parse_task.py)"]
    end
```

Sources: [docs/Change-the-type-of-dexterous-hand.md:1-62](), [docs/customize-the-environment.md:112-134]()

## Summary

Adding a new hand type to the Bi-DexHands framework involves:

1. Preparing the hand model files (URDF/MJCF)
2. Importing the model into the environment
3. Adjusting action and observation space dimensions
4. Configuring DoF parameters and limits
5. Setting initial positions and orientations
6. Creating and registering a new task class
7. Creating a configuration file

By following these steps, you can extend the framework to support various dexterous hand models beyond the default Shadow Hand.

---

# Page: Adding Robotic Arms

# Adding Robotic Arms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md](docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md)
- [docs/Change-the-type-of-dexterous-hand.md](docs/Change-the-type-of-dexterous-hand.md)
- [docs/customize-the-environment.md](docs/customize-the-environment.md)

</details>



## Purpose and Scope

This document explains how to add robotic arms to drive dexterous hands in the DexterousHands framework. Adding robotic arms makes the environment more realistic and is an important step for sim2real transfer, as it minimizes the reality gap by providing a more physically plausible base for the hand. This guide covers:

- How to integrate robotic arm models with dexterous hands
- How to configure the action space and control methods
- How to adjust initial positions and handle DoF-related modifications

For information about adding different types of dexterous hands without robotic arms, see [Adding New Hand Types](#6.1).

## Overview

Adding a robotic arm to a dexterous hand involves combining the URDF/MJCF models of both components, adjusting the action space to include the arm's degrees of freedom (DoFs), and modifying the control scheme to handle the combined system.

```mermaid
flowchart TD
    subgraph "Integration Process"
        A["1. Combine Model Files"] --> B["2. Adjust Action Space"]
        B --> C["3. Configure Control Method"]
        C --> D["4. Set Initial Positions"]
        D --> E["5. Update Observation Space"]
    end
```

Sources: [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:1-47]()

## Example Implementation

The framework includes an example implementation of an Allegro Hand with an X-Arm 6 robotic arm for the Catch Underarm task. This can be run using:

```
--task=AllegroHandCatchUnderarm --algo=ppo
```

```mermaid
graph TB
    subgraph "Robotic Arm + Dexterous Hand System"
        RoboticArm["Robotic Arm (e.g., X-Arm 6)"]
        DexterousHand["Dexterous Hand (e.g., Allegro Hand)"]
        
        subgraph "Control System"
            ArmControl["Arm DoF Control (6 DoFs)"]
            HandControl["Hand DoF Control (16 DoFs)"]
        end
        
        subgraph "Action Space"
            VelocityControl["Velocity Control for Arm"]
            PositionControl["Position Control for Hand"]
        end
        
        RoboticArm --> ArmControl
        DexterousHand --> HandControl
        ArmControl --> VelocityControl
        HandControl --> PositionControl
    end
```

Sources: [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:1-9]()

## Step 1: Combining Model Files

The first step is to prepare and load the URDF/MJCF model files for both the robotic arm and the dexterous hand.

### Loading the Combined Model

```python
allegro_hand_asset_file = "urdf/xarm_description/urdf/xarm6.urdf"
allegro_hand_another_asset_file = "urdf/xarm_description/urdf/xarm6.urdf"
```

The URDF file should contain both the robotic arm and the dexterous hand in the correct configuration, with the hand properly attached to the arm's end effector.

Sources: [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:10-15]()

## Step 2: Adjusting the Action Space

When adding a robotic arm, you need to modify the action space to include the additional DoFs of the arm. This typically involves:

1. Updating the total number of actions
2. Defining which actions control the arm and which control the hand
3. Setting appropriate action scaling and limits

### Example Action Space Configuration

For a system with an X-Arm 6 (6 DoFs) and an Allegro Hand (16 DoFs), the total action space would be 22 DoFs per hand. In a bimanual setup with two arms and hands, this would result in 44 total DoFs.

```mermaid
graph LR
    subgraph "Single Arm+Hand Action Space (22 DoFs)"
        A1["Arm Actions (6 DoFs)"]
        A2["Hand Actions (16 DoFs)"]
    end
    
    subgraph "Bimanual Action Space (44 DoFs)"
        B1["Left Arm Actions (6 DoFs)"]
        B2["Left Hand Actions (16 DoFs)"]
        B3["Right Arm Actions (6 DoFs)"]
        B4["Right Hand Actions (16 DoFs)"]
    end
    
    A1 --- A2
    B1 --- B2 --- B3 --- B4
```

Sources: [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:16-37]()

## Step 3: Configuring Control Methods

Different control methods can be used for the robotic arm and the dexterous hand. The example implementation uses:

- **Velocity control** for the robotic arm
- **Position control** for the dexterous hand

### Velocity Control for the Arm

```python
# x-arm control
targets = self.prev_targets[:, :6] + self.allegro_hand_dof_speed_scale * self.dt * self.actions[:, :6]
self.cur_targets[:, :6] = tensor_clamp(targets,
                        self.allegro_hand_dof_lower_limits[:6], self.allegro_hand_dof_upper_limits[:6])
```

This approach uses the action values as velocity commands, integrating them over time to get position targets.

### Position Control for the Hand

```python
self.cur_targets[:, self.actuated_dof_indices + 6] = scale(self.actions[:, 6:22],
                                                        self.allegro_hand_dof_lower_limits[self.actuated_dof_indices + 6], 
                                                        self.allegro_hand_dof_upper_limits[self.actuated_dof_indices + 6])
self.cur_targets[:, self.actuated_dof_indices + 6] = tensor_clamp(self.cur_targets[:, self.actuated_dof_indices + 6],
                                                                self.allegro_hand_dof_lower_limits[self.actuated_dof_indices + 6], 
                                                                self.allegro_hand_dof_upper_limits[self.actuated_dof_indices + 6])
```

This approach directly maps action values to position targets for the hand joints.

Sources: [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:16-37]()

## Step 4: Setting Initial Positions

The initial positions of the robotic arm's DoFs need to be set appropriately to ensure a realistic starting configuration.

```python
# create some wrapper tensors for different slices
self.allegro_hand_default_dof_pos = torch.zeros(self.num_allegro_hand_dofs, dtype=torch.float, device=self.device)
self.allegro_hand_default_dof_pos[:6] = torch.tensor([0, 0, -1, 3.14, 0.57, 3.14], dtype=torch.float, device=self.device)
```

This sets the initial joint angles for the X-Arm 6, positioning it in a suitable configuration for the task.

Sources: [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:41-46]()

## Step 5: Updating the Observation Space

When adding a robotic arm, you also need to update the observation space to include the arm's state information. This typically includes:

1. Joint positions
2. Joint velocities
3. End-effector position and orientation

The observation space dimensions need to be adjusted accordingly in the environment class.

```mermaid
graph TD
    subgraph "Observation Space Components"
        A["Arm Joint Positions"]
        B["Arm Joint Velocities"]
        C["Hand Joint Positions"]
        D["Hand Joint Velocities"]
        E["Object State"]
        F["Goal State"]
    end
    
    subgraph "Observation Vector"
        OBS["Full Observation Vector"]
    end
    
    A --> OBS
    B --> OBS
    C --> OBS
    D --> OBS
    E --> OBS
    F --> OBS
```

## Common Challenges and Solutions

### Handling Multiple DoFs

When working with combined arm and hand systems, you need to carefully manage the indices of the DoFs to ensure proper control.

For example, in a bimanual setup with X-Arm 6 and Allegro Hand:
- First arm: DoFs 0-5
- First hand: DoFs 6-21
- Second arm: DoFs 22-27
- Second hand: DoFs 28-43

### Adjusting Simulation Parameters

You may need to adjust simulation parameters such as:

- Joint stiffness and damping
- Control frequency
- Force limits

These parameters can significantly affect the stability and realism of the simulation.

### Sim2Real Considerations

When designing for sim2real transfer, consider:

1. Using realistic joint limits and dynamics parameters
2. Implementing control methods that can be transferred to real hardware
3. Adding sensor noise to make the policy more robust

## Alternative Control Methods

While the example uses velocity control for the arm, other control methods can be implemented:

1. **Inverse Kinematics (IK)**: Calculate joint angles to achieve a desired end-effector pose
2. **Operational Space Control**: Control the end-effector directly in Cartesian space
3. **Torque Control**: Apply torques directly to the joints

The choice of control method depends on the specific requirements of your task and the capabilities of your target hardware.

## Conclusion

Adding robotic arms to dexterous hands in the DexterousHands framework enhances realism and facilitates sim2real transfer. By following the steps outlined in this guide, you can integrate various robotic arms with different dexterous hands to create more complex and realistic manipulation scenarios.

For information on creating entirely new environments with custom objects and tasks, see [Creating Custom Environments](#6.3).

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md](docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md)
- [docs/Change-the-type-of-dexterous-hand.md](docs/Change-the-type-of-dexterous-hand.md)
- [docs/customize-the-environment.md](docs/customize-the-environment.md)

</details>



This guide explains how to create custom environments in the DexterousHands framework. It covers how to modify existing environments with new objects, create entirely new tasks, and customize various aspects of the simulation environment.

For information about adding new hand types, see [Adding New Hand Types](#6.1). For information about adding robotic arms, see [Adding Robotic Arms](#6.2).

## Overview

The DexterousHands framework allows you to create custom environments in three main ways:

1. **Replacing objects** in existing tasks with items from YCB or Sapien datasets
2. **Creating entirely new tasks** with custom objects and reward functions
3. **Extending existing tasks** with new functionality

```mermaid
flowchart TD
    subgraph "Custom Environment Creation Process"
        A["Choose Approach"] --> B1["Modify Existing Task"]
        A --> B2["Create New Task"]
        
        B1 --> C1["Replace Objects"]
        B1 --> C2["Modify Reward Function"]
        B1 --> C3["Adjust Task Parameters"]
        
        B2 --> D1["Create Task Class"]
        B2 --> D2["Create Config File"]
        B2 --> D3["Register Task"]
        
        C1 --> E1["YCB Dataset Objects"]
        C1 --> E2["Sapien Dataset Objects"]
        C1 --> E3["Custom Objects"]
        
        D1 --> F1["Inherit from BaseTask"]
        D2 --> F2["Define YAML Configuration"]
        D3 --> F3["Update parse_task.py"]
    end
```

Sources: [docs/customize-the-environment.md:1-135]()

## Replacing Objects in Existing Tasks

You can replace objects in existing tasks with items from the YCB dataset or Sapien dataset. This allows you to quickly create variations of existing tasks with different objects.

### Using YCB Dataset Objects

The YCB dataset is suitable for tasks like:
- ShadowHandOver
- ShadowHandCatchUnderarm
- ShadowHandCatchOver2Underarm
- ShadowHandCatchAbreast
- ShadowHandTwoCatchUnderarm

To replace an object with one from the YCB dataset:

1. Place the model file in the appropriate directory (e.g., `assets/urdf/ycb/011_banana/011_banana.urdf`)
2. Add the model path to the asset files dictionary in your task file
3. Update the object reference in the task's configuration file

```mermaid
flowchart LR
    subgraph "YCB Object Integration"
        A["Place Model File in assets/urdf/ycb/"] --> B["Add Path to asset_files_dict"]
        B --> C["Update Object in Config YAML"]
        C --> D["Adjust Object Scale if Needed"]
        D --> E["Handle Multiple Joints if Present"]
    end
```

Example code for adding a YCB object to the asset files dictionary:

```python
self.asset_files_dict = {
    "block": "urdf/objects/cube_multicolor.urdf",
    "egg": "mjcf/open_ai_assets/hand/egg.xml",
    "pen": "mjcf/open_ai_assets/hand/pen.xml",
    "ycb/banana": "urdf/ycb/011_banana/011_banana.urdf",
    "ycb/can": "urdf/ycb/010_potted_meat_can/010_potted_meat_can.urdf",
    "ycb/mug": "urdf/ycb/025_mug/025_mug.urdf",
    "ycb/brick": "urdf/ycb/061_foam_brick/061_foam_brick.urdf"
}
```

#### Common Adjustments for YCB Objects

You may need to make the following adjustments:

1. **Scaling objects** that are too large for the hand:
   ```python
   self.gym.set_actor_scale(env_ptr, object_handle, 0.3)
   ```

2. **Adjusting initialization positions** of objects and targets:
   ```python
   object_start_pose = gymapi.Transform()
   object_start_pose.p = gymapi.Vec3()
   object_start_pose.r = gymapi.Quat().from_euler_zyx(0, -0.7, 0)
   pose_dx, pose_dy, pose_dz = -0, 0.45, -0.0
   
   object_start_pose.p.x = shadow_hand_start_pose.p.x + pose_dx
   object_start_pose.p.y = shadow_hand_start_pose.p.y + pose_dy
   object_start_pose.p.z = shadow_hand_start_pose.p.z + pose_dz
   ```

3. **Handling objects with multiple joints**:
   - Update the aggregate body count:
     ```python
     max_agg_bodies = self.num_shadow_hand_bodies * 2 + 2
     max_agg_shapes = self.num_shadow_hand_shapes * 2 + 2
     ```
   - Adjust DOF force tensor handling:
     ```python
     dof_force_tensor = self.gym.acquire_dof_force_tensor(self.sim)
     self.dof_force_tensor = gymtorch.wrap_tensor(dof_force_tensor).view(self.num_envs, self.num_shadow_hand_dofs * 2 + 4)
     self.dof_force_tensor = self.dof_force_tensor[:, :48]
     ```

Sources: [docs/customize-the-environment.md:8-59]()

### Using Sapien Dataset Objects

The Sapien dataset is suitable for more complex tasks that require auxiliary grasping points. Using Sapien objects involves:

1. Modifying the model files and handling aggregate bodies and DOF forces
2. Defining auxiliary grasping points for the reward function
3. Handling object reset logic

```mermaid
flowchart TD
    subgraph "Sapien Object Integration"
        A["Modify Model Files"] --> B["Handle Aggregate Bodies"]
        A --> C["Handle DOF Forces"]
        
        D["Define Auxiliary Grasping Points"] --> E["Get Body Poses"]
        E --> F["Translate to Desired Points"]
        F --> G["Use Debug Visualization to Verify"]
        
        H["Handle Object Reset"] --> I["Reset Object DOF Positions"]
        I --> J["Reset Object DOF Velocities"]
        J --> K["Update Target Tensors"]
    end
```

#### Defining Auxiliary Grasping Points

To define auxiliary grasping points for the reward function:

1. Get the pose of the relevant body in the model:
   ```python
   self.door_left_handle_pos = self.rigid_body_states[:, 26 * 2 + 3, 0:3]
   self.door_left_handle_rot = self.rigid_body_states[:, 26 * 2 + 3, 3:7]
   ```

2. Translate along the axes to obtain the auxiliary point position:
   ```python
   self.door_left_handle_pos = self.door_left_handle_pos + quat_apply(self.door_left_handle_rot, 
       to_torch([0, 1, 0], device=self.device).repeat(self.num_envs, 1) * -0.5)
   self.door_left_handle_pos = self.door_left_handle_pos + quat_apply(self.door_left_handle_rot, 
       to_torch([1, 0, 0], device=self.device).repeat(self.num_envs, 1) * -0.39)
   self.door_left_handle_pos = self.door_left_handle_pos + quat_apply(self.door_left_handle_rot, 
       to_torch([0, 0, 1], device=self.device).repeat(self.num_envs, 1) * -0.04)
   ```

3. Use debug visualization to verify the position:
   - Enable debug visualization in the config file:
     ```yaml
     enableDebugVis: True
     ```
   - Add visualization code in your task file to see the points in the render

#### Handling Object Reset

When resetting the environment, you need to handle the DOFs of the object:

```python
self.object_dof_pos[env_ids, :] = to_torch([0, 0], device=self.device)
self.goal_object_dof_pos[env_ids, :] = to_torch([0, 0], device=self.device)
self.object_dof_vel[env_ids, :] = to_torch([0, 0], device=self.device)
self.goal_object_dof_vel[env_ids, :] = to_torch([0, 0], device=self.device)

# Update target tensors
self.prev_targets[env_ids, self.num_shadow_hand_dofs*2:self.num_shadow_hand_dofs*2 + 2] = to_torch([0, 0], device=self.device)
self.cur_targets[env_ids, self.num_shadow_hand_dofs*2:self.num_shadow_hand_dofs*2 + 2] = to_torch([0, 0], device=self.device)
```

Sources: [docs/customize-the-environment.md:61-109]()

## Creating Entirely New Tasks

Creating a new task from scratch involves three main steps:

1. Creating a task class file
2. Creating a configuration file
3. Registering the task in the framework

```mermaid
flowchart LR
    subgraph "New Task Creation Process"
        A["Create Task Class File"] --> B["Inherit from BaseTask"]
        B --> C["Implement Required Methods"]
        
        D["Create Config YAML File"] --> E["Define Environment Parameters"]
        E --> F["Set Reward Parameters"]
        
        G["Register Task"] --> H["Update parse_task.py"]
        H --> I["Add Task to Task List"]
        
        C --> J["Test Task"]
        F --> J
        I --> J
    end
```

### Step 1: Create a Task Class

Create a new Python file in the `bidexhands/tasks/` directory that inherits from `BaseTask`:

```python
class YourNewTask(BaseTask):
    def __init__(self, cfg, sim_params, physics_engine, device_type, device_id, headless):
        super().__init__(cfg, sim_params, physics_engine, device_type, device_id, headless)
        # Your initialization code here
        
    def create_sim(self):
        # Create simulation environment
        
    def _create_ground_plane(self):
        # Create ground plane
        
    def _create_envs(self, num_envs, spacing, num_per_row):
        # Create environments
        
    def compute_reward(self, actions):
        # Compute reward function
        
    def compute_observations(self):
        # Compute observations
        
    def reset(self, env_ids=None):
        # Reset logic
        
    def pre_physics_step(self, actions):
        # Pre-physics step logic
        
    def post_physics_step(self):
        # Post-physics step logic
```

### Step 2: Create a Configuration File

Create a YAML configuration file in the `bidexhands/cfg/` directory:

```yaml
# bidexhands/cfg/YourNewTask.yaml
env:
  numEnvs: 4096
  envSpacing: 1.5
  episodeLength: 100
  enableDebugVis: False
  
  # Task-specific parameters
  # ...
  
  # Reward parameters
  # ...
```

### Step 3: Register the Task

1. Add your task to the task list in the appropriate files:

   ```python
   if args.task in ["ShadowHandOver", "ShadowHandCatchUnderarm", "YourNewTask"]:
       # Task handling code
   ```

2. Import your task class in `bidexhands/utils/parse_task.py`:

   ```python
   from bidexhands.tasks.your_new_task import YourNewTask
   ```

3. Add your task to the task creation logic in `parse_task.py`

Sources: [docs/customize-the-environment.md:111-134]()

## Task Components and Customization

When creating or modifying tasks, you'll need to understand and customize several key components:

```mermaid
flowchart TD
    subgraph "Task Components"
        A["BaseTask"] --> B["Environment Creation"]
        A --> C["Observation Space"]
        A --> D["Action Space"]
        A --> E["Reward Function"]
        A --> F["Reset Logic"]
        
        B --> B1["Object Loading"]
        B --> B2["Hand Initialization"]
        B --> B3["Physics Parameters"]
        
        C --> C1["State Observations"]
        C --> C2["Visual Observations"]
        
        D --> D1["Joint Position Control"]
        D --> D2["Joint Velocity Control"]
        
        E --> E1["Goal-based Rewards"]
        E --> E2["Auxiliary Rewards"]
        E --> E3["Penalty Terms"]
        
        F --> F1["Environment Reset"]
        F --> F2["Object Reset"]
        F --> F3["Goal Reset"]
    end
```

### Environment Creation

The environment creation process involves:

1. **Loading objects**: Define the objects to be used in the task
2. **Initializing hands**: Set up the dexterous hands with appropriate poses
3. **Setting physics parameters**: Configure collision, friction, and other physics properties

### Observation Space

The observation space typically includes:

1. **Hand state**: Joint positions, velocities, and other hand-related information
2. **Object state**: Position, orientation, and other object-related information
3. **Goal information**: Target positions or states
4. **Optional visual observations**: Point cloud data if using visual observations

### Action Space

The action space defines how the agent controls the hands:

1. **Joint position control**: Setting target joint positions
2. **Joint velocity control**: Setting joint velocities (used for robotic arms)

### Reward Function

The reward function guides the learning process:

1. **Goal-based rewards**: Rewards for achieving the task objective
2. **Auxiliary rewards**: Additional rewards to guide learning (e.g., reaching, grasping)
3. **Penalty terms**: Penalties for undesired behaviors (e.g., excessive force, dropping objects)

### Reset Logic

The reset logic defines how the environment is reset between episodes:

1. **Environment reset**: Resetting the entire environment
2. **Object reset**: Resetting object positions and states
3. **Goal reset**: Setting new goals for the task

## Example: Customizing an Existing Task

Here's an example of how to customize the ShadowHandOver task to use a different object and modify the reward function:

1. **Create a new file** based on an existing task:
   ```python
   # bidexhands/tasks/shadow_hand_custom_over.py
   from bidexhands.tasks.shadow_hand_over import ShadowHandOver
   
   class ShadowHandCustomOver(ShadowHandOver):
       def __init__(self, cfg, sim_params, physics_engine, device_type, device_id, headless):
           super().__init__(cfg, sim_params, physics_engine, device_type, device_id, headless)
           # Custom initialization
           
       def compute_reward(self, actions):
           # Custom reward function
           # ...
           
       # Override other methods as needed
   ```

2. **Create a configuration file**:
   ```yaml
   # bidexhands/cfg/shadow_hand_custom_over.yaml
   # Copy from shadow_hand_over.yaml and modify as needed
   ```

3. **Register the task** in `parse_task.py`

4. **Run the task**:
   ```bash
   python train.py --task=ShadowHandCustomOver --algo=ppo
   ```

## Debugging Custom Environments

When creating custom environments, debugging is essential. The framework provides several tools:

1. **Debug visualization**: Enable debug visualization in the config file:
   ```yaml
   enableDebugVis: True
   ```

2. **Reward component analysis**: Print individual reward components to understand their contribution:
   ```python
   print(f"Reward components: goal={goal_reward}, aux={auxiliary_reward}, penalty={penalty}")
   ```

3. **State inspection**: Print state information to debug observation and action spaces:
   ```python
   print(f"Hand state: {self.hand_dof_pos[0]}")
   print(f"Object state: {self.object_pos[0]}")
   ```

## Conclusion

Creating custom environments in the DexterousHands framework allows you to design and test a wide range of dexterous manipulation tasks. By understanding the key components of tasks and how to customize them, you can create environments that suit your specific research needs.

For more information on specific aspects of the framework, refer to:
- [Adding New Hand Types](#6.1) for using different dexterous hands
- [Adding Robotic Arms](#6.2) for attaching robotic arms to dexterous hands
- [Visual Observations](#7) for using point cloud processing and visual input

---

# Page: Visual Observations

# Visual Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/image_folder/point_cloud/point_cloud.png](assets/image_folder/point_cloud/point_cloud.png)
- [assets/image_folder/point_cloud/point_cloud_image.png](assets/image_folder/point_cloud/point_cloud_image.png)
- [assets/image_folder/point_cloud/point_cloud_open3d.png](assets/image_folder/point_cloud/point_cloud_open3d.png)
- [docs/point-cloud.md](docs/point-cloud.md)

</details>



This page documents the visual observation system in the DexterousHands framework, which enables the use of point cloud data and RGB/RGBD images as input for reinforcement learning with dexterous manipulation tasks. While the default configuration uses state-based observations for performance reasons, this system provides an alternative approach for perception-based control.

For information about the standard state-based observation system, see the Task Environments page [4](#4).

## Overview

The DexterousHands framework supports visual observations through a camera system that can capture depth images and convert them to point clouds. This capability allows for more realistic perception-based control scenarios, though at a significant performance cost compared to state-based observations.

```mermaid
flowchart TD
    subgraph "Visual Observation Pipeline"
        Camera["Camera Sensor"]
        DepthImg["Depth Image"]
        PointCloud["Point Cloud"]
        Downsampling["Point Cloud Downsampling"]
        FeatureExtraction["Feature Extraction (PointNet)"]
        ObsBuffer["Observation Buffer"]
        
        Camera --> DepthImg
        DepthImg --> PointCloud
        PointCloud --> Downsampling
        Downsampling --> FeatureExtraction
        FeatureExtraction --> ObsBuffer
    end
    
    subgraph "Training Loop"
        ObsBuffer --> PolicyNetwork["Policy Network"]
        PolicyNetwork --> Actions["Action Selection"]
        Actions --> Environment["Environment Step"]
        Environment --> ObsBuffer
    end
```

Sources: [docs/point-cloud.md:7-11](). [docs/point-cloud.md:54-59]().

## Camera System

The camera system is built on top of Isaac Gym's camera capabilities. Each environment can have one or more cameras attached to it, which can capture RGB and depth images.

### Camera Configuration

The camera properties are configured at initialization time, including resolution, position, and orientation.

```python
self.camera_props = gymapi.CameraProperties()
self.camera_props.width = 256
self.camera_props.height = 256
self.camera_props.enable_tensors = True
```

Sources: [docs/point-cloud.md:12-16]().

### Camera Creation and Placement

Cameras are created for each environment and positioned to capture the relevant scene:

```python
camera_handle = self.gym.create_camera_sensor(env_ptr, self.camera_props)
self.gym.set_camera_location(camera_handle, env_ptr, 
                            gymapi.Vec3(0.25, -0.5, 0.75), 
                            gymapi.Vec3(-0.24, -0.5, 0))
```

Sources: [docs/point-cloud.md:34-36]().

### Camera Matrices

To convert depth images to 3D point clouds, the system needs access to the camera's view and projection matrices:

```python
cam_vinv = torch.inverse((torch.tensor(
    self.gym.get_camera_view_matrix(self.sim, env_ptr, camera_handle)))).to(self.device)
cam_proj = torch.tensor(
    self.gym.get_camera_proj_matrix(self.sim, env_ptr, camera_handle), 
    device=self.device)
```

Sources: [docs/point-cloud.md:47-52]().

## Point Cloud Generation

The system converts depth images to point clouds using GPU-accelerated operations for efficiency.

```mermaid
flowchart LR
    subgraph "Depth to Point Cloud Conversion"
        DepthBuffer["Depth Buffer"]
        Intrinsics["Camera Intrinsics"]
        Extrinsics["Camera Extrinsics"]
        PixelCoords["Pixel Coordinates"]
        
        DepthBuffer --> Unprojection["Unprojection"]
        Intrinsics --> Unprojection
        PixelCoords --> Unprojection
        
        Unprojection --> CameraSpace["Camera Space Points"]
        CameraSpace --> Transform["Transform"]
        Extrinsics --> Transform
        
        Transform --> WorldSpace["World Space Points"]
        WorldSpace --> Filtering["Depth Filtering"]
        
        Filtering --> FinalPoints["Final Point Cloud"]
    end
```

Sources: [docs/point-cloud.md:54-87]().

### Depth Image to Point Cloud Conversion

The conversion from depth images to point clouds is performed using a JIT-compiled function for efficiency:

```python
@torch.jit.script
def depth_image_to_point_cloud_GPU(camera_tensor, camera_view_matrix_inv, 
                                  camera_proj_matrix, u, v, width:float, 
                                  height:float, depth_bar:float, device:torch.device):
    depth_buffer = camera_tensor.to(device)
    vinv = camera_view_matrix_inv
    proj = camera_proj_matrix
    fu = 2/proj[0, 0]
    fv = 2/proj[1, 1]

    centerU = width/2
    centerV = height/2

    Z = depth_buffer
    X = -(u-centerU)/width * Z * fu
    Y = (v-centerV)/height * Z * fv

    Z = Z.view(-1)
    valid = Z > -depth_bar
    X = X.view(-1)
    Y = Y.view(-1)

    position = torch.vstack((X, Y, Z, torch.ones(len(X), device=device)))[:, valid]
    position = position.permute(1, 0)
    position = position@vinv

    points = position[:, 0:3]

    return points
```

This function:
1. Takes the depth buffer and camera matrices as input
2. Computes the 3D position of each pixel using the camera's intrinsic parameters
3. Transforms the points from camera space to world space
4. Filters out invalid points (e.g., those with negative depth values)

Sources: [docs/point-cloud.md:60-86]().

### Point Cloud Downsampling

To reduce computational complexity, the point cloud is downsampled to a fixed number of points:

```python
selected_points = self.sample_points(points, 
                                    sample_num=self.pointCloudDownsampleNum, 
                                    sample_mathed='random')
```

Sources: [docs/point-cloud.md:58-59]().

## Integration with Observation Space

The downsampled point cloud is integrated into the observation space of the environment, allowing policies to make decisions based on visual information.

```mermaid
flowchart TD
    subgraph "Observation Space"
        PointCloudObs["Point Cloud Observation"]
        StateObs["State Observation (Optional)"]
        
        PointCloudObs --> CombinedObs["Combined Observation"]
        StateObs --> CombinedObs
    end
    
    subgraph "Policy Network"
        CombinedObs --> PointNetEncoder["PointNet Encoder"]
        PointNetEncoder --> FeatureVector["Feature Vector"]
        StateObs --> StateEncoder["State Encoder (Optional)"]
        StateEncoder --> StateFeatures["State Features (Optional)"]
        
        FeatureVector --> MergedFeatures["Merged Features"]
        StateFeatures --> MergedFeatures
        
        MergedFeatures --> PolicyLayers["Policy Layers"]
        PolicyLayers --> ActionDistribution["Action Distribution"]
    end
```

Sources: [docs/point-cloud.md:54-59](). [docs/point-cloud.md:97-103]().

## Performance Considerations

Using visual observations comes with significant performance trade-offs compared to state-based observations.

### Performance Comparison

| Observation Type | FPS (RTX 3090) | Max Environments |
|------------------|----------------|------------------|
| Point Cloud      | ~200           | 256              |
| Full State       | 30,000+        | 16,000+          |

The dramatic difference in performance is primarily due to Isaac Gym's limited parallelism for camera operations, which must process environments serially rather than in parallel.

Sources: [docs/point-cloud.md:97-103]().

### Visualization Tools

The framework includes tools for visualizing both the raw camera images and the processed point clouds:

```python
self.camera_rgba_debug_fig = plt.figure("CAMERA_RGBD_DEBUG")
camera_rgba_image = self.camera_visulization(is_depth_image=False)
plt.imshow(camera_rgba_image)
plt.pause(1e-9)
```

This allows for debugging and verification of the visual observation pipeline.

Sources: [docs/point-cloud.md:26-31]().

## Example Implementation

A complete example of using point cloud observations is provided in the `shadow_hand_point_cloud.py` task file. This implementation demonstrates:

1. Setting up cameras for each environment
2. Capturing depth images
3. Converting depth images to point clouds
4. Downsampling point clouds
5. Using point clouds as input to a policy network

Sources: [docs/point-cloud.md:7-11]().

## Conclusion

While the DexterousHands framework primarily uses state-based observations for performance reasons, the visual observation system provides an important alternative for perception-based control. This system enables research into more realistic scenarios where full state information may not be available, at the cost of reduced training throughput.

The performance limitations are primarily due to Isaac Gym's camera implementation rather than the point cloud processing itself, which is optimized using GPU acceleration and JIT compilation.

Sources: [docs/point-cloud.md:97-103]().

---

# Page: Assets and Demos

# Assets and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/image_folder/0v2.gif](assets/image_folder/0v2.gif)
- [assets/image_folder/1v2.gif](assets/image_folder/1v2.gif)
- [assets/image_folder/2v2.gif](assets/image_folder/2v2.gif)
- [assets/image_folder/3v2.gif](assets/image_folder/3v2.gif)
- [assets/image_folder/door_open_inwardv2.gif](assets/image_folder/door_open_inwardv2.gif)
- [assets/image_folder/g&p.gif](assets/image_folder/g&p.gif)
- [assets/image_folder/hand_catch_underarmv2.gif](assets/image_folder/hand_catch_underarmv2.gif)
- [assets/image_folder/open_outwardv2.gif](assets/image_folder/open_outwardv2.gif)
- [assets/image_folder/pen.gif](assets/image_folder/pen.gif)
- [assets/image_folder/push_block.gif](assets/image_folder/push_block.gif)
- [assets/image_folder/quick_demo2.gif](assets/image_folder/quick_demo2.gif)
- [assets/image_folder/scissors.gif](assets/image_folder/scissors.gif)
- [assets/image_folder/swing_cup.gif](assets/image_folder/swing_cup.gif)
- [assets/image_folder/switch.gif](assets/image_folder/switch.gif)
- [assets/image_folder/two_catchv2.gif](assets/image_folder/two_catchv2.gif)

</details>



This page documents the visual demonstration materials and assets included with the Bi-DexHands framework. These assets serve to showcase the capabilities of various manipulation tasks and provide visual references for the implemented environments.

For information about the task environments themselves, see [Task Environments](#4). For training configuration and usage, see [Training System](#3).

## Asset Structure

The framework includes a collection of demonstration videos stored as GIF files in the `assets/image_folder/` directory. These visual assets correspond to the various manipulation tasks implemented in the framework and serve as reference materials for understanding task objectives and expected behaviors.

```mermaid
graph TB
    subgraph "Asset Organization"
        AssetDir["assets/image_folder/"]
        
        subgraph "Task Demonstrations"
            CatchDemos["Catching Tasks<br/>hand_catch_underarmv2.gif<br/>two_catchv2.gif"]
            DoorDemos["Door Manipulation<br/>door_open_inwardv2.gif<br/>open_outwardv2.gif"]
            ObjectDemos["Object Manipulation<br/>scissors.gif<br/>switch.gif<br/>push_block.gif<br/>g&p.gif"]
            NumberedDemos["Numbered Sequences<br/>0v2.gif, 1v2.gif<br/>2v2.gif, 3v2.gif"]
        end
        
        subgraph "Task Environments"
            ShadowHandCatch["ShadowHandCatchUnderarm<br/>ShadowHandTwoCatchUnderarm"]
            ShadowHandDoor["ShadowHandDoorOpenInward<br/>ShadowHandDoorOpenOutward"]
            ShadowHandObject["ShadowHandOpenScissors<br/>ShadowHandPushBlock<br/>ShadowHandGraspAndPlace"]
        end
    end
    
    AssetDir --> CatchDemos
    AssetDir --> DoorDemos
    AssetDir --> ObjectDemos
    AssetDir --> NumberedDemos
    
    CatchDemos -.-> ShadowHandCatch
    DoorDemos -.-> ShadowHandDoor
    ObjectDemos -.-> ShadowHandObject
    
    style AssetDir fill:#e1f5fe
    style CatchDemos fill:#e8f5e8
    style DoorDemos fill:#fff3e0
    style ObjectDemos fill:#f3e5f5
```

Sources: [assets/image_folder/hand_catch_underarmv2.gif:1-1](), [assets/image_folder/two_catchv2.gif:1-1](), [assets/image_folder/door_open_inwardv2.gif:1-1](), [assets/image_folder/open_outwardv2.gif:1-1]()

## Task Demonstration Catalog

The demonstration assets are organized by task category and show successful execution of various manipulation behaviors:

### Spatial Coordination Tasks

| Asset File | Task Environment | Description |
|------------|------------------|-------------|
| `hand_catch_underarmv2.gif` | `ShadowHandCatchUnderarm` | Single-hand catching with underarm configuration |
| `two_catchv2.gif` | `ShadowHandTwoCatchUnderarm` | Dual-hand coordination for catching objects |

### Environmental Interaction Tasks

| Asset File | Task Environment | Description |
|------------|------------------|-------------|
| `door_open_inwardv2.gif` | `ShadowHandDoorOpenInward` | Door opening with inward swing motion |
| `open_outwardv2.gif` | `ShadowHandDoorOpenOutward` | Door opening with outward swing motion |

### Object Manipulation Tasks

| Asset File | Task Environment | Description |
|------------|------------------|-------------|
| `scissors.gif` | `ShadowHandOpenScissors` | Cooperative scissors opening task |
| `switch.gif` | Switch manipulation | Toggle/switch operation task |
| `push_block.gif` | `ShadowHandPushBlock` | Block pushing manipulation |
| `g&p.gif` | `ShadowHandGraspAndPlace` | Grasp and place operations |

### Sequential Demonstrations

The numbered sequence files (`0v2.gif`, `1v2.gif`, `2v2.gif`, `3v2.gif`) appear to represent progressive demonstrations or different variants of manipulation tasks.

Sources: [assets/image_folder/scissors.gif:1-1](), [assets/image_folder/switch.gif:1-1](), [assets/image_folder/push_block.gif:1-1](), [assets/image_folder/g&p.gif:1-1]()

## Asset-Environment Mapping

The demonstration assets directly correspond to implemented task environments in the framework:

```mermaid
graph LR
    subgraph "Visual Assets"
        HandCatchGif["hand_catch_underarmv2.gif"]
        TwoCatchGif["two_catchv2.gif"]
        DoorInwardGif["door_open_inwardv2.gif"]
        DoorOutwardGif["open_outwardv2.gif"]
        ScissorsGif["scissors.gif"]
        PushBlockGif["push_block.gif"]
        GraspPlaceGif["g&p.gif"]
    end
    
    subgraph "Task Environment Classes"
        CatchUnderarm["ShadowHandCatchUnderarm"]
        TwoCatchUnderarm["ShadowHandTwoCatchUnderarm"]
        DoorOpenInward["ShadowHandDoorOpenInward"]
        DoorOpenOutward["ShadowHandDoorOpenOutward"]
        OpenScissors["ShadowHandOpenScissors"]
        PushBlock["ShadowHandPushBlock"]
        GraspAndPlace["ShadowHandGraspAndPlace"]
    end
    
    HandCatchGif --> CatchUnderarm
    TwoCatchGif --> TwoCatchUnderarm
    DoorInwardGif --> DoorOpenInward
    DoorOutwardGif --> DoorOpenOutward
    ScissorsGif --> OpenScissors
    PushBlockGif --> PushBlock
    GraspPlaceGif --> GraspAndPlace
```

Sources: [assets/image_folder/hand_catch_underarmv2.gif:1-1](), [assets/image_folder/two_catchv2.gif:1-1](), [assets/image_folder/door_open_inwardv2.gif:1-1](), [assets/image_folder/open_outwardv2.gif:1-1]()

## Usage and Integration

These demonstration assets serve multiple purposes within the framework:

1. **Reference Materials**: Visual examples of successful task execution for researchers and developers
2. **Benchmarking**: Expected behavior patterns for comparing trained policy performance
3. **Documentation**: Illustrative content for papers, presentations, and tutorials
4. **Debugging**: Reference points for identifying policy failures or unexpected behaviors

The assets are stored in standard GIF format for broad compatibility and can be integrated into documentation, web interfaces, or analysis tools. Each asset filename follows a consistent naming convention that relates to the corresponding task environment class names.

Sources: [assets/image_folder/hand_catch_underarmv2.gif:1-1](), [assets/image_folder/two_catchv2.gif:1-1](), [assets/image_folder/door_open_inwardv2.gif:1-1](), [assets/image_folder/open_outwardv2.gif:1-1](), [assets/image_folder/scissors.gif:1-1](), [assets/image_folder/switch.gif:1-1](), [assets/image_folder/push_block.gif:1-1](), [assets/image_folder/g&p.gif:1-1]()