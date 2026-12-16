<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 10 Examples and Tutorials · fetched 2026-12-07 -->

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