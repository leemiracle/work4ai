<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 3 Core Architecture · fetched 2026-12-07 -->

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

