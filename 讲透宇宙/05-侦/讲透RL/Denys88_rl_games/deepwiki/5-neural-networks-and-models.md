<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 5 Neural Networks and Models · fetched 2026-12-07 -->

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

