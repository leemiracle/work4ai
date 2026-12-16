# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/CONFIG_PARAMS.md](docs/CONFIG_PARAMS.md)
- [docs/ISAAC_GYM.md](docs/ISAAC_GYM.md)
- [docs/OTHER.md](docs/OTHER.md)
- [docs/SMAC.md](docs/SMAC.md)
- [docs/pictures/brax/brax_ant.jpg](docs/pictures/brax/brax_ant.jpg)
- [docs/pictures/brax/brax_humanoid.jpg](docs/pictures/brax/brax_humanoid.jpg)
- [docs/pictures/dqn_vs_dddqn.png](docs/pictures/dqn_vs_dddqn.png)
- [pyproject.toml](pyproject.toml)
- [rl_games/envs/diambra/diambra.py](rl_games/envs/diambra/diambra.py)
- [rl_games/torch_runner.py](rl_games/torch_runner.py)
- [runner.py](runner.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

RL Games is a high-performance reinforcement learning framework implemented in PyTorch that provides scalable training for various RL algorithms across multiple environment types. This document provides a high-level overview of the framework's architecture, core systems, and capabilities.

For detailed information about specific topics, see:
- Getting started and installation: [Getting Started](#2)
- Detailed architecture explanations: [Core Architecture](#3)
- Algorithm-specific documentation: [Algorithms](#4)
- Environment integration guides: [Environments](#6)
- Configuration parameters: [Configuration System](#7)

Sources: [README.md:1-50](), [torch_runner.py:37-182](), [runner.py:1-80]()

## Framework Architecture

RL Games follows a modular, factory-pattern architecture that separates concerns between training orchestration, algorithm implementations, neural networks, and environment management.

### System Overview

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["runner.py<br/>Command Line Interface"]
        TorchRunner["torch_runner.Runner<br/>Training Orchestrator"]
    end
    
    subgraph "Algorithm Factory"
        AlgoFactory["algo_factory<br/>ObjectFactory"]
        A2CCont["a2c_continuous.A2CAgent"]
        A2CDisc["a2c_discrete.DiscreteA2CAgent"] 
        SAC["sac_agent.SACAgent"]
    end
    
    subgraph "Player Factory"
        PlayerFactory["player_factory<br/>ObjectFactory"]
        PpoCont["players.PpoPlayerContinuous"]
        PpoDisc["players.PpoPlayerDiscrete"]
        SACPlayer["players.SACPlayer"]
    end
    
    subgraph "Configuration"
        YAMLConfig["YAML Configuration Files"]
        RewardShaper["tr_helpers.DefaultRewardsShaper"]
        AlgoObserver["algo_observer.DefaultAlgoObserver"]
    end
    
    CLI --> TorchRunner
    YAMLConfig --> TorchRunner
    TorchRunner --> AlgoFactory
    TorchRunner --> PlayerFactory
    AlgoFactory --> A2CCont
    AlgoFactory --> A2CDisc
    AlgoFactory --> SAC
    PlayerFactory --> PpoCont
    PlayerFactory --> PpoDisc
    PlayerFactory --> SACPlayer
    TorchRunner --> RewardShaper
    TorchRunner --> AlgoObserver
```

Sources: [torch_runner.py:37-73](), [runner.py:42-69]()

### Training vs Inference Flow

```mermaid
graph LR
    subgraph "Training Mode"
        TrainArgs["args['train'] = True"]
        RunTrain["Runner.run_train()"]
        AlgoAgent["Algorithm Agent<br/>(A2CAgent/SACAgent)"]
        AgentTrain["agent.train()"]
    end
    
    subgraph "Inference Mode" 
        PlayArgs["args['play'] = True"]
        RunPlay["Runner.run_play()"]
        PlayerAgent["Player Agent<br/>(PpoPlayer/SACPlayer)"]
        PlayerRun["player.run()"]
    end
    
    subgraph "Shared Systems"
        ConfigLoad["Runner.load_config()"]
        Restore["_restore(agent, args)"]
        SigmaOverride["_override_sigma(agent, args)"]
    end
    
    TrainArgs --> RunTrain
    PlayArgs --> RunPlay
    ConfigLoad --> RunTrain
    ConfigLoad --> RunPlay
    RunTrain --> AlgoAgent
    RunPlay --> PlayerAgent
    AlgoAgent --> Restore
    PlayerAgent --> Restore
    AlgoAgent --> SigmaOverride
    PlayerAgent --> SigmaOverride
    AlgoAgent --> AgentTrain
    PlayerAgent --> PlayerRun
```

Sources: [torch_runner.py:138-182](), [torch_runner.py:18-35]()

## Core Systems

### Algorithm Implementation

The framework implements several reinforcement learning algorithms with a common base structure:

| Algorithm | Class | File | Purpose |
|-----------|-------|------|---------|
| A2C Continuous | `A2CAgent` | `a2c_continuous.py` | PPO for continuous action spaces |
| A2C Discrete | `DiscreteA2CAgent` | `a2c_discrete.py` | PPO for discrete action spaces |
| SAC | `SACAgent` | `sac_agent.py` | Soft Actor-Critic for continuous control |

Sources: [torch_runner.py:57-59]()

### Environment Integration

RL Games supports multiple environment backends through a unified interface:

- **Isaac Gym**: GPU-accelerated physics simulation
- **Atari Games**: Classic arcade games via EnvPool or Ray
- **Brax**: JAX-based physics simulation  
- **MuJoCo**: Continuous control environments
- **SMAC**: StarCraft II multi-agent environments

Sources: [README.md:18-41]()

### Neural Network System

The framework uses a factory pattern for building neural networks:

```mermaid
graph TB
    subgraph "Model Building Pipeline"
        Config["Network Configuration<br/>(YAML)"]
        ModelBuilder["model_builder.ModelBuilder"]
        NetworkBuilder["network_builder.NetworkBuilder"]
        
        Config --> ModelBuilder
        ModelBuilder --> NetworkBuilder
    end
    
    subgraph "Network Components"
        CNN["Convolutional Layers"]
        MLP["Multi-Layer Perceptron"]
        RNN["LSTM/GRU Networks"]
        Normalization["Running Mean/Std"]
    end
    
    subgraph "Model Types"
        A2CModels["A2C Model Variants"]
        SACModels["SAC Models"]
        CentralValue["Central Value Networks"]
    end
    
    NetworkBuilder --> CNN
    NetworkBuilder --> MLP
    NetworkBuilder --> RNN
    NetworkBuilder --> Normalization
    
    CNN --> A2CModels
    MLP --> A2CModels
    RNN --> A2CModels
    MLP --> SACModels
    Normalization --> A2CModels
    Normalization --> SACModels
    
    A2CModels --> CentralValue
```

Sources: Documentation from system diagrams provided

## Key Entry Points

### Command Line Interface

The primary entry point is [runner.py]() which provides command-line access to training and inference:

```bash
python runner.py --train --file rl_games/configs/ppo_cartpole.yaml
python runner.py --play --file rl_games/configs/ppo_cartpole.yaml --checkpoint nn/model.pth
```

Key command-line arguments:
- `--train` / `--play`: Training vs inference mode
- `--file`: Path to YAML configuration file  
- `--checkpoint`: Model checkpoint for loading/saving
- `--seed`: Random seed override
- `--num_actors`: Environment count override

Sources: [runner.py:8-28]()

### Runner Class

The `torch_runner.Runner` class orchestrates the entire training/inference pipeline:

- **Initialization**: Registers algorithm and player factories
- **Configuration Loading**: Processes YAML configs and sets up random seeds
- **Factory Management**: Creates agents and players based on algorithm names
- **Multi-GPU Support**: Handles distributed training setup

Sources: [torch_runner.py:37-182]()

## Configuration System

RL Games uses YAML-based configuration with hierarchical parameter organization:

```mermaid
graph TB
    subgraph "Configuration Structure"
        YAMLFile["*.yaml Config File"]
        ParamsBlock["params:<br/>- algo<br/>- config"]
        AlgoBlock["algo:<br/>- name: 'a2c_continuous'<br/>- model params"]
        ConfigBlock["config:<br/>- training params<br/>- env_config<br/>- network"]
    end
    
    subgraph "Processing"
        LoadConfig["Runner.load_config()"]
        RewardShaper["DefaultRewardsShaper"]
        EnvConfig["Environment-specific config"]
        SeedHandling["Multi-GPU seed management"]
    end
    
    YAMLFile --> ParamsBlock
    ParamsBlock --> AlgoBlock
    ParamsBlock --> ConfigBlock
    ConfigBlock --> LoadConfig
    LoadConfig --> RewardShaper
    LoadConfig --> EnvConfig
    LoadConfig --> SeedHandling
```

Sources: [torch_runner.py:77-132](), [README.md:172-268]()

## Supported Capabilities

### Algorithms
- **PPO (A2C)**: Proximal Policy Optimization with continuous/discrete variants
- **SAC**: Soft Actor-Critic for continuous control
- **Self-Play**: Multi-agent competitive training
- **Multi-Agent**: Centralized/decentralized critic variants

### Environments  
- **GPU-Accelerated**: Isaac Gym, Brax, EnvPool
- **Classic RL**: Atari, MuJoCo, Box2D
- **Multi-Agent**: SMAC (StarCraft II)
- **Procedural**: Procgen environments

### Features
- **Multi-GPU Training**: Distributed training support via `torch.distributed`
- **Experiment Tracking**: Weights & Biases, TensorBoard integration  
- **Model Export**: ONNX format for deployment
- **Observation Processing**: Normalization, frame stacking, reward shaping

Sources: [README.md:44-51](), [setup.py:36-48]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/ATARI_ENVPOOL.md](docs/ATARI_ENVPOOL.md)
- [docs/BRAX.md](docs/BRAX.md)
- [docs/MUJOCO_ENVPOOL.md](docs/MUJOCO_ENVPOOL.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rl_games/envs/diambra/diambra.py](rl_games/envs/diambra/diambra.py)
- [rl_games/torch_runner.py](rl_games/torch_runner.py)
- [runner.py](runner.py)
- [setup.py](setup.py)

</details>



This page provides a step-by-step guide to installing RL Games and running your first reinforcement learning training session. It covers installation, basic usage patterns, and understanding the core workflow components.

For information about the overall framework architecture, see [Core Architecture](#3). For detailed algorithm documentation, see [Algorithms](#4).

## Installation

RL Games requires Python 3.7+ and supports both CPU and GPU environments. For optimal performance, PyTorch 2.2+ with CUDA 12.1+ is recommended.

### Basic Installation

Install RL Games via pip:

```bash
pip install rl-games
```

For maximum training performance, install PyTorch with CUDA support first:

```bash
# Conda installation
conda install pytorch torchvision pytorch-cuda=12.1 -c pytorch -c nvidia

# Or pip installation  
pip install torch torchvision
```

### Environment-Specific Dependencies

Additional packages are required depending on your target environments:

| Environment Type | Installation Command |
|------------------|---------------------|
| CPU Environments | `pip install ray` or `pip install envpool` |
| Atari Games | `pip install gym[atari] opencv-python envpool` |
| MuJoCo | `pip install gym[mujoco]` |
| Box2D | `pip install gym[box2d]` |

**Getting Started Workflow**
```mermaid
graph TD
    Install["pip install rl-games"] --> GetConfig["Obtain YAML config file"]
    GetConfig --> RunTraining["python runner.py --train --file config.yaml"]
    RunTraining --> Monitor["Monitor via TensorBoard/WandB"]
    Monitor --> Evaluate["python runner.py --play --checkpoint model.pth"]
    
    GetConfig --> ConfigSources["Config Sources"]
    ConfigSources --> Colab["Colab Notebooks"]
    ConfigSources --> Examples["rl_games/configs/"]
    ConfigSources --> Custom["Create Custom Config"]
```

Sources: [README.md:68-83](), [pyproject.toml:11-37](), [setup.py:36-48]()

## Core Components and Workflow

RL Games follows a configuration-driven approach where training and inference are orchestrated through a central `Runner` class and YAML configuration files.

**Core Training Components**
```mermaid
graph LR
    CLI[runner.py] --> RunnerClass[torch_runner.Runner]
    ConfigYAML[config.yaml] --> RunnerClass
    RunnerClass --> AlgoFactory[algo_factory]
    RunnerClass --> PlayerFactory[player_factory]
    
    AlgoFactory --> A2CAgent[a2c_continuous.A2CAgent]
    AlgoFactory --> SACAgent[sac_agent.SACAgent]
    PlayerFactory --> A2CPlayer[players.PpoPlayerContinuous]
    PlayerFactory --> SACPlayer[players.SACPlayer]
    
    A2CAgent --> Training[agent.train]
    A2CPlayer --> Inference[player.run]
```

The workflow involves these key code entities:

- **`runner.py`**: Main CLI entry point that parses arguments and loads configurations
- **`torch_runner.Runner`**: Central orchestrator that manages algorithm and player factories
- **Algorithm Agents**: Implement training logic (`A2CAgent`, `SACAgent`)
- **Players**: Handle inference and evaluation (`PpoPlayerContinuous`, `SACPlayer`)
- **YAML Configs**: Define hyperparameters, network architectures, and environment settings

Sources: [runner.py:7-70](), [torch_runner.py:37-182]()

## Running Your First Training

### Quick Start with Colab

The fastest way to get started is using the provided Colab notebooks:

- [MuJoCo Training](https://colab.research.google.com/github/Denys88/rl_games/blob/master/notebooks/mujoco_envpool_training.ipynb)
- [Brax Training](https://colab.research.google.com/github/Denys88/rl_games/blob/master/notebooks/brax_training.ipynb)  
- [Atari Training](https://colab.research.google.com/github/Denys88/rl_games/blob/master/notebooks/train_and_export_onnx_example_discrete.ipynb)

### Local Training Example

For local training, use the command-line interface provided by `runner.py`:

```bash
# Basic training command
python runner.py --train --file rl_games/configs/atari/ppo_pong.yaml

# Training with custom parameters
python runner.py --train --file config.yaml --seed 42 --num_actors 16

# Enable experiment tracking
python runner.py --train --file config.yaml --track --wandb-project-name my-project
```

### Training Command Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--train` | Enable training mode | Required for training |
| `--play` | Enable inference mode | Use with trained checkpoints |
| `--file` | YAML configuration file path | `--file config.yaml` |
| `--checkpoint` | Model checkpoint path | `--checkpoint nn/model.pth` |
| `--seed` | Random seed override | `--seed 42` |
| `--num_actors` | Environment count override | `--num_actors 32` |
| `--track` | Enable W&B tracking | `--track` |

**Training Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as runner.py
    participant Runner as torch_runner.Runner
    participant Factory as algo_factory
    participant Agent as Algorithm Agent
    participant Env as Environment
    
    CLI->>Runner: load(yaml_config)
    Runner->>Runner: load_config(params)
    CLI->>Runner: run(args)
    Runner->>Factory: create(algo_name, params)
    Factory->>Agent: Algorithm instantiation
    Agent->>Env: Environment setup
    Agent->>Agent: train() loop
    Agent->>Agent: Save checkpoints
```

Sources: [runner.py:8-70](), [torch_runner.py:138-149]()

## Understanding Training Output

During training, RL Games provides several types of output and monitoring:

### Console Output
Training progress appears in the console with metrics like:
- Episode rewards and lengths
- Learning rates and loss values  
- Environment interaction statistics
- FPS and performance metrics

### Checkpoint Saving
Model checkpoints are automatically saved to the `nn/` directory:
- `nn/<experiment_name>.pth`: Latest model checkpoint
- Checkpoints include both actor and critic networks
- Best performing models are saved separately

### Experiment Tracking
Enable experiment tracking with `--track`:
- **TensorBoard**: Automatic logging to `runs/` directory
- **Weights & Biases**: Cloud-based experiment tracking
- Logged metrics include rewards, losses, and custom diagnostics

### Directory Structure
```
project/
├── nn/                    # Model checkpoints
├── runs/                  # TensorBoard logs  
├── rl_games/configs/      # Example configurations
└── runner.py             # Main entry point
```

Sources: [runner.py:25-26](), [torch_runner.py:145-149](), [README.md:149-159]()

## Next Steps

After successfully running your first training:

1. **Evaluate Your Model**: Use `--play` mode to test trained policies
   ```bash
   python runner.py --play --file config.yaml --checkpoint nn/model.pth
   ```

2. **Explore Configurations**: Examine config files in `rl_games/configs/` for different environments and algorithms

3. **Understand Algorithms**: Learn about supported algorithms in [Algorithms](#4)

4. **Configure Environments**: Set up different environment types covered in [Environments](#6)

5. **Advanced Features**: Explore multi-GPU training, self-play, and custom networks

For comprehensive configuration options, see [Configuration System](#7). For algorithm-specific details, refer to [A2C](#4.1) and [SAC](#4.2) documentation.

Sources: [README.md:109-169](), [torch_runner.py:151-182]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [rl_games/algos_torch/a2c_continuous.py](rl_games/algos_torch/a2c_continuous.py)
- [rl_games/algos_torch/a2c_discrete.py](rl_games/algos_torch/a2c_discrete.py)
- [rl_games/algos_torch/central_value.py](rl_games/algos_torch/central_value.py)
- [rl_games/algos_torch/network_builder.py](rl_games/algos_torch/network_builder.py)
- [rl_games/algos_torch/torch_ext.py](rl_games/algos_torch/torch_ext.py)
- [rl_games/common/a2c_common.py](rl_games/common/a2c_common.py)
- [rl_games/envs/diambra/diambra.py](rl_games/envs/diambra/diambra.py)
- [rl_games/torch_runner.py](rl_games/torch_runner.py)
- [runner.py](runner.py)
- [setup.py](setup.py)

</details>



This document explains the high-level architecture and main components of the RL Games framework. It covers the core systems that orchestrate training and inference, manage algorithms, build neural networks, and handle environment interactions.

For information about specific algorithm implementations, see [Algorithms](#4). For details about neural network architectures and model building, see [Neural Networks and Models](#5). For environment integration patterns, see [Environments](#6).

## System Overview

RL Games follows a modular architecture with clear separation of concerns between training orchestration, algorithm implementations, neural network construction, and environment management. The framework is built around a factory pattern that allows dynamic instantiation of algorithms, models, and environments based on YAML configuration.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["runner.py<br/>Command Line Interface"]
        TorchRunner["torch_runner.py<br/>Runner Class"]
    end
    
    subgraph "Algorithm Layer"
        A2CBase["a2c_common.py<br/>A2CBase"]
        A2CContinuous["a2c_continuous.py<br/>A2CAgent"]
        A2CDiscrete["a2c_discrete.py<br/>DiscreteA2CAgent"]
        SACAgent["sac_agent.py<br/>SACAgent"]
    end
    
    subgraph "Neural Network Layer"
        NetworkBuilder["network_builder.py<br/>NetworkBuilder"]
        ModelBuilder["model_builder.py<br/>ModelBuilder"]
        CentralValue["central_value.py<br/>CentralValueTrain"]
    end
    
    subgraph "Environment Layer"
        VecEnv["vecenv.py<br/>Vectorized Environments"]
        Player["player.py<br/>BasePlayer"]
        EnvConfigs["env_configurations.py<br/>Environment Registry"]
    end
    
    subgraph "Data Management"
        Experience["experience.py<br/>ExperienceBuffer"]
        Datasets["datasets.py<br/>PPODataset"]
    end
    
    CLI --> TorchRunner
    TorchRunner --> A2CBase
    A2CBase --> A2CContinuous
    A2CBase --> A2CDiscrete
    TorchRunner --> SACAgent
    
    A2CContinuous --> NetworkBuilder
    A2CDiscrete --> NetworkBuilder
    SACAgent --> NetworkBuilder
    NetworkBuilder --> ModelBuilder
    
    A2CBase --> Experience
    Experience --> Datasets
    
    A2CBase --> VecEnv
    TorchRunner --> Player
```

**Sources:** [rl_games/torch_runner.py:37-182](), [rl_games/common/a2c_common.py:63-323](), [rl_games/algos_torch/network_builder.py:18-30]()

## Training Orchestration

The training orchestration system centers around the `Runner` class in `torch_runner.py`, which provides the primary interface for both training and inference operations.

```mermaid
graph LR
    subgraph "Factory Pattern"
        AlgoFactory["algo_factory<br/>ObjectFactory"]
        PlayerFactory["player_factory<br/>ObjectFactory"]
    end
    
    subgraph "Runner System"
        Runner["Runner<br/>torch_runner.py"]
        LoadConfig["load_config()<br/>Parameter Loading"]
        RunTrain["run_train()<br/>Training Entry"]
        RunPlay["run_play()<br/>Inference Entry"]
    end
    
    subgraph "Algorithm Registration"
        A2CContinuousReg["'a2c_continuous'<br/>A2CAgent"]
        A2CDiscreteReg["'a2c_discrete'<br/>DiscreteA2CAgent"]
        SACReg["'sac'<br/>SACAgent"]
    end
    
    Runner --> AlgoFactory
    Runner --> PlayerFactory
    LoadConfig --> Runner
    RunTrain --> AlgoFactory
    RunPlay --> PlayerFactory
    
    AlgoFactory --> A2CContinuousReg
    AlgoFactory --> A2CDiscreteReg
    AlgoFactory --> SACReg
```

**Algorithm Factory Registration**

The `Runner` class uses an `ObjectFactory` to register and instantiate algorithms dynamically:

- **A2C Continuous**: `'a2c_continuous'` maps to `a2c_continuous.A2CAgent`
- **A2C Discrete**: `'a2c_discrete'` maps to `a2c_discrete.DiscreteA2CAgent`  
- **SAC**: `'sac'` maps to `sac_agent.SACAgent`

The factory pattern allows the system to create algorithm instances based on configuration without hard-coded dependencies.

**Sources:** [rl_games/torch_runner.py:56-66](), [rl_games/torch_runner.py:138-149](), [rl_games/torch_runner.py:151-162]()

## Algorithm Framework

The algorithm framework is built around a common base class `A2CBase` that provides shared functionality for all policy gradient methods, with specific implementations for continuous and discrete action spaces.

```mermaid
graph TB
    subgraph "Base Algorithm Interface"
        BaseAlgorithm["BaseAlgorithm<br/>interfaces/base_algorithm.py"]
    end
    
    subgraph "A2C Family"
        A2CBase["A2CBase<br/>a2c_common.py:63"]
        ContinuousA2CBase["ContinuousA2CBase<br/>a2c_common.py"]
        DiscreteA2CBase["DiscreteA2CBase<br/>a2c_common.py"]
    end
    
    subgraph "Concrete Implementations"
        A2CAgent["A2CAgent<br/>a2c_continuous.py:12"]
        DiscreteA2CAgent["DiscreteA2CAgent<br/>a2c_discrete.py:15"]
    end
    
    subgraph "Supporting Components"
        ExperienceBuffer["ExperienceBuffer<br/>experience.py"]
        PPODataset["PPODataset<br/>datasets.py"]
        CentralValueTrain["CentralValueTrain<br/>central_value.py:13"]
    end
    
    BaseAlgorithm --> A2CBase
    A2CBase --> ContinuousA2CBase
    A2CBase --> DiscreteA2CBase
    ContinuousA2CBase --> A2CAgent
    DiscreteA2CBase --> DiscreteA2CAgent
    
    A2CBase --> ExperienceBuffer
    A2CAgent --> PPODataset
    DiscreteA2CAgent --> PPODataset
    A2CAgent --> CentralValueTrain
    DiscreteA2CAgent --> CentralValueTrain
```

**Core Algorithm Responsibilities**

The `A2CBase` class handles:

- **Experience Collection**: Manages `ExperienceBuffer` for storing trajectories
- **Training Loop**: Coordinates between environment interaction and policy updates
- **Gradient Calculation**: Implements `calc_gradients()` for policy optimization
- **RNN Support**: Handles recurrent neural network states across episodes
- **Multi-GPU Training**: Supports distributed training with gradient synchronization

**Sources:** [rl_games/common/a2c_common.py:63-323](), [rl_games/algos_torch/a2c_continuous.py:12-27](), [rl_games/algos_torch/a2c_discrete.py:15-29]()

## Neural Network System

The neural network system uses a builder pattern to construct models dynamically based on configuration. It separates network architecture definition from algorithm-specific model construction.

```mermaid
graph LR
    subgraph "Configuration Input"
        YAMLConfig["YAML Configuration<br/>Network Params"]
        BuildConfig["build_config<br/>Dict Parameters"]
    end
    
    subgraph "Builder System"
        NetworkBuilder["NetworkBuilder<br/>network_builder.py:18"]
        A2CBuilder["A2CBuilder<br/>network_builder.py:196"]
        ModelBuilder["ModelBuilder<br/>model_builder.py"]
    end
    
    subgraph "Network Components"
        BaseNetwork["BaseNetwork<br/>network_builder.py:31"]
        A2CNetwork["A2CBuilder.Network<br/>network_builder.py:203"]
        ActivationFactory["activations_factory<br/>ObjectFactory"]
        InitFactory["init_factory<br/>ObjectFactory"]
    end
    
    subgraph "Layer Types"
        CNN["CNN Layers<br/>_build_cnn2d()"]
        MLP["MLP Layers<br/>_build_mlp()"]
        RNN["RNN Layers<br/>_build_rnn()"]
        ValueLayer["Value Layer<br/>_build_value_layer()"]
    end
    
    YAMLConfig --> BuildConfig
    BuildConfig --> ModelBuilder
    ModelBuilder --> NetworkBuilder
    NetworkBuilder --> A2CBuilder
    A2CBuilder --> A2CNetwork
    
    A2CNetwork --> BaseNetwork
    BaseNetwork --> ActivationFactory
    BaseNetwork --> InitFactory
    
    A2CNetwork --> CNN
    A2CNetwork --> MLP
    A2CNetwork --> RNN
    A2CNetwork --> ValueLayer
```

**Factory Registration Pattern**

The `BaseNetwork` class registers common components using factory patterns:

- **Activations**: `relu`, `tanh`, `elu`, `selu`, `swish`, `gelu`, `softplus`
- **Initializers**: `orthogonal_initializer`, `glorot_normal_initializer`, `variance_scaling_initializer`
- **Layer Types**: `conv2d`, `conv1d`, `lstm`, `gru`

**Sources:** [rl_games/algos_torch/network_builder.py:31-57](), [rl_games/algos_torch/network_builder.py:196-556](), [rl_games/algos_torch/model_builder.py]()

## Environment Integration

The environment system provides a unified interface for interacting with diverse RL environments through vectorization and abstraction layers.

```mermaid
graph TB
    subgraph "Environment Interface"
        VecEnv["vecenv.py<br/>Vectorized Environment"]
        EnvConfigs["env_configurations.py<br/>Environment Registry"]
    end
    
    subgraph "Environment Backends"
        RayVecEnv["Ray Backend<br/>Parallel Execution"]
        EnvPool["EnvPool Backend<br/>C++ Acceleration"]
        BraxEnv["Brax Backend<br/>JAX Physics"]
        CuleEnv["Cule Backend<br/>GPU Atari"]
    end
    
    subgraph "Environment Types"
        Atari["Atari Games<br/>Discrete Actions"]
        Continuous["Continuous Control<br/>MuJoCo/Brax"]
        MultiAgent["Multi-Agent<br/>SMAC/Self-Play"]
    end
    
    subgraph "Player System"
        BasePlayer["BasePlayer<br/>player.py"]
        A2CPlayer["PpoPlayerContinuous<br/>players.py"]
        SACPlayer["SACPlayer<br/>players.py"]
    end
    
    VecEnv --> RayVecEnv
    VecEnv --> EnvPool
    VecEnv --> BraxEnv
    VecEnv --> CuleEnv
    
    RayVecEnv --> Atari
    EnvPool --> Continuous
    BraxEnv --> Continuous
    CuleEnv --> Atari
    
    BasePlayer --> A2CPlayer
    BasePlayer --> SACPlayer
    
    EnvConfigs --> VecEnv
```

**Environment Lifecycle**

The environment integration follows this pattern:
1. **Registration**: Environments registered in `env_configurations.py`
2. **Creation**: `vecenv.create_vec_env()` instantiates vectorized environments
3. **Interaction**: `env_step()` and `env_reset()` provide standardized interface
4. **Observation Processing**: `obs_to_tensors()` converts observations to PyTorch tensors

**Sources:** [rl_games/common/vecenv.py](), [rl_games/common/env_configurations.py](), [rl_games/common/a2c_common.py:533-549]()

## Configuration System

The configuration system uses YAML files to define training parameters, network architectures, and environment settings. It provides a flexible way to experiment with different hyperparameters without code changes.

```mermaid
graph LR
    subgraph "Configuration Flow"
        YAMLFile["YAML Config File<br/>configs/*.yaml"]
        ConfigLoader["yaml.safe_load()<br/>runner.py:33"]
        ParamsDict["params dict<br/>Nested Configuration"]
    end
    
    subgraph "Configuration Categories"
        AlgoConfig["algo:<br/>Algorithm Parameters"]
        ModelConfig["model:<br/>Network Architecture"]
        ConfigSection["config:<br/>Training Settings"]
        EnvConfig["env_config:<br/>Environment Settings"]
    end
    
    subgraph "Runtime Components"
        Runner["Runner.load_config()<br/>torch_runner.py:77"]
        RewardsShaper["DefaultRewardsShaper<br/>tr_helpers.py"]
        AlgoObserver["DefaultAlgoObserver<br/>algo_observer.py"]
    end
    
    YAMLFile --> ConfigLoader
    ConfigLoader --> ParamsDict
    ParamsDict --> AlgoConfig
    ParamsDict --> ModelConfig
    ParamsDict --> ConfigSection
    ParamsDict --> EnvConfig
    
    ParamsDict --> Runner
    ConfigSection --> RewardsShaper
    ConfigSection --> AlgoObserver
```

**Configuration Structure**

Key configuration sections include:
- **`algo`**: Algorithm name and type (`a2c_continuous`, `a2c_discrete`, `sac`)
- **`model`**: Network architecture (`actor_critic`, `soft_actor_critic`)
- **`config`**: Training hyperparameters (learning rate, batch size, etc.)
- **`env_config`**: Environment-specific settings

**Sources:** [runner.py:28-41](), [rl_games/torch_runner.py:77-131](), [rl_games/common/tr_helpers.py]()

## Data Flow and Training Loop

The training process follows a structured data flow from environment interaction through experience collection to policy updates.

```mermaid
graph TB
    subgraph "Environment Interaction"
        EnvStep["env_step()<br/>a2c_common.py:533"]
        ObsProcessing["obs_to_tensors()<br/>a2c_common.py:507"]
        ActionGeneration["get_action_values()<br/>a2c_common.py:410"]
    end
    
    subgraph "Experience Collection"
        PlaySteps["play_steps()<br/>a2c_common.py:751"]
        ExperienceBuffer["ExperienceBuffer<br/>experience.py"]
        AdvantageCalc["discount_values()<br/>a2c_common.py:551"]
    end
    
    subgraph "Training Process"
        TrainEpoch["train_epoch()<br/>a2c_common.py:601"]
        CalcGradients["calc_gradients()<br/>Algorithm specific"]
        OptimizerStep["trancate_gradients_and_step()<br/>a2c_common.py:324"]
    end
    
    subgraph "Data Structures"
        BatchDict["batch_dict<br/>Dictionary of Tensors"]
        InputDict["input_dict<br/>Training Batch"]
        ResDict["res_dict<br/>Model Outputs"]
    end
    
    ActionGeneration --> EnvStep
    EnvStep --> ObsProcessing
    ObsProcessing --> PlaySteps
    PlaySteps --> ExperienceBuffer
    ExperienceBuffer --> AdvantageCalc
    AdvantageCalc --> BatchDict
    
    BatchDict --> TrainEpoch
    TrainEpoch --> InputDict
    InputDict --> CalcGradients
    CalcGradients --> OptimizerStep
    
    ExperienceBuffer --> BatchDict
    BatchDict --> InputDict
    CalcGradients --> ResDict
```

**Training Loop Components**

1. **Experience Collection**: `play_steps()` collects trajectories from vectorized environments
2. **Advantage Calculation**: `discount_values()` computes GAE advantages and returns
3. **Minibatch Training**: `train_epoch()` iterates over minibatches for multiple epochs
4. **Gradient Computation**: Algorithm-specific `calc_gradients()` computes policy gradients
5. **Parameter Updates**: `trancate_gradients_and_step()` applies gradients with optional clipping

**Sources:** [rl_games/common/a2c_common.py:751-814](), [rl_games/common/a2c_common.py:551-582](), [rl_games/algos_torch/a2c_continuous.py:93-191]()

---

# Page: Training Orchestration

# Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [rl_games/envs/diambra/diambra.py](rl_games/envs/diambra/diambra.py)
- [rl_games/torch_runner.py](rl_games/torch_runner.py)
- [runner.py](runner.py)
- [setup.py](setup.py)

</details>



This document covers the training orchestration system that coordinates the execution of RL algorithms in the RL Games framework. The orchestration system manages the lifecycle from command-line invocation through configuration loading, algorithm instantiation, and execution coordination for both training and inference modes.

For information about the specific algorithm implementations, see [Algorithms](#4). For details about environment management during training, see [Environment Management](#3.2). For neural network model construction, see [Neural Networks and Models](#5).

## System Overview

The training orchestration system follows a layered architecture with clear separation between command-line interface, configuration management, factory-based component creation, and execution coordination.

**Training Orchestration Architecture**

```mermaid
graph TB
    CLI["runner.py<br/>Command Line Interface"]
    Runner["torch_runner.Runner<br/>Main Orchestrator"]
    
    subgraph "Factory System"
        AlgoFactory["algo_factory<br/>ObjectFactory"]
        PlayerFactory["player_factory<br/>ObjectFactory"]
    end
    
    subgraph "Configuration"
        ConfigLoader["load_config()<br/>YAML Processing"]
        SeedManager["Seed Management<br/>Multi-GPU Coordination"]
        EnvConfig["Environment Configuration<br/>env_config Processing"]
    end
    
    subgraph "Algorithm Instantiation" 
        A2CCont["a2c_continuous.A2CAgent"]
        A2CDisc["a2c_discrete.DiscreteA2CAgent"] 
        SAC["sac_agent.SACAgent"]
    end
    
    subgraph "Player Instantiation"
        PpoCont["players.PpoPlayerContinuous"]
        PpoDisc["players.PpoPlayerDiscrete"]
        SACPlayer["players.SACPlayer"]
    end
    
    CLI --> Runner
    Runner --> ConfigLoader
    Runner --> AlgoFactory
    Runner --> PlayerFactory
    
    ConfigLoader --> SeedManager
    ConfigLoader --> EnvConfig
    
    AlgoFactory --> A2CCont
    AlgoFactory --> A2CDisc
    AlgoFactory --> SAC
    
    PlayerFactory --> PpoCont
    PlayerFactory --> PpoDisc
    PlayerFactory --> SACPlayer
```

Sources: [runner.py:1-80](), [rl_games/torch_runner.py:37-182]()

## Command Line Interface

The `runner.py` script serves as the primary entry point, handling argument parsing and initial setup before delegating to the `Runner` class.

**Command Line Argument Processing**

```mermaid
graph LR
    subgraph "Argument Categories"
        Mode["--train / --play<br/>Execution Mode"]
        Config["--file<br/>YAML Configuration"]
        Checkpoint["--checkpoint<br/>Model Loading"]
        Override["--num_actors / --seed / --sigma<br/>Parameter Overrides"]
        Tracking["--track / --wandb-project-name<br/>Experiment Tracking"]
    end
    
    subgraph "Processing Flow"
        ArgParse["argparse.ArgumentParser<br/>Argument Parsing"]
        YAMLLoad["yaml.safe_load()<br/>Configuration Loading"]
        ConfigOverride["Parameter Override<br/>Runtime Modifications"]
        RunnerCreate["Runner()<br/>Instantiation"]
    end
    
    Mode --> ArgParse
    Config --> ArgParse
    Checkpoint --> ArgParse
    Override --> ArgParse
    Tracking --> ArgParse
    
    ArgParse --> YAMLLoad
    YAMLLoad --> ConfigOverride
    ConfigOverride --> RunnerCreate
```

| Argument | Purpose | Code Reference |
|----------|---------|----------------|
| `--train` / `--play` | Execution mode selection | [runner.py:12-13]() |
| `--file` | YAML configuration path | [runner.py:15]() |
| `--checkpoint` | Model checkpoint loading | [runner.py:14]() |
| `--num_actors` | Environment count override | [runner.py:16-17]() |
| `--seed` | Random seed override | [runner.py:9-10]() |
| `--sigma` | Fixed sigma parameter override | [runner.py:18]() |
| `--track` | Weights & Biases tracking | [runner.py:19-20]() |

Sources: [runner.py:8-28](), [runner.py:35-40]()

## Runner Class Architecture

The `Runner` class in `torch_runner.py` serves as the central orchestrator, managing algorithm factories, configuration loading, and execution coordination.

**Runner Class Component Structure**

```mermaid
graph TB
    subgraph "Runner Initialization"
        RunnerInit["Runner.__init__()<br/>Factory Registration"]
        AlgoFactoryReg["algo_factory.register_builder()<br/>Algorithm Registration"]
        PlayerFactoryReg["player_factory.register_builder()<br/>Player Registration"]
        ObserverSetup["algo_observer<br/>DefaultAlgoObserver"]
    end
    
    subgraph "Configuration Management"
        LoadConfig["load_config()<br/>Parameter Processing"]
        SeedSetup["Seed Coordination<br/>Multi-GPU Handling"]
        RewardShaper["tr_helpers.DefaultRewardsShaper<br/>Reward Processing"]
    end
    
    subgraph "Execution Coordination"
        RunTrain["run_train()<br/>Training Orchestration"]
        RunPlay["run_play()<br/>Inference Orchestration"]
        RunMethod["run()<br/>Mode Dispatch"]
    end
    
    RunnerInit --> AlgoFactoryReg
    RunnerInit --> PlayerFactoryReg
    RunnerInit --> ObserverSetup
    
    LoadConfig --> SeedSetup
    LoadConfig --> RewardShaper
    
    RunMethod --> RunTrain
    RunMethod --> RunPlay
```

### Factory Registration

The `Runner` constructor registers builders for algorithms and players using the factory pattern:

```mermaid
graph LR
    subgraph "Algorithm Factory Registration"
        A2CContReg["'a2c_continuous'<br/>→ A2CAgent"]
        A2CDiscReg["'a2c_discrete'<br/>→ DiscreteA2CAgent"]
        SACReg["'sac'<br/>→ SACAgent"]
    end
    
    subgraph "Player Factory Registration"  
        PpoContReg["'a2c_continuous'<br/>→ PpoPlayerContinuous"]
        PpoDiscReg["'a2c_discrete'<br/>→ PpoPlayerDiscrete"]
        SACPlayerReg["'sac'<br/>→ SACPlayer"]
    end
    
    AlgoFactory["algo_factory<br/>ObjectFactory"] --> A2CContReg
    AlgoFactory --> A2CDiscReg
    AlgoFactory --> SACReg
    
    PlayerFactory["player_factory<br/>ObjectFactory"] --> PpoContReg
    PlayerFactory --> PpoDiscReg
    PlayerFactory --> SACPlayerReg
```

Sources: [rl_games/torch_runner.py:56-66]()

## Factory Pattern System

The orchestration system uses `ObjectFactory` instances to decouple algorithm selection from instantiation, enabling runtime algorithm selection based on configuration.

**Factory Creation and Usage Flow**

```mermaid
graph TB
    subgraph "Factory Setup"
        FactoryCreate["object_factory.ObjectFactory()<br/>Factory Instantiation"]
        BuilderReg["register_builder(name, lambda)<br/>Builder Registration"]
    end
    
    subgraph "Runtime Creation"
        AlgoName["self.algo_name<br/>From Configuration"]
        FactoryCreate2["factory.create(algo_name, params)<br/>Dynamic Instantiation"]
        AgentInstance["Algorithm/Player Instance<br/>Ready for Execution"]
    end
    
    FactoryCreate --> BuilderReg
    BuilderReg --> AlgoName
    AlgoName --> FactoryCreate2
    FactoryCreate2 --> AgentInstance
    
    subgraph "Supported Algorithms"
        A2CCont["a2c_continuous"]
        A2CDisc["a2c_discrete"] 
        SAC["sac"]
    end
    
    BuilderReg -.-> A2CCont
    BuilderReg -.-> A2CDisc
    BuilderReg -.-> SAC
```

The factory registration uses lambda functions to defer instantiation until runtime:

| Algorithm Name | Factory Builder | Target Class |
|---------------|----------------|--------------|
| `a2c_continuous` | `lambda **kwargs : a2c_continuous.A2CAgent(**kwargs)` | `A2CAgent` |
| `a2c_discrete` | `lambda **kwargs : a2c_discrete.DiscreteA2CAgent(**kwargs)` | `DiscreteA2CAgent` |
| `sac` | `lambda **kwargs: sac_agent.SACAgent(**kwargs)` | `SACAgent` |

Sources: [rl_games/torch_runner.py:56-60](), [rl_games/torch_runner.py:62-66]()

## Configuration Management

The configuration system processes YAML files and handles parameter overrides, multi-GPU coordination, and environment-specific settings.

**Configuration Loading Pipeline**

```mermaid
graph TB
    subgraph "YAML Processing"
        YAMLFile["YAML Configuration File"]
        YAMLParse["yaml.safe_load()<br/>Parse Configuration"]
        ParamsExtract["params['config']<br/>Extract Parameters"]
    end
    
    subgraph "Runner Configuration"
        LoadConfig["Runner.load_config()<br/>Configuration Processing"]
        AlgoParams["self.algo_params<br/>Algorithm Configuration"]
        AlgoName["self.algo_name<br/>Algorithm Selection"]
    end
    
    subgraph "Multi-GPU Setup"
        MultiGPUCheck["config.get('multi_gpu', False)<br/>Multi-GPU Detection"]
        RankSetup["LOCAL_RANK, RANK, WORLD_SIZE<br/>Environment Variables"]
        SeedOffset["self.seed += self.global_rank<br/>Seed Coordination"]
    end
    
    subgraph "Environment Configuration"
        EnvConfig["params['config']['env_config']<br/>Environment Parameters"]
        SeedInject["env_config['seed']<br/>Seed Injection"]
        RewardShaper["DefaultRewardsShaper<br/>Reward Processing"]
    end
    
    YAMLFile --> YAMLParse
    YAMLParse --> ParamsExtract
    ParamsExtract --> LoadConfig
    
    LoadConfig --> AlgoParams
    LoadConfig --> AlgoName
    LoadConfig --> MultiGPUCheck
    
    MultiGPUCheck --> RankSetup
    RankSetup --> SeedOffset
    
    LoadConfig --> EnvConfig
    EnvConfig --> SeedInject
    LoadConfig --> RewardShaper
```

### Seed Management

The system implements comprehensive seed management for reproducible training across different execution modes:

| Seed Source | Priority | Application |
|-------------|----------|-------------|
| Command line `--seed` | Highest | Overrides all other seeds |
| YAML `seed` parameter | Medium | Default configuration seed |
| System time | Lowest | Fallback when no seed specified |

Multi-GPU environments receive offset seeds: `self.seed += self.global_rank` to ensure different random sequences per GPU.

Sources: [rl_games/torch_runner.py:77-132](), [rl_games/torch_runner.py:93-105](), [rl_games/torch_runner.py:112-125]()

## Training vs Inference Orchestration

The orchestration system handles both training and inference modes through distinct execution paths while sharing common configuration and setup logic.

**Execution Mode Dispatch**

```mermaid
graph TB
    subgraph "Mode Selection"
        RunMethod["Runner.run(args)<br/>Entry Point"]
        TrainCheck["args['train']<br/>Training Mode Check"]
        PlayCheck["args['play']<br/>Inference Mode Check"]
    end
    
    subgraph "Training Path"
        RunTrain["run_train(args)<br/>Training Orchestration"]
        AlgoCreate["algo_factory.create()<br/>Algorithm Instantiation"]
        Restore["_restore(agent, args)<br/>Checkpoint Loading"]
        SigmaOverride["_override_sigma(agent, args)<br/>Parameter Override"]
        AgentTrain["agent.train()<br/>Training Execution"]
    end
    
    subgraph "Inference Path"
        RunPlay["run_play(args)<br/>Inference Orchestration"]
        PlayerCreate["create_player()<br/>Player Instantiation"]
        PlayerRestore["_restore(player, args)<br/>Checkpoint Loading"]
        PlayerSigma["_override_sigma(player, args)<br/>Parameter Override"]
        PlayerRun["player.run()<br/>Inference Execution"]
    end
    
    RunMethod --> TrainCheck
    RunMethod --> PlayCheck
    
    TrainCheck --> RunTrain
    RunTrain --> AlgoCreate
    AlgoCreate --> Restore
    Restore --> SigmaOverride
    SigmaOverride --> AgentTrain
    
    PlayCheck --> RunPlay
    RunPlay --> PlayerCreate
    PlayerCreate --> PlayerRestore
    PlayerRestore --> PlayerSigma
    PlayerSigma --> PlayerRun
```

### Shared Orchestration Functions

Both training and inference paths use common utility functions for checkpoint handling and parameter overrides:

**`_restore(agent, args)` Function Flow**

```mermaid
graph LR
    CheckpointCheck["args.get('checkpoint')<br/>Checkpoint Availability"]
    TrainMode["args['train']<br/>Training Mode"]
    CriticOnly["args.get('load_critic_only', False)<br/>Critic-Only Loading"]
    
    CentralValueRestore["agent.restore_central_value_function()<br/>Asymmetric Actor-Critic"]
    FullRestore["agent.restore()<br/>Full Model Restoration"]
    
    CheckpointCheck --> TrainMode
    TrainMode --> CriticOnly
    CriticOnly --> CentralValueRestore
    TrainMode --> FullRestore
```

**`_override_sigma(agent, args)` Function Flow**

```mermaid
graph LR
    SigmaArg["args.get('sigma')<br/>Sigma Override"]
    NetworkAccess["agent.model.a2c_network<br/>Network Access"]
    FixedSigmaCheck["net.fixed_sigma<br/>Fixed Sigma Check"]
    SigmaUpdate["net.sigma.fill_(float(args['sigma']))<br/>Parameter Update"]
    
    SigmaArg --> NetworkAccess
    NetworkAccess --> FixedSigmaCheck
    FixedSigmaCheck --> SigmaUpdate
```

Sources: [rl_games/torch_runner.py:170-182](), [rl_games/torch_runner.py:138-149](), [rl_games/torch_runner.py:151-162](), [rl_games/torch_runner.py:18-35]()

## Multi-GPU Coordination

The orchestration system supports distributed training across multiple GPUs using environment variables for coordination and rank-based seed management.

**Multi-GPU Setup Process**

```mermaid
graph TB
    subgraph "Environment Detection"
        MultiGPUFlag["config.get('multi_gpu', False)<br/>Multi-GPU Flag"]
        EnvVars["Environment Variables<br/>LOCAL_RANK, RANK, WORLD_SIZE"]
    end
    
    subgraph "Rank Assignment"
        LocalRank["self.local_rank<br/>GPU within Node"]
        GlobalRank["self.global_rank<br/>GPU across Cluster"]
        WorldSize["self.world_size<br/>Total GPU Count"]
    end
    
    subgraph "Seed Coordination"
        BaseSeed["self.seed<br/>Base Random Seed"]
        SeedOffset["self.seed += self.global_rank<br/>Rank-Specific Offset"]
        EnvSeedPropagate["env_config['seed'] += self.global_rank<br/>Environment Seed Offset"]
    end
    
    MultiGPUFlag --> EnvVars
    EnvVars --> LocalRank
    EnvVars --> GlobalRank  
    EnvVars --> WorldSize
    
    GlobalRank --> BaseSeed
    BaseSeed --> SeedOffset
    SeedOffset --> EnvSeedPropagate
```

The coordination ensures each GPU receives unique random seeds while maintaining reproducibility across runs with the same base seed.

| Environment Variable | Purpose | Default Value |
|---------------------|---------|---------------|
| `LOCAL_RANK` | GPU index within node | 0 |
| `RANK` | Global GPU index across cluster | 0 |
| `WORLD_SIZE` | Total number of GPUs | 1 |

Sources: [rl_games/torch_runner.py:93-105](), [rl_games/torch_runner.py:123-125]()

---

# Page: Environment Management

# Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/players.py](rl_games/algos_torch/players.py)
- [rl_games/common/env_configurations.py](rl_games/common/env_configurations.py)
- [rl_games/common/player.py](rl_games/common/player.py)
- [rl_games/common/vecenv.py](rl_games/common/vecenv.py)
- [rl_games/common/wrappers.py](rl_games/common/wrappers.py)

</details>



This document covers the environment management system in RL Games, which provides a unified interface for interacting with various reinforcement learning environments. The system handles environment creation, vectorization for parallel execution, observation preprocessing, and action postprocessing across different environment backends.

For information about the training orchestration that uses these environment interfaces, see [Training Orchestration](#3.1). For details about specific environment integrations, see [Environments](#6).

## System Architecture

The environment management system is built around several key components that work together to provide a flexible and efficient interface for RL training and inference.

```mermaid
graph TB
    subgraph "Environment Management Core"
        BasePlayer["BasePlayer<br/>player.py"]
        EnvConfigs["Environment Configurations<br/>env_configurations.py"]
        VecEnv["Vectorized Environments<br/>vecenv.py"]
    end
    
    subgraph "Algorithm Players"
        PpoPlayerContinuous["PpoPlayerContinuous<br/>players.py"]
        PpoPlayerDiscrete["PpoPlayerDiscrete<br/>players.py"]
        SACPlayer["SACPlayer<br/>players.py"]
    end
    
    subgraph "Environment Backends"
        RayVecEnv["RayVecEnv<br/>vecenv.py"]
        EnvPool["EnvPool Backend"]
        BraxEnv["Brax Backend"]
        CuleEnv["Cule Backend"]
    end
    
    subgraph "Environment Types"
        AtariEnvs["Atari Environments"]
        ContinuousEnvs["Continuous Control"]
        MultiAgentEnvs["Multi-Agent"]
    end
    
    BasePlayer --> EnvConfigs
    BasePlayer --> VecEnv
    PpoPlayerContinuous --> BasePlayer
    PpoPlayerDiscrete --> BasePlayer
    SACPlayer --> BasePlayer
    
    VecEnv --> RayVecEnv
    VecEnv --> EnvPool
    VecEnv --> BraxEnv
    VecEnv --> CuleEnv
    
    EnvConfigs --> AtariEnvs
    EnvConfigs --> ContinuousEnvs
    EnvConfigs --> MultiAgentEnvs
```

Sources: [rl_games/common/player.py:16-449](), [rl_games/common/env_configurations.py:263-444](), [rl_games/common/vecenv.py:116-286](), [rl_games/algos_torch/players.py:18-242]()

## BasePlayer - Core Environment Interface

The `BasePlayer` class serves as the primary interface for environment interaction, providing a unified API for both training and inference across different environment types.

### Key Responsibilities

| Responsibility | Implementation |
|---|---|
| Environment Creation | Uses `env_configurations` registry to create environments |
| Observation Processing | Handles tensor conversion and preprocessing via `obs_to_torch()` |
| Action Processing | Manages action scaling and clipping via `preprocess_actions()` |
| State Management | Maintains RNN states for recurrent policies |
| Checkpoint Management | Supports dynamic checkpoint loading for evaluation |

### Environment Setup Flow

```mermaid
graph LR
    ConfigLoad["Load Configuration<br/>params['config']"]
    EnvInfo["Check env_info<br/>from config"]
    CreateEnv["Create Environment"]
    VecEnvDecision{"use_vecenv<br/>flag?"}
    RegularEnv["Create Regular Env<br/>create_env()"]
    VectorizedEnv["Create VecEnv<br/>vecenv.create_vec_env()"]
    ExtractInfo["Extract env_info<br/>get_env_info()"]
    
    ConfigLoad --> EnvInfo
    EnvInfo --> CreateEnv
    CreateEnv --> VecEnvDecision
    VecEnvDecision -->|False| RegularEnv
    VecEnvDecision -->|True| VectorizedEnv
    RegularEnv --> ExtractInfo
    VectorizedEnv --> ExtractInfo
```

Sources: [rl_games/common/player.py:18-42](), [rl_games/common/player.py:255-257]()

### Observation and Action Processing

The `BasePlayer` handles complex observation and action processing to ensure compatibility across different environment types:

```mermaid
graph TB
    subgraph "Observation Processing"
        RawObs["Raw Observations"]
        ObsToTorch["obs_to_torch()<br/>Convert to tensors"]
        PreprocObs["_preproc_obs()<br/>Normalize uint8 to float"]
        TensorObs["Processed Tensors"]
    end
    
    subgraph "Action Processing"
        ModelAction["Model Actions"]
        PreprocAction["preprocess_actions()<br/>CPU conversion"]
        EnvStep["env_step()<br/>Environment interaction"]
        ProcessedReward["Processed Rewards/Dones"]
    end
    
    RawObs --> ObsToTorch
    ObsToTorch --> PreprocObs
    PreprocObs --> TensorObs
    
    ModelAction --> PreprocAction
    PreprocAction --> EnvStep
    EnvStep --> ProcessedReward
```

Sources: [rl_games/common/player.py:167-178](), [rl_games/common/player.py:180-194](), [rl_games/common/player.py:196-231](), [rl_games/common/player.py:232-235]()

## Environment Configuration System

The environment configuration system provides a registry-based approach for managing different environment types and their creation parameters.

### Configuration Registry Structure

The `configurations` dictionary in `env_configurations.py` maps environment names to their configuration:

| Component | Purpose | Example |
|---|---|---|
| `env_creator` | Lambda function to create environment | `lambda **kwargs: gym.make('CartPole-v1')` |
| `vecenv_type` | Vectorization backend to use | `'RAY'`, `'ENVPOOL'`, `'BRAX'` |

### Environment Creation Flow

```mermaid
graph TD
    ConfigKey["Environment Name<br/>'CartPole-v1'"]
    LookupConfig["configurations[env_name]<br/>Registry Lookup"]
    EnvCreator["env_creator(**kwargs)<br/>Create Instance"]
    VecEnvType["vecenv_type<br/>Determine Backend"]
    VecEnvCreate["vecenv.create_vec_env()<br/>Vectorized Creation"]
    
    ConfigKey --> LookupConfig
    LookupConfig --> EnvCreator
    LookupConfig --> VecEnvType
    VecEnvType --> VecEnvCreate
    EnvCreator --> VecEnvCreate
```

Sources: [rl_games/common/env_configurations.py:263-444](), [rl_games/common/env_configurations.py:467-472](), [rl_games/common/env_configurations.py:475-483]()

### Supported Environment Categories

| Category | Environments | Backend | Configuration Key |
|---|---|---|---|
| Classic Control | CartPole, MountainCar, Pendulum | RAY | Individual keys |
| Atari | Breakout, Pong, MsPacman | RAY/ENVPOOL/CULE | `atari_gym`, `envpool`, `cule` |
| Continuous Control | MuJoCo, DM Control | RAY/BRAX | `dm_control`, `brax` |
| Multi-Agent | SMAC, SMAC v2 | RAY | `smac`, `smac_v2` |
| Physics Simulation | Brax, Isaac Gym | BRAX/ISAAC | `brax` |

Sources: [rl_games/common/env_configurations.py:264-443]()

## Vectorized Environment Architecture

The vectorized environment system enables parallel environment execution for improved training efficiency.

### RayVecEnv Implementation

```mermaid
graph TB
    subgraph "RayVecEnv Architecture"
        RemoteWorker["RayWorker<br/>Wrapped Environment"]
        Workers["Workers Pool<br/>List of Remote Workers"]
        Coordinator["RayVecEnv<br/>Coordination Layer"]
    end
    
    subgraph "Worker Operations"
        Step["step.remote(action)"]
        Reset["reset.remote()"]
        GetInfo["get_env_info.remote()"]
    end
    
    subgraph "Data Processing"
        Concatenate["Concatenate Results<br/>concat_func()"]
        DictProcess["Process Dict Observations<br/>dicts_to_dict_with_arrays()"]
        StateProcess["Process Global States<br/>use_global_obs"]
    end
    
    Workers --> RemoteWorker
    Coordinator --> Workers
    
    RemoteWorker --> Step
    RemoteWorker --> Reset
    RemoteWorker --> GetInfo
    
    Step --> Concatenate
    Reset --> DictProcess
    GetInfo --> StateProcess
```

Sources: [rl_games/common/vecenv.py:116-186](), [rl_games/common/vecenv.py:10-114]()

### Vectorization Backends

| Backend | Implementation | Use Case | Registration |
|---|---|---|---|
| RAY | `RayVecEnv` | General parallel execution | `register('RAY', ...)` |
| ENVPOOL | `Envpool` | High-performance Atari | `register('ENVPOOL', ...)` |
| BRAX | `BraxEnv` | JAX-based physics | `register('BRAX', ...)` |
| CULE | `CuleEnv` | GPU-accelerated Atari | `register('CULE', ...)` |

Sources: [rl_games/common/vecenv.py:274-286]()

## Algorithm-Specific Players

Different RL algorithms require specialized player implementations that extend `BasePlayer` with algorithm-specific functionality.

### Player Implementations

```mermaid
graph TB
    subgraph "BasePlayer Interface"
        BasePlayer["BasePlayer<br/>Common Interface"]
        GetAction["get_action()<br/>Abstract Method"]
        Restore["restore()<br/>Abstract Method"]
    end
    
    subgraph "PPO Players"
        PpoDiscrete["PpoPlayerDiscrete<br/>Discrete Action Spaces"]
        PpoContinuous["PpoPlayerContinuous<br/>Continuous Action Spaces"]
        MaskedAction["get_masked_action()<br/>Action Masking Support"]
    end
    
    subgraph "SAC Player"
        SACPlayer["SACPlayer<br/>Off-Policy Continuous"]
        SACAction["Action Sampling<br/>dist.sample() vs dist.mean"]
    end
    
    BasePlayer --> PpoDiscrete
    BasePlayer --> PpoContinuous
    BasePlayer --> SACPlayer
    
    PpoDiscrete --> MaskedAction
    PpoContinuous --> GetAction
    SACPlayer --> SACAction
```

Sources: [rl_games/algos_torch/players.py:18-84](), [rl_games/algos_torch/players.py:86-188](), [rl_games/algos_torch/players.py:190-242]()

### Action Processing by Algorithm

| Algorithm | Action Type | Processing | Special Features |
|---|---|---|---|
| PPO Discrete | Discrete/Multi-Discrete | `torch.argmax()` for deterministic | Action masking support |
| PPO Continuous | Continuous | Action rescaling with `rescale_actions()` | Clipping to action bounds |
| SAC | Continuous | Sampling from distribution | Deterministic vs stochastic modes |

Sources: [rl_games/algos_torch/players.py:116-175](), [rl_games/algos_torch/players.py:45-70](), [rl_games/algos_torch/players.py:229-238]()

## Environment Wrappers

The wrapper system provides modular environment modifications for preprocessing, reward shaping, and observation stacking.

### Core Wrapper Types

```mermaid
graph LR
    subgraph "Observation Wrappers"
        WarpFrame["WarpFrame<br/>Resize to 84x84"]
        FrameStack["FrameStack<br/>Stack k frames"]
        ScaledFloat["ScaledFloatFrame<br/>Normalize to [0,1]"]
    end
    
    subgraph "Action Wrappers"
        MaxAndSkip["MaxAndSkipEnv<br/>Frame skipping"]
        StickyAction["StickyActionEnv<br/>Action repetition"]
        NoopReset["NoopResetEnv<br/>Random no-ops"]
    end
    
    subgraph "Reward Wrappers"
        ClipReward["ClipRewardEnv<br/>Sign-based clipping"]
        TimeLimit["TimeLimit<br/>Episode termination"]
        InfoWrapper["InfoWrapper<br/>Score tracking"]
    end
    
    subgraph "Specialized Wrappers"
        BatchedFrameStack["BatchedFrameStack<br/>Multi-agent stacking"]
        EpisodicLife["EpisodicLifeEnv<br/>Atari life handling"]
        MaskVelocity["MaskVelocityWrapper<br/>Partial observability"]
    end
```

Sources: [rl_games/common/wrappers.py:191-212](), [rl_games/common/wrappers.py:214-261](), [rl_games/common/wrappers.py:142-179](), [rl_games/common/wrappers.py:264-305]()

### Wrapper Application Patterns

| Environment Type | Common Wrapper Chain | Purpose |
|---|---|---|
| Atari | `NoopReset` → `MaxAndSkip` → `EpisodicLife` → `WarpFrame` → `FrameStack` | Standard DeepMind preprocessing |
| Continuous Control | `TimeLimit` → `FrameStack` (optional) | Basic time limits and history |
| Multi-Agent | `BatchedFrameStack` → `BatchedFrameStackWithStates` | Agent-specific processing |

Sources: [rl_games/common/wrappers.py:717-734](), [rl_games/common/wrappers.py:751-753]()

## Dynamic Checkpoint Loading

The `BasePlayer` supports dynamic checkpoint loading for evaluation scenarios, enabling real-time model updates during inference.

### Checkpoint Monitoring System

```mermaid
graph LR
    subgraph "File Monitoring"
        WatchdogObserver["Watchdog Observer<br/>Monitor Directory"]
        FileEvents["PatternMatchingEventHandler<br/>*.pth files"]
        OnFileCreated["on_file_created()<br/>New checkpoint detection"]
    end
    
    subgraph "Checkpoint Processing"
        ProcessCheckpoint["process_new_eval_checkpoint()<br/>Copy to eval dir"]
        CheckpointMutex["threading.Lock<br/>Thread safety"]
        LoadCheckpoint["maybe_load_new_checkpoint()<br/>Load during evaluation"]
    end
    
    WatchdogObserver --> FileEvents
    FileEvents --> OnFileCreated
    OnFileCreated --> ProcessCheckpoint
    ProcessCheckpoint --> CheckpointMutex
    CheckpointMutex --> LoadCheckpoint
```

Sources: [rl_games/common/player.py:86-100](), [rl_games/common/player.py:141-161](), [rl_games/common/player.py:118-140]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/a2c_continuous.py](rl_games/algos_torch/a2c_continuous.py)
- [rl_games/algos_torch/a2c_discrete.py](rl_games/algos_torch/a2c_discrete.py)
- [rl_games/algos_torch/central_value.py](rl_games/algos_torch/central_value.py)
- [rl_games/algos_torch/network_builder.py](rl_games/algos_torch/network_builder.py)
- [rl_games/algos_torch/sac_agent.py](rl_games/algos_torch/sac_agent.py)
- [rl_games/algos_torch/sac_helper.py](rl_games/algos_torch/sac_helper.py)
- [rl_games/algos_torch/torch_ext.py](rl_games/algos_torch/torch_ext.py)
- [rl_games/common/a2c_common.py](rl_games/common/a2c_common.py)
- [rl_games/common/schedulers.py](rl_games/common/schedulers.py)
- [rl_games/configs/brax/sac_ant.yaml](rl_games/configs/brax/sac_ant.yaml)
- [rl_games/configs/brax/sac_humanoid.yaml](rl_games/configs/brax/sac_humanoid.yaml)
- [rl_games/configs/mujoco/sac_ant_envpool.yaml](rl_games/configs/mujoco/sac_ant_envpool.yaml)
- [rl_games/configs/mujoco/sac_halfcheetah_envpool.yaml](rl_games/configs/mujoco/sac_halfcheetah_envpool.yaml)

</details>



This document covers the reinforcement learning algorithm implementations in RL Games. The framework supports multiple RL algorithms with both on-policy and off-policy training methods. For information about the neural network architectures used by these algorithms, see [Neural Networks and Models](#5). For details about environment integration patterns, see [Environments](#6).

## Supported Algorithms

RL Games implements several core reinforcement learning algorithms optimized for high-performance training:

### A2C (Advantage Actor-Critic)
The A2C implementation forms the foundation of the framework and supports multiple action space types. The base implementation uses PPO (Proximal Policy Optimization) modifications for stable training.

### SAC (Soft Actor-Critic) 
An off-policy algorithm for continuous control tasks that uses entropy regularization and replay buffers for sample-efficient learning.

### Self-Play Training
Specialized training setup for competitive multi-agent environments where agents learn by playing against themselves.

## Algorithm Class Hierarchy

```mermaid
graph TB
    subgraph "Base Interfaces"
        BaseAlgorithm["BaseAlgorithm<br/>interfaces/base_algorithm.py"]
    end
    
    subgraph "A2C Family"
        A2CBase["A2CBase<br/>common/a2c_common.py<br/>Base implementation"]
        ContinuousA2CBase["ContinuousA2CBase<br/>common/a2c_common.py"]
        DiscreteA2CBase["DiscreteA2CBase<br/>common/a2c_common.py"]
        A2CAgent["A2CAgent<br/>algos_torch/a2c_continuous.py<br/>Continuous PPO Agent"]
        DiscreteA2CAgent["DiscreteA2CAgent<br/>algos_torch/a2c_discrete.py<br/>Discrete PPO Agent"]
    end
    
    subgraph "SAC Family"
        SACAgent["SACAgent<br/>algos_torch/sac_agent.py<br/>Soft Actor-Critic Agent"]
    end
    
    subgraph "Supporting Systems"
        SelfPlayManager["SelfPlayManager<br/>algos_torch/self_play_manager.py"]
        CentralValueTrain["CentralValueTrain<br/>algos_torch/central_value.py"]
    end
    
    BaseAlgorithm --> A2CBase
    BaseAlgorithm --> SACAgent
    A2CBase --> ContinuousA2CBase
    A2CBase --> DiscreteA2CBase
    ContinuousA2CBase --> A2CAgent
    DiscreteA2CBase --> DiscreteA2CAgent
    
    A2CBase -.-> SelfPlayManager
    A2CBase -.-> CentralValueTrain
```

Sources: [rl_games/common/a2c_common.py:63-323](), [rl_games/algos_torch/a2c_continuous.py:12-72](), [rl_games/algos_torch/a2c_discrete.py:15-74](), [rl_games/algos_torch/sac_agent.py:21-92]()

## A2C Implementation

The A2C family uses a hierarchical class design with specialized implementations for different action spaces:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `A2CBase` | Core training loop and infrastructure | Experience collection, advantage calculation, multi-GPU support |
| `ContinuousA2CBase` | Continuous action space extensions | Gaussian policy, bounds loss |
| `DiscreteA2CBase` | Discrete action space extensions | Categorical policy, action masking |
| `A2CAgent` | Final continuous implementation | Network building, PPO loss calculation |
| `DiscreteA2CAgent` | Final discrete implementation | Discrete action handling, masked actions |

### Core Training Components

```mermaid
graph LR
    subgraph "Experience Collection"
        PlaySteps["play_steps()<br/>play_steps_rnn()"]
        ExperienceBuffer["ExperienceBuffer<br/>experience.py"]
    end
    
    subgraph "Training Loop"
        TrainEpoch["train_epoch()"]
        CalcGradients["calc_gradients()"]
        ActorLoss["actor_loss_func"]
        CriticLoss["critic_loss"]
    end
    
    subgraph "Policy Updates"
        UpdateLR["update_lr()"]
        TruncateGrads["trancate_gradients_and_step()"]
        Scheduler["AdaptiveScheduler<br/>LinearScheduler<br/>IdentityScheduler"]
    end
    
    PlaySteps --> ExperienceBuffer
    ExperienceBuffer --> TrainEpoch
    TrainEpoch --> CalcGradients
    CalcGradients --> ActorLoss
    CalcGradients --> CriticLoss
    CalcGradients --> TruncateGrads
    UpdateLR --> Scheduler
```

Sources: [rl_games/common/a2c_common.py:751-814](), [rl_games/algos_torch/a2c_continuous.py:93-194](), [rl_games/algos_torch/a2c_discrete.py:121-208]()

### Action Space Handling

The A2C implementation supports three action space types:

**Continuous Actions** ([rl_games/algos_torch/a2c_continuous.py:18-72]())
- Uses Gaussian distributions with learnable mean and standard deviation
- Supports both fixed and learned sigma
- Implements bounds loss for action constraint handling
- Action bounds are applied via `rescale_actions()` function

**Discrete Actions** ([rl_games/algos_torch/a2c_discrete.py:21-74]())
- Uses categorical distributions over discrete action spaces
- Supports action masking via `get_masked_action_values()`
- Handles invalid actions through masking mechanism

**Multi-Discrete Actions** ([rl_games/algos_torch/network_builder.py:288-289]())
- Multiple independent discrete action heads
- Each action dimension has its own categorical distribution

## SAC Implementation

SAC provides an off-policy alternative optimized for continuous control environments:

### SAC Architecture

```mermaid
graph TB
    subgraph "SAC Components"
        SACAgent_class["SACAgent"]
        Actor["Actor Network<br/>Gaussian Policy"]
        Critic["Critic Network<br/>Q-function"]
        CriticTarget["Critic Target<br/>Polyak Averaging"]
        ReplayBuffer["VectorizedReplayBuffer<br/>experience.py"]
    end
    
    subgraph "Training Process"
        UpdateCritic["update_critic()"]
        UpdateActor["update_actor_and_alpha()"]
        SoftUpdate["soft_update_params()"]
        AlphaLoss["Temperature Learning"]
    end
    
    subgraph "Action Processing"
        SquashedNormal["SquashedNormal<br/>sac_helper.py"]
        TanhTransform["TanhTransform<br/>Action Bounds"]
    end
    
    SACAgent_class --> Actor
    SACAgent_class --> Critic
    SACAgent_class --> CriticTarget
    SACAgent_class --> ReplayBuffer
    
    Actor --> SquashedNormal
    SquashedNormal --> TanhTransform
    
    UpdateCritic --> SoftUpdate
    UpdateActor --> AlphaLoss
```

Sources: [rl_games/algos_torch/sac_agent.py:21-350](), [rl_games/algos_torch/sac_helper.py:37-54]()

### SAC Training Loop

The SAC agent follows an off-policy training pattern:

1. **Environment Interaction** ([rl_games/algos_torch/sac_agent.py:443-527]())
   - Collect experiences using current policy
   - Store transitions in replay buffer
   - Support for random exploration during warmup

2. **Policy Updates** ([rl_games/algos_torch/sac_agent.py:337-350]())
   - Sample batch from replay buffer
   - Update critic networks using TD error
   - Update actor using policy gradient
   - Adjust temperature parameter α

3. **Target Network Updates** ([rl_games/algos_torch/sac_agent.py:332-335]())
   - Soft updates using Polyak averaging
   - Configurable update frequency via `critic_tau`

## Self-Play Training

Self-play enables training in competitive environments by managing multiple agent instances:

### Self-Play Components

```mermaid
graph LR
    subgraph "Self-Play System"
        SelfPlayManager_ref["SelfPlayManager<br/>Reference in a2c_common.py"]
        SelfPlayConfig["self_play_config<br/>Configuration"]
    end
    
    subgraph "Agent Management"
        CurrentAgent["Current Training Agent"]
        OpponentPool["Opponent Pool<br/>Previous Versions"]
        Selection["Opponent Selection<br/>Strategy"]
    end
    
    subgraph "Training Integration"
        A2CBaseIntegration["A2CBase Integration<br/>has_self_play_config"]
        TrainingLoop["Modified Training Loop"]
    end
    
    SelfPlayManager_ref --> SelfPlayConfig
    SelfPlayConfig --> CurrentAgent
    SelfPlayConfig --> OpponentPool
    OpponentPool --> Selection
    A2CBaseIntegration --> TrainingLoop
```

Sources: [rl_games/common/a2c_common.py:154-157](), [rl_games/common/a2c_common.py:314-316]()

## Central Value Networks

For multi-agent scenarios, RL Games supports central value functions that have access to global state information:

### Central Value Architecture

The `CentralValueTrain` class ([rl_games/algos_torch/central_value.py:13-290]()) provides:

- **Asymmetric Information**: Critics see global state while actors see local observations
- **Separate Training**: Independent optimization loop for value function
- **Multi-Agent Support**: Handles batching across multiple agents
- **RNN Support**: Maintains recurrent state across training steps

```mermaid
graph TB
    subgraph "Central Value Training"
        CentralValueTrain_class["CentralValueTrain"]
        CentralModel["Central Value Model"]
        CentralOptimizer["Separate Optimizer"]
        CentralDataset["PPODataset<br/>Central Value Data"]
    end
    
    subgraph "Integration"
        A2CIntegration["A2C Integration<br/>has_central_value"]
        StateObservations["Global State Input"]
        ValueOutputs["Centralized Values"]
    end
    
    CentralValueTrain_class --> CentralModel
    CentralValueTrain_class --> CentralOptimizer
    CentralValueTrain_class --> CentralDataset
    
    A2CIntegration --> StateObservations
    StateObservations --> ValueOutputs
```

Sources: [rl_games/algos_torch/central_value.py:13-105](), [rl_games/common/a2c_common.py:141-153]()

## Algorithm Configuration

Each algorithm is configured through YAML files that specify hyperparameters, network architectures, and training settings:

### SAC Configuration Example

```yaml
# From sac_ant.yaml
algo:
  name: sac
model:
  name: soft_actor_critic
network:
  name: soft_actor_critic
  separate: True
  space:
    continuous:
  mlp:
    units: [256, 128, 64]
    activation: relu
config:
  gamma: 0.99
  critic_tau: 0.005
  batch_size: 4096
  replay_buffer_size: 1000000
  learnable_temperature: True
```

### A2C Configuration Patterns

A2C algorithms typically configure:
- **Training Hyperparameters**: Learning rate, clip values, entropy coefficients
- **Network Architecture**: MLP units, CNN layers, RNN components  
- **Environment Settings**: Number of actors, horizon length, value bootstrap
- **Optimization**: Scheduler type, gradient clipping, mixed precision

Sources: [rl_games/configs/brax/sac_ant.yaml:1-45](), [rl_games/configs/mujoco/sac_ant_envpool.yaml:1-48]()

## Learning Rate Scheduling

RL Games provides multiple scheduling strategies implemented in [rl_games/common/schedulers.py:1-58]():

| Scheduler | Purpose | Key Parameters |
|-----------|---------|----------------|
| `IdentityScheduler` | Constant learning rate | None |
| `AdaptiveScheduler` | KL-divergence based adaptation | `kl_threshold` |
| `LinearScheduler` | Linear decay over training | `max_steps`, `min_lr` |

The adaptive scheduler ([rl_games/common/schedulers.py:19-32]()) automatically adjusts learning rates based on KL divergence to maintain training stability.

Sources: [rl_games/common/a2c_common.py:174-198](), [rl_games/common/schedulers.py:35-58]()

---

# Page: A2C (Advantage Actor-Critic)

# A2C (Advantage Actor-Critic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/a2c_continuous.py](rl_games/algos_torch/a2c_continuous.py)
- [rl_games/algos_torch/a2c_discrete.py](rl_games/algos_torch/a2c_discrete.py)
- [rl_games/algos_torch/central_value.py](rl_games/algos_torch/central_value.py)
- [rl_games/algos_torch/network_builder.py](rl_games/algos_torch/network_builder.py)
- [rl_games/algos_torch/torch_ext.py](rl_games/algos_torch/torch_ext.py)
- [rl_games/common/a2c_common.py](rl_games/common/a2c_common.py)

</details>



This document covers the A2C algorithm implementation in RL Games, which serves as the foundation for actor-critic methods including PPO (Proximal Policy Optimization). The implementation supports both discrete and continuous action spaces, multi-agent scenarios, recurrent neural networks, and distributed training.

For neural network architecture details, see [Neural Networks and Models](#5). For environment integration patterns, see [Environments](#6). For configuration options, see [Configuration System](#7).

## Architecture Overview

The A2C implementation follows a modular hierarchy with base classes providing common functionality and specialized subclasses handling action space-specific logic.

```mermaid
graph TB
    subgraph "Base Classes"
        BaseAlgorithm["BaseAlgorithm<br/>interfaces/base_algorithm.py"]
        A2CBase["A2CBase<br/>common/a2c_common.py"]
        ContinuousA2CBase["ContinuousA2CBase<br/>common/a2c_common.py"]
        DiscreteA2CBase["DiscreteA2CBase<br/>common/a2c_common.py"]
    end
    
    subgraph "Concrete Implementations"
        A2CAgent["A2CAgent<br/>algos_torch/a2c_continuous.py"]
        DiscreteA2CAgent["DiscreteA2CAgent<br/>algos_torch/a2c_discrete.py"]
    end
    
    subgraph "Supporting Components"
        NetworkBuilder["A2CBuilder<br/>network_builder.py"]
        CentralValue["CentralValueTrain<br/>central_value.py"]
        ExperienceBuffer["ExperienceBuffer<br/>experience.py"]
    end
    
    BaseAlgorithm --> A2CBase
    A2CBase --> ContinuousA2CBase
    A2CBase --> DiscreteA2CBase
    ContinuousA2CBase --> A2CAgent
    DiscreteA2CBase --> DiscreteA2CAgent
    
    A2CBase --> NetworkBuilder
    A2CBase --> CentralValue
    A2CBase --> ExperienceBuffer
```

Sources: [rl_games/common/a2c_common.py:63-323](), [rl_games/algos_torch/a2c_continuous.py:12-27](), [rl_games/algos_torch/a2c_discrete.py:15-29]()

## Core Components

### Base Algorithm Class

The `A2CBase` class provides the foundational implementation for all actor-critic variants, handling environment interaction, experience collection, and training orchestration.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `A2CBase` | Core algorithm logic | `play_steps()`, `train_epoch()`, `calc_gradients()` |
| `ExperienceBuffer` | Experience storage | `update_data()`, `get_transformed_list()` |
| `GAE Computation` | Advantage estimation | `discount_values()`, `discount_values_masks()` |
| `Neural Networks` | Policy and value functions | Built via `A2CBuilder` |

Sources: [rl_games/common/a2c_common.py:63-323](), [rl_games/common/experience.py:10-15]()

### Network Architecture Integration

The A2C implementation integrates with the model building system to create neural network architectures:

```mermaid
graph LR
    subgraph "Configuration"
        YAMLConfig["YAML Config<br/>network params"]
        BuildConfig["build_config<br/>actions_num, input_shape"]
    end
    
    subgraph "Network Building"
        ModelBuilder["model_builder.ModelBuilder<br/>load()"]
        A2CBuilder["A2CBuilder<br/>network_builder.py"]
        A2CNetwork["A2CBuilder.Network<br/>forward()"]
    end
    
    subgraph "Agent Integration"
        A2CAgent["A2CAgent<br/>self.model"]
        PolicyValue["Policy & Value<br/>logits, mu, sigma, values"]
    end
    
    YAMLConfig --> ModelBuilder
    BuildConfig --> A2CBuilder
    ModelBuilder --> A2CBuilder
    A2CBuilder --> A2CNetwork
    A2CNetwork --> A2CAgent
    A2CAgent --> PolicyValue
```

Sources: [rl_games/common/a2c_common.py:349-358](), [rl_games/algos_torch/a2c_continuous.py:28-44](), [rl_games/algos_torch/network_builder.py:196-556]()

## Training Process

### Experience Collection

The training process follows a structured pipeline for collecting experience and updating the policy:

```mermaid
graph TB
    subgraph "Experience Collection"
        EnvReset["env_reset()<br/>Initialize observations"]
        PlaySteps["play_steps()<br/>Collect horizon_length steps"]
        GetActionValues["get_action_values()<br/>Policy inference"]
        EnvStep["env_step()<br/>Environment interaction"]
        UpdateBuffer["experience_buffer.update_data()<br/>Store transitions"]
    end
    
    subgraph "Advantage Computation"
        GetValues["get_values()<br/>Value function evaluation"]
        DiscountValues["discount_values()<br/>GAE computation"]
        PrepareDataset["prepare_dataset()<br/>Format for training"]
    end
    
    subgraph "Policy Update"
        TrainEpoch["train_epoch()<br/>Multiple mini-epochs"]
        CalcGradients["calc_gradients()<br/>Policy & value loss"]
        ActorLoss["actor_loss_func()<br/>PPO clipped objective"]
        CriticLoss["critic_loss()<br/>Value function loss"]
        UpdateParams["optimizer.step()<br/>Parameter update"]
    end
    
    EnvReset --> PlaySteps
    PlaySteps --> GetActionValues
    GetActionValues --> EnvStep
    EnvStep --> UpdateBuffer
    UpdateBuffer --> PlaySteps
    
    PlaySteps --> GetValues
    GetValues --> DiscountValues
    DiscountValues --> PrepareDataset
    
    PrepareDataset --> TrainEpoch
    TrainEpoch --> CalcGradients
    CalcGradients --> ActorLoss
    CalcGradients --> CriticLoss
    ActorLoss --> UpdateParams
    CriticLoss --> UpdateParams
```

Sources: [rl_games/common/a2c_common.py:751-814](), [rl_games/common/a2c_common.py:551-566](), [rl_games/algos_torch/a2c_continuous.py:93-194]()

### Policy Gradient Computation

The algorithm implements PPO-style clipped policy gradients with additional regularization:

**Continuous Actions (`A2CAgent`)**:
- Actor loss: PPO clipped objective with policy distribution KL divergence
- Critic loss: Clipped value function loss
- Boundary loss: Regularization for action bounds
- Entropy bonus: Exploration encouragement

**Discrete Actions (`DiscreteA2CAgent`)**:
- Actor loss: PPO clipped objective with categorical policy
- Critic loss: Clipped value function loss  
- KL divergence: Simplified computation for discrete actions
- Action masking: Support for invalid action masking

Sources: [rl_games/algos_torch/a2c_continuous.py:93-194](), [rl_games/algos_torch/a2c_discrete.py:121-209]()

## Key Features

### Multi-Agent Support

The implementation supports multi-agent scenarios through central value functions:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Central Value | `CentralValueTrain` class | Shared value function using global state |
| Asymmetric Training | Separate critic network | Handle partial observability |
| Agent Coordination | Multi-agent tensor reshaping | Batch processing efficiency |

Sources: [rl_games/algos_torch/central_value.py:13-291](), [rl_games/common/a2c_common.py:141-153]()

### RNN Support

Recurrent neural networks are supported for partial observability:

```mermaid
graph LR
    subgraph "RNN Components"
        RNNStates["rnn_states<br/>Hidden state management"]
        SeqLength["seq_length<br/>Sequence processing"]
        BPTTLen["bptt_len<br/>Backprop truncation"]
        ZeroOnDone["zero_rnn_on_done<br/>Reset on episode end"]
    end
    
    subgraph "Implementation"
        PlayStepsRNN["play_steps_rnn()<br/>Sequential data collection"]
        RNNUpdate["RNN state updates<br/>Per-step processing"]
        MaskHandling["RNN mask handling<br/>Variable length sequences"]
    end
    
    RNNStates --> PlayStepsRNN
    SeqLength --> RNNUpdate
    BPTTLen --> MaskHandling
    ZeroOnDone --> RNNUpdate
```

Sources: [rl_games/common/a2c_common.py:816-895](), [rl_games/common/a2c_common.py:207-215]()

### Distributed Training

Multi-GPU training is supported through PyTorch's distributed package:

- **Gradient Synchronization**: All-reduce operations across GPUs
- **Configuration Broadcasting**: Hyperparameter synchronization
- **Rank-based Logic**: Different behavior for different GPU ranks

Sources: [rl_games/common/a2c_common.py:324-348](), [rl_games/common/a2c_common.py:88-112]()

## Configuration Parameters

Key configuration parameters control algorithm behavior:

| Parameter | Purpose | Default/Range |
|-----------|---------|---------------|
| `horizon_length` | Steps per environment rollout | Varies by environment |
| `mini_epochs` | Policy update iterations per rollout | 4-8 typical |
| `minibatch_size` | Batch size for gradient updates | Environment dependent |
| `e_clip` | PPO clipping parameter | 0.2 |
| `entropy_coef` | Exploration bonus weight | 0.01 |
| `critic_coef` | Value function loss weight | 0.5 |
| `gamma` | Discount factor | 0.99 |
| `tau` | GAE lambda parameter | 0.95 |

Sources: [rl_games/common/a2c_common.py:200-258](), [rl_games/common/a2c_common.py:285-302]()

## Algorithm Variants

The implementation supports several algorithmic variants:

**PPO vs A2C**: The implementation defaults to PPO (`self.ppo = True`) but can switch to vanilla A2C by disabling clipping.

**Value Function Options**:
- Standard value function integrated with policy network
- Central value function for multi-agent scenarios
- Experimental central value (`use_experimental_cv`)

**Action Space Handling**:
- Continuous: Gaussian policies with learnable or fixed variance
- Discrete: Categorical policies with optional action masking
- Multi-discrete: Multiple categorical distributions

Sources: [rl_games/common/a2c_common.py:166](), [rl_games/algos_torch/a2c_continuous.py:66-72](), [rl_games/algos_torch/a2c_discrete.py:68-74]()

---

# Page: SAC (Soft Actor-Critic)

# SAC (Soft Actor-Critic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/sac_agent.py](rl_games/algos_torch/sac_agent.py)
- [rl_games/algos_torch/sac_helper.py](rl_games/algos_torch/sac_helper.py)
- [rl_games/common/schedulers.py](rl_games/common/schedulers.py)
- [rl_games/configs/brax/sac_ant.yaml](rl_games/configs/brax/sac_ant.yaml)
- [rl_games/configs/brax/sac_humanoid.yaml](rl_games/configs/brax/sac_humanoid.yaml)
- [rl_games/configs/mujoco/sac_ant_envpool.yaml](rl_games/configs/mujoco/sac_ant_envpool.yaml)
- [rl_games/configs/mujoco/sac_halfcheetah_envpool.yaml](rl_games/configs/mujoco/sac_halfcheetah_envpool.yaml)

</details>



This document covers the Soft Actor-Critic (SAC) algorithm implementation in RL Games, including its core components, training process, and configuration options. SAC is an off-policy actor-critic method designed for continuous control tasks that uses maximum entropy reinforcement learning principles.

For information about the A2C algorithm implementation, see [A2C (Advantage Actor-Critic)](#4.1). For neural network architectures and model building, see [Neural Networks and Models](#5).

## Algorithm Overview

SAC is an off-policy reinforcement learning algorithm that maximizes both expected return and policy entropy. The RL Games implementation supports continuous action spaces and includes automatic temperature tuning, replay buffers, and soft target network updates.

**Key Features:**
- Off-policy learning with experience replay
- Automatic entropy coefficient (temperature) tuning
- Separate actor and critic networks with target networks
- Support for continuous action spaces only
- Soft parameter updates for stability

Sources: [rl_games/algos_torch/sac_agent.py:1-626]()

## Core Components

The SAC implementation consists of several key components that work together to implement the algorithm:

```mermaid
graph TB
    subgraph "SACAgent Class"
        SACAgent["SACAgent<br/>(BaseAlgorithm)"]
        Actor["actor<br/>(Neural Network)"]
        Critic["critic<br/>(Dual Q-Networks)"]
        CriticTarget["critic_target<br/>(Target Networks)"]
        ReplayBuffer["VectorizedReplayBuffer<br/>(Experience Storage)"]
        LogAlpha["log_alpha<br/>(Learnable Temperature)"]
    end
    
    subgraph "Optimizers"
        ActorOpt["actor_optimizer<br/>(Adam)"]
        CriticOpt["critic_optimizer<br/>(Adam)"]
        AlphaOpt["log_alpha_optimizer<br/>(Adam)"]
    end
    
    subgraph "Action Distribution"
        SquashedNormal["SquashedNormal<br/>(TanhTransform)"]
        TanhTransform["TanhTransform<br/>(Bijective Transform)"]
    end
    
    SACAgent --> Actor
    SACAgent --> Critic
    SACAgent --> CriticTarget
    SACAgent --> ReplayBuffer
    SACAgent --> LogAlpha
    
    Actor --> ActorOpt
    Critic --> CriticOpt
    LogAlpha --> AlphaOpt
    
    Actor --> SquashedNormal
    SquashedNormal --> TanhTransform
    
    style SACAgent fill:#e8f5e8
    style ReplayBuffer fill:#f3e5f5
    style SquashedNormal fill:#fff3e0
```

Sources: [rl_games/algos_torch/sac_agent.py:21-90](), [rl_games/algos_torch/sac_helper.py:37-55]()

### Network Architecture Integration

The SAC agent integrates with the model building system to construct its neural networks:

```mermaid
graph LR
    subgraph "Configuration"
        Config["config['network']"]
        ModelConfig["model: soft_actor_critic"]
        NetworkConfig["network: soft_actor_critic"]
    end
    
    subgraph "Model Building"
        ModelBuilder["model_builder.ModelBuilder"]
        NetworkBuilder["Network Builder"]
        SACModel["model.sac_network"]
    end
    
    subgraph "SAC Networks"
        ActorNet["actor<br/>(Policy Network)"]
        CriticNet["critic<br/>(Q1, Q2 Networks)"]
        CriticTargetNet["critic_target<br/>(Target Q1, Q2)"]
    end
    
    Config --> ModelBuilder
    ModelConfig --> ModelBuilder
    NetworkConfig --> NetworkBuilder
    
    ModelBuilder --> SACModel
    NetworkBuilder --> SACModel
    
    SACModel --> ActorNet
    SACModel --> CriticNet
    SACModel --> CriticTargetNet
    
    style SACModel fill:#e8f5e8
    style ActorNet fill:#f3e5f5
    style CriticNet fill:#fff3e0
```

Sources: [rl_games/algos_torch/sac_agent.py:93-96](), [rl_games/algos_torch/sac_agent.py:59-67]()

## Training Process

The SAC training process follows a structured pipeline that interleaves environment interaction with network updates:

```mermaid
graph TB
    subgraph "Environment Interaction"
        EnvReset["env_reset()"]
        PlaySteps["play_steps()"]
        ActMethod["act()"]
        EnvStep["env_step()"]
    end
    
    subgraph "Experience Management"
        ReplayAdd["replay_buffer.add()"]
        ReplaySample["replay_buffer.sample()"]
    end
    
    subgraph "Network Updates"
        UpdateMethod["update()"]
        UpdateCritic["update_critic()"]
        UpdateActor["update_actor_and_alpha()"]
        SoftUpdate["soft_update_params()"]
    end
    
    subgraph "Training Control"
        TrainEpoch["train_epoch()"]
        WarmupCheck["epoch_num < num_warmup_steps"]
        RandomExploration["random_exploration"]
    end
    
    EnvReset --> PlaySteps
    PlaySteps --> ActMethod
    ActMethod --> EnvStep
    EnvStep --> ReplayAdd
    
    PlaySteps --> WarmupCheck
    WarmupCheck --> RandomExploration
    WarmupCheck --> UpdateMethod
    
    UpdateMethod --> Replaysample
    ReplaySample --> UpdateCritic
    UpdateCritic --> UpdateActor
    UpdateActor --> SoftUpdate
    
    PlaySteps --> TrainEpoch
    
    style UpdateMethod fill:#e8f5e8
    style WarmupCheck fill:#fff3e0
    style ReplayAdd fill:#f3e5f5
```

Sources: [rl_games/algos_torch/sac_agent.py:529-531](), [rl_games/algos_torch/sac_agent.py:443-527](), [rl_games/algos_torch/sac_agent.py:337-350]()

### Update Process Details

The core update mechanism involves three separate optimization steps:

| Update Component | Method | Networks Updated | Loss Function |
|------------------|--------|------------------|---------------|
| Critic Update | `update_critic()` | Q1, Q2 networks | MSE between current Q and target Q |
| Actor Update | `update_actor_and_alpha()` | Policy network | Maximize Q(s,a) - α*log π(a\|s) |
| Temperature Update | `update_actor_and_alpha()` | α (temperature) | Match target entropy |
| Target Update | `soft_update_params()` | Target Q networks | Soft update with τ = critic_tau |

Sources: [rl_games/algos_torch/sac_agent.py:276-298](), [rl_games/algos_torch/sac_agent.py:300-330](), [rl_games/algos_torch/sac_agent.py:332-335]()

## Configuration System

SAC configuration is handled through YAML files that specify network architecture, hyperparameters, and training settings:

### Core SAC Parameters

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `gamma` | float | Discount factor | 0.99 |
| `critic_tau` | float | Soft update coefficient | 0.005 |
| `batch_size` | int | Training batch size | 2048 |
| `replay_buffer_size` | int | Experience buffer capacity | 1000000 |
| `num_warmup_steps` | int | Random exploration epochs | 10 |
| `learnable_temperature` | bool | Enable automatic α tuning | true |

### Learning Rates

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `actor_lr` | float | Actor network learning rate | 5e-4 |
| `critic_lr` | float | Critic network learning rate | 5e-4 |
| `alpha_lr` | float | Temperature learning rate | 5e-3 |
| `init_alpha` | float | Initial temperature value | 1.0 |

Sources: [rl_games/configs/brax/sac_ant.yaml:1-45](), [rl_games/configs/mujoco/sac_ant_envpool.yaml:1-48]()

### Network Configuration

The network configuration specifies the architecture for both actor and critic networks:

```yaml
network:
  name: soft_actor_critic
  separate: True
  space:
    continuous:
  mlp:
    units: [256, 128, 64]
    activation: relu
    initializer:
      name: default
  log_std_bounds: [-5, 2]
```

Sources: [rl_games/configs/brax/sac_ant.yaml:8-19]()

## Action Distribution

SAC uses a `SquashedNormal` distribution that applies a tanh transformation to ensure actions are bounded:

```mermaid
graph LR
    subgraph "Distribution Pipeline"
        Normal["pyd.Normal<br/>(loc, scale)"]
        TanhTransform["TanhTransform<br/>(Bijective)"]
        SquashedNormal["SquashedNormal<br/>(Bounded Actions)"]
    end
    
    subgraph "Properties"
        Mean["mean<br/>(Transformed μ)"]
        Sample["sample/rsample<br/>(Reparameterized)"]
        LogProb["log_prob<br/>(With Jacobian)"]
    end
    
    Normal --> TanhTransform
    TanhTransform --> SquashedNormal
    
    SquashedNormal --> Mean
    SquashedNormal --> Sample
    SquashedNormal --> LogProb
    
    style TanhTransform fill:#e8f5e8
    style SquashedNormal fill:#f3e5f5
```

**Key Features:**
- Maps unbounded normal distribution to (-1, 1) range
- Maintains differentiability for reparameterization trick
- Accounts for transformation in log probability calculation
- Used in both action sampling and log probability computation

Sources: [rl_games/algos_torch/sac_helper.py:7-34](), [rl_games/algos_torch/sac_helper.py:37-55]()

## Environment Integration

SAC integrates with the environment system for continuous control tasks:

### Action Processing

```python
# Action selection during training
actions = dist.sample() if sample else dist.mean
actions = actions.clamp(*self.action_range)
```

### Experience Collection

The replay buffer stores transitions for off-policy learning:

```python
self.replay_buffer.add(obs, action, torch.unsqueeze(rewards, 1), 
                       next_obs_processed, torch.unsqueeze(dones, 1))
```

Sources: [rl_games/algos_torch/sac_agent.py:418-426](), [rl_games/algos_torch/sac_agent.py:502]()

## Training Features

### Warmup Phase

During the initial training epochs, SAC uses random exploration:

```python
random_exploration = self.epoch_num < self.num_warmup_steps
if random_exploration:
    action = torch.rand((self.num_actors, *self.env_info["action_space"].shape), 
                       device=self._device) * 2.0 - 1.0
```

### Automatic Temperature Tuning

When `learnable_temperature` is enabled, the algorithm automatically adjusts the entropy coefficient:

```python
if self.learnable_temperature:
    alpha_loss = (self.alpha * (-log_prob - self.target_entropy).detach()).mean()
```

Sources: [rl_games/algos_torch/sac_agent.py:462-467](), [rl_games/algos_torch/sac_agent.py:321-326]()

## Performance Monitoring

SAC includes comprehensive logging and monitoring:

| Metric | Description | TensorBoard Key |
|--------|-------------|-----------------|
| Actor Loss | Policy gradient loss | `losses/a_loss` |
| Critic Loss | Q-function loss (Q1, Q2) | `losses/c1_loss`, `losses/c2_loss` |
| Entropy | Policy entropy | `losses/entropy` |
| Alpha | Temperature coefficient | `info/alpha` |
| Alpha Loss | Temperature tuning loss | `losses/alpha_loss` |

Sources: [rl_games/algos_torch/sac_agent.py:564-573]()

---

# Page: Self-Play Training

# Self-Play Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/self_play_manager.py](rl_games/algos_torch/self_play_manager.py)
- [rl_games/configs/ma/ppo_connect4_self_play.yaml](rl_games/configs/ma/ppo_connect4_self_play.yaml)
- [rl_games/configs/ma/ppo_slime_self_play.yaml](rl_games/configs/ma/ppo_slime_self_play.yaml)
- [rl_games/configs/ma/ppo_slime_v0.yaml](rl_games/configs/ma/ppo_slime_v0.yaml)
- [rl_games/configs/ppo_pendulum_torch.yaml](rl_games/configs/ppo_pendulum_torch.yaml)
- [rl_games/envs/slimevolley_selfplay.py](rl_games/envs/slimevolley_selfplay.py)

</details>



This document covers the self-play training system in RL Games, which enables agents to train against dynamic opponents that adapt as the main agent improves. The system is primarily designed for competitive multi-agent environments where an agent learns by playing against progressively better versions of itself.

For general algorithm implementations, see [A2C (Advantage Actor-Critic)](#4.1) and [SAC (Soft Actor-Critic)](#4.2). For environment integration patterns, see [Multi-Agent Environments](#6.3).

## System Overview

The self-play training system consists of three main components that work together to create adaptive opponent training:

```mermaid
graph TB
    subgraph "Self-Play Components"
        SelfPlayManager["SelfPlayManager<br/>Performance Monitoring"]
        SelfPlayEnv["Self-Play Environment<br/>Opponent Agent Integration"] 
        AlgoAgent["Training Algorithm<br/>Main Agent"]
    end
    
    subgraph "Training Loop"
        GameCollection["Game Data Collection<br/>Scores and Rewards"]
        PerformanceCheck["Performance Evaluation<br/>Mean Score Comparison"]
        WeightUpdate["Opponent Weight Update<br/>Copy Current Policy"]
    end
    
    subgraph "Environment System"
        VecEnv["Vectorized Environment<br/>Multiple Parallel Games"]
        OpponentAgents["Opponent Agent Instances<br/>Running Current Policy"]
        MainAgent["Main Agent<br/>Learning Policy"]
    end
    
    AlgoAgent --> GameCollection
    GameCollection --> SelfPlayManager
    SelfPlayManager --> PerformanceCheck
    PerformanceCheck --> WeightUpdate
    WeightUpdate --> VecEnv
    
    VecEnv --> OpponentAgents
    VecEnv --> MainAgent
    OpponentAgents --> SelfPlayEnv
    MainAgent --> SelfPlayEnv
    SelfPlayEnv --> AlgoAgent
    
    SelfPlayManager --> AlgoAgent
```

**Self-Play Training Flow**

Sources: [rl_games/algos_torch/self_play_manager.py:1-32](), [rl_games/envs/slimevolley_selfplay.py:1-64]()

## Core Components

### SelfPlayManager Class

The `SelfPlayManager` is the central coordinator that monitors training performance and triggers opponent updates:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `update_score` | float | Minimum mean score threshold to trigger opponent update |
| `games_to_check` | int | Number of recent games to evaluate for performance |
| `check_scores` | bool | Whether to use game scores (True) or rewards (False) for evaluation |
| `env_update_num` | int | Number of environment instances to update with new weights |

The manager tracks performance through the `update()` method, which evaluates recent game data and triggers weight updates when the agent shows sufficient improvement.

Sources: [rl_games/algos_torch/self_play_manager.py:3-13]()

### Environment Integration

Self-play environments wrap standard gym environments to integrate opponent agents:

```mermaid
graph LR
    subgraph "Environment Wrapper Pattern"
        GymEnv["Base Gym Environment<br/>e.g., SlimeVolley, Connect4"]
        SelfPlayWrapper["Self-Play Wrapper<br/>SlimeVolleySelfplay"]
        OpponentAgent["Opponent Agent<br/>Loaded from Config"]
    end
    
    subgraph "Action Processing"
        MainAction["Main Agent Action<br/>From Training Algorithm"]
        OpponentAction["Opponent Action<br/>From Current Policy"]
        EnvStep["Environment Step<br/>Both Actions Combined"]
    end
    
    SelfPlayWrapper --> GymEnv
    SelfPlayWrapper --> OpponentAgent
    MainAction --> SelfPlayWrapper
    OpponentAgent --> OpponentAction
    OpponentAction --> EnvStep
    MainAction --> EnvStep
    EnvStep --> SelfPlayWrapper
```

**Self-Play Environment Architecture**

The wrapper creates an opponent agent during environment reset and generates opponent actions for each step using the current policy weights.

Sources: [rl_games/envs/slimevolley_selfplay.py:8-64]()

## Configuration System

### Basic Self-Play Configuration

Self-play training requires specific configuration sections in the YAML config:

```yaml
self_play_config:
  update_score: 1.0          # Minimum improvement to update opponent
  games_to_check: 200        # Games to evaluate for performance
  check_scores: False        # Use rewards instead of scores
  env_update_num: 1          # Number of envs to update

env_config:
  self_play: True            # Enable self-play mode
  config_path: 'path/to/config.yaml'  # Config for opponent agent
```

### Advanced Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `update_score` | Required | Performance threshold for opponent updates |
| `games_to_check` | Required | Sample size for performance evaluation |
| `check_scores` | `False` | Evaluation metric selection |
| `env_update_num` | `1` | Number of environments to update simultaneously |

The `env_update_num` parameter enables distributed opponent updates across multiple environment instances, creating diverse opponent strengths during training.

Sources: [rl_games/configs/ma/ppo_slime_self_play.yaml:47-51](), [rl_games/configs/ma/ppo_connect4_self_play.yaml:69-72]()

## Training Process

### Performance Monitoring and Update Logic

The self-play manager implements a continuous monitoring system that evaluates agent performance:

```mermaid
graph TD
    subgraph "Performance Evaluation Cycle"
        GameData["Collect Game Data<br/>game_scores or game_rewards"]
        CheckSample["Check Sample Size<br/>len(data) >= games_to_check"]
        CalcMean["Calculate Mean Performance<br/>data.get_mean()"]
        CompareThreshold["Compare vs Threshold<br/>mean_scores > update_score"]
    end
    
    subgraph "Update Process"
        ClearStats["Clear Algorithm Stats<br/>algo.clear_stats()"]
        LogUpdate["Log Update Event<br/>writter.add_scalar()"]
        UpdateWeights["Update Environment Weights<br/>vec_env.set_weights()"]
        RotateIndexes["Rotate Environment Indexes<br/>Round-robin opponent updates"]
    end
    
    subgraph "Training Continuation"
        ResetCounter["Reset Update Counter<br/>updates_num = 0"]
        ContinueTraining["Continue Training Loop<br/>New Opponent Strength"]
    end
    
    GameData --> CheckSample
    CheckSample --> CalcMean
    CalcMean --> CompareThreshold
    CompareThreshold -->|"Performance Improved"| ClearStats
    CompareThreshold -->|"No Improvement"| GameData
    
    ClearStats --> LogUpdate
    LogUpdate --> UpdateWeights
    UpdateWeights --> RotateIndexes
    RotateIndexes --> ResetCounter
    ResetCounter --> ContinueTraining
    ContinueTraining --> GameData
```

**Self-Play Update Decision Flow**

Sources: [rl_games/algos_torch/self_play_manager.py:14-32]()

### Weight Distribution Strategy

The system implements a round-robin strategy for distributing updated weights across multiple environment instances:

1. **Index Management**: `env_indexes` tracks which environments receive updates
2. **Rotation Logic**: `(env_indexes + 1) % num_actors` ensures all environments eventually get updated
3. **Batch Updates**: `env_update_num` controls how many environments update simultaneously

This creates a diverse training environment where agents face opponents of varying skill levels.

Sources: [rl_games/algos_torch/self_play_manager.py:29-31]()

## Implementation Details

### Algorithm Integration

Self-play integrates with existing algorithms through the standard training interface:

| Algorithm Component | Self-Play Integration |
|-------------------|---------------------|
| `game_scores` | Performance tracking for discrete environments |
| `game_rewards` | Alternative performance metric |
| `vec_env.set_weights()` | Opponent weight updates |
| `get_weights()` | Current policy extraction |
| `clear_stats()` | Reset tracking after updates |

The system works with any algorithm that implements these interfaces, making it compatible with A2C variants and other algorithms.

Sources: [rl_games/algos_torch/self_play_manager.py:17-29]()

### Environment Weight Updates

Environment wrappers implement the `update_weights()` method to receive new opponent policies:

```python
def update_weights(self, weights):
    self.agent.set_weights(weights)
```

This method is called by the vectorized environment when the `SelfPlayManager` triggers an update, ensuring opponent agents use the latest policy weights.

Sources: [rl_games/envs/slimevolley_selfplay.py:62-63]()

### Supported Environments

The self-play system has been tested and configured for several competitive environments:

| Environment | Configuration File | Features |
|-------------|-------------------|----------|
| SlimeVolley | `ppo_slime_self_play.yaml` | Discrete actions, reward shaping |
| Connect4 | `ppo_connect4_self_play.yaml` | CNN networks, action masking |

Each environment requires a custom wrapper that implements the self-play interface and handles opponent action generation.

Sources: [rl_games/configs/ma/ppo_slime_self_play.yaml:1-63](), [rl_games/configs/ma/ppo_connect4_self_play.yaml:1-79]()

---

# Page: Neural Networks and Models

# Neural Networks and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/model_builder.py](rl_games/algos_torch/model_builder.py)
- [rl_games/algos_torch/models.py](rl_games/algos_torch/models.py)
- [rl_games/configs/test/test_discrite_testnet_aux_loss.yaml](rl_games/configs/test/test_discrite_testnet_aux_loss.yaml)
- [rl_games/envs/__init__.py](rl_games/envs/__init__.py)
- [rl_games/envs/test/rnn_env.py](rl_games/envs/test/rnn_env.py)
- [rl_games/envs/test_network.py](rl_games/envs/test_network.py)

</details>



This page documents the neural network and model architecture system in RL Games, covering how neural networks are constructed, integrated into reinforcement learning models, and managed through configuration-driven factory patterns. This system provides the foundation for implementing various RL algorithms with different action spaces and network architectures.

For detailed information about specific model implementations and their neural network structures, see [Model Architectures](#5.1). For documentation of the factory system that constructs these components, see [Network Building System](#5.2).

## Architecture Overview

The RL Games framework uses a layered architecture that separates neural network definitions from algorithm-specific model logic. The system is built around two main factory patterns: `NetworkBuilder` for constructing neural network architectures, and `ModelBuilder` for wrapping networks into algorithm-specific models.

```mermaid
graph TB
    subgraph "Configuration Layer"
        YAMLConfig["YAML Configuration"]
        NetworkConfig["Network Parameters"]
        ModelConfig["Model Parameters"]
    end
    
    subgraph "Factory Layer"
        ModelBuilder["ModelBuilder"]
        NetworkBuilder["NetworkBuilder"]
        NetworkRegistry["NETWORK_REGISTRY"]
        ModelRegistry["MODEL_REGISTRY"]
    end
    
    subgraph "Base Classes"
        BaseModel["BaseModel"]
        BaseModelNetwork["BaseModelNetwork"]
        BaseNetwork["NetworkBuilder.BaseNetwork"]
    end
    
    subgraph "Model Implementations"
        ModelA2C["ModelA2C"]
        ModelA2CContinuous["ModelA2CContinuous"]
        ModelA2CMultiDiscrete["ModelA2CMultiDiscrete"]
        ModelSACContinuous["ModelSACContinuous"]
        ModelCentralValue["ModelCentralValue"]
    end
    
    subgraph "Network Implementations"
        A2CBuilder["A2CBuilder"]
        SACBuilder["SACBuilder"]
        TestNet["TestNet"]
        SimpleNet["SimpleNet"]
    end
    
    YAMLConfig --> NetworkConfig
    YAMLConfig --> ModelConfig
    
    ModelConfig --> ModelBuilder
    NetworkConfig --> NetworkBuilder
    
    ModelBuilder --> ModelRegistry
    NetworkBuilder --> NetworkRegistry
    
    ModelRegistry --> BaseModel
    NetworkRegistry --> BaseNetwork
    
    BaseModel --> ModelA2C
    BaseModel --> ModelA2CContinuous
    BaseModel --> ModelA2CMultiDiscrete
    BaseModel --> ModelSACContinuous
    BaseModel --> ModelCentralValue
    
    BaseNetwork --> A2CBuilder
    BaseNetwork --> SACBuilder
    BaseNetwork --> TestNet
    BaseNetwork --> SimpleNet
    
    ModelA2C --> BaseModelNetwork
    ModelA2CContinuous --> BaseModelNetwork
    ModelA2CMultiDiscrete --> BaseModelNetwork
    ModelSACContinuous --> BaseModelNetwork
    ModelCentralValue --> BaseModelNetwork
```

Sources: [rl_games/algos_torch/models.py:15-34](), [rl_games/algos_torch/model_builder.py:34-61]()

## Model Type Hierarchy

The framework supports multiple model types designed for different reinforcement learning algorithms and action spaces. Each model type extends the `BaseModel` class and implements algorithm-specific forward pass logic.

| Model Class | Purpose | Action Space | Algorithm |
|-------------|---------|--------------|-----------|
| `ModelA2C` | Discrete action spaces | Discrete | A2C/PPO |
| `ModelA2CMultiDiscrete` | Multiple discrete action spaces | Multi-Discrete | A2C/PPO |
| `ModelA2CContinuous` | Continuous action spaces | Continuous | A2C/PPO |
| `ModelA2CContinuousLogStd` | Continuous with log standard deviation | Continuous | A2C/PPO |
| `ModelA2CContinuousTanh` | Bounded continuous actions | Continuous | A2C/PPO |
| `ModelSACContinuous` | Soft Actor-Critic continuous | Continuous | SAC |
| `ModelCentralValue` | Centralized value function | Any | Multi-Agent |

```mermaid
graph LR
    subgraph "Model Construction Flow"
        Config["Configuration"] --> ModelBuilder["ModelBuilder.load()"]
        ModelBuilder --> NetworkBuilder["NetworkBuilder.load()"]
        NetworkBuilder --> Network["Neural Network"]
        ModelBuilder --> ModelFactory["model_factory.create()"]
        Network --> ModelFactory
        ModelFactory --> Model["Algorithm Model"]
    end
    
    subgraph "Model Types"
        Model --> discrete_a2c["discrete_a2c → ModelA2C"]
        Model --> continuous_a2c["continuous_a2c → ModelA2CContinuous"]
        Model --> multi_discrete_a2c["multi_discrete_a2c → ModelA2CMultiDiscrete"]
        Model --> soft_actor_critic["soft_actor_critic → ModelSACContinuous"]
        Model --> central_value["central_value → ModelCentralValue"]
    end
```

Sources: [rl_games/algos_torch/models.py:64-442](), [rl_games/algos_torch/model_builder.py:38-50]()

## Base Model Infrastructure

All models inherit from `BaseModel` and contain an inner `Network` class that extends `BaseModelNetwork`. This design provides consistent interfaces for observation normalization, value normalization, and RNN state management across all model types.

```mermaid
graph TB
    subgraph "BaseModel Interface"
        BaseModel["BaseModel"]
        build["build(config)"]
        is_rnn["is_rnn()"]
        is_separate_critic["is_separate_critic()"]
        get_value_layer["get_value_layer()"]
    end
    
    subgraph "BaseModelNetwork Features"
        BaseModelNetwork["BaseModelNetwork"]
        norm_obs["norm_obs(observation)"]
        denorm_value["denorm_value(value)"]
        get_aux_loss["get_aux_loss()"]
        forward["forward(input_dict)"]
    end
    
    subgraph "Normalization Components"
        RunningMeanStd["RunningMeanStd"]
        RunningMeanStdObs["RunningMeanStdObs"]
        GeneralizedMovingStats["GeneralizedMovingStats"]
    end
    
    BaseModel --> build
    BaseModel --> is_rnn
    BaseModel --> is_separate_critic
    BaseModel --> get_value_layer
    
    BaseModelNetwork --> norm_obs
    BaseModelNetwork --> denorm_value
    BaseModelNetwork --> get_aux_loss
    BaseModelNetwork --> forward
    
    norm_obs --> RunningMeanStd
    norm_obs --> RunningMeanStdObs
    denorm_value --> GeneralizedMovingStats
```

Sources: [rl_games/algos_torch/models.py:15-62](), [rl_games/algos_torch/running_mean_std.py]()

## Factory Registration System

The framework uses a registry-based factory pattern to enable configuration-driven model and network construction. Registries map string identifiers to constructor functions, allowing YAML configurations to specify which implementations to use.

```mermaid
graph LR
    subgraph "Registration Process"
        register_network["register_network(name, class)"]
        register_model["register_model(name, class)"]
        NETWORK_REGISTRY["NETWORK_REGISTRY{}"]
        MODEL_REGISTRY["MODEL_REGISTRY{}"]
    end
    
    subgraph "Built-in Registrations"
        actor_critic["'actor_critic' → A2CBuilder"]
        resnet_actor_critic["'resnet_actor_critic' → A2CResnetBuilder"]
        soft_actor_critic_net["'soft_actor_critic' → SACBuilder"]
        discrete_a2c["'discrete_a2c' → ModelA2C"]
        continuous_a2c["'continuous_a2c' → ModelA2CContinuous"]
        sac_model["'soft_actor_critic' → ModelSACContinuous"]
    end
    
    subgraph "Custom Registrations"
        testnet["'testnet' → TestNetBuilder"]
        simplenet["'simplenet' → SimpleNetBuilder"]
        testnet_aux["'testnet_aux_loss' → TestNetAuxLossBuilder"]
    end
    
    register_network --> NETWORK_REGISTRY
    register_model --> MODEL_REGISTRY
    
    NETWORK_REGISTRY --> actor_critic
    NETWORK_REGISTRY --> resnet_actor_critic
    NETWORK_REGISTRY --> soft_actor_critic_net
    NETWORK_REGISTRY --> testnet
    NETWORK_REGISTRY --> simplenet
    NETWORK_REGISTRY --> testnet_aux
    
    MODEL_REGISTRY --> discrete_a2c
    MODEL_REGISTRY --> continuous_a2c
    MODEL_REGISTRY --> sac_model
```

Sources: [rl_games/algos_torch/model_builder.py:6-25](), [rl_games/envs/__init__.py:3-8]()

## Configuration Integration

Models and networks are constructed from YAML configuration files that specify both the network architecture and model type. The configuration system supports nested parameters for network layers, normalization settings, and algorithm-specific options.

```mermaid
graph TB
    subgraph "Configuration Structure"
        YAML["YAML Config File"]
        model_section["model: {name: 'discrete_a2c'}"]
        network_section["network: {name: 'actor_critic', layers: [...]}"]
        config_section["config: {normalize_input: true, ...}"]
    end
    
    subgraph "Loading Process"
        ModelBuilder_load["ModelBuilder.load(params)"]
        NetworkBuilder_load["NetworkBuilder.load(params['network'])"]
        model_factory_create["model_factory.create(model_name)"]
        network_factory_create["network_factory.create(network_name)"]
    end
    
    subgraph "Constructed Objects"
        BuiltNetwork["Built Network"]
        BuiltModel["Built Model"]
        NetworkInstance["network.build(config)"]
        ModelInstance["model.build(config)"]
    end
    
    YAML --> model_section
    YAML --> network_section
    YAML --> config_section
    
    model_section --> ModelBuilder_load
    network_section --> NetworkBuilder_load
    
    ModelBuilder_load --> model_factory_create
    NetworkBuilder_load --> network_factory_create
    
    network_factory_create --> BuiltNetwork
    model_factory_create --> BuiltModel
    
    BuiltNetwork --> NetworkInstance
    BuiltModel --> ModelInstance
```

Sources: [rl_games/algos_torch/model_builder.py:56-61](), [rl_games/configs/test/test_discrite_testnet_aux_loss.yaml:5-9]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/model_builder.py](rl_games/algos_torch/model_builder.py)
- [rl_games/algos_torch/models.py](rl_games/algos_torch/models.py)
- [rl_games/configs/test/test_discrite_testnet_aux_loss.yaml](rl_games/configs/test/test_discrite_testnet_aux_loss.yaml)
- [rl_games/envs/__init__.py](rl_games/envs/__init__.py)
- [rl_games/envs/test/rnn_env.py](rl_games/envs/test/rnn_env.py)
- [rl_games/envs/test_network.py](rl_games/envs/test_network.py)

</details>



This document explains the different model architectures available in RL Games, including A2C variants for different action spaces, SAC models for continuous control, and central value models for multi-agent scenarios. These models define the neural network structures and output distributions used by the reinforcement learning algorithms.

For information about the factory system that builds these models, see [Network Building System](#5.2). For algorithm-specific implementations that use these models, see [A2C](#4.1) and [SAC](#4.2).

## Base Model Architecture

All models in RL Games inherit from the `BaseModel` class, which provides a common interface for model construction. The actual neural network implementations inherit from `BaseModelNetwork`, which handles observation normalization, value normalization, and provides common utilities.

```mermaid
graph TB
    BaseModel["BaseModel"]
    BaseModelNetwork["BaseModelNetwork"]
    NetworkBuilder["NetworkBuilder"]
    
    BaseModel --> |"builds"| BaseModelNetwork
    BaseModel --> |"uses"| NetworkBuilder
    
    BaseModelNetwork --> |"implements"| ObsNorm["norm_obs()"]
    BaseModelNetwork --> |"implements"| ValueNorm["denorm_value()"]
    BaseModelNetwork --> |"implements"| AuxLoss["get_aux_loss()"]
    
    A2CModel["ModelA2C.Network"]
    SACModel["ModelSACContinuous.Network"] 
    CentralModel["ModelCentralValue.Network"]
    
    BaseModelNetwork --> A2CModel
    BaseModelNetwork --> SACModel  
    BaseModelNetwork --> CentralModel
```

The `BaseModelNetwork` class provides essential preprocessing capabilities:

| Feature | Method | Purpose |
|---------|---------|---------|
| Observation Normalization | `norm_obs()` | Normalizes input observations using running statistics |
| Value Denormalization | `denorm_value()` | Denormalizes value predictions for inference |
| Auxiliary Loss | `get_aux_loss()` | Returns auxiliary losses from the underlying network |
| RNN Support | `is_rnn()` | Indicates whether the model uses recurrent layers |

**Sources:** [rl_games/algos_torch/models.py:15-63]()

## A2C Model Variants

The framework provides several A2C model variants designed for different action spaces. Each variant handles action sampling and probability computation differently based on the action space type.

```mermaid
graph TB
    subgraph "A2C Model Types"
        ModelA2C["ModelA2C<br/>Discrete Actions"]
        ModelA2CMulti["ModelA2CMultiDiscrete<br/>Multi-Discrete Actions"] 
        ModelA2CCont["ModelA2CContinuous<br/>Continuous Actions"]
        ModelA2CLogStd["ModelA2CContinuousLogStd<br/>Continuous with LogStd"]
        ModelA2CTanh["ModelA2CContinuousTanh<br/>Bounded Continuous"]
    end
    
    subgraph "Action Distributions"
        Categorical["CategoricalMasked<br/>Discrete Sampling"]
        MultiCategorical["Multiple Categorical<br/>Multi-Discrete Sampling"]
        Normal["Normal Distribution<br/>Unbounded Continuous"]
        NormalTanh["NormalTanhDistribution<br/>Bounded Continuous"]
    end
    
    subgraph "Output Processing"
        DiscreteOut["Logits → Actions"]
        ContinuousOut["μ, σ → Actions"] 
        TanhOut["μ, logstd → Tanh Actions"]
    end
    
    ModelA2C --> Categorical --> DiscreteOut
    ModelA2CMulti --> MultiCategorical --> DiscreteOut
    ModelA2CCont --> Normal --> ContinuousOut
    ModelA2CLogStd --> Normal --> ContinuousOut
    ModelA2CTanh --> NormalTanh --> TanhOut
```

### Discrete Action Models

The `ModelA2C` class handles environments with discrete action spaces, using `CategoricalMasked` distributions to support action masking:

| Component | Training Mode | Inference Mode |
|-----------|---------------|----------------|
| **Input** | Previous actions for log probability | Current observations |
| **Distribution** | `CategoricalMasked(logits, masks)` | `CategoricalMasked(logits, masks)` |
| **Output** | `prev_neglogp`, `entropy`, `values` | `actions`, `neglogpacs`, `values` |
| **Action Sampling** | Uses previous actions | `categorical.sample()` |

**Sources:** [rl_games/algos_torch/models.py:64-122]()

### Multi-Discrete Action Models  

The `ModelA2CMultiDiscrete` class supports environments where agents can take multiple discrete actions simultaneously:

```mermaid
graph LR
    Input["Multi-Discrete Logits<br/>[logit1, logit2, ...]"]
    Split["Split Logits<br/>per Action Head"]
    Cat["Create Categorical<br/>per Head"]
    Sample["Sample Actions<br/>per Head"]
    Combine["Stack Actions<br/>→ Final Action"]
    
    Input --> Split --> Cat --> Sample --> Combine
```

**Sources:** [rl_games/algos_torch/models.py:123-194]()

### Continuous Action Models

For continuous control tasks, several model variants provide different parameterizations:

- **`ModelA2CContinuous`**: Basic continuous model outputting mean and standard deviation
- **`ModelA2CContinuousLogStd`**: Uses log standard deviation for numerical stability  
- **`ModelA2CContinuousTanh`**: Bounded actions using tanh transformation

**Sources:** [rl_games/algos_torch/models.py:195-368]()

## SAC Models

The `ModelSACContinuous` class implements the Soft Actor-Critic architecture for continuous action spaces, featuring separate actor and critic networks.

```mermaid
graph TB
    subgraph "SAC Architecture"
        SACModel["ModelSACContinuous"]
        SACNetwork["SAC Network"]
        
        Actor["Actor Network<br/>μ, σ outputs"]
        Critic["Critic Network<br/>Q-value estimation"]
        CriticTarget["Critic Target<br/>Target Q-values"]
    end
    
    subgraph "Distribution"
        SquashedNormal["SquashedNormal<br/>Bounded Actions"]
        TanhTransform["Tanh Transform<br/>Action Bounds"]
    end
    
    SACModel --> SACNetwork
    SACNetwork --> Actor
    SACNetwork --> Critic  
    SACNetwork --> CriticTarget
    
    Actor --> SquashedNormal
    SquashedNormal --> TanhTransform
```

The SAC model provides three key methods:
- `actor(obs)`: Returns action distribution parameters
- `critic(obs, action)`: Returns Q-value estimates
- `critic_target(obs, action)`: Returns target Q-values

**Sources:** [rl_games/algos_torch/models.py:411-442]()

## Central Value Models

The `ModelCentralValue` class is designed for multi-agent scenarios where agents share a centralized value function while maintaining decentralized policies.

```mermaid
graph TB
    subgraph "Central Value Architecture"
        CentralModel["ModelCentralValue"]
        ValueOnly["Value Network Only<br/>No Policy Output"]
        SharedState["Shared State Information<br/>Global Observations"]
    end
    
    subgraph "Multi-Agent Context"
        Agent1["Agent 1 Policy"]
        Agent2["Agent 2 Policy"] 
        AgentN["Agent N Policy"]
        SharedValue["Shared Value Function"]
    end
    
    CentralModel --> ValueOnly
    ValueOnly --> SharedValue
    
    SharedState --> SharedValue
    Agent1 -.-> SharedValue
    Agent2 -.-> SharedValue
    AgentN -.-> SharedValue
```

The central value model only outputs value estimates and RNN states, without policy logits or action distributions.

**Sources:** [rl_games/algos_torch/models.py:370-408]()

## Distribution and Action Sampling

The framework includes specialized distribution classes for handling different action space requirements:

### NormalTanhDistribution

The `NormalTanhDistribution` class implements a normal distribution followed by a tanh transformation, providing bounded continuous actions:

```mermaid
graph LR
    subgraph "Tanh Distribution Pipeline"
        Normal["Normal(μ, σ)"]
        TanhBijector["TanhBijector<br/>tanh(x)"]
        BoundedAction["Bounded Action<br/>∈ [-1, 1]"]
        
        LogProb["Log Probability<br/>with Jacobian"]
        Entropy["Entropy Computation<br/>with Transform"]
    end
    
    Normal --> TanhBijector --> BoundedAction
    Normal --> LogProb
    Normal --> Entropy
    TanhBijector --> LogProb
    TanhBijector --> Entropy
```

Key methods include:
- `sample()`: Generates bounded actions
- `log_prob()`: Computes log probabilities with Jacobian correction
- `entropy()`: Computes entropy accounting for the transformation

**Sources:** [rl_games/algos_torch/models.py:444-520]()

## Model Registration and Integration

Models are registered with the model factory system using specific names that correspond to algorithm and action space combinations:

| Model Name | Class | Action Space | Algorithm |
|------------|-------|--------------|-----------|
| `discrete_a2c` | `ModelA2C` | Discrete | A2C |
| `multi_discrete_a2c` | `ModelA2CMultiDiscrete` | Multi-Discrete | A2C |
| `continuous_a2c` | `ModelA2CContinuous` | Continuous | A2C |
| `continuous_a2c_logstd` | `ModelA2CContinuousLogStd` | Continuous | A2C |
| `continuous_a2c_tanh` | `ModelA2CContinuousTanh` | Bounded Continuous | A2C |
| `soft_actor_critic` | `ModelSACContinuous` | Continuous | SAC |
| `central_value` | `ModelCentralValue` | Any | Multi-Agent |

**Sources:** [rl_games/algos_torch/model_builder.py:38-50]()

---

# Page: Network Building System

# Network Building System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/model_builder.py](rl_games/algos_torch/model_builder.py)
- [rl_games/algos_torch/models.py](rl_games/algos_torch/models.py)
- [rl_games/configs/test/test_discrite_testnet_aux_loss.yaml](rl_games/configs/test/test_discrite_testnet_aux_loss.yaml)
- [rl_games/envs/__init__.py](rl_games/envs/__init__.py)
- [rl_games/envs/test/rnn_env.py](rl_games/envs/test/rnn_env.py)
- [rl_games/envs/test_network.py](rl_games/envs/test_network.py)

</details>



## Purpose and Scope

The Network Building System provides a factory pattern implementation for constructing neural networks and models in RL Games. This system enables configuration-driven architecture construction, allowing users to specify network types and model variants through YAML configuration files rather than hardcoded implementations. The system supports both built-in network architectures and custom user-defined networks through a registration mechanism.

For information about specific model architectures and their neural network structures, see [Model Architectures](#5.1). For broader configuration details, see [Configuration System](#7).

## Factory Architecture Overview

The network building system consists of two main factory classes that work together to construct complete models from configuration parameters:

```mermaid
graph TB
    subgraph "Configuration Input"
        YAMLConfig["YAML Configuration"]
        NetworkParams["network: {name, mlp, cnn, etc}"]
        ModelParams["model: {name}"]
    end
    
    subgraph "Factory System"
        ModelBuilder["ModelBuilder"]
        NetworkBuilder["NetworkBuilder"]
        NetFactory["network_factory<br/>(ObjectFactory)"]
        ModelFactory["model_factory<br/>(ObjectFactory)"]
    end
    
    subgraph "Registry Storage"
        NETWORK_REGISTRY["NETWORK_REGISTRY<br/>{name: constructor}"]
        MODEL_REGISTRY["MODEL_REGISTRY<br/>{name: constructor}"]
    end
    
    subgraph "Built-in Builders"
        A2CBuilder["A2CBuilder"]
        SACBuilder["SACBuilder"] 
        ResnetBuilder["A2CResnetBuilder"]
        RNDBuilder["RNDCuriosityBuilder"]
    end
    
    subgraph "Built-in Models"
        ModelA2C["ModelA2C"]
        ModelSAC["ModelSACContinuous"]
        CentralValue["ModelCentralValue"]
    end
    
    subgraph "Output"
        FinalModel["Complete Model Instance"]
    end
    
    YAMLConfig --> NetworkParams
    YAMLConfig --> ModelParams
    
    ModelBuilder --> NetworkBuilder
    ModelBuilder --> ModelFactory
    NetworkBuilder --> NetFactory
    
    NetFactory --> NETWORK_REGISTRY
    ModelFactory --> MODEL_REGISTRY
    
    NETWORK_REGISTRY --> A2CBuilder
    NETWORK_REGISTRY --> SACBuilder
    NETWORK_REGISTRY --> ResnetBuilder
    NETWORK_REGISTRY --> RNDBuilder
    
    MODEL_REGISTRY --> ModelA2C
    MODEL_REGISTRY --> ModelSAC
    MODEL_REGISTRY --> CentralValue
    
    NetworkParams --> NetworkBuilder
    ModelParams --> ModelBuilder
    
    NetworkBuilder --> FinalModel
    ModelBuilder --> FinalModel
```

Sources: [rl_games/algos_torch/model_builder.py:16-61]()

## NetworkBuilder System

The `NetworkBuilder` class manages the creation of neural network architectures through a factory pattern. It maintains an internal `ObjectFactory` that maps network names to their corresponding builder classes.

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `network_factory` | ObjectFactory instance for network creation | [rl_games/algos_torch/model_builder.py:18]() |
| `NETWORK_REGISTRY` | Global registry mapping names to constructors | [rl_games/algos_torch/model_builder.py:6]() |
| Built-in builders | Pre-registered network architectures | [rl_games/algos_torch/model_builder.py:20-24]() |

### Built-in Network Types

The system includes several pre-registered network builders:

- `actor_critic` → `network_builder.A2CBuilder()`
- `resnet_actor_critic` → `network_builder.A2CResnetBuilder()` 
- `rnd_curiosity` → `network_builder.RNDCuriosityBuilder()`
- `soft_actor_critic` → `network_builder.SACBuilder()`

### Network Registration

Custom networks can be registered using the `register_network` function:

```python
def register_network(name, target_class):
    NETWORK_REGISTRY[name] = lambda **kwargs: target_class()
```

Sources: [rl_games/algos_torch/model_builder.py:9-10](), [rl_games/envs/__init__.py:6-8]()

## ModelBuilder System  

The `ModelBuilder` class creates complete model instances by combining networks with algorithm-specific model wrappers. Each model type encapsulates the forward pass logic, action sampling, and loss computation for its corresponding algorithm.

### Built-in Model Types

| Model Name | Class | Purpose |
|------------|-------|---------|
| `discrete_a2c` | `ModelA2C` | Discrete action spaces with categorical distributions |
| `multi_discrete_a2c` | `ModelA2CMultiDiscrete` | Multiple discrete action spaces |
| `continuous_a2c` | `ModelA2CContinuous` | Continuous actions with normal distributions |
| `continuous_a2c_logstd` | `ModelA2CContinuousLogStd` | Continuous with log-standard deviation |
| `continuous_a2c_tanh` | `ModelA2CContinuousTanh` | Continuous with tanh output bounds |
| `soft_actor_critic` | `ModelSACContinuous` | SAC algorithm for continuous control |
| `central_value` | `ModelCentralValue` | Centralized value functions for multi-agent |

### Model Factory Pattern

The `ModelBuilder` creates models through a two-step process:

1. **Network Creation**: Uses `NetworkBuilder` to create the neural network
2. **Model Wrapping**: Wraps the network in an algorithm-specific model class

Sources: [rl_games/algos_torch/model_builder.py:34-60](), [rl_games/algos_torch/models.py:64-442]()

## Network and Model Building Flow

The complete building process follows a structured pipeline from configuration to instantiated models:

```mermaid
graph LR
    subgraph "Input Processing"
        Config["Configuration Parameters"]
        NetworkName["params['network']['name']"]
        ModelName["params['model']['name']"]
    end
    
    subgraph "NetworkBuilder.load()"
        LoadNetwork["network_factory.create(network_name)"]
        NetworkLoad["network.load(params)"]
        NetworkInstance["Network Instance"]
    end
    
    subgraph "ModelBuilder.load()"
        GetNetwork["network_builder.load(params['network'])"]
        CreateModel["model_factory.create(model_name, network=network)"]
        ModelInstance["Model Instance"]
    end
    
    subgraph "BaseModel.build()"
        BuildCall["model.build(config)"]
        NetworkBuild["network_builder.build(model_class, **config)"]
        WrapNetwork["Network(built_network, obs_shape, normalize_value, etc)"]
        FinalModel["Complete Model Ready for Training"]
    end
    
    Config --> NetworkName
    Config --> ModelName
    
    NetworkName --> LoadNetwork
    LoadNetwork --> NetworkLoad
    NetworkLoad --> NetworkInstance
    
    ModelName --> CreateModel
    NetworkInstance --> GetNetwork
    GetNetwork --> CreateModel
    CreateModel --> ModelInstance
    
    ModelInstance --> BuildCall
    BuildCall --> NetworkBuild
    NetworkBuild --> WrapNetwork
    WrapNetwork --> FinalModel
```

Sources: [rl_games/algos_torch/model_builder.py:26-31](), [rl_games/algos_torch/model_builder.py:56-60](), [rl_games/algos_torch/models.py:28-34]()

## Custom Network Implementation

Users can implement custom networks by extending `NetworkBuilder.BaseNetwork` and registering them with the system. The example below shows the implementation pattern:

### Network Interface Requirements

Custom networks must implement:

- `is_rnn()` → Returns whether the network uses recurrent layers
- `forward(obs)` → Main forward pass returning actions, values, and states
- Optional: `get_aux_loss()` → Returns auxiliary loss dictionary

### Example Implementation

The `TestNet` class demonstrates a custom network for dictionary observation spaces:

```python
class TestNet(NetworkBuilder.BaseNetwork):
    def __init__(self, params, **kwargs):
        # Extract parameters
        actions_num = kwargs.pop('actions_num')
        input_shape = kwargs.pop('input_shape')
        
        # Build network layers
        self.linear1 = nn.Linear(num_inputs, 256)
        self.mean_linear = nn.Linear(64, actions_num)
        self.value_linear = nn.Linear(64, 1)
```

### Registration Process

Custom networks are registered during module initialization:

```python
from rl_games.algos_torch import model_builder
model_builder.register_network('testnet', TestNetBuilder)
```

Sources: [rl_games/envs/test_network.py:7-40](), [rl_games/envs/test_network.py:44-56](), [rl_games/envs/__init__.py:3-8]()

## Auxiliary Loss Support

The system supports auxiliary losses through the `get_aux_loss()` method. Networks can return a dictionary of named auxiliary losses that are automatically integrated into the training process:

```python
def get_aux_loss(self):
    return {
        'aux_dist_loss': torch.nn.functional.mse_loss(prediction, target)
    }
```

This mechanism enables additional training objectives like auxiliary prediction tasks or regularization terms.

Sources: [rl_games/envs/test_network.py:89-90](), [rl_games/envs/test_network.py:102]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/players.py](rl_games/algos_torch/players.py)
- [rl_games/common/env_configurations.py](rl_games/common/env_configurations.py)
- [rl_games/common/player.py](rl_games/common/player.py)
- [rl_games/common/vecenv.py](rl_games/common/vecenv.py)
- [rl_games/common/wrappers.py](rl_games/common/wrappers.py)
- [rl_games/configs/atari/ppo_breakout.yaml](rl_games/configs/atari/ppo_breakout.yaml)
- [rl_games/configs/atari/ppo_breakout_envpool.yaml](rl_games/configs/atari/ppo_breakout_envpool.yaml)
- [rl_games/configs/atari/ppo_pong_envpool.yaml](rl_games/configs/atari/ppo_pong_envpool.yaml)
- [rl_games/configs/mujoco/ant.yaml](rl_games/configs/mujoco/ant.yaml)
- [rl_games/configs/mujoco/ant_envpool.yaml](rl_games/configs/mujoco/ant_envpool.yaml)
- [rl_games/configs/mujoco/humanoid_envpool.yaml](rl_games/configs/mujoco/humanoid_envpool.yaml)
- [rl_games/envs/cule.py](rl_games/envs/cule.py)
- [rl_games/envs/envpool.py](rl_games/envs/envpool.py)

</details>



This document covers the environment management system in RL Games, including environment configuration, vectorized execution backends, preprocessing wrappers, and the player interface for environment interaction. For information about training algorithms that interact with these environments, see [Algorithms](#4). For details about the training orchestration system, see [Training Orchestration](#3.1).

## Environment Configuration System

RL Games uses a registry-based system to manage different environment types and their creation. The central configuration system is implemented in `env_configurations.py` and provides a unified interface for creating environments across different backends.

```mermaid
graph TB
    ConfigRegistry["configurations dict<br/>[env_configurations.py:263-444]"]
    EnvFactory["Environment Factory Functions<br/>[env_configurations.py:47-254]"]
    BasePlayer["BasePlayer<br/>[player.py:16]"]
    VecEnvFactory["create_vec_env()<br/>[vecenv.py:270-272]"]
    
    ConfigRegistry --> EnvFactory
    ConfigRegistry --> VecEnvFactory
    EnvFactory --> BasePlayer
    VecEnvFactory --> BasePlayer
    
    ConfigRegistry --> AtariFactory["create_atari_gym_env()<br/>[env_configurations.py:96-103]"]
    ConfigRegistry --> GymFactory["create_default_gym_env()<br/>[env_configurations.py:47-61]"]
    ConfigRegistry --> SmacFactory["create_smac()<br/>[env_configurations.py:161-179]"]
    ConfigRegistry --> DMControlFactory["create_dm_control_env()<br/>[env_configurations.py:105-114]"]
```

The configuration system maps environment names to factory functions and vectorization types:

| Environment Key | Factory Function | Vectorization Type | Purpose |
|----------------|------------------|-------------------|---------|
| `envpool` | `create_envpool` | `ENVPOOL` | High-performance C++ environments |
| `cule` | `create_cule` | `CULE` | GPU-accelerated Atari |
| `brax` | `create_brax_env` | `BRAX` | JAX-based physics simulation |
| `atari_gym` | `create_atari_gym_env` | `RAY` | Standard Atari environments |
| `openai_gym` | `create_default_gym_env` | `RAY` | OpenAI Gym environments |
| `smac` | `create_smac` | `RAY` | StarCraft II multi-agent |

Sources: [rl_games/common/env_configurations.py:263-444](), [rl_games/common/env_configurations.py:446-472]()

## Vectorized Environment Backends

RL Games supports multiple vectorized environment backends for parallel execution. Each backend provides different performance characteristics and capabilities.

```mermaid
graph TB
    IVecEnv["IVecEnv Interface<br/>[ivecenv.py]"]
    
    RayVecEnv["RayVecEnv<br/>[vecenv.py:116-257]"]
    EnvpoolBackend["Envpool<br/>[envs/envpool.py:14-104]"]
    CuleBackend["CuleEnv<br/>[envs/cule.py:7-84]"]
    BraxBackend["BraxEnv<br/>[envs/brax.py]"]
    
    IVecEnv --> RayVecEnv
    IVecEnv --> EnvpoolBackend
    IVecEnv --> CuleBackend
    IVecEnv --> BraxBackend
    
    RayVecEnv --> RayWorker["RayWorker<br/>[vecenv.py:10-114]"]
    EnvpoolBackend --> EnvPoolCore["envpool library<br/>C++ backend"]
    CuleBackend --> TorchCule["torchcule.atari.Env<br/>GPU Atari backend"]
    BraxBackend --> BraxCore["JAX physics<br/>simulation"]
```

### Ray Vectorized Environments

The `RayVecEnv` class provides distributed environment execution using Ray:

- **Ray Workers**: Each environment runs in a separate Ray actor ([vecenv.py:10-114]())
- **Asynchronous Execution**: Environments step independently and results are collected ([vecenv.py:166-212]())
- **Observation Concatenation**: Results are automatically concatenated across environments ([vecenv.py:196-212]())

### High-Performance Backends

Specialized backends provide optimized execution:

- **EnvPool**: C++ implementation for Atari and MuJoCo with minimal Python overhead ([envs/envpool.py:14-104]())
- **Cule**: GPU-accelerated Atari environments using PyTorch tensors ([envs/cule.py:7-84]())
- **Brax**: JAX-based physics simulation with GPU acceleration

Sources: [rl_games/common/vecenv.py:116-286](), [rl_games/envs/envpool.py:1-104](), [rl_games/envs/cule.py:1-84]()

## Environment Wrappers and Preprocessing

RL Games provides extensive environment preprocessing through wrapper chains. These wrappers standardize observations, handle frame stacking, and apply common transformations.

```mermaid
graph LR
    RawEnv["Raw Environment"]
    
    AtariWrapper["make_atari_deepmind()<br/>[wrappers.py:751-753]"]
    FrameWrap["WarpFrame<br/>[wrappers.py:191-212]"]
    FrameStack["FrameStack<br/>[wrappers.py:214-261]"]
    ClipReward["ClipRewardEnv<br/>[wrappers.py:182-188]"]
    
    ProcessedEnv["Processed Environment"]
    
    RawEnv --> AtariWrapper
    AtariWrapper --> FrameWrap
    FrameWrap --> FrameStack  
    FrameStack --> ClipReward
    ClipReward --> ProcessedEnv
    
    BatchWrap["BatchedFrameStack<br/>[wrappers.py:264-304]"]
    BatchWithState["BatchedFrameStackWithStates<br/>[wrappers.py:306-364]"]
    
    RawEnv --> BatchWrap
    RawEnv --> BatchWithState
```

### Common Wrapper Types

| Wrapper Class | Purpose | Key Features |
|---------------|---------|--------------|
| `WarpFrame` | Image preprocessing | Resize to 84x84, grayscale conversion |
| `FrameStack` | Temporal context | Stack k recent frames |
| `ClipRewardEnv` | Reward normalization | Clip rewards to {-1, 0, 1} |
| `BatchedFrameStack` | Multi-agent stacking | Handle batched observations |
| `EpisodicLifeEnv` | Atari life handling | Treat life loss as episode end |

### Atari Preprocessing Pipeline

The standard Atari preprocessing chain ([wrappers.py:717-733]()):

1. **NoopResetEnv**: Random no-op actions at reset ([wrappers.py:32-59]())
2. **MaxAndSkipEnv**: Frame skipping with max pooling ([wrappers.py:142-179]())
3. **EpisodicLifeEnv**: Life-based episode termination ([wrappers.py:83-117]())
4. **FireResetEnv**: Handle environments requiring fire action ([wrappers.py:62-80]())
5. **WarpFrame**: Image resizing and grayscale conversion ([wrappers.py:191-212]())
6. **FrameStack**: Stack 4 consecutive frames ([wrappers.py:214-261]())

Sources: [rl_games/common/wrappers.py:717-753](), [rl_games/common/wrappers.py:32-261]()

## Player System for Environment Interaction

The `BasePlayer` class provides a unified interface for environment interaction during both training and inference. It handles observation preprocessing, action execution, and state management.

```mermaid
graph TB
    BasePlayer["BasePlayer<br/>[player.py:16-449]"]
    
    EnvCreation["Environment Creation<br/>[player.py:29-41]"]
    ObsProcessing["Observation Processing<br/>[player.py:167-230]"]
    ActionExecution["Action Execution<br/>[player.py:180-194]"]
    StateManagement["State Management<br/>[player.py:56-84]"]
    
    BasePlayer --> EnvCreation
    BasePlayer --> ObsProcessing  
    BasePlayer --> ActionExecution
    BasePlayer --> StateManagement
    
    EnvCreation --> VecEnvCreate["vecenv.create_vec_env()<br/>[player.py:33-34]"]
    EnvCreation --> RegularEnv["env_configurations<br/>[player.py:38-39]"]
    
    ObsProcessing --> CastObs["cast_obs()<br/>[player.py:219-230]"]
    ObsProcessing --> PreprocObs["_preproc_obs()<br/>[player.py:167-178]"]
    
    ActionExecution --> EnvStep["env_step()<br/>[player.py:180-194]"]
    ActionExecution --> EnvReset["env_reset()<br/>[player.py:237-239]"]
```

### Player Lifecycle

The player manages the complete environment interaction lifecycle:

1. **Initialization**: Environment creation and configuration ([player.py:18-101]())
2. **Episode Loop**: Repeated observation-action cycles ([player.py:273-425]())
3. **Observation Processing**: Convert observations to tensors ([player.py:196-230]())
4. **Action Preprocessing**: Scale and clip actions as needed ([player.py:232-235]())
5. **State Management**: Handle RNN states and episode boundaries ([player.py:267-271]())

### Evaluation and Checkpoint Monitoring

The player supports dynamic evaluation with checkpoint monitoring:

- **File Watching**: Monitor directory for new checkpoints ([player.py:86-101]())
- **Safe Loading**: Validate checkpoints before loading ([player.py:118-139]())
- **Continuous Evaluation**: Load new models during evaluation runs ([player.py:323-324]())

Sources: [rl_games/common/player.py:16-449](), [rl_games/algos_torch/players.py:1-242]()

## Supported Environment Types

RL Games supports a wide range of environment types through its modular configuration system. Each environment type has specific integration patterns and preprocessing requirements.

```mermaid
graph TB
    subgraph "Classical Control"
        CartPole["CartPole-v1<br/>[env_configurations.py:264-267]"]
        MountainCar["MountainCar-v0<br/>[env_configurations.py:276-279]"]
        Pendulum["Pendulum-v0<br/>[env_configurations.py:284-287]"]
    end
    
    subgraph "Atari Games"  
        AtariEnvPool["Atari + EnvPool<br/>[configs/atari/ppo_breakout_envpool.yaml]"]
        AtariCule["Atari + Cule<br/>[envs/cule.py:7-84]"]
        AtariGym["Atari + Gym<br/>[env_configurations.py:96-103]"]
    end
    
    subgraph "Continuous Control"
        MuJoCo["MuJoCo Environments<br/>[configs/mujoco/ant.yaml]"]
        DMControl["DM Control<br/>[env_configurations.py:105-114]"]
        BraxPhysics["Brax Physics<br/>[envs/brax.py]"]
    end
    
    subgraph "Multi-Agent"
        SMAC["StarCraft II SMAC<br/>[env_configurations.py:161-179]"]
        SMACv2["SMAC v2<br/>[env_configurations.py:181-194]"]
    end
```

### Environment-Specific Configurations

Different environment types require specific configuration parameters:

**Atari with EnvPool** ([configs/atari/ppo_breakout_envpool.yaml:72-76]()):
```yaml
env_config:
  env_name: Breakout-v5
  episodic_life: True
  has_lives: True
```

**MuJoCo Environments** ([configs/mujoco/ant.yaml:59-62]()):
```yaml
env_config:
  name: Ant-v3
  seed: 5
```

**Multi-Agent SMAC** ([env_configurations.py:161-179]()):
- Supports frame stacking for temporal information
- Handles central value functions for multi-agent training
- Provides both flattened and spatial observation formats

Sources: [rl_games/common/env_configurations.py:263-444](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:1-82](), [rl_games/configs/mujoco/ant.yaml:1-64]()

---

# Page: Atari Games

# Atari Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/common/algo_observer.py](rl_games/common/algo_observer.py)
- [rl_games/configs/atari/ppo_breakout.yaml](rl_games/configs/atari/ppo_breakout.yaml)
- [rl_games/configs/atari/ppo_breakout_envpool.yaml](rl_games/configs/atari/ppo_breakout_envpool.yaml)
- [rl_games/configs/atari/ppo_pacman_torch_rnn.yaml](rl_games/configs/atari/ppo_pacman_torch_rnn.yaml)
- [rl_games/configs/atari/ppo_pong.yaml](rl_games/configs/atari/ppo_pong.yaml)
- [rl_games/configs/atari/ppo_pong_envpool.yaml](rl_games/configs/atari/ppo_pong_envpool.yaml)
- [rl_games/configs/mujoco/ant.yaml](rl_games/configs/mujoco/ant.yaml)
- [rl_games/configs/mujoco/ant_envpool.yaml](rl_games/configs/mujoco/ant_envpool.yaml)
- [rl_games/configs/mujoco/humanoid_envpool.yaml](rl_games/configs/mujoco/humanoid_envpool.yaml)
- [rl_games/envs/cule.py](rl_games/envs/cule.py)
- [rl_games/envs/envpool.py](rl_games/envs/envpool.py)

</details>



This page documents the integration of Atari environments within the RL Games framework, covering the supported environment backends, configuration patterns, and neural network architectures optimized for image-based observations. For continuous control environments, see [Continuous Control](#6.2). For multi-agent setups, see [Multi-Agent Environments](#6.3).

## Environment Backends

RL Games supports multiple backends for running Atari environments, each with different performance characteristics and hardware requirements.

### EnvPool Backend

The primary high-performance backend for Atari games uses EnvPool for C++ accelerated environment execution.

```mermaid
graph TB
    subgraph "EnvPool Integration"
        Config["Configuration YAML"]
        EnvpoolWrapper["Envpool Class"]
        EnvpoolLib["EnvPool C++ Library"]
        Observations["Preprocessed Observations"]
    end
    
    subgraph "Score Tracking"
        InfoDict["Environment Info Dict"]
        ScoreUpdater["_set_scores Method"]
        ReturnedScores["Episode Scores"]
    end
    
    subgraph "Life Management"
        LivesInfo["lives Info Key"]
        EpisodicLife["episodic_life Flag"]
        GameTermination["Episode Termination Logic"]
    end
    
    Config --> EnvpoolWrapper
    EnvpoolWrapper --> EnvpoolLib
    EnvpoolLib --> Observations
    
    EnvpoolWrapper --> InfoDict
    InfoDict --> ScoreUpdater
    ScoreUpdater --> ReturnedScores
    
    InfoDict --> LivesInfo
    LivesInfo --> EpisodicLife
    EpisodicLife --> GameTermination
```

The `Envpool` class provides vectorized environment execution with automatic score tracking and life management for games like Breakout that have multiple lives per episode.

**Sources:** [rl_games/envs/envpool.py:14-105](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:1-82]()

### Cule Backend

For GPU-accelerated training, the Cule backend runs Atari environments entirely on GPU using TorchCULE.

```mermaid
graph TB
    subgraph "Cule GPU Environment"
        CuleEnv["CuleEnv Class"]
        TorchCULE["TorchCULE Library"]
        GPUTensors["GPU Tensor Observations"]
        ActionSpace["Discrete Action Space"]
    end
    
    subgraph "Configuration Options"
        DeviceConfig["device: cuda:0"]
        ColorMode["color_mode: gray"]
        FrameSkip["frameskip: 4"]
        EpisodicLife["episodic_life: bool"]
    end
    
    subgraph "Observation Processing"
        ObsSpace["84x84x1 Observation Space"]
        DictObsSpace["Optional Dict Observation Space"]
        RewardClipping["Reward Clipping"]
    end
    
    CuleEnv --> TorchCULE
    TorchCULE --> GPUTensors
    
    DeviceConfig --> CuleEnv
    ColorMode --> CuleEnv
    FrameSkip --> CuleEnv
    EpisodicLife --> CuleEnv
    
    GPUTensors --> ObsSpace
    ObsSpace --> DictObsSpace
    DictObsSpace --> RewardClipping
```

**Sources:** [rl_games/envs/cule.py:7-84]()

### Ray Backend

The default Ray backend provides standard Gym environment integration with multi-process parallelization.

| Backend | Performance | GPU Support | Configuration Key |
|---------|-------------|-------------|-------------------|
| EnvPool | Highest | CPU optimized | `env_name: envpool` |
| Cule | High | GPU required | `env_name: cule` |
| Ray | Standard | CPU/GPU hybrid | `env_name: PongNoFrameskip-v4` |

## Configuration Patterns

### Standard Atari Configuration

All Atari configurations share common patterns for discrete action spaces and CNN-based observation processing:

```mermaid
graph LR
    subgraph "Algorithm Configuration"
        A2CDiscrete["a2c_discrete"]
        DiscreteModel["discrete_a2c"]
        ActorCritic["actor_critic"]
    end
    
    subgraph "Network Architecture"
        CNNLayers["Convolutional Layers"]
        MLPLayers["MLP Feature Processing"]
        DiscreteActions["Discrete Action Output"]
    end
    
    subgraph "Training Parameters"
        PPOClipping["PPO Clipping: 0.2"]
        EntropyCoef["Entropy: 0.01"]
        LearningRate["LR: 3e-4 to 8e-4"]
        Gamma["Discount: 0.99-0.999"]
    end
    
    A2CDiscrete --> DiscreteModel
    DiscreteModel --> ActorCritic
    ActorCritic --> CNNLayers
    CNNLayers --> MLPLayers
    MLPLayers --> DiscreteActions
    
    PPOClipping --> A2CDiscrete
    EntropyCoef --> A2CDiscrete
    LearningRate --> A2CDiscrete
    Gamma --> A2CDiscrete
```

**Sources:** [rl_games/configs/atari/ppo_pong.yaml:3-7](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:3-7]()

### Environment-Specific Settings

Different Atari games require specific configuration adjustments:

| Game | Score Target | Lives | Special Settings |
|------|-------------|-------|------------------|
| Pong | 20.0 | No lives | `has_lives: False` |
| Breakout | 900 | 5 lives | `has_lives: True`, `episodic_life: True` |
| Pacman | 50000 | 3 lives | RNN support, `episode_life: True` |

**Sources:** [rl_games/configs/atari/ppo_pong_envpool.yaml:49-78](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:45-75]()

## Neural Network Architecture

### Convolutional Architecture

Atari environments use standardized CNN architectures for processing 84x84 grayscale observations:

```mermaid
graph TB
    subgraph "Input Processing"
        Input["84x84x1 Grayscale Input"]
        Permute["Optional Input Permutation"]
    end
    
    subgraph "Convolutional Layers"
        Conv1["Conv2D: 32 filters, 8x8, stride 4"]
        Conv2["Conv2D: 64 filters, 4x4, stride 2"] 
        Conv3["Conv2D: 64 filters, 3x3, stride 1"]
        Activation["ELU or ReLU Activation"]
    end
    
    subgraph "Feature Processing"
        Flatten["Flatten"]
        MLP["MLP: 512 units"]
        ValueHead["Value Head"]
        PolicyHead["Policy Head"]
    end
    
    Input --> Permute
    Permute --> Conv1
    Conv1 --> Activation
    Activation --> Conv2
    Conv2 --> Activation
    Activation --> Conv3
    Conv3 --> Activation
    Activation --> Flatten
    Flatten --> MLP
    MLP --> ValueHead
    MLP --> PolicyHead
```

The standard CNN configuration uses three convolutional layers with decreasing kernel sizes and increasing filter counts:

- **Layer 1:** 32 filters, 8×8 kernel, stride 4, padding 0
- **Layer 2:** 64 filters, 4×4 kernel, stride 2, padding 0  
- **Layer 3:** 64 filters, 3×3 kernel, stride 1, padding 0

**Sources:** [rl_games/configs/atari/ppo_pong.yaml:15-37](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:14-33]()

### Recurrent Network Support

For games requiring memory (like Pacman), RNN layers can be added:

```mermaid
graph TB
    subgraph "CNN Feature Extraction"
        CNNLayers["Standard CNN Layers"]
        MLPFeatures["MLP: 512 units"]
    end
    
    subgraph "Recurrent Processing"
        LSTMLayer["LSTM: 512 units"]
        LayerNorm["Layer Normalization"]
        SequenceLength["Sequence Length: 16"]
    end
    
    subgraph "Output Heads"
        ValueOutput["Value Head"]
        PolicyOutput["Policy Head"]
    end
    
    CNNLayers --> MLPFeatures
    MLPFeatures --> LSTMLayer
    LSTMLayer --> LayerNorm
    LayerNorm --> ValueOutput
    LayerNorm --> PolicyOutput
    
    SequenceLength --> LSTMLayer
```

**Sources:** [rl_games/configs/atari/ppo_pacman_torch_rnn.yaml:46-51]()

## Observation Preprocessing

### Reward Shaping

Atari environments typically use reward clipping or scaling to improve training stability:

| Configuration | Min Value | Max Value | Scale Value |
|---------------|-----------|-----------|-------------|
| Pong | -1 | 1 | - |
| Breakout | - | - | 1 |
| Pacman | - | - | 1 |

**Sources:** [rl_games/configs/atari/ppo_pong.yaml:52-54](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:48-51]()

### Input Normalization

Most Atari configurations use input normalization to stabilize training:

```yaml
normalize_input: True
normalize_value: True
normalize_advantage: True
```

**Sources:** [rl_games/configs/atari/ppo_pong.yaml:51-55]()

## Score Tracking and Monitoring

### Algorithm Observer Integration

The `DefaultAlgoObserver` provides specialized score tracking for Atari environments:

```mermaid
graph TB
    subgraph "Score Tracking System"
        EnvInfos["Environment Info Dictionary"]
        ScoreExtraction["Score Extraction Logic"]
        AverageMeter["torch_ext.AverageMeter"]
        TensorBoardLogging["TensorBoard Logging"]
    end
    
    subgraph "Lives Management"
        LivesKey["lives Key in Info"]
        EpisodeTermination["Episode vs Life Termination"]
        ScoreReset["Score Reset Logic"]
    end
    
    subgraph "Logging Metrics"
        MeanScores["scores/mean"]
        IterScores["scores/iter"] 
        TimeScores["scores/time"]
    end
    
    EnvInfos --> ScoreExtraction
    ScoreExtraction --> AverageMeter
    AverageMeter --> TensorBoardLogging
    
    LivesKey --> EpisodeTermination
    EpisodeTermination --> ScoreReset
    ScoreReset --> ScoreExtraction
    
    TensorBoardLogging --> MeanScores
    TensorBoardLogging --> IterScores
    TensorBoardLogging --> TimeScores
```

The observer handles both single-life games (Pong) and multi-life games (Breakout) by detecting the `lives` key in environment info dictionaries.

**Sources:** [rl_games/common/algo_observer.py:26-80]()

## Performance Considerations

### Vectorization Settings

Typical vectorization parameters for Atari training:

| Parameter | Pong | Breakout | Pacman |
|-----------|------|----------|--------|
| `num_actors` | 64 | 64 | 16 |
| `horizon_length` | 128 | 128 | 256 |
| `minibatch_size` | 2048 | 1024 | 1024 |
| `mini_epochs` | 4 | 2 | 4 |

**Sources:** [rl_games/configs/atari/ppo_pong_envpool.yaml:66-72](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:64-67]()

### Backend Selection Guidelines

- **EnvPool:** Best for CPU-based training with high throughput requirements
- **Cule:** Optimal for GPU-heavy setups with compatible hardware
- **Ray:** Default choice for standard single-machine training

The EnvPool backend typically provides 2-3x speedup over Ray for Atari environments while maintaining full compatibility with the standard Gym interface.

**Sources:** [rl_games/envs/envpool.py:14-28](), [rl_games/envs/cule.py:8-18]()

---

# Page: Continuous Control

# Continuous Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/common/experiment.py](rl_games/common/experiment.py)
- [rl_games/configs/brax/ppo_ant.yaml](rl_games/configs/brax/ppo_ant.yaml)
- [rl_games/configs/brax/ppo_ant_tcnn.yaml](rl_games/configs/brax/ppo_ant_tcnn.yaml)
- [rl_games/configs/brax/ppo_humanoid.yaml](rl_games/configs/brax/ppo_humanoid.yaml)
- [rl_games/configs/dm_control/cartpole.yaml](rl_games/configs/dm_control/cartpole.yaml)
- [rl_games/configs/dm_control/fish_swim.yaml](rl_games/configs/dm_control/fish_swim.yaml)
- [rl_games/configs/dm_control/humanoid_run.yaml](rl_games/configs/dm_control/humanoid_run.yaml)
- [rl_games/configs/dm_control/walker_run.yaml](rl_games/configs/dm_control/walker_run.yaml)
- [rl_games/configs/dm_control/walker_stand.yaml](rl_games/configs/dm_control/walker_stand.yaml)
- [rl_games/configs/dm_control/walker_walk.yaml](rl_games/configs/dm_control/walker_walk.yaml)
- [rl_games/envs/brax.py](rl_games/envs/brax.py)

</details>



This document covers the integration and configuration of continuous control environments in RL Games, where agents learn to produce continuous-valued actions rather than discrete selections. This includes physics simulation environments like MuJoCo tasks accessed through DM Control Suite, Brax environments, and other continuous action space domains.

For discrete action environments like Atari games, see [Atari Games](#6.1). For multi-agent continuous environments, see [Multi-Agent Environments](#6.3).

## Overview

Continuous control tasks require agents to output real-valued actions within specified bounds, typically using Gaussian (Normal) distributions parameterized by neural networks. RL Games supports continuous control through the `a2c_continuous` algorithm implementation with specialized network architectures and action distribution handling.

The framework integrates with two primary backends for continuous control:
- **EnvPool**: High-performance C++ implementation providing DM Control Suite tasks
- **Brax**: JAX-based GPU-accelerated physics simulation

```mermaid
graph TB
    subgraph "Continuous Control Pipeline"
        Config["YAML Configuration<br/>a2c_continuous algorithm"]
        Algorithm["A2CContinuous<br/>a2c_continuous.py"]
        Model["ContinuousA2CLogStd<br/>continuous_a2c_logstd model"]
        Network["ActorCritic Network<br/>continuous action space"]
    end
    
    subgraph "Environment Backends"
        EnvPool["EnvPool Backend<br/>DM Control Suite"]
        Brax["BraxEnv<br/>JAX Physics"]
    end
    
    subgraph "Action Distribution"
        Normal["Normal Distribution<br/>μ, σ parameters"]
        TanhNormal["TanhNormal Distribution<br/>bounded actions"]
    end
    
    Config --> Algorithm
    Algorithm --> Model
    Model --> Network
    Network --> Normal
    Network --> TanhNormal
    
    Algorithm --> EnvPool
    Algorithm --> Brax
    
    style Config fill:#f9f9f9
    style Algorithm fill:#e8f5e8
    style Model fill:#e1f5fe
    style Network fill:#f3e5f5
```

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:1-68](), [rl_games/configs/brax/ppo_humanoid.yaml:1-70](), [rl_games/envs/brax.py:1-62]()

## Environment Backend Integration

### EnvPool Integration

The EnvPool backend provides high-performance access to DM Control Suite environments through C++ acceleration. Environments are configured with the `envpool` environment name and specific task identifiers.

| Environment | Config Name | Task Complexity |
|-------------|-------------|-----------------|
| HumanoidRun-v1 | `HumanoidRun_envpool` | High-dimensional locomotion |
| FishSwim-v1 | `FishSwim_envpool` | Aquatic locomotion |
| CartpoleBalance-v1 | `CartpoleBalance_envpool` | Classic control |
| WalkerRun-v1 | `WalkerRun_envpool` | Bipedal locomotion |
| WalkerWalk-v1 | `WalkerWalk_envpool` | Bipedal locomotion |
| WalkerStand-v1 | `WalkerStand_envpool` | Balance control |

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:29-64](), [rl_games/configs/dm_control/fish_swim.yaml:29-63](), [rl_games/configs/dm_control/cartpole.yaml:29-63]()

### Brax Integration

The `BraxEnv` class provides GPU-accelerated physics simulation using JAX, with automatic tensor conversion between PyTorch and JAX backends.

```mermaid
graph LR
    subgraph "Brax Environment Flow"
        TorchAction["PyTorch Action Tensor"]
        JAXConvert["torch_to_jax()<br/>conversion"]
        BraxStep["brax.env.step()<br/>JAX physics simulation"]
        JAXObs["JAX Observation Tensor"]
        TorchConvert["jax_to_torch()<br/>conversion"]
        TorchObs["PyTorch Observation"]
    end
    
    TorchAction --> JAXConvert
    JAXConvert --> BraxStep
    BraxStep --> JAXObs
    JAXObs --> TorchConvert
    TorchConvert --> TorchObs
    
    style JAXConvert fill:#f9f9f9
    style TorchConvert fill:#f9f9f9
    style BraxStep fill:#e8f5e8
```

The `BraxEnv` class implements the `IVecEnv` interface and handles automatic space detection:

- **Observation Space**: Box space with bounds `[-inf, inf]` based on environment observation size
- **Action Space**: Box space with bounds `[-1, 1]` based on environment action size
- **Tensor Conversion**: Automatic JAX ↔ PyTorch conversion using DLPack protocol

**Sources:** [rl_games/envs/brax.py:19-62](), [rl_games/configs/brax/ppo_humanoid.yaml:37-70](), [rl_games/configs/brax/ppo_ant.yaml:37-71]()

## Network Architecture for Continuous Actions

### Actor-Critic Architecture

Continuous control uses the `actor_critic` network with specialized continuous action space configuration. The network produces parameters for action distributions rather than discrete action probabilities.

```mermaid
graph TB
    subgraph "Network Architecture"
        Input["Observation Input<br/>state vector"]
        MLP["Multi-Layer Perceptron<br/>shared or separate"]
        ActorHead["Actor Head<br/>μ (mean) output"]
        CriticHead["Critic Head<br/>value output"]
        SigmaParam["σ (std) parameter<br/>fixed or learnable"]
    end
    
    subgraph "Action Distribution"
        Normal["Normal(μ, σ)<br/>Gaussian distribution"]
        Sample["action = μ + σ * ε<br/>reparameterization"]
        Clip["clamp(action, -1, 1)<br/>action bounds"]
    end
    
    Input --> MLP
    MLP --> ActorHead
    MLP --> CriticHead
    ActorHead --> Normal
    SigmaParam --> Normal
    Normal --> Sample
    Sample --> Clip
    
    style MLP fill:#e8f5e8
    style Normal fill:#f3e5f5
    style Sample fill:#fff3e0
```

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:10-27](), [rl_games/configs/brax/ppo_humanoid.yaml:10-33]()

### Network Configuration Patterns

The continuous space configuration within the network definition specifies action distribution parameters:

| Parameter | Purpose | Common Values |
|-----------|---------|---------------|
| `mu_activation` | Mean output activation | `None` (linear) |
| `sigma_activation` | Std output activation | `None` (linear) |
| `fixed_sigma` | Whether σ is learnable | `True` (fixed std) |
| `sigma_init.val` | Initial std value | `0` (log std) |

**Architecture Sizes by Environment Complexity:**

| Environment Type | MLP Units | Rationale |
|------------------|-----------|-----------|
| Simple (CartPole) | `[256, 128, 64]` | Lower dimensional state |
| Medium (Walker) | `[256, 128, 64]` | Moderate complexity |
| Complex (Humanoid) | `[512, 256, 128]` | High-dimensional state |

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:12-26](), [rl_games/configs/dm_control/cartpole.yaml:12-26](), [rl_games/configs/brax/ppo_ant.yaml:12-34]()

## Training Configuration Patterns

### Common Hyperparameters

Continuous control environments share common training patterns optimized for policy gradient methods:

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `normalize_input` | `True` | Observation normalization |
| `normalize_value` | `True` | Value function normalization |
| `normalize_advantage` | `True` | Advantage normalization |
| `gamma` | `0.99` | Discount factor |
| `tau` | `0.95` | GAE lambda |
| `learning_rate` | `3e-4` | Adam learning rate |
| `lr_schedule` | `adaptive` | KL-based adaptation |
| `kl_threshold` | `0.008` | KL divergence limit |

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:32-45](), [rl_games/configs/brax/ppo_humanoid.yaml:40-50]()

### Environment-Specific Scaling

Different environment backends require different batch sizes and rollout lengths for optimal performance:

**EnvPool (DM Control) Configuration:**
- `num_actors`: 64 (moderate parallelism)
- `horizon_length`: 128 (longer rollouts)
- `minibatch_size`: 2048
- `mini_epochs`: 5

**Brax Configuration:**
- `num_actors`: 4096 (high parallelism)
- `horizon_length`: 8-16 (shorter rollouts)
- `minibatch_size`: 32768
- `mini_epochs`: 5

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:55-59](), [rl_games/configs/brax/ppo_humanoid.yaml:59-62]()

### Reward Shaping and Bounds Handling

Continuous control often requires careful reward engineering and action bound enforcement:

```mermaid
graph LR
    subgraph "Reward Processing"
        RawReward["Raw Environment Reward"]
        Scale["reward_shaper.scale_value"]
        Shift["reward_shaper.shift_value"]
        Log["log_val transformation"]
        FinalReward["Processed Reward"]
    end
    
    subgraph "Action Bounds"
        PolicyAction["Policy Output"]
        BoundLoss["bounds_loss_coef"]
        Regularization["L2 regularization"]
        ClampAction["Clamped Action"]
    end
    
    RawReward --> Scale
    Scale --> Shift
    Shift --> Log
    Log --> FinalReward
    
    PolicyAction --> BoundLoss
    BoundLoss --> Regularization
    PolicyAction --> ClampAction
    
    style Scale fill:#f9f9f9
    style BoundLoss fill:#f9f9f9
```

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:35-53](), [rl_games/configs/brax/ppo_humanoid.yaml:44-67]()

## Example Environment Configurations

### DM Control Suite via EnvPool

```yaml
# Humanoid locomotion task
env_name: envpool
env_config:
  env_name: HumanoidRun-v1
  flatten_obs: True
```

### Brax Physics Simulation

```yaml
# Ant locomotion with JAX acceleration  
env_name: brax
env_config:
  env_name: ant
```

The framework automatically detects action and observation space dimensions through the environment backends, eliminating manual space configuration.

**Sources:** [rl_games/configs/dm_control/humanoid_run.yaml:62-64](), [rl_games/configs/brax/ppo_ant.yaml:69-70](), [rl_games/envs/brax.py:25-36]()

---

# Page: Multi-Agent Environments

# Multi-Agent Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/common/experience.py](rl_games/common/experience.py)
- [rl_games/configs/smac/v1/3m_torch_sa.yaml](rl_games/configs/smac/v1/3m_torch_sa.yaml)
- [rl_games/configs/smac/v1/5m_vs_6m_sa.yaml](rl_games/configs/smac/v1/5m_vs_6m_sa.yaml)
- [rl_games/envs/smac_env.py](rl_games/envs/smac_env.py)

</details>



This document covers the multi-agent environment integration capabilities in RL Games, focusing primarily on the StarCraft Multi-Agent Challenge (SMAC) environment support. The framework provides wrappers and configurations for training agents in cooperative multi-agent scenarios with support for both distributed multi-agent and centralized single-agent training approaches.

For general environment management concepts, see [Environment Management](#3.2). For A2C algorithm details used in multi-agent training, see [A2C (Advantage Actor-Critic)](#4.1).

## SMAC Environment Integration

The primary multi-agent environment supported by RL Games is the StarCraft Multi-Agent Challenge (SMAC), implemented through the `SMACEnv` wrapper class. This wrapper provides a bridge between the SMAC environment API and the RL Games training framework.

## SMAC Environment Architecture

```mermaid
graph TB
    subgraph "SMAC Integration Layer"
        SMACEnv["SMACEnv<br/>Main Environment Wrapper"]
        MultiDiscreteWrapper["MultiDiscreteSmacWrapper<br/>Single Agent Interface"]
    end
    
    subgraph "StarCraft II Backend"
        StarCraft2Env["StarCraft2Env<br/>Base SMAC Environment"]
        SC2Map["StarCraft II Map<br/>3m, 5m_vs_6m, etc."]
    end
    
    subgraph "RL Games Training"
        A2CDiscrete["A2C Discrete Algorithm"]
        ExperienceBuffer["Experience Buffer<br/>Multi-Agent Data"]
        CentralValue["Central Value Function"]
    end
    
    subgraph "Configuration System"
        SMACConfigs["SMAC YAML Configs<br/>3m_torch_sa.yaml"]
        EnvConfigs["Environment Configurations"]
    end
    
    SMACEnv --> StarCraft2Env
    StarCraft2Env --> SC2Map
    MultiDiscreteWrapper --> SMACEnv
    
    A2CDiscrete --> SMACEnv
    A2CDiscrete --> MultiDiscreteWrapper
    A2CDiscrete --> ExperienceBuffer
    A2CDiscrete --> CentralValue
    
    SMACConfigs --> EnvConfigs
    EnvConfigs --> SMACEnv
    
    SMACEnv --> ExperienceBuffer
```

The `SMACEnv` class provides several key features for multi-agent training:

**Core Environment Features:**
- **Agent Management**: Handles multiple agents with individual observations and actions
- **Action Masking**: Supports dynamic action masking to prevent invalid actions
- **Central Value**: Optional centralized value function for improved training stability
- **Agent IDs**: Appends one-hot agent identifiers to observations when enabled

**Key Configuration Options:**
- `use_central_value`: Enables centralized value function training
- `apply_agent_ids`: Adds agent ID encoding to observations
- `random_invalid_step`: Handles invalid actions through random selection
- `reward_sparse`: Applies sparse reward structure for challenging scenarios

Sources: [rl_games/envs/smac_env.py:1-139]()

## Multi-Agent Training Modes

RL Games supports two primary approaches for multi-agent training with SMAC environments:

### Distributed Multi-Agent Mode

In this mode, each agent has its own policy network and learns independently while sharing experiences:

```mermaid
graph LR
    subgraph "Environment"
        Agent1["Agent 1<br/>Marine"]
        Agent2["Agent 2<br/>Marine"] 
        Agent3["Agent 3<br/>Marine"]
        SMACMap["SMAC Map<br/>3m Scenario"]
    end
    
    subgraph "Neural Networks"
        ActorCritic1["Actor-Critic 1<br/>Agent 1 Policy"]
        ActorCritic2["Actor-Critic 2<br/>Agent 2 Policy"]
        ActorCritic3["Actor-Critic 3<br/>Agent 3 Policy"]
        CentralValueNet["Central Value Network<br/>Global State Processing"]
    end
    
    subgraph "Training Data"
        SharedBuffer["Shared Experience Buffer<br/>Multi-Agent Trajectories"]
    end
    
    Agent1 --> ActorCritic1
    Agent2 --> ActorCritic2
    Agent3 --> ActorCritic3
    
    SMACMap --> Agent1
    SMACMap --> Agent2 
    SMACMap --> Agent3
    SMACMap --> CentralValueNet
    
    ActorCritic1 --> SharedBuffer
    ActorCritic2 --> SharedBuffer
    ActorCritic3 --> SharedBuffer
    CentralValueNet --> SharedBuffer
```

### Single-Agent Centralized Mode

The `MultiDiscreteSmacWrapper` provides a single-agent interface where one policy controls all agents:

```mermaid
graph LR
    subgraph "Wrapper Layer"
        MultiWrapper["MultiDiscreteSmacWrapper<br/>Single Agent Interface"]
        ActionFlattening["Action Space Flattening<br/>Multi-Discrete to Flat"]
    end
    
    subgraph "Environment Core"
        SMACEnv["SMACEnv<br/>Multi-Agent Environment"]
        GlobalState["Global State<br/>Centralized Observation"]
    end
    
    subgraph "Training System"
        SinglePolicy["Single A2C Policy<br/>Controls All Agents"]
        MultiDiscreteActions["Multi-Discrete Actions<br/>Per-Agent Decisions"]
    end
    
    SinglePolicy --> MultiWrapper
    MultiWrapper --> ActionFlattening
    ActionFlattening --> SMACEnv
    SMACEnv --> GlobalState
    GlobalState --> SinglePolicy
    
    SMACEnv --> MultiDiscreteActions
    MultiDiscreteActions --> MultiWrapper
```

Sources: [rl_games/envs/smac_env.py:108-139]()

## Observation and State Processing

The SMAC environment wrapper provides sophisticated observation processing for multi-agent scenarios:

### Observation Preprocessing

The `_preproc_state_obs` method handles observation augmentation and state management:

| Processing Step | Purpose | Implementation |
|----------------|---------|----------------|
| Agent ID Encoding | Adds one-hot agent identifiers | `apply_agent_ids` parameter |
| State Centralization | Provides global state for value function | `use_central_value` parameter |
| Observation Stacking | Maintains observation history | Frame stacking support |

### Action Masking Implementation

```mermaid
graph TD
    subgraph "Action Processing Pipeline"
        RawActions["Raw Agent Actions<br/>From Policy Network"]
        ActionMask["get_action_mask()<br/>Valid Action Detection"]
        ActionValidation["Action Validation<br/>Invalid Action Handling"]
        FinalActions["Final Environment Actions<br/>Validated Actions"]
    end
    
    subgraph "Invalid Action Handling"
        RandomSelection["Random Valid Action<br/>Fallback Selection"]
        PenaltyReward["Optional Penalty<br/>Invalid Action Cost"]
    end
    
    RawActions --> ActionValidation
    ActionMask --> ActionValidation
    ActionValidation --> RandomSelection
    ActionValidation --> FinalActions
    RandomSelection --> FinalActions
    RandomSelection --> PenaltyReward
```

The action masking system prevents agents from selecting invalid actions by:
1. Querying available actions via `get_action_mask()`
2. Checking if selected actions are valid
3. Replacing invalid actions with random valid alternatives
4. Optionally applying penalty rewards for invalid selections

Sources: [rl_games/envs/smac_env.py:61-103]()

## Experience Buffer for Multi-Agent Training

The `ExperienceBuffer` class supports multi-agent scenarios through specialized data structures and processing:

### Multi-Agent Data Handling

```mermaid
graph TB
    subgraph "Experience Buffer Structure"
        BaseBuffer["ExperienceBuffer<br/>Multi-Agent Support"]
        AgentDimension["Agent Dimension<br/>num_agents parameter"]
        BatchDimension["Batch Dimension<br/>num_actors parameter"]
    end
    
    subgraph "Data Storage Tensors"
        Observations["observations<br/>(horizon, agents*actors, obs_shape)"]
        Actions["actions<br/>(horizon, agents*actors, action_shape)"]
        Rewards["rewards<br/>(horizon, agents*actors, 1)"]
        Values["values<br/>(horizon, agents*actors, 1)"]
        States["states<br/>(horizon, actors, state_shape)"]
    end
    
    subgraph "Multi-Agent Features"
        ActionMasks["action_masks<br/>Dynamic Action Masking"]
        CentralValue["Central Value Support<br/>Global State Processing"]
        AgentMapping["Agent-Actor Mapping<br/>Vectorized Environments"]
    end
    
    BaseBuffer --> AgentDimension
    BaseBuffer --> BatchDimension
    
    AgentDimension --> Observations
    AgentDimension --> Actions
    AgentDimension --> Rewards
    AgentDimension --> Values
    BatchDimension --> States
    
    BaseBuffer --> ActionMasks
    BaseBuffer --> CentralValue
    BaseBuffer --> AgentMapping
```

The experience buffer handles multi-agent data through:
- **Agent Multiplier**: `batch_size = num_actors * num_agents` for proper tensor sizing
- **Action Mask Storage**: `use_action_masks` parameter enables action mask tensor allocation
- **Central Value Integration**: Separate state storage for centralized value functions
- **Flexible Action Spaces**: Support for discrete, multi-discrete, and continuous action spaces

Sources: [rl_games/common/experience.py:285-418]()

## Configuration Examples

### Basic SMAC Configuration

The framework provides YAML configuration templates for common SMAC scenarios:

**3 Marines (3m) Configuration:**
```yaml
params:
  algo:
    name: a2c_discrete
  model:
    name: multi_discrete_a2c
  config:
    env_name: smac
    use_action_masks: true
    env_config:
      name: 3m
      central_value: true
      as_single_agent: true
```

**Key Configuration Parameters:**

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `use_action_masks` | Enable dynamic action masking | `false` |
| `central_value` | Use centralized value function | `false` |
| `as_single_agent` | Single-agent wrapper mode | `false` |
| `apply_agent_ids` | Add agent ID to observations | `true` |
| `random_invalid_step` | Handle invalid actions randomly | `false` |

### Advanced Multi-Agent Configuration

For more complex scenarios like asymmetric team battles:

```yaml
params:
  config:
    name: 5m_vs_6m_sa
    use_action_masks: true
    seq_length: 8  # RNN sequence length
    env_config:
      name: 5m_vs_6m
      central_value: true
      reward_only_positive: true
      obs_last_action: false
      apply_agent_ids: false
      as_single_agent: true
```

This configuration enables:
- **RNN Support**: Sequential processing with `seq_length`
- **Reward Shaping**: Positive-only rewards for sparse environments
- **Action History**: Optional last-action observation inclusion
- **Agent ID Control**: Flexible agent identification handling

Sources: [rl_games/configs/smac/v1/3m_torch_sa.yaml:1-54](), [rl_games/configs/smac/v1/5m_vs_6m_sa.yaml:1-61]()

## Integration with Training Algorithms

Multi-agent environments integrate seamlessly with RL Games algorithms through standardized interfaces:

### A2C Multi-Discrete Integration

The `multi_discrete_a2c` model type specifically supports multi-agent scenarios:
- **Action Space Handling**: Processes multi-discrete action spaces for multiple agents
- **Value Function**: Supports both individual and centralized value functions  
- **Gradient Computation**: Handles multi-agent policy gradients efficiently
- **Entropy Regularization**: Applies entropy bonuses across agent action distributions

### Training Loop Integration

The multi-agent training loop maintains compatibility with single-agent algorithms while providing specialized multi-agent data handling:
1. **Environment Steps**: Collects observations from all agents simultaneously
2. **Policy Inference**: Generates actions for all agents in parallel
3. **Experience Storage**: Stores multi-agent trajectories in structured buffers
4. **Gradient Updates**: Updates shared or individual policy networks based on configuration

Sources: [rl_games/envs/smac_env.py:1-139](), [rl_games/common/experience.py:285-418]()

---

# Page: Procedural Environments

# Procedural Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/configs/procgen/ppo_coinrun.yaml](rl_games/configs/procgen/ppo_coinrun.yaml)

</details>



This document covers RL Games' support for procedurally generated environments, focusing on the integration with OpenAI's Procgen benchmark suite. Procedural environments provide automatically generated levels with varying layouts, obstacles, and objectives to test agent generalization capabilities.

For information about other environment types, see [Atari Games](#6.1), [Continuous Control](#6.2), and [Multi-Agent Environments](#6.3). For general environment management concepts, see [Environment Management](#3.2).

## Procgen Integration

RL Games integrates with OpenAI's Procgen through the OpenAI Gym interface, treating Procgen games as standard Gym environments with additional procedural generation parameters. The framework supports all 16 Procgen games including CoinRun, StarPilot, CaveFlyer, and others.

```mermaid
graph TB
    subgraph "RL Games Environment System"
        EnvConfig["env_config"]
        VecEnv["Vectorized Environment"]
        Player["Player Interface"]
    end
    
    subgraph "Procgen Integration"
        ProcgenEnv["procgen:procgen-coinrun-v0"]
        ProcgenParams["Procgen Parameters"]
        LevelGeneration["Level Generation"]
    end
    
    subgraph "Training Pipeline"
        ObservationStacking["Frame Stacking"]
        RewardShaping["Reward Shaping"] 
        A2CAgent["A2C Discrete Agent"]
    end
    
    EnvConfig --> ProcgenEnv
    EnvConfig --> ProcgenParams
    ProcgenParams --> LevelGeneration
    ProcgenEnv --> VecEnv
    VecEnv --> Player
    Player --> ObservationStacking
    ObservationStacking --> A2CAgent
    RewardShaping --> A2CAgent
```

**Sources:** [rl_games/configs/procgen/ppo_coinrun.yaml:56-63]()

## Configuration Parameters

Procgen environments are configured through the `env_config` section with several key parameters that control procedural generation:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `name` | Gym environment identifier | `"procgen:procgen-coinrun-v0"` |
| `procgen` | Enable Procgen-specific features | `True` |
| `frames` | Number of stacked observation frames | `4` |
| `num_levels` | Number of unique levels for training | `1000` |
| `start_level` | Starting seed for level generation | `323` |
| `limit_steps` | Enable episode step limits | `True` |
| `distribution_mode` | Difficulty distribution | `'easy'` |

```mermaid
graph LR
    subgraph "Procgen Configuration Flow"
        YAMLConfig["YAML Configuration"]
        EnvFactory["Environment Factory"]
        ProcgenWrapper["Procgen Wrapper"]
        LevelSampler["Level Sampler"]
    end
    
    subgraph "Level Generation Parameters"
        NumLevels["num_levels: 1000"]
        StartLevel["start_level: 323"]
        DistMode["distribution_mode: easy"]
    end
    
    YAMLConfig --> EnvFactory
    EnvFactory --> ProcgenWrapper
    NumLevels --> LevelSampler
    StartLevel --> LevelSampler
    DistMode --> LevelSampler
    ProcgenWrapper --> LevelSampler
```

**Sources:** [rl_games/configs/procgen/ppo_coinrun.yaml:56-63]()

## Network Architecture for Procedural Environments

Procgen environments typically use ResNet-based convolutional architectures to handle the diverse visual patterns in procedurally generated levels. The configuration includes both convolutional layers for spatial feature extraction and recurrent layers for temporal dependencies.

### CNN Architecture

The convolutional network uses progressively deeper feature maps to capture hierarchical visual patterns:

```mermaid
graph LR
    subgraph "ResNet Actor-Critic Architecture"
        Input["64x64x3 RGB Input"]
        Conv1["16 filters"]
        Conv2["32 filters"] 
        Conv3["32 filters"]
        MLP["512 units MLP"]
        LSTM["256 units LSTM"]
    end
    
    subgraph "Output Heads"
        PolicyHead["Policy Head"]
        ValueHead["Value Head"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> MLP
    MLP --> LSTM
    LSTM --> PolicyHead
    LSTM --> ValueHead
```

### Network Configuration Details

- **Convolution depths**: `[16, 32, 32]` with ELU activation
- **MLP units**: `[512]` with ELU activation  
- **RNN**: LSTM with 256 units and 1 layer for temporal modeling
- **Sequence length**: 4 frames for observation stacking

**Sources:** [rl_games/configs/procgen/ppo_coinrun.yaml:8-29](), [rl_games/configs/procgen/ppo_coinrun.yaml:54]()

## Training Configuration

Procgen environments require specific training parameters optimized for generalization across procedurally generated levels:

### Hyperparameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `learning_rate` | `1e-4` | Stable learning across diverse levels |
| `gamma` | `0.999` | Long-term planning for complex levels |
| `entropy_coef` | `0.001` | Exploration in novel level layouts |
| `horizon_length` | `256` | Balance between efficiency and diversity |
| `num_actors` | `16` | Parallel experience collection |
| `minibatch_size` | `1024` | Sufficient batch diversity |

### Reward Shaping

The configuration includes reward shaping with `max_val: 10` to normalize rewards across different Procgen games that may have varying reward scales.

**Sources:** [rl_games/configs/procgen/ppo_coinrun.yaml:30-63]()

## Training Characteristics

Procedural environments present unique challenges that influence the training setup:

```mermaid
graph TB
    subgraph "Generalization Challenges"
        LevelDiversity["1000 Training Levels"]
        VisualVariation["Visual Pattern Diversity"]
        LayoutVariation["Level Layout Variation"]
    end
    
    subgraph "Training Adaptations"
        FrameStacking["4-Frame Stacking"]
        RecurrentMemory["LSTM Memory"]
        RewardNormalization["Reward Shaping"]
        GradientClipping["Gradient Clipping: 0.5"]
    end
    
    subgraph "Evaluation Strategy"
        TestLevels["Unseen Test Levels"]
        GeneralizationMetrics["Generalization Performance"]
    end
    
    LevelDiversity --> FrameStacking
    VisualVariation --> RecurrentMemory
    LayoutVariation --> RewardNormalization
    
    FrameStacking --> TestLevels
    RecurrentMemory --> GeneralizationMetrics
    RewardNormalization --> GeneralizationMetrics
    GradientClipping --> GeneralizationMetrics
```

The framework addresses generalization by:
- Using a large number of training levels (`num_levels: 1000`)
- Employing temporal modeling through LSTM networks
- Applying gradient clipping (`grad_norm: 0.5`) for training stability
- Utilizing frame stacking for temporal context

**Sources:** [rl_games/configs/procgen/ppo_coinrun.yaml:40](), [rl_games/configs/procgen/ppo_coinrun.yaml:54](), [rl_games/configs/procgen/ppo_coinrun.yaml:60]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/configs/atari/ppo_gopher.yaml](rl_games/configs/atari/ppo_gopher.yaml)
- [rl_games/configs/atari/ppo_pacman_torch.yaml](rl_games/configs/atari/ppo_pacman_torch.yaml)
- [rl_games/configs/atari/ppo_space_invaders_resnet.yaml](rl_games/configs/atari/ppo_space_invaders_resnet.yaml)
- [rl_games/configs/ppo_lunar.yaml](rl_games/configs/ppo_lunar.yaml)
- [rl_games/configs/ppo_walker.yaml](rl_games/configs/ppo_walker.yaml)
- [rl_games/configs/ppo_walker_hardcore.yaml](rl_games/configs/ppo_walker_hardcore.yaml)
- [rl_games/configs/test/test_rnn.yaml](rl_games/configs/test/test_rnn.yaml)
- [rl_games/configs/test/test_rnn_multidiscrete.yaml](rl_games/configs/test/test_rnn_multidiscrete.yaml)

</details>



The Configuration System in RL Games provides a comprehensive YAML-based approach to defining training experiments, network architectures, and environment settings. This system serves as the primary interface for configuring all aspects of reinforcement learning training, from algorithm selection to hyperparameter tuning.

This page covers the structure and usage of YAML configuration files. For information about specific training orchestration, see [Training Orchestration](#3.1). For details about neural network implementations referenced in configurations, see [Neural Networks and Models](#5).

## Configuration File Structure

RL Games uses a hierarchical YAML configuration format with four main sections under the top-level `params` key:

```mermaid
graph TB
    YAML["Configuration YAML"]
    Params["params"]
    
    Algo["algo<br/>Algorithm Selection"]
    Model["model<br/>Model Type"]
    Network["network<br/>Architecture Definition"]
    Config["config<br/>Training Parameters"]
    LoadPath["load_checkpoint<br/>load_path<br/>Model Loading"]
    
    YAML --> Params
    Params --> Algo
    Params --> Model  
    Params --> Network
    Params --> Config
    Params --> LoadPath
    
    AlgoName["name: a2c_continuous<br/>name: a2c_discrete"]
    ModelName["name: continuous_a2c_logstd<br/>name: discrete_a2c<br/>name: multi_discrete_a2c"]
    
    NetworkName["name: actor_critic<br/>name: resnet_actor_critic"]
    NetworkSpace["space: continuous/discrete<br/>multi_discrete"]
    NetworkMLP["mlp: layer configuration"]
    NetworkCNN["cnn: convolutional layers"]
    NetworkRNN["rnn: recurrent layers"]
    
    ConfigEnv["env_name, env_config"]
    ConfigHyper["learning_rate, gamma, tau"]
    ConfigTrain["num_actors, horizon_length"]
    ConfigPlayer["player: inference settings"]
    
    Algo --> AlgoName
    Model --> ModelName
    Network --> NetworkName
    Network --> NetworkSpace
    Network --> NetworkMLP
    Network --> NetworkCNN
    Network --> NetworkRNN
    Config --> ConfigEnv
    Config --> ConfigHyper
    Config --> ConfigTrain
    Config --> ConfigPlayer
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:1-66](), [rl_games/configs/test/test_rnn.yaml:1-67](), [rl_games/configs/ppo_walker.yaml:1-67]()

## Algorithm and Model Selection

The `algo` and `model` sections work together to specify which algorithm implementation and model architecture to use:

| Algorithm Name | Model Name | Action Space | Description |
|---|---|---|---|
| `a2c_continuous` | `continuous_a2c_logstd` | Continuous | A2C for continuous control tasks |
| `a2c_discrete` | `discrete_a2c` | Discrete | A2C for discrete action spaces |
| `a2c_discrete` | `multi_discrete_a2c` | Multi-discrete | A2C for multiple discrete action spaces |

```mermaid
graph LR
    AlgoConfig["algo:<br/>name: a2c_continuous"]
    ModelConfig["model:<br/>name: continuous_a2c_logstd"]
    
    A2CContinuous["a2c_continuous.py<br/>A2CContinuousAlgo"]
    ModelBuilder["model_builder.py<br/>ModelBuilder"]
    ContinuousModel["models.py<br/>ModelA2CContinuousLogStd"]
    
    AlgoConfig --> A2CContinuous
    ModelConfig --> ModelBuilder
    ModelBuilder --> ContinuousModel
    A2CContinuous --> ContinuousModel
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:2-7](), [rl_games/configs/test/test_rnn.yaml:2-7](), [rl_games/configs/ppo_walker.yaml:3-8]()

## Network Architecture Configuration

The `network` section defines the neural network architecture through several subsections:

### Basic Network Structure

```yaml
network:
  name: actor_critic
  separate: true  # Separate networks for actor and critic
  space:
    continuous:   # Action space configuration
      mu_activation: None
      sigma_activation: None
```

### MLP Configuration

The `mlp` subsection configures fully-connected layers:

| Parameter | Description | Example Values |
|---|---|---|
| `units` | Layer sizes | `[256, 128, 64]` |
| `activation` | Activation function | `relu`, `elu`, `tanh` |
| `initializer` | Weight initialization | `default`, `glorot_normal_initializer` |
| `regularizer` | Regularization method | `None`, `l2_regularizer` |
| `d2rl` | D2RL architecture | `true`, `false` |

### CNN Configuration

For image-based environments, the `cnn` subsection defines convolutional layers:

```yaml
cnn:
  type: conv2d
  activation: relu
  convs:
    - filters: 32
      kernel_size: 8
      strides: 4
      padding: 0
    - filters: 64
      kernel_size: 4
      strides: 2
      padding: 0
```

### RNN Configuration

For sequential processing, the `rnn` subsection enables recurrent layers:

```yaml
rnn:
  name: lstm
  units: 64
  layers: 1
  before_mlp: false
  layer_norm: false
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:8-27](), [rl_games/configs/test/test_rnn.yaml:8-27](), [rl_games/configs/atari/ppo_pacman_torch.yaml:10-46]()

## Training Configuration Parameters

The `config` section contains training hyperparameters and environment settings:

### Core Training Parameters

```mermaid
graph TB
    ConfigSection["config"]
    
    Environment["Environment<br/>env_name<br/>env_config"]
    Hyperparams["Hyperparameters<br/>learning_rate<br/>gamma, tau<br/>entropy_coef"]
    Training["Training Loop<br/>num_actors<br/>horizon_length<br/>minibatch_size<br/>mini_epochs"]
    Optimization["Optimization<br/>grad_norm<br/>lr_schedule<br/>weight_decay"]
    Normalization["Normalization<br/>normalize_advantage<br/>normalize_input<br/>normalize_value"]
    Clipping["Clipping<br/>e_clip<br/>clip_value<br/>truncate_grads"]
    Rewards["Reward Shaping<br/>reward_shaper<br/>scale_value<br/>min_val, max_val"]
    
    ConfigSection --> Environment
    ConfigSection --> Hyperparams
    ConfigSection --> Training
    ConfigSection --> Optimization
    ConfigSection --> Normalization
    ConfigSection --> Clipping
    ConfigSection --> Rewards
```

### Key Training Parameters

| Category | Parameters | Description |
|---|---|---|
| **Learning** | `learning_rate`, `lr_schedule` | Learning rate and scheduling |
| **Discount** | `gamma`, `tau` | Discount factor and GAE lambda |
| **Parallelization** | `num_actors`, `horizon_length` | Number of parallel actors and rollout length |
| **Batching** | `minibatch_size`, `mini_epochs` | Batch size and training epochs per update |
| **Regularization** | `entropy_coef`, `grad_norm` | Entropy regularization and gradient clipping |
| **Clipping** | `e_clip`, `clip_value` | PPO clipping parameters |

### Environment Configuration

```yaml
config:
  env_name: BipedalWalker-v3
  env_config:
    skip: 4
    name: 'MsPacmanNoFrameskip-v4'
    episode_life: true
```

### Player Configuration

The `player` subsection configures inference and evaluation:

```yaml
player:
  render: true
  games_num: 200
  deterministic: true
  render_sleep: 0.05
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:30-66](), [rl_games/configs/atari/ppo_pacman_torch.yaml:47-84]()

## Advanced Configuration Features

### Reward Shaping

The reward shaper modifies environment rewards during training:

```yaml
reward_shaper:
  scale_value: 0.1
  min_val: -1
  max_val: 1
```

### Central Value Networks

For multi-agent environments, a separate central value configuration can be specified:

```yaml
central_value_config:
  minibatch_size: 512
  mini_epochs: 4
  learning_rate: 5e-4
  network:
    name: actor_critic
    central_value: true
    mlp:
      units: [64, 64]
    rnn1:
      name: lstm
      units: 64
      layers: 1
```

### Checkpoint Loading

Models can be loaded from checkpoints:

```yaml
load_checkpoint: true
load_path: './nn/walker_hc.pth'
```

Sources: [rl_games/configs/test/test_rnn_multidiscrete.yaml:69-92](), [rl_games/configs/ppo_walker_hardcore.yaml:27-28]()

## Configuration to Code Entity Mapping

The configuration system maps directly to code entities in the RL Games framework:

```mermaid
graph TB
    YAMLConfig["YAML Configuration"]
    
    AlgoSection["algo.name"]
    ModelSection["model.name"] 
    NetworkSection["network"]
    ConfigSection["config"]
    
    AlgoFactory["algos_torch.py<br/>Algorithm Factory"]
    ModelBuilder["model_builder.py<br/>ModelBuilder.load()"]
    NetworkBuilder["network_builder.py<br/>NetworkBuilder"]
    Runner["torch_runner.py<br/>Runner.load_config()"]
    
    A2CAlgo["a2c_continuous.py<br/>A2CContinuous"]
    ModelClass["models.py<br/>ModelA2CContinuousLogStd"]
    ActorCritic["network_builder.py<br/>ActorCriticBuilder"]
    
    YAMLConfig --> AlgoSection
    YAMLConfig --> ModelSection
    YAMLConfig --> NetworkSection
    YAMLConfig --> ConfigSection
    
    AlgoSection --> AlgoFactory
    ModelSection --> ModelBuilder
    NetworkSection --> NetworkBuilder
    ConfigSection --> Runner
    
    AlgoFactory --> A2CAlgo
    ModelBuilder --> ModelClass
    NetworkBuilder --> ActorCritic
    
    A2CAlgo --> ModelClass
    ModelClass --> ActorCritic
```

The configuration loading process follows this flow:

1. `Runner.load_config()` parses the YAML file
2. Algorithm factory instantiates the specified algorithm class
3. `ModelBuilder.load()` creates the model based on `model.name`
4. `NetworkBuilder` constructs networks from `network` configuration
5. Training parameters from `config` are passed to the algorithm

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:1-66](), [rl_games/configs/test/test_rnn.yaml:1-67]()

---

# Page: Basic Configuration

# Basic Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/configs/atari/ppo_gopher.yaml](rl_games/configs/atari/ppo_gopher.yaml)
- [rl_games/configs/atari/ppo_pacman_torch.yaml](rl_games/configs/atari/ppo_pacman_torch.yaml)
- [rl_games/configs/atari/ppo_space_invaders_resnet.yaml](rl_games/configs/atari/ppo_space_invaders_resnet.yaml)
- [rl_games/configs/ppo_walker.yaml](rl_games/configs/ppo_walker.yaml)
- [rl_games/configs/ppo_walker_hardcore.yaml](rl_games/configs/ppo_walker_hardcore.yaml)
- [rl_games/configs/test/test_rnn_multidiscrete.yaml](rl_games/configs/test/test_rnn_multidiscrete.yaml)

</details>



This document covers the fundamental configuration system used in RL Games for specifying training experiments. It explains the YAML configuration file structure, core parameters, and how configuration values map to algorithm and network components. For advanced configuration features like RNN integration and reward shaping, see [Advanced Configuration](#7.2).

## Configuration File Structure

RL Games uses YAML configuration files to define all aspects of training experiments. These files follow a standardized hierarchical structure that maps directly to code components in the framework.

### YAML Configuration Hierarchy

```mermaid
graph TB
    YAML["YAML Configuration File"]
    
    subgraph "params"
        ALGO["algo:<br/>Algorithm Selection"]
        MODEL["model:<br/>Model Architecture"]
        NETWORK["network:<br/>Network Configuration"]
        CONFIG["config:<br/>Training Parameters"]
        LOAD["load_checkpoint:<br/>Checkpoint Loading"]
    end
    
    subgraph "Algorithm Mapping"
        A2C_CONT["a2c_continuous"]
        A2C_DISC["a2c_discrete"] 
        SAC["sac_agent"]
    end
    
    subgraph "Model Mapping"
        CONT_MODEL["continuous_a2c_logstd"]
        DISC_MODEL["discrete_a2c"]
        MULTI_MODEL["multi_discrete_a2c"]
    end
    
    subgraph "Network Components"
        ACTOR_CRITIC["actor_critic"]
        RESNET["resnet_actor_critic"]
        MLP["mlp"]
        CNN["cnn"]
        RNN["rnn"]
    end
    
    YAML --> ALGO
    YAML --> MODEL  
    YAML --> NETWORK
    YAML --> CONFIG
    YAML --> LOAD
    
    ALGO --> A2C_CONT
    ALGO --> A2C_DISC
    ALGO --> SAC
    
    MODEL --> CONT_MODEL
    MODEL --> DISC_MODEL
    MODEL --> MULTI_MODEL
    
    NETWORK --> ACTOR_CRITIC
    NETWORK --> RESNET
    NETWORK --> MLP
    NETWORK --> CNN
    NETWORK --> RNN
```

Sources: [rl_games/configs/ppo_walker.yaml:1-67](), [rl_games/configs/atari/ppo_pacman_torch.yaml:1-84](), [rl_games/configs/test/test_rnn_multidiscrete.yaml:1-92]()

## Algorithm Configuration

The `algo` section specifies which reinforcement learning algorithm to use. This directly maps to algorithm implementations in the codebase.

| Parameter | Description | Valid Values | Example |
|-----------|-------------|--------------|---------|
| `name` | Algorithm implementation | `a2c_continuous`, `a2c_discrete`, `sac_agent` | `a2c_continuous` |

### Algorithm Types

- **`a2c_continuous`**: For continuous action spaces (e.g., robotic control)
- **`a2c_discrete`**: For discrete action spaces (e.g., Atari games)  
- **`sac_agent`**: Soft Actor-Critic for continuous control

Sources: [rl_games/configs/ppo_walker.yaml:3-4](), [rl_games/configs/atari/ppo_pacman_torch.yaml:2-3]()

## Model Configuration

The `model` section defines the model architecture type that corresponds to the chosen algorithm.

| Parameter | Description | Compatible Algorithms | Example |
|-----------|-------------|----------------------|---------|
| `name` | Model architecture | See mapping below | `continuous_a2c_logstd` |

### Algorithm-Model Mapping

```mermaid
graph LR
    subgraph "Algorithm Types"
        A2C_CONT["a2c_continuous"]
        A2C_DISC["a2c_discrete"]
        SAC_ALGO["sac_agent"]
    end
    
    subgraph "Model Architectures"
        CONT_LOGSTD["continuous_a2c_logstd"]
        CONT_A2C["continuous_a2c"]
        DISC_A2C["discrete_a2c"]
        MULTI_DISC["multi_discrete_a2c"]
        SAC_MODEL["sac"]
    end
    
    A2C_CONT --> CONT_LOGSTD
    A2C_CONT --> CONT_A2C
    A2C_DISC --> DISC_A2C
    A2C_DISC --> MULTI_DISC
    SAC_ALGO --> SAC_MODEL
```

Sources: [rl_games/configs/ppo_walker.yaml:6-7](), [rl_games/configs/atari/ppo_pacman_torch.yaml:5-6](), [rl_games/configs/test/test_rnn_multidiscrete.yaml:6-7]()

## Network Configuration

The `network` section defines the neural network architecture and is the most complex part of the configuration.

### Core Network Parameters

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `name` | Network architecture type | - | `actor_critic` |
| `separate` | Use separate networks for actor/critic | `False` | `True` |
| `space` | Action space configuration | - | See below |

### Action Space Configuration

The `space` parameter defines the action space type and associated parameters:

#### Continuous Space
```yaml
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
```

#### Discrete Space
```yaml
space:
  discrete:
```

#### Multi-Discrete Space
```yaml
space:
  multi_discrete:
```

Sources: [rl_games/configs/ppo_walker.yaml:9-21](), [rl_games/configs/atari/ppo_pacman_torch.yaml:10-15](), [rl_games/configs/test/test_rnn_multidiscrete.yaml:9-15]()

### Network Layer Configuration

#### MLP (Multi-Layer Perceptron)
```yaml
mlp:
  units: [256, 128, 64]
  activation: elu
  d2rl: False
  initializer:
    name: default
    scale: 2
```

| Parameter | Description | Common Values |
|-----------|-------------|---------------|
| `units` | Layer sizes | `[256, 128, 64]`, `[512]` |
| `activation` | Activation function | `relu`, `elu`, `tanh` |
| `d2rl` | Use D2RL architecture | `False`, `True` |

#### CNN (Convolutional Neural Network)
```yaml
cnn:
  type: conv2d
  activation: relu
  initializer:
    name: glorot_normal_initializer
    gain: 1.4142
  convs:
    - filters: 32
      kernel_size: 8
      strides: 4
      padding: 0
    - filters: 64
      kernel_size: 4
      strides: 2
      padding: 0
```

#### RNN (Recurrent Neural Network)
```yaml
rnn:
  name: lstm
  units: 64
  layers: 1
  before_mlp: False
  layer_norm: False
```

Sources: [rl_games/configs/ppo_walker.yaml:22-28](), [rl_games/configs/atari/ppo_pacman_torch.yaml:16-45](), [rl_games/configs/test/test_rnn_multidiscrete.yaml:23-28]()

## Training Configuration

The `config` section contains training hyperparameters and environment settings.

### Core Training Parameters

| Parameter | Description | Typical Range | Example |
|-----------|-------------|---------------|---------|
| `learning_rate` | Initial learning rate | `1e-5` to `1e-3` | `3e-4` |
| `gamma` | Discount factor | `0.9` to `0.999` | `0.99` |
| `tau` | GAE lambda parameter | `0.9` to `0.99` | `0.95` |
| `e_clip` | PPO clipping parameter | `0.1` to `0.3` | `0.2` |
| `entropy_coef` | Entropy regularization | `0.0` to `0.1` | `0.01` |

### Training Loop Parameters

| Parameter | Description | Typical Values | Example |
|-----------|-------------|----------------|---------|
| `num_actors` | Number of parallel environments | `8`, `16`, `32` | `16` |
| `horizon_length` | Steps per rollout | `128` to `4096` | `256` |
| `minibatch_size` | Training batch size | `512` to `8192` | `1024` |
| `mini_epochs` | Optimization epochs per update | `3` to `10` | `4` |
| `max_epochs` | Maximum training epochs | `1000` to `100000` | `10000` |

### Normalization and Regularization

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `normalize_advantage` | Normalize advantage estimates | `True` | Recommended |
| `normalize_input` | Normalize observations | `False` | Environment dependent |
| `normalize_value` | Normalize value targets | `False` | Optional |
| `grad_norm` | Gradient clipping threshold | `0.5` to `10.0` | Prevents exploding gradients |
| `weight_decay` | L2 regularization | `0.0` | Optional |

Sources: [rl_games/configs/ppo_walker.yaml:29-66](), [rl_games/configs/atari/ppo_pacman_torch.yaml:47-83]()

## Environment Configuration

### Basic Environment Settings

| Parameter | Description | Example |
|-----------|-------------|---------|
| `env_name` | Environment identifier | `BipedalWalker-v3`, `atari_gym` |
| `name` | Experiment name | `walker`, `pacman_ff` |
| `score_to_win` | Target score | `300`, `50000` |

### Environment-Specific Configuration

```yaml
env_config:
  skip: 4
  name: 'MsPacmanNoFrameskip-v4'
  episode_life: True
```

### Player Configuration (Evaluation)

```yaml
player:
  render: True
  games_num: 200
  deterministic: True
  render_sleep: 0.05
```

Sources: [rl_games/configs/ppo_walker.yaml:30-31](), [rl_games/configs/atari/ppo_pacman_torch.yaml:62-84]()

## Configuration Examples

### Continuous Control Example
```yaml
params:
  algo:
    name: a2c_continuous
  model:
    name: continuous_a2c_logstd
  network:
    name: actor_critic
    separate: False
    space:
      continuous:
        mu_activation: None
        sigma_activation: None
        fixed_sigma: True
    mlp:
      units: [256, 128, 64]
      activation: elu
  config:
    env_name: BipedalWalker-v3
    learning_rate: 3e-4
    gamma: 0.995
    num_actors: 16
    horizon_length: 4096
```

### Discrete Control Example
```yaml
params:
  algo:
    name: a2c_discrete
  model:
    name: discrete_a2c
  network:
    name: actor_critic
    separate: False
    space:
      discrete:
    cnn:
      type: conv2d
      activation: relu
      convs:
        - filters: 32
          kernel_size: 8
          strides: 4
  config:
    env_name: atari_gym
    learning_rate: 5e-4
    gamma: 0.99
    num_actors: 16
    horizon_length: 256
```

Sources: [rl_games/configs/ppo_walker.yaml:1-67](), [rl_games/configs/atari/ppo_pacman_torch.yaml:1-84]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/common/algo_observer.py](rl_games/common/algo_observer.py)
- [rl_games/configs/atari/ppo_pacman_torch_rnn.yaml](rl_games/configs/atari/ppo_pacman_torch_rnn.yaml)
- [rl_games/configs/atari/ppo_pong.yaml](rl_games/configs/atari/ppo_pong.yaml)
- [rl_games/configs/ppo_lunar.yaml](rl_games/configs/ppo_lunar.yaml)
- [rl_games/configs/test/test_rnn.yaml](rl_games/configs/test/test_rnn.yaml)

</details>



This document covers advanced configuration features in RL Games beyond the basic parameters documented in [Basic Configuration](#7.1). These features enable sophisticated training setups including recurrent neural networks, reward shaping, custom monitoring, and specialized environment configurations.

For basic configuration parameters and network architecture settings, see [Basic Configuration](#7.1). For environment-specific configurations, see the relevant environment sections in [Environments](#6).

## Recurrent Neural Network Configuration

RL Games supports recurrent neural networks (RNNs) including LSTM and GRU layers for environments requiring temporal modeling and partial observability.

### RNN Network Architecture

```mermaid
graph TB
    subgraph "RNN Configuration Structure"
        RNNConfig["rnn: configuration block"]
        RNNName["name: 'lstm' or 'gru'"]
        RNNUnits["units: hidden state size"]
        RNNLayers["layers: number of RNN layers"]
        RNNPlacement["before_mlp: placement in network"]
        RNNNorm["layer_norm: normalization option"]
    end
    
    subgraph "Network Flow Options"
        BeforeMLPTrue["before_mlp: True<br/>Input → RNN → MLP → Output"]
        BeforeMLPFalse["before_mlp: False<br/>Input → MLP → RNN → Output"]
    end
    
    subgraph "Sequence Configuration"
        SeqLength["seq_length: temporal window"]
        HorizonLength["horizon_length: episode chunks"]
        MinibatchSize["minibatch_size: training batch"]
    end
    
    RNNConfig --> RNNName
    RNNConfig --> RNNUnits
    RNNConfig --> RNNLayers
    RNNConfig --> RNNPlacement
    RNNConfig --> RNNNorm
    
    RNNPlacement --> BeforeMLPTrue
    RNNPlacement --> BeforeMLPFalse
    
    SeqLength --> RNNConfig
    HorizonLength --> RNNConfig
    MinibatchSize --> RNNConfig
```

The RNN configuration enables temporal modeling through the `rnn` block in the network configuration:

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `name` | string | RNN cell type | `lstm`, `gru` |
| `units` | integer | Hidden state size | `64`, `128`, `512` |
| `layers` | integer | Number of RNN layers | `1`, `2` |
| `before_mlp` | boolean | RNN placement in network | `true`, `false` |
| `layer_norm` | boolean | Apply layer normalization | `true`, `false` |

### Sequence Length Configuration

RNN training requires careful configuration of temporal parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `seq_length` | integer | Length of sequences for backpropagation | `32` |
| `horizon_length` | integer | Episode chunk size for experience collection | `128` |
| `minibatch_size` | integer | Training batch size (multiple of seq_length) | `2048` |

Sources: [rl_games/configs/test/test_rnn.yaml:22-27](), [rl_games/configs/atari/ppo_pacman_torch_rnn.yaml:46-51]()

## Reward Shaping Configuration

Reward shaping modifies the reward signal to improve training stability and convergence through the `reward_shaper` configuration block.

### Reward Scaling and Clipping

```mermaid
graph LR
    subgraph "Reward Processing Pipeline"
        OriginalReward["Original Reward"]
        ScaleTransform["Scale Transform<br/>reward * scale_value"]
        ClipTransform["Clip Transform<br/>clamp(reward, min_val, max_val)"]
        ProcessedReward["Processed Reward"]
    end
    
    subgraph "Configuration Options"
        ScaleValue["scale_value: multiplier"]
        MinVal["min_val: lower bound"]
        MaxVal["max_val: upper bound"]
    end
    
    OriginalReward --> ScaleTransform
    ScaleTransform --> ClipTransform
    ClipTransform --> ProcessedReward
    
    ScaleValue --> ScaleTransform
    MinVal --> ClipTransform
    MaxVal --> ClipTransform
```

| Parameter | Type | Description | Use Case |
|-----------|------|-------------|----------|
| `scale_value` | float | Reward multiplier | Adjust reward magnitude |
| `min_val` | float | Minimum reward value | Clip negative rewards |
| `max_val` | float | Maximum reward value | Clip positive rewards |

Common reward shaping patterns:

- **Atari games**: `min_val: -1`, `max_val: 1` for reward clipping
- **Continuous control**: `scale_value: 0.1` for reward scaling
- **Test environments**: `scale_value: 1` for no modification

Sources: [rl_games/configs/atari/ppo_pong.yaml:52-54](), [rl_games/configs/ppo_lunar.yaml:36-37](), [rl_games/configs/test/test_rnn.yaml:29-30]()

## Algorithm Observers

Algorithm observers provide custom monitoring and logging capabilities through the `AlgoObserver` system.

### Observer Architecture

```mermaid
graph TB
    subgraph "Observer Lifecycle"
        BeforeInit["before_init()<br/>Configuration setup"]
        AfterInit["after_init()<br/>Algorithm initialization"]
        ProcessInfos["process_infos()<br/>Episode information"]
        AfterSteps["after_steps()<br/>Step completion"]
        AfterStats["after_print_stats()<br/>Statistics logging"]
    end
    
    subgraph "Built-in Observers"
        DefaultObserver["DefaultAlgoObserver<br/>Basic score tracking"]
        IsaacObserver["IsaacAlgoObserver<br/>Environment statistics"]
    end
    
    subgraph "Logging Backends"
        TensorBoard["TensorBoard<br/>writer.add_scalar()"]
        WandB["Weights & Biases<br/>Integration support"]
    end
    
    BeforeInit --> AfterInit
    AfterInit --> ProcessInfos
    ProcessInfos --> AfterSteps
    AfterSteps --> AfterStats
    
    DefaultObserver --> BeforeInit
    IsaacObserver --> BeforeInit
    
    AfterStats --> TensorBoard
    AfterStats --> WandB
```

### Default Observer Features

The `DefaultAlgoObserver` provides standard game score tracking:

- **Score tracking**: Maintains rolling average of episode scores
- **Multi-agent support**: Handles scores from multi-agent environments
- **Environment compatibility**: Works with both list-based and dict-based info formats

### Isaac Observer Features

The `IsaacAlgoObserver` provides enhanced statistics for simulation environments:

- **Episode statistics**: Logs detailed episode information
- **Direct info logging**: Logs scalar values directly from environment
- **Tensor handling**: Converts various data types to tensors for logging

Sources: [rl_games/common/algo_observer.py:26-80](), [rl_games/common/algo_observer.py:82-140]()

## Learning Rate Scheduling

Advanced learning rate scheduling options control training dynamics through the `lr_schedule` parameter.

| Schedule Type | Description | Configuration |
|---------------|-------------|---------------|
| `None` | Constant learning rate | No additional parameters |
| `adaptive` | KL-divergence based adaptation | Requires `kl_threshold` |
| `linear` | Linear decay to zero | Decays over `max_epochs` |

### Adaptive Scheduling

Adaptive scheduling adjusts learning rate based on KL divergence:

```mermaid
graph LR
    subgraph "Adaptive LR Process"
        KLCompute["Compute KL Divergence"]
        KLCheck["KL > kl_threshold?"]
        LRDecrease["Decrease LR"]
        LRIncrease["Increase LR"]
        LRMaintain["Maintain LR"]
    end
    
    KLCompute --> KLCheck
    KLCheck -->|Yes| LRDecrease
    KLCheck -->|No| KLIncrease
    KLCheck -->|Within range| LRMaintain
```

Sources: [rl_games/configs/atari/ppo_pong.yaml:62-63](), [rl_games/configs/ppo_lunar.yaml:57-58]()

## Normalization Options

Advanced normalization configurations for improved training stability.

### Input and Value Normalization

| Parameter | Type | Description | Impact |
|-----------|------|-------------|---------|
| `normalize_input` | boolean | Normalize observations | Stabilizes CNN training |
| `normalize_value` | boolean | Normalize value function | Improves critic training |
| `normalize_advantage` | boolean | Normalize advantages | Reduces gradient variance |

### Network Normalization

Layer normalization can be applied within network architectures:

- **RNN layer normalization**: `layer_norm: true` in RNN configuration
- **Network normalization**: `normalization: 'layer_norm'` in network configuration

Sources: [rl_games/configs/atari/ppo_pong.yaml:50-55](), [rl_games/configs/atari/ppo_pacman_torch_rnn.yaml:51]()

## Environment-Specific Advanced Configuration

### Atari Environment Configuration

```yaml
env_config:
  name: PongNoFrameskip-v4
  has_lives: false
  skip: 4
  episode_life: true
```

### Player Configuration

```yaml
player:
  render: true
  games_num: 100
  deterministic: true
  render_sleep: 0.05
```

### Advanced Training Parameters

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `grad_norm` | float | Gradient clipping threshold | `0.5`, `1.0`, `10.5` |
| `truncate_grads` | boolean | Enable gradient clipping | `true` |
| `weight_decay` | float | L2 regularization coefficient | `0.0`, `1e-4` |
| `entropy_coef` | float | Entropy regularization | `0.01`, `0.005` |
| `schedule_entropy` | boolean | Decay entropy over training | `true`, `false` |

Sources: [rl_games/configs/atari/ppo_pacman_torch_rnn.yaml:81-90](), [rl_games/configs/test/test_rnn.yaml:55-66]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/common/datasets.py](rl_games/common/datasets.py)
- [rl_games/common/experience.py](rl_games/common/experience.py)
- [rl_games/configs/smac/v1/3m_torch_sa.yaml](rl_games/configs/smac/v1/3m_torch_sa.yaml)
- [rl_games/configs/smac/v1/5m_vs_6m_sa.yaml](rl_games/configs/smac/v1/5m_vs_6m_sa.yaml)
- [rl_games/envs/smac_env.py](rl_games/envs/smac_env.py)

</details>



## Purpose and Scope

This document covers the data collection, storage, and organization systems used by RL Games algorithms during training and inference. Data management encompasses experience buffers for on-policy algorithms, replay buffers for off-policy algorithms, dataset organization for minibatch training, and data preprocessing utilities.

For information about neural network model architectures and building, see [Neural Networks and Models](#5). For algorithm-specific training procedures, see [Algorithms](#4).

## Experience Collection Systems

RL Games implements different data management strategies depending on whether algorithms are on-policy or off-policy. The framework provides specialized buffer implementations optimized for different use cases.

### On-Policy Experience Buffers

The `ExperienceBuffer` class handles data collection for on-policy algorithms like A2C/PPO, where experiences are collected over a fixed horizon and then used immediately for training.

```mermaid
graph TB
    subgraph "ExperienceBuffer System"
        EB["ExperienceBuffer"]
        EnvInfo["env_info"]
        AlgoInfo["algo_info"]
        TensorDict["tensor_dict"]
        AuxTensor["aux_tensor_dict"]
    end
    
    subgraph "Data Types"
        Obs["obses"]
        States["states"]
        Actions["actions"]
        Rewards["rewards"]
        Values["values"]
        Neglogpacs["neglogpacs"]
        Dones["dones"]
        ActionMasks["action_masks"]
        Mus["mus"]
        Sigmas["sigmas"]
    end
    
    subgraph "Action Space Support"
        Discrete["is_discrete"]
        MultiDiscrete["is_multi_discrete"]  
        Continuous["is_continuous"]
    end
    
    EnvInfo --> EB
    AlgoInfo --> EB
    EB --> TensorDict
    EB --> AuxTensor
    
    TensorDict --> Obs
    TensorDict --> States
    TensorDict --> Actions
    TensorDict --> Rewards
    TensorDict --> Values
    TensorDict --> Neglogpacs
    TensorDict --> Dones
    TensorDict --> ActionMasks
    TensorDict --> Mus
    TensorDict --> Sigmas
    
    EB --> Discrete
    EB --> MultiDiscrete
    EB --> Continuous
```

The `ExperienceBuffer` automatically creates tensors based on environment and algorithm specifications. It supports different action spaces and optional features like central value functions and action masking.

**Sources:** [rl_games/common/experience.py:285-418]()

### Off-Policy Replay Buffers

For off-policy algorithms like SAC, RL Games provides multiple replay buffer implementations with different capabilities and performance characteristics.

```mermaid
graph TB
    subgraph "Replay Buffer Hierarchy"
        RB["ReplayBuffer"]
        PRB["PrioritizedReplayBuffer"]
        VRB["VectorizedReplayBuffer"]
    end
    
    subgraph "Storage Components"
        Obses["_obses"]
        NextObses["_next_obses"]
        Actions["_actions"]
        Rewards["_rewards"]
        Dones["_dones"]
    end
    
    subgraph "Prioritization"
        SumTree["SumSegmentTree"]
        MinTree["MinSegmentTree"]
        Alpha["_alpha"]
        MaxPriority["_max_priority"]
    end
    
    subgraph "Sampling Methods"
        RandomSample["sample()"]
        ProportionalSample["_sample_proportional()"]
        VectorizedSample["VectorizedReplayBuffer.sample()"]
    end
    
    RB --> Obses
    RB --> NextObses
    RB --> Actions
    RB --> Rewards
    RB --> Dones
    
    PRB --> RB
    PRB --> SumTree
    PRB --> MinTree
    PRB --> Alpha
    PRB --> MaxPriority
    
    VRB --> "torch.empty()"
    
    RB --> RandomSample
    PRB --> ProportionalSample
    VRB --> VectorizedSample
```

| Buffer Type | Use Case | Key Features |
|-------------|----------|--------------|
| `ReplayBuffer` | Basic off-policy training | Simple uniform sampling |
| `PrioritizedReplayBuffer` | Improved sample efficiency | Priority-based sampling with importance weights |
| `VectorizedReplayBuffer` | GPU-accelerated training | All operations on GPU tensors |

**Sources:** [rl_games/common/experience.py:10-280]()

## Dataset Organization

### PPO Dataset Management

The `PPODataset` class organizes experience data into minibatches for efficient training, with special handling for RNN-based policies.

```mermaid
graph LR
    subgraph "PPODataset Structure"
        BatchSize["batch_size"]
        MiniBatchSize["minibatch_size"]
        SeqLength["seq_length"]
        IsRNN["is_rnn"]
    end
    
    subgraph "Data Processing"
        ValuesDict["values_dict"]
        Permutation["permutation_indices"]
        SpecialNames["special_names"]
    end
    
    subgraph "Retrieval Methods"
        GetItem["__getitem__()"]
        GetItemRNN["_get_item_rnn()"]
        GetItemRegular["_get_item()"]
        SliceData["_slice_data()"]
    end
    
    subgraph "Data Updates"
        UpdateValues["update_values_dict()"]
        UpdateMuSigma["update_mu_sigma()"]
        ApplyPermutation["apply_permutation()"]
    end
    
    BatchSize --> MiniBatchSize
    MiniBatchSize --> SeqLength
    IsRNN --> GetItem
    
    GetItem --> GetItemRNN
    GetItem --> GetItemRegular
    GetItemRNN --> SliceData
    GetItemRegular --> SliceData
    
    ValuesDict --> UpdateValues
    ValuesDict --> UpdateMuSigma
    Permutation --> ApplyPermutation
```

The dataset handles both regular and RNN training modes, with automatic reshaping for sequence data and optional data permutation for improved training stability.

**Sources:** [rl_games/common/datasets.py:10-95]()

### Multi-Dataset Management

The `DatasetList` class enables training from multiple datasets simultaneously, useful for techniques like experience replay across multiple episodes or environments.

```mermaid
graph TB
    DatasetList["DatasetList"] --> Add["add_dataset()"]
    DatasetList --> Clear["clear()"]
    DatasetList --> GetItem["__getitem__()"]
    DatasetList --> Len["__len__()"]
    
    Add --> DeepCopy["copy.deepcopy()"]
    GetItem --> IndexCalculation["ds_idx = idx % ds_len<br/>in_idx = idx // ds_len"]
```

**Sources:** [rl_games/common/datasets.py:98-115]()

## Data Transformations and Utilities

### Tensor Operations

The `ExperienceBuffer` provides transformation utilities for converting data between different formats and applying operations across the entire buffer.

```mermaid
graph LR
    subgraph "Transformation Methods"
        GetTransformed["get_transformed()"]
        GetTransformedList["get_transformed_list()"]
        TransformOp["transform_op"]
    end
    
    subgraph "Data Update Methods"
        UpdateData["update_data()"]
        UpdateDataRNN["update_data_rnn()"]
    end
    
    subgraph "Space Handling"
        CreateTensor["_create_tensor_from_space()"]
        BoxSpace["gym.spaces.Box"]
        DiscreteSpace["gym.spaces.Discrete"]
        TupleSpace["gym.spaces.Tuple"]
        DictSpace["gym.spaces.Dict"]
    end
    
    GetTransformed --> TransformOp
    GetTransformedList --> TransformOp
    
    CreateTensor --> BoxSpace
    CreateTensor --> DiscreteSpace
    CreateTensor --> TupleSpace
    CreateTensor --> DictSpace
```

**Sources:** [rl_games/common/experience.py:355-418]()

### Environment-Specific Data Processing

Multi-agent environments like SMAC require specialized data preprocessing, including agent ID concatenation and state/observation separation.

```mermaid
graph TB
    subgraph "SMAC Data Processing"
        SMACEnv["SMACEnv"]
        PreprocStateObs["_preproc_state_obs()"]
        ApplyAgentIds["apply_agent_ids"]
        ObsDict["obs_dict"]
    end
    
    subgraph "Agent ID Handling"
        NumAgents["n_agents"]
        OneHotIds["np.eye(num_agents)"]
        Concatenate["np.concatenate()"]
    end
    
    subgraph "Central Value Support"
        UseCentralValue["use_central_value"]
        StateSpace["state_space"]
        ObservationSpace["observation_space"]
    end
    
    SMACEnv --> PreprocStateObs
    PreprocStateObs --> ApplyAgentIds
    ApplyAgentIds --> NumAgents
    NumAgents --> OneHotIds
    OneHotIds --> Concatenate
    
    PreprocStateObs --> UseCentralValue
    UseCentralValue --> ObsDict
    
    SMACEnv --> StateSpace
    SMACEnv --> ObservationSpace
```

**Sources:** [rl_games/envs/smac_env.py:32-46]()

## Configuration Parameters

Data management behavior is controlled through YAML configuration files with algorithm-specific parameters.

| Parameter | Purpose | Example Values |
|-----------|---------|---------------|
| `horizon_length` | On-policy experience collection horizon | 128, 256, 512 |
| `minibatch_size` | Size of training minibatches | 512, 1024, 2048 |
| `mini_epochs` | Number of epochs per experience buffer | 4, 8, 10 |
| `num_actors` | Number of parallel environment instances | 8, 16, 32 |
| `use_action_masks` | Enable action masking support | true, false |
| `central_value` | Use centralized value function | true, false |

### Buffer Size Calculations

The effective buffer size is calculated as:
```
buffer_size = horizon_length × num_actors × num_agents
```

For RNN training, sequence handling requires:
```
num_games_batch = minibatch_size ÷ seq_length
```

**Sources:** [rl_games/configs/smac/v1/3m_torch_sa.yaml:35-46](), [rl_games/configs/smac/v1/5m_vs_6m_sa.yaml:35-47]()

## Data Flow During Training

```mermaid
graph TB
    subgraph "Environment Interaction"
        VecEnv["Vectorized Environment"]
        EnvStep["Environment Steps"]
        ObsRewards["Observations & Rewards"]
    end
    
    subgraph "Data Collection"
        ExperienceBuffer["ExperienceBuffer"]
        ReplayBuffer["ReplayBuffer"]
        UpdateData["update_data()"]
        AddExperience["add()"]
    end
    
    subgraph "Dataset Creation"
        PPODataset["PPODataset"]
        UpdateValues["update_values_dict()"]
        ApplyPermutation["apply_permutation()"]
    end
    
    subgraph "Training Loop"
        Minibatch["Minibatch Sampling"]
        PolicyUpdate["Policy Updates"]
        ValueUpdate["Value Updates"]
    end
    
    VecEnv --> EnvStep
    EnvStep --> ObsRewards
    
    ObsRewards --> UpdateData
    ObsRewards --> AddExperience
    UpdateData --> ExperienceBuffer
    AddExperience --> ReplayBuffer
    
    ExperienceBuffer --> UpdateValues
    UpdateValues --> PPODataset
    PPODataset --> ApplyPermutation
    
    PPODataset --> Minibatch
    ReplayBuffer --> Minibatch
    Minibatch --> PolicyUpdate
    Minibatch --> ValueUpdate
```

**Sources:** [rl_games/common/experience.py:285-418](), [rl_games/common/datasets.py:10-95]()

---

# Page: Model Export and Deployment

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/train_and_export_onnx_example_continuous.ipynb](notebooks/train_and_export_onnx_example_continuous.ipynb)
- [notebooks/train_and_export_onnx_example_discrete.ipynb](notebooks/train_and_export_onnx_example_discrete.ipynb)
- [notebooks/train_and_export_onnx_example_lstm_continuous.ipynb](notebooks/train_and_export_onnx_example_lstm_continuous.ipynb)
- [rl_games/algos_torch/flatten.py](rl_games/algos_torch/flatten.py)
- [rl_games/configs/ppo_cartpole.yaml](rl_games/configs/ppo_cartpole.yaml)

</details>



This document covers the process of exporting trained RL Games models to ONNX format for deployment and production inference. It includes the necessary tools, utilities, and workflows for converting PyTorch models to portable ONNX format and deploying them using ONNX Runtime.

For information about training models, see [Core Architecture](#3). For details about model architectures, see [Neural Networks and Models](#5).

## Export Process Overview

RL Games provides a comprehensive workflow for exporting trained models to ONNX format, enabling deployment in production environments that require fast inference without the full PyTorch ecosystem. The export process handles the complexities of converting PyTorch models with rich input/output structures to the tensor-only format required by ONNX.

```mermaid
graph TB
    subgraph "Training Phase"
        TrainedModel["Trained PyTorch Model<br/>(.pth checkpoint)"]
        Runner["torch_runner.Runner"]
    end
    
    subgraph "Export Preparation"
        Player["BasePlayer Instance"]
        ModelWrapper["ModelWrapper<br/>(Neural Network Only)"]
        TracingAdapter["TracingAdapter<br/>(Input/Output Flattening)"]
    end
    
    subgraph "Export Process"
        JITTrace["torch.jit.trace"]
        ONNXExport["torch.onnx.export"]
        ONNXModel["Exported ONNX Model<br/>(.onnx file)"]
    end
    
    subgraph "Deployment"
        ONNXRuntime["onnxruntime.InferenceSession"]
        Production["Production Inference"]
    end
    
    Runner --> Player
    TrainedModel --> Player
    Player --> ModelWrapper
    ModelWrapper --> TracingAdapter
    TracingAdapter --> JITTrace
    JITTrace --> ONNXExport
    ONNXExport --> ONNXModel
    ONNXModel --> ONNXRuntime
    ONNXRuntime --> Production
```

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:171-223](), [notebooks/train_and_export_onnx_example_discrete.ipynb:167-219](), [rl_games/algos_torch/flatten.py:142-288]()

## Model Preparation

### Player Creation and Model Loading

The export process begins by creating a player instance and loading the trained model checkpoint. The `Runner` class provides the `create_player()` method to instantiate the appropriate player type based on the training configuration.

```mermaid
graph LR
    subgraph "Model Loading"
        Runner["Runner"]
        CreatePlayer["create_player()"]
        Player["BasePlayer"]
        Restore["restore(checkpoint_path)"]
        LoadedModel["Loaded Model"]
    end
    
    Runner --> CreatePlayer
    CreatePlayer --> Player
    Player --> Restore
    Restore --> LoadedModel
```

The player instance contains the trained model along with preprocessing utilities like observation normalization (`norm_obs`) and the core neural network (`a2c_network`).

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:202-204](), [notebooks/train_and_export_onnx_example_discrete.ipynb:198-200]()

### ModelWrapper Implementation

The `ModelWrapper` class extracts only the neural network components needed for inference, excluding PyTorch distribution objects that are incompatible with ONNX export.

| Component | Purpose | ONNX Compatible |
|-----------|---------|-----------------|
| `norm_obs()` | Observation normalization | ✓ |
| `a2c_network()` | Core neural network | ✓ |
| Distribution sampling | Action sampling from logits | ✗ |
| Value function head | Value estimation | ✓ |

The wrapper applies observation normalization and forwards inputs through the neural network, returning raw logits and values that can be processed by ONNX Runtime.

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:171-191](), [notebooks/train_and_export_onnx_example_discrete.ipynb:167-187]()

## ONNX Export Workflow

### Input/Output Flattening with TracingAdapter

The `TracingAdapter` class from [rl_games/algos_torch/flatten.py]() handles the conversion of complex input/output structures to the flat tensor format required by PyTorch tracing and ONNX export.

```mermaid
graph TB
    subgraph "TracingAdapter Components"
        Schema["Schema Classes<br/>- ListSchema<br/>- DictSchema<br/>- TupleSchema<br/>- IdentitySchema"]
        FlattenFunc["flatten_to_tuple()"]
        TracingAdapter["TracingAdapter"]
    end
    
    subgraph "Input Processing"
        ComplexInput["Complex Input<br/>(dict, custom objects)"]
        FlatInput["Flattened Input<br/>(tuple of tensors)"]
    end
    
    subgraph "Output Processing"
        ModelOutput["Model Output<br/>(dict with logits, values)"]
        FlatOutput["Flattened Output<br/>(tuple of tensors)"]
    end
    
    ComplexInput --> FlattenFunc
    FlattenFunc --> FlatInput
    FlatInput --> TracingAdapter
    TracingAdapter --> ModelOutput
    ModelOutput --> FlatOutput
    
    Schema --> FlattenFunc
    Schema --> TracingAdapter
```

The adapter automatically detects the structure of inputs and outputs, creates appropriate schemas for reconstruction, and ensures only tensor objects are passed to the tracing process.

Sources: [rl_games/algos_torch/flatten.py:117-140](), [rl_games/algos_torch/flatten.py:142-230]()

### PyTorch JIT Tracing and ONNX Export

The complete export process involves three key steps:

1. **Input Preparation**: Create sample inputs matching the expected model input format
2. **JIT Tracing**: Use `torch.jit.trace()` with the TracingAdapter to create a traced model
3. **ONNX Export**: Convert the traced model to ONNX format with appropriate input/output names

The export process handles different model types (discrete actions, continuous actions, LSTM-based models) with appropriate input shapes and output configurations.

| Model Type | Input Shape | Output Names |
|------------|-------------|--------------|
| Discrete Actions | `(batch, obs_dim)` | `['logits', 'value']` |
| Continuous Actions | `(batch, obs_dim)` | `['mu', 'log_std', 'value']` |
| LSTM Models | `(batch, obs_dim, seq_len)` | Model-dependent |

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:206-223](), [notebooks/train_and_export_onnx_example_discrete.ipynb:202-219]()

## Deployment and Inference

### ONNX Runtime Integration

Deployed models use ONNX Runtime for fast inference without PyTorch dependencies. The runtime provides a consistent interface across different deployment environments.

```mermaid
graph LR
    subgraph "Deployment Environment"
        ONNXFile["model.onnx"]
        ONNXRuntime["ort.InferenceSession"]
        InferenceAPI["run() method"]
    end
    
    subgraph "Input Processing"
        RawObs["Raw Observations"]
        NumpyArray["NumPy Array<br/>(float32)"]
    end
    
    subgraph "Output Processing"
        RawOutput["Raw Outputs<br/>(logits, values)"]
        ActionSampling["Action Sampling<br/>(argmax, normal dist)"]
        FinalAction["Final Actions"]
    end
    
    ONNXFile --> ONNXRuntime
    ONNXRuntime --> InferenceAPI
    RawObs --> NumpyArray
    NumpyArray --> InferenceAPI
    InferenceAPI --> RawOutput
    RawOutput --> ActionSampling
    ActionSampling --> FinalAction
```

### Action Processing

Since ONNX models export raw neural network outputs, action processing must be implemented in the deployment environment:

- **Discrete Actions**: Use `np.argmax()` on logits for deterministic actions, or softmax sampling for stochastic actions
- **Continuous Actions**: Sample from normal distribution using exported `mu` and `log_std` parameters
- **Value Functions**: Use exported value directly for critic evaluation

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:273-280](), [notebooks/train_and_export_onnx_example_discrete.ipynb:270-277]()

## Model Type Examples

### Discrete Action Models

Discrete action models (e.g., CartPole) export logits for each action and a value estimate. The deployment code performs action selection using argmax or sampling.

```python
# Example ONNX Runtime inference for discrete actions
outputs = ort_session.run(None, {"obs": observation_batch})
logits, values = outputs[0], outputs[1]
actions = np.argmax(logits, axis=1)  # Deterministic action selection
```

Sources: [notebooks/train_and_export_onnx_example_discrete.ipynb:270-277]()

### Continuous Action Models

Continuous action models export the mean (`mu`), log standard deviation (`log_std`), and value estimates. Action sampling requires computing the standard deviation and sampling from a normal distribution.

```python
# Example ONNX Runtime inference for continuous actions  
outputs = ort_session.run(None, {"obs": observation_batch})
mu, log_std, values = outputs[0], outputs[1], outputs[2]
std = np.exp(log_std)
actions = np.random.normal(mu, std)  # Stochastic action sampling
```

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:273-280]()

### LSTM-Based Models

LSTM models require additional handling for recurrent states and sequence processing. The export process must account for hidden states and proper sequence formatting.

Sources: [notebooks/train_and_export_onnx_example_lstm_continuous.ipynb:204-223]()

## Key Implementation Classes

| Class | File | Purpose |
|-------|------|---------|
| `Runner` | torch_runner.py | Orchestrates training and player creation |
| `ModelWrapper` | Notebook examples | Wraps models for ONNX-compatible export |
| `TracingAdapter` | algos_torch/flatten.py | Handles input/output flattening for tracing |
| `Schema` classes | algos_torch/flatten.py | Define flattening/reconstruction patterns |

Sources: [rl_games/algos_torch/flatten.py:10-288](), [notebooks/train_and_export_onnx_example_continuous.ipynb:171-191]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/common/experiment.py](rl_games/common/experiment.py)
- [rl_games/configs/atari/ppo_gopher.yaml](rl_games/configs/atari/ppo_gopher.yaml)
- [rl_games/configs/atari/ppo_pacman_torch.yaml](rl_games/configs/atari/ppo_pacman_torch.yaml)
- [rl_games/configs/atari/ppo_space_invaders_resnet.yaml](rl_games/configs/atari/ppo_space_invaders_resnet.yaml)
- [rl_games/configs/brax/ppo_ant.yaml](rl_games/configs/brax/ppo_ant.yaml)
- [rl_games/configs/brax/ppo_ant_tcnn.yaml](rl_games/configs/brax/ppo_ant_tcnn.yaml)
- [rl_games/configs/brax/ppo_humanoid.yaml](rl_games/configs/brax/ppo_humanoid.yaml)
- [rl_games/configs/ppo_walker.yaml](rl_games/configs/ppo_walker.yaml)
- [rl_games/configs/ppo_walker_hardcore.yaml](rl_games/configs/ppo_walker_hardcore.yaml)
- [rl_games/configs/test/test_rnn_multidiscrete.yaml](rl_games/configs/test/test_rnn_multidiscrete.yaml)
- [rl_games/envs/brax.py](rl_games/envs/brax.py)

</details>



This page provides comprehensive examples and step-by-step tutorials for using RL Games across different environments and use cases. It covers basic training scenarios, environment-specific configurations, and advanced features like RNN integration and hyperparameter experiments.

For core architecture concepts, see [Core Architecture](#3). For detailed configuration parameters, see [Configuration System](#7). For environment integration details, see [Environments](#6).

## Basic Training Examples

### Simple Continuous Control

The most straightforward example is training PPO on a continuous control task like BipedalWalker. This example demonstrates the essential components of any RL Games configuration.

**Training a BipedalWalker Agent**

```mermaid
graph LR
    subgraph "Configuration"
        YAMLConfig["ppo_walker.yaml"]
        AlgoSection["algo: a2c_continuous"]
        ModelSection["model: continuous_a2c_logstd"]
        NetworkSection["network: actor_critic"]
        ConfigSection["config: environment & training params"]
    end
    
    subgraph "Code Entities"
        Runner["torch_runner.py"]
        A2CContinuous["a2c_continuous.py"]
        ContinuousModel["continuous_a2c_logstd"]
        ActorCritic["actor_critic network"]
    end
    
    subgraph "Training Flow"
        EnvCreation["BipedalWalker-v3 Environment"]
        NetworkBuild["Network Construction"]
        TrainingLoop["PPO Training Loop"]
        Checkpoints["Model Checkpoints"]
    end
    
    YAMLConfig --> Runner
    AlgoSection --> A2CContinuous
    ModelSection --> ContinuousModel
    NetworkSection --> ActorCritic
    
    Runner --> EnvCreation
    Runner --> NetworkBuild
    Runner --> TrainingLoop
    TrainingLoop --> Checkpoints
```

**Key Configuration Elements**

| Component | Value | Purpose |
|-----------|--------|---------|
| `algo.name` | `a2c_continuous` | Selects PPO algorithm for continuous actions |
| `model.name` | `continuous_a2c_logstd` | Configures actor-critic with log standard deviation |
| `network.name` | `actor_critic` | Defines shared or separate actor-critic networks |
| `config.env_name` | `BipedalWalker-v3` | Specifies the OpenAI Gym environment |

**Running the Example**

```bash
python runner.py --config=configs/ppo_walker.yaml --train
```

Sources: [rl_games/configs/ppo_walker.yaml:1-67]()

### Simple Discrete Control

For discrete action spaces, the configuration changes primarily in the algorithm and model selection.

**Atari Game Training**

```mermaid
graph TB
    subgraph "Discrete Action Configuration"
        AtariYAML["ppo_pacman_torch.yaml"]
        DiscreteAlgo["algo: a2c_discrete"]
        DiscreteModel["model: discrete_a2c"]
        CNNNetwork["network: conv2d + mlp"]
    end
    
    subgraph "Environment Processing"
        AtariEnv["MsPacmanNoFrameskip-v4"]
        FrameSkip["skip: 4"]
        EpisodeLife["episode_life: True"]
        ObsProcessing["84x84 grayscale frames"]
    end
    
    subgraph "Network Architecture"
        Conv1["Conv2D: 32 filters, 8x8, stride 4"]
        Conv2["Conv2D: 64 filters, 4x4, stride 2"]
        Conv3["Conv2D: 64 filters, 3x3, stride 1"]
        MLP["MLP: 512 units"]
        ActionHead["Action Distribution Head"]
        ValueHead["Value Function Head"]
    end
    
    AtariYAML --> AtariEnv
    AtariEnv --> FrameSkip
    FrameSkip --> EpisodeLife
    EpisodeLife --> ObsProcessing
    
    CNNNetwork --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> MLP
    MLP --> ActionHead
    MLP --> ValueHead
```

**Key Differences for Discrete Actions**

| Parameter | Continuous | Discrete |
|-----------|------------|----------|
| Algorithm | `a2c_continuous` | `a2c_discrete` |
| Model | `continuous_a2c_logstd` | `discrete_a2c` |
| Action Space | Box (bounded continuous) | Discrete (categorical) |
| Network | MLP for state features | CNN for image observations |

Sources: [rl_games/configs/atari/ppo_pacman_torch.yaml:1-84]()

## Environment-Specific Examples

### Brax Physics Simulation

Brax environments provide high-performance physics simulation with JAX acceleration.

**Brax Integration Pattern**

```mermaid
graph LR
    subgraph "Configuration Layer"
        BraxYAML["ppo_ant.yaml"]
        EnvName["env_name: brax"]
        EnvConfig["env_config.env_name: ant"]
    end
    
    subgraph "Environment Creation"
        BraxFactory["env_configurations.py"]
        BraxEnv["envs/brax.py:BraxEnv"]
        CreateBraxEnv["create_brax_env()"]
    end
    
    subgraph "JAX-Torch Bridge"
        JAXTensor["JAX Tensors"]
        TorchTensor["PyTorch Tensors"]
        JaxToTorch["jax_to_torch()"]
        TorchToJax["torch_to_jax()"]
    end
    
    subgraph "Vectorized Environment"
        BraxVecEnv["Brax Vectorized Environment"]
        BatchSize["num_actors: 4096"]
        GPUBackend["backend: 'gpu'"]
    end
    
    BraxYAML --> BraxFactory
    BraxFactory --> CreateBraxEnv
    CreateBraxEnv --> BraxEnv
    
    BraxEnv --> JAXTensor
    JAXTensor --> JaxToTorch
    JaxToTorch --> TorchTensor
    TorchTensor --> TorchToJax
    TorchToJax --> JAXTensor
    
    BraxEnv --> BraxVecEnv
    BatchSize --> BraxVecEnv
    GPUBackend --> BraxVecEnv
```

**Performance Optimization Settings**

The Brax examples demonstrate high-performance configurations:

| Setting | Value | Impact |
|---------|-------|--------|
| `num_actors` | 4096 | Large batch for GPU efficiency |
| `minibatch_size` | 32768 | Maximizes GPU utilization |
| `mixed_precision` | True | Reduces memory usage |
| `horizon_length` | 8-16 | Short horizons for fast simulation |

Sources: [rl_games/configs/brax/ppo_ant.yaml:1-71](), [rl_games/envs/brax.py:1-62]()

### Atari with Advanced Networks

The Atari examples show different network architectures and training strategies.

**ResNet Architecture Example**

```mermaid
graph TB
    subgraph "ResNet Configuration"
        ResNetYAML["ppo_space_invaders_resnet.yaml"]
        ResNetName["network.name: resnet_actor_critic"]
        ConvDepths["cnn.conv_depths: [16, 32, 32]"]
        RNNConfig["rnn: lstm, 256 units"]
    end
    
    subgraph "Network Components"
        ResNetBlocks["ResNet Convolutional Blocks"]
        LSTM["LSTM Layer: 256 units"]
        MLPHead["MLP Head: 512 units"]
        PolicyHead["Policy Output"]
        ValueHead["Value Output"]
    end
    
    subgraph "Training Configuration"
        SeqLength["seq_length: 4"]
        HorizonLength["horizon_length: 256"]
        Normalization["normalize_value: True"]
        ClipValue["clip_value: True"]
    end
    
    ResNetYAML --> ResNetBlocks
    ConvDepths --> ResNetBlocks
    RNNConfig --> LSTM
    
    ResNetBlocks --> LSTM
    LSTM --> MLPHead
    MLPHead --> PolicyHead
    MLPHead --> ValueHead
    
    SeqLength --> LSTM
    HorizonLength --> ResNetBlocks
```

Sources: [rl_games/configs/atari/ppo_space_invaders_resnet.yaml:1-73]()

## Advanced Features

### RNN Integration with Multi-Discrete Actions

This example demonstrates complex network architectures with recurrent layers and multi-discrete action spaces.

**RNN Multi-Discrete Configuration**

```mermaid
graph LR
    subgraph "Model Configuration"
        RNNConfig["test_rnn_multidiscrete.yaml"]
        MultiDiscreteModel["model: multi_discrete_a2c"]
        LSTMNetwork["rnn: lstm, 64 units"]
        CentralValue["use_central_value: True"]
    end
    
    subgraph "Network Architecture"
        MLPLayers["mlp: [64, 64] units"]
        LSTMLayer["lstm: 64 units, 1 layer"]
        MultiDiscreteHead["Multi-Discrete Action Head"]
        CentralValueNet["Central Value Network"]
    end
    
    subgraph "Training Configuration"
        SeqLength["seq_length: 32"]
        RecurrentBatching["Recurrent Batch Processing"]
        CentralValueLearning["Central Value Learning"]
    end
    
    RNNConfig --> MLPLayers
    LSTMNetwork --> LSTMLayer
    MultiDiscreteModel --> MultiDiscreteHead
    CentralValue --> CentralValueNet
    
    MLPLayers --> LSTMLayer
    LSTMLayer --> MultiDiscreteHead
    SeqLength --> RecurrentBatching
    CentralValueNet --> CentralValueLearning
```

**Central Value Configuration Pattern**

The central value system requires separate network configuration:

```yaml
central_value_config:
  minibatch_size: 512
  mini_epochs: 4
  learning_rate: 5e-4
  network:
    name: actor_critic
    central_value: True
    mlp:
      units: [64,64]
    rnn:
      name: lstm
      units: 64
      layers: 1
```

Sources: [rl_games/configs/test/test_rnn_multidiscrete.yaml:1-92]()

### Custom Network Architectures

The framework supports custom network implementations like TinyCUDA Neural Networks (TCNN).

**TCNN Integration Example**

```mermaid
graph TB
    subgraph "TCNN Configuration"
        TCNNConfig["ppo_ant_tcnn.yaml"]
        TCNNNetwork["network.name: tcnnnet"]
        Encoding["encoding.otype: Identity"]
        NetworkType["network.type: FullyFusedMLP"]
    end
    
    subgraph "TCNN Parameters"
        Activation["activation: ReLU"]
        OutputActivation["output_activation: None"]
        Neurons["n_neurons: 128"]
        HiddenLayers["n_hidden_layers: 4"]
    end
    
    subgraph "Performance Benefits"
        GPUOptimized["GPU-Optimized Implementation"]
        MemoryEfficient["Memory Efficient"]
        FastInference["Fast Inference"]
    end
    
    TCNNConfig --> TCNNNetwork
    TCNNNetwork --> Encoding
    TCNNNetwork --> NetworkType
    
    NetworkType --> Activation
    NetworkType --> OutputActivation
    NetworkType --> Neurons
    NetworkType --> HiddenLayers
    
    TCNNNetwork --> GPUOptimized
    GPUOptimized --> MemoryEfficient
    MemoryEfficient --> FastInference
```

Sources: [rl_games/configs/brax/ppo_ant_tcnn.yaml:1-58]()

## Running Experiments and Hyperparameter Sweeps

### Experiment Management System

RL Games includes an experiment management system for systematic hyperparameter exploration.

**Experiment Configuration Pattern**

```mermaid
graph LR
    subgraph "Experiment Definition"
        ExperimentConfig["experiment.yaml"]
        BaseConfig["base_config: ppo_walker.yaml"]
        Experiments["experiments: list of parameter sweeps"]
    end
    
    subgraph "Parameter Sweep"
        ParameterPath["path: config.learning_rate"]
        Values["value: [1e-4, 3e-4, 5e-4, 1e-3]"]
        SubExperiments["Sub-experiments for each value"]
    end
    
    subgraph "Execution Flow"
        ExperimentClass["experiment.py:Experiment"]
        ConfigGeneration["create_config()"]
        ParameterSetting["_set_parameter()"]
        ResultTracking["set_results()"]
    end
    
    ExperimentConfig --> BaseConfig
    ExperimentConfig --> Experiments
    Experiments --> ParameterPath
    Experiments --> Values
    
    ExperimentConfig --> ExperimentClass
    ExperimentClass --> ConfigGeneration
    ConfigGeneration --> ParameterSetting
    ExperimentClass --> ResultTracking
```

**Experiment Usage Pattern**

```python
experiment = Experiment(base_config, experiment_config)
while not experiment.done:
    config = experiment.current_config
    # Run training with config
    rewards, epochs = run_training(config)
    experiment.set_results(rewards, epochs)
    experiment.get_next_config()
```

Sources: [rl_games/common/experiment.py:1-71]()

## Common Configuration Patterns

### Training vs Inference Configuration

**Training Configuration Template**

| Section | Key Parameters | Typical Values |
|---------|----------------|----------------|
| `config` | `max_epochs` | 1000-100000 |
| `config` | `save_frequency` | 50-100 |
| `config` | `save_best_after` | 10-100 |
| `player` | `render` | False |
| `player` | `games_num` | Not specified |

**Inference Configuration Template**

| Section | Key Parameters | Typical Values |
|---------|----------------|----------------|
| `load_checkpoint` | True | Enables model loading |
| `load_path` | `./nn/model.pth` | Path to trained model |
| `player.render` | True | Visualizes agent behavior |
| `player.games_num` | 10-200 | Number of evaluation episodes |
| `player.deterministic` | True | Deterministic policy evaluation |

### Environment-Specific Patterns

**Atari Configuration Pattern**

```yaml
config:
  env_name: atari_gym
  env_config:
    skip: 4                    # Frame skipping
    name: 'GameNameNoFrameskip-v4'
    episode_life: True         # End episode on life loss
  normalize_input: False       # Raw pixel inputs
  network:
    cnn:                      # Convolutional layers for images
      type: conv2d
      convs: [...]
```

**Continuous Control Pattern**

```yaml
config:
  env_name: BipedalWalker-v3
  normalize_input: True        # Normalize observations
  normalize_value: True        # Normalize value targets
  reward_shaper:              # Scale rewards
    scale_value: 0.1
  network:
    mlp:                      # MLP for state features
      units: [256, 128, 64]
```

**High-Performance Pattern (Brax)**

```yaml
config:
  num_actors: 4096           # Large batch size
  minibatch_size: 32768      # Large minibatches
  mixed_precision: True      # Memory optimization
  horizon_length: 8          # Short horizons
  multi_gpu: False           # Single GPU optimization
```

This comprehensive guide covers the essential patterns for using RL Games effectively across different environments and use cases. Each example provides both the configuration structure and the underlying code entities that implement the functionality.